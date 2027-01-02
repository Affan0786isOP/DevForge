"""Measure every colour that the dark-mode engineering references tell agents to copy."""
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'scripts'))
from colors import contrast

REFS = ROOT.parent/'dark-mode-engineering'/'references'
SURFACES = ('surface-page', 'surface-raised', 'surface-overlay')
HEX = r'#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b'


def blocks(name):
    return re.findall(r'^\s*```\w*\n(.*?)^\s*```', (REFS/name).read_text(encoding='utf-8'), re.M | re.S)


def tokens():
    css = ''.join(blocks('design.md'))
    primitive = dict(re.findall(r'--([\w-]+): (#[0-9a-f]{6});', css))
    themes = {'light': {}, 'dark': {}}
    for name, light, dark in re.findall(r'--([\w-]+): light-dark\(var\(--([\w-]+)\), var\(--([\w-]+)\)\);', css):
        themes['light'][name], themes['dark'][name] = primitive[light], primitive[dark]
    return primitive, themes


class TestDarkModeExamples(unittest.TestCase):
    def test_every_colour_is_a_measured_token(self):
        primitive, _ = tokens()
        for name in ('design.md', 'implementation.md'):
            for block in blocks(name):
                for found in re.findall(HEX, block):
                    self.assertIn(found, primitive.values(), (name, found))

    def test_pairs_pass(self):
        _, themes = tokens()
        for mode, t in themes.items():
            pairs = [(text, surface, 4.5) for surface in SURFACES
                     for text in ('text', 'text-secondary', 'text-muted', 'accent')]
            pairs += [(ui, surface, 3) for surface in SURFACES for ui in ('border-control', 'focus')]
            pairs += [('text-disabled', surface, 2.5) for surface in SURFACES]
            pairs += [('on-accent', 'accent', 4.5), ('on-accent', 'accent-hover', 4.5),
                      ('on-accent-subtle', 'accent-subtle', 4.5)]
            for foreground, background, minimum in pairs:
                with self.subTest(mode=mode, pair=(foreground, background)):
                    self.assertGreaterEqual(contrast(t[foreground], t[background]), minimum)
            for surface in SURFACES:
                self.assertLess(contrast(t['text-disabled'], t[surface]),
                                contrast(t['text-muted'], t[surface]), (mode, surface))

    def test_manual_theme_sets_color_scheme(self):
        css = ''.join(blocks('design.md'))
        for mode in ('light', 'dark'):
            self.assertIn(f':root.{mode} {{ color-scheme: {mode}; }}', css)

    def test_tailwind_variant_follows_class(self):
        self.assertIn('@custom-variant dark (&:where(.dark, .dark *));',
                      ''.join(blocks('implementation.md')))


if __name__ == '__main__':
    unittest.main()
