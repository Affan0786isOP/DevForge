"""The image commands in seo-images must work on Windows and keep AI provenance."""
import re
import shlex
import shutil
import subprocess
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

SEO = Path(__file__).resolve().parents[1]
DOCS = [
    SEO / "seo-images" / "SKILL.md",
    SEO / "seo-images" / "references" / "image-generation.md",
    SEO / "seo-image-gen" / "SKILL.md",
]
LABEL = "https://cv.iptc.org/newscodes/digitalsourcetype/trainedAlgorithmicMedia"


def commands(text):
    """Commands from bash blocks, with continuation lines joined."""
    for block in re.findall(r"(?ms)^ *```bash\n(.*?)^ *```", text):
        for line in block.replace("\\\n", " ").splitlines():
            if line.strip() and not line.strip().startswith("#"):
                yield line.strip()


class ImageCommandTextTest(unittest.TestCase):
    def test_no_command_that_breaks_on_windows(self):
        for path in DOCS:
            text = path.read_text(encoding="utf-8")
            with self.subTest(path=path.name):
                # Windows ships convert.exe, a volume converter.
                self.assertNotRegex(text, r"(?m)(^|`)\s*convert\s+\S")
                # The Windows cwebp build drops XMP, so it is not the recommended encoder.
                self.assertFalse([c for c in commands(text) if c.startswith("cwebp")])
                self.assertNotIn("sudo apt", text)
                self.assertNotIn("-set IPTC:", text)


@unittest.skipUnless(shutil.which("magick") and shutil.which("exiftool"), "needs magick and exiftool")
class ImageCommandRunTest(unittest.TestCase):
    def run_in(self, cwd, *args):
        result = subprocess.run(
            [shutil.which(args[0]), *args[1:]], cwd=cwd, capture_output=True, text=True, timeout=120
        )
        self.assertEqual(result.returncode, 0, f"{args}: {result.stderr}")
        return result.stdout.strip()

    def label(self, cwd, name):
        return self.run_in(cwd, "exiftool", "-s3", "-XMP-iptcExt:DigitalSourceType", name)

    def test_documented_conversions_keep_the_ai_label_and_never_upscale(self):
        text = DOCS[0].read_text(encoding="utf-8")
        conversions = [c for c in commands(text) if c.startswith("magick input.jpg")]
        self.assertGreaterEqual(len(conversions), 5)
        with TemporaryDirectory() as work:
            self.run_in(work, "magick", "-size", "301x201", "xc:red", "input.jpg")
            self.run_in(work, "exiftool", "-q", "-overwrite_original",
                        f"-XMP-iptcExt:DigitalSourceType={LABEL}", "input.jpg")
            for command in conversions:
                args = shlex.split(command)
                self.run_in(work, *args)
                out = args[-1]
                with self.subTest(out=out):
                    self.assertEqual(self.label(work, out), LABEL)
                    width = int(self.run_in(work, "magick", "identify", "-format", "%w", out))
                    self.assertLessEqual(width, 301)

    def test_avif_keeps_transparency(self):
        with TemporaryDirectory() as work:
            self.run_in(work, "magick", "-size", "40x40", "xc:none", "input.jpg.png")
            self.run_in(work, "magick", "input.jpg.png", "-quality", "60", "out.avif")
            channels = self.run_in(work, "magick", "identify", "-format", "%[channels]", "out.avif")
            self.assertIn("a", channels.split()[0].replace("gray", ""))

    def test_documented_webp_metadata_is_written(self):
        text = DOCS[0].read_text(encoding="utf-8")
        write, = [c for c in commands(text) if c.startswith("exiftool") and c.endswith(" image.webp")
                  and "-XMP-dc:Creator=" in c]
        with TemporaryDirectory() as work:
            self.run_in(work, "magick", "-size", "40x40", "xc:red", "image.webp")
            self.run_in(work, *shlex.split(write))
            creator = self.run_in(work, "exiftool", "-s3", "-XMP-dc:Creator", "image.webp")
            self.assertEqual(creator, "Brand Name Photography")


if __name__ == "__main__":
    unittest.main()
