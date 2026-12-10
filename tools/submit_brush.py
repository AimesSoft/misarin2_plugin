#!/usr/bin/env python3
"""Package local MisaRin2 (.mrb) or standard (.kpp / .bundle / .myb) brushes
and companion assets (.gbr / .gih / .pat / .png / .svg) into brushes/<id>/,
generate a standard pack.json, and rebuild dist/<id>-<version>.msr & plugins.json.

Examples:
  python3 tools/submit_brush.py \
      --id ink-starter \
      --name "日系勾线笔刷包" \
      --author "ArtistName" \
      --description "精选 3 支 MisaRin2 线稿与草稿笔刷" \
      ./ink.mrb ./sketch.mrb

  python3 tools/submit_brush.py \
      --id watercolor-pack \
      --name "水彩笔刷包" \
      --author "ArtistName" \
      --license "CC-0-1.0" \
      ./watercolor.kpp ./tips/ ./patterns/
"""
import argparse
import json
import pathlib
import re
import shutil
import sys
import zipfile
from typing import Dict, List, Optional, Tuple

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import pack as repo_pack  # noqa: E402

ROOT = SCRIPT_DIR.parent
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
ID_PATTERN = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9._-]*$")

BRUSH_EXTS = repo_pack.SUPPORTED_BRUSH_EXTENSIONS
TIP_EXTS = {".gbr", ".gih", ".vbr", ".svg"}
PATTERN_EXTS = {".pat"}
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp"}
COMPANION_EXTS = TIP_EXTS | PATTERN_EXTS | IMAGE_EXTS
PRESERVED_SUBDIRS = {"brushes", "tips", "patterns"}


def validate_id(pack_id: str) -> str:
    if not pack_id or not ID_PATTERN.match(pack_id) or ".." in pack_id:
        raise SystemExit(
            f"invalid --id '{pack_id}': use letters, digits, '-', '_' or '.' "
            f"(must start with alphanumeric and not contain '..')"
        )
    return pack_id


def is_hidden(path: pathlib.Path) -> bool:
    return any(part.startswith(".") for part in path.parts)


def target_subdir_for_file(file_path: pathlib.Path, rel_in_dir: Optional[pathlib.Path]) -> Optional[pathlib.Path]:
    """Determine destination relative path under brushes/<id>/ for a source file."""
    ext = file_path.suffix.lower()

    if rel_in_dir is not None and len(rel_in_dir.parts) >= 2:
        top = rel_in_dir.parts[0].lower()
        if top in PRESERVED_SUBDIRS:
            return pathlib.Path(top, *rel_in_dir.parts[1:])

    if ext in BRUSH_EXTS:
        if rel_in_dir is not None and len(rel_in_dir.parts) > 1:
            return pathlib.Path("brushes") / rel_in_dir
        return pathlib.Path("brushes") / file_path.name

    if ext in PATTERN_EXTS:
        return pathlib.Path("patterns") / file_path.name

    if ext in TIP_EXTS:
        return pathlib.Path("tips") / file_path.name

    if ext in IMAGE_EXTS:
        parts_lower = [p.lower() for p in (rel_in_dir.parts[:-1] if rel_in_dir else ())]
        if any("pattern" in p for p in parts_lower):
            return pathlib.Path("patterns") / file_path.name
        return pathlib.Path("tips") / file_path.name

    return None


def dedupe_dest_path(rel_dest: pathlib.Path, used: Dict[pathlib.Path, pathlib.Path]) -> pathlib.Path:
    if rel_dest not in used:
        return rel_dest
    stem = rel_dest.stem
    suffix = rel_dest.suffix
    parent = rel_dest.parent
    idx = 2
    while True:
        candidate = parent / f"{stem}_{idx}{suffix}"
        if candidate not in used:
            return candidate
        idx += 1


def collect_sources(inputs: List[pathlib.Path]) -> Dict[pathlib.Path, pathlib.Path]:
    """Map destination relative path -> source absolute path."""
    planned: Dict[pathlib.Path, pathlib.Path] = {}

    for raw in inputs:
        src = raw.expanduser().resolve()
        if not src.exists():
            raise SystemExit(f"input path does not exist: {raw}")

        if src.is_file():
            rel = target_subdir_for_file(src, None)
            if rel is None:
                raise SystemExit(
                    f"unsupported file type: {raw} "
                    f"(supported brushes: {', '.join(sorted(BRUSH_EXTS))}; "
                    f"resources: {', '.join(sorted(COMPANION_EXTS))})"
                )
            rel = dedupe_dest_path(rel, planned)
            planned[rel] = src
        elif src.is_dir():
            for child in sorted(src.rglob("*")):
                if not child.is_file():
                    continue
                rel_in_dir = child.relative_to(src)
                if is_hidden(rel_in_dir):
                    continue
                if rel_in_dir.as_posix() == "pack.json":
                    continue
                rel = target_subdir_for_file(child, rel_in_dir)
                if rel is None:
                    continue
                rel = dedupe_dest_path(rel, planned)
                planned[rel] = child
        else:
            raise SystemExit(f"unsupported input path: {raw}")

    return planned


def analyze_planned_brushes(
    planned: Dict[pathlib.Path, pathlib.Path]
) -> Tuple[str, int, List[pathlib.Path]]:
    has_mrb = False
    has_kpp = False
    brush_count = 0
    kpp_sources: List[pathlib.Path] = []
    bundle_sources: List[pathlib.Path] = []
    brush_total_files = 0

    for rel, src in sorted(planned.items()):
        ext = src.suffix.lower()
        if ext not in BRUSH_EXTS:
            continue
        brush_total_files += 1
        if ext in repo_pack.MRB_EXTENSIONS:
            has_mrb = True
            brush_count += 1
        elif ext in repo_pack.KPP_SINGLE_EXTENSIONS:
            has_kpp = True
            brush_count += 1
            if ext == ".kpp":
                kpp_sources.append(src)
        elif ext in repo_pack.KPP_BUNDLE_EXTENSIONS:
            has_kpp = True
            brush_count += repo_pack.count_bundle_brushes(src)
            bundle_sources.append(src)

    if brush_total_files == 0:
        raise SystemExit(
            "no supported brush files found in inputs "
            f"(expected one of {', '.join(sorted(BRUSH_EXTS))})"
        )

    if has_mrb and has_kpp:
        detected_format = "mixed"
    elif has_mrb:
        detected_format = "mrb"
    else:
        detected_format = "kpp"

    return detected_format, brush_count, kpp_sources + bundle_sources


def resolve_icon_bytes(
    explicit_icon: Optional[pathlib.Path],
    preview_candidates: List[pathlib.Path],
) -> Tuple[Optional[str], Optional[bytes]]:
    """Return (icon_filename, icon_bytes).

    Priority:
    1. Explicit --icon file.
    2. First .kpp input (a .kpp file is itself a PNG preview image).
    3. preview.png or first PNG-header .kpp inside a .bundle archive.
    """
    if explicit_icon is not None:
        icon_path = explicit_icon.expanduser().resolve()
        if not icon_path.is_file():
            raise SystemExit(f"icon file does not exist: {explicit_icon}")
        ext = icon_path.suffix.lower() or ".png"
        return f"icon{ext}", icon_path.read_bytes()

    for candidate in preview_candidates:
        ext = candidate.suffix.lower()
        if ext == ".kpp":
            data = candidate.read_bytes()
            if data.startswith(PNG_MAGIC):
                return "icon.png", data
        elif ext == ".bundle":
            try:
                with zipfile.ZipFile(candidate, "r") as zf:
                    names = zf.namelist()
                    for preferred in ("preview.png", "icon.png"):
                        if preferred in names:
                            data = zf.read(preferred)
                            if data.startswith(PNG_MAGIC):
                                return "icon.png", data
                    for name in sorted(names):
                        if name.lower().endswith(".kpp"):
                            data = zf.read(name)
                            if data.startswith(PNG_MAGIC):
                                return "icon.png", data
            except zipfile.BadZipFile:
                pass

    return None, None


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Submit local MisaRin2 (.mrb) or standard (.kpp/.bundle/.myb) brushes "
            "into brushes/<id>/ and rebuild dist/*.msr & plugins.json."
        )
    )
    parser.add_argument("--id", required=True, dest="pack_id", help="Unique brush pack id (folder name under brushes/).")
    parser.add_argument("--name", required=True, help="Display name of the brush pack.")
    parser.add_argument("--author", default="MisaRin Community", help="Author name.")
    parser.add_argument("--version", default="1.0.0", help="Semantic version (default: 1.0.0).")
    parser.add_argument("--description", default="", help="Short description of the brush pack.")
    parser.add_argument("--license", default=None, help="Optional SPDX license identifier (e.g. CC-0-1.0).")
    parser.add_argument("--icon", type=pathlib.Path, default=None, help="Optional icon file (.png / .svg, max 512 KiB). Defaults to the first .kpp preview image if present.")
    parser.add_argument("--brush-format", choices=sorted(repo_pack.VALID_BRUSH_FORMATS), default=None, help="Explicit brush_format override (auto-detected if omitted).")
    parser.add_argument("--category", default="brush", help="Store category (default: brush).")
    parser.add_argument("--min-host-version", default="0.7.0", help="Minimum host version (default: 0.7.0).")
    parser.add_argument("--repo-root", type=pathlib.Path, default=ROOT, help="Plugin repository root directory (defaults to this repository).")
    parser.add_argument("--force", "-f", action="store_true", help="Overwrite existing brushes/<id>/ directory if it already exists.")
    parser.add_argument("--no-pack", action="store_true", help="Only write brushes/<id>/ without running tools/pack.py.")
    parser.add_argument("--dry-run", action="store_true", help="Validate inputs and print the generated pack.json & file plan without writing to disk.")
    parser.add_argument("inputs", nargs="+", type=pathlib.Path, help="One or more brush files (.mrb/.kpp/.bundle/.myb), companion resource files, or directories.")
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    pack_id = validate_id(args.pack_id)
    repo_root = args.repo_root.expanduser().resolve()
    target_dir = repo_root / "brushes" / pack_id

    if (repo_root / "plugins" / pack_id).exists():
        raise SystemExit(
            f"id '{pack_id}' conflicts with an existing plugin in plugins/{pack_id}"
        )

    if target_dir.exists() and not args.force and not args.dry_run:
        raise SystemExit(
            f"target directory already exists: {target_dir} (pass --force to overwrite)"
        )

    planned = collect_sources(args.inputs)
    detected_format, brush_count, preview_candidates = analyze_planned_brushes(planned)
    brush_format = args.brush_format or detected_format
    icon_name, icon_bytes = resolve_icon_bytes(args.icon, preview_candidates)
    if icon_bytes is not None and len(icon_bytes) > repo_pack.MAX_ICON_BYTES:
        raise SystemExit(
            f"icon {icon_name} is {len(icon_bytes)} bytes, "
            f"exceeding limit of {repo_pack.MAX_ICON_BYTES} bytes (512 KiB)"
        )

    pack_data: Dict[str, object] = {
        "schema_version": 1,
        "id": pack_id,
        "name": args.name,
        "title": args.name,
        "description": args.description,
        "version": args.version,
        "author": args.author,
        "kind": "brush_pack",
        "category": args.category,
        "minHostVersion": args.min_host_version,
        "brush_format": brush_format,
        "brush_count": brush_count,
    }
    if args.license and args.license.strip():
        pack_data["license"] = args.license.strip()
    if icon_name:
        pack_data["icon"] = icon_name

    if args.dry_run:
        print(f"[dry-run] target: {target_dir}")
        print(f"[dry-run] files ({len(planned)}):")
        for rel, src in sorted(planned.items()):
            print(f"  {rel.as_posix()} <- {src}")
        if icon_name:
            print(f"  {icon_name} (auto/explicit icon, {len(icon_bytes or b'')} bytes)")
        print("[dry-run] pack.json:")
        print(json.dumps(pack_data, ensure_ascii=False, indent=2))
        return

    if target_dir.exists():
        shutil.rmtree(target_dir)
    target_dir.mkdir(parents=True, exist_ok=True)

    for rel, src in sorted(planned.items()):
        dest = target_dir / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dest)

    if icon_name and icon_bytes is not None:
        (target_dir / icon_name).write_bytes(icon_bytes)

    (target_dir / "pack.json").write_text(
        json.dumps(pack_data, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    print(
        f"created {target_dir} "
        f"(format={brush_format}, brushes={brush_count}, files={len(planned)})"
    )

    if not args.no_pack:
        repo_pack.pack_repo(repo_root)


if __name__ == "__main__":
    main()
