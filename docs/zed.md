# Zed themes

All 40 palettes are also available for the [Zed](https://zed.dev/) editor as a single theme family file in [`zed/themes/eva-noctis.json`](https://github.com/RavenEibu/eva-noctis/blob/main/zed/themes/eva-noctis.json) (schema `v0.2.0`). They are not part of the VS Code extension, so get them from the repository.

## Install

From a clone of the repository:

```bash
mkdir -p ~/.config/zed/themes
cp zed/themes/eva-noctis.json ~/.config/zed/themes/
```

Or download the single file directly:

```bash
mkdir -p ~/.config/zed/themes
curl -fsSL https://raw.githubusercontent.com/RavenEibu/eva-noctis/main/zed/themes/eva-noctis.json \
  -o ~/.config/zed/themes/eva-noctis.json
```

## Activate

Open the theme selector (`Ctrl+K Ctrl+T` / `Cmd+K Cmd+T`) and pick any theme starting with `Noctis (`, or set a system-following light/dark pair in `~/.config/zed/settings.json`:

```json
{
  "theme": {
    "mode": "system",
    "light": "Noctis (EVA Mark.06)",
    "dark": "Noctis (EVA-01)"
  }
}
```

## Go back

Choose another theme in Zed's theme selector, then delete `~/.config/zed/themes/eva-noctis.json`.

## What they cover

Every theme defines Zed's UI chrome, borders, 46 syntax captures, 8 collaboration player colors, diagnostic/Git statuses, and all 16 ANSI terminal colors (plus dim variants) matching the VS Code and [terminal themes](https://github.com/RavenEibu/eva-noctis/blob/main/docs/terminals.md). Text keeps the same contrast targets (4.5:1 syntax, 4:1 comments, 7:1 in high contrast), and the nine OLED themes keep all primary surfaces at true `#000000`.
