import asyncio
import importlib.util
import sys
import unittest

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


@unittest.skipUnless(importlib.util.find_spec("mcp"), "optional MCP SDK is not installed")
class Protocol(unittest.TestCase):
    def test_stdio_session(self):
        from mcp import Client, StdioServerParameters

        async def session():
            command = StdioServerParameters(command=sys.executable, args=[m.__file__])
            async with Client(command) as client:
                tools = (await client.list_tools()).tools
                loaded = await client.call_tool("get_skill", {"name": "uiforge", "lane": "software"})
                refused = await client.call_tool("read_reference", {"path": "../../README.md"})
                return tools, loaded, refused

        tools, loaded, refused = asyncio.run(session())
        self.assertEqual({t.name for t in tools}, {"route", "get_skill", "search", "read_reference"})
        self.assertTrue(all(t.annotations.read_only_hint for t in tools))
        self.assertEqual(loaded.structured_content["status"], "match")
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


if __name__ == "__main__":
    unittest.main()
