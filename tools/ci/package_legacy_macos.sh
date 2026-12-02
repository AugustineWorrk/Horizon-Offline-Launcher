#!/usr/bin/env bash
# Package the checked native executables and Horizon-owned exporter code.
set -euo pipefail

target=x86_64-apple-darwin
game="target/$target/release"
launcher="launcher/target/$target/release/horizon-launcher"
exporters=$1
dist=$2
mkdir -p "$dist"
dist=$(cd "$dist" && pwd -P)
stage=$(mktemp -d)
trap 'rm -rf "$stage"' EXIT

bundle="$stage/Horizon-Legacy-macOS-x64"
version="$bundle/data/versions/legacy-macos-x64"
mkdir -p "$version/exporters"

for file in "$launcher" "$game/horizon-client" "$game/horizon-prepare" "$game/horizon-ctl"; do
    [[ "$(lipo -archs "$file")" == x86_64 ]]
    xcrun vtool -show-build "$file" | awk '
        $1 == "platform" && $2 == "MACOS" { mac = 1 }
        $1 == "minos" && $2 ~ /^11\.0(\.0)?$/ { minimum = 1 }
        END { exit !(mac && minimum) }
    '
    if [[ "$file" == "$launcher" ]]; then dest="$bundle"; else dest="$version"; fi
    install -m 755 "$file" "$dest/"
    codesign --force --sign - "$dest/${file##*/}"
    codesign --verify --strict "$dest/${file##*/}"
done

git archive HEAD LICENSE THIRD_PARTY_NOTICES.md research-lock.json \
    crates/horizon-prepare/Cargo.toml crates/horizon-prepare/build.rs crates/horizon-prepare/src \
    mods/horizon/src/test/java/dev/horizonlab/parity | tar -xf - -C "$version"
install -m 755 packaging/macos/legacy-launch.sh "$bundle/Launch.command"
cp docs/legacy-macos.md "$bundle/README.md"
touch "$version/.installed"
# Keep a fresh portable install on the bundled version and avoid surprise downloads.
printf '%s\n' '{"selected":"legacy-macos-x64","install_new_versions":false}' > "$bundle/data/settings.json"

# Only the generated class files listed and hashed by the preparer's exporter manifest.
python3 - "$exporters" "$version/exporters" <<'PY'
import hashlib
import json
from pathlib import Path
import shutil
import sys

source, dest = map(Path, sys.argv[1:])
manifest = source / "manifest.json"
classes = json.loads(manifest.read_text())["classes"]
for side in ("client", "server"):
    if f"{side}/dev/horizonlab/parity/PrepareWorker.class" not in classes:
        raise SystemExit(f"Missing {side} exporter entry point")
for name, expected in classes.items():
    path = Path(name)
    if (path.parts[:4] not in (("client", "dev", "horizonlab", "parity"),
                               ("server", "dev", "horizonlab", "parity"))
            or ".." in path.parts or path.suffix != ".class"):
        raise SystemExit(f"Unexpected exporter path {name}")
    if hashlib.sha256((source / path).read_bytes()).hexdigest() != expected:
        raise SystemExit(f"Exporter checksum mismatch for {name}")
    (dest / path).parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source / path, dest / path)
shutil.copyfile(manifest, dest / "manifest.json")
PY

archive="$dist/Horizon-Legacy-macOS-x64.zip"
(cd "$stage" && zip -qr Horizon-Legacy-macOS-x64.zip Horizon-Legacy-macOS-x64)
unzip -tq "$stage/Horizon-Legacy-macOS-x64.zip"
mv -f "$stage/Horizon-Legacy-macOS-x64.zip" "$archive"
