"""Runtime smoke tests for DemoForge's vendored FFmpeg integration.

CI installs FFmpeg/ffprobe and runs this against a generated, disposable fixture.
The upstream source tree is exercised through its supported scripts; the final
DemoForge MP4 remains read-only and HyperFrames remains the renderer.
"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
DEMOFORGE = ROOT / ".agent" / "skills" / "DemoForge"
UPSTREAM_SCRIPTS = DEMOFORGE / "references" / "ffmpeg" / "upstream" / "scripts"


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),
                     "FFmpeg and ffprobe are required for this integration smoke test")
class FFmpegIntegrationSmokeTests(unittest.TestCase):
    def run_tool(self, script, *args):
        completed = subprocess.run(
            [sys.executable, str(UPSTREAM_SCRIPTS / script), *map(str, args)],
            capture_output=True,
            text=True,
            timeout=90,
            check=False,
        )
        self.assertEqual(
            completed.returncode,
            0,
            f"{script} failed (exit {completed.returncode}):\n"
            f"stdout:\n{completed.stdout[-3000:]}\nstderr:\n{completed.stderr[-3000:]}",
        )
        return completed

    def test_probe_contact_sheet_and_loudness_measurement(self):
        with tempfile.TemporaryDirectory(prefix="demoforge-ffmpeg-smoke-") as tmp:
            root = Path(tmp)
            source = root / "fixture.mp4"
            contact_sheet = root / "qa" / "contact-sheet.png"
            contact_sheet.parent.mkdir(parents=True)

            # Fixture setup only: all inspection runs through the vendored tools.
            generated = subprocess.run(
                [
                    shutil.which("ffmpeg"), "-hide_banner", "-loglevel", "error",
                    "-f", "lavfi", "-i",
                    "testsrc2=size=320x240:rate=24:duration=2",
                    "-f", "lavfi", "-i",
                    "sine=frequency=1000:sample_rate=48000:duration=2",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-shortest", "-movflags", "+faststart",
                    str(source),
                ],
                capture_output=True,
                text=True,
                timeout=90,
                check=False,
            )
            self.assertEqual(
                generated.returncode,
                0,
                f"Could not create FFmpeg smoke fixture: {generated.stderr[-3000:]}",
            )
            self.assertGreater(source.stat().st_size, 0)

            probed = self.run_tool("probe.py", source, "--json")
            payload = json.loads(probed.stdout)
            summary = json.dumps(payload).lower()
            self.assertIn("h264", summary)
            self.assertIn("audio", summary)
            self.assertIn("video", summary)

            self.run_tool(
                "look.py", source, "--tiles", "2x2", "--width", "640",
                "-o", contact_sheet,
            )
            self.assertTrue(contact_sheet.is_file(), "look.py did not create its contact sheet")
            self.assertEqual(
                contact_sheet.read_bytes()[:8],
                b"\x89PNG\r\n\x1a\n",
                "look.py output is not a PNG",
            )

            poster = root / "qa" / "selected-frame.jpg"
            self.run_tool("look.py", source, "--at", "1", "--width", "320", "--no-timecode", "-o", poster)
            still = json.loads(self.run_tool("probe.py", poster, "--json").stdout)
            self.assertIn("mjpeg", json.dumps(still).lower())
            self.assertTrue(poster.read_bytes().startswith(b"\xff\xd8"))

            measured = self.run_tool("loudness.py", source, "--measure-only", "--json")
            self.assertTrue(measured.stdout.strip() or measured.stderr.strip(),
                            "loudness.py returned no measurement output")

    def test_documented_direct_edit_commands_keep_frame_counts(self):
        """Run the trim, mute and reframe lines exactly as DemoForge documents them."""
        entry = (DEMOFORGE / "SKILL.md").read_text(encoding="utf-8")
        commands = re.findall(r"^python <scripts>/(\S+) in\.mp4 (.*?) -o (\S+) --json-brief$",
                              entry, re.MULTILINE)
        expected = {  # output: (frames, width, height, audio streams)
            "trimmed.mp4": (75, 320, 180, 1),
            "muted.mp4": (300, 320, 180, 0),
            "vertical.mp4": (300, 1080, 1920, 1),
        }
        self.assertEqual({output for _, _, output in commands}, set(expected))
        with tempfile.TemporaryDirectory(prefix="demoforge-direct-edit-") as tmp:
            source = Path(tmp) / "in.mp4"
            # One keyframe only, so a stream-copy trim at 4.5 s would lose frames.
            subprocess.run(
                [shutil.which("ffmpeg"), "-hide_banner", "-loglevel", "error",
                 "-f", "lavfi", "-i", "testsrc2=size=320x180:rate=30:duration=10",
                 "-f", "lavfi", "-i", "sine=frequency=440:duration=10",
                 "-c:v", "libx264", "-g", "600", "-pix_fmt", "yuv420p",
                 "-c:a", "aac", "-shortest", str(source)],
                check=True, timeout=90,
            )
            original = source.read_bytes()
            for script, flags, output in commands:
                with self.subTest(output=output):
                    target = Path(tmp) / output
                    self.run_tool(script, source, *flags.split(), "-o", target, "--json-brief")
                    streams = json.loads(subprocess.run(
                        [shutil.which("ffprobe"), "-v", "error", "-count_frames", "-show_streams",
                         "-of", "json", str(target)],
                        check=True, capture_output=True, text=True, timeout=90,
                    ).stdout)["streams"]
                    video = next(s for s in streams if s["codec_type"] == "video")
                    audio = [s for s in streams if s["codec_type"] == "audio"]
                    self.assertEqual(
                        (int(video["nb_read_frames"]), video["width"], video["height"], len(audio)),
                        expected[output],
                    )
            self.assertEqual(source.read_bytes(), original, "a direct edit changed the source")

    @unittest.skipUnless((ROOT / "claude/skills/demoforge").is_dir(), "Claude mirror has not been generated")
    def test_local_wrapper_and_smoke_test_match_claude_mirror(self):
        pairs = (
            (
                DEMOFORGE / "references" / "ffmpeg" / "SKILL.md",
                ROOT / "claude" / "skills" / "demoforge" / "references" / "ffmpeg" / "SKILL.md",
            ),
            (
                Path(__file__),
                ROOT / "claude" / "skills" / "demoforge" / "scripts" / "test_ffmpeg_integration.py",
            ),
        )
        for canonical, mirror in pairs:
            with self.subTest(path=str(canonical.relative_to(ROOT))):
                self.assertEqual(canonical.read_bytes(), mirror.read_bytes())


if __name__ == "__main__":
    unittest.main()
