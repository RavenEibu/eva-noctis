#!/usr/bin/env python3
"""Genera la familia de temas para Zed (zed/themes/eva-noctis.json) desde scripts/palettes.toml.

Sigue el esquema oficial de Zed v0.2.0 (https://zed.dev/schema/themes/v0.2.0.json) mas las claves
adicionales de Zed (`search.active_match_background`, `version_control.*`), con todos los temas en un
unico archivo listo para copiar a ~/.config/zed/themes/eva-noctis.json. Respeta los mismos objetivos
de contraste (sintaxis 4.5:1, comentarios 4:1, alto contraste 7:1, cursor/controles 3:1), paridad
exacta de los 16 colores ANSI y negro real #000000 en las variantes OLED."""
import importlib.util
import json
from pathlib import Path

spec = importlib.util.spec_from_file_location("build", Path(__file__).with_name("build.py"))
b = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b)

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "zed" / "themes" / "eva-noctis.json"
SCHEMA_URL = "https://zed.dev/schema/themes/v0.2.0.json"
ANSI_NAMES = ("black", "red", "green", "yellow", "blue", "magenta", "cyan", "white")


def mix(fg, bg, a):
    """Mezcla fg sobre bg con peso a (colores opacos #rrggbb)."""
    f = [int(fg[i:i + 2], 16) for i in (1, 3, 5)]
    g = [int(bg[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(round(x * a + y * (1 - a)) for x, y in zip(f, g))


def with_alpha(hex6, alpha_hex="ff"):
    return hex6[:7].lower() + alpha_hex.lower()


def vscode_whitespace(key, bg, text, light):
    """Lee `editorWhitespace.foreground` del tema VS Code generado para paridad exacta."""
    path = ROOT / "themes" / f"{key}.json"
    if path.is_file():
        color = json.loads(path.read_text()).get("colors", {}).get("editorWhitespace.foreground")
        if color:
            c = b.expand_hex(color).lower()
            return c if len(c) == 9 else with_alpha(c)
    return with_alpha(mix(text, bg, 0.22), "bb") if light else "#ffffff21"


def readable_on(fg, bg, minimum, light):
    fg = b.ensure(fg, bg, minimum, light)
    if b.contrast(fg, bg) >= minimum:
        return fg
    return "#000000" if b.contrast("#000000", bg) >= b.contrast("#ffffff", bg) else "#ffffff"


def readable_on_all(fg, backgrounds, minimum, light):
    c = fg
    for surface in backgrounds:
        c = readable_on(c, surface, minimum, light)
    return c


def oled_tone(p, lightness, sat_scale=0.65, max_sat=0.35):
    th, ts, _ = b.to_hls(p.get("tint", p["bg"]))
    if ts <= 0.04:
        return b.to_hex(0, 0, lightness)
    return b.to_hex(th, min(max_sat, ts * sat_scale), lightness)


def syntax_style(color, font_style=None, font_weight=None):
    return {
        "color": with_alpha(color),
        "font_style": font_style,
        "font_weight": font_weight,
    }


def safe_overlay(color, bg, text_samples, minimum, max_alpha, min_alpha=0.14):
    """Elige un alfa para un fondo de coincidencia sobre `bg` sin tapar texto ni sintaxis clave."""
    alpha = max_alpha
    while alpha >= min_alpha:
        comp = mix(color, bg, alpha)
        if all(b.contrast(fg, comp) >= minimum for fg in text_samples):
            return with_alpha(color, f"{round(alpha * 255):02x}")
        alpha -= 0.02
    # Si el tono es demasiado brillante (ej. blanco en NERV HC), baja su luminosidad para mantener contraste
    h, s, l = b.to_hls(color)
    target_l = 0.72 if b.lum(bg) > 0.5 else 0.34
    muted = b.to_hex(h, min(s, 0.65), target_l)
    alpha = max_alpha
    while alpha >= min_alpha:
        comp = mix(muted, bg, alpha)
        if all(b.contrast(fg, comp) >= minimum for fg in text_samples):
            return with_alpha(muted, f"{round(alpha * 255):02x}")
        alpha -= 0.02
    return with_alpha(muted, f"{round(min_alpha * 255):02x}")


def theme(key, p):
    light = p["type"] == "light"
    hc = bool(p.get("hc"))
    oled = bool(p.get("oled"))
    text_min = 7.0 if hc else 4.5
    ui_min = 4.5 if hc else 3.0

    bg = "#000000" if oled else p["bg"]
    side = "#000000" if oled else p["side"]
    text = p["text"]
    tok = b.token_colors(p)
    ansi = b.ansi_colors(p)
    cursor = b.cursor_color(p)

    if oled:
        elevated = oled_tone(p, 0.06, sat_scale=0.55, max_sat=0.30)
        elem = oled_tone(p, 0.09, sat_scale=0.55, max_sat=0.30)
        elem_hover = oled_tone(p, 0.14, sat_scale=0.55, max_sat=0.30)
        elem_active = oled_tone(p, 0.19, sat_scale=0.55, max_sat=0.30)
        border = oled_tone(p, 0.25, sat_scale=0.60, max_sat=0.35)
        border_var = oled_tone(p, 0.18, sat_scale=0.55, max_sat=0.30)
        active_line = "#ffffff0d"
    elif light:
        elevated = mix("#ffffff", bg, 0.55) if not hc else "#ffffff"
        elem = mix(text, bg, 0.06) if not hc else "#f0f0f0"
        elem_hover = mix(text, bg, 0.11) if not hc else "#e2e2e2"
        elem_active = mix(text, bg, 0.17) if not hc else "#d4d4d4"
        border = "#000000" if hc else mix(text, bg, 0.24)
        border_var = "#000000" if hc else mix(text, bg, 0.16)
        active_line = with_alpha(mix(text, bg, 0.05), "cc")
    else:
        elevated = mix(text, bg, 0.08) if not hc else "#101010"
        elem = mix(text, bg, 0.07) if not hc else "#121212"
        elem_hover = mix(text, bg, 0.13) if not hc else "#1f1f1f"
        elem_active = mix(text, bg, 0.19) if not hc else "#2b2b2b"
        border = "#ffffff" if hc else mix(text, bg, 0.20)
        border_var = "#ffffff" if hc else mix(text, bg, 0.14)
        active_line = with_alpha(mix(text, bg, 0.06), "cc")

    surfaces = (bg, side, elevated)
    accent = b.ensure(p["accent"], bg, ui_min, light)
    accent_text = readable_on_all(p["accent"], surfaces, text_min, light)
    accent2 = b.ensure(p["accent2"], bg, ui_min, light)

    text_muted = readable_on_all(mix(text, bg, 0.65), surfaces, text_min, light)
    text_disabled = readable_on_all(mix(text, bg, 0.45), surfaces, 3.0 if not hc else 4.5, light)
    line_num = readable_on(tok["comment"], bg, 3.0 if not hc else 4.5, light)
    indent = with_alpha(mix(text, bg, 0.14), "80")
    indent_active = with_alpha(accent, "99")

    # Semantic statuses: readable against editor, sidebar/panel AND elevated popovers
    err = readable_on_all(tok["invalid"], surfaces, text_min, light)
    warn = readable_on_all(tok["constant"], surfaces, text_min, light)
    info = readable_on_all(tok["function"], surfaces, text_min, light)
    ok = readable_on_all(tok["string"], surfaces, text_min, light)
    diff_plus = readable_on_all(ansi[2], surfaces, text_min, light)
    mod = readable_on_all(tok["variable"], surfaces, text_min, light)
    hint_c = readable_on_all(tok["support"], surfaces, text_min, light)
    conf = readable_on_all(tok["annotation"], surfaces, text_min, light)
    ren = readable_on_all(tok["misc"], surfaces, text_min, light)

    def tint_bg(c):
        return with_alpha(mix(c, bg, 0.15 if not oled else 0.16), "ff")

    sel_base = p["select"][:7]
    sel_alpha = p["select"][7:9] if len(p["select"]) >= 9 else "55"
    selection = with_alpha(sel_base, sel_alpha)

    # Search match highlights: preserve syntax readability on top of composited highlight,
    # avoid colliding with selection (e.g. Leliel OLED), and distinguish active vs passive match.
    syntax_samples = (text, tok["keyword"], tok["tag"], tok["string"], tok["function"], tok["constant"])
    search_min = 5.5 if hc else 3.5
    search_passive_base = ansi[3] if key == "leliel-oled" else accent2
    search_active_base = ansi[6] if key == "leliel-oled" else accent
    search_match = safe_overlay(search_passive_base, bg, syntax_samples, search_min, max_alpha=0.22, min_alpha=0.12)
    search_active = safe_overlay(search_active_base, bg, syntax_samples, search_min, max_alpha=0.34, min_alpha=0.18)
    if search_match == search_active:
        search_active = safe_overlay(ansi[3], bg, syntax_samples, search_min, max_alpha=0.34, min_alpha=0.18)

    player_colors = [
        cursor,
        accent,
        tok["keyword"],
        tok["string"],
        tok["function"],
        tok["constant"],
        tok["number"],
        tok["support"],
    ]
    players = [
        {
            "cursor": with_alpha(c),
            "background": with_alpha(c),
            "selection": selection if i == 0 else with_alpha(c, "3d"),
        }
        for i, c in enumerate(player_colors)
    ]

    style = {
        "border": with_alpha(border),
        "border.variant": with_alpha(border_var),
        "border.focused": with_alpha(accent),
        "border.selected": with_alpha(accent),
        "border.transparent": "#00000000",
        "border.disabled": with_alpha(border_var),
        "elevated_surface.background": with_alpha(elevated),
        "surface.background": with_alpha(side),
        "background": with_alpha(side),
        "element.background": with_alpha(elem),
        "element.hover": with_alpha(elem_hover),
        "element.active": with_alpha(elem_active),
        "element.selected": with_alpha(elem_active),
        "element.disabled": with_alpha(elem),
        "drop_target.background": with_alpha(accent, "33"),
        "ghost_element.background": "#00000000",
        "ghost_element.hover": with_alpha(elem_hover),
        "ghost_element.active": with_alpha(elem_active),
        "ghost_element.selected": with_alpha(elem_active),
        "ghost_element.disabled": "#00000000",
        "text": with_alpha(text),
        "text.muted": with_alpha(text_muted),
        "text.placeholder": with_alpha(text_muted),
        "text.disabled": with_alpha(text_disabled),
        "text.accent": with_alpha(accent_text),
        "icon": with_alpha(text),
        "icon.muted": with_alpha(text_muted),
        "icon.disabled": with_alpha(text_disabled),
        "icon.placeholder": with_alpha(text_muted),
        "icon.accent": with_alpha(accent),
        "status_bar.background": with_alpha(side),
        "title_bar.background": with_alpha(side),
        "title_bar.inactive_background": with_alpha(side),
        "toolbar.background": with_alpha(bg),
        "tab_bar.background": with_alpha(side),
        "tab.inactive_background": with_alpha(side),
        "tab.active_background": with_alpha(bg),
        "search.match_background": search_match,
        "search.active_match_background": search_active,
        "panel.background": with_alpha(side),
        "panel.focused_border": with_alpha(accent),
        "panel.indent_guide": indent,
        "panel.indent_guide_active": indent_active,
        "panel.indent_guide_hover": indent_active,
        "pane.focused_border": with_alpha(accent),
        "pane_group.border": with_alpha(border),
        "scrollbar.thumb.background": with_alpha(text, "38"),
        "scrollbar.thumb.hover_background": with_alpha(text, "5c"),
        "scrollbar.thumb.border": with_alpha(border_var),
        "scrollbar.track.background": "#00000000",
        "scrollbar.track.border": with_alpha(border_var),
        "editor.foreground": with_alpha(text),
        "editor.background": with_alpha(bg),
        "editor.gutter.background": with_alpha(bg),
        "editor.subheader.background": with_alpha(side),
        "editor.active_line.background": active_line,
        "editor.highlighted_line.background": with_alpha(accent, "26"),
        "editor.line_number": with_alpha(line_num),
        "editor.active_line_number": with_alpha(text),
        "editor.invisible": vscode_whitespace(key, bg, text, light),
        "editor.wrap_guide": indent,
        "editor.active_wrap_guide": indent_active,
        "editor.indent_guide": indent,
        "editor.indent_guide_active": indent_active,
        "editor.document_highlight.read_background": with_alpha(accent, "26"),
        "editor.document_highlight.write_background": with_alpha(accent2, "2b"),
        "editor.document_highlight.bracket_background": with_alpha(accent2, "33"),
        "terminal.background": with_alpha(bg),
        "terminal.foreground": with_alpha(text),
        "terminal.bright_foreground": with_alpha(text),
        "terminal.dim_foreground": with_alpha(text_muted),
        "terminal.ansi.background": with_alpha(bg),
        "link_text.hover": with_alpha(accent_text),
        "conflict": with_alpha(conf),
        "conflict.background": tint_bg(conf),
        "conflict.border": with_alpha(conf),
        "created": with_alpha(ok),
        "created.background": tint_bg(ok),
        "created.border": with_alpha(ok),
        "deleted": with_alpha(err),
        "deleted.background": tint_bg(err),
        "deleted.border": with_alpha(err),
        "error": with_alpha(err),
        "error.background": tint_bg(err),
        "error.border": with_alpha(err),
        "hidden": with_alpha(text_muted),
        "hidden.background": with_alpha(side),
        "hidden.border": with_alpha(border_var),
        "hint": with_alpha(hint_c),
        "hint.background": tint_bg(hint_c),
        "hint.border": with_alpha(hint_c),
        "ignored": with_alpha(text_disabled),
        "ignored.background": with_alpha(side),
        "ignored.border": with_alpha(border_var),
        "info": with_alpha(info),
        "info.background": tint_bg(info),
        "info.border": with_alpha(info),
        "modified": with_alpha(mod),
        "modified.background": tint_bg(mod),
        "modified.border": with_alpha(mod),
        "predictive": with_alpha(tok["comment"]),
        "predictive.background": with_alpha(side),
        "predictive.border": with_alpha(border_var),
        "renamed": with_alpha(ren),
        "renamed.background": tint_bg(ren),
        "renamed.border": with_alpha(ren),
        "success": with_alpha(ok),
        "success.background": tint_bg(ok),
        "success.border": with_alpha(ok),
        "unreachable": with_alpha(text_disabled),
        "unreachable.background": with_alpha(side),
        "unreachable.border": with_alpha(border_var),
        "warning": with_alpha(warn),
        "warning.background": tint_bg(warn),
        "warning.border": with_alpha(warn),
        "version_control.added": with_alpha(diff_plus),
        "version_control.modified": with_alpha(mod),
        "version_control.deleted": with_alpha(err),
        "version_control.conflict": with_alpha(conf),
        "version_control.renamed": with_alpha(ren),
        "version_control.ignored": with_alpha(text_disabled),
        "accents": [with_alpha(c) for c in (accent, accent2, tok["keyword"], tok["string"], tok["function"], tok["constant"])],
        "players": players,
        "syntax": {
            "attribute": syntax_style(tok["annotation"]),
            "boolean": syntax_style(tok["number"]),
            "comment": syntax_style(tok["comment"], font_style="italic"),
            "comment.doc": syntax_style(tok["comment"], font_style="italic"),
            "constant": syntax_style(tok["constant"]),
            "constructor": syntax_style(tok["function"]),
            "diff.minus": syntax_style(err),
            "diff.plus": syntax_style(diff_plus),
            "embedded": syntax_style(tok["support"]),
            "emphasis": syntax_style(tok["variable"], font_style="italic"),
            "emphasis.strong": syntax_style(tok["constant"], font_weight=700),
            "enum": syntax_style(tok["constant"]),
            "function": syntax_style(tok["function"]),
            "hint": syntax_style(tok["comment"]),
            "keyword": syntax_style(tok["keyword"]),
            "label": syntax_style(tok["constant"]),
            "link_text": syntax_style(tok["misc"]),
            "link_uri": syntax_style(tok["support"]),
            "namespace": syntax_style(tok["support"]),
            "number": syntax_style(tok["number"]),
            "operator": syntax_style(tok["keyword"]),
            "predictive": syntax_style(tok["comment"]),
            "preproc": syntax_style(tok["keyword"]),
            "primary": syntax_style(text),
            "property": syntax_style(tok["variable"]),
            "punctuation": syntax_style(text),
            "punctuation.bracket": syntax_style(text),
            "punctuation.delimiter": syntax_style(text),
            "punctuation.list_marker": syntax_style(tok["keyword"]),
            "punctuation.markup": syntax_style(tok["tag"]),
            "punctuation.special": syntax_style(tok["misc"]),
            "selector": syntax_style(tok["tag"]),
            "selector.pseudo": syntax_style(tok["annotation"]),
            "string": syntax_style(tok["string"]),
            "string.escape": syntax_style(tok["interp"]),
            "string.regex": syntax_style(tok["interp"]),
            "string.special": syntax_style(tok["string"]),
            "string.special.symbol": syntax_style(tok["string"]),
            "tag": syntax_style(tok["tag"]),
            "text.literal": syntax_style(tok["string"]),
            "title": syntax_style(tok["function"], font_weight=700),
            "type": syntax_style(tok["support"]),
            "variable": syntax_style(tok["variable"]),
            "variable.parameter": syntax_style(tok["variable"]),
            "variable.special": syntax_style(tok["annotation"]),
            "variant": syntax_style(tok["constant"]),
        },
    }

    for i, name in enumerate(ANSI_NAMES):
        normal = ansi[i]
        bright = ansi[i + 8]
        dim = normal if hc else mix(normal, bg, 0.72)
        style[f"terminal.ansi.{name}"] = with_alpha(normal)
        style[f"terminal.ansi.bright_{name}"] = with_alpha(bright)
        style[f"terminal.ansi.dim_{name}"] = with_alpha(dim)

    return {
        "name": p["name"],
        "appearance": p["type"],
        "style": style,
    }


def family():
    return {
        "$schema": SCHEMA_URL,
        "name": "EVA Noctis",
        "author": "RavenEibu",
        "themes": [theme(key, p) for key, p in b.P.items()],
    }


if __name__ == "__main__":
    OUT.parent.mkdir(parents=True, exist_ok=True)
    data = family()
    OUT.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    print(f"ok {len(data['themes'])} Zed themes -> {OUT.relative_to(ROOT)}")
