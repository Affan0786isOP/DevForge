# Launch recipes by host

Read [the guide](../SKILL.md) first: get approval before any launch below. Paths
are relative to the `visual-companion` directory.

**Claude Code:**
```bash
# Default mode works — the script backgrounds the server itself.
bash scripts/start-server.sh --project-dir /path/to/project --open
```

On Windows, the script auto-detects and switches to foreground mode (which blocks the tool call). Use `run_in_background: true` on the Bash tool call so the server survives across conversation turns, then read `$STATE_DIR/server-info` on the next turn to get the URL and port.

**Codex:**
```bash
# Codex reaps background processes. The script auto-detects CODEX_CI and
# switches to foreground mode. Run it normally — no extra flags needed.
bash scripts/start-server.sh --project-dir /path/to/project --open
```

**Gemini CLI:**
```bash
# Use --foreground and set is_background: true on your shell tool call
# so the process survives across turns
bash scripts/start-server.sh --project-dir /path/to/project --open --foreground
```

**Copilot CLI:**
```bash
# Start it with Copilot CLI's non-blocking/background shell mechanism so the
# server survives across turns. Keep --foreground so the harness, not the
# script, owns backgrounding. The launcher is a .sh, so invoke it via bash
# (on Windows, call Git Bash's bash.exe from the PowerShell tool).
bash scripts/start-server.sh --project-dir /path/to/project --open --foreground
```

**Cursor:**
```bash
# Cursor reaps detached processes. The script auto-detects Cursor and switches
# to foreground mode. Set block_until_ms: 0 on the Shell tool call so the
# server survives across turns, then read <project>/.superpowers/brainstorm/<session>/state/server-info
# on the next turn (or capture server-started JSON if already emitted) for url, screen_dir, and state_dir.
bash scripts/start-server.sh --project-dir /path/to/project --open
```

**Other environments:** The server must keep running in the background across conversation turns. If your environment reaps detached processes, use `--foreground` and launch the command with your platform's background execution mechanism.

## Remote or containerized hosts

If the URL is unreachable from your browser (common in remote/containerized setups), obtain explicit approval before binding a non-loopback host:

```bash
bash scripts/start-server.sh \
  --project-dir /path/to/project \
  --host 0.0.0.0 \
  --url-host localhost
```

Use `--url-host` to control what hostname is printed in the returned URL JSON.
