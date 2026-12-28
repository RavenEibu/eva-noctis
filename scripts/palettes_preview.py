#!/usr/bin/env python3
"""Generate lightweight palette swatch PNG strips (images/palettes/*.png) and an interactive HTML gallery (docs/palettes.html).

Zero external dependencies: writes compact RGB PNGs directly with stdlib zlib/struct so README previews work on both
GitHub and the VS Code Marketplace (which restricts arbitrary SVGs) without shipping multi-megabyte screenshots.
"""
import html as html_lib
import json
from pathlib import Path
import runpy
import struct
import zlib

ROOT = Path(__file__).resolve().parent.parent
OUT_PNG = ROOT / "images" / "palettes"
OUT_HTML = ROOT / "docs" / "palettes.html"

B = runpy.run_path(str(Path(__file__).with_name("build.py")))
A = runpy.run_path(str(Path(__file__).with_name("accessibility.py")))


def parse_rgb(hx):
    hx = hx.lstrip("#")
    return int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16)


def encode_png(width, height, rows):
    """Encode RGB pixel rows (list of bytes of length width*3) as a standard 8-bit RGB PNG."""
    raw = b"".join(b"\x00" + row for row in rows)

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")


def swatch_colors(palette):
    tokens = B["token_colors"](palette)
    return [
        palette["bg"],
        palette["side"],
        palette["text"],
        palette["accent"],
        B["cursor_color"](palette),
        tokens["keyword"],
        tokens["string"],
        tokens["function"],
        tokens["constant"],
        tokens["number"],
    ]


def render_strip_png(palette):
    """Render a crisp 300x24 horizontal strip of 10 swatches separated by 1px borders."""
    colors = [parse_rgb(c) for c in swatch_colors(palette)]
    light = palette["type"] == "light"
    border = (200, 206, 214) if light else (48, 54, 64)
    cell_w, h = 30, 24
    w = cell_w * len(colors)

    top_bot = bytes(border) * w
    mid = bytearray()
    for i, rgb in enumerate(colors):
        px = bytes(rgb)
        if i == 0:
            mid += bytes(border) + px * (cell_w - 2) + bytes(border)
        else:
            mid += px * (cell_w - 1) + bytes(border)
    mid_bytes = bytes(mid)
    rows = [top_bot] + [mid_bytes] * (h - 2) + [top_bot]
    return encode_png(w, h, rows)


def mode_tag(palette):
    if palette.get("hc"):
        return "hc"
    if palette.get("oled"):
        return "oled"
    return palette["type"]


def mode_label(palette):
    if palette.get("hc"):
        return "HC Light" if palette["type"] == "light" else "HC Dark"
    if palette.get("oled"):
        return "OLED"
    return "Light" if palette["type"] == "light" else "Dark"


def render_html(palettes):
    cards = []
    icons = {2: "✅", 1: "⚠️", 0: "❌"}
    for key, p in palettes.items():
        tok = B["token_colors"](p)
        ansi = B["ansi_colors"](p)
        cvd = A["assess"](p)
        cursor = B["cursor_color"](p)
        mtag = mode_tag(p)
        mlabel = mode_label(p)
        title = p["name"].replace("Noctis (", "").rstrip(")")
        border_c = "#cfd6df" if p["type"] == "light" else "#262b36"
        sw_items = [
            ("bg", p["bg"]), ("side", p["side"]), ("text", p["text"]),
            ("accent", p["accent"]), ("cursor", cursor), ("keyword", tok["keyword"]),
            ("string", tok["string"]), ("function", tok["function"]),
            ("constant", tok["constant"]), ("number", tok["number"]),
        ]
        chips = "".join(
            f'<button class="chip" data-hex="{hx}" title="{lbl}: {hx} (click to copy)">'
            f'<i style="background:{hx}"></i><span>{hx}</span></button>'
            for lbl, hx in sw_items
        )
        ansi_dots = "".join(f'<i class="adot" style="background:{c}" title="ANSI {i}: {c}"></i>' for i, c in enumerate(ansi))
        cvd_badge = (
            f'P {icons[cvd["protanopia"]["level"]]} · '
            f'D {icons[cvd["deuteranopia"]["level"]]} · '
            f'T {icons[cvd["tritanopia"]["level"]]}'
        )
        code_html = (
            f'<div class="code" style="background:{p["bg"]};color:{p["text"]};border-color:{border_c}">'
            f'<div class="bar" style="background:{p["side"]};border-bottom:2px solid {p["accent"]}">'
            f'<span>Entryplug.tsx</span><span style="color:{tok["comment"]}">{html_lib.escape(mlabel)}</span></div>'
            f'<pre>'
            f'<span style="color:{tok["comment"]}">// {html_lib.escape(p["name"])}</span>\n'
            f'<span style="color:{tok["keyword"]}">export const</span> '
            f'<span style="color:{tok["function"]}">syncUnit</span> = ('
            f'<span style="color:{tok["variable"]}">ratio</span>: '
            f'<span style="color:{tok["support"]}">number</span>) =&gt; {{\n'
            f'  <span style="color:{tok["keyword"]}">const</span> '
            f'<span style="color:{tok["constant"]}">LIMIT</span> = '
            f'<span style="color:{tok["number"]}">400</span>;\n'
            f'  <span style="color:{tok["keyword"]}">return</span> '
            f'<span style="color:{tok["string"]}">`Sync: ${{ratio}}%`</span>; '
            f'<span style="background:{cursor};color:{p["bg"]}">&nbsp;</span>\n'
            f'}};</pre>'
            f'<div class="ansi" style="background:{p["bg"]};border-top:1px solid {border_c}">{ansi_dots}</div>'
            f'</div>'
        )
        cards.append(
            f'<article class="card" data-mode="{mtag}" data-name="{html_lib.escape(title.lower() + " " + key)}">'
            f'<header><h3>{html_lib.escape(title)}</h3>'
            f'<span class="meta"><span class="pill p-{mtag}">{html_lib.escape(mlabel)}</span>'
            f'<span class="cvd" title="Protanopia / Deuteranopia / Tritanopia">{cvd_badge}</span></span></header>'
            f'{code_html}<div class="chips">{chips}</div></article>'
        )

    counts = {
        "all": len(palettes),
        "dark": sum(1 for p in palettes.values() if mode_tag(p) == "dark"),
        "oled": sum(1 for p in palettes.values() if mode_tag(p) == "oled"),
        "light": sum(1 for p in palettes.values() if mode_tag(p) == "light"),
        "hc": sum(1 for p in palettes.values() if mode_tag(p) == "hc"),
    }
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>EVA Noctis — Interactive Palette Gallery ({counts["all"]} Themes)</title>
<style>
  :root {{ --bg:#0b0c10; --card:#13161f; --border:#252a38; --fg:#e8ecf5; --muted:#95a0b8; --accent:#39ff14; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; padding:24px; background:var(--bg); color:var(--fg); font:14px/1.5 system-ui,-apple-system,sans-serif; }}
  .wrap {{ max-width:1360px; margin:0 auto; }}
  h1 {{ margin:0 0 6px; font-size:26px; letter-spacing:-0.02em; }}
  .sub {{ margin:0 0 18px; color:var(--muted); }}
  .controls {{ display:flex; flex-wrap:wrap; gap:8px; align-items:center; margin-bottom:20px; }}
  .fbtn {{ background:var(--card); color:var(--fg); border:1px solid var(--border); border-radius:999px; padding:6px 14px; cursor:pointer; font-size:13px; }}
  .fbtn.active {{ border-color:var(--accent); color:var(--accent); }}
  #q {{ margin-left:auto; background:var(--card); color:var(--fg); border:1px solid var(--border); border-radius:8px; padding:7px 12px; min-width:220px; font-size:13px; }}
  .grid {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(360px,1fr)); gap:16px; }}
  .card {{ background:var(--card); border:1px solid var(--border); border-radius:12px; padding:14px; display:flex; flex-direction:column; gap:10px; }}
  .card.hidden {{ display:none; }}
  .card header {{ display:flex; justify-content:space-between; align-items:center; gap:8px; }}
  .card h3 {{ margin:0; font-size:15px; }}
  .meta {{ display:flex; gap:8px; align-items:center; font-size:11.5px; color:var(--muted); }}
  .pill {{ padding:2px 8px; border-radius:999px; font-weight:600; font-size:11px; border:1px solid var(--border); }}
  .p-oled {{ background:#000; color:#fff; }} .p-light {{ background:#eef2f7; color:#18202c; }}
  .p-dark {{ background:#1b2030; color:#dce4f5; }} .p-hc {{ background:#ffd426; color:#000; }}
  .code {{ border:1px solid; border-radius:8px; overflow:hidden; font:12px/1.55 "JetBrains Mono","Fira Code",ui-monospace,monospace; }}
  .code .bar {{ display:flex; justify-content:space-between; padding:5px 10px; font-size:11px; }}
  .code pre {{ margin:0; padding:10px; overflow-x:auto; }}
  .ansi {{ display:flex; gap:3px; padding:6px 10px; }}
  .adot {{ flex:1; height:10px; border-radius:2px; border:1px solid rgba(128,128,128,0.28); }}
  .chips {{ display:flex; flex-wrap:wrap; gap:5px; }}
  .chip {{ display:inline-flex; align-items:center; gap:5px; padding:3px 6px; border-radius:5px; background:#0d1017; border:1px solid var(--border); color:var(--muted); font:11px ui-monospace,monospace; cursor:pointer; }}
  .chip:hover {{ border-color:#64748b; color:var(--fg); }}
  .chip i {{ width:11px; height:11px; border-radius:2px; border:1px solid rgba(128,128,128,0.4); }}
  #toast {{ position:fixed; bottom:20px; right:20px; background:#1e293b; color:#f8fafc; padding:8px 14px; border-radius:8px; border:1px solid #475569; opacity:0; pointer-events:none; transition:opacity .15s; font-size:12.5px; }}
  #toast.show {{ opacity:1; }}
</style>
</head>
<body>
<div class="wrap">
  <h1>EVA Noctis — Interactive Palette Gallery</h1>
  <p class="sub">{counts["all"]} Evangelion-inspired themes (Neon Genesis Evangelion TV/EoE, Rebuild of Evangelion, Angels &amp; NERV/MAGI). Click any hex swatch to copy.</p>
  <div class="controls">
    <button class="fbtn active" data-filter="all">All ({counts["all"]})</button>
    <button class="fbtn" data-filter="dark">Dark ({counts["dark"]})</button>
    <button class="fbtn" data-filter="oled">OLED ({counts["oled"]})</button>
    <button class="fbtn" data-filter="light">Light ({counts["light"]})</button>
    <button class="fbtn" data-filter="hc">High Contrast ({counts["hc"]})</button>
    <input id="q" type="search" placeholder="Filter themes (e.g. eva-00, leliel, mark06)...">
  </div>
  <div class="grid">{"".join(cards)}</div>
</div>
<div id="toast">Copied</div>
<script>
  let mode = "all";
  const cards = [...document.querySelectorAll(".card")];
  const q = document.getElementById("q");
  const toast = document.getElementById("toast");
  function apply() {{
    const term = q.value.trim().toLowerCase();
    for (const c of cards) {{
      const okMode = mode === "all" || c.dataset.mode === mode;
      const okText = !term || c.dataset.name.includes(term);
      c.classList.toggle("hidden", !(okMode && okText));
    }}
  }}
  document.querySelectorAll(".fbtn").forEach(b => b.addEventListener("click", () => {{
    document.querySelectorAll(".fbtn").forEach(x => x.classList.remove("active"));
    b.classList.add("active"); mode = b.dataset.filter; apply();
  }}));
  q.addEventListener("input", apply);
  document.addEventListener("click", e => {{
    const chip = e.target.closest(".chip");
    if (!chip) return;
    navigator.clipboard?.writeText(chip.dataset.hex);
    toast.textContent = "Copied " + chip.dataset.hex;
    toast.classList.add("show");
    clearTimeout(window._t);
    window._t = setTimeout(() => toast.classList.remove("show"), 1100);
  }});
</script>
</body>
</html>
"""


def main():
    palettes = B["P"]
    OUT_PNG.mkdir(parents=True, exist_ok=True)
    wanted = {f"{key}.png" for key in palettes}
    for stale in OUT_PNG.glob("*.png"):
        if stale.name not in wanted:
            stale.unlink()
    for key, p in palettes.items():
        (OUT_PNG / f"{key}.png").write_bytes(render_strip_png(p))
    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(render_html(palettes))
    print(f"ok {len(palettes)} palette strips in {OUT_PNG.relative_to(ROOT)} + {OUT_HTML.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
