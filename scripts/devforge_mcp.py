"""Read-only MCP server over the DevForge lookup. No skill scripts are executed."""

import functools
import json
import os
import re
import sqlite3
import sys
import time
from bisect import bisect_right
from contextlib import closing
from itertools import accumulate
from pathlib import Path, PurePosixPath, PureWindowsPath
from typing import Annotated, Any, Literal

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import devforge as d
from skill_metadata import SKILLS

try:
    from pydantic import Field
except ImportError:  # the lookup stays usable without the optional SDK
    def Field(**_):
        return None

INSTRUCTIONS = """DevForge: route the user's request once; choose the owner from the matrix, not unreliable keyword hints. Respect exclusions; a named skill takes precedence. For repeated routing within retained task context, pass the last matrix_revision as known_matrix_revision; start with "" to opt in. Recheck the current constraints each time.
Load the exact user-named specialist directly, respecting explicit-only and embedded/reference controls, or load the selected owner with reuse_state={}. get_skill includes required owner safeguards. Only load a child if needed, passing the returned state after retaining its instructions. Pass lane on every get_skill: "software" when project code or configuration changes, otherwise "domain". Load a skill that carries a condition only when the user's request meets it. Restart retrieval on scope/project/lane change, context loss or stale revision; never use state from transcripts.
Follow returned instructions; resolve links against path and read only relevant reference sections. No match: answer directly. Ambiguous: ask. Multiple deliverables: choose one owner per deliverable in sequence. Routing never authorizes execution, delegation, publishing or spending; bundled scripts are read-only here."""

# Matching time grows with length, and the hosted server takes requests from anyone.
MAX_QUERY = 8000
# Whole JSON-RPC response body, structured and text forms together (a client's request id is echoed on top).
MAX_RESPONSE_BYTES = 160_000
# One read_reference page of file content, counted as it appears in both forms.
PAGE_BYTES = 64_000
# Browser origins; clients that send no Origin header are not affected.
ALLOWED_ORIGINS = ["https://devforge.affan.co.in", "http://localhost", "http://localhost:*",
                   "http://127.0.0.1", "http://127.0.0.1:*"]
Lane = Literal["domain", "software"]
# The last entry is one file that a skill links to, not its folder.
READABLE = (SKILLS.resolve(), (d.ROOT / ".agent/rules").resolve(),
            (d.ROOT / "docs/skill-design-guidelines.md").resolve())


def load():
    # Reloaded per call so an index rebuilt while the server runs is not reported as stale.
    d.C = d.read(d.INDEX / "catalog.json")


def whole(low, high=None):
    """An integer argument: no coercion from strings or booleans, bounds advertised, checked by the tool."""
    bounds = {"minimum": low} | ({} if high is None else {"maximum": high})
    return Annotated[int, Field(strict=True, json_schema_extra=bounds)]


Query = Annotated[str, Field(json_schema_extra={"maxLength": MAX_QUERY})]


def wire_bytes(value):
    """Bytes a value takes in a response: once as structured content, once escaped inside the text form."""
    text = json.dumps(value, ensure_ascii=False, separators=(",", ":"))
    return len(text.encode()) + len(json.dumps(text, ensure_ascii=False).encode())


def condition(name):
    """The gate a hinted or listed skill carries, if any."""
    row = d.C["skills"][name]
    if row["mode"] == "explicit_only":
        return "Only when the user names it."
    if "opt_in" in row:
        return "Only when asked: " + row["opt_in"]
    return None


def route(request: Query, known_matrix_revision: str | None = None, include_hints: bool = True) -> dict[str, Any]:
    """Choose an owner using the matrix, exclusions and weak hints. Pass the full request without pasted material. A hint's conditions say when that skill may be used at all. include_hints=false returns the matrix and constraints only. Opt into matrix reuse with ""; pass the returned revision only while retaining that matrix in the same task context."""
    load()
    if not request.strip() or len(request) > MAX_QUERY:
        raise ValueError(f"Provide the user's request in at most {MAX_QUERY} characters. Leave out pasted material first")
    index, lines = d.verified_source("autoforge")
    start, end = index["sections"]["universal-routing-matrix"][:2]
    plan = d.plan(request, suggest=True)
    units = plan.get("units", [])
    hints = []
    for unit in units:
        hint = {k: unit[k] for k in ("status", "owner", "specialist") if k in unit}
        hint["candidates"] = [c["id"] for c in unit.get("candidates", [])]
        named = [hint.get("owner"), hint.get("specialist"), *hint["candidates"]]
        gates = {name: condition(name) for name in named if name and condition(name)}
        hints.append(hint | ({"conditions": gates} if gates else {}))
    constraints = plan.get("constraints", []) + [u["constraint"] for u in units if "constraint" in u]
    response = {
        "constraints": list(dict.fromkeys(constraints)),
        **({"keyword_hints": hints} if include_hints else {}),
        "next": 'Choose the owner from the matrix by what the user wants delivered, then call get_skill with lane="software" '
                'if project code or configuration changes, otherwise lane="domain".'
                + (" Hints are unreliable." if include_hints else ""),
    }
    # A fresh request always verifies the canonical matrix and re-evaluates
    # exclusions and hints, even when the caller retains the exact revision.
    if known_matrix_revision is not None:
        response["matrix_revision"] = d.C["revision"]
        if known_matrix_revision == d.C["revision"]:
            response["matrix_reused"] = True
            return response
    return {"matrix": "".join(lines[start:end]), **response}


def description(name):
    # Parsed from the hash-verified text already read for this request.
    text = "".join(d.verified_source(name)[1]).lstrip("\ufeff")
    return yaml.safe_load(re.match(r"^---\n(.*?)\n---", text, re.S)[1])["description"].strip()


@d.request_scope()
def get_skill(
    name: str,
    lane: Lane | None = None,
    section: str | None = None,
    reuse_state: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Load one skill and safeguards. Always pass lane: "software" when project code or configuration changes, otherwise "domain"; without it the software safeguards are included. Owners list specialists, some with a condition for using them. Opt into revision-bound reuse with {}, then pass the returned state only after reading and retaining its content. Omit or reset to {} for a full load; never reuse across changed scope, project, or lost context."""
    load()
    # Older clients omit lane. Fail toward more safeguards, never fewer.
    unspecified, lane = lane is None, lane or "software"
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
    if unspecified and found["status"] == "match":
        found["lane_notice"] = ('No lane was given, so software safeguards are included. Pass lane="software" when project '
                                'code or configuration changes, otherwise lane="domain".')
    found["path"] = d.verified_source(target)[0]["path"].removeprefix(".agent/skills/")
    if found["status"] == "explicit_only":
        found["next"] = "Stop unless the user named this skill. If they did, open path with read_reference."
    elif found.get("reason") in ("embedded", "reference"):
        found["next"] = "Not a standalone skill. Load its owner, which says when to open path with read_reference."
    family = d.INDEX / "families" / f"{target}.json"
    if family.exists():
        found["specialists"] = [
            {"id": key, "mode": entry["mode"], "description": description(key)}
            | ({"condition": condition(key)} if condition(key) else {})
            for key, entry in d.read_cached(family).items()
            if key != target
        ]
    return found


def search(query: Query, limit: whole(1, 25) = 5) -> dict[str, Any]:
    """Find skills by ID, alias or keywords from their one-line summaries. It looks in at most two skill families and does not read section text, so no result does not mean no skill covers a topic. Not for deciding which skill owns a task."""
    load()
    if not query.strip() or len(query) > MAX_QUERY or not 1 <= limit <= 25:
        raise ValueError(f"Provide a query of at most {MAX_QUERY} characters and a limit between 1 and 25")
    return d.search(query, limit)


def read_reference(
    path: str, start_line: whole(1) = 1, max_lines: whole(1, 2000) = 400, offset: whole(0) = 0
) -> dict[str, Any]:
    """Read a text file that a skill links to. path is relative to the skills folder, for example "UIForge/color-expert/SKILL.md". Shared rules are under "../rules/". A page holds whole lines up to a size limit. Continue with next_line, or with offset=next_offset (a character position, which overrides start_line), which also continues inside a line longer than one page."""
    if start_line < 1 or not 1 <= max_lines <= 2000 or offset < 0:
        raise ValueError("start_line starts at 1, max_lines is 1 to 2000 and offset is not negative")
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
        # Decoded from bytes to keep line endings, so the pages join back into the file's text.
        text = target.read_bytes().decode("utf-8-sig")
    except UnicodeDecodeError:
        raise ValueError(f"Not a text file: {path}") from None
    lines = text.splitlines(keepends=True)
    starts = [0, *accumulate(map(len, lines))]
    line = bisect_right(starts, offset) - 1 if offset else start_line - 1
    line = min(line, len(lines))
    first = offset or starts[line]
    limit = starts[min(line + max_lines, len(lines))]
    # Every character costs at least two bytes on the wire; then find the longest prefix that fits.
    end = min(limit, first + PAGE_BYTES // 2)
    if wire_bytes(text[first:end]) > PAGE_BYTES:
        low, high = first, end
        while low < high:
            middle = (low + high + 1) // 2
            low, high = (middle, high) if wire_bytes(text[first:middle]) <= PAGE_BYTES else (low, middle - 1)
        end = low
    if end < limit:  # cut by size: stop after a whole line where one fits
        boundary = starts[bisect_right(starts, end) - 1]
        end = boundary if boundary > first else end
    page = {"content": text[first:end], "total_lines": len(lines), "next_line": None, "next_offset": None}
    if end < len(text):
        at = bisect_right(starts, end) - 1
        page["next_offset"] = end
        if starts[at] == end:
            page["next_line"] = at + 1
        else:
            page["next_line"] = at + 2 if at + 1 < len(lines) else None
            page["note"] = (f"Line {at + 1} is longer than one page and is not finished. Continue with "
                            "offset=next_offset; next_line would skip the rest of it.")
    return page


def server():
    # Imported here so the lookup functions stay testable without the optional SDK.
    from mcp.server import MCPServer
    from mcp.server.mcpserver.exceptions import ToolError
    from mcp.shared.exceptions import MCPError
    from mcp.types import INVALID_PARAMS, Icon, ToolAnnotations

    tools = (
        ("Choose a skill", route),
        ("Load a skill", get_skill),
        ("Search skills", search),
        ("Read a skill file", read_reference),
    )

    class Server(MCPServer):
        async def call_tool(self, name, arguments, context=None):
            # The SDK answers this as a tool result; the protocol calls for an error response.
            if name not in {tool.__name__ for _, tool in tools}:
                raise MCPError(code=INVALID_PARAMS, message=f"Unknown tool: {name}")
            return await super().call_tool(name, arguments, context)

        async def list_tools(self):
            listed = await super().list_tools()
            for tool in listed:
                if tool.name == "get_skill":
                    # Advertised as required so new clients choose; omission is still accepted for old ones.
                    schema = tool.input_schema
                    lane = {"type": "string", "enum": ["domain", "software"], "title": "Lane"}
                    tool.input_schema = schema | {"required": ["name", "lane"],
                                                  "properties": schema["properties"] | {"lane": lane}}
            return listed

    def reported(tool):
        # The SDK hides the text of any other exception from the client.
        @functools.wraps(tool)
        def call(*args, **kwargs):
            try:
                result = tool(*args, **kwargs)
            except (ValueError, KeyError) as e:
                raise ToolError(str(e)[:500]) from e  # a message can quote the caller's input
            except OSError as e:
                raise ToolError("Unable to read requested resource") from e
            if wire_bytes(result) > MAX_RESPONSE_BYTES - 1000:  # room for the envelope
                raise ToolError(f"The response would exceed {MAX_RESPONSE_BYTES} bytes. Ask for less: split the "
                                "request, or reset reuse_state to {}.")
            return result

        return call

    # The registry listing and the running server describe themselves from one file.
    listing = json.loads((d.ROOT / "server.json").read_text(encoding="utf-8"))
    app = Server(
        "devforge",
        title=listing["title"],
        description=listing["description"],
        version=listing["version"],
        website_url=listing["websiteUrl"],
        icons=[Icon(**icon) for icon in listing["icons"]],
        instructions=INSTRUCTIONS,
    )
    for title, tool in tools:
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


class SQLiteStore:
    """Request counts shared by every process that opens the same file on one host.

    It is not shared between serverless instances; a hosted deployment needs a limit at its ingress.
    Any object with the same hit() method can replace it.
    """

    def __init__(self, path):
        self.path = path
        with closing(sqlite3.connect(path, timeout=5)) as db, db:
            db.execute("CREATE TABLE IF NOT EXISTS hits (key TEXT, slot INTEGER, count INTEGER, PRIMARY KEY (key, slot))")

    def hit(self, key, slot):
        """Count one request in a time slot and return the total so far."""
        with closing(sqlite3.connect(self.path, timeout=5)) as db, db:
            db.execute("DELETE FROM hits WHERE slot < ?", (slot,))
            return db.execute(
                "INSERT INTO hits VALUES (?, ?, 1) ON CONFLICT (key, slot) DO UPDATE SET count = count + 1 RETURNING count",
                (key, slot),
            ).fetchone()[0]


def rate_limit(app, store, limit, window=60):
    """Refuse POSTs over limit per client address per fixed window. A failing store fails the request."""
    from starlette.concurrency import run_in_threadpool
    from starlette.responses import PlainTextResponse

    async def serve(scope, receive, send):
        if scope["type"] == "http" and scope["method"] == "POST":
            # The peer address only: forwarded headers are caller-controlled unless a proxy is configured for them.
            key = scope["client"][0] if scope.get("client") else "unknown"
            now = int(time.time())
            if await run_in_threadpool(store.hit, key, now // window) > limit:
                refusal = PlainTextResponse("Rate limit exceeded", 429, {"Retry-After": str(window - now % window)})
                return await refusal(scope, receive, send)
        await app(scope, receive, send)

    return serve


def http_app(store=None, limit=None):
    """The hosted ASGI app, serving /mcp without sessions so any instance can answer any request."""
    from mcp.server.transport_security import TransportSecuritySettings

    app = server().streamable_http_app(
        stateless_http=True,
        json_response=True,
        max_request_body_size=65536,
        # Host checks protect private local servers; this one is public. Origin is validated as the protocol requires.
        transport_security=TransportSecuritySettings(
            enable_dns_rebinding_protection=True, validate_host=False, allowed_origins=ALLOWED_ORIGINS
        ),
    )
    app.add_middleware(web_page)
    if store is None and (path := os.environ.get("DEVFORGE_RATE_DB")):
        store = SQLiteStore(path)
    if store is not None:
        app.add_middleware(rate_limit, store=store,
                           limit=limit or int(os.environ.get("DEVFORGE_RATE_LIMIT", "120")))
    return app


if __name__ == "__main__":
    server().run()
