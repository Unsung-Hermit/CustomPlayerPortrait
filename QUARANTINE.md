# Custom Player Portrait — quarantine notes

GitHub / Nexus reviewer notes. **End users:** open `README.md` (the same user guide that ships in the Nexus Main file). This `QUARANTINE.md` is **not** packed into the Nexus ZIP or into `dist/CustomPlayerPortrait/`.

This repository is the source for the Nexus **Main file** of [Custom Player Portrait](https://www.nexusmods.com/mechwarrior5mercenaries/mods/1621) (mod 1621). Companion Optional files on the same page: CustomPortraitKit (vanilla texture replace) and CustomPortraitSlots (adds new portrait slots). Those two are separate repositories.

Intended remote: `Unsung-Hermit/CustomPlayerPortrait`. Creating the GitHub repository, adding the remote, push, and publish settings are done by the maintainer.

## What this mod is

A Windows-only MechWarrior 5: Mercenaries mod. The player puts `Resources\portrait.png` (or `.jpg` / `.jpeg`), double-clicks `bake_portrait.bat`, and restarts the game. The bake step rewrites only `Paks\CustomPlayerPortrait.pak` so the commander portrait (`/Game/UI/Textures/Pilots/Commander_Pilot`) shows that image.

No MW5 Mod Editor is required. No Python install is required.

## Distribution tree (`dist/`)

The uploaded Nexus Main file is Custom Player Portrait **1.4**. The tracked staged tree is intended to match that archive:

[`dist/CustomPlayerPortrait/`](dist/CustomPlayerPortrait/)

`Tools\stage_release.ps1` rebuilds `dist\CustomPlayerPortrait\` from the 14 shipped files only. It does **not** copy:

- `Tools\bake_portrait.py`
- `QUARANTINE.md`
- `.gitignore`
- `Tools\stage_release.ps1`

The 1.4 ZIP has **no** Python source. The matching source for the frozen baker is the repository-root file:

[`Tools/bake_portrait.py`](Tools/bake_portrait.py)

A later Main-file upload may add `.py` to the ZIP, matching Kit / Slots. This 1.4 tree does not.

`README.md` in this repository is the user guide that ships in the ZIP. It is not rewritten for quarantine.

## Contents of the 1.4 / `dist` tree

```
CustomPlayerPortrait\README.md
CustomPlayerPortrait\mod.json
CustomPlayerPortrait\bake_portrait.bat
CustomPlayerPortrait\Paks\CustomPlayerPortrait.pak
CustomPlayerPortrait\Resources\Icon128.png
CustomPlayerPortrait\Resources\portrait.jpg
CustomPlayerPortrait\Tools\bake_portrait.exe
CustomPlayerPortrait\Tools\repak.exe
CustomPlayerPortrait\Tools\repak_LICENSE-MIT.txt
CustomPlayerPortrait\Tools\repak_LICENSE-APACHE.txt
CustomPlayerPortrait\Tools\cooked\Commander_Pilot.uasset
CustomPlayerPortrait\Tools\cooked\Commander_Pilot.uexp
CustomPlayerPortrait\Tools\pak_template\MW5Mercs\Config\Input\CustomPlayerPortraitInput.ini
CustomPlayerPortrait\Tools\pak_template\MW5Mercs\Config\Tags\CustomPlayerPortraitTags.ini
```

`mod.json` ships `version` 1.4 and `gameVersion` 1.14.390. Those values are part of the current Main file and are not changed for this repository setup.

## What each helper tool does

**bake_portrait.bat** — Thin launcher. If a portrait image exists in `Resources`, it runs `Tools\bake_portrait.exe`. No network I/O in the batch file.

**Tools\bake_portrait.exe** — PyInstaller one-file build of `Tools\bake_portrait.py`. Loads the local portrait image, converts it to 256×256 DXT5, patches the cooked `Commander_Pilot` template `.uexp`, then runs local `Tools\repak.exe` to rebuild `Paks\CustomPlayerPortrait.pak`.

**Tools\repak.exe** — Third-party Unreal `.pak` CLI. On the author’s machine, `repak --version` prints `repak_cli 0.2.3`. Obtained from the public release [trumank/repak v0.2.3](https://github.com/trumank/repak/releases/tag/v0.2.3) and not modified. MIT / Apache-2.0 license texts are included. Used only as a local CLI for packing and listing `.pak` files.

## Network

`Tools\bake_portrait.py` imports the Python standard library, plus third-party Pillow and etcpak **inside the functions that use them**. The application source contains no download, upload, socket, HTTP client, or auto-update logic.

The built `bake_portrait.exe` may still contain unused standard-library modules capable of network communication, because PyInstaller can bundle modules that the app does not call. The claim above is limited to the application’s own source: it does not implement network functionality.

## How the .exe was built

`bake_portrait.exe` was produced as a one-file PyInstaller build of `Tools\bake_portrait.py` at the time of the 1.4 release. This repository does **not** include a freeze script, and the current 1.4 files are not rebuilt here.

A rebuild does **not** guarantee a bit-for-bit identical `.exe` or matching SHA-256 hashes.

Archive-level SHA-256 and VirusTotal links are provided in the Nexus support email for each upload, not hard-coded here.

## Maintainer command

```bat
Tools\stage_release.ps1
```

That writes `dist\CustomPlayerPortrait\` for git tracking and for reviewers to match against the Nexus Main file. Keep `*.zip` out of the repo.

---

## 日本語

このファイルは GitHub / 検疫担当向けです。利用者向け手順は配布物と同じ `README.md` です。`QUARANTINE.md` は Nexus ZIP にも `dist\CustomPlayerPortrait\` にも入れません。

Nexus Main file（Custom Player Portrait 1.4）と照合するツリーは `dist\CustomPlayerPortrait\` です。1.4 ZIP に `.py` は無く、対応ソースはリポジトリ根の `Tools\bake_portrait.py` です。`Tools\stage_release.ps1` は配布 14 ファイルだけで `dist` を作ります。

`bake_portrait.py` は標準ライブラリと、使用箇所の関数内での Pillow / etcpak だけを import します。ダウンロード等のネットワーク処理はありません。`bake_portrait.exe` は当時の one-file PyInstaller 成果物で、再ビルドしてもハッシュ一致は保証しません。`repak.exe` は 0.2.3 の未改変です。
