#!/usr/bin/env python3
"""Packs plugins/ (JS script plugins), brushes/ (MisaRin2 .mrb & standard
.kpp/.bundle/.myb brush packs), and palettes/ (.json/.gpl/.ase/.aseprite color
palettes) into deterministic ZIP archives under dist/<id>-<version>.msr and
writes plugins.json with sha256 and byte size.

usage: python3 tools/pack.py [--root <repo_dir>]
"""
import argparse
import hashlib
import json
import pathlib
import struct
import zipfile
from typing import Any, Dict, List, Optional, Tuple

ROOT = pathlib.Path(__file__).resolve().parent.parent
PLUGIN_REQUIRED = ("id", "name", "version", "main")
BRUSH_PACK_REQUIRED = ("id", "name", "version")
PALETTE_PACK_REQUIRED = ("id", "name", "version")
FIXED_ZIP_TIME = (2026, 1, 1, 0, 0, 0)

MRB_EXTENSIONS = {".mrb"}
KPP_SINGLE_EXTENSIONS = {".kpp", ".myb"}
KPP_BUNDLE_EXTENSIONS = {".bundle"}
SUPPORTED_BRUSH_EXTENSIONS = (
    MRB_EXTENSIONS | KPP_SINGLE_EXTENSIONS | KPP_BUNDLE_EXTENSIONS
)
VALID_BRUSH_FORMATS = {"mrb", "kpp", "mixed"}

JSON_PALETTE_EXTENSIONS = {".json"}
GPL_PALETTE_EXTENSIONS = {".gpl"}
ASE_PALETTE_EXTENSIONS = {".ase", ".aseprite"}
SUPPORTED_PALETTE_EXTENSIONS = (
    JSON_PALETTE_EXTENSIONS | GPL_PALETTE_EXTENSIONS | ASE_PALETTE_EXTENSIONS
)
VALID_PALETTE_FORMATS = {"json", "gpl", "ase", "mixed"}
RESERVED_NON_PALETTE_JSON_NAMES = {
    "pack.json",
    "plugin.json",
    "plugins.json",
    "plugins_entry.json",
    "brush_lang.json",
    "palette_lang.json",
    "bucket_textures.json",
}
VALID_PLAID_BAND_ROLES = {"primary", "secondary", "accent"}
VALID_PLAID_BAND_AXES = {"both", "warp", "weft"}

# Keep in sync with client MAX_PACKAGE_BYTES (32 MiB), icon limit (512 KiB), and detail media limit.
MAX_PACKAGE_BYTES = 32 * 1024 * 1024
MAX_ICON_BYTES = 512 * 1024
MAX_MEDIA_BYTES = 12 * 1024 * 1024
DEFAULT_GITHUB_REPO = "https://github.com/AimesSoft/misarin2_plugin"
DEFAULT_GITHUB_BRANCH = "main"
EXCLUDED_MSR_TOP_DIRS = {"media", "screenshots"}
SUPPORTED_MEDIA_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg"}


def is_hidden(relative_path: pathlib.Path) -> bool:
    return any(part.startswith(".") for part in relative_path.parts)


def is_excluded_from_msr(relative_path: pathlib.Path) -> bool:
    return bool(relative_path.parts) and relative_path.parts[0] in EXCLUDED_MSR_TOP_DIRS


def validate_safe_rel_path(label: str, field: str, raw: Any) -> str:
    if not isinstance(raw, str) or not raw.strip():
        raise SystemExit(f"{label}: {field} must be a non-empty string")
    rel = raw.strip().lstrip("./")
    if not rel or rel.startswith("/") or ".." in pathlib.PurePosixPath(rel).parts:
        raise SystemExit(f"{label}: {field} has unsafe path: {raw}")
    return rel


def validate_palette_i18n_file(
    label: str,
    folder: pathlib.Path,
    pack: Dict[str, Any],
) -> Optional[str]:
    """Validate optional palette_i18n JSON localization table (e.g. palette_lang.json)."""
    raw = pack.get("palette_i18n")
    if raw is None:
        return None
    rel = validate_safe_rel_path(label, "palette_i18n", raw)
    target = folder / rel
    if not target.is_file():
        raise SystemExit(f"{label}: palette_i18n file not found: {rel}")

    try:
        data = json.loads(target.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise SystemExit(f"{label}: invalid JSON in palette_i18n ({rel}): {exc}") from exc

    if not isinstance(data, dict) or not isinstance(data.get("palettes"), dict):
        raise SystemExit(
            f"{label}: palette_i18n ({rel}) must contain a 'palettes' object"
        )
    for pal_key, entry in data["palettes"].items():
        if not isinstance(pal_key, str) or not pal_key.strip():
            raise SystemExit(f"{label}: palette_i18n ({rel}) contains empty palette key")
        if not isinstance(entry, dict):
            raise SystemExit(
                f"{label}: palette_i18n ({rel}) entry {pal_key!r} must be an object"
            )
        title_map = entry.get("title")
        if title_map is not None:
            if not isinstance(title_map, dict):
                raise SystemExit(
                    f"{label}: palette_i18n ({rel}) {pal_key!r}.title must be an object"
                )
            for loc, val in title_map.items():
                if not isinstance(loc, str) or not loc.strip() or not isinstance(val, str) or not val.strip():
                    raise SystemExit(
                        f"{label}: palette_i18n ({rel}) {pal_key!r}.title[{loc!r}] invalid"
                    )
        swatches = entry.get("swatches")
        if swatches is not None and not isinstance(swatches, (dict, list)):
            raise SystemExit(
                f"{label}: palette_i18n ({rel}) {pal_key!r}.swatches must be an object or list"
            )

    return rel


def normalize_i18n_metadata(
    label: str,
    folder: pathlib.Path,
    pack: Dict[str, Any],
) -> Optional[Dict[str, Any]]:
    """Validate and normalize optional pack.json i18n dictionary."""
    raw_i18n = pack.get("i18n")
    if raw_i18n is None:
        return None
    if not isinstance(raw_i18n, dict):
        raise SystemExit(f"{label}: i18n must be an object")

    normalized: Dict[str, Any] = {}
    for locale, raw_entry in raw_i18n.items():
        if not isinstance(locale, str) or not locale.strip():
            raise SystemExit(f"{label}: i18n contains empty locale key")
        if not isinstance(raw_entry, dict):
            raise SystemExit(f"{label}: i18n.{locale} must be an object")

        entry: Dict[str, Any] = {}
        for text_field in ("title", "description"):
            val = raw_entry.get(text_field)
            if val is not None:
                if not isinstance(val, str) or not val.strip():
                    raise SystemExit(
                        f"{label}: i18n.{locale}.{text_field} must be a non-empty string"
                    )
                entry[text_field] = val.strip()

        readme = raw_entry.get("readme")
        if readme is not None:
            readme_rel = validate_safe_rel_path(label, f"i18n.{locale}.readme", readme)
            if not (folder / readme_rel).is_file():
                raise SystemExit(
                    f"{label}: i18n.{locale}.readme file not found: {readme_rel}"
                )
            entry["readme"] = readme_rel

        for map_field in ("menus", "media", "models"):
            raw_map = raw_entry.get(map_field)
            if raw_map is not None:
                if not isinstance(raw_map, dict):
                    raise SystemExit(
                        f"{label}: i18n.{locale}.{map_field} must be an object"
                    )
                cleaned_map: Dict[str, str] = {}
                for k, v in raw_map.items():
                    if not isinstance(k, str) or not k.strip():
                        raise SystemExit(
                            f"{label}: i18n.{locale}.{map_field} has empty key"
                        )
                    if not isinstance(v, str) or not v.strip():
                        raise SystemExit(
                            f"{label}: i18n.{locale}.{map_field}[{k!r}] must be a non-empty string"
                        )
                    cleaned_map[k.strip()] = v.strip()
                entry[map_field] = cleaned_map

        normalized[locale.strip()] = entry

    return normalized


def validate_brush_i18n_file(
    label: str,
    folder: pathlib.Path,
    pack: Dict[str, Any],
) -> Optional[str]:
    """Validate optional brush_i18n JSON localization table (e.g. brush_lang.json)."""
    raw = pack.get("brush_i18n")
    if raw is None:
        return None
    rel = validate_safe_rel_path(label, "brush_i18n", raw)
    target = folder / rel
    if not target.is_file():
        raise SystemExit(f"{label}: brush_i18n file not found: {rel}")

    try:
        data = json.loads(target.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise SystemExit(f"{label}: invalid JSON in brush_i18n ({rel}): {exc}") from exc

    if not isinstance(data, dict):
        raise SystemExit(f"{label}: brush_i18n ({rel}) root must be a JSON object")
    brushes = data.get("brushes")
    if not isinstance(brushes, dict):
        raise SystemExit(f"{label}: brush_i18n ({rel}) must contain a 'brushes' object")
    for brush_key, locales in brushes.items():
        if not isinstance(brush_key, str) or not brush_key.strip():
            raise SystemExit(f"{label}: brush_i18n ({rel}) contains an empty brush key")
        if not isinstance(locales, dict) or not locales:
            raise SystemExit(
                f"{label}: brush_i18n ({rel}) entry {brush_key!r} must be a non-empty locale map"
            )
        for loc, name in locales.items():
            if not isinstance(loc, str) or not loc.strip():
                raise SystemExit(
                    f"{label}: brush_i18n ({rel}) entry {brush_key!r} has empty locale key"
                )
            if not isinstance(name, str) or not name.strip():
                raise SystemExit(
                    f"{label}: brush_i18n ({rel}) entry {brush_key!r}.{loc} must be a non-empty string"
                )

    return rel


def validate_palette_i18n_file(
    label: str,
    folder: pathlib.Path,
    pack: Dict[str, Any],
) -> Optional[str]:
    """Validate optional palette_i18n JSON localization table (e.g. palette_lang.json)."""
    raw = pack.get("palette_i18n")
    if raw is None:
        return None
    rel = validate_safe_rel_path(label, "palette_i18n", raw)
    target = folder / rel
    if not target.is_file():
        raise SystemExit(f"{label}: palette_i18n file not found: {rel}")

    try:
        data = json.loads(target.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise SystemExit(f"{label}: invalid JSON in palette_i18n ({rel}): {exc}") from exc

    if not isinstance(data, dict) or not isinstance(data.get("palettes"), dict):
        raise SystemExit(
            f"{label}: palette_i18n ({rel}) must contain a 'palettes' object"
        )
    for pal_key, entry in data["palettes"].items():
        if not isinstance(pal_key, str) or not pal_key.strip():
            raise SystemExit(f"{label}: palette_i18n ({rel}) contains empty palette key")
        if not isinstance(entry, dict):
            raise SystemExit(
                f"{label}: palette_i18n ({rel}) entry {pal_key!r} must be an object"
            )
        title_map = entry.get("title")
        if title_map is not None:
            if not isinstance(title_map, dict):
                raise SystemExit(
                    f"{label}: palette_i18n ({rel}) {pal_key!r}.title must be an object"
                )
            for loc, val in title_map.items():
                if not isinstance(loc, str) or not loc.strip() or not isinstance(val, str) or not val.strip():
                    raise SystemExit(
                        f"{label}: palette_i18n ({rel}) {pal_key!r}.title[{loc!r}] invalid"
                    )
        swatches = entry.get("swatches")
        if swatches is not None and not isinstance(swatches, (dict, list)):
            raise SystemExit(
                f"{label}: palette_i18n ({rel}) {pal_key!r}.swatches must be an object or list"
            )

    return rel


def normalize_detail_metadata(
    label: str,
    folder: pathlib.Path,
    folder_rel: str,
    pack: Dict[str, Any],
) -> Dict[str, Any]:
    """Validate and normalize optional detail-window fields: readme, repository, homepage, media, i18n."""
    extra: Dict[str, Any] = {}

    readme = pack.get("readme")
    if readme is not None:
        readme_rel = validate_safe_rel_path(label, "readme", readme)
        if not (folder / readme_rel).is_file():
            raise SystemExit(f"{label}: readme file not found: {readme_rel}")
        extra["readme"] = readme_rel
    elif (folder / "README.md").is_file():
        extra["readme"] = "README.md"

    repo = pack.get("repository") or pack.get("repo")
    if repo is not None:
        if not isinstance(repo, str) or not repo.strip().startswith("https://"):
            raise SystemExit(f"{label}: repository must be an https:// URL")
        extra["repository"] = repo.strip()
    else:
        extra["repository"] = f"{DEFAULT_GITHUB_REPO}/tree/{DEFAULT_GITHUB_BRANCH}/{folder_rel}"

    homepage = pack.get("homepage")
    if homepage is not None:
        if not isinstance(homepage, str) or not homepage.strip().startswith("https://"):
            raise SystemExit(f"{label}: homepage must be an https:// URL")
        extra["homepage"] = homepage.strip()

    raw_media = pack.get("media")
    if raw_media is not None:
        if not isinstance(raw_media, list):
            raise SystemExit(f"{label}: media must be a list")
        normalized_media: List[Dict[str, Any]] = []
        for idx, item in enumerate(raw_media):
            if isinstance(item, str):
                item = {"src": item}
            if not isinstance(item, dict) or not isinstance(item.get("src"), str) or not item["src"].strip():
                raise SystemExit(f"{label}: media[{idx}] must have a non-empty string 'src'")
            src = item["src"].strip().lstrip("./")
            if src.startswith("https://"):
                kind = (item.get("kind") or ("gif" if src.lower().endswith(".gif") else "image")).strip().lower()
            else:
                if src.startswith("/") or ".." in pathlib.PurePosixPath(src).parts:
                    raise SystemExit(f"{label}: media[{idx}] has unsafe path: {src}")
                media_path = folder / src
                if not media_path.is_file():
                    raise SystemExit(f"{label}: media[{idx}] file not found: {src}")
                ext = media_path.suffix.lower()
                if ext not in SUPPORTED_MEDIA_EXTENSIONS:
                    raise SystemExit(f"{label}: media[{idx}] unsupported extension '{ext}': {src}")
                size = media_path.stat().st_size
                if size > MAX_MEDIA_BYTES:
                    raise SystemExit(
                        f"{label}: media[{idx}] {src} is {size} bytes, exceeding limit of {MAX_MEDIA_BYTES} bytes"
                    )
                kind = (item.get("kind") or ("gif" if ext == ".gif" else "image")).strip().lower()
            entry: Dict[str, Any] = {"src": src, "kind": kind}
            if isinstance(item.get("caption"), str) and item["caption"].strip():
                entry["caption"] = item["caption"].strip()
            if isinstance(item.get("alt"), str) and item["alt"].strip():
                entry["alt"] = item["alt"].strip()
            normalized_media.append(entry)
        if normalized_media:
            extra["media"] = normalized_media

    normalized_i18n = normalize_i18n_metadata(label, folder, pack)
    if normalized_i18n is not None:
        extra["i18n"] = normalized_i18n

    return extra


def validate_icon_size(label: str, icon_path: pathlib.Path) -> None:
    size = icon_path.stat().st_size
    if size > MAX_ICON_BYTES:
        raise SystemExit(
            f"{label}: icon {icon_path.name} is {size} bytes, "
            f"exceeding limit of {MAX_ICON_BYTES} bytes (512 KiB)"
        )


def validate_package_size(package: pathlib.Path, size: int) -> None:
    if size > MAX_PACKAGE_BYTES:
        raise SystemExit(
            f"{package.name}: package size {size} bytes exceeds "
            f"client limit of {MAX_PACKAGE_BYTES} bytes (32 MiB)"
        )


def count_bundle_brushes(bundle_path: pathlib.Path) -> int:
    """Count .kpp / .myb brush preset entries inside a .bundle ZIP archive."""
    try:
        with zipfile.ZipFile(bundle_path, "r") as zf:
            count = 0
            for info in zf.infolist():
                if info.is_dir():
                    continue
                rel = pathlib.PurePosixPath(info.filename)
                if any(part.startswith(".") for part in rel.parts):
                    continue
                if rel.suffix.lower() in KPP_SINGLE_EXTENSIONS:
                    count += 1
            return count
    except zipfile.BadZipFile as exc:
        raise SystemExit(f"{bundle_path}: invalid .bundle archive: {exc}") from exc


def inspect_brush_folder(folder: pathlib.Path) -> Tuple[str, int, List[pathlib.Path]]:
    """Scan a brushes/<id>/ folder for supported brush files.

    Returns (detected_format, brush_count, brush_files).
    """
    brush_files: List[pathlib.Path] = []
    has_mrb = False
    has_kpp = False
    brush_count = 0

    for path in sorted(folder.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(folder)
        if is_hidden(rel):
            continue
        ext = path.suffix.lower()
        if ext not in SUPPORTED_BRUSH_EXTENSIONS:
            continue

        brush_files.append(path)
        if ext in MRB_EXTENSIONS:
            has_mrb = True
            brush_count += 1
        elif ext in KPP_SINGLE_EXTENSIONS:
            has_kpp = True
            brush_count += 1
        elif ext in KPP_BUNDLE_EXTENSIONS:
            has_kpp = True
            bundle_count = count_bundle_brushes(path)
            brush_count += bundle_count

    if not brush_files:
        raise SystemExit(
            f"{folder.name}: no supported brush files found "
            f"(expected one of {', '.join(sorted(SUPPORTED_BRUSH_EXTENSIONS))})"
        )

    if has_mrb and has_kpp:
        detected_format = "mixed"
    elif has_mrb:
        detected_format = "mrb"
    else:
        detected_format = "kpp"

    return detected_format, brush_count, brush_files


def is_reserved_non_palette_json(path: pathlib.Path) -> bool:
    name_lower = path.name.lower()
    return (
        name_lower in RESERVED_NON_PALETTE_JSON_NAMES
        or name_lower.endswith("_meta.json")
        or name_lower.endswith("_lang.json")
    )


def count_gpl_colors(path: pathlib.Path) -> int:
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    if not lines or not lines[0].strip().lower().startswith("gimp palette"):
        raise SystemExit(f"{path}: invalid GIMP Palette header")
    count = 0
    for raw in lines[1:]:
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        low = line.lower()
        if low.startswith("name:") or low.startswith("columns:"):
            continue
        parts = line.split()
        if len(parts) >= 3:
            try:
                int(parts[0])
                int(parts[1])
                int(parts[2])
                count += 1
            except ValueError:
                continue
    if count == 0:
        raise SystemExit(f"{path}: GIMP Palette has 0 colors")
    return count


def count_ase_colors(path: pathlib.Path) -> int:
    data = path.read_bytes()
    if len(data) < 128:
        raise SystemExit(f"{path}: Aseprite file too short (<128 bytes)")
    _, magic, frames = struct.unpack_from("<IH H", data, 0)
    if magic != 0xA5E0:
        raise SystemExit(f"{path}: invalid Aseprite magic 0x{magic:04X}")
    offset = 128
    for _ in range(frames):
        if offset + 16 > len(data):
            break
        _, frame_magic, old_chunks, _, _, new_chunks = struct.unpack_from(
            "<IHHH2sI", data, offset
        )
        if frame_magic != 0xF1FA:
            raise SystemExit(f"{path}: invalid Aseprite frame magic")
        offset += 16
        chunk_count = new_chunks if new_chunks != 0 else old_chunks
        for _ in range(chunk_count):
            if offset + 6 > len(data):
                break
            chunk_size, chunk_type = struct.unpack_from("<IH", data, offset)
            if chunk_type == 0x2019 and offset + 26 <= len(data):
                (palette_size,) = struct.unpack_from("<I", data, offset + 6)
                if palette_size > 0:
                    return int(palette_size)
            elif chunk_type in (0x0004, 0x0011) and offset + 8 <= len(data):
                (packets,) = struct.unpack_from("<H", data, offset + 6)
                pos = offset + 8
                total = 0
                for _ in range(packets):
                    if pos + 2 > len(data):
                        break
                    _, raw_cnt = data[pos], data[pos + 1]
                    cnt = 256 if raw_cnt == 0 else raw_cnt
                    total += cnt
                    pos += 2 + cnt * 3
                if total > 0:
                    return total
            offset += max(chunk_size, 6)
    raise SystemExit(f"{path}: Aseprite file contains no palette chunk")


def count_json_palette_colors(path: pathlib.Path) -> int:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise SystemExit(f"{path}: invalid JSON palette: {exc}") from exc
    if not isinstance(data, dict):
        raise SystemExit(f"{path}: JSON palette root must be an object")
    colors = data.get("colors") if "colors" in data else data.get("swatches")
    if not isinstance(colors, list) or not colors:
        raise SystemExit(f"{path}: JSON palette must contain a non-empty 'colors' list")
    return len(colors)


def inspect_palette_folder(folder: pathlib.Path) -> Tuple[str, int, List[pathlib.Path]]:
    """Scan a palettes/<id>/ folder for supported palette files.

    Returns (detected_format, total_color_count, palette_files).
    """
    palette_files: List[pathlib.Path] = []
    has_json = False
    has_gpl = False
    has_ase = False
    color_count = 0

    for path in sorted(folder.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(folder)
        if is_hidden(rel) or is_excluded_from_msr(rel):
            continue
        ext = path.suffix.lower()
        if ext not in SUPPORTED_PALETTE_EXTENSIONS:
            continue
        if ext in JSON_PALETTE_EXTENSIONS and is_reserved_non_palette_json(path):
            continue

        palette_files.append(path)
        if ext in JSON_PALETTE_EXTENSIONS:
            has_json = True
            color_count += count_json_palette_colors(path)
        elif ext in GPL_PALETTE_EXTENSIONS:
            has_gpl = True
            color_count += count_gpl_colors(path)
        elif ext in ASE_PALETTE_EXTENSIONS:
            has_ase = True
            color_count += count_ase_colors(path)

    if not palette_files:
        raise SystemExit(
            f"palettes/{folder.name}: no supported palette files found "
            f"(expected one of {', '.join(sorted(SUPPORTED_PALETTE_EXTENSIONS))})"
        )

    fmt_kinds = int(has_json) + int(has_gpl) + int(has_ase)
    if fmt_kinds > 1:
        detected_format = "mixed"
    elif has_gpl:
        detected_format = "gpl"
    elif has_ase:
        detected_format = "ase"
    else:
        detected_format = "json"

    return detected_format, color_count, palette_files


def write_deterministic_msr(
    folder: pathlib.Path,
    package: pathlib.Path,
    pack_json_override: Optional[Dict[str, Any]] = None,
) -> Tuple[str, int]:
    """Pack a folder into a deterministic ZIP archive at `package`."""
    with zipfile.ZipFile(package, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(folder.rglob("*")):
            if not path.is_file():
                continue
            rel = path.relative_to(folder)
            if is_hidden(rel) or is_excluded_from_msr(rel):
                continue
            info = zipfile.ZipInfo(rel.as_posix(), date_time=FIXED_ZIP_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            if pack_json_override is not None and rel.as_posix() == "pack.json":
                payload = (
                    json.dumps(pack_json_override, ensure_ascii=False, indent=2) + "\n"
                ).encode("utf-8")
            else:
                payload = path.read_bytes()
            archive.writestr(info, payload)

    raw_bytes = package.read_bytes()
    sha256 = hashlib.sha256(raw_bytes).hexdigest()
    return sha256, len(raw_bytes)


def validate_bucket_textures_file(
    label: str,
    folder: pathlib.Path,
    pack: Dict[str, Any],
) -> Optional[str]:
    """Validate optional bucket_textures JSON manifest (e.g. bucket_textures.json)."""
    raw = pack.get("bucket_textures")
    if raw is None:
        return None
    rel = validate_safe_rel_path(label, "bucket_textures", raw)
    target = folder / rel
    if not target.is_file():
        raise SystemExit(f"{label}: bucket_textures file not found: {rel}")

    try:
        data = json.loads(target.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise SystemExit(f"{label}: invalid JSON in bucket_textures ({rel}): {exc}") from exc

    if not isinstance(data, dict):
        raise SystemExit(f"{label}: bucket_textures ({rel}) root must be a JSON object")
    presets = data.get("presets")
    if not isinstance(presets, list) or not presets:
        raise SystemExit(
            f"{label}: bucket_textures ({rel}) must contain a non-empty 'presets' list"
        )
    seen_preset_ids = set()
    for idx, preset in enumerate(presets):
        if not isinstance(preset, dict):
            raise SystemExit(
                f"{label}: bucket_textures ({rel}) presets[{idx}] must be an object"
            )
        pid = preset.get("id")
        if not isinstance(pid, str) or not pid.strip():
            raise SystemExit(
                f"{label}: bucket_textures ({rel}) presets[{idx}] missing non-empty 'id'"
            )
        pid = pid.strip()
        if pid in seen_preset_ids:
            raise SystemExit(
                f"{label}: bucket_textures ({rel}) duplicate preset id '{pid}'"
            )
        seen_preset_ids.add(pid)
        pname = preset.get("name")
        if not isinstance(pname, str) or not pname.strip():
            raise SystemExit(
                f"{label}: bucket_textures ({rel}) preset '{pid}' missing non-empty 'name'"
            )
        bands = preset.get("bands")
        if bands is not None:
            if not isinstance(bands, list):
                raise SystemExit(
                    f"{label}: bucket_textures ({rel}) preset '{pid}'.bands must be a list"
                )
            for b_idx, band in enumerate(bands):
                if not isinstance(band, dict):
                    raise SystemExit(
                        f"{label}: bucket_textures ({rel}) preset '{pid}'.bands[{b_idx}] must be an object"
                    )
                role = str(band.get("role", "primary")).strip().lower()
                if role not in VALID_PLAID_BAND_ROLES:
                    raise SystemExit(
                        f"{label}: bucket_textures ({rel}) preset '{pid}'.bands[{b_idx}] invalid role '{role}'"
                    )
                axis = str(band.get("axis", "both")).strip().lower()
                if axis not in VALID_PLAID_BAND_AXES:
                    raise SystemExit(
                        f"{label}: bucket_textures ({rel}) preset '{pid}'.bands[{b_idx}] invalid axis '{axis}'"
                    )
    return rel


def pack_plugin_folder(
    root: pathlib.Path, dist: pathlib.Path, folder: pathlib.Path
) -> Dict[str, Any]:
    pack_file = folder / "pack.json"
    if not pack_file.is_file():
        raise SystemExit(f"{folder.name}: missing pack.json")

    pack = json.loads(pack_file.read_text(encoding="utf-8"))
    missing = [key for key in PLUGIN_REQUIRED if not pack.get(key)]
    if missing:
        raise SystemExit(f"{folder.name}: pack.json lacks {', '.join(missing)}")
    if pack["id"] != folder.name:
        raise SystemExit(f"{folder.name}: folder name does not match id {pack['id']}")
    if not (folder / pack["main"]).is_file():
        raise SystemExit(f"{folder.name}: main script not found: {pack['main']}")
    if pack.get("entry") and not (folder / pack["entry"]).is_file():
        raise SystemExit(f"{folder.name}: entry script not found: {pack['entry']}")
    if pack.get("icon"):
        icon_path = folder / pack["icon"]
        if not icon_path.is_file():
            raise SystemExit(f"{folder.name}: icon not found: {pack['icon']}")
        validate_icon_size(folder.name, icon_path)
    validate_bucket_textures_file(folder.name, folder, pack)

    folder_rel = folder.relative_to(root).as_posix()
    detail_extra = normalize_detail_metadata(folder.name, folder, folder_rel, pack)

    package = dist / f"{pack['id']}-{pack['version']}.msr"
    sha256, size = write_deterministic_msr(folder, package)
    validate_package_size(package, size)

    entry = {
        **pack,
        **detail_extra,
        "kind": pack.get("kind") or "plugin",
        "package": package.relative_to(root).as_posix(),
        "path": folder_rel,
        "sha256": sha256,
        "size": size,
    }
    print(f"packed {package.relative_to(root)} ({size} bytes, sha256={sha256[:12]}...)")
    return entry


def pack_brush_folder(
    root: pathlib.Path, dist: pathlib.Path, folder: pathlib.Path
) -> Dict[str, Any]:
    pack_file = folder / "pack.json"
    if not pack_file.is_file():
        raise SystemExit(f"brushes/{folder.name}: missing pack.json")

    pack = json.loads(pack_file.read_text(encoding="utf-8"))
    missing = [key for key in BRUSH_PACK_REQUIRED if not pack.get(key)]
    if missing:
        raise SystemExit(f"brushes/{folder.name}: pack.json lacks {', '.join(missing)}")
    if pack["id"] != folder.name:
        raise SystemExit(
            f"brushes/{folder.name}: folder name does not match id {pack['id']}"
        )

    icon = pack.get("icon")
    if icon:
        icon_path = folder / icon
        if not icon_path.is_file():
            raise SystemExit(f"brushes/{folder.name}: icon not found: {icon}")
        validate_icon_size(f"brushes/{folder.name}", icon_path)
    else:
        for candidate in ("icon.png", "icon.svg"):
            candidate_path = folder / candidate
            if candidate_path.is_file():
                validate_icon_size(f"brushes/{folder.name}", candidate_path)
                icon = candidate
                break

    detected_format, brush_count, _ = inspect_brush_folder(folder)

    explicit_format = pack.get("brush_format")
    if explicit_format:
        if explicit_format not in VALID_BRUSH_FORMATS:
            raise SystemExit(
                f"brushes/{folder.name}: invalid brush_format '{explicit_format}' "
                f"(expected one of {', '.join(sorted(VALID_BRUSH_FORMATS))})"
            )
        brush_format = explicit_format
    else:
        brush_format = detected_format

    license_id = pack.get("license")
    if license_id is not None and not isinstance(license_id, str):
        raise SystemExit(f"brushes/{folder.name}: license must be a string")

    brush_i18n = validate_brush_i18n_file(f"brushes/{folder.name}", folder, pack)

    normalized_pack: Dict[str, Any] = {
        "schema_version": pack.get("schema_version") or 1,
        **pack,
        "title": pack.get("title") or pack["name"],
        "kind": pack.get("kind") or "brush_pack",
        "category": pack.get("category") or "brush",
        "minHostVersion": pack.get("minHostVersion") or "0.6.2",
        "brush_format": brush_format,
        "brush_count": brush_count,
    }
    if license_id and license_id.strip():
        normalized_pack["license"] = license_id.strip()
    if brush_i18n:
        normalized_pack["brush_i18n"] = brush_i18n
    if icon:
        normalized_pack["icon"] = icon

    folder_rel = folder.relative_to(root).as_posix()
    detail_extra = normalize_detail_metadata(f"brushes/{folder.name}", folder, folder_rel, pack)
    if "i18n" in detail_extra:
        normalized_pack["i18n"] = detail_extra["i18n"]

    package = dist / f"{normalized_pack['id']}-{normalized_pack['version']}.msr"
    sha256, size = write_deterministic_msr(
        folder, package, pack_json_override=normalized_pack
    )
    validate_package_size(package, size)

    entry = {
        **normalized_pack,
        **detail_extra,
        "package": package.relative_to(root).as_posix(),
        "path": folder_rel,
        "sha256": sha256,
        "size": size,
    }
    print(
        f"packed {package.relative_to(root)} "
        f"(brush_pack/{brush_format}, {brush_count} brushes, "
        f"{size} bytes, sha256={sha256[:12]}...)"
    )
    return entry


def pack_palette_folder(
    root: pathlib.Path, dist: pathlib.Path, folder: pathlib.Path
) -> Dict[str, Any]:
    pack_file = folder / "pack.json"
    if not pack_file.is_file():
        raise SystemExit(f"palettes/{folder.name}: missing pack.json")

    pack = json.loads(pack_file.read_text(encoding="utf-8"))
    missing = [key for key in PALETTE_PACK_REQUIRED if not pack.get(key)]
    if missing:
        raise SystemExit(f"palettes/{folder.name}: pack.json lacks {', '.join(missing)}")
    if pack["id"] != folder.name:
        raise SystemExit(
            f"palettes/{folder.name}: folder name does not match id {pack['id']}"
        )

    icon = pack.get("icon")
    if icon:
        icon_path = folder / icon
        if not icon_path.is_file():
            raise SystemExit(f"palettes/{folder.name}: icon not found: {icon}")
        validate_icon_size(f"palettes/{folder.name}", icon_path)
    else:
        for candidate in ("icon.png", "icon.svg"):
            candidate_path = folder / candidate
            if candidate_path.is_file():
                validate_icon_size(f"palettes/{folder.name}", candidate_path)
                icon = candidate
                break

    detected_format, color_count, _ = inspect_palette_folder(folder)

    explicit_format = pack.get("palette_format")
    if explicit_format:
        if explicit_format not in VALID_PALETTE_FORMATS:
            raise SystemExit(
                f"palettes/{folder.name}: invalid palette_format '{explicit_format}' "
                f"(expected one of {', '.join(sorted(VALID_PALETTE_FORMATS))})"
            )
        palette_format = explicit_format
    else:
        palette_format = detected_format

    license_id = pack.get("license")
    if license_id is not None and not isinstance(license_id, str):
        raise SystemExit(f"palettes/{folder.name}: license must be a string")

    palette_i18n = validate_palette_i18n_file(f"palettes/{folder.name}", folder, pack)

    normalized_pack: Dict[str, Any] = {
        "schema_version": pack.get("schema_version") or 1,
        **pack,
        "title": pack.get("title") or pack["name"],
        "kind": pack.get("kind") or "palette_pack",
        "category": pack.get("category") or "palette",
        "minHostVersion": pack.get("minHostVersion") or "0.7.6",
        "palette_format": palette_format,
        "color_count": color_count,
    }
    if license_id and license_id.strip():
        normalized_pack["license"] = license_id.strip()
    if palette_i18n:
        normalized_pack["palette_i18n"] = palette_i18n
    if icon:
        normalized_pack["icon"] = icon

    folder_rel = folder.relative_to(root).as_posix()
    detail_extra = normalize_detail_metadata(
        f"palettes/{folder.name}", folder, folder_rel, pack
    )
    if "i18n" in detail_extra:
        normalized_pack["i18n"] = detail_extra["i18n"]

    package = dist / f"{normalized_pack['id']}-{normalized_pack['version']}.msr"
    sha256, size = write_deterministic_msr(
        folder, package, pack_json_override=normalized_pack
    )
    validate_package_size(package, size)

    entry = {
        **normalized_pack,
        **detail_extra,
        "package": package.relative_to(root).as_posix(),
        "path": folder_rel,
        "sha256": sha256,
        "size": size,
    }
    print(
        f"packed {package.relative_to(root)} "
        f"(palette_pack/{palette_format}, {color_count} colors, "
        f"{size} bytes, sha256={sha256[:12]}...)"
    )
    return entry


def pack_repo(root: pathlib.Path = ROOT) -> Dict[str, Any]:
    root = root.resolve()
    dist = root / "dist"
    dist.mkdir(exist_ok=True)
    for old in dist.glob("*.msr"):
        old.unlink()

    listed: List[Dict[str, Any]] = []
    seen_ids: Dict[str, str] = {}

    plugins_dir = root / "plugins"
    if plugins_dir.is_dir():
        for folder in sorted(plugins_dir.iterdir()):
            if not folder.is_dir() or folder.name.startswith("."):
                continue
            entry = pack_plugin_folder(root, dist, folder)
            seen_ids[entry["id"]] = entry["path"]
            listed.append(entry)

    brushes_dir = root / "brushes"
    if brushes_dir.is_dir():
        for folder in sorted(brushes_dir.iterdir()):
            if not folder.is_dir() or folder.name.startswith("."):
                continue
            if folder.name in seen_ids:
                raise SystemExit(
                    f"duplicate package id '{folder.name}': "
                    f"conflicts with {seen_ids[folder.name]}"
                )
            entry = pack_brush_folder(root, dist, folder)
            seen_ids[entry["id"]] = entry["path"]
            listed.append(entry)

    palettes_dir = root / "palettes"
    if palettes_dir.is_dir():
        for folder in sorted(palettes_dir.iterdir()):
            if not folder.is_dir() or folder.name.startswith("."):
                continue
            if folder.name in seen_ids:
                raise SystemExit(
                    f"duplicate package id '{folder.name}': "
                    f"conflicts with {seen_ids[folder.name]}"
                )
            entry = pack_palette_folder(root, dist, folder)
            seen_ids[entry["id"]] = entry["path"]
            listed.append(entry)

    index = {"version": 1, "plugins": listed}
    (root / "plugins.json").write_text(
        json.dumps(index, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"wrote plugins.json ({len(listed)} entries)")
    return index


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Pack plugins/ and brushes/ into dist/*.msr and plugins.json."
    )
    parser.add_argument(
        "--root",
        type=pathlib.Path,
        default=ROOT,
        help="Repository root directory (defaults to parent of tools/).",
    )
    args = parser.parse_args()
    pack_repo(args.root)


if __name__ == "__main__":
    main()
