# Terminal themes

The 38 themes are available for 13 terminal formats, in the [`terminals`](https://github.com/RavenEibu/eva-noctis/tree/main/terminals) folder of the repository. The same folder ships inside the VS Code extension. Every file defines at least the background, the foreground and the 16 ANSI colors (tmux and Zellij use the palette for their own interface).

- [Get the files](#get-the-files)
- [Installer for Linux and macOS](#installer-for-linux-and-macos): kitty, Ghostty, Alacritty, WezTerm, foot, Konsole, Zellij, tmux and Xresources
- [Windows Terminal](#windows-terminal)
- [Each terminal, step by step](#each-terminal-step-by-step)

Theme files are called `Noctis-` plus the theme name with dashes: `Noctis-EVA-01`, `Noctis-EVA-01-Berserk`, `Noctis-MAGI`, `Noctis-NERV-HC`. `bash install.sh --list` prints them all, without the `Noctis-` prefix.

## Get the files

Any of these works:

- **Installer:** it downloads the themes by itself, see below.
- **Release zip:** download `eva-noctis-terminals-<version>.zip` and `SHA256SUMS` from the [latest release](https://github.com/RavenEibu/eva-noctis/releases/latest), check it with `sha256sum -c SHA256SUMS --ignore-missing` and unzip it. The files are in `eva-noctis-terminals/`.
- **Repository:** `git clone https://github.com/RavenEibu/eva-noctis.git`. The files are in `eva-noctis/terminals/`.
- **VS Code extension:** if you already have it, the files are in `~/.vscode/extensions/raveneibu.eva-noctis-*/terminals/`.

The manual steps below assume that you are in the folder that contains `terminals/`. With the release zip, that folder is called `eva-noctis-terminals/` instead.

## Installer for Linux and macOS

```bash
curl -fsSL https://raw.githubusercontent.com/RavenEibu/eva-noctis/main/terminals/install.sh | bash
```

Without flags it opens a menu for kitty and Ghostty: install, activate a dark and light pair (EVA-01 and EVA-00 unless you choose others) or uninstall. The other terminals use flags:

```bash
bash terminals/install.sh --alacritty --tmux --apply --dark EVA-13 --light Tabris
```

To pass flags to the downloaded script, add `-s --`:

```bash
curl -fsSL https://raw.githubusercontent.com/RavenEibu/eva-noctis/main/terminals/install.sh | bash -s -- --foot --apply
```

| Flag | What it does |
| --- | --- |
| `--install` / `--uninstall` | What to do. Installing is the default. |
| `--kitty` `--ghostty` `--alacritty` `--wezterm` `--foot` `--konsole` `--zellij` `--tmux` `--xresources` | Limit it to those terminals. With none, it uses every terminal it detects. |
| `--apply` | Activates the pair in kitty and Ghostty. For the others it prints the line to add to your config. |
| `--dark NAME` `--light NAME` | The pair for `--apply`. |
| `--list` | Lists the theme names. |
| `--status` | Shows what is installed and which pair is active. |
| `--dry-run` | Prints what would change and touches nothing. |
| `--help` | Shows the options. |

| Variable | What it does |
| --- | --- |
| `EVA_NOCTIS_REF` | Downloads a tag or commit instead of `main`, for example `EVA_NOCTIS_REF=v1.0.0`. |
| `EVA_NOCTIS_SHA256` | Checks the downloaded archive against this hash and stops if it differs. |
| `EVA_NOCTIS_URL` | Downloads the archive from another address, for mirrors. |

What it changes:

- Theme files are copied to each terminal's themes folder. Existing themes from other projects are not touched.
- With `--apply`, kitty gets `dark-theme.auto.conf` and `light-theme.auto.conf`, and Ghostty gets one `theme =` line. If you already had those, the originals are kept as `*.pre-eva-noctis`.
- No other config file is edited.

`--uninstall` removes the theme files. In kitty and Ghostty it also undoes `--apply` and brings back what you had before. In the others, remove the line that you added.

## Windows Terminal

From the `terminals` folder:

```powershell
powershell -ExecutionPolicy Bypass -File install.ps1
```

It adds the 38 schemes as a fragment for your user, without admin rights and without editing `settings.json`. Restart Windows Terminal, then choose a scheme in a profile under Settings > Appearance, or set it in `settings.json`:

```json
"colorScheme": "Noctis (EVA-01)"
```

- **Preview:** add `-DryRun` to see what would change.
- **Go back:** choose another scheme in the profile, then run the script with `-Uninstall`.
- **Without the script:** paste one object from `terminals/windows-terminal/themes/` into the `"schemes"` list of `settings.json`.

## Each terminal, step by step

### kitty

```bash
mkdir -p ~/.config/kitty/themes
cp terminals/kitty/themes/*.conf ~/.config/kitty/themes/
```

- **Activate:** run `kitten themes` and look under *Custom*, or add `include themes/Noctis-EVA-01.conf` to `kitty.conf`.
- **Follow the system:** copy a dark theme to `~/.config/kitty/dark-theme.auto.conf` and a light one to `~/.config/kitty/light-theme.auto.conf`.
- **Reload:** `Ctrl+Shift+F5`.
- **Go back:** remove the `include` line or the two `.auto.conf` files, then delete `~/.config/kitty/themes/Noctis-*.conf`.

### Ghostty

```bash
mkdir -p ~/.config/ghostty/themes
cp terminals/ghostty/themes/* ~/.config/ghostty/themes/
```

- **Activate:** in `~/.config/ghostty/config` (or `config.ghostty`), set `theme = Noctis-EVA-01`.
- **Follow the system:** `theme = light:Noctis-EVA-00,dark:Noctis-EVA-01`.
- **Reload:** `Ctrl+Shift+,`.
- **Go back:** remove the `theme` line and delete `~/.config/ghostty/themes/Noctis-*`.

### Alacritty

Needs 0.13 or newer, the first versions with TOML.

```bash
mkdir -p ~/.config/alacritty/themes
cp terminals/alacritty/themes/*.toml ~/.config/alacritty/themes/
```

- **Activate:** add this to `alacritty.toml`. Before 0.14, put `import` at the top level instead of under `[general]`.

  ```toml
  [general]
  import = ["~/.config/alacritty/themes/Noctis-EVA-01.toml"]
  ```

- **Go back:** remove the import and delete `~/.config/alacritty/themes/Noctis-*.toml`.

### WezTerm

```bash
mkdir -p ~/.config/wezterm/colors
cp terminals/wezterm/themes/*.toml ~/.config/wezterm/colors/
```

- **Activate:** in `wezterm.lua`, set `config.color_scheme = "Noctis-EVA-01"`. If the scheme is not found, add `config.color_scheme_dirs = { wezterm.config_dir .. "/colors" }`.
- **Follow the system:**

  ```lua
  config.color_scheme = wezterm.gui.get_appearance():find("Dark") and "Noctis-EVA-01" or "Noctis-EVA-00"
  ```

- **Go back:** remove those lines and delete `~/.config/wezterm/colors/Noctis-*.toml`.

### foot

Needs 1.26 or newer, the first version with `[colors-dark]` and `[colors-light]`.

```bash
mkdir -p ~/.config/foot/themes
cp terminals/foot/themes/*.ini ~/.config/foot/themes/
```

- **Activate:** add `include=~/.config/foot/themes/Noctis-EVA-01.ini` to `foot.ini` and open a new window.
- **Go back:** remove the `include` line and delete `~/.config/foot/themes/Noctis-*.ini`.

### Konsole

```bash
mkdir -p ~/.local/share/konsole
cp terminals/konsole/themes/*.colorscheme ~/.local/share/konsole/
```

- **Activate:** Settings > Edit Current Profile > Appearance, then choose `Noctis (EVA-01)`.
- **Go back:** choose another scheme there and delete `~/.local/share/konsole/Noctis-*.colorscheme`.

### Zellij

```bash
mkdir -p ~/.config/zellij/themes
cp terminals/zellij/themes/*.kdl ~/.config/zellij/themes/
```

- **Activate:** add `theme "noctis-eva-01"` to `config.kdl`. Names are lowercase here.
- **Go back:** remove the `theme` line and delete `~/.config/zellij/themes/Noctis-*.kdl`.

### tmux

These color the status bar, panes, messages and selection. The colors of the text come from the terminal that tmux runs in.

```bash
mkdir -p ~/.config/tmux/themes
cp terminals/tmux/themes/*.conf ~/.config/tmux/themes/
```

- **Activate:** add `source-file ~/.config/tmux/themes/Noctis-EVA-01.conf` to `tmux.conf`, then run `tmux source-file` on that config.
- **Go back:** remove the line, delete `~/.config/tmux/themes/Noctis-*.conf` and restart the tmux server.

### Xresources (xterm, urxvt, st)

```bash
mkdir -p ~/.config/xresources/themes
cp terminals/xresources/themes/* ~/.config/xresources/themes/
```

- **Activate:** add `#include "/home/you/.config/xresources/themes/Noctis-EVA-01"` to `~/.Xresources`, with your own full path, then run `xrdb -merge ~/.Xresources` and open a new window. `st` reads these values only with its Xresources patch.
- **Go back:** remove the line, delete the files and log in again, or load your previous resources with `xrdb`.

### iTerm2

- **Install:** Settings > Profiles > Colors > Color Presets > Import, then choose files from `terminals/iterm2/themes/`.
- **Activate:** choose the preset in the same menu.
- **Go back:** choose another preset there.

### Warp

Copy the files to the themes folder of your system:

| System | Folder |
| --- | --- |
| macOS | `~/.warp/themes/` |
| Linux | `~/.local/share/warp-terminal/themes/` |
| Windows | `%APPDATA%\warp\Warp\data\themes\` |

- **Install, on Linux:** `mkdir -p ~/.local/share/warp-terminal/themes && cp terminals/warp/themes/*.yaml ~/.local/share/warp-terminal/themes/`
- **Activate:** Settings > Appearance > Themes. Warp can take a few minutes to notice a new folder; restarting it also works.
- **Go back:** choose another theme and delete the `Noctis-*.yaml` files.

### Termux

- **Install and activate:** `cp terminals/termux/themes/Noctis-EVA-01.properties ~/.termux/colors.properties`, then `termux-reload-settings`. This replaces your current colors, so copy the old file first if you want to keep it.
- **Go back:** restore your file, or delete `~/.termux/colors.properties`, and run `termux-reload-settings` again.
