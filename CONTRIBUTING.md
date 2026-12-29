# Contributing

Everything is generated from `scripts/palettes.toml`; do not edit files under `themes/`, `terminals/*/themes/`, `t3code/themes/`, `zed/themes/`, `images/palettes/` or `docs/palettes.html` by hand.

```bash
bash scripts/build_all.sh --check   # clone the pinned Noctis base, regenerate, test, package, fail if outputs are stale
bash scripts/smoke_terminals.sh     # load the themes with whichever terminals you have installed
bash scripts/check_vsce.sh          # the VSIX ships what `vsce package` would ship (needs node)
python3 scripts/accessibility.py    # ANSI colors that look alike; add --write to refresh the color-vision table in the README
```

## Changing or adding a palette
1. Edit `scripts/palettes.toml` (a variant can `extends` another palette and override only what changes). Register new palettes in `package.json`, update counts in `scripts/package.py` and the docs (`tests/test_counts.py` finds the ones you miss), and add a row in `README.md`. T3 Code reads at most 32 files, so a new theme there needs a light/dark partner in `PAIRS` (`scripts/t3code.py`).
2. Run `bash scripts/build_all.sh`. Text colors are adjusted automatically to the contrast targets, and `scripts/palettes_preview.py` regenerates `images/palettes/*.png` and `docs/palettes.html` with zero external dependencies; packaging fails if a target is missed.
3. Commit the regenerated `themes/`, `terminals/`, `t3code/`, `zed/`, `images/palettes/`, `docs/palettes.html`, `docs/color-vision.md` and `README.md` together with the palette change.

## Adding a terminal format
Write a renderer in `scripts/formats.py`, add it to `FORMATS`, add its parser to `parse_extra` and `EXTRA_TERMINALS` in `scripts/package.py` so its colors are compared with the VS Code terminal, and (if it is just a folder of files) add it to `SIMPLE` in `terminals/install.sh`. Prefer validating it with the real application and say in the README how it was checked.

## Adding an editor or app
Write a generator like `scripts/zed.py` or `scripts/t3code.py`, call it from `scripts/build_all.sh`, add tests for its schema, contrast and OLED surfaces, exclude its folder in `.vscodeignore`, and add a page in `docs/` that explains how to install it, activate it and go back.

## Conventions
- Keep `install.sh` shellcheck-clean (`shellcheck -S warning`) and bash 3.2 compatible.
- Anything the README promises (contrast, true-black OLED, parity) must be enforced by `scripts/package.py` or by a test (`tests/test_t3code.py`, `tests/test_zed.py`).
- Links and images in `README.md` and `CHANGELOG.md` use full `https://` URLs: the Marketplace page cannot resolve paths relative to the repository.
- `package.json` keeps 30 keywords or fewer, the VS Code limit.
- A new or changed theme also needs its entry in `docs/themes.md`. Say which version of Evangelion it follows and check the design before describing it.

## Releasing
1. Pick the version following "Stability and support" in the README. Bump `package.json` and add the entry in `CHANGELOG.md`.
2. Merge with CI green, then create an annotated tag on that commit: `git tag -a vX.Y.Z -m "EVA Noctis X.Y.Z"` and `git push origin refs/tags/vX.Y.Z`.
3. The release workflow checks that the tag matches `package.json`, then publishes the VSIX, the terminals zip and `SHA256SUMS` on GitHub.
4. The Marketplace is not automatic: download that VSIX and upload it by hand from the publisher page. The VSIX carries the VS Code and terminal themes; T3 Code and Zed users get theirs from the repository, so a release that only touches those does not need a new upload.
5. Check that the [Marketplace page](https://marketplace.visualstudio.com/items?itemName=RavenEibu.eva-noctis) shows the new version.
