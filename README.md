# Horizon — Windows x64 compatibility guide
[Русский](README.ru.md) · [macOS Intel build](https://github.com/AugustineWorrk/Horizon-Offline-Launcher/tree/legacy-macos-x64)

Tested on Windows 10 22H2 (19045), Intel Celeron N3060, 4 GB RAM, launcher 1.4.4, Nightly 280c0ed (2026-11-15). The maintainer confirmed successful play after troubleshooting. This branch retains upstream Windows code; it is not a new engine build.

## Install
Use the [original Windows installer](https://github.com/gerdaroot/Horizon-Offline-Launcher/releases/latest/download/Horizon-Offline-Launcher-Setup.exe). Install and run your own Minecraft Java Edition 26.3 to its main menu once. Java 25 is required for preparation; install x64 Java 25 if automatic detection fails. Open Horizon, select Nightly, prepare and play.

## Download interrupted / Windows error 10060
Check HTTPS connectivity to github.com, api.github.com and release-assets.githubusercontent.com with Test-NetConnection -Port 443. A successful TCP test does not prove a full download works. Test the actual archive:
```powershell
$base = "https://github.com/gerdaroot/Horizon-Offline-Launcher/releases/download/nightly"
$zip = "$env:TEMP\horizon-windows-x64.zip"
curl.exe -fL --connect-timeout 20 --max-time 300 -o $zip "$base/horizon-windows-x64.zip"
Get-FileHash $zip -Algorithm SHA256
```

For the tested Nightly the SHA-256 was 3e642655e78ce74adcd76314eb5e7461f538fcfd59a318a3a3b38190ede3c8ab. For newer releases compare against their published SHA256SUMS and signature instead. Retry installation in the launcher; the exact cause of the original timeout was not established. Do not disable antivirus or signature checks. An empty .partial directory alone is not proof of a filesystem error.

## Missing LWJGL / not the pinned file
Close Horizon. Minecraft 26.3 may provide lwjgl-freetype 3.4.3-mojang-2.15.0 instead of plain 3.4.3. Renaming it fails SHA-1 verification. The following commands install only the exact base and Windows x64 native JARs, checking the pinned hashes observed in the tested Nightly. They assume the linked-minecraft directory already exists after a preparation attempt.
```powershell
$ErrorActionPreference = "Stop"
$dst = "$env:APPDATA\horizon-launcher\linked-minecraft\libraries\org\lwjgl\lwjgl-freetype\3.4.3"
New-Item -ItemType Directory -Force $dst | Out-Null
$files = @{
  "lwjgl-freetype-3.4.3.jar" = "d2b12961d44f92860fb1ab501f9c69b7a2975236"
  "lwjgl-freetype-3.4.3-natives-windows.jar" = "0c01f319d5eeebaa143feb143cc746687c88075a"
}
foreach ($f in $files.Keys) {
  $tmp = Join-Path $env:TEMP $f
  curl.exe -fL --connect-timeout 20 --max-time 120 -o $tmp "https://libraries.minecraft.net/org/lwjgl/lwjgl-freetype/3.4.3/$f"
  if ($LASTEXITCODE -ne 0) { throw "Download failed: $f" }
  if ((Get-FileHash $tmp -Algorithm SHA1).Hash.ToLower() -ne $files[$f]) { throw "SHA1 mismatch: $f" }
  Copy-Item $tmp (Join-Path $dst $f) -Force
  Write-Host "OK: $f"
}
```

Reopen Horizon and retry preparation. Do not use ARM64 natives on x64. If a newer version expects different hashes, stop and consult its manifest.

## Other problems
For missing game resources, start Minecraft 26.3 once and select the correct installation folder. For DXGI/DirectX initialization errors, see the upstream FAQ and update Windows or the GPU driver as applicable. Back up %APPDATA%\horizon-launcher before changes. No new Windows binary has been built or published by this branch.

## Build from source
Upstream uses Visual Studio Build Tools with Desktop development with C++ and build.ps1. See the [original build instructions](https://github.com/gerdaroot/Horizon-Offline-Launcher#building-from-source).

## Credits and license
Unofficial compatibility fork of [gerdaroot/Horizon-Offline-Launcher](https://github.com/gerdaroot/Horizon-Offline-Launcher), based on [Horizon](https://github.com/horizon-rust/horizon) by Ludovic Marie and contributors. MIT: [LICENSE](LICENSE); [third-party notices](THIRD_PARTY_NOTICES.md). Not affiliated with Mojang or Microsoft. Use your own legitimately obtained Minecraft Java Edition 26.3 installation; no Minecraft assets or JARs are distributed here. [Original documentation](https://playhorizon.dev/docs).
