"""Every font-size clamp() in this skill must let browser zoom enlarge the text (WCAG 1.4.4)."""
import pathlib, re, unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
CLAMP = re.compile(r"font-size:[ `]*clamp\(([\d.]+)rem, ([\d.]+rem \+ )?[\d.]+vw, ([\d.]+)rem\)")


class FluidType(unittest.TestCase):
    def test_font_size_clamps(self):
        found = 0
        for path in ROOT.rglob("*.md"):
            text = path.read_text(encoding="utf-8")
            clamps = CLAMP.findall(text)
            self.assertEqual(len(clamps), len(re.findall(r"font-size:[ `]*clamp\(", text)), path.name)
            for low, rem_term, high in clamps:
                found += 1
                with self.subTest(file=path.name, clamp=(low, high)):
                    self.assertTrue(rem_term, "middle value needs a rem term")
                    self.assertLessEqual(float(high), 2.5 * float(low))
        self.assertTrue(found)


if __name__ == "__main__":
    unittest.main()
