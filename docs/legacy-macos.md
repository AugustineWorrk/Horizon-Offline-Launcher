# Horizon Legacy on Intel macOS

This build targets x86_64 and macOS 11.0 or later. Big Sur 11.7.10, Core i5-4278U,
Intel Iris 5100 and 8 GB of shared system memory are the hardware acceptance
target. The CI runner uses a newer version of macOS.

## Build and install

Run the **Legacy macOS x64** workflow manually. After merge, maintainers can
enable **release_signature** on upstream main to get the artifact signed with
Horizon's release key. The default run signs with a throwaway key and verifies
it to exercise the workflow. Its `-test` artifact is for CI testing only.

Download the project-signed Actions artifact and extract its outer archive.
From a trusted checkout of this project, verify the inner ZIP before opening it.
Run the verification on a machine with Rust if the target Mac has limited disk.

```sh
cargo run --locked -p horizon-release-sign -- verify \
  --tag "$(cat /path/to/download/signing-tag.txt)" /path/to/download
```

Extract the verified `Horizon-Legacy-macOS-x64.zip` to a writable folder and
open `Launch.command` or run it from Terminal. The bundle contains the
launcher, native client, preparer, control tool and Horizon's precompiled Java
exporters. Minecraft jars, assets and prepared game data come from your own
Minecraft installation. Redownload or repair 26.3 through your Minecraft
launcher if it still has the superseded FreeType libraries. The pinned Intel
FreeType native declares a minimum macOS version of 10.11. The vanilla
`--tracy` profiling option loads a native library that declares macOS 15.
Horizon preparation runs its own exporter entry points without that profiler.

To use Liberica JDK 25.0.5, set `JAVA_HOME` to its `Contents/Home` directory,
then start `Launch.command` from the same Terminal. With no override, the
script looks up an Intel Java 25 with macOS's `java_home`. The bundle keeps its
launcher data alongside the executables and its own launcher build across
sessions. It opens with **legacy-macos-x64** selected and automatic game
downloads off. Preparation uses one job by default to limit peak memory.
`install.sh` selects the native launcher archive for the Mac's architecture
from the regular release channel. The standalone Legacy bundle follows the
signed-artifact procedure above.

## Graphics and hardware acceptance

GPUI Fast 0.1.13's ahead-of-time build sets a macOS 12 minimum for its Metal
shaders. The Legacy build uses GPUI's runtime shader compilation so Big Sur's
compiler selects its supported language level, MSL 2.3. The native game's wgpu
Metal backend independently selects MSL 2.3 on Big Sur. See the
[Metal Shading Language Specification](https://developer.apple.com/metal/Metal-Shading-Language-Specification.pdf).

Metal is the native game's macOS renderer. The game checks the adapter's texture
array limit and uses smaller arrays on Metal. The build's Mach-O deployment
target check cannot establish which adapter limits the Iris 5100 exposes.

On a physical Intel MacBook with Big Sur 11.7.10, verify that:

- The launcher opens, draws paths and text, and can be reopened without Metal
  library or pipeline errors. Inspect the crash report if GPUI fails.
- Liberica's Intel `java -version` succeeds and Prepare completes from a
  refreshed 26.3 installation. Repeat Prepare to test cache reuse, and measure
  available disk space and peak memory during the first run.
- The client selects the Iris 5100 Metal adapter, opens the title screen, and
  loads and saves a small world at low render distance. Check textures, water
  and lighting for artifacts and record frame time and memory use. If device
  creation fails, capture the adapter limits and renderer startup log.
