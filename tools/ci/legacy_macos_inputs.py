#!/usr/bin/env python3
"""Stage Mojang's pinned build inputs outside the public release tree."""

import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import lab


def stage(root):
    game = json.loads(lab.LOCK.read_text())["minecraft"]
    version = game["version"]
    sha1 = game["manifest_sha1"]
    version_dir = root / "versions" / version
    manifest_path = lab.download(
        f"https://piston-meta.mojang.com/v1/packages/{sha1}/{version}.json",
        version_dir / f"{version}.json", sha1,
    )
    manifest = json.loads(manifest_path.read_text())
    freetype = {
        library["name"]: library["downloads"]["artifact"]["sha1"]
        for library in manifest["libraries"]
        if library["name"].startswith("org.lwjgl:lwjgl-freetype:")
    }
    if freetype != game["freetype_sha1"]:
        raise ValueError("The pinned Mojang manifest and FreeType checksums disagree")
    for side, path in (("client", version_dir / f"{version}.jar"),
                       ("server", root / "server.jar")):
        lab.download(manifest["downloads"][side]["url"], path, game[f"{side}_sha1"])
    for artifact in lab.client_library_artifacts(manifest):
        lab.download(artifact["url"], root / "libraries" / artifact["path"], artifact["sha1"])


if __name__ == "__main__":
    stage(Path(sys.argv[1]))
