# Troubleshooting

## VS Code

**The themes do not appear in the picker.** Open it with `Ctrl+K Ctrl+T` (`Cmd+K Cmd+T` on macOS) and type `Noctis (`. If nothing shows up, check in the Extensions view that EVA Noctis is enabled, then run **Developer: Reload Window**.

**I see "Noctis" themes that are not in the list.** The original [Noctis](https://github.com/liviuschera/noctis) extension uses similar names. The themes of this one always have the variant in parentheses, like `Noctis (EVA-01)`.

**The theme changes by itself.** `window.autoDetectColorScheme` follows your system. Set `workbench.preferredDarkColorTheme` and `workbench.preferredLightColorTheme`, or turn the setting off.

**A high contrast theme appeared without choosing it.** VS Code switches when your system is in high contrast mode. Turn off `window.autoDetectHighContrast` to avoid it.

**Some colors do not match the previews.** Look for `workbench.colorCustomizations` or `editor.tokenColorCustomizations` in your `settings.json`: they override any theme.

**A language looks wrong.** Run **Developer: Inspect Editor Tokens and Scopes** on the word, and [open an issue](https://github.com/RavenEibu/eva-noctis/issues) with the theme name, a short code sample and what it shows.

**I want an earlier version.** Right-click the extension and choose **Install Another Version**, or download the `.vsix` from the [releases](https://github.com/RavenEibu/eva-noctis/releases).

## Terminals

**The theme is installed but nothing changed.** Installing only copies files. Activate one with `--apply` in kitty and Ghostty, or add the line for your terminal from [Terminal themes](https://github.com/RavenEibu/eva-noctis/blob/main/docs/terminals.md), then reload or open a new window.

**`unknown theme`.** Names are case sensitive and use dashes: `EVA-01-Light`, not `eva-01 light`. `bash terminals/install.sh --list` prints them all.

**`not found, skipping`.** The installer did not detect that terminal. Ask for it by name, for example `--alacritty`, and it is installed anyway.

**Alacritty ignores the theme.** Before 0.14, `import` goes at the top level of `alacritty.toml`, not under `[general]`.

**foot reports an error in the theme.** The files need foot 1.26 or newer.

**WezTerm does not find the scheme.** Add `config.color_scheme_dirs` as shown in [Terminal themes](https://github.com/RavenEibu/eva-noctis/blob/main/docs/terminals.md#wezterm).

**An OLED theme does not look black.** Set `background_opacity 1.0` in kitty or `background-opacity = 1` in Ghostty: a translucent black shows what is behind it.

**Colors look washed out inside tmux.** Check that both the terminal and tmux have true color enabled. The tmux themes only color its own interface.

**`Checksum mismatch`.** The downloaded archive is not the one that `EVA_NOCTIS_SHA256` describes. That hash is for the source archive of the exact tag or commit in `EVA_NOCTIS_REF`, not for the files listed in `SHA256SUMS`.

## T3 Code

**Some themes are missing.** T3 Code reads up to 32 files from its themes folder. Remove the ones that you do not use, including the [old files](https://github.com/RavenEibu/eva-noctis/blob/main/docs/t3-code.md#update-from-an-earlier-version) from earlier versions.

## Zed

**The themes do not appear.** Zed reads the themes folder when it starts, so restart it. The file goes in `~/.config/zed/themes/` on Linux and macOS, and in `%APPDATA%\Zed\themes\` on Windows.

**The theme changes by itself.** With `"mode": "system"` Zed follows your system between the `light` and `dark` themes in `settings.json`. Use `"mode": "dark"` or `"mode": "light"` to keep one.

**A theme looks older than the previews.** The file does not update by itself: [download it again](https://github.com/RavenEibu/eva-noctis/blob/main/docs/zed.md#install).
