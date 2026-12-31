// Объединение прогресса с разных устройств.
//
// Прогресс хранится одним документом в скрытой папке приложения на Google Диске.
// merge(base, local, remote) — трёхстороннее слияние: base — документ, на котором это
// устройство синхронизировалось в прошлый раз (null при первой синхронизации).
// Пройденное не теряется никогда: уроки, задачи, XP и достижения только складываются.
// base нужен там, где значение может меняться в обе стороны (черновики, статус конспекта,
// заморозки, минуты за день): по нему видно, какое из устройств что-то поменяло.
//
// Те же правила в Android-версии: data/cloud/ProgressDoc.kt. Общие примеры для обеих
// реализаций лежат в tools/sync-fixtures — меняйте правила сразу в двух местах.

export const DOC_FORMAT = 'python-academy-sync';
export const DOC_VERSION = 1;
const MAX_FREEZES = 2;
const DAILY_KEEP_DAYS = 60;
const DAY_SECONDS = 86400;

const COUNTERS = ['lessons', 'tasks', 'quizzes', 'dailyTasks', 'notes'];
const EVENT_COUNTER = { lesson: 'lessons', task: 'tasks', quiz: 'quizzes', daily_task: 'dailyTasks', note: 'notes' };

export function emptyDoc() {
  return {
    format: DOC_FORMAT, v: DOC_VERSION, resetAt: 0, name: '', freezes: 1,
    lessons: {}, tasks: {}, notes: {}, events: {}, quizzes: {}, achievements: {},
    reviews: {}, daily: {}, days: {}, programs: {}, deletedPrograms: {},
  };
}

/** Разбирает файл с Диска. Чужой или более новый формат не трогаем, чтобы ничего не испортить. */
export function parseDoc(text) {
  let raw;
  try {
    raw = JSON.parse(text);
  } catch {
    throw new Error('Файл прогресса на Google Диске повреждён');
  }
  if (!raw || raw.format !== DOC_FORMAT) throw new Error('Файл прогресса на Google Диске повреждён');
  if (raw.v > DOC_VERSION) throw new Error('Прогресс сохранён новой версией приложения. Обновите Python Academy на этом устройстве');
  return { ...emptyDoc(), ...raw };
}

/** JSON с отсортированными ключами: одинаковые данные дают одинаковую строку. */
export function stable(x) {
  if (Array.isArray(x)) return `[${x.map(stable).join(',')}]`;
  if (x && typeof x === 'object') return `{${Object.keys(x).sort().map((k) => `${JSON.stringify(k)}:${stable(x[k])}`).join(',')}}`;
  return JSON.stringify(x ?? null);
}
export const same = (a, b) => stable(a) === stable(b);

/** Меняло только одно устройство — берём его вариант; меняли оба — решает resolve. */
function pick3(base, local, remote, resolve) {
  if (local === undefined) return remote;
  if (remote === undefined || same(local, remote)) return local;
  if (base !== undefined && same(local, base)) return remote;
  if (base !== undefined && same(remote, base)) return local;
  return resolve(local, remote);
}

/** Сравнивает по списку чисел: у кого раньше больше — тот и выбран, при равенстве — tie. */
function prefer(a, b, rank, tie = a) {
  const ra = rank(a);
  const rb = rank(b);
  for (let i = 0; i < ra.length; i++) if (ra[i] !== rb[i]) return ra[i] > rb[i] ? a : b;
  return tie;
}

const minTime = (a, b) => (a == null ? b ?? null : b == null ? a : Math.min(a, b));

function each(l, r, fn) {
  const out = {};
  for (const k of [...new Set([...Object.keys(l), ...Object.keys(r)])].sort()) {
    const v = fn(k, l[k], r[k]);
    if (v !== undefined) out[k] = v;
  }
  return out;
}

function mergeLesson(l, r) {
  if (!l || !r) return l || r;
  return {
    levelId: l.levelId,
    theoryRead: l.theoryRead || r.theoryRead,
    completed: l.completed || r.completed,
    completedAt: minTime(l.completedAt, r.completedAt),
    bestQuizPercent: Math.max(l.bestQuizPercent, r.bestQuizPercent),
    lastOpenedAt: Math.max(l.lastOpenedAt, r.lastOpenedAt),
  };
}

function mergeTask(b, l, r) {
  if (!l || !r) return l || r;
  // Два разных черновика: важнее тот, где задача решена, затем где больше попыток, затем длиннее.
  const code = pick3(b?.lastCode, l.lastCode, r.lastCode, () =>
    prefer(l, r, (x) => [x.solved ? 1 : 0, x.attempts, x.lastCode.length]).lastCode);
  return {
    lessonId: l.lessonId,
    attempts: Math.max(l.attempts, r.attempts),
    solved: l.solved || r.solved,
    solvedAt: minTime(l.solvedAt, r.solvedAt),
    lastCode: code,
    hintsShown: Math.max(l.hintsShown, r.hintsShown),
    solutionShown: l.solutionShown || r.solutionShown,
  };
}

/** После «Сбросить прогресс» старый прогресс других устройств не возвращается. Программы остаются. */
function dropBeforeReset(doc, resetAt) {
  if (!doc || doc.resetAt >= resetAt) return doc;
  return { ...emptyDoc(), resetAt, name: doc.name, programs: doc.programs, deletedPrograms: doc.deletedPrograms };
}

function mergePrograms(b, l, r) {
  // Программа, которая была при прошлой синхронизации и исчезла, — удалена на этом устройстве.
  const removed = {};
  for (const [k, p] of Object.entries(b?.programs || {})) if (!l.programs[k]) removed[k] = p.updatedAt;
  const later = (_k, x, y) => Math.max(x ?? 0, y ?? 0);
  const deleted = each(each(l.deletedPrograms, r.deletedPrograms, later), removed, later);
  const copies = {};
  const programs = each(l.programs, r.programs, (k, x, y) =>
    pick3(b?.programs[k], x, y, () => {
      const win = prefer(x, y, (p) => [p.updatedAt]);
      const lose = win === x ? y : x;
      // Программу изменили на двух устройствах: проигравший вариант сохраняем копией.
      if (b?.programs[k] && lose.code !== win.code) copies[String(Number(k) + 1)] = { ...lose, title: `${lose.title} (другое устройство)` };
      return win;
    }));
  for (const [k, p] of Object.entries(copies)) if (!programs[k]) programs[k] = p;
  // Изменённая после удаления программа остаётся.
  for (const k of Object.keys(programs)) if (deleted[k] !== undefined && programs[k].updatedAt <= deleted[k]) delete programs[k];
  return { programs, deletedPrograms: deleted };
}

function mergeDays(b, l, r, events) {
  const fromEvents = {};
  for (const e of Object.values(events)) {
    const d = (fromEvents[e.day] ||= { lessons: 0, tasks: 0, quizzes: 0, dailyTasks: 0, notes: 0, xp: 0 });
    if (EVENT_COUNTER[e.type]) d[EVENT_COUNTER[e.type]]++;
    d.xp += e.xp;
  }
  let refund = 0;
  const days = each({ ...fromEvents, ...l.days }, r.days, (k) => {
    const x = l.days[k] || {};
    const y = r.days[k] || {};
    const z = b?.days[k] || {};
    const f = fromEvents[k] || {};
    const out = {};
    // Не меньше, чем было на любом устройстве: активный день не должен стать пропущенным.
    for (const c of [...COUNTERS, 'xp']) out[c] = Math.max(x[c] || 0, y[c] || 0, f[c] || 0);
    const ls = x.studySeconds || 0;
    const rs = y.studySeconds || 0;
    out.studySeconds = ls === rs ? ls : Math.min(DAY_SECONDS, Math.max(0, b ? rs + ls - (z.studySeconds || 0) : Math.max(ls, rs)));
    out.frozen = b ? pick3(!!z.frozen, !!x.frozen, !!y.frozen, () => true) : !!(x.frozen || y.frozen);
    if (out.frozen && out.lessons + out.tasks + out.quizzes + out.dailyTasks > 0) {
      // Заморозку потратили на день, когда человек занимался на другом устройстве, — возвращаем.
      out.frozen = false;
      refund++;
    }
    return out;
  });
  return { days, refund };
}

export function merge(base, local, remote) {
  const resetAt = Math.max(local.resetAt, remote.resetAt);
  const b = dropBeforeReset(base, resetAt);
  const l = dropBeforeReset(local, resetAt);
  const r = dropBeforeReset(remote, resetAt);

  const events = each(l.events, r.events, (_k, x, y) => (!x || !y ? x || y : x.ts <= y.ts ? x : y));
  const { days, refund } = mergeDays(b, l, r, events);
  const freezes = l.freezes === r.freezes ? l.freezes : b ? r.freezes + l.freezes - b.freezes : Math.max(l.freezes, r.freezes);

  const daily = each(l.daily, r.daily, (k, x, y) =>
    pick3(b?.daily[k], x, y, () => prefer(x, y, (d) => [d.chosen !== null ? 1 : 0, d.taskSolved ? 1 : 0], y)));
  const lastDaily = Math.max(0, ...Object.keys(daily).map(Number));
  for (const k of Object.keys(daily)) if (Number(k) < lastDaily - DAILY_KEEP_DAYS) delete daily[k];

  return {
    format: DOC_FORMAT,
    v: DOC_VERSION,
    resetAt,
    name: pick3(b?.name, l.name, r.name, () => l.name || r.name),
    freezes: Math.max(0, Math.min(MAX_FREEZES, freezes + refund)),
    lessons: each(l.lessons, r.lessons, (_k, x, y) => mergeLesson(x, y)),
    tasks: each(l.tasks, r.tasks, (k, x, y) => mergeTask(b?.tasks[k], x, y)),
    notes: each(l.notes, r.notes, (k, x, y) =>
      pick3(b?.notes[k], x, y, () => prefer(x, y, (n) => [n.status, n.rewrittenAt ?? 0, n.startedAt ?? 0]))),
    events,
    quizzes: each(l.quizzes, r.quizzes, (_k, x, y) => x || y),
    achievements: each(l.achievements, r.achievements, (_k, x, y) => minTime(x, y)),
    reviews: each(l.reviews, r.reviews, (k, x, y) =>
      pick3(b?.reviews[k], x, y, () => prefer(x, y, (i) => [i.lastReviewedDay ?? -1, i.createdAt, i.done ? 0 : 1, -i.stage, -i.dueDay]))),
    daily,
    days,
    ...mergePrograms(b, l, r),
  };
}

// ------------------------------------------------------------------ данные приложения <-> документ

const map = (obj, fn) => Object.fromEntries(Object.entries(obj).map(([k, v]) => [k, fn(v)]));

export function toDoc(D) {
  const quizzes = {};
  for (const q of D.quizzes)
    quizzes[`${q.lessonId}|${q.takenAt}`] = { correct: q.correct, total: q.total, answers: (q.answers || []).map((a) => String(a ?? '')) };
  const programs = {};
  for (const p of D.programs) {
    let k = p.createdAt;
    while (programs[k]) k++;
    programs[k] = { title: p.name, code: p.code, stdin: p.stdin || '', updatedAt: p.updatedAt };
  }
  return {
    ...emptyDoc(),
    resetAt: D.resetAt || 0,
    name: D.profile.name || '',
    freezes: D.freezes,
    lessons: map(D.lessons, (x) => ({
      levelId: x.levelId, theoryRead: !!x.theoryRead, completed: !!x.completed, completedAt: x.completedAt ?? null,
      bestQuizPercent: x.bestQuizPercent || 0, lastOpenedAt: x.lastOpenedAt || 0,
    })),
    tasks: map(D.tasks, (x) => ({
      lessonId: x.lessonId, attempts: x.attempts || 0, solved: !!x.solved, solvedAt: x.solvedAt ?? null,
      lastCode: x.lastCode || '', hintsShown: x.hintsShown || 0, solutionShown: !!x.solutionShown,
    })),
    notes: map(D.notes, (x) => ({ levelId: x.levelId, status: x.status || 0, startedAt: x.startedAt ?? null, rewrittenAt: x.rewrittenAt ?? null })),
    events: map(D.events, (x) => ({ type: x.type, day: x.day, ts: x.ts, xp: x.xp || 0, streak: !!x.streak })),
    quizzes,
    achievements: { ...D.achievements },
    reviews: map(D.reviews, (x) => ({
      kind: x.kind, lessonId: x.lessonId, ref: String(x.ref), stage: x.stage || 0, dueDay: x.dueDay, createdAt: x.createdAt,
      lastReviewedDay: x.lastReviewedDay ?? null, done: !!x.done,
    })),
    daily: map(D.daily, (x) => ({
      questionLessonId: x.questionLessonId, questionIndex: x.questionIndex, order: x.order, chosen: x.chosen ?? null,
      correct: x.correct ?? null, taskId: x.taskId, taskSolved: !!x.taskSolved,
    })),
    days: map(D.days, (x) => ({
      lessons: x.lessons || 0, tasks: x.tasks || 0, quizzes: x.quizzes || 0, dailyTasks: x.dailyTasks || 0, notes: x.notes || 0,
      xp: x.xp || 0, studySeconds: Math.round(x.studySeconds || 0), frozen: !!x.frozen,
    })),
    programs,
    deletedPrograms: { ...(D.deletedPrograms || {}) },
  };
}

/** Записывает документ в данные приложения. Объект D остаётся тем же — на него ссылается интерфейс. */
export function applyDoc(D, doc) {
  const put = (key, extra = () => ({})) => {
    const next = {};
    for (const [k, v] of Object.entries(doc[key])) next[k] = { ...(D[key][k] || {}), ...v, ...extra(k) };
    D[key] = next;
  };
  put('lessons');
  put('tasks');
  put('notes');
  put('events');
  put('days');
  put('reviews', (k) => ({ key: k }));
  put('daily', (k) => ({ day: Number(k) }));
  D.achievements = { ...doc.achievements };
  D.deletedPrograms = { ...doc.deletedPrograms };
  D.freezes = doc.freezes;
  D.resetAt = doc.resetAt;
  D.profile.name = doc.name;

  const known = new Map(D.quizzes.map((q) => [`${q.lessonId}|${q.takenAt}`, q]));
  let quizId = D.quizzes.reduce((m, q) => Math.max(m, q.id), 0);
  D.quizzes = Object.entries(doc.quizzes)
    .map(([k, q]) => {
      const i = k.lastIndexOf('|');
      return known.get(k) || { id: ++quizId, lessonId: k.slice(0, i), takenAt: Number(k.slice(i + 1)), ...q };
    })
    .sort((a, b) => a.takenAt - b.takenAt);

  const own = new Map(D.programs.map((p) => [String(p.createdAt), p]));
  let programId = D.programs.reduce((m, p) => Math.max(m, p.id), 0);
  D.programs = Object.entries(doc.programs).map(([k, p]) => ({
    id: own.get(k)?.id ?? ++programId, name: p.title, code: p.code, stdin: p.stdin, createdAt: Number(k), updatedAt: p.updatedAt,
  }));
  return D;
}

/**
 * Данные из резервной копии: человек восстановил их сознательно, поэтому прошлый сброс
 * прогресса и удаление программ не должны стереть их при следующей синхронизации.
 */
export function keepRestored(D, old) {
  D.resetAt = Math.max(D.resetAt || 0, old.resetAt || 0);
  const deleted = { ...(old.deletedPrograms || {}), ...(D.deletedPrograms || {}) };
  for (const p of D.programs) if (deleted[p.createdAt] !== undefined) p.updatedAt = Date.now();
  D.syncRev = null;
  return D;
}
