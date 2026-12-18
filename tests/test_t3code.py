"""T3 Code themes: valid for T3 Code's theme file schema (v1), up to date with the palettes and readable."""

from pathlib import Path
import json
import re
import runpy
import unittest


SOURCE = Path(__file__).resolve().parents[1]
B = runpy.run_path(str(SOURCE / "scripts/build.py"))
T = runpy.run_path(str(SOURCE / "scripts/t3code.py"), run_name="t3code")
THEMES = SOURCE / "t3code/themes"
HEX = re.compile(r"^#[0-9a-f]{6}$")
ID = re.compile(r"^(?!(?:system|light|dark)$)[a-z0-9](?:[a-z0-9-]{0,47})$")  # EnvironmentThemeId in T3 Code


def load():
    return {path.stem: json.loads(path.read_text()) for path in sorted(THEMES.glob("*.json"))}


class T3CodeThemeTests(unittest.TestCase):
    def test_one_file_per_theme_and_up_to_date(self):
        themes = load()
        wanted = T["themes"]()
        self.assertEqual(set(themes), set(wanted))
        variants = [p for p in T["PAIRS"].values()]
        expected = {T["theme_id"](key, palette) for key, palette in B["P"].items() if key not in variants}
        self.assertEqual(set(wanted), expected, "every palette is a theme or the variant of one")
        self.assertLessEqual(len(themes), 32, "T3 Code publishes at most 32 files from its themes folder")
        for name, data in wanted.items():
            self.assertEqual(themes[name], data, f"{name} is stale: run python3 scripts/t3code.py")

    def test_schema(self):
        for name, data in load().items():
            self.assertRegex(name, ID)
            self.assertEqual(data["version"], 1)
            self.assertLessEqual(len(data["name"].strip()), 48)
            self.assertIn(data["appearance"], ("light", "dark"))
            self.assertLessEqual(set(data), {"version", "name", "appearance", "canvas", "accent", "colors", "variants"})
            variants = data.get("variants", {})
            self.assertLessEqual(set(variants), {"light", "dark"} - {data["appearance"]}, name)
            for colors in (data["colors"], *variants.values()):
                self.assertEqual(list(colors), list(T["ROLES"]), name)
                for role, color in [("canvas", data["canvas"]), ("accent", data["accent"]), *colors.items()]:
                    self.assertRegex(color, HEX, f"{name} {role}")

    def test_pairs_join_light_and_dark(self):
        themes = load()
        for base, partner in T["PAIRS"].items():
            data = themes[T["theme_id"](base, B["P"][base])]
            other = B["P"][partner]
            self.assertEqual(data["variants"], {other["type"]: T["theme"](partner, other)["colors"]}, base)

    def test_readable(self):
        pairs = [("text", "canvas"), ("text", "surfaceOverlay"), ("textMuted", "canvas"), ("mutedForeground", "surfaceRaised"),
                 ("placeholder", "surface"), ("sidebarForeground", "sidebar"), ("sidebarMutedForeground", "sidebar"),
                 ("sidebarMutedForeground", "sidebarRowSelected"), ("toolbarForeground", "toolbar"),
                 ("accentForeground", "accent"), ("messageActionForeground", "messageAction"),
                 ("messageForeground", "messageSurface"), ("errorForeground", "errorSurface"),
                 ("warningForeground", "warningSurface"), ("updateForeground", "updateSurface"),
                 ("codeForeground", "codeBackground"), ("searchMatchForeground", "searchMatchBackground"),
                 ("searchMatchActiveForeground", "searchMatchActiveBackground"), ("terminalForeground", "terminalSelection"),
                 ("accentSurfaceForeground", "accentSurface")]
        controls = [("focus", "canvas"), ("error", "canvas"), ("warning", "canvas"), ("terminalCursor", "terminalBackground")]
        for key, palette in B["P"].items():
            c = T["theme"](key, palette)["colors"]
            hc = palette.get("hc", False)
            for fg, bg in pairs:
                self.assertGreaterEqual(B["contrast"](c[fg], c[bg]), (7.0 if hc else 4.5) - 0.05, f"{key} {fg} on {bg}")
            for fg, bg in controls:
                self.assertGreaterEqual(B["contrast"](c[fg], c[bg]), 2.95, f"{key} {fg} on {bg}")

    def test_oled_is_true_black(self):
        for key, palette in B["P"].items():
            if palette.get("oled"):
                c = T["theme"](key, palette)["colors"]
                for role in ("canvas", "chrome", "toolbar", "sidebar", "terminalBackground"):
                    self.assertEqual(c[role], "#000000", f"{key} {role}")


if __name__ == "__main__":
    unittest.main()
