"""Check the colour values prescribed in references/tokens.md against WCAG contrast."""
import pathlib, re, unittest

DOC = (pathlib.Path(__file__).resolve().parent.parent / "references" / "tokens.md").read_text(encoding="utf-8")


def luminance(value):
    channels = [int(value[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    channels = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * channels[0] + 0.7152 * channels[1] + 0.0722 * channels[2]


def contrast(a, b):
    low, high = sorted([luminance(a), luminance(b)])
    return (high + 0.05) / (low + 0.05)


def ramps(heading):
    table = DOC.split(f"### {heading}\n\n", 1)[1].split("\n\n", 1)[0]
    rows = [[c.strip() for c in line.strip("|").split("|")] for line in table.splitlines()]
    return [dict(zip((r[0] for r in rows[2:]), column)) for column in list(zip(*rows[2:]))[1:]]


class TokenContrast(unittest.TestCase):
    def test_ramps_and_semantic_colours(self):
        semantic = re.search(r"positive (#\w+) on dark and (#\w+) on light, negative (#\w+) on dark and (#\w+) on light", DOC)
        self.assertIsNotNone(semantic)
        positive_dark, positive_light, negative_dark, negative_light = semantic.groups()
        for heading, extra in (("Dark", (positive_dark, negative_dark)), ("Light", (positive_light, negative_light))):
            self.assertTrue(ramps(heading))
            for ramp in ramps(heading):
                surfaces = [v for k, v in ramp.items() if k.startswith(("Page", "Card", "Raised", "Deepest"))]
                self.assertGreaterEqual(len(surfaces), 3)
                for surface in surfaces:
                    with self.subTest(theme=heading, surface=surface):
                        for role in ("Primary text", "Secondary text", "Muted text and icons"):
                            self.assertGreaterEqual(contrast(ramp[role], surface), 4.5, role)
                        for colour in extra:
                            self.assertGreaterEqual(contrast(colour, surface), 4.5, colour)
                        self.assertGreaterEqual(contrast(ramp["Input border"], surface), 3)


if __name__ == "__main__":
    unittest.main()
