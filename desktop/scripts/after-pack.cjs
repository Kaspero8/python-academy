// macOS: подпись ad-hoc («-») всего приложения, включая встроенный Python.
// Без неё на Apple Silicon macOS считает приложение повреждённым: после упаковки
// исходная подпись Electron перестаёт совпадать с содержимым бандла.
// Платной подписи Apple у проекта нет, поэтому при первом запуске всё равно нужен
// правый клик → «Открыть» (или xattr -cr).
const { execFileSync } = require('node:child_process');
const path = require('node:path');

exports.default = async function afterPack(context) {
  if (context.electronPlatformName !== 'darwin') return;
  const app = path.join(context.appOutDir, `${context.packager.appInfo.productFilename}.app`);
  execFileSync('codesign', ['--force', '--deep', '--sign', '-', '--timestamp=none', app], { stdio: 'inherit' });
  execFileSync('codesign', ['--verify', '--deep', '--strict', '--verbose=2', app], { stdio: 'inherit' });
};
