// Скачивает переносимый CPython 3.13 (сборки python-build-standalone через uv)
// в pyrt/current — он попадает в приложение, поэтому устанавливать Python не нужно.
// Использование: node scripts/fetch-python.mjs [версия, по умолчанию 3.13]
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const version = process.argv[2] || process.env.PA_PYTHON_VERSION || '3.13';
const work = path.join(root, 'pyrt', 'uv');
const dest = path.join(root, 'pyrt', 'current');
fs.rmSync(path.join(root, 'pyrt'), { recursive: true, force: true });
fs.mkdirSync(work, { recursive: true });

execFileSync('uv', ['python', 'install', '--install-dir', work, '--no-bin', version], { stdio: 'inherit' });
// Рядом лежит ссылка cpython-3.13-… на ту же установку — берём настоящую папку.
const dirs = fs.readdirSync(work).filter((d) => /^cpython-\d+\.\d+\.\d+/.test(d) && fs.lstatSync(path.join(work, d)).isDirectory());
if (dirs.length !== 1) throw new Error(`Ожидалась одна установка Python, найдено: ${dirs.join(', ')}`);
fs.renameSync(path.join(work, dirs[0]), dest);
fs.rmSync(work, { recursive: true, force: true });

// Тесты CPython, pip, IDLE, заголовки и man-страницы приложению не нужны.
const lib = process.platform === 'win32' ? path.join(dest, 'Lib') : path.join(dest, 'lib', fs.readdirSync(path.join(dest, 'lib')).find((d) => /^python3\.\d+$/.test(d)));
for (const p of ['test', 'idlelib', 'ensurepip', 'site-packages', path.join('tkinter', 'test')]) {
  fs.rmSync(path.join(lib, p), { recursive: true, force: true });
}
fs.mkdirSync(path.join(lib, 'site-packages'), { recursive: true });
for (const p of ['include', 'share', 'Scripts', 'Tools']) fs.rmSync(path.join(dest, p), { recursive: true, force: true });
const bin = path.join(dest, 'bin');
if (fs.existsSync(bin)) {
  for (const f of fs.readdirSync(bin)) if (/^(pip|idle|pydoc|2to3)|-config$/.test(f)) fs.rmSync(path.join(bin, f), { force: true });
}
const exe = process.platform === 'win32' ? path.join(dest, 'python.exe') : path.join(dest, 'bin', 'python3');
// Заранее компилируем стандартную библиотеку: быстрее старт, и Python ничего не пишет внутрь
// приложения (на macOS это сломало бы подпись бандла).
execFileSync(exe, ['-I', '-m', 'compileall', '-q', '-j', '0', lib], { stdio: 'inherit' });
const out = execFileSync(exe, ['-I', '-c', 'import sys, platform; print(sys.version.split()[0], platform.machine())']).toString().trim();
console.log(`Встроенный Python: ${out} → ${dest}`);
