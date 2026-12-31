// Состояние приложения: курс, данные прогресса, всплывающие награды, маршрут.
import { useEffect, useState, useRef, useCallback } from 'preact/hooks';
import { indexCourse, normalizeData, maintainStreak, checkAchievements, isRewardEmpty, addStudyTime } from './domain.js';
import { runSync } from './sync.js';

export const app = {
  course: null,
  D: null,
  ready: false,
  error: null,
  toasts: [],
  info: null,
  python: null,
  update: null,
  sync: { configured: false, signedIn: false, email: '', busy: false, lastAt: 0, error: '' },
};
const subs = new Set();
let saveTimer = null;
let toastId = 0;

function notify() {
  for (const f of [...subs]) f();
}

export function useApp() {
  const [, set] = useState(0);
  useEffect(() => {
    const f = () => set((x) => x + 1);
    subs.add(f);
    return () => subs.delete(f);
  }, []);
  return app;
}

export async function boot() {
  try {
    const [raw, data, info] = await Promise.all([window.pa.loadCourse(), window.pa.loadData(), window.pa.appInfo()]);
    app.course = indexCourse(raw);
    app.D = normalizeData(data);
    app.info = info;
    const frozen = maintainStreak(app.D);
    if (frozen) toast({ text: `Заморозка сохранила серию: ${frozen === 1 ? 'пропущенный день закрыт' : `закрыто дней: ${frozen}`}`, emoji: 'snowflake' });
    applyTheme(app.D.settings.theme);
    app.ready = true;
    save();
    startSync();
    window.pa.checkUpdate().then((u) => {
      app.update = u;
      notify();
    });
    window.pa.pythonInfo().then((p) => {
      app.python = p;
      notify();
    });
  } catch (e) {
    app.error = String(e && e.stack ? e.stack : e);
  }
  notify();
}

function saveLocal() {
  clearTimeout(saveTimer);
  saveTimer = setTimeout(() => window.pa.saveData(app.D), 300);
  unsynced = true;
}

export function save() {
  saveLocal();
  if (app.sync.signedIn) syncTimer ||= setTimeout(syncNow, SYNC_AFTER_CHANGE);
}

// ------------------------------------------------------------------ синхронизация через Google Диск

const SYNC_AFTER_CHANGE = 20000; // через сколько после изменения отправлять его
const SYNC_ON_FOCUS = 60000; // при возвращении в окно, не чаще раза в минуту
let syncTimer = null;
let syncRun = null;
let unsynced = false;

function setSync(patch) {
  app.sync = { ...app.sync, ...patch };
  notify();
}

function unwrap(r) {
  if (r.error) throw Object.assign(new Error(r.error), { code: r.code });
  return r.value;
}

const host = {
  pull: async () => unwrap(await window.pa.sync.pull()),
  push: async (text, files) => unwrap(await window.pa.sync.push(text, files)),
  loadBase: async (rev) => unwrap(await window.pa.sync.loadBase(rev)),
  saveBase: async (rev, doc) => unwrap(await window.pa.sync.saveBase(rev, doc)),
};

function stopTimer() {
  clearTimeout(syncTimer);
  syncTimer = null;
}

/** Синхронизирует прогресс. Если синхронизация уже идёт, ждёт её же. */
export function syncNow() {
  if (!app.sync.signedIn) return Promise.resolve(false);
  if (syncRun) return syncRun;
  stopTimer();
  unsynced = false;
  setSync({ busy: true });
  syncRun = (async () => {
    try {
      await runSync(host, () => app.D, async () => {
        // Заморозки и достижения пересчитываем: на другом устройстве могли закрыться пропуски.
        maintainStreak(app.D);
        checkAchievements(app.course, app.D);
        clearTimeout(saveTimer);
        await window.pa.saveDataNow(app.D);
      });
      setSync({ busy: false, error: '', lastAt: Date.now() });
      return true;
    } catch (e) {
      unsynced = true;
      setSync({ busy: false, error: e.message, needLogin: e.code === 'login' });
      return false;
    } finally {
      syncRun = null;
    }
  })();
  return syncRun;
}

export async function syncSignIn() {
  setSync({ login: true, error: '' });
  try {
    const status = unwrap(await window.pa.sync.signIn());
    setSync({ ...status, login: false, needLogin: false });
    if (await syncNow()) toast({ text: 'Прогресс синхронизирован', emoji: 'check' });
  } catch (e) {
    setSync({ login: false, error: e.code === 'cancelled' ? '' : e.message });
  }
}

export async function syncSignOut() {
  if (syncRun) await syncRun;
  stopTimer();
  setSync({ ...(await window.pa.sync.signOut()), error: '', needLogin: false, lastAt: 0 });
}

async function startSync() {
  setSync(await window.pa.sync.status());
  window.addEventListener('focus', () => {
    if (Date.now() - app.sync.lastAt > SYNC_ON_FOCUS) syncNow();
  });
  window.addEventListener('blur', () => unsynced && syncNow());
  window.pa.sync.onBeforeClose(async () => {
    // Окно закрывается: отправляем то, что ещё не ушло на Диск.
    if (syncRun) await syncRun;
    if (unsynced) await syncNow();
    window.pa.sync.closed();
  });
  syncNow();
}

/** Изменяет данные прогресса; если функция вернула награду — показывает её. */
export function mutate(fn) {
  const r = fn(app.D);
  save();
  if (r && typeof r === 'object' && ('xp' in r || 'achievements' in r) && !isRewardEmpty(r)) showReward(r);
  notify();
  return r;
}

export function showReward(r) {
  if (r.lessonCompleted) toast({ text: 'Урок пройден!', emoji: 'party' });
  if (r.dailyTaskDone) toast({ text: 'Задание дня выполнено', emoji: 'star' });
  if (r.xp) toast({ text: `+${r.xp} XP`, emoji: 'sparkles' });
  if (r.milestone) toast({ text: `Серия: ${r.milestone} ${r.milestone === 1 ? 'день' : 'дней'} подряд!`, emoji: 'fire' });
  for (const a of r.achievements || []) toast({ text: `Достижение: ${a.title}`, emoji: a.emoji });
}

export function toast(t) {
  const id = ++toastId;
  app.toasts = [...app.toasts, { id, ...t }];
  notify();
  setTimeout(() => {
    app.toasts = app.toasts.filter((x) => x.id !== id);
    notify();
  }, t.ms || 3500);
}

export function applyTheme(theme) {
  const t = ['light', 'dark'].includes(theme) ? theme : 'system';
  window.pa.setTheme(t).then((dark) => {
    document.documentElement.dataset.theme = dark ? 'dark' : 'light';
    notify();
  });
}

// ------------------------------------------------------------------ маршрут (#/путь/параметры)

export function useRoute() {
  const [hash, setHash] = useState(location.hash || '#/home');
  useEffect(() => {
    const f = () => setHash(location.hash || '#/home');
    window.addEventListener('hashchange', f);
    return () => window.removeEventListener('hashchange', f);
  }, []);
  const [path, query = ''] = hash.slice(1).split('?');
  const parts = path.split('/').filter(Boolean).map(decodeURIComponent);
  return { name: parts[0] || 'home', params: parts.slice(1), query: new URLSearchParams(query) };
}

export const go = (path) => {
  location.hash = path;
};
export const back = () => history.back();

// ------------------------------------------------------------------ учёт времени занятий

/** Считает минуты, когда окно активно и человек что-то делал в последние 2 минуты. */
export function startStudyTimer() {
  let lastInput = Date.now();
  const mark = () => (lastInput = Date.now());
  for (const ev of ['keydown', 'mousedown', 'wheel', 'mousemove']) window.addEventListener(ev, mark, { passive: true });
  setInterval(() => {
    if (!app.ready || !document.hasFocus() || Date.now() - lastInput > 120000) return;
    addStudyTime(app.D, 30);
    saveLocal(); // минуты уйдут со следующей синхронизацией, отдельно ради них её не запускаем
    notify();
  }, 30000);
}

// ------------------------------------------------------------------ запуск Python

/**
 * Хук запуска кода. Вывод приходит по мере работы программы; когда программа
 * вызывает input(), в консоли появляется поле ввода.
 */
export function usePython() {
  const [state, setState] = useState({ running: false, mode: null, chunks: [], waiting: null, result: null, checkResult: null });
  const idRef = useRef(null);
  const alive = useRef(true);
  useEffect(
    () => () => {
      alive.current = false;
      if (idRef.current) window.pa.stopPython(idRef.current);
    },
    [],
  );
  const upd = (fn) => alive.current && setState(fn);

  const run = useCallback(async (code, stdin = '', timeout = 10) => {
    if (idRef.current) window.pa.stopPython(idRef.current);
    upd(() => ({ running: true, mode: 'run', chunks: [], waiting: null, result: null, checkResult: null }));
    const started = Date.now();
    return new Promise((resolve) => {
      window.pa
        .startPython({ mode: 'run', code, stdin, timeout }, (ev) => {
          if (ev.t === 'out') upd((s) => ({ ...s, chunks: [...s.chunks, { k: 'out', s: ev.s }] }));
          else if (ev.t === 'input') upd((s) => ({ ...s, waiting: { prompt: ev.prompt } }));
          else if (ev.t === 'result') {
            idRef.current = null;
            const data = ev.data || { stdout: '', error: null };
            if (!data.durationMs) data.durationMs = Date.now() - started;
            upd((s) => ({ ...s, running: false, waiting: null, result: data }));
            resolve(data);
          }
        })
        .then((id) => (idRef.current = id));
    });
  }, []);

  const check = useCallback(async (code, tests, timeout = 3) => {
    if (idRef.current) window.pa.stopPython(idRef.current);
    upd((s) => ({ ...s, running: true, mode: 'check', waiting: null, checkResult: null }));
    return new Promise((resolve) => {
      window.pa
        .startPython({ mode: 'check', code, tests, timeout }, (ev) => {
          if (ev.t === 'result') {
            idRef.current = null;
            upd((s) => ({ ...s, running: false, checkResult: ev.data }));
            resolve(ev.data);
          }
        })
        .then((id) => (idRef.current = id));
    });
  }, []);

  const sendInput = useCallback((line) => {
    if (!idRef.current) return;
    window.pa.sendInput(idRef.current, line);
    upd((s) => ({ ...s, waiting: null, chunks: s.chunks }));
  }, []);

  const stop = useCallback(() => {
    if (idRef.current) window.pa.stopPython(idRef.current);
  }, []);

  const clear = useCallback(() => upd((s) => ({ ...s, chunks: [], result: null, checkResult: null })), []);

  return { ...state, run, check, sendInput, stop, clear };
}
