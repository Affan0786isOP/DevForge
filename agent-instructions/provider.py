"""Read subscription windows through local provider interfaces. No chat prompts."""

import json
import os
import subprocess
import threading
from pathlib import Path


def codex(home):
    base = Path(os.environ["APPDATA"]) / "npm/node_modules/@openai/codex/node_modules"
    exe = next(base.glob("*/codex-win32-x64/vendor/*/bin/codex.exe"))
    p = subprocess.Popen(
        [exe, "app-server"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
        encoding="utf8",
        env={**os.environ, "CODEX_HOME": str(home)},
    )
    t = threading.Timer(23, p.kill)
    t.start()
    try:

        def send(method, params, i=None):
            msg = dict(method=method, params=params)
            if i:
                msg["id"] = i
            p.stdin.write(json.dumps(msg) + "\n")
            p.stdin.flush()

        send(
            "initialize",
            dict(
                clientInfo=dict(name="forge_usage", version="1.0", title="Forge usage")
            ),
            1,
        )
        results = {}
        for line in p.stdout:
            d = json.loads(line)
            if d.get("id") == 1:
                send("initialized", {})
                send("account/rateLimits/read", {}, 2)
                send("account/read", {"refreshToken": False}, 3)
            if d.get("id") in (2, 3):
                results[d["id"]] = d.get("result", {})
                if len(results) == 2:
                    break
        return results
    finally:
        try:
            p.stdin.close()
        finally:
            t.cancel()
            try:
                p.wait(2)
            except subprocess.TimeoutExpired:
                p.kill()
                p.wait()
            finally:
                p.stdout.close()
