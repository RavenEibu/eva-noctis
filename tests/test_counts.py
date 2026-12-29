"""Theme counts written by hand, in digits or in words, must match the palettes."""

import json
from pathlib import Path
import re
import runpy
import unittest


ROOT = Path(__file__).resolve().parents[1]
P = runpy.run_path(str(ROOT / "scripts/build.py"))["P"]
A = runpy.run_path(str(ROOT / "scripts/accessibility.py"))

UNITS = ("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen "
         "eighteen nineteen").split()
TENS = "twenty thirty forty fifty sixty seventy eighty ninety".split()
WORDS = {w: i for i, w in enumerate(UNITS)}
for t, ten in enumerate(TENS, 2):
    WORDS[ten] = t * 10
    WORDS.update({f"{ten}-{u}": t * 10 + i for i, u in enumerate(UNITS[1:10], 1)})
NUMBER = r"\b(\d+|" + "|".join(sorted(WORDS, key=len, reverse=True)) + r")\b"

FILES = ("README.md", "CONTRIBUTING.md", "docs/themes.md", "docs/terminals.md", "docs/t3-code.md", "docs/zed.md", "docs/troubleshooting.md",
         "terminals/install.sh", "terminals/install.ps1")


def value(text):
    return int(text) if text.isdigit() else WORDS[text.lower()]


class CountTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        oled = sum(bool(p.get("oled")) for p in P.values())
        hc = sum(bool(p.get("hc")) for p in P.values())
        plain = [p for p in P.values() if not p.get("oled") and not p.get("hc")]
        cls.expected = {
            "total": len(P), "oled": oled, "high contrast": hc,
            "dark": sum(p["type"] == "dark" for p in plain), "light": sum(p["type"] == "light" for p in plain),
            "triple": sum(all(v["level"] == 2 for v in A["assess"](p).values()) for p in P.values()),
        }
        cls.texts = {name: (ROOT / name).read_text() for name in FILES}
        cls.texts["package.json"] = json.loads((ROOT / "package.json").read_text())["description"]
        # Only the entry of the current version: older entries keep the counts they had
        cls.texts["CHANGELOG.md"] = (ROOT / "CHANGELOG.md").read_text().split("\n## ")[1]

    def check(self, kind, pattern, must_be_in=()):
        found = set()
        for name, text in self.texts.items():
            for match in re.finditer(pattern, text, re.I):
                found.add(name)
                self.assertEqual(value(match[1]), self.expected[kind], f"{name}: {match[0]!r}")
        for name in must_be_in:
            self.assertIn(name, found, f"{name} no longer states the {kind} count: update this test")

    def test_total(self):
        self.check("total", NUMBER + r"(?: vivid)?(?: color)? (?:themes|palettes|schemes)\b(?! ending)",
                   ("README.md", "package.json", "docs/terminals.md", "docs/t3-code.md", "docs/zed.md"))
        self.check("total", r"(\d+)_Themes_", ("README.md",))
        self.check("total", r"(\d+) \"Noctis", ("terminals/install.ps1",))

    def test_by_type(self):
        for kind in ("dark", "light", "high contrast"):
            self.check(kind, NUMBER + rf" {kind} themes\b", ("README.md",))
        self.check("oled", NUMBER + r" `?OLED`? themes\b", ("README.md",))
        self.check("oled", NUMBER + r" themes ending in `OLED`", ("docs/themes.md",))
        self.check("oled", r"_(\d+)_OLED", ("README.md",))

    def test_triple_rated(self):
        self.check("triple", r"(\d+) triple-✅", ("README.md",))

    def test_every_theme_is_listed_once(self):
        for name, pattern in (("README.md", r"^\| \*\*Noctis \((.+?)\)\*\* \|"), ("docs/themes.md", r"^### (.+)$")):
            listed = re.findall(pattern, self.texts[name], re.M)
            self.assertEqual(sorted(listed), sorted(p["name"][8:-1] for p in P.values()), name)


if __name__ == "__main__":
    unittest.main()
