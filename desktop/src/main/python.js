// Запуск кода ученика настоящим CPython 3.13 в отдельном процессе.
// Каждый запуск — новый процесс: «Стоп» и зависшие программы завершаются надёжно.
'use strict';

const { spawn } = require('node:child_process');
const fs = require('node:fs');
const path = require('node:path');
const readline = require('node:readline');

const TEXT = {
  timeout:
    'Программа выполнялась слишком долго и была остановлена. Частая причина — бесконечный цикл while, условие которого никогда не становится ложным.',
  stop: 'Выполнение остановлено кнопкой «Стоп».',
  crash:
    'Процесс Python неожиданно завершился. Возможно, программе не хватило памяти или она вызвала аварийную остановку интерпретатора.',
  noPython:
    'Не найден встроенный Python. Переустановите приложение. При запуске из исходников укажите путь к Python 3.13 в переменной PA_PYTHON.',
};

function errorObj(type, message, explanation) {
  return { type, message, line: null, traceback: `${type}: ${message}\n`, explanation };
}

class PythonEngine {
  /**
   * @param {object} o
   * @param {string} o.pythonPath путь к интерпретатору
   * @param {string} o.runnerDir папка с pa_host.py и pa_runner.py
   * @param {string} o.sandboxDir рабочая папка программ ученика
   */
  constructor(o) {
    this.pythonPath = o.pythonPath;
    this.runnerDir = o.runnerDir;
    this.sandboxDir = o.sandboxDir;
    this.runs = new Map();
    this.nextId = 1;
  }

  /** Проверяет интерпретатор: возвращает версию или null. */
  async probe() {
    return new Promise((resolve) => {
      let out = '';
      let p;
      try {
        p = spawn(this.pythonPath, ['-I', '-c', 'import sys; print(sys.version.split()[0])'], { windowsHide: true });
      } catch {
        resolve(null);
        return;
      }
      p.stdout.on('data', (d) => (out += d));
      p.on('error', () => resolve(null));
      p.on('close', (code) => resolve(code === 0 ? out.trim() : null));
    });
  }

  /**
   * Запускает задание. onEvent получает {t:'out'|'input'|'result', ...}.
   * Возвращает id запуска; итог приходит событием 'result' (ровно один раз).
   */
  start(request, onEvent) {
    const id = String(this.nextId++);
    fs.mkdirSync(this.sandboxDir, { recursive: true });
    const req = {
      ...request,
      sandbox: this.sandboxDir,
      runner: path.join(this.runnerDir, 'pa_runner.py'),
    };
    const run = { id, proc: null, done: false, waitingInput: false, activeMs: 0, lastTick: Date.now(), stdout: '', timer: null, killedBy: null };
    this.runs.set(id, run);

    const finish = (data) => {
      if (run.done) return;
      run.done = true;
      clearInterval(run.timer);
      this.runs.delete(id);
      try {
        run.proc && run.proc.kill('SIGKILL');
      } catch {
        /* процесс уже завершён */
      }
      onEvent({ t: 'result', data });
    };

    let proc;
    try {
      proc = spawn(this.pythonPath, ['-I', '-B', '-X', 'utf8', path.join(this.runnerDir, 'pa_host.py')], {
        cwd: this.sandboxDir,
        windowsHide: true,
        env: { ...process.env, PYTHONIOENCODING: 'utf-8', PYTHONUTF8: '1' },
      });
    } catch (e) {
      setImmediate(() => finish(this._failure(request, errorObj('RuntimeError', String(e), TEXT.noPython))));
      return id;
    }
    run.proc = proc;
    proc.on('error', () => finish(this._failure(request, errorObj('RuntimeError', 'Python не запустился', TEXT.noPython))));

    const rl = readline.createInterface({ input: proc.stdout, crlfDelay: Infinity });
    rl.on('line', (line) => {
      let msg;
      try {
        msg = JSON.parse(line);
      } catch {
        return;
      }
      if (msg.t === 'out') {
        run.stdout += msg.s;
        onEvent({ t: 'out', s: msg.s });
      } else if (msg.t === 'input') {
        run.waitingInput = true;
        onEvent({ t: 'input', prompt: msg.prompt });
      } else if (msg.t === 'result') {
        finish(msg.data);
      }
    });
    let stderr = '';
    proc.stderr.on('data', (d) => {
      if (stderr.length < 8000) stderr += d;
    });
    proc.on('close', () => {
      // Даём readline дочитать последнюю строку.
      setTimeout(() => {
        if (run.done) return;
        if (run.killedBy === 'stop') finish(this._failure(request, errorObj('StopExecution', 'Остановлено пользователем', TEXT.stop), run.stdout));
        else if (run.killedBy === 'timeout') finish(this._failure(request, errorObj('ExecutionTimeout', 'Превышено время выполнения', TEXT.timeout), run.stdout));
        else finish(this._failure(request, errorObj('RuntimeError', stderr.trim().split('\n').pop() || 'Процесс завершился', TEXT.crash), run.stdout));
      }, 50);
    });

    proc.stdin.on('error', () => {});
    proc.stdin.write(JSON.stringify(req) + '\n');

    // Сторож: settrace внутри Python останавливает обычные циклы сам, а долгие
    // операции внутри C-кода (sum(range(10**12))) завершаются принудительно.
    const limitMs = request.mode === 'check'
      ? (Number(request.timeout || 3) * Math.max(1, (request.tests || []).length) + 4) * 1000
      : (Number(request.timeout || 10) + 3) * 1000;
    run.timer = setInterval(() => {
      const now = Date.now();
      if (!run.waitingInput) run.activeMs += now - run.lastTick;
      run.lastTick = now;
      if (run.activeMs > limitMs) {
        run.killedBy = 'timeout';
        try {
          proc.kill('SIGKILL');
        } catch {
          /* уже завершён */
        }
      }
    }, 200);
    return id;
  }

  sendInput(id, line) {
    const run = this.runs.get(String(id));
    if (!run || run.done || !run.proc) return;
    run.waitingInput = false;
    run.lastTick = Date.now();
    run.proc.stdin.write(JSON.stringify({ line }) + '\n');
  }

  stop(id) {
    const run = this.runs.get(String(id));
    if (!run || run.done || !run.proc) return;
    run.killedBy = 'stop';
    try {
      run.proc.kill('SIGKILL');
    } catch {
      /* уже завершён */
    }
  }

  stopAll() {
    for (const id of [...this.runs.keys()]) this.stop(id);
  }

  _failure(request, error, stdout = '') {
    if (request.mode === 'check') {
      const tests = request.tests || [];
      return {
        passed: 0,
        total: tests.length,
        results: [{ index: 1, passed: false, stdin: '', expected: null, got: '', reason: `Ошибка ${error.type}: ${error.message}`, hidden: false, error }],
      };
    }
    if (request.mode === 'syntax') return null;
    return { stdout, error, durationMs: 0 };
  }
}

/** Где искать Python: в собранном приложении — рядом с ресурсами, при разработке — PA_PYTHON или системный. */
function findPython(resourcesPath, isPackaged) {
  const candidates = [];
  if (process.env.PA_PYTHON) candidates.push(process.env.PA_PYTHON);
  const base = isPackaged ? path.join(resourcesPath, 'python') : path.join(__dirname, '..', '..', 'pyrt', 'current');
  if (process.platform === 'win32') candidates.push(path.join(base, 'python.exe'));
  else candidates.push(path.join(base, 'bin', 'python3'), path.join(base, 'bin', 'python3.13'));
  for (const c of candidates) if (fs.existsSync(c)) return c;
  if (!isPackaged) return process.platform === 'win32' ? 'python' : 'python3';
  return candidates[process.env.PA_PYTHON ? 1 : 0];
}

module.exports = { PythonEngine, findPython };
