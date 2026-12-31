import asyncio
import importlib.util
import json
from pathlib import Path
import re
import sys
import time
import tomllib
import unittest
from unittest.mock import patch

import devforge as d
import devforge_mcp as m


class Lookup(unittest.TestCase):
    def test_route_gives_the_matrix_and_exclusions(self):
        r = m.route("Rewrite this introduction. Do not use uiforge.")
        self.assertTrue(r["matrix"].startswith("## Universal routing matrix"))
        for owner in ("`UIForge`", "`RobloxForge`", "`write-swift`", "answer directly"):
            self.assertIn(owner, r["matrix"])
        self.assertEqual(r["constraints"], ["do not use uiforge."])
        self.assertTrue(m.route("Do not use uiforge. Rewrite this introduction.")["constraints"])
        with self.assertRaises(ValueError):
            m.route("  ")
        for tool in (m.route, m.search):
            with self.assertRaises(ValueError):
                tool("a" * (m.MAX_QUERY + 1))

    def test_route_matrix_reuse_keeps_current_constraints_and_defaults(self):
        query = "Use $color-expert. Do not use animforge."
        default = m.route(query)
        first = m.route(query, known_matrix_revision="")
        self.assertEqual(default["matrix"], first["matrix"])
        self.assertNotIn("matrix_revision", default)
        reused = m.route("Use $uiforge. Do not use voiceforge.",
                         known_matrix_revision=first["matrix_revision"])
        self.assertTrue(reused["matrix_reused"])
        self.assertNotIn("matrix", reused)
        self.assertEqual(reused["constraints"], ["do not use voiceforge."])
        stale = m.route(query, known_matrix_revision="stale")
        self.assertEqual(stale["matrix"], default["matrix"])
        self.assertNotIn("matrix_reused", stale)
        self.assertEqual(stale["matrix_revision"], first["matrix_revision"])

    def test_every_owner_lists_all_specialists_uncut(self):
        for owner in d.read(d.INDEX / "owners.json"):
            family = set(d.read(d.INDEX / f"families/{owner}.json")) - {owner}
            listed = {s["id"]: s["description"] for s in m.get_skill(owner)["specialists"]}
            self.assertEqual(set(listed), family, owner)
            self.assertTrue(all(listed.values()), owner)
        listed = {s["id"]: s["description"] for s in m.get_skill("uiforge")["specialists"]}
        self.assertTrue(any(len(text) > 190 for text in listed.values()))

    def test_lane_adds_software_safeguards(self):
        keys = lambda lane: {c["key"] for c in m.get_skill("uiforge", lane)["content"]}
        self.assertIn(d.LIFECYCLE, keys("software"))
        self.assertNotIn(d.LIFECYCLE, keys("domain"))

    def test_opt_in_reuse_preserves_all_required_content_and_default(self):
        owner = m.get_skill("uiforge", "software", reuse_state={})
        full = m.get_skill("color-expert", "software")
        reused = m.get_skill("color-expert", "software", reuse_state=owner["state"])
        retained = {c["key"]: c["text"] for c in owner["content"] + reused["content"]}
        self.assertEqual({c["key"]: retained[c["key"]] for c in full["content"]},
                         {c["key"]: c["text"] for c in full["content"]})
        self.assertLess(reused["bytes"], full["bytes"])
        self.assertNotIn("state", full)
        self.assertIn(d.LIFECYCLE_REFERENCE, retained)
        reset = m.get_skill("color-expert", "software",
                            reuse_state=owner["state"] | {"context_lost": True})
        self.assertEqual(reset["content"], full["content"])
        other_lane = m.get_skill("color-expert", "domain", reuse_state=owner["state"])
        self.assertEqual(other_lane["content"], m.get_skill("color-expert", "domain")["content"])
        other_owner = m.get_skill("autoforge", "software", reuse_state=owner["state"])
        self.assertEqual(other_owner["content"], m.get_skill("autoforge", "software")["content"])
        with self.assertRaisesRegex(ValueError, "stale task"):
            m.get_skill("color-expert", reuse_state=owner["state"] | {"revision": "stale"})
        with self.assertRaises(ValueError):
            m.get_skill("agentforge", reuse_state={"dispatch_selected": True,
                                                   "dispatch_authorized": True})
        self.assertEqual(m.get_skill("bug-hunt", reuse_state=owner["state"])["status"],
                         "explicit_only")
        self.assertEqual(m.get_skill("agentforge", reuse_state=owner["state"])["status"],
                         "blocked")

    def test_invocation_policy_is_kept(self):
        hunt = m.get_skill("bug-hunt")
        self.assertEqual(hunt["status"], "explicit_only")
        self.assertNotIn("content", hunt)
        self.assertIn("unless the user named", hunt["next"])
        self.assertEqual(m.get_skill("agentforge")["status"], "blocked")
        self.assertEqual(m.get_skill("no-such-skill")["status"], "unavailable")

    def test_reference_paths_stay_inside(self):
        path = m.get_skill("color-expert")["path"]
        page = m.read_reference(path, max_lines=3)
        self.assertEqual(page["next_line"], 4)
        self.assertIn("name: color-expert", page["content"])
        self.assertIsNone(m.read_reference(path, start_line=page["total_lines"])["next_line"])
        self.assertTrue(m.read_reference("../rules/frontend-design-defaults.md")["content"])
        for bad in ("../../README.md", "../../.git/config", str(d.ROOT / "README.md"), "UIForge", "missing.md"):
            with self.assertRaises(ValueError, msg=bad):
                m.read_reference(bad)

    def test_route_and_clean_stay_linear_and_equivalent(self):
        old_pattern = re.compile(
            r'(?ms)^\s*>[^\n]*|~~~.*?(?:~~~|\Z)|\x60{3}.*?(?:\x60{3}|\Z)|\x60[^\x60]*\x60|"[^"]*"|“[^”]*”|‘(?:[^’]|’(?=\w))*’|(?<!\w)\x27[^\x27]*\x27'
        )
        old_clean = lambda q: " ".join(old_pattern.sub(" ", q).replace("\u2019", "'").casefold().split())
        samples = (
            "",
            "Rewrite this introduction. Don\u2019t use uiforge.",
            "Use $rustforge. Quote \u2018don\u2019t use $rustforge\u2019.",
            "\u2018a\u2019b\u2019c\u2019 and \u2018unclosed",
            "\u201cquoted\u201d and \u201cunclosed",
            "\u2018'hello'\u2019a",
            "\u2018a\u201c\u2019b\u201d",
            "“\n> quoted\n” visible",
            "\n\n> block\nvisible\n\t> nested\nafter",
            "~~~code\n> x\n~~~\nvisible",
            "~~~unclosed\nvisible",
            "```\ncode\n```\nvisible",
            "```unclosed\nvisible",
            "`inline` and `unclosed",
            '"quoted" and "unclosed',
            "'quoted' and don't and 'unclosed",
            "a'b'c'd",
            "Use \u2018" * 10 + "\u2019a" + "\u2018" * 10,
            "\u201c" * 10 + "\u201d" + "\u201c" * 10,
        )
        for sample in samples:
            with self.subTest(sample=sample):
                self.assertEqual(d.clean(sample), old_clean(sample))
        for query in (
            "\u2018" * m.MAX_QUERY,
            "\u201c" * m.MAX_QUERY,
            "\n" * (m.MAX_QUERY - 1) + "a",
            ("find " * 1600)[: m.MAX_QUERY],
            ("bloom " * 1333)[: m.MAX_QUERY],
            ("audit " * 1333)[: m.MAX_QUERY],
            ("design " * 1142)[: m.MAX_QUERY],
            ("diagnose " * 888)[: m.MAX_QUERY],
            ("animated " * 888)[: m.MAX_QUERY],
        ):
            with self.subTest(prefix=repr(query[:20])):
                start = time.perf_counter()
                m.route(query)
                self.assertLess(time.perf_counter() - start, 0.5)
                start = time.perf_counter()
                m.search(query)
                self.assertLess(time.perf_counter() - start, 0.5)
        with self.assertRaisesRegex(ValueError, "too many parts"):
            m.route(";".join(["fix"] * 2000)[: m.MAX_QUERY])

    def test_read_reference_rejects_non_relative_paths_before_resolve(self):
        non_relative = (
            r"\\host\share\x",
            "//host/share/x",
            r"\/host/share/x",
            r"/\host/share/x",
            r"\\.\C:\x",
            r"\\?\C:\x",
            r"\\?\UNC\host\share\x",
            "//./C:/x",
            "//?/C:/x",
            r"C:\Windows\win.ini",
            "C:/Windows/win.ini",
            "c:relative.md",
            "/etc/passwd",
            r"\Windows\win.ini",
            "UIForge/a\x00.md",
        )
        with patch.object(Path, "resolve", side_effect=AssertionError("resolve must not be called")):
            for bad in non_relative:
                with self.subTest(path=bad), self.assertRaises(ValueError):
                    m.read_reference(bad)


@unittest.skipUnless(importlib.util.find_spec("mcp"), "optional MCP SDK is not installed")
class Protocol(unittest.TestCase):
    def test_stdio_session(self):
        from mcp import Client, StdioServerParameters

        async def session():
            command = StdioServerParameters(command=sys.executable, args=[m.__file__])
            async with Client(command) as client:
                tools = (await client.list_tools()).tools
                loaded = await client.call_tool("get_skill", {"name": "uiforge", "lane": "software", "reuse_state": {}})
                specialized = await client.call_tool("get_skill", {
                    "name": "color-expert", "lane": "software",
                    "reuse_state": loaded.structured_content["state"],
                })
                route = await client.call_tool("route", {
                    "request": "Use $color-expert", "known_matrix_revision": "",
                })
                repeated = await client.call_tool("route", {
                    "request": "Use $color-expert", "known_matrix_revision": route.structured_content["matrix_revision"],
                })
                refused = await client.call_tool("read_reference", {"path": "../../README.md"})
                return tools, loaded, specialized, repeated, refused

        tools, loaded, specialized, repeated, refused = asyncio.run(session())
        self.assertEqual({t.name for t in tools}, {"route", "get_skill", "search", "read_reference"})
        self.assertTrue(all(t.annotations.read_only_hint for t in tools))
        self.assertEqual(loaded.structured_content["status"], "match")
        self.assertEqual(specialized.structured_content["status"], "match")
        self.assertNotIn(d.LIFECYCLE_REFERENCE,
                         {c["key"] for c in specialized.structured_content["content"]})
        self.assertTrue(repeated.structured_content["matrix_reused"])
        self.assertNotIn("matrix", repeated.structured_content)
        self.assertTrue(refused.is_error)
        self.assertIn("outside", refused.content[0].text)

    def test_http_answers_without_a_session(self):
        from starlette.testclient import TestClient

        call = {"name": "get_skill", "arguments": {"name": "uiforge"}}
        with TestClient(m.http_app(), base_url="https://example.com") as client:
            reply = client.post(
                "/mcp",
                json={"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": call},
                headers={"Accept": "application/json, text/event-stream"},
            )
        self.assertEqual(reply.status_code, 200, reply.text)
        self.assertEqual(reply.json()["result"]["structuredContent"]["status"], "match")

    def test_server_describes_itself_from_the_registry_listing(self):
        from starlette.testclient import TestClient

        listing = json.loads((d.ROOT / "server.json").read_text(encoding="utf-8"))
        project = tomllib.loads((d.ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
        self.assertEqual(listing["version"], project["version"])
        self.assertLessEqual(len(listing["description"]), 100)
        params = {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "t", "version": "1"}}
        headers = {"Accept": "application/json, text/event-stream"}
        with TestClient(m.http_app(), base_url="https://example.com") as client:
            reply = client.post(
                "/mcp", json={"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": params}, headers=headers
            )
        info = reply.json()["result"]["serverInfo"]
        self.assertEqual(
            [info[k] for k in ("title", "description", "version", "websiteUrl")],
            [listing[k] for k in ("title", "description", "version", "websiteUrl")],
        )
        self.assertEqual(info["icons"][0]["src"], listing["icons"][0]["src"])
        self.assertTrue(all(t.title for t in asyncio.run(m.server().list_tools())))

    def test_browsers_get_a_page_and_clients_pass_through(self):
        from starlette.responses import PlainTextResponse
        from starlette.testclient import TestClient

        app = PlainTextResponse("mcp")
        with patch.dict("os.environ", {"CATALOGUE_INDEXABLE": "0"}):
            hidden = TestClient(m.web_page(app))
        with patch.dict("os.environ", {"CATALOGUE_INDEXABLE": "1"}):
            public = TestClient(m.web_page(app))
        page = hidden.get("/mcp", headers={"Accept": "text/html"})
        self.assertEqual(page.status_code, 200)
        self.assertIn('content="noindex, follow"', page.text)
        html = public.get("/mcp").text
        self.assertIn('content="index, follow"', html)
        article = json.loads(html.split('<script type="application/ld+json">', 1)[1].split("</script>", 1)[0])
        listing = json.loads((Path(__file__).resolve().parents[1] / "server.json").read_text(encoding="utf-8"))
        self.assertEqual(article["url"], listing["websiteUrl"])
        self.assertEqual(article["about"]["codeRepository"], listing["repository"]["url"])
        self.assertIn(f'<h1>{article["headline"]}</h1>', html)
        self.assertIn('property="og:image:alt"', html)
        for tool in ("route", "get_skill", "search", "read_reference"):
            self.assertIn(f"<code>{tool}</code>", page.text)
        self.assertEqual(hidden.head("/mcp").status_code, 200)
        self.assertEqual(hidden.get("/mcp", headers={"Accept": "text/event-stream"}).text, "mcp")
        self.assertEqual(hidden.post("/mcp").text, "mcp")
        self.assertEqual(hidden.get("/other").text, "mcp")
        with TestClient(m.http_app(), base_url="https://example.com") as client:
            self.assertIn("<h1>DevForge MCP server</h1>", client.get("/mcp").text)

    def test_reported_hides_oserror_paths(self):
        from mcp.server.mcpserver.exceptions import ToolError

        secret = r"C:\internal\secret\skill.md"
        app = m.server()
        async def run():
            with patch.object(Path, "read_text", side_effect=PermissionError(13, "Permission denied", secret)):
                with self.assertRaises(ToolError) as err:
                    await app.call_tool("read_reference", {"path": "UIForge/color-expert/SKILL.md"})
            self.assertNotIn(secret, str(err.exception))
            self.assertIn("Unable to read", str(err.exception))
            with self.assertRaises(ToolError) as err:
                await app.call_tool("read_reference", {"path": "missing.md"})
            self.assertIn("No such file: missing.md", str(err.exception))
            with patch.object(d, "retrieve", side_effect=KeyError("missing-key")):
                with self.assertRaises(ToolError) as err:
                    await app.call_tool("get_skill", {"name": "uiforge"})
            self.assertIn("missing-key", str(err.exception))

        asyncio.run(run())


if __name__ == "__main__":
    unittest.main()
