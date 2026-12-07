// Шаг после упаковки, на всех ОС.
//
// 1. Electron Fuses — «предохранители» внутри исполняемого файла Electron. Выключаем то,
//    что приложению не нужно, но позволило бы запустить чужой код от имени Python Academy:
//    - RunAsNode: ELECTRON_RUN_AS_NODE=1 превращал бы приложение в обычный node;
//    - NODE_OPTIONS и --inspect: подгрузка скриптов и отладчик через переменные/аргументы;
//    - OnlyLoadAppFromAsar: код приложения берётся только из app.asar (не из папки app/ рядом).
//    Предохранители переключаются до подписи: подпись должна покрывать уже изменённый файл.
//
// 2. macOS: подпись ad-hoc («-») всего приложения, включая встроенный Python.
//    Без неё на Apple Silicon macOS считает приложение повреждённым: после упаковки
//    исходная подпись Electron перестаёт совпадать с содержимым бандла.
//    Платной подписи Apple у проекта нет, поэтому при первом запуске всё равно нужен
//    правый клик → «Открыть» (или xattr -cr).
const { execFileSync } = require('node:child_process');
const path = require('node:path');

// Номера предохранителей из @electron/fuses (FuseV1Options), версия схемы — '1'.
const FUSE = { RunAsNode: 0, EnableNodeOptionsEnvironmentVariable: 2, EnableNodeCliInspectArguments: 3, OnlyLoadAppFromAsar: 5 };

exports.default = async function afterPack(context) {
  await context.packager.addElectronFuses(context, {
    version: '1',
    [FUSE.RunAsNode]: false,
    [FUSE.EnableNodeOptionsEnvironmentVariable]: false,
    [FUSE.EnableNodeCliInspectArguments]: false,
    [FUSE.OnlyLoadAppFromAsar]: true,
  });

  if (context.electronPlatformName !== 'darwin') return;
  const app = path.join(context.appOutDir, `${context.packager.appInfo.productFilename}.app`);
  execFileSync('codesign', ['--force', '--deep', '--sign', '-', '--timestamp=none', app], { stdio: 'inherit' });
  execFileSync('codesign', ['--verify', '--deep', '--strict', '--verbose=2', app], { stdio: 'inherit' });
};
