# Horizon Legacy — macOS Intel x64
[Русский](README.ru.md) · [Windows guide](https://github.com/AugustineWorrk/Horizon-Offline-Launcher/tree/legacy-windows-x64)

Experimental compatibility build for older Intel Macs. Tested by the maintainer on macOS 11.7.10 Big Sur, Core i5-4278U, Intel Iris Graphics, 8 GB RAM. A world launched successfully; broader hardware support and performance are not guaranteed.

## Install and launch
Install and launch your own Minecraft 26.3 once, and install an Intel x64 Java 25 runtime. Download the test artifact from [successful CI run #3](https://github.com/AugustineWorrk/Horizon-Offline-Launcher/actions/runs/47224906970) (GitHub login and artifact retention apply). Extract both ZIP layers into a folder such as Downloads/Horizon-V3. Verify the supplied checksums and test signature; the CI test key is not a production trust anchor. If the artifact expires, run the [legacy workflow](.github/workflows/legacy-macos.yml) manually. 
```bash
cd "$HOME/Downloads/Horizon-V3/Horizon-Legacy-macOS-x64"
chmod +x Launch.command
./Launch.command
```

Select **legacy-macos-x64**, not the upstream Nightly. Prepare resources and play. Data lives in the bundle's data directory; back it up before replacing the bundle.

## Troubleshooting
- Java 8 or failed automatic Java download: install Java 25 x64, set JAVA_HOME to its actual Contents/Home directory and prepend its bin directory to PATH; verify with java -version.
- Gatekeeper: verify the archive and provenance first, then use macOS Privacy/Security approval for the trusted app. Do not disable Gatekeeper globally.
- Metal compute pipeline failure / Flatten section draws / broken terrain: this branch adds HORIZON_LEGACY_GPU=1 in Launch.command, disabling multi-draw, flat draws, GPU culling and GPU sprite animation paths. For diagnosis, HORIZON_FLAT_DRAWS=0 and HORIZON_GPU_CULL=0 can also be set before launch. HORIZON_PACKED_QUADS=0 was tested as an additional workaround; its necessity was not established.
- Missing or mismatched lwjgl-freetype 3.4.3: the Mojang-suffixed JAR is not byte-identical. Close Horizon, then fetch the exact Intel Mac artifacts and check SHA-1 before replacing files. Assumes the standard Minecraft library directory is linked to Horizon.
```bash
D="$HOME/Library/Application Support/minecraft/libraries/org/lwjgl/lwjgl-freetype/3.4.3"
mkdir -p "$D"
for f in lwjgl-freetype-3.4.3.jar lwjgl-freetype-3.4.3-natives-macos.jar; do
  curl -fL "https://repo.maven.apache.org/maven2/org/lwjgl/lwjgl-freetype/3.4.3/$f" -o "$D/$f.tmp" || break
  case "$f" in
    *natives*) expected=6787804906997dcc4f22c99f0235f0f07bdd2559 ;;
    *) expected=d2b12961d44f92860fb1ab501f9c69b7a2975236 ;;
  esac
  printf "%s  %s\n" "$expected" "$D/$f.tmp" | shasum -a 1 -c - && mv "$D/$f.tmp" "$D/$f" || break
done
```

- No space left on device: free disk space before preparing; do not delete worlds or original Minecraft files.

## Build
Run the legacy-macos workflow on this branch. It targets x86_64 and macOS 11, builds the launcher/client/prepare/ctl and packages a test artifact. [Verified build](https://github.com/AugustineWorrk/Horizon-Offline-Launcher/actions/runs/47224906970) used commit 6f18761. No production release is claimed.

## Credits and license
Unofficial compatibility fork of [gerdaroot/Horizon-Offline-Launcher](https://github.com/gerdaroot/Horizon-Offline-Launcher), based on [Horizon](https://github.com/horizon-rust/horizon) by Ludovic Marie and contributors. MIT: [LICENSE](LICENSE); [third-party notices](THIRD_PARTY_NOTICES.md). Not affiliated with Mojang or Microsoft. Use your own legitimately obtained Minecraft Java Edition 26.3 installation; no Minecraft assets or JARs are distributed here. [Original documentation](https://playhorizon.dev/docs).
