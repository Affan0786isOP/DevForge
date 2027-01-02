"""A download server must not be able to run commands through the Windows launcher's messages."""
import http.server
import os
import pathlib
import subprocess
import tempfile
import threading
import unittest

LAUNCHER = pathlib.Path(__file__).resolve().parent / "impeccable.cmd"
# Harmless payloads: each would only create a marker file if cmd parsed it.
PAYLOADS = ('/a"),do,echo,x>pwned&rem,"', '/a");do;(echo,x>pwned)&rem;("')


@unittest.skipUnless(os.name == "nt", "cmd.exe launcher")
class LauncherRedirect(unittest.TestCase):
    def run_launcher(self, payload, final_status):
        class Handler(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                if "engine-v" in self.path:
                    self.send_response(302)
                    self.send_header("Location", f"http://127.0.0.1:{self.server.server_port}{payload}")
                    self.end_headers()
                    return
                self.send_response(final_status)
                self.send_header("Content-Length", "5")
                self.end_headers()
                self.wfile.write(b"bogus")

            def log_message(self, *args):
                pass

        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            with tempfile.TemporaryDirectory() as work:
                env = {k: v for k, v in os.environ.items() if not k.upper().startswith("IMPECCABLE")}
                env.update(IMPECCABLE_HOME=str(pathlib.Path(work) / "home"), DEVFORGE_IMPECCABLE_ALLOW_DOWNLOAD="1",
                           IMPECCABLE_DOWNLOAD_BASE=f"http://127.0.0.1:{server.server_port}", NO_PROXY="127.0.0.1")
                done = subprocess.run(["cmd.exe", "/d", "/c", str(LAUNCHER), "--version"], cwd=work, env=env,
                                      capture_output=True, text=True, timeout=120)
                return done, (pathlib.Path(work) / "pwned").exists()
        finally:
            server.shutdown()
            server.server_close()

    def test_redirect_target_is_never_executed(self):
        for final_status, message in ((200, "checksum mismatch"), (503, "is failing right now (HTTP 503)")):
            for payload in PAYLOADS:
                with self.subTest(status=final_status, payload=payload):
                    done, executed = self.run_launcher(payload, final_status)
                    self.assertFalse(executed)
                    self.assertEqual(done.returncode, 127)
                    self.assertIn(message, done.stderr)


if __name__ == "__main__":
    unittest.main()
