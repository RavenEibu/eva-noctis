"""Zed editor theme family: valid for Zed schema v0.2.0, up to date, readable, OLED-black and ANSI-matched."""

import json
from pathlib import Path
import re
import runpy
import unittest


SOURCE = Path(__file__).resolve().parents[1]
B = runpy.run_path(str(SOURCE / "scripts/build.py"))
Z = runpy.run_path(str(SOURCE / "scripts/zed.py"), run_name="zed")
THEME_FILE = SOURCE / "zed/themes/eva-noctis.json"
HEX = re.compile(r"^#[0-9a-f]{6}(?:[0-9a-f]{2})?$")
ANSI_NAMES = ("black", "red", "green", "yellow", "blue", "magenta", "cyan", "white")

# Official ThemeStyleContent keys from https://zed.dev/schema/themes/v0.2.0.json
VALID_STYLE_KEYS = frozenset({
    "accents", "background", "background.appearance",
    "border", "border.disabled", "border.focused", "border.selected", "border.transparent", "border.variant",
    "conflict", "conflict.background", "conflict.border",
    "created", "created.background", "created.border",
    "deleted", "deleted.background", "deleted.border",
    "drop_target.background",
    "editor.active_line.background", "editor.active_line_number", "editor.active_wrap_guide",
    "editor.background", "editor.document_highlight.bracket_background",
    "editor.document_highlight.read_background", "editor.document_highlight.write_background",
    "editor.foreground", "editor.gutter.background", "editor.highlighted_line.background",
    "editor.indent_guide", "editor.indent_guide_active", "editor.invisible", "editor.line_number",
    "editor.subheader.background", "editor.wrap_guide",
    "element.active", "element.background", "element.disabled", "element.hover", "element.selected",
    "elevated_surface.background",
    "error", "error.background", "error.border",
    "ghost_element.active", "ghost_element.background", "ghost_element.disabled",
    "ghost_element.hover", "ghost_element.selected",
    "hidden", "hidden.background", "hidden.border",
    "hint", "hint.background", "hint.border",
    "icon", "icon.accent", "icon.disabled", "icon.muted", "icon.placeholder",
    "ignored", "ignored.background", "ignored.border",
    "info", "info.background", "info.border",
    "link_text.hover",
    "modified", "modified.background", "modified.border",
    "pane.focused_border", "pane_group.border",
    "panel.background", "panel.focused_border",
    "panel.indent_guide", "panel.indent_guide_active", "panel.indent_guide_hover",
    "players",
    "predictive", "predictive.background", "predictive.border",
    "renamed", "renamed.background", "renamed.border",
    "scrollbar.thumb.background", "scrollbar.thumb.border", "scrollbar.thumb.hover_background",
    "scrollbar.track.background", "scrollbar.track.border",
    "search.active_match_background", "search.match_background", "status_bar.background",
    "success", "success.background", "success.border",
    "surface.background", "syntax",
    "tab.active_background", "tab.inactive_background", "tab_bar.background",
    "terminal.ansi.background",
    *(f"terminal.ansi.{n}" for n in ANSI_NAMES),
    *(f"terminal.ansi.bright_{n}" for n in ANSI_NAMES),
    *(f"terminal.ansi.dim_{n}" for n in ANSI_NAMES),
    "terminal.background", "terminal.bright_foreground", "terminal.dim_foreground", "terminal.foreground",
    "text", "text.accent", "text.disabled", "text.muted", "text.placeholder",
    "title_bar.background", "title_bar.inactive_background", "toolbar.background",
    "unreachable", "unreachable.background", "unreachable.border",
    "version_control.added", "version_control.conflict", "version_control.deleted",
    "version_control.ignored", "version_control.modified", "version_control.renamed",
    "warning", "warning.background", "warning.border",
})

OLED_SURFACES = (
    "background", "surface.background", "panel.background", "status_bar.background",
    "title_bar.background", "title_bar.inactive_background", "tab_bar.background",
    "tab.active_background", "tab.inactive_background", "toolbar.background",
    "editor.background", "editor.gutter.background", "terminal.background", "terminal.ansi.background",
)


class ZedThemeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(THEME_FILE.read_text())
        cls.by_name = {t["name"]: t for t in cls.data["themes"]}

    def test_up_to_date_and_covers_all_palettes(self):
        self.assertEqual(self.data, Z["family"](), "zed/themes/eva-noctis.json is stale: run python3 scripts/zed.py")
        self.assertEqual(len(self.data["themes"]), len(B["P"]))
        self.assertEqual([t["name"] for t in self.data["themes"]], [p["name"] for p in B["P"].values()])

    def test_schema_v0_2_0(self):
        self.assertEqual(self.data["$schema"], "https://zed.dev/schema/themes/v0.2.0.json")
        self.assertEqual(self.data["name"], "EVA Noctis")
        self.assertEqual(self.data["author"], "RavenEibu")
        for entry in self.data["themes"]:
            self.assertEqual(set(entry), {"name", "appearance", "style"})
            self.assertIn(entry["appearance"], ("light", "dark"))
            style = entry["style"]
            unknown = set(style) - VALID_STYLE_KEYS
            self.assertEqual(unknown, set(), f"{entry['name']} has unknown Zed style keys: {sorted(unknown)}")
            for k, v in style.items():
                if k == "accents":
                    self.assertTrue(v)
                    for c in v:
                        self.assertRegex(c, HEX, f"{entry['name']} accents")
                elif k == "players":
                    self.assertGreaterEqual(len(v), 1)
                    for pl in v:
                        self.assertEqual(set(pl), {"cursor", "background", "selection"})
                        for pk, pv in pl.items():
                            self.assertRegex(pv, HEX, f"{entry['name']} player.{pk}")
                elif k == "syntax":
                    self.assertGreaterEqual(len(v), 40)
                    for sk, sv in v.items():
                        self.assertEqual(set(sv), {"color", "font_style", "font_weight"}, f"{entry['name']} syntax.{sk}")
                        self.assertRegex(sv["color"], HEX, f"{entry['name']} syntax.{sk}")
                        self.assertIn(sv["font_style"], (None, "normal", "italic", "oblique"))
                        self.assertIn(sv["font_weight"], (None, 100, 200, 300, 400, 500, 600, 700, 800, 900))
                else:
                    self.assertRegex(v, HEX, f"{entry['name']} {k}")

    def test_ansi_parity_with_palettes(self):
        for key, palette in B["P"].items():
            style = self.by_name[palette["name"]]["style"]
            expected = B["ansi_colors"](palette)
            for i, name in enumerate(ANSI_NAMES):
                self.assertEqual(style[f"terminal.ansi.{name}"][:7], expected[i], f"{key} ansi {name}")
                self.assertEqual(style[f"terminal.ansi.bright_{name}"][:7], expected[i + 8], f"{key} bright {name}")

    def test_invisible_matches_vscode_whitespace(self):
        for key, palette in B["P"].items():
            vsc = json.loads((SOURCE / "themes" / f"{key}.json").read_text())
            expected = B["expand_hex"](vsc["colors"]["editorWhitespace.foreground"]).lower()
            if len(expected) == 7:
                expected += "ff"
            actual = self.by_name[palette["name"]]["style"]["editor.invisible"]
            self.assertEqual(actual, expected, f"{key} editor.invisible != VS Code editorWhitespace.foreground")

    def test_contrast_and_oled_surfaces(self):
        comment_like = {"comment", "comment.doc", "hint", "predictive"}
        for key, palette in B["P"].items():
            entry = self.by_name[palette["name"]]
            self.assertEqual(entry["appearance"], palette["type"], key)
            st = entry["style"]
            hc = bool(palette.get("hc"))
            text_min = 7.0 if hc else 4.5
            bg = st["editor.background"][:7]
            for surf in ("editor.background", "surface.background", "panel.background", "status_bar.background", "elevated_surface.background"):
                self.assertGreaterEqual(B["contrast"](st["text"][:7], st[surf][:7]), text_min - 0.05, f"{key} text on {surf}")
            for surf in ("editor.background", "surface.background", "elevated_surface.background"):
                self.assertGreaterEqual(B["contrast"](st["text.muted"][:7], st[surf][:7]), text_min - 0.05, f"{key} muted on {surf}")
            for role in ("text.accent", "error", "warning", "info", "success", "created", "modified", "deleted",
                         "conflict", "renamed", "version_control.added", "version_control.modified",
                         "version_control.deleted", "version_control.conflict", "version_control.renamed"):
                for surf in ("editor.background", "surface.background", "elevated_surface.background"):
                    self.assertGreaterEqual(B["contrast"](st[role][:7], st[surf][:7]), text_min - 0.05, f"{key} {role} on {surf}")
            self.assertGreaterEqual(B["contrast"](st["players"][0]["cursor"][:7], bg), (7.0 if hc else 3.0) - 0.05, f"{key} cursor")
            # Search highlights must remain readable under composited alpha and differ from selection / each other
            for skey in ("search.match_background", "search.active_match_background"):
                raw = st[skey]
                comp = Z["mix"](raw[:7], bg, int(raw[7:9], 16) / 255)
                self.assertGreaterEqual(B["contrast"](st["text"][:7], comp), (5.5 if hc else 3.5) - 0.05, f"{key} text on {skey}")
                self.assertGreaterEqual(B["contrast"](st["syntax"]["keyword"]["color"][:7], comp), (5.5 if hc else 3.5) - 0.05, f"{key} keyword on {skey}")
            sel = st["players"][0]["selection"]
            comp_sel = Z["mix"](sel[:7], bg, int(sel[7:9], 16) / 255)
            comp_match = Z["mix"](st["search.match_background"][:7], bg, int(st["search.match_background"][7:9], 16) / 255)
            self.assertNotEqual(comp_match, comp_sel, f"{key} search.match_background collides with selection")
            self.assertNotEqual(st["search.match_background"], st["search.active_match_background"], f"{key} passive/active search match identical")
            self.assertNotEqual(st["syntax"]["diff.minus"]["color"], st["syntax"]["diff.plus"]["color"], f"{key} diff minus/plus identical")
            for sk, sv in st["syntax"].items():
                mn = 7.0 if hc else 4.0 if sk in comment_like else 4.5
                self.assertGreaterEqual(B["contrast"](sv["color"][:7], bg), mn - 0.05, f"{key} syntax.{sk}")
            if palette.get("oled"):
                for surf in OLED_SURFACES:
                    self.assertEqual(st[surf], "#000000ff", f"{key} OLED {surf} not true black")
                self.assertGreaterEqual(B["contrast"](st["border"][:7], st["elevated_surface.background"][:7]), 1.35,
                                        f"{key} OLED border too close to elevated surface")
                self.assertGreaterEqual(B["contrast"](st["border.variant"][:7], st["elevated_surface.background"][:7]), 1.18,
                                        f"{key} OLED border.variant too close to elevated surface")


if __name__ == "__main__":
    unittest.main()
