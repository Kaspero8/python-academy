// Проверяет встроенный Python на этой ОС: весь курс (примеры и эталонные решения),
// интерактивный input(), «Стоп», защиту от зависания и песочницу файлов.
// Запуск: npm test (нужны gen/ и pyrt/current — см. README).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const require = createRequire(import.meta.url);
const { PythonEngine, findPython } = require('../src/main/python.js');
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const python = findPython(null, false);
const makeEngine = () =>
  new PythonEngine({ pythonPath: python, runnerDir: path.join(root, 'gen', 'python'), sandboxDir: fs.mkdtempSync(path.join(os.tmpdir(), 'pa-test-')) });
const engine = makeEngine();
const sandbox = engine.sandboxDir;

function exec(request, inputs = [], stopAfter = 0, eng = engine) {
  const engine = eng;
  return new Promise((resolve) => {
    const id = engine.start(request, (ev) => {
      if (ev.t === 'input') engine.sendInput(id, inputs.length ? inputs.shift() : null);
      if (ev.t === 'result') resolve(ev.data);
    });
    if (stopAfter) setTimeout(() => engine.stop(id), stopAfter);
  });
}
const norm = (s) => String(s ?? '').replace(/\r\n/g, '\n').split('\n').map((l) => l.trimEnd()).join('\n').replace(/\n+$/, '');

// Параллельно, но у каждого потока своя рабочая папка: задачи с файлами не мешают друг другу.
async function pool(items, n, fn) {
  let i = 0;
  await Promise.all([...Array(n)].map(async () => {
    const eng = makeEngine();
    while (i < items.length) await fn(items[i++], eng);
  }));
}

const index = JSON.parse(fs.readFileSync(path.join(root, 'gen', 'course', 'index.json'), 'utf8'));
const lessons = index.levels.flatMap((l) => JSON.parse(fs.readFileSync(path.join(root, 'gen', 'course', l.file), 'utf8')).lessons);

test('встроенный Python запускается и это 3.13', async () => {
  const v = await engine.probe();
  assert.ok(v, `Python не запустился: ${python}`);
  assert.match(v, /^3\.13\./);
});

test('все примеры курса выводят то, что написано в уроке', { timeout: 600000 }, async () => {
  // Примеры одного урока идут по порядку: второй может читать файл, созданный первым.
  const fails = [];
  let count = 0;
  await pool(lessons, 4, async (l, eng) => {
    for (const [i, e] of l.examples.entries()) {
      if (e.noRun) continue;
      count++;
      const id = `${l.id} пример ${i + 1}`;
      const r = await exec({ mode: 'run', code: e.code, stdin: e.stdin || '', timeout: 10, interactive: false }, [], 0, eng);
      if (r.error && !e.allowError) fails.push(`${id}: ${r.error.type} ${r.error.message}`);
      else if (norm(r.stdout) !== norm(e.output)) fails.push(`${id}: вывод не совпал`);
    }
  });
  assert.deepEqual(fails, []);
  assert.ok(count > 100);
});

test('все эталонные решения проходят проверку', { timeout: 900000 }, async () => {
  const tasks = lessons.flatMap((l) => l.tasks);
  const fails = [];
  await pool(tasks, 4, async (t, eng) => {
    const r = await exec({ mode: 'check', code: t.solution, tests: t.tests, timeout: 5 }, [], 0, eng);
    if (r.passed !== r.total) fails.push(`${t.id}: ${r.passed}/${r.total} ${r.results.find((x) => !x.passed)?.reason || ''}`);
  });
  assert.deepEqual(fails, []);
  assert.equal(tasks.length, 424);
});

test('input() спрашивает пользователя во время работы', async () => {
  const r = await exec({ mode: 'run', code: 'a = input("Имя? ")\nb = input()\nprint("Привет,", a, b)' }, ['Аня', 'Ж']);
  assert.equal(r.error, null);
  assert.equal(norm(r.stdout), 'Имя? Аня\nЖ\nПривет, Аня Ж');
});

test('кнопка «Стоп» останавливает бесконечный цикл', async () => {
  const r = await exec({ mode: 'run', code: 'while True:\n    pass' }, [], 400);
  assert.equal(r.error.type, 'StopExecution');
});

test('долгая операция внутри C-кода прерывается по времени', { timeout: 30000 }, async () => {
  const t = Date.now();
  const r = await exec({ mode: 'run', code: 'print(sum(range(10**13)))', timeout: 1 });
  assert.equal(r.error.type, 'ExecutionTimeout');
  assert.ok(Date.now() - t < 15000);
});

test('глубокая рекурсия даёт понятную ошибку, а не падение', async () => {
  const r = await exec({ mode: 'run', code: 'def f(n):\n    return f(n + 1)\nf(0)' });
  assert.equal(r.error.type, 'RecursionError');
  assert.ok(r.error.explanation.includes('рекурсия'));
});

test('файлы — только в рабочей папке, вывод через fd 1 не ломает протокол', async () => {
  const outside = path.join(os.tmpdir(), `pa-outside-${Date.now()}.txt`);
  const code = [
    'open("ok.txt", "w").write("да")',
    'print(open("ok.txt").read())',
    'import os, sys',
    'os.write(1, b"{broken json\\n")',
    'sys.__stdout__.write("garbage\\n")',
    `open(${JSON.stringify(outside)}, "w")`,
  ].join('\n');
  const r = await exec({ mode: 'run', code });
  assert.equal(norm(r.stdout), 'да');
  assert.equal(r.error.type, 'PermissionError');
  assert.ok(!fs.existsSync(outside));
  assert.ok(fs.existsSync(path.join(sandbox, 'ok.txt')));
});

test('print() из потоков попадает в вывод', async () => {
  const r = await exec({ mode: 'run', code: 'import threading\nt = threading.Thread(target=lambda: print("из потока"))\nt.start(); t.join()' });
  assert.equal(norm(r.stdout), 'из потока');
});
