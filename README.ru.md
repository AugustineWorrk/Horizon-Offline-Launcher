# Horizon Legacy — macOS Intel x64
[English](README.md) · [Windows](https://github.com/AugustineWorrk/Horizon-Offline-Launcher/tree/legacy-windows-x64)

Экспериментальная сборка для старых Intel Mac. Проверена на macOS 11.7.10 Big Sur, Core i5-4278U, Intel Iris Graphics, 8 ГБ ОЗУ: мир успешно запустился. Совместимость с другими устройствами и производительность не гарантированы.

## Установка и запуск
Один раз запустите собственный Minecraft 26.3, установите Java 25 x64. Скачайте тестовый артефакт [успешной сборки №3](https://github.com/AugustineWorrk/Horizon-Offline-Launcher/actions/runs/47224906970) (нужен вход в GitHub; срок хранения ограничен). Распакуйте оба ZIP в папку, например Downloads/Horizon-V3. Проверьте контрольные суммы и тестовую подпись; тестовый ключ не является производственным доверенным ключом. Если артефакт истёк, запустите [workflow](.github/workflows/legacy-macos.yml) вручную.
```bash
cd "$HOME/Downloads/Horizon-V3/Horizon-Legacy-macOS-x64"
chmod +x Launch.command
./Launch.command
```

Выберите **legacy-macos-x64**, а не оригинальный Nightly. Подготовьте ресурсы и запустите игру. Данные хранятся в папке data внутри сборки; сохраните резервную копию перед обновлением.

## Решение проблем
- Java 8 или сбой автоматической загрузки Java: установите Java 25 x64, задайте JAVA_HOME на фактическую папку Contents/Home, добавьте её bin в PATH и проверьте java -version.
- Gatekeeper: сначала проверьте происхождение архива, затем разрешите запуск доверенного приложения в настройках безопасности macOS. Не отключайте защиту глобально.
- Ошибка Metal / Flatten section draws / повреждённая геометрия: Launch.command задаёт HORIZON_LEGACY_GPU=1, отключая multi-draw, flat draws, GPU culling и GPU-анимацию спрайтов. Для диагностики можно дополнительно задать HORIZON_FLAT_DRAWS=0 и HORIZON_GPU_CULL=0. HORIZON_PACKED_QUADS=0 также проверялся, но его необходимость не установлена.
- Missing или SHA-1 mismatch для lwjgl-freetype 3.4.3: файл с суффиксом Mojang отличается. Закройте Horizon, скачайте точные библиотеки Intel Mac и проверьте SHA-1. Команды предполагают стандартную папку библиотек Minecraft, связанную с Horizon.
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

- No space left on device: освободите диск перед подготовкой, не удаляя миры и оригинальные файлы игры.

## Сборка
Запустите legacy-macos workflow в этой ветке. Цель — x86_64, macOS 11; собираются launcher/client/prepare/ctl и тестовый архив. [Проверенная сборка](https://github.com/AugustineWorrk/Horizon-Offline-Launcher/actions/runs/47224906970) использовала коммит 6f18761. Это не production-релиз.

## Авторы и лицензия
Неофициальный форк совместимости [gerdaroot/Horizon-Offline-Launcher](https://github.com/gerdaroot/Horizon-Offline-Launcher), основанного на [Horizon](https://github.com/horizon-rust/horizon) от Ludovic Marie и участников проекта. MIT: [LICENSE](LICENSE), [сторонние лицензии](THIRD_PARTY_NOTICES.md). Не связан с Mojang или Microsoft. Требуется собственная легально полученная установка Minecraft Java Edition 26.3; файлы игры не распространяются. [Документация Horizon](https://playhorizon.dev/docs).
