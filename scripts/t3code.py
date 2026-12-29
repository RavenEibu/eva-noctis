#!/usr/bin/env python3
"""Genera los temas de T3 Code (t3code/themes/*.json) desde las mismas paletas que la extension de VS Code.

Cada archivo sirve de dos maneras: copiado a ~/.t3/userdata/themes/ (T3 Code lo publica al instante y el id es el nombre del
archivo) o importado desde Settings > Appearance. Se escriben los 59 roles de color de T3 Code de forma explicita, con los
mismos objetivos de contraste que el resto del proyecto (texto 4.5:1, alto contraste 7:1, controles 3:1)."""
import importlib.util, json
from pathlib import Path

spec = importlib.util.spec_from_file_location("build", Path(__file__).with_name("build.py"))
b = importlib.util.module_from_spec(spec); spec.loader.exec_module(b)

OUT = Path(__file__).resolve().parent.parent / "t3code" / "themes"

# Roles que acepta T3 Code (esquema v1 de sus archivos de tema); un rol desconocido hace fallar la importacion.
ROLES = (
    "canvas chrome toolbar toolbarForeground toolbarBorder toolbarControl toolbarControlForeground toolbarControlHover "
    "surface surfaceRaised surfaceOverlay text textMuted border input focus accent accentForeground secondary "
    "secondaryForeground muted mutedForeground placeholder secondaryLabel iconMuted error errorForeground errorSurface "
    "warning warningForeground warningSurface update updateForeground updateSurface accentSurface accentSurfaceForeground "
    "messageSurface messageForeground messageAction messageActionForeground messageActionHover codeBackground "
    "codeForeground searchMatchBackground searchMatchForeground searchMatchActiveBackground searchMatchActiveForeground "
    "sidebar sidebarForeground sidebarMutedForeground sidebarControlSurface sidebarRowHover sidebarRowActive "
    "sidebarRowSelected sidebarBorder terminalBackground terminalForeground terminalCursor terminalSelection "
    "terminalScrollbar terminalScrollbarHover"
).split()


def mix(fg, bg, a):
    """fg sobre bg con opacidad a (colores opacos: T3 Code compara contrastes sobre el color final)."""
    f = [int(fg[i:i+2], 16) for i in (1, 3, 5)]; g = [int(bg[i:i+2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(round(x * a + y * (1 - a)) for x, y in zip(f, g))


def on(color):
    return "#000000" if b.contrast(color, "#000000") >= b.contrast(color, "#ffffff") else "#ffffff"


def readable_on(fg, bg, minimum, light):
    """Ajusta fg hasta minimum sobre bg; si el tono no alcanza, cae a negro/blanco."""
    fg = b.ensure(fg, bg, minimum, light)
    return fg if b.contrast(fg, bg) >= minimum else on(bg)


def solid_button(color, light, minimum):
    """Fondo de boton cuyo texto (negro o blanco) alcanza minimum; se oscurece o aclara el tono si hace falta."""
    h, s, l = b.to_hls(color)
    while b.contrast(color, on(color)) < minimum and 0.0 < l < 1.0:
        l += -0.01 if on(color) == "#ffffff" else 0.01
        color = b.to_hex(h, s, l)
    return color


def theme(key, p):
    light, hc, oled = p["type"] == "light", p.get("hc", False), p.get("oled", False)
    text_min = 7.0 if hc else 4.5
    ui_min = 4.5 if hc else 3.0  # bordes de foco, iconos de estado y controles (WCAG 1.4.11)
    tok = b.token_colors(p)
    bg, side, text = p["bg"], p["side"], p["text"]
    lift = (lambda a: mix("#ffffff", bg, a * 6)) if light else (lambda a: mix(text, bg, a))  # superficies elevadas

    surface, raised, overlay = lift(0.04), lift(0.06), lift(0.08)
    border = mix(text, bg, 0.45 if hc else 0.14)
    muted_fg = mix(text, bg, 0.62)
    for under in (raised, bg, surface):  # legible sobre el lienzo y sobre las superficies (en temas claros son mas claras)
        muted_fg = readable_on(muted_fg, under, text_min, light)
    side_muted = readable_on(mix(text, side, 0.62), mix(text, side, 0.1), text_min, light)

    accent = b.ensure(p["accent"], bg, ui_min, light)
    button = solid_button(p["accent"], light, text_min)
    status = b.ensure(p["status"], bg, ui_min, light)
    hover = lambda c: b.to_hex(*(lambda h, s, l: (h, s, l + (-0.06 if on(c) == "#ffffff" else 0.06)))(*b.to_hls(c)))

    def state(color, alpha):
        base = b.ensure(color, bg, ui_min, light)
        surf = mix(color, bg, alpha)
        return base, readable_on(color, surf, text_min, light), surf

    error, error_fg, error_s = state(tok["invalid"], 0.12)
    warning, warning_fg, warning_s = state(tok["constant"], 0.12)
    update, update_fg, update_s = state(p["status"] if p["status"] != text else p["accent"], 0.14)

    term_sel = mix(p["select"][:7], bg, int(p["select"][7:9] or "ff", 16) / 255)
    term_sel = b.ensure(term_sel, bg, 1.5, light)
    while b.contrast(text, term_sel) < text_min and term_sel != bg:
        term_sel = mix(bg, term_sel, 0.9)
    match_bg = mix(p["accent2"], bg, 0.3)
    match_active = solid_button(p["accent2"], light, text_min)

    message = mix(p["status"], bg, 0.1 if light else 0.2)
    colors = {
        "canvas": bg, "chrome": side, "toolbar": side, "toolbarForeground": text, "toolbarBorder": border,
        "toolbarControl": surface, "toolbarControlForeground": text, "toolbarControlHover": lift(0.1),
        "surface": surface, "surfaceRaised": raised, "surfaceOverlay": overlay,
        "text": text, "textMuted": muted_fg, "border": border, "input": mix(text, bg, 0.6 if hc else 0.22),
        "focus": accent, "accent": button, "accentForeground": on(button),
        "secondary": raised, "secondaryForeground": text, "muted": surface, "mutedForeground": muted_fg,
        "placeholder": muted_fg, "secondaryLabel": muted_fg, "iconMuted": muted_fg,
        "error": error, "errorForeground": error_fg, "errorSurface": error_s,
        "warning": warning, "warningForeground": warning_fg, "warningSurface": warning_s,
        "update": update, "updateForeground": update_fg, "updateSurface": update_s,
        "accentSurface": mix(p["accent"], bg, 0.12), "accentSurfaceForeground": text,
        "messageSurface": message, "messageForeground": readable_on(text, message, text_min, light),
        "messageAction": button, "messageActionForeground": on(button), "messageActionHover": hover(button),
        "codeBackground": side if not oled else "#000000", "codeForeground": text,
        "searchMatchBackground": match_bg, "searchMatchForeground": readable_on(text, match_bg, text_min, light),
        "searchMatchActiveBackground": match_active, "searchMatchActiveForeground": on(match_active),
        "sidebar": side, "sidebarForeground": text, "sidebarMutedForeground": side_muted,
        "sidebarControlSurface": mix(text, side, 0.05), "sidebarRowHover": mix(text, side, 0.06),
        "sidebarRowActive": mix(p["accent"], side, 0.16), "sidebarRowSelected": mix(text, side, 0.1),
        "sidebarBorder": border,
        "terminalBackground": bg, "terminalForeground": text, "terminalCursor": b.cursor_color(p),
        "terminalSelection": term_sel, "terminalScrollbar": mix(text, bg, 0.18), "terminalScrollbarHover": mix(text, bg, 0.32),
    }
    if oled:  # mismo contrato que en VS Code: lienzo, barras, barra lateral y terminal en negro real
        for k in ("canvas", "chrome", "toolbar", "sidebar", "terminalBackground"):
            colors[k] = "#000000"
    assert list(colors) == list(ROLES), set(ROLES) ^ set(colors)
    label = p["name"]
    return {"version": 1, "name": label, "appearance": p["type"], "canvas": colors["canvas"], "accent": accent, "colors": colors}


def theme_id(key, p):
    return (p.get("slug") or "Noctis-" + key.upper().replace("EVA-MARK06", "EVA-Mark06")).lower()


# Pares claro/oscuro: un solo tema de T3 Code con la otra apariencia como variante (sigue al sistema). Mantienen el total en 32 archivos.
# EVA-00 y su prototipo no tienen version oscura normal, asi que su oscuro es el OLED. Los demas OLED quedan como temas propios.
PAIRS = {
    "eva-00": "eva-00-oled",
    "eva-00-prototype": "eva-00-prototype-oled",
    "eva-01": "eva-01-light",
    "eva-02": "eva-02-light",
    "eva-08": "eva-08-light",
    "eva-mark06": "eva-mark06-dark",
    "geofront": "terminal-dogma",  # los dos lugares del cuartel general
    "nerv-hc": "eva-mark06-hc",     # los dos de alto contraste
}


def themes():
    """{id: archivo} de todos los temas; las paletas de PAIRS se escriben como variante de su tema base."""
    partners = set(PAIRS.values())
    out = {}
    for key, p in b.P.items():
        if key in partners:
            continue
        data = theme(key, p)
        if key in PAIRS:
            other = theme(PAIRS[key], b.P[PAIRS[key]])
            assert other["appearance"] != data["appearance"], key
            data["variants"] = {other["appearance"]: other["colors"]}
        out[theme_id(key, p)] = data
    return out


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    generated = themes()
    for stale in OUT.glob("*.json"):
        if stale.stem not in generated:
            stale.unlink()
    for name, data in generated.items():
        (OUT / f"{name}.json").write_text(json.dumps(data, indent=2) + "\n")
        print(name)
