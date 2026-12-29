# T3 Code themes

The palettes are also available for [T3 Code](https://github.com/pingdotgg/t3code), on desktop and web, in [`t3code/themes`](https://github.com/RavenEibu/eva-noctis/tree/main/t3code/themes). They are not part of the VS Code extension, so get them from the repository.

The 38 themes are packed in 32 files. EVA-00, EVA-00 Prototype, EVA-01, EVA-02, EVA-08 and EVA Mark.06 hold a light and a dark version in one file, and T3 Code switches between them with your system. The dark side of the two EVA-00 themes is their OLED version.

## Install

From a clone of the repository:

```bash
mkdir -p ~/.t3/userdata/themes
cp t3code/themes/*.json ~/.t3/userdata/themes/
```

T3 Code reads up to 32 files from that folder. If you already have themes there, copy only the ones that you want.

To add a single theme without touching the folder, choose **Create theme** in Settings > Appearance and import its file.

## Activate

Open Settings > Appearance and choose the theme. Set the appearance to follow the system if you want the light and dark pairs to switch by themselves.

## Go back

Choose another theme in Settings > Appearance, then delete `~/.t3/userdata/themes/noctis-*.json`.

## Update from an earlier version

Some themes that used to have their own file are now inside a pair. Delete these if you have them: `noctis-eva-00-oled.json`, `noctis-eva-00-prototype-oled.json`, `noctis-eva-01-light.json`, `noctis-eva-02-light.json`, `noctis-eva-08-light.json` and `noctis-eva-mark06-dark.json`.

## What they cover

Each file sets all of T3 Code's color roles: window, sidebar, composer, messages, code blocks, search and terminal. Text keeps the same contrast targets as the editor themes (4.5:1, or 7:1 in high contrast), and the OLED versions keep the canvas, sidebar and terminal true black. T3 Code cannot recolor the terminal's ANSI output; for that, use the [terminal themes](https://github.com/RavenEibu/eva-noctis/blob/main/docs/terminals.md).

A theme's id is its file name without the extension, such as `noctis-eva-01` or `noctis-magi-oled`.
