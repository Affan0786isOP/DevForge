import asyncio
import importlib.util
import json
from pathlib import Path
import re
import sys
import tempfile
import time
import tomllib
import unittest
from unittest.mock import patch

import devforge as d
import devforge_mcp as m
from evaluate_routing import data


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

    def test_only_the_linked_design_guideline_is_readable_from_docs(self):
        guideline = (d.ROOT / "docs/skill-design-guidelines.md").read_bytes().decode("utf-8-sig")
        # As linked from writing-skills, from the shared rule, and normalized by the client.
        for path in ("writing-skills/../../../docs/skill-design-guidelines.md",
                     "../rules/../../docs/skill-design-guidelines.md", "../../docs/skill-design-guidelines.md"):
            self.assertEqual(m.read_reference(path)["content"], guideline, path)
        for bad in ("../../docs", "../../docs/native-routing.md", "../../docs/third-party-notices.md",
                    "../../docs/skill-design-guidelines.md/../native-routing.md",
                    "../../docs/skill-design-guidelines.md/../../README.md",
                    "../../docs/skill-design-guidelines.md.bak", "../../docs/skill-design-guidelines.md/x"):
            with self.subTest(path=bad), self.assertRaisesRegex(ValueError, "outside|No such file"):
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

    def test_every_hint_keeps_its_condition(self):
        m.load()
        gated = {n for n, row in d.C["skills"].items() if "opt_in" in row or row["mode"] == "explicit_only"}
        affected = 0
        for query in [q for _, _, q in data()["holdout"]]:
            wanted = {c["id"] for u in d.plan(query, suggest=True).get("units", [])
                      for c in u.get("candidates", [])} & gated
            if not wanted:
                continue
            affected += 1
            shown = {n: t for h in m.route(query)["keyword_hints"] for n, t in h.get("conditions", {}).items()}
            self.assertLessEqual(wanted, set(shown), query)
            self.assertTrue(all(t.startswith("Only when") for t in shown.values()))
        self.assertGreaterEqual(affected, 10)
        # A request that does ask keeps the selection, with its condition.
        asked = m.route("Use $pick-ui-library to choose a frontend library")["keyword_hints"][0]
        self.assertEqual((asked["status"], asked["specialist"]), ("match", "pick-ui-library"))
        self.assertIn("pick-ui-library", asked["conditions"])
        listed = {s["id"]: s.get("condition") for s in m.get_skill("uiforge")["specialists"]}
        self.assertIn("authorize", listed["pick-ui-library"])
        self.assertIsNone(listed["color-expert"])

    def test_hints_can_be_left_out(self):
        full = m.route("Fix contrast. Do not use uiforge.")
        bare = m.route("Fix contrast. Do not use uiforge.", include_hints=False)
        self.assertNotIn("keyword_hints", bare)
        self.assertEqual((bare["matrix"], bare["constraints"]), (full["matrix"], full["constraints"]))
        self.assertIn('lane="software"', bare["next"])

    def test_omitted_lane_keeps_software_safeguards(self):
        software = m.get_skill("color-expert", "software")
        omitted = m.get_skill("color-expert")
        self.assertEqual(omitted["content"], software["content"])
        self.assertIn("lane", omitted["lane_notice"])
        self.assertNotIn("lane_notice", software)
        domain = m.get_skill("color-expert", "domain")
        self.assertNotIn(d.LIFECYCLE, {c["key"] for c in domain["content"]})
        state = m.get_skill("color-expert", "domain", reuse_state={})["state"]
        # Bare resets and an old client that drops the lane after a domain call get everything.
        for reset in ({}, {"context_lost": True}, state):
            with self.subTest(reset=reset):
                self.assertEqual(m.get_skill("color-expert", reuse_state=reset)["content"], software["content"])

    def test_owner_get_reads_each_source_once(self):
        read_text, seen = Path.read_text, []

        def counting(path, *args, **kwargs):
            seen.append(path)
            return read_text(path, *args, **kwargs)

        with patch.object(Path, "read_text", counting):
            owner = m.get_skill("uiforge", "software")
        self.assertEqual(sorted(seen), sorted(set(seen)))
        self.assertTrue(all(s["description"] for s in owner["specialists"]))
        # Verification is per request: a source that changes afterwards still fails closed.
        changed = lambda path, *a, **k: read_text(path, *a, **k) + ("x" if path.name == "SKILL.md" else "")
        with patch.object(Path, "read_text", changed), self.assertRaisesRegex(ValueError, "stale source"):
            m.get_skill("uiforge", "software")

    def pages(self, path, **first):
        """Follow next_offset to the end, checking the size of every page."""
        page = m.read_reference(path, **first)
        parts = [page]
        while page["next_offset"] is not None:
            self.assertLessEqual(m.wire_bytes(page["content"]), m.PAGE_BYTES)
            page = m.read_reference(path, offset=page["next_offset"])
            parts.append(page)
        self.assertLessEqual(m.wire_bytes(page["content"]), m.PAGE_BYTES)
        return parts

    def test_large_references_page_back_to_the_exact_file(self):
        long_line = "a\u00e9\u4e2d\U0001f600\"\\\x01" * 157_143  # 1.1 million characters, one line
        self.assertGreater(len(long_line), 1_100_000)
        mixed = "first\r\n" + "\u4e2d" * 100_000 + "\r\nlast\n"
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            (root / "long.md").write_bytes(long_line.encode())
            (root / "mixed.md").write_bytes(mixed.encode())
            with patch.object(m, "SKILLS", root), patch.object(m, "READABLE", (root,)):
                for name, text in (("long.md", long_line), ("mixed.md", mixed)):
                    parts = self.pages(name)
                    self.assertEqual("".join(p["content"] for p in parts), text, name)
                    self.assertGreater(len(parts), 1)
                partial = m.read_reference("long.md")
                self.assertIsNone(partial["next_line"])
                self.assertIn("offset=next_offset", partial["note"])
                # An old client following next_line always moves forward.
                self.assertEqual(m.read_reference("mixed.md")["next_line"], 2)
                self.assertEqual(m.read_reference("mixed.md", start_line=2)["next_line"], 3)
                self.assertEqual(m.read_reference("mixed.md", start_line=3)["content"], "last\n")
        for path in ("UIForge/ui-craft/scripts/data/font-index.json", "UIForge/ui-ux-pro-max/data/google-fonts.csv"):
            whole = (m.SKILLS / path).read_text(encoding="utf-8-sig")
            parts = self.pages(path, max_lines=2000)
            self.assertEqual("".join(p["content"] for p in parts).replace("\r\n", "\n"), whole, path)
        with self.assertRaises(ValueError):
            m.read_reference("UIForge/color-expert/SKILL.md", offset=-1)

    def test_search_matches_ids_and_summaries_only(self):
        self.assertEqual(m.search("color-expert")["results"][0]["id"], "color-expert")
        self.assertIn("color-expert", [r["id"] for r in m.search("contrast colour palette")["results"]])
        self.assertEqual(m.search("zxqv")["status"], "unavailable")
        self.assertIn("does not read section text", m.search.__doc__)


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

        with TestClient(m.http_app(), base_url="https://example.com") as client:
            reply = self.call(client, "get_skill", name="uiforge")
        self.assertEqual(reply.status_code, 200, reply.text)
        self.assertEqual(reply.json()["result"]["structuredContent"]["status"], "match")

    HEADERS = {"Accept": "application/json, text/event-stream"}
    VERSION = "2026-07-28"

    def post(self, client, method, params=None, **headers):
        """A current-protocol request: version and routing headers, and per-request metadata."""
        params = (params or {}) | {"_meta": {
            "io.modelcontextprotocol/protocolVersion": self.VERSION,
            "io.modelcontextprotocol/clientCapabilities": {},
            "io.modelcontextprotocol/clientInfo": {"name": "t", "version": "1"},
        }}
        routing = {"MCP-Protocol-Version": self.VERSION, "Mcp-Method": method}
        if method == "tools/call":
            routing["Mcp-Name"] = params["name"]
        return client.post("/mcp", json={"jsonrpc": "2.0", "id": 1, "method": method, "params": params},
                           headers=self.HEADERS | routing | headers)

    def call(self, client, name, /, **arguments):
        return self.post(client, "tools/call", {"name": name, "arguments": arguments})

    def test_lane_on_the_wire(self):
        from starlette.testclient import TestClient

        with TestClient(m.http_app(), base_url="https://example.com") as client:
            schema = next(t for t in self.post(client, "tools/list").json()["result"]["tools"]
                          if t["name"] == "get_skill")["inputSchema"]
            self.assertEqual(schema["required"], ["name", "lane"])
            self.assertEqual(schema["properties"]["lane"]["enum"], ["domain", "software"])

            def keys(**arguments):
                found = self.call(client, "get_skill", name="color-expert", **arguments).json()["result"]
                self.assertFalse(found["isError"], found)
                return found["structuredContent"]

            lifecycle = lambda found: d.LIFECYCLE_REFERENCE in {c["key"] for c in found["content"]}
            omitted = keys()
            self.assertTrue(lifecycle(omitted) and omitted["lane_notice"])
            self.assertTrue(lifecycle(keys(lane="software")))
            self.assertFalse(lifecycle(keys(lane="domain")))
            state = keys(lane="domain", reuse_state={})["state"]
            self.assertTrue(lifecycle(keys(lane="software", reuse_state=state | {"scope_changed": True})))
            self.assertTrue(lifecycle(keys(reuse_state={})))
            self.assertTrue(lifecycle(keys(reuse_state=state)))

    def test_origin_is_validated(self):
        from starlette.testclient import TestClient

        with TestClient(m.http_app(), base_url="https://example.com") as client:
            self.assertEqual(self.post(client, "tools/list").status_code, 200)
            for origin in ("https://devforge.affan.co.in", "http://localhost:6274", "http://127.0.0.1:3000",
                           "http://localhost"):
                self.assertEqual(self.post(client, "tools/list", Origin=origin).status_code, 200, origin)
            for origin in ("https://unrelated.example", "null", "https://devforge.affan.co.in.evil.example",
                           "http://localhost.evil.example:80"):
                self.assertEqual(self.post(client, "tools/list", Origin=origin).status_code, 403, origin)

    def test_rate_limit_is_shared_through_the_store(self):
        from starlette.testclient import TestClient

        with tempfile.TemporaryDirectory() as folder, patch.object(m.time, "time", return_value=1_000_000):
            file = str(Path(folder) / "hits.db")
            first = m.http_app(m.SQLiteStore(file), limit=3)
            with patch.dict("os.environ", {"DEVFORGE_RATE_DB": file, "DEVFORGE_RATE_LIMIT": "3"}):
                second = m.http_app()
            with TestClient(first, base_url="https://example.com") as a, \
                    TestClient(second, base_url="https://example.com") as b:
                codes = [self.post(client, "tools/list").status_code for client in (a, b, a, b, a)]
                self.assertEqual(codes, [200, 200, 200, 429, 429])
                self.assertEqual(self.post(b, "tools/list").headers["retry-after"], "20")
                self.assertEqual(a.get("/mcp").status_code, 200)  # the browser page is not a tool call
        # Without a configured store nothing is limited, and nothing claims to be.
        with patch.dict("os.environ", {"DEVFORGE_RATE_LIMIT": "1"}):
            with TestClient(m.http_app(), base_url="https://example.com") as client:
                self.assertEqual([self.post(client, "tools/list").status_code for _ in range(3)], [200] * 3)

    def test_unknown_tools_and_non_integers(self):
        from starlette.testclient import TestClient

        with TestClient(m.http_app(), base_url="https://example.com") as client:
            reply = self.call(client, "no_such_tool").json()
            self.assertEqual(reply["error"]["code"], -32602)
            self.assertNotIn("result", reply)
            path = "UIForge/color-expert/SKILL.md"
            for bad in ("5", True, 2.5):
                for name, arguments in (("search", {"query": "x", "limit": bad}),
                                        ("read_reference", {"path": path, "start_line": bad}),
                                        ("read_reference", {"path": path, "max_lines": bad}),
                                        ("read_reference", {"path": path, "offset": bad})):
                    with self.subTest(arguments=arguments):
                        result = self.call(client, name, **arguments).json()["result"]
                        self.assertTrue(result["isError"], result)
            for name, arguments in (("search", {"query": "x", "limit": 26}),
                                    ("read_reference", {"path": path, "offset": -1}),
                                    ("read_reference", {"path": "x" * 60_000})):
                result = self.call(client, name, **arguments)
                self.assertTrue(result.json()["result"]["isError"])
                self.assertLess(len(result.content), 2_000)
            tools = {t["name"]: t["inputSchema"]["properties"]
                     for t in self.post(client, "tools/list").json()["result"]["tools"]}
            self.assertEqual((tools["search"]["limit"]["minimum"], tools["search"]["limit"]["maximum"]), (1, 25))
            self.assertEqual(tools["search"]["query"]["maxLength"], m.MAX_QUERY)
            self.assertEqual(tools["read_reference"]["offset"]["minimum"], 0)

        async def over_stdio():
            from mcp import Client, MCPError, StdioServerParameters

            async with Client(StdioServerParameters(command=sys.executable, args=[m.__file__])) as client:
                with self.assertRaises(MCPError) as caught:
                    await client.call_tool("no_such_tool", {})
                return caught.exception.error.code

        self.assertEqual(asyncio.run(over_stdio()), -32602)

    def test_current_protocol_discovery_and_headers(self):
        from starlette.testclient import TestClient

        with TestClient(m.http_app(), base_url="https://example.com") as client:
            found = self.post(client, "server/discover").json()["result"]
            self.assertEqual(found["resultType"], "complete")
            self.assertIn(self.VERSION, found["supportedVersions"])
            self.assertEqual(found["instructions"], m.INSTRUCTIONS)
            listed = self.post(client, "tools/list").json()["result"]
            self.assertEqual({t["name"] for t in listed["tools"]}, {"route", "get_skill", "search", "read_reference"})
            search = {"name": "search", "arguments": {"query": "color-expert"}}
            self.assertEqual(self.post(client, "tools/call", search).json()["result"]["resultType"], "complete")
            for headers, code in (({"Mcp-Method": "tools/list"}, -32020), ({"Mcp-Name": "route"}, -32020),
                                  ({"MCP-Protocol-Version": "2099-01-01"}, -32020)):
                with self.subTest(headers=headers):
                    reply = self.post(client, "tools/call", search, **headers)
                    self.assertEqual((reply.status_code, reply.json()["error"]["code"]), (400, code), reply.text)
            # The header and the request's own metadata agree on a version the server does not speak.
            with patch.object(Protocol, "VERSION", "2099-01-01"):
                reply = self.post(client, "tools/call", search)
            self.assertEqual((reply.status_code, reply.json()["error"]["code"]), (400, -32022), reply.text)

    def test_legacy_protocol_is_guarded_too(self):
        from starlette.testclient import TestClient

        version = "2025-11-25"
        with TestClient(m.http_app(), base_url="https://example.com") as client:
            def send(method, params, **headers):
                return client.post("/mcp", json={"jsonrpc": "2.0", "id": 1, "method": method, "params": params},
                                   headers=self.HEADERS | {"MCP-Protocol-Version": version} | headers)

            started = send("initialize", {"protocolVersion": version, "capabilities": {},
                                          "clientInfo": {"name": "t", "version": "1"}})
            self.assertEqual(started.json()["result"]["protocolVersion"], version)
            call = {"name": "get_skill", "arguments": {"name": "color-expert"}}
            self.assertIn("lane_notice", send("tools/call", call).json()["result"]["structuredContent"])
            self.assertEqual(send("tools/call", {"name": "no_such_tool"}).json()["error"]["code"], -32602)
            self.assertEqual(send("tools/call", call, Origin="https://unrelated.example").status_code, 403)

    def test_resets_return_the_full_fresh_response_on_any_instance(self):
        from starlette.testclient import TestClient

        with TestClient(m.http_app(), base_url="https://example.com") as one, \
                TestClient(m.http_app(), base_url="https://example.com") as other:
            def get(client, **arguments):
                found = self.call(client, "get_skill", name="color-expert", **arguments).json()["result"]
                self.assertFalse(found["isError"], found)
                found["structuredContent"].pop("lane_notice", None)
                return found["structuredContent"]

            fresh = {lane: get(one, lane=lane, reuse_state={}) for lane in ("software", "domain")}
            software, domain = fresh["software"]["state"], fresh["domain"]["state"]
            # State from one instance is honoured by another.
            self.assertEqual(get(other, lane="software", reuse_state=software)["content"], [])
            for arguments, lane in (
                ({"reuse_state": {}}, "software"),
                ({"reuse_state": software | {"context_lost": True}}, "software"),
                ({"lane": "software", "reuse_state": software | {"scope_changed": True}}, "software"),
                ({"lane": "software", "reuse_state": software | {"project_changed": True}}, "software"),
                ({"lane": "software", "reuse_state": domain}, "software"),
                ({"reuse_state": domain}, "software"),
                ({"lane": "domain", "reuse_state": software}, "domain"),
            ):
                with self.subTest(arguments=arguments):
                    self.assertEqual(get(other, **arguments), fresh[lane])

    def test_wire_responses_stay_under_the_cap(self):
        from starlette.testclient import TestClient

        m.load()
        with TestClient(m.http_app(), base_url="https://example.com") as client:
            def check(name, /, **arguments):
                reply = self.call(client, name, **arguments)
                self.assertLessEqual(len(reply.content), m.MAX_RESPONSE_BYTES, (name, arguments))
                result = reply.json()["result"]
                self.assertFalse(result["isError"], (name, arguments, result["content"][0]["text"][:200]))
                return result["structuredContent"]

            for skill in d.C["skills"]:
                check("get_skill", name=skill, lane="software", reuse_state={})
                for section in d.verified_source(skill)[0]["sections"]:
                    check("get_skill", name=skill, lane="software", section=section, reuse_state={})
            check("route", request=";".join(["review the design"] * 64))
            check("search", query="design review audit", limit=25)
            # The largest files in the corpus, paged exactly as a client would.
            for path in sorted((p for p in m.SKILLS.rglob("*") if p.suffix in (".md", ".json", ".csv")),
                               key=lambda p: -p.stat().st_size)[:4]:
                relative = path.relative_to(m.SKILLS).as_posix()
                page = check("read_reference", path=relative, max_lines=2000)
                parts = [page["content"]]
                while page["next_offset"] is not None:
                    page = check("read_reference", path=relative, offset=page["next_offset"])
                    parts.append(page["content"])
                self.assertEqual("".join(parts), path.read_bytes().decode("utf-8-sig"), relative)
            with patch.object(m, "MAX_RESPONSE_BYTES", 2_000):
                refused = self.call(client, "route", request="Fix contrast").json()["result"]
                self.assertTrue(refused["isError"])
                self.assertIn("would exceed", refused["content"][0]["text"])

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
            with patch.object(Path, "read_bytes", side_effect=PermissionError(13, "Permission denied", secret)):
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
