#!/usr/bin/env python3
"""Bake Resources/portrait.(png|jpg|jpeg) into Paks/CustomPlayerPortrait.pak.

Run from the mod folder (next to mod.json) via bake_portrait.bat.
Prefers portrait.png, then portrait.jpg / portrait.jpeg.
Does not delete the mod folder.
"""

from __future__ import annotations

import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

# When frozen by PyInstaller, __file__ is under a temp extract dir.
# Locate Tools/ via the real .exe path so cooked/ and repak.exe resolve correctly.
if getattr(sys, "frozen", False):
    TOOLS = Path(sys.executable).resolve().parent
else:
    TOOLS = Path(__file__).resolve().parent
MOD_ROOT = TOOLS.parent
RESOURCES = MOD_ROOT / "Resources"
PAK_PATH = MOD_ROOT / "Paks" / "CustomPlayerPortrait.pak"
COOKED_UASSET = TOOLS / "cooked" / "Commander_Pilot.uasset"
COOKED_UEXP = TOOLS / "cooked" / "Commander_Pilot.uexp"
REPAK = TOOLS / "repak.exe"
PAK_TEMPLATE = TOOLS / "pak_template"

PORTRAIT_NAMES = ("portrait.png", "portrait.jpg", "portrait.jpeg")
UI_SIZE = (256, 256)
UEXP_TRAILER_SIZE = 4
UE4_PACKAGE_FILE_TAG = b"\xc1\x83\x2a\x9e"
COMMS_UEXP_SIZE = 65819
COMMS_SERIAL_SIZE = COMMS_UEXP_SIZE - UEXP_TRAILER_SIZE
COMMS_DXT_SIZE = 65536
COMMS_MIP_FOOTER_SIZE = 24
COMMS_DXT_OFFSET = COMMS_SERIAL_SIZE - COMMS_MIP_FOOTER_SIZE - COMMS_DXT_SIZE  # 255
COMMS_DXT_END = COMMS_DXT_OFFSET + COMMS_DXT_SIZE  # 65791
UI_UEXP_MAGIC = b"\x08\x00\x00\x00"
PIXEL_FORMAT_OFFSET = 215
PIXEL_FORMAT = b"PF_DXT5\x00"


def resolve_portrait_path() -> Path:
    for name in PORTRAIT_NAMES:
        path = RESOURCES / name
        if path.is_file():
            return path
    if RESOURCES.is_dir():
        by_lower = {
            child.name.lower(): child
            for child in RESOURCES.iterdir()
            if child.is_file()
        }
        for name in PORTRAIT_NAMES:
            hit = by_lower.get(name)
            if hit is not None:
                return hit
    raise FileNotFoundError(
        "Resources\\portrait.png / portrait.jpg / portrait.jpeg not found.\n"
        f"Put your image here: {RESOURCES}"
    )


def cover_to_rgba_bytes(image_path: Path, size: tuple[int, int]) -> bytes:
    try:
        from PIL import Image, ImageOps
    except ImportError as exc:
        raise RuntimeError("Pillow is not installed. Run: pip install pillow etcpak") from exc

    target_w, target_h = size
    with Image.open(image_path) as img:
        oriented = ImageOps.exif_transpose(img)
        prepared = oriented.convert("RGBA")
        px = prepared.load()
        width0, height0 = prepared.size
        for y in range(height0):
            for x in range(width0):
                r, g, b, a = px[x, y]
                if a == 0:
                    px[x, y] = (0, 0, 0, 0)

        scale = max(target_w / width0, target_h / height0)
        scaled_w = max(1, round(width0 * scale))
        scaled_h = max(1, round(height0 * scale))
        resized = prepared.resize((scaled_w, scaled_h), Image.Resampling.LANCZOS)
        left = (scaled_w - target_w) // 2
        top = (scaled_h - target_h) // 2
        cropped = resized.crop((left, top, left + target_w, top + target_h))
        return cropped.tobytes()


def encode_dxt5(rgba: bytes, size: tuple[int, int]) -> bytes:
    try:
        import etcpak
    except ImportError as exc:
        raise RuntimeError("etcpak is not installed. Run: pip install pillow etcpak") from exc

    width, height = size
    expected_rgba = width * height * 4
    if len(rgba) != expected_rgba:
        raise ValueError(f"Unexpected RGBA size: {len(rgba)}")
    dxt = etcpak.compress_to_dxt5(rgba, width, height)
    expected_dxt = (width // 4) * (height // 4) * 16
    if len(dxt) != expected_dxt:
        raise ValueError(f"Unexpected DXT5 size: {len(dxt)}")
    return dxt


def patch_cooked_uexp(template_uexp: bytes, dxt5: bytes) -> bytes:
    if template_uexp[:4] != UI_UEXP_MAGIC:
        raise RuntimeError(f"Unexpected cooked .uexp magic: {template_uexp[:4].hex()}")
    if len(template_uexp) != COMMS_UEXP_SIZE:
        raise RuntimeError(f"Unexpected cooked .uexp size: {len(template_uexp)}")
    pf = template_uexp[PIXEL_FORMAT_OFFSET : PIXEL_FORMAT_OFFSET + len(PIXEL_FORMAT)]
    if pf != PIXEL_FORMAT:
        raise RuntimeError(f"Cooked .uexp is not PF_DXT5: {pf!r}")
    if len(dxt5) != COMMS_DXT_SIZE:
        raise ValueError(f"DXT5 data must be {COMMS_DXT_SIZE} bytes")
    end = COMMS_DXT_END
    if end + COMMS_MIP_FOOTER_SIZE != COMMS_SERIAL_SIZE:
        raise RuntimeError("DXT layout constants are inconsistent")
    patched = bytearray(template_uexp)
    patched[COMMS_DXT_OFFSET:end] = dxt5
    patched = bytes(patched)
    if patched[-UEXP_TRAILER_SIZE:] != UE4_PACKAGE_FILE_TAG:
        raise RuntimeError(".uexp trailer was corrupted")
    mip_x = struct.unpack_from("<i", patched, end)[0]
    mip_y = struct.unpack_from("<i", patched, end + 4)[0]
    if mip_x != 256 or mip_y != 256:
        raise RuntimeError(f"Mip size is not 256x256: {mip_x}x{mip_y}")
    return patched


def pack_pak(stage_root: Path, pak_path: Path) -> None:
    if not REPAK.is_file():
        raise FileNotFoundError(f"repak.exe not found: {REPAK}")
    pak_path.parent.mkdir(parents=True, exist_ok=True)
    if pak_path.is_file():
        pak_path.unlink()
    result = subprocess.run(
        [str(REPAK), "pack", str(stage_root), str(pak_path)],
        cwd=str(REPAK.parent),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if result.returncode != 0:
        raise RuntimeError(
            f"repak failed\nstdout: {result.stdout}\nstderr: {result.stderr}"
        )
    info = subprocess.run(
        [str(REPAK), "list", str(pak_path)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    entries = [
        line.strip()
        for line in (info.stdout or "").splitlines()
        if line.strip()
    ]
    needed = ["Commander_Pilot.uasset", "Commander_Pilot.uexp"]
    missing = [name for name in needed if not any(name in e for e in entries)]
    if missing:
        raise RuntimeError(f"Missing from pak: {', '.join(missing)}")


def bake() -> None:
    portrait_path = resolve_portrait_path()
    if not COOKED_UASSET.is_file() or not COOKED_UEXP.is_file():
        raise FileNotFoundError(
            "Tools\\cooked\\Commander_Pilot.uasset / .uexp not found. "
            "Reinstall the mod."
        )
    cooked_u = COOKED_UASSET.read_bytes()
    if b"/Commander_Pilot\x00" not in cooked_u:
        raise RuntimeError("Tools\\cooked\\Commander_Pilot.uasset is not a Commander_Pilot asset")

    rgba = cover_to_rgba_bytes(portrait_path, UI_SIZE)
    dxt5 = encode_dxt5(rgba, UI_SIZE)
    uexp = patch_cooked_uexp(COOKED_UEXP.read_bytes(), dxt5)

    with tempfile.TemporaryDirectory(prefix="cpp_bake_") as tmp:
        stage = Path(tmp)
        if PAK_TEMPLATE.is_dir():
            shutil.copytree(PAK_TEMPLATE, stage, dirs_exist_ok=True)
        out_dir = (
            stage
            / "MW5Mercs"
            / "Content"
            / "UI"
            / "Textures"
            / "Pilots"
        )
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "Commander_Pilot.uasset").write_bytes(cooked_u)
        (out_dir / "Commander_Pilot.uexp").write_bytes(uexp)
        pack_pak(stage, PAK_PATH)

    unpacked = MOD_ROOT / "Paks" / "CustomPlayerPortrait"
    if unpacked.is_dir():
        shutil.rmtree(unpacked)

    print(f"Input:  {portrait_path}")
    print(f"Output: {PAK_PATH}  ({PAK_PATH.stat().st_size} bytes)")
    print("Done. Restart the game to see the new portrait.")


def main() -> None:
    try:
        bake()
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
