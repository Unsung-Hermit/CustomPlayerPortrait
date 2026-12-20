# Custom Player Portrait

English / [日本語](#日本語)

Turns `Resources\portrait.png` (or `.jpg` / `.jpeg`) into your commander's (player's) portrait in MechWarrior 5: Mercenaries.
No MW5 Mod Editor needed. No Python install needed.

## Requirements

- Windows

## How to use

1. Put your image in `Resources` as `portrait.png`, `portrait.jpg`, or `portrait.jpeg`. If more than one exists, `portrait.png` is used.
2. Double-click `bake_portrait.bat` (next to `mod.json`). It works while the mod is in your Mods folder.
3. When the window shows `Done. Restart the game to see the new portrait.`, press any key to close it.
4. Restart the game.

The bat only rewrites `Paks\CustomPlayerPortrait.pak`. It doesn't touch any other file.

## About the image

- PNG, JPG, or JPEG. Other formats need converting first.
- Any size works. It is center-cropped (cover) to 256x256 before conversion, so the aspect ratio is kept and the edges may be cut off.
- Phone photos: EXIF orientation is applied automatically.
- PNG transparency is kept. The UI background shows through transparent areas. JPG has no transparency.
- The in-game texture is 256x256 with DXT5 compression, so fine details degrade a little.
- A small image gets scaled up into a blurry portrait. For a deliberately rough look, pixelate the source image yourself first.

## Notes

- Every time you change the image, run the bat and restart the game. Changes don't apply while the game is running.
- Updating the mod (installing over it) also overwrites `Resources\portrait.png` and the pak. Keep a copy of your image somewhere else, and run the bat again after updating.
- Other portrait mods that overwrite the same asset (`/Game/UI/Textures/Pilots/Commander_Pilot`) can't be used together. The portrait from whichever mod loads later is shown.

## Troubleshooting

| Message | What to do |
| --- | --- |
| `Resources\portrait.png / portrait.jpg / portrait.jpeg not found.` | Put your image in the `Resources` folder as `portrait.png`, `portrait.jpg`, or `portrait.jpeg`. |
| `Tools\bake_portrait.exe not found.` / `... not found. Reinstall the mod.` | Files in the `Tools` folder are missing. Reinstall the mod. |
| Antivirus blocks `bake_portrait.exe` | Allow / unblock the file. It is the bundled portrait converter (PyInstaller). |

## Third-party tools

The pak is built with the included `Tools\repak.exe` ([repak](https://github.com/trumank/repak)).
repak is licensed under MIT / Apache-2.0. The license texts are `Tools\repak_LICENSE-MIT.txt` and `Tools\repak_LICENSE-APACHE.txt`.

`Tools\bake_portrait.exe` is a frozen build of the included bake script (Pillow + etcpak via PyInstaller).

---

## 日本語

`Resources\portrait.png`（または `.jpg` / `.jpeg`）の画像を、MechWarrior 5: Mercenaries のコマンダー（プレイヤー）のポートレートにするMOD。
MW5 Mod Editor は要らない。Python のインストールも不要。

## 必要なもの

- Windows

## 使い方

1. `Resources` に `portrait.png` / `portrait.jpg` / `portrait.jpeg` のいずれかを置く。複数ある場合は `portrait.png` が使われる。
2. `mod.json` と同じ場所にある `bake_portrait.bat` をダブルクリックする。Mods フォルダに入れたままで実行できる。
3. ウィンドウに `Done. Restart the game to see the new portrait.` と出たら、何かキーを押して閉じる。
4. ゲームを再起動する。

bat が書き換えるのは `Paks\CustomPlayerPortrait.pak` だけ。ほかのファイルには触らない。

## 画像について

- PNG / JPG / JPEG。それ以外は先に変換する。
- サイズは自由。縦横比を保ったまま中央クロップ（cover）して 256×256 にする。端が切れることがある。
- スマホ写真の EXIF 向きは自動で補正する。
- PNG の透過は維持する。透明な部分には UI の背景が見える。JPG に透過はない。
- ゲーム内のテクスチャは 256×256 の DXT5 圧縮なので、細かい部分は少し劣化する。
- 小さい画像を使うと、拡大されてぼやけたポートレートになる。わざと粗く見せたいなら、元の画像側でドット絵風に加工しておく。

## 注意

- 画像を変えるたびに bat の実行とゲームの再起動が必要。ゲーム中には反映されない。
- MODを更新（上書きインストール）すると `Resources\portrait.png` と pak も上書きされる。自分の画像は別の場所にも保存しておき、更新後にもう一度 bat を実行する。
- 同じアセット（`/Game/UI/Textures/Pilots/Commander_Pilot`）を上書きする他のポートレートMODとは併用できない。後に読み込まれた方のポートレートが表示される。

## うまくいかないとき

bat のメッセージは文字化けを避けるため英語で表示する。

| メッセージ | 対処 |
| --- | --- |
| `Resources\portrait.png / portrait.jpg / portrait.jpeg not found.` | `Resources` フォルダに `portrait.png` / `portrait.jpg` / `portrait.jpeg` のいずれかを置く。 |
| `Tools\bake_portrait.exe not found.` / `... not found. Reinstall the mod.` | `Tools` フォルダのファイルが欠けている。MODを入れ直す。 |
| ウイルス対策が `bake_portrait.exe` を止める | 許可／ブロック解除する。同梱のポートレート変換ツール（PyInstaller）です。 |

## 同梱ツール

pak の作成には同梱の `Tools\repak.exe`（[repak](https://github.com/trumank/repak)）を使う。
repak は MIT / Apache-2.0 ライセンス。ライセンス文は `Tools\repak_LICENSE-MIT.txt` と `Tools\repak_LICENSE-APACHE.txt`。

`Tools\bake_portrait.exe` は、同梱の bake スクリプトを PyInstaller で固めたもの（Pillow + etcpak）。
