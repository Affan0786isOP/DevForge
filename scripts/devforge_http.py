"""Vercel entrypoint for the hosted MCP server. See docs/native-routing.md."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from devforge_mcp import http_app

app = http_app()
