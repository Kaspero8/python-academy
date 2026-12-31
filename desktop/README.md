# Python Academy для компьютера

Курс Python на русском для тех, кто никогда не писал код. Работает на Windows, macOS и Linux
(в том числе в Omarchy на Hyprland). Уроки те же, что и в приложении для телефона: 80 уроков,
523 задачи, тесты и конспекты. Приложение проверяет решения и возвращает к тем вопросам, где вы ошиблись.

Python 3.13 уже внутри, отдельно его ставить не нужно.
Код ученика выполняет тот же модуль `app/src/main/python/pa_runner.py`, что и на телефоне:
те же проверки решений, объяснения ошибок на русском, ограничение времени и песочница файлов.

## Скачать

Готовые файлы — в разделе Releases репозитория (релиз `desktop-v…`) или в артефактах
последнего запуска workflow **Desktop (Windows, macOS, Linux)** во вкладке Actions.

| Система | Файл | Как установить |
|---|---|---|
| Windows 10/11 (x64) | `PythonAcademy-…-windows-setup.exe` | Запустить установщик. Если SmartScreen пишет «Windows защитила компьютер» — «Подробнее» → «Выполнить в любом случае» (у приложения нет платной подписи). Без установки — `…-win-x64.zip`: распаковать и запустить `Python Academy.exe`. |
| macOS на Apple M1–M4 | `PythonAcademy-…-mac-arm64.dmg` | Открыть dmg и перетащить в «Программы». При первом запуске: правый клик по приложению → «Открыть» → «Открыть». Если macOS пишет, что приложение повреждено: `xattr -cr "/Applications/Python Academy.app"` в Терминале. |
| macOS на Intel | `PythonAcademy-…-mac-x64.dmg` | Так же, как выше. |
| Omarchy, Arch, Manjaro, EndeavourOS | `PythonAcademy-…-linux-x64.pacman` | `sudo pacman -U PythonAcademy-…-linux-x64.pacman`, затем запуск из меню (Super + Space → «Python Academy») или командой `python-academy`. |
| Ubuntu, Debian, Mint | `PythonAcademy-…-linux-amd64.deb` | `sudo apt install ./PythonAcademy-…-linux-amd64.deb` |
| Любой Linux | `PythonAcademy-…-linux-x86_64.AppImage` | `chmod +x PythonAcademy-*.AppImage && ./PythonAcademy-*.AppImage`. Нужен `fuse2` (на Arch: `sudo pacman -S fuse2`). |
| Любой Linux без установки | `PythonAcademy-…-linux-x64.tar.gz` | Распаковать и запустить `./python-academy`. |

### Omarchy / Hyprland (Wayland)

Приложение само работает через Wayland, когда он есть (и через XWayland/X11 — когда нет).
Ввод текста через fcitx5 включён (`--enable-wayland-ime`). Окно нормально живёт в тайлинге:
интерфейс подстраивается под узкие окна (боковое меню сворачивается в иконки).
Класс окна для правил Hyprland — `python-academy`.

Если с fcitx5 есть проблемы, приложение можно запустить без него: `PA_NO_WAYLAND_IME=1 python-academy`.

## Где хранятся данные

Прогресс, программы и настройки — в одном файле `python-academy.json`:

- Windows: `%APPDATA%\Python Academy\`
- macOS: `~/Library/Application Support/Python Academy/`
- Linux: `~/.config/Python Academy/`

В «Настройках» есть резервная копия в файл и восстановление из файла (удобно для переноса на другой компьютер).
Программы ученика могут создавать файлы только в рабочей папке `programs-sandbox` рядом с данными.

## Разработка

Нужны Node.js 22 и [uv](https://docs.astral.sh/uv/) (он скачивает переносимый CPython).

```bash
cd desktop
npm ci
npm run fetch:python   # CPython 3.13 → pyrt/current (без него используется системный python3)
npm test               # логика прогресса + весь курс через встроенный Python
npm start              # запустить приложение
npm run dist           # установщики для текущей ОС → release/
```

Устройство:

- `src/main/` — главный процесс Electron: окно, меню, хранение данных (`store.js`), запуск Python (`python.js`).
  Каждый запуск программы — отдельный процесс Python, поэтому «Стоп» и защита от зависаний надёжны.
- `python/pa_host.py` — связывает процесс Python с приложением (вывод по мере работы, `input()` из консоли).
- `src/renderer/` — интерфейс (Preact + CodeMirror 6). `domain.js` — перенос логики из `domain/*.kt`:
  серия и заморозки, XP и уровни, достижения, повторение ошибок, задание и вопрос дня.
- Курс и `pa_runner.py` не копируются в репозиторий: `scripts/prepare-content.mjs` берёт их из Android-модуля,
  так что обе версии всегда с одинаковым содержанием.
- `.github/workflows/desktop.yml` собирает всё на настоящих Windows, macOS (Apple Silicon и Intel) и Linux.
