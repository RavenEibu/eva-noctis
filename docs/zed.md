# Zed themes

All 40 palettes are also available for the [Zed](https://zed.dev/) editor as a single theme family file in [`zed/themes/eva-noctis.json`](https://github.com/RavenEibu/eva-noctis/blob/main/zed/themes/eva-noctis.json) (schema `v0.2.0`). They are not part of the VS Code extension, so get them from the repository.

## Install

On Linux and macOS, download the file into Zed's themes folder:

```bash
mkdir -p ~/.config/zed/themes
curl -fsSL https://raw.githubusercontent.com/RavenEibu/eva-noctis/main/zed/themes/eva-noctis.json \
  -o ~/.config/zed/themes/eva-noctis.json
```

On Windows, in PowerShell:

```powershell
New-Item -ItemType Directory -Force "$env:APPDATA\Zed\themes" | Out-Null
Invoke-WebRequest https://raw.githubusercontent.com/RavenEibu/eva-noctis/main/zed/themes/eva-noctis.json -OutFile "$env:APPDATA\Zed\themes\eva-noctis.json"
```

Or copy it from a clone of the repository:

```bash
mkdir -p ~/.config/zed/themes
cp zed/themes/eva-noctis.json ~/.config/zed/themes/
```

Restart Zed so that it loads the file. To update, download it again over the old one.

## Activate

Open the theme selector (`Ctrl+K Ctrl+T` / `Cmd+K Cmd+T`) and pick any theme starting with `Noctis (`, or set a light/dark pair that follows your system in `settings.json` (`~/.config/zed/settings.json` on Linux and macOS):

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

Choose another theme in Zed's theme selector, then delete `eva-noctis.json` from the themes folder.

## Choose a theme

The names are the same as in VS Code, so [Themes](https://github.com/RavenEibu/eva-noctis/blob/main/docs/themes.md) and [Color vision deficiency](https://github.com/RavenEibu/eva-noctis/blob/main/docs/color-vision.md) also apply here.

## What they cover

Every theme defines Zed's UI chrome, borders, 46 syntax captures, 8 collaboration player colors, diagnostic/Git statuses, and all 16 ANSI terminal colors (plus dim variants) matching the VS Code and [terminal themes](https://github.com/RavenEibu/eva-noctis/blob/main/docs/terminals.md). Text keeps the same contrast targets (4.5:1 syntax, 4:1 comments, 7:1 in high contrast), and the nine OLED themes keep all primary surfaces at true `#000000`.
