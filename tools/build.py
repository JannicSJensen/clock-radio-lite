#!/usr/bin/env python3
"""Build the native plugin and the three GitHub release assets."""
import hashlib
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIMIT = 4 * 1024 * 1024


def compile_plugin(root, manifest):
    sdk = Path(os.environ.get("ANDROID_HOME") or os.environ.get("ANDROID_SDK_ROOT")
               or Path.home() / "Android/Sdk")
    tools = sorted(sdk.glob("build-tools/*/d8"),
                   key=lambda p: tuple(int(n) for n in re.findall(r"\d+", p.parent.name)))
    platforms = sorted(sdk.glob("platforms/android-*/android.jar"),
                       key=lambda p: tuple(int(n) for n in re.findall(r"\d+", p.parent.name)))
    if not tools or not platforms:
        raise RuntimeError("Set ANDROID_HOME to an SDK with build-tools and an Android platform.")
    platform = str(platforms[-1])
    java_home = os.environ.get("JAVA_HOME")
    javac = str(Path(java_home) / "bin/javac") if java_home else "javac"
    with tempfile.TemporaryDirectory(prefix="clock-radio-build-") as temp:
        temp = Path(temp)
        sdk_classes, classes, dex = [temp / name for name in ("sdk", "classes", "dex")]
        for folder in (sdk_classes, classes, dex):
            folder.mkdir()
        subprocess.run([javac, "--release", "8", "-Xlint:all", "-Werror",
                        "-d", str(sdk_classes),
                        *map(str, sorted((root / "sdk/src").rglob("*.java")))], check=True)
        subprocess.run([javac, "--release", "8", "-Xlint:all", "-Werror",
                        "-cp", str(sdk_classes), "-d", str(classes),
                        *map(str, sorted((root / "src").rglob("*.java")))], check=True)
        subprocess.run([str(tools[-1]), "--min-api", str(manifest["minAndroidSdk"]),
                        "--lib", platform, "--classpath", str(sdk_classes),
                        "--output", str(dex),
                        *map(str, sorted(classes.rglob("*.class")))], check=True)
        dex_files = sorted(dex.glob("*.dex"))
        if not dex_files or sum(path.stat().st_size for path in dex_files) > LIMIT:
            raise ValueError("Missing or oversized plugin DEX")
        jar = io.BytesIO()
        with zipfile.ZipFile(jar, "w", zipfile.ZIP_DEFLATED) as archive:
            for path in dex_files:
                info = zipfile.ZipInfo(path.name, date_time=(2020, 1, 1, 0, 0, 0))
                info.compress_type = zipfile.ZIP_DEFLATED
                info.external_attr = 0o644 << 16
                archive.writestr(info, path.read_bytes())
        return jar.getvalue()


def build(root, version):
    root = Path(root)
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+(?:-[a-zA-Z0-9.-]+)?", version) or len(version) > 40:
        raise ValueError("Invalid plugin version")
    manifest = json.loads((root / "kiosk-satellite-plugin.json").read_text(encoding="utf-8"))
    if manifest["version"] != version:
        raise ValueError("Release tag must match the source manifest version")
    if (manifest["id"] != "clock-radio-lite" or manifest.get("entryClass") !=
            "io.github.jannicsjensen.clockradio.LanguageSettings"):
        raise ValueError("Expected the Clock Radio Lite language settings plugin")
    manifest_bytes = (root / "kiosk-satellite-plugin.json").read_bytes()
    files = [("kiosk-satellite-plugin.json", manifest_bytes), ("LICENSE", (root / "LICENSE").read_bytes())]
    files.append(("plugin.jar", compile_plugin(root, manifest)))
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
