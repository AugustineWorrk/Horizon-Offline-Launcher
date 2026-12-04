# Horizon — совместимость Windows x64
[English](README.md) · [Сборка macOS Intel](https://github.com/AugustineWorrk/Horizon-Offline-Launcher/tree/legacy-macos-x64)

Проверено на Windows 10 22H2 (19045), Intel Celeron N3060, 4 ГБ ОЗУ, лаунчере 1.4.4, Nightly 280c0ed от 15.11.2026. После устранения ошибок подтверждён успешный запуск игры. Ветка сохраняет оригинальный Windows-код, это не новая сборка движка.

## Установка
Используйте [оригинальный установщик Windows](https://github.com/gerdaroot/Horizon-Offline-Launcher/releases/latest/download/Horizon-Offline-Launcher-Setup.exe). Один раз запустите собственный Minecraft Java Edition 26.3 до главного меню. Для подготовки нужна Java 25; если автоопределение не работает, установите Java 25 x64. Откройте Horizon, выберите Nightly, подготовьте ресурсы и запустите игру.

## Download interrupted / ошибка Windows 10060
Проверьте HTTPS до github.com, api.github.com и release-assets.githubusercontent.com командой Test-NetConnection с параметром -Port 443. Успешное TCP-соединение не гарантирует скачивание файла целиком. Проверьте сам архив:
```powershell
$base = "https://github.com/gerdaroot/Horizon-Offline-Launcher/releases/download/nightly"
$zip = "$env:TEMP\horizon-windows-x64.zip"
curl.exe -fL --connect-timeout 20 --max-time 300 -o $zip "$base/horizon-windows-x64.zip"
Get-FileHash $zip -Algorithm SHA256
```

SHA-256 проверенного Nightly: 3e642655e78ce74adcd76314eb5e7461f538fcfd59a318a3a3b38190ede3c8ab. Для новых релизов сверяйте их собственные SHA256SUMS и подпись. Повторите установку в лаунчере. Точная причина первоначального тайм-аута не установлена. Не отключайте антивирус и проверку подписи. Пустая папка .partial сама по себе не доказывает ошибку файловой системы.

## Missing LWJGL / not the pinned file
Закройте Horizon. Minecraft 26.3 может содержать lwjgl-freetype 3.4.3-mojang-2.15.0 вместо обычной 3.4.3. Переименование не проходит проверку SHA-1. Команды ниже устанавливают точные основной и нативный Windows x64 JAR с проверкой контрольных сумм из протестированного Nightly. Предполагается, что linked-minecraft уже создан при попытке подготовки.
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

Откройте Horizon и повторите подготовку. Не используйте ARM64-библиотеки на x64. Если новая версия требует другие хеши, остановитесь и проверьте её манифест.

## Другие проблемы
При отсутствии ресурсов запустите Minecraft 26.3 и укажите правильную папку установки. При ошибках DXGI/DirectX см. FAQ оригинального проекта; обновите Windows или драйвер GPU при необходимости. Перед изменениями сохраните копию %APPDATA%\horizon-launcher. Новый Windows-бинарник в этой ветке не собирался и не публиковался.

## Сборка из исходников
Оригинальный проект использует Visual Studio Build Tools с компонентом разработки классических приложений C++ и build.ps1. [Инструкция оригинального проекта](https://github.com/gerdaroot/Horizon-Offline-Launcher#building-from-source).

## Авторы и лицензия
Неофициальный форк совместимости [gerdaroot/Horizon-Offline-Launcher](https://github.com/gerdaroot/Horizon-Offline-Launcher), основанного на [Horizon](https://github.com/horizon-rust/horizon) от Ludovic Marie и участников проекта. MIT: [LICENSE](LICENSE), [сторонние лицензии](THIRD_PARTY_NOTICES.md). Не связан с Mojang или Microsoft. Требуется собственная легально полученная установка Minecraft Java Edition 26.3; файлы игры не распространяются. [Документация Horizon](https://playhorizon.dev/docs).
