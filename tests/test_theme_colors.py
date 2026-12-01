"""Generated VS Code themes must only carry fully expanded colors converted to the EVA palette."""

import json
from pathlib import Path
import re
import runpy
import unittest


SOURCE = Path(__file__).resolve().parents[1]
B = runpy.run_path(str(SOURCE / "scripts/build.py"))
SHORT_HEX = re.compile(r"#(?:[0-9a-fA-F]{3,4})(?![0-9a-fA-F])")


def strings(value):
    if isinstance(value, dict):
        for item in value.values():
            yield from strings(item)
    elif isinstance(value, list):
        for item in value:
            yield from strings(item)
    elif isinstance(value, str):
        yield value


class ShortHexTests(unittest.TestCase):
    def test_no_theme_keeps_a_3_or_4_digit_color(self):
        # Noctis writes some colors as #099 / #0cc; left as is they kept Noctis's teal instead of the theme accent.
        themes = sorted((SOURCE / "themes").glob("*.json"))
        self.assertTrue(themes)
        for path in themes:
            found = sorted({m for s in strings(json.loads(path.read_text())) for m in SHORT_HEX.findall(s)})
            self.assertEqual(found, [], f"{path.name} has short hex colors")

    def test_transform_converts_short_hex_like_the_long_form(self):
        walk = B["make_transform"](B["P"]["eva-01"])
        self.assertEqual(walk({"a": "#099", "b": "#0ccf", "c": "#fff"}),
                         walk({"a": "#009999", "b": "#00ccccff", "c": "#ffffff"}))
        self.assertNotEqual(walk("#009999"), "#009999")


if __name__ == "__main__":
    unittest.main()
