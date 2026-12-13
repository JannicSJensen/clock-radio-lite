#!/usr/bin/env python3
"""Build the files-only plugin and the three GitHub release assets."""
import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIMIT = 4 * 1024 * 1024


def build(root, version):
    root = Path(root)
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+(?:-[a-zA-Z0-9.-]+)?", version) or len(version) > 40:
        raise ValueError("Invalid plugin version")
    manifest = json.loads((root / "kiosk-satellite-plugin.json").read_text(encoding="utf-8"))
    if manifest["version"] != version:
        raise ValueError("Release tag must match the source manifest version")
    if manifest["id"] != "clock-radio-lite" or "entryClass" in manifest:
        raise ValueError("Expected the files-only Clock Radio Lite plugin")
    manifest_bytes = (root / "kiosk-satellite-plugin.json").read_bytes()
    files = [("kiosk-satellite-plugin.json", manifest_bytes), ("LICENSE", (root / "LICENSE").read_bytes())]
    asset_root = root / "assets"
    if asset_root.is_symlink() or not asset_root.is_dir():
        raise ValueError("assets must be a non-symlink directory")
    for path in sorted(asset_root.rglob("*")):
        if path.is_symlink():
            raise ValueError(f"Symbolic link in assets: {path}")
        if path.is_file():
            relative = path.relative_to(asset_root)
            if len(relative.as_posix()) > 240 or any(
                not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,127}", part) for part in relative.parts
            ):
                raise ValueError(f"Invalid asset path: {relative}")
            files.append(("assets/" + relative.as_posix(), path.read_bytes()))
    if len(files) > 512 or len(manifest_bytes) > 32 * 1024 or sum(len(data) for _, data in files) > LIMIT:
        raise ValueError("Plugin package exceeds Kiosk Satellite limits")
    out = root / "dist"
    out.mkdir(exist_ok=True)
    package = out / f"{manifest['id']}-{version}.zip"
    with zipfile.ZipFile(package, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, data in files:
            info = zipfile.ZipInfo(name, date_time=(2020, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, data)
    if package.stat().st_size > LIMIT:
        package.unlink()
        raise ValueError("Plugin ZIP exceeds 4 MiB")
    digest = hashlib.sha256(package.read_bytes()).hexdigest()
    package.with_suffix(".zip.sha256").write_text(f"{digest}  {package.name}\n", encoding="utf-8")
    (out / "kiosk-satellite-plugin.json").write_bytes(manifest_bytes)
    return package


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python3 tools/build.py VERSION")
    print(build(ROOT, sys.argv[1]))
