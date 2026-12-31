"""Read-only MCP server over the DevForge lookup. No skill scripts are executed."""

import functools
import json
import os
import sys
from pathlib import Path, PurePosixPath, PureWindowsPath
from typing import Any, Literal

sys.path.insert(0, str(Path(__file__).resolve().parent))
import devforge as d
from skill_metadata import SKILLS, read_frontmatter

INSTRUCTIONS = """DevForge: route the user's request once; choose the owner from the matrix, not unreliable keyword hints. Respect exclusions; a named skill takes precedence. For repeated routing within retained task context, pass the last matrix_revision as known_matrix_revision; start with "" to opt in. Recheck the current constraints each time.
Load the exact user-named specialist directly, respecting explicit-only and embedded/reference controls, or load the selected owner with reuse_state={}. get_skill includes required owner safeguards. Only load a child if needed, passing the returned state after retaining its instructions. Use the appropriate lane. Restart retrieval on scope/project/lane change, context loss or stale revision; never use state from transcripts.
Follow returned instructions; resolve links against path and read only relevant reference sections. No match: answer directly. Ambiguous: ask. Multiple deliverables: choose one owner per deliverable in sequence. Routing never authorizes execution, delegation, publishing or spending; bundled scripts are read-only here."""

# Matching time grows with length, and the hosted server takes requests from anyone.
MAX_QUERY = 8000
READABLE = (SKILLS.resolve(), (d.ROOT / ".agent/rules").resolve())


def load():
    # Reloaded per call so an index rebuilt while the server runs is not reported as stale.
    d.C = d.read(d.INDEX / "catalog.json")


def route(request: str, known_matrix_revision: str | None = None) -> dict[str, Any]:
    """Choose an owner using the matrix, exclusions and weak hints. Pass the full request without pasted material. Opt into matrix reuse with ""; pass the returned revision only while retaining that matrix in the same task context."""
    load()
    if not request.strip() or len(request) > MAX_QUERY:
        raise ValueError(f"Provide the user's request in at most {MAX_QUERY} characters. Leave out pasted material first")
    index, lines = d.verified_source("autoforge")
    start, end = index["sections"]["universal-routing-matrix"][:2]
    plan = d.plan(request, suggest=True)
    units = plan.get("units", [])
    hints = [
        {k: unit[k] for k in ("status", "owner", "specialist") if k in unit}
        | {"candidates": [c["id"] for c in unit.get("candidates", [])]}
        for unit in units
    ]
    response = {
        "constraints": plan.get("constraints", []) + [u["constraint"] for u in units if "constraint" in u],
        "keyword_hints": hints,
        "next": "Choose the owner from the matrix by what the user wants delivered, then call get_skill. Hints are unreliable.",
    }
    # A fresh request always verifies the canonical matrix and re-evaluates
    # exclusions and hints, even when the caller retains the exact revision.
    if known_matrix_revision is not None:
        response["matrix_revision"] = d.C["revision"]
        if known_matrix_revision == d.C["revision"]:
            response["matrix_reused"] = True
            return response
    return {"matrix": "".join(lines[start:end]), **response}


def get_skill(
    name: str,
    lane: Literal["domain", "software"] = "domain",
    section: str | None = None,
    reuse_state: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Load one skill and safeguards. Use lane "software" for project code/configuration changes. Owners list specialists. Opt into revision-bound reuse with {}, then pass the returned state only after reading and retaining its content. Omit or reset to {} for a full load; never reuse across changed scope, project, or lost context."""
    load()
    # Reuse is caller-owned and opt-in, not authorization. Do not expose CLI
    # dispatch flags through the read-only MCP interface.
    allowed = {"revision", "seen", "owner", "lane", "intake", "scope_changed",
               "context_lost", "project_changed"}
    if reuse_state is not None and (not isinstance(reuse_state, dict)
                                    or set(reuse_state) - allowed):
        raise ValueError("Invalid reuse state; use the returned state or {}")
    state = dict(d.task_state(reuse_state))
    target = d.C["aliases"].get(name.casefold())
    if target in d.C["skills"]:
        owner = d.C["skills"][target]["owner"]
        # Context reuse is limited to the same owner and lane. Changing either
        # routes afresh so no required section can be assumed from old scope.
        if state.get("owner") != owner or state.get("lane") != lane:
            state = {}
        state["owner"] = owner
    state["lane"] = lane
    found = d.retrieve(name, section, d.DEFAULT_BUDGET, state)
    if reuse_state is None:
        found.pop("state", None)
    if target not in d.C["skills"]:
        return found | {"next": "Unknown skill. Use route or search."}
    found["path"] = d.verified_source(target)[0]["path"].removeprefix(".agent/skills/")
    if found["status"] == "explicit_only":
        found["next"] = "Stop unless the user named this skill. If they did, open path with read_reference."
    elif found.get("reason") in ("embedded", "reference"):
        found["next"] = "Not a standalone skill. Load its owner, which says when to open path with read_reference."
    family = d.INDEX / "families" / f"{target}.json"
    if family.exists():
        found["specialists"] = [
            {
                "id": key,
                "mode": entry["mode"],
                "description": read_frontmatter(d.ROOT / d.verified_source(key)[0]["path"])["description"].strip(),
            }
            for key, entry in d.read(family).items()
            if key != target
        ]
    return found


def search(query: str, limit: int = 5) -> dict[str, Any]:
    """Keyword search over skill names and sections. Use it to find a known topic, not to decide which skill owns a task."""
    load()
    if not query.strip() or len(query) > MAX_QUERY or not 1 <= limit <= 25:
        raise ValueError(f"Provide a query of at most {MAX_QUERY} characters and a limit between 1 and 25")
    return d.search(query, limit)


def read_reference(path: str, start_line: int = 1, max_lines: int = 400) -> dict[str, Any]:
    """Read a text file that a skill links to. path is relative to the skills folder, for example "UIForge/color-expert/SKILL.md". Shared rules are under "../rules/"."""
    if start_line < 1 or not 1 <= max_lines <= 2000:
        raise ValueError("start_line starts at 1 and max_lines is 1 to 2000")
    # Reject non-relative paths before resolve() so UNC/device paths cannot trigger I/O on Windows.
    win = PureWindowsPath(path)
    if "\x00" in path or win.drive or win.root or PurePosixPath(path).is_absolute():
        raise ValueError("Path is outside the DevForge skills and rules folders")
    target = (SKILLS / path).resolve()
    if not any(target.is_relative_to(root) for root in READABLE):
        raise ValueError("Path is outside the DevForge skills and rules folders")
    if not target.is_file():
        raise ValueError(f"No such file: {path}")
    try:
        lines = target.read_text(encoding="utf-8-sig").splitlines(keepends=True)
    except UnicodeDecodeError:
        raise ValueError(f"Not a text file: {path}") from None
    end = start_line - 1 + max_lines
    return {
        "content": "".join(lines[start_line - 1 : end]),
        "total_lines": len(lines),
        "next_line": end + 1 if end < len(lines) else None,
    }


def server():
    # Imported here so the lookup functions stay testable without the optional SDK.
    from mcp.server import MCPServer
    from mcp.server.mcpserver.exceptions import ToolError
    from mcp.types import Icon, ToolAnnotations

    def reported(tool):
        # The SDK hides the text of any other exception from the client.
        @functools.wraps(tool)
        def call(*args, **kwargs):
            try:
                return tool(*args, **kwargs)
            except (ValueError, KeyError) as e:
                raise ToolError(str(e)) from e
            except OSError as e:
                raise ToolError("Unable to read requested resource") from e

        return call

    # The registry listing and the running server describe themselves from one file.
    listing = json.loads((d.ROOT / "server.json").read_text(encoding="utf-8"))
    app = MCPServer(
        "devforge",
        title=listing["title"],
        description=listing["description"],
        version=listing["version"],
        website_url=listing["websiteUrl"],
        icons=[Icon(**icon) for icon in listing["icons"]],
        instructions=INSTRUCTIONS,
    )
    for title, tool in (
        ("Choose a skill", route),
        ("Load a skill", get_skill),
        ("Search skills", search),
        ("Read a skill file", read_reference),
    ):
        app.tool(title=title, annotations=ToolAnnotations(read_only_hint=True, open_world_hint=False))(reported(tool))
    return app


def web_page(app):
    """Answer browsers and crawlers with a page. MCP clients must accept an event stream on GET, so they pass through."""
    from starlette.datastructures import Headers
    from starlette.responses import HTMLResponse

    html = (Path(__file__).resolve().parent / "mcp.html").read_text(encoding="utf-8")
    if os.environ.get("CATALOGUE_INDEXABLE") == "1":
        html = html.replace('content="noindex, follow"', 'content="index, follow"')
    page = HTMLResponse(html, headers={"Vary": "Accept"})

    async def serve(scope, receive, send):
        wants_page = (
            scope["type"] == "http"
            and scope["path"] == "/mcp"
            and scope["method"] in ("GET", "HEAD")
            and "text/event-stream" not in Headers(scope=scope).get("accept", "")
        )
        await (page if wants_page else app)(scope, receive, send)

    return serve


def http_app():
    """The hosted ASGI app, serving /mcp without sessions so any instance can answer any request."""
    from mcp.server.transport_security import TransportSecuritySettings

    app = server().streamable_http_app(
        stateless_http=True,
        json_response=True,
        max_request_body_size=65536,
        # Host checks protect private local servers. This one is public and read-only.
        transport_security=TransportSecuritySettings(enable_dns_rebinding_protection=False),
    )
    app.add_middleware(web_page)
    return app


if __name__ == "__main__":
    server().run()
