#!/usr/bin/env python3
"""Packs each plugin of plugins/ into dist/<id>-<version>.msr (a zip of its
folder with pack.json at the archive root) and writes plugins.json, the
plugin market index including sha256 and byte size.

usage: python3 tools/pack.py
"""
import hashlib
import json
import pathlib
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
REQUIRED = ("id", "name", "version", "main")
FIXED_ZIP_TIME = (2026, 1, 1, 0, 0, 0)


def is_hidden(relative_path: pathlib.Path) -> bool:
    return any(part.startswith(".") for part in relative_path.parts)


def main() -> None:
    dist = ROOT / "dist"
    dist.mkdir(exist_ok=True)
    for old in dist.glob("*.msr"):
        old.unlink()

    plugins_dir = ROOT / "plugins"
    listed = []

    for folder in sorted(plugins_dir.iterdir()):
        if not folder.is_dir() or folder.name.startswith("."):
            continue
        pack_file = folder / "pack.json"
        if not pack_file.is_file():
            raise SystemExit(f"{folder.name}: missing pack.json")

        pack = json.loads(pack_file.read_text(encoding="utf-8"))
        missing = [key for key in REQUIRED if not pack.get(key)]
        if missing:
            raise SystemExit(f"{folder.name}: pack.json lacks {', '.join(missing)}")
        if pack["id"] != folder.name:
            raise SystemExit(f"{folder.name}: folder name does not match id {pack['id']}")
        if not (folder / pack["main"]).is_file():
            raise SystemExit(f"{folder.name}: main script not found: {pack['main']}")
        if pack.get("entry") and not (folder / pack["entry"]).is_file():
            raise SystemExit(f"{folder.name}: entry script not found: {pack['entry']}")
        if pack.get("icon") and not (folder / pack["icon"]).is_file():
            raise SystemExit(f"{folder.name}: icon not found: {pack['icon']}")

        package = dist / f"{pack['id']}-{pack['version']}.msr"
        with zipfile.ZipFile(package, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            for path in sorted(folder.rglob("*")):
                if not path.is_file():
                    continue
                rel = path.relative_to(folder)
                if is_hidden(rel):
                    continue
                info = zipfile.ZipInfo(rel.as_posix(), date_time=FIXED_ZIP_TIME)
                info.compress_type = zipfile.ZIP_DEFLATED
                info.external_attr = 0o644 << 16
                archive.writestr(info, path.read_bytes())

        raw_bytes = package.read_bytes()
        sha256 = hashlib.sha256(raw_bytes).hexdigest()
        size = len(raw_bytes)

        listed.append(
            {
                **pack,
                "package": package.relative_to(ROOT).as_posix(),
                "path": folder.relative_to(ROOT).as_posix(),
                "sha256": sha256,
                "size": size,
            }
        )
        print(f"packed {package.relative_to(ROOT)} ({size} bytes, sha256={sha256[:12]}...)")

    index = {"version": 1, "plugins": listed}
    (ROOT / "plugins.json").write_text(
        json.dumps(index, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"wrote plugins.json ({len(listed)} plugins)")


if __name__ == "__main__":
    main()
