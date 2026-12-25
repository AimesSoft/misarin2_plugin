#!/usr/bin/env python3
"""Package local MisaRin2 (.json) or standard (.gpl / .ase / .aseprite) color
palettes into palettes/<id>/, generate a procedural swatch-mosaic icon.png when
--icon is omitted, write pack.json, and rebuild dist/<id>-<version>.msr & plugins.json.

Example:
  python3 tools/submit_palette.py \
      --id korean-sheer-cel-palette \
      --name "韩系清透风（轻赛璐璐）通用色板" \
      --author "MisaRin" \
      --license "CC-0-1.0" \
      --description "25 色韩系清透风（轻赛璐璐）插画通用调色板" \
      ./korean_sheer_cel.json
"""
import argparse
import json
import math
import pathlib
import re
import shutil
import struct
import sys
import zlib
from typing import Dict, List, Optional, Tuple

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import pack as repo_pack  # noqa: E402

ROOT = SCRIPT_DIR.parent
ID_PATTERN = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9._-]*$")
PALETTE_EXTS = repo_pack.SUPPORTED_PALETTE_EXTENSIONS


def validate_id(pack_id: str) -> str:
    if not pack_id or not ID_PATTERN.match(pack_id) or ".." in pack_id:
        raise SystemExit(
            f"invalid --id '{pack_id}': use letters, digits, '-', '_' or '.' "
            f"(must start with alphanumeric and not contain '..')"
        )
    return pack_id


def parse_hex_rgb(raw: str) -> Optional[Tuple[int, int, int]]:
    s = raw.strip()
    if s.startswith("#"):
        s = s[1:]
    elif s.lower().startswith("0x"):
        s = s[2:]
    if len(s) == 3:
        s = "".join(ch * 2 for ch in s)
    elif len(s) == 8:
        s = s[2:]
    if len(s) != 6:
        return None
    try:
        v = int(s, 16)
        return ((v >> 16) & 0xFF, (v >> 8) & 0xFF, v & 0xFF)
    except ValueError:
        return None


def extract_colors_from_file(path: pathlib.Path) -> List[Tuple[int, int, int]]:
    ext = path.suffix.lower()
    out: List[Tuple[int, int, int]] = []
    if ext == ".json":
        data = json.loads(path.read_text(encoding="utf-8"))
        raw_list = data.get("colors") if "colors" in data else data.get("swatches", [])
        for item in raw_list:
            if isinstance(item, str):
                rgb = parse_hex_rgb(item)
                if rgb:
                    out.append(rgb)
            elif isinstance(item, dict):
                hex_s = item.get("hex") or item.get("color") or item.get("value")
                if isinstance(hex_s, str):
                    rgb = parse_hex_rgb(hex_s)
                    if rgb:
                        out.append(rgb)
                elif all(k in item for k in ("r", "g", "b")):
                    out.append((int(item["r"]) & 255, int(item["g"]) & 255, int(item["b"]) & 255))
            elif isinstance(item, list) and len(item) >= 3:
                out.append((int(item[0]) & 255, int(item[1]) & 255, int(item[2]) & 255))
    elif ext == ".gpl":
        for raw in path.read_text(encoding="utf-8", errors="replace").splitlines()[1:]:
            line = raw.strip()
            if not line or line.startswith("#") or line.lower().startswith(("name:", "columns:")):
                continue
            parts = line.split()
            if len(parts) >= 3:
                try:
                    out.append((max(0, min(255, int(parts[0]))), max(0, min(255, int(parts[1]))), max(0, min(255, int(parts[2])))))
                except ValueError:
                    continue
    return out


def encode_rgba_png(width: int, height: int, rgba: bytearray) -> bytes:
    def chunk(tag: bytes, payload: bytes) -> bytes:
        return (
            struct.pack(">I", len(payload))
            + tag
            + payload
            + struct.pack(">I", zlib.crc32(tag + payload) & 0xFFFFFFFF)
        )

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    stride = width * 4
    raw_rows = bytearray()
    for y in range(height):
        raw_rows.append(0)
        raw_rows.extend(rgba[y * stride : (y + 1) * stride])
    idat = zlib.compress(bytes(raw_rows), level=9)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", idat) + chunk(b"IEND", b"")


def render_procedural_icon_png(colors: List[Tuple[int, int, int]], size: int = 256) -> bytes:
    """Pure-Python anti-aliased procedural Bento swatch icon generator (zero dependencies)."""
    if not colors:
        colors = [(0x5E, 0x57, 0x58), (0xFD, 0xF2, 0xEB), (0xF7, 0xB2, 0xB0), (0xC7, 0xE4, 0xFA)]
    shown = colors[:25]
    cols = max(2, math.ceil(math.sqrt(len(shown))))
    rows = max(1, math.ceil(len(shown) / cols))

    rgba = bytearray(size * size * 4)
    pad_outer = size * 0.045
    card_r = size * 0.19

    def sdf_rrect(px: float, py: float, x0: float, y0: float, x1: float, y1: float, r: float) -> float:
        cx = (x0 + x1) * 0.5
        cy = (y0 + y1) * 0.5
        hx = max(0.0, (x1 - x0) * 0.5 - r)
        hy = max(0.0, (y1 - y0) * 0.5 - r)
        dx = abs(px - cx) - hx
        dy = abs(py - cy) - hy
        outside = math.hypot(max(0.0, dx), max(0.0, dy))
        inside = min(0.0, max(dx, dy))
        return outside + inside - r

    def blend(idx: int, sr: int, sg: int, sb: int, sa_f: float) -> None:
        sa = max(0.0, min(1.0, sa_f))
        if sa <= 0.001:
            return
        da = rgba[idx + 3] / 255.0
        oa = sa + da * (1.0 - sa)
        if oa <= 0.001:
            return
        rgba[idx] = int(round((sr * sa + rgba[idx] * da * (1.0 - sa)) / oa))
        rgba[idx + 1] = int(round((sg * sa + rgba[idx + 1] * da * (1.0 - sa)) / oa))
        rgba[idx + 2] = int(round((sb * sa + rgba[idx + 2] * da * (1.0 - sa)) / oa))
        rgba[idx + 3] = int(round(oa * 255.0))

    for y in range(size):
        py = y + 0.5
        for x in range(size):
            px = x + 0.5
            d = sdf_rrect(px, py, pad_outer, pad_outer, size - pad_outer, size - pad_outer, card_r)
            cov = max(0.0, min(1.0, 0.5 - d))
            if cov > 0.0:
                glow = max(0.0, min(1.0, 1.0 - math.hypot(px / size - 0.28, py / size - 0.22) * 1.15))
                idx = (y * size + x) * 4
                blend(idx, int(26 + glow * 14), int(28 + glow * 15), int(35 + glow * 18), cov)
                bcov = max(0.0, min(1.0, 1.1 - abs(d + 0.8))) * cov
                if bcov > 0.0:
                    blend(idx, 102, 108, 128, bcov * 0.45)

    inner = size * 0.145
    avail = size - inner * 2.0
    gap = max(2.0, size * 0.028)
    cw = (avail - gap * (cols - 1)) / cols
    ch = (avail - gap * (rows - 1)) / rows
    tr = max(2.0, min(cw, ch) * 0.26)

    for i, (cr, cg, cb) in enumerate(shown):
        ri, ci = divmod(i, cols)
        ritems = len(shown) - ri * cols if ri + 1 == rows else cols
        rw = ritems * cw + (ritems - 1) * gap
        rx0 = inner + (avail - rw) * 0.5
        x0 = rx0 + ci * (cw + gap)
        y0 = inner + ri * (ch + gap)
        x1, y1 = x0 + cw, y0 + ch
        for y in range(max(0, int(y0 - 3)), min(size, int(y1 + 5))):
            py = y + 0.5
            for x in range(max(0, int(x0 - 3)), min(size, int(x1 + 3))):
                px = x + 0.5
                idx = (y * size + x) * 4
                sd = sdf_rrect(px, py - 1.5, x0, y0, x1, y1, tr)
                scov = max(0.0, min(1.0, (2.2 - sd) / 2.6))
                if scov > 0.0:
                    blend(idx, 8, 9, 12, scov * 0.28)
                td = sdf_rrect(px, py, x0, y0, x1, y1, tr)
                tcov = max(0.0, min(1.0, 0.5 - td))
                if tcov > 0.0:
                    blend(idx, cr, cg, cb, tcov)
                    rim = max(0.0, min(1.0, 1.0 - abs(td + 0.55))) * tcov
                    if rim > 0.0:
                        blend(idx, 255, 255, 255, rim * 0.16)

    return encode_rgba_png(size, size, rgba)


def collect_sources(inputs: List[pathlib.Path]) -> Dict[pathlib.Path, pathlib.Path]:
    planned: Dict[pathlib.Path, pathlib.Path] = {}
    for raw in inputs:
        src = raw.expanduser().resolve()
        if not src.exists():
            raise SystemExit(f"input path does not exist: {raw}")
        if src.is_file():
            ext = src.suffix.lower()
            if ext not in PALETTE_EXTS:
                raise SystemExit(
                    f"unsupported palette file: {raw} "
                    f"(expected one of {', '.join(sorted(PALETTE_EXTS))})"
                )
            planned[pathlib.Path("palettes") / src.name] = src
        elif src.is_dir():
            for child in sorted(src.rglob("*")):
                if not child.is_file() or repo_pack.is_hidden(child.relative_to(src)):
                    continue
                ext = child.suffix.lower()
                if ext not in PALETTE_EXTS:
                    continue
                if ext == ".json" and repo_pack.is_reserved_non_palette_json(child):
                    continue
                planned[pathlib.Path("palettes") / child.name] = child
        else:
            raise SystemExit(f"unsupported input path: {raw}")
    if not planned:
        raise SystemExit("no supported palette files found in inputs")
    return planned


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Submit local color palettes (.json/.gpl/.ase/.aseprite) into palettes/<id>/ and rebuild dist/*.msr & plugins.json."
    )
    parser.add_argument("--id", required=True, dest="pack_id", help="Unique palette pack id (folder name under palettes/).")
    parser.add_argument("--name", required=True, help="Display name of the palette pack.")
    parser.add_argument("--author", default="MisaRin Community", help="Author name.")
    parser.add_argument("--version", default="1.0.0", help="Semantic version (default: 1.0.0).")
    parser.add_argument("--description", default="", help="Short description of the palette pack.")
    parser.add_argument("--license", default=None, help="Optional SPDX license identifier (e.g. CC-0-1.0).")
    parser.add_argument("--icon", type=pathlib.Path, default=None, help="Optional icon file (.png / .svg, max 512 KiB). Auto-generates a procedural swatch icon when omitted.")
    parser.add_argument("--palette-format", choices=sorted(repo_pack.VALID_PALETTE_FORMATS), default=None, help="Explicit palette_format override.")
    parser.add_argument("--category", default="palette", help="Store category (default: palette).")
    parser.add_argument("--min-host-version", default="0.7.6", help="Minimum host version (default: 0.7.6).")
    parser.add_argument("--repo-root", type=pathlib.Path, default=ROOT, help="Plugin repository root directory.")
    parser.add_argument("--force", "-f", action="store_true", help="Overwrite existing palettes/<id>/ directory.")
    parser.add_argument("--no-pack", action="store_true", help="Only write palettes/<id>/ without running tools/pack.py.")
    parser.add_argument("--dry-run", action="store_true", help="Validate inputs and print generated pack.json without writing to disk.")
    parser.add_argument("inputs", nargs="+", type=pathlib.Path, help="One or more palette files (.json/.gpl/.ase/.aseprite) or directories.")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    pack_id = validate_id(args.pack_id)
    repo_root = args.repo_root.expanduser().resolve()
    target_dir = repo_root / "palettes" / pack_id

    for other in ("plugins", "brushes"):
        if (repo_root / other / pack_id).exists():
            raise SystemExit(f"id '{pack_id}' conflicts with {other}/{pack_id}")

    if target_dir.exists() and not args.force and not args.dry_run:
        raise SystemExit(f"target directory already exists: {target_dir} (pass --force to overwrite)")

    planned = collect_sources(args.inputs)
    all_colors: List[Tuple[int, int, int]] = []
    has_json = has_gpl = has_ase = False
    color_count = 0

    for src in planned.values():
        ext = src.suffix.lower()
        if ext == ".json":
            has_json = True
            color_count += repo_pack.count_json_palette_colors(src)
        elif ext == ".gpl":
            has_gpl = True
            color_count += repo_pack.count_gpl_colors(src)
        else:
            has_ase = True
            color_count += repo_pack.count_ase_colors(src)
        all_colors.extend(extract_colors_from_file(src))

    detected_fmt = (
        "mixed"
        if (int(has_json) + int(has_gpl) + int(has_ase)) > 1
        else ("gpl" if has_gpl else ("ase" if has_ase else "json"))
    )
    palette_format = args.palette_format or detected_fmt

    if args.icon is not None:
        icon_src = args.icon.expanduser().resolve()
        if not icon_src.is_file():
            raise SystemExit(f"icon file does not exist: {args.icon}")
        icon_name = f"icon{icon_src.suffix.lower() or '.png'}"
        icon_bytes = icon_src.read_bytes()
    else:
        icon_name = "icon.png"
        icon_bytes = render_procedural_icon_png(all_colors, 256)

    if len(icon_bytes) > repo_pack.MAX_ICON_BYTES:
        raise SystemExit(f"icon {icon_name} exceeds 512 KiB limit ({len(icon_bytes)} bytes)")

    pack_data: Dict[str, object] = {
        "schema_version": 1,
        "id": pack_id,
        "name": args.name,
        "title": args.name,
        "description": args.description,
        "version": args.version,
        "author": args.author,
        "kind": "palette_pack",
        "category": args.category,
        "minHostVersion": args.min_host_version,
        "palette_format": palette_format,
        "color_count": color_count,
        "icon": icon_name,
    }
    if args.license and args.license.strip():
        pack_data["license"] = args.license.strip()

    if args.dry_run:
        print(f"[dry-run] target: {target_dir}")
        for rel, src in sorted(planned.items()):
            print(f"  {rel.as_posix()} <- {src}")
        print(f"  {icon_name} ({len(icon_bytes)} bytes)")
        print(json.dumps(pack_data, ensure_ascii=False, indent=2))
        return

    if target_dir.exists():
        shutil.rmtree(target_dir)
    target_dir.mkdir(parents=True, exist_ok=True)
    for rel, src in sorted(planned.items()):
        dest = target_dir / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dest)
    (target_dir / icon_name).write_bytes(icon_bytes)
    (target_dir / "pack.json").write_text(
        json.dumps(pack_data, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"created {target_dir} (format={palette_format}, colors={color_count})")

    if not args.no_pack:
        repo_pack.pack_repo(repo_root)


if __name__ == "__main__":
    main()
