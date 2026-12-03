// Логика прогресса — перенос domain/*.kt из Android-версии (серия, XP, достижения,
// повторение ошибок, задание дня). Все функции работают с объектом данных D,
// который хранится в одном JSON-файле.

export const Xp = {
  LESSON: 50,
  QUIZ_PASSED: 30,
  QUIZ_PERFECT: 20,
  NOTE_REWRITTEN: 15,
  DAILY_QUESTION: 5,
  REVIEW: 5,
  DAILY_TASK: 25,
  PASS_PERCENT: 60,
  task: (d) => ({ easy: 10, medium: 20, hard: 30 })[d] || 10,
  streakMilestone: (days) => (days >= 365 ? 500 : days >= 100 ? 200 : days >= 30 ? 100 : days >= 7 ? 40 : days >= 3 ? 15 : 0),
};

export const MILESTONES = [1, 3, 7, 14, 30, 60, 100, 365];
export const INITIAL_FREEZES = 1;
export const MAX_FREEZES = 2;
export const SOLUTION_AFTER = 3;
const INTERVALS = [1, 3, 7];

// ------------------------------------------------------------------ дата

/** Номер дня по местному времени (дни с 1970-01-01). */
export function dayOf(ms = Date.now()) {
  const d = new Date(ms);
  return Math.floor(Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()) / 86400000);
}
export const today = () => dayOf(Date.now());
export function dateOfDay(day) {
  const d = new Date(day * 86400000);
  return new Date(d.getUTCFullYear(), d.getUTCMonth(), d.getUTCDate());
}

export function plural(n, one, few, many) {
  const m10 = n % 10;
  const m100 = n % 100;
  if (m10 === 1 && m100 !== 11) return one;
  if (m10 >= 2 && m10 <= 4 && (m100 < 12 || m100 > 14)) return few;
  return many;
}
export const daysWord = (n) => plural(n, 'день', 'дня', 'дней');

// ------------------------------------------------------------------ данные

export function emptyData() {
  return {
    v: 1,
    profile: { name: '', goalMin: 20, onboarded: false, createdAt: Date.now() },
    settings: { theme: 'system', fontSize: 15 },
    lessons: {},
    tasks: {},
    notes: {},
    days: {},
    events: {},
    quizzes: [],
    achievements: {},
    reviews: {},
    daily: {},
    programs: [],
    freezes: INITIAL_FREEZES,
  };
}

export function normalizeData(raw) {
  const base = emptyData();
  if (!raw || typeof raw !== 'object') return base;
  const out = { ...base, ...raw };
  out.profile = { ...base.profile, ...(raw.profile || {}) };
  out.settings = { ...base.settings, ...(raw.settings || {}) };
  for (const k of ['lessons', 'tasks', 'notes', 'days', 'events', 'achievements', 'reviews', 'daily']) {
    if (!out[k] || typeof out[k] !== 'object' || Array.isArray(out[k])) out[k] = {};
  }
  if (!Array.isArray(out.quizzes)) out.quizzes = [];
  if (!Array.isArray(out.programs)) out.programs = [];
  if (typeof out.freezes !== 'number') out.freezes = INITIAL_FREEZES;
  return out;
}

const dayStats = (D, day) =>
  (D.days[day] ||= { lessons: 0, tasks: 0, quizzes: 0, notes: 0, dailyTasks: 0, xp: 0, studySeconds: 0, frozen: false });
export const isActive = (s) => !!s && s.lessons + s.tasks + s.quizzes + s.dailyTasks > 0;

// ------------------------------------------------------------------ курс

export function indexCourse(raw) {
  const levels = raw.levels.map((lv) => ({
    ...lv,
    lessons: lv.lessons.map((l) => ({ ...l, levelId: lv.id })),
  }));
  const lessons = levels.flatMap((lv) => lv.lessons);
  const lessonById = new Map(lessons.map((l) => [l.id, l]));
  const taskById = new Map();
  const lessonOfTask = new Map();
  for (const l of lessons)
    for (const t of l.tasks) {
      taskById.set(t.id, t);
      lessonOfTask.set(t.id, l);
    }
  return {
    version: raw.version,
    levels,
    lessons,
    lessonById,
    taskById,
    lessonOfTask,
    totalTasks: taskById.size,
    indexOf: (id) => lessons.findIndex((l) => l.id === id),
  };
}

// ------------------------------------------------------------------ серия

export function computeStreak(activeDays, frozenDays, t) {
  const active = new Set([...activeDays].filter((d) => d <= t));
  const covered = new Set([...active, ...[...frozenDays].filter((d) => d <= t)]);
  const todayDone = active.has(t);
  const end = covered.has(t) ? t : covered.has(t - 1) ? t - 1 : null;
  let current = 0;
  let chainStart = null;
  if (end !== null) {
    let d = end;
    while (covered.has(d)) {
      if (active.has(d)) current++;
      chainStart = d;
      d--;
    }
  }
  let longest = 0;
  let run = 0;
  let prev = null;
  for (const d of [...covered].sort((a, b) => a - b)) {
    run = prev !== null && d === prev + 1 ? run : 0;
    if (active.has(d)) run++;
    longest = Math.max(longest, run);
    prev = d;
  }
  const first = active.size ? Math.min(...active) : null;
  let missed = 0;
  if (first !== null) for (let d = first; d < t; d++) if (!covered.has(d)) missed++;
  const status = active.size === 0 ? 'none' : todayDone ? 'done' : current > 0 ? 'risk' : 'broken';
  return { current, longest: Math.max(longest, current), totalActiveDays: active.size, missed, todayDone, status, chainStart };
}

export function daysToFreeze(activeDays, frozenDays, t, available) {
  const covered = [...activeDays, ...frozenDays].filter((d) => d < t);
  if (!covered.length) return [];
  const last = Math.max(...covered);
  if (last >= t - 1) return [];
  const gap = [];
  for (let d = last + 1; d < t; d++) gap.push(d);
  return gap.length <= available ? gap : [];
}

export const nextMilestone = (current) => MILESTONES.find((m) => m > current) ?? null;

// ------------------------------------------------------------------ уровни XP и достижения

const threshold = (level) => 50 * level * (level - 1);
const TITLES = [
  [1, 'Новичок'], [3, 'Ученик'], [5, 'Стажёр'], [8, 'Junior-разработчик'],
  [12, 'Разработчик'], [16, 'Middle-разработчик'], [20, 'Senior-питонист'], [30, 'Мастер Python'],
];
export function xpLevel(total) {
  let level = 1;
  while (threshold(level + 1) <= total) level++;
  const base = threshold(level);
  const title = TITLES.filter(([l]) => level >= l).pop()[1];
  const forNext = threshold(level + 1) - base;
  return { level, title, inLevel: total - base, forNext, total, progress: forNext > 0 ? (total - base) / forNext : 1 };
}

export const ACHIEVEMENTS = [
  ['first_lesson', 'Первый урок', 'Пройдите первый урок', 'grad'],
  ['first_task', 'Первая задача', 'Решите первую задачу', 'check'],
  ['streak_3', '3 дня подряд', 'Занимайтесь 3 дня подряд', 'fire'],
  ['streak_7', 'Неделя без пропусков', 'Серия 7 дней', 'fire'],
  ['streak_14', 'Две недели', 'Серия 14 дней', 'fire'],
  ['streak_30', 'Месяц практики', 'Серия 30 дней', 'medal'],
  ['streak_100', 'Сто дней', 'Серия 100 дней', 'trophy'],
  ['streak_365', 'Целый год', 'Серия 365 дней', 'crown'],
  ['tasks_100', '100 задач', 'Решите 100 задач', 'hundred'],
  ['lessons_50', '50 уроков', 'Пройдите 50 уроков', 'books'],
  ['first_project', 'Первый проект', 'Завершите первый проект из уровня «Реальные проекты»', 'rocket'],
  ['quiz_perfect', 'Без единой ошибки', 'Пройдите тест на 100%', 'target'],
  ['notes_10', 'Аккуратный конспект', 'Перепишите 10 конспектов в тетрадь', 'memo'],
  ['first_program', 'Своя программа', 'Сохраните свою программу в редакторе', 'floppy'],
  ['xp_1000', 'Тысяча XP', 'Наберите 1000 XP', 'star'],
].map(([id, title, description, emoji]) => ({ id, title, description, emoji }));

function earnedAchievements(s) {
  const out = new Set();
  if (s.lessonsCompleted >= 1) out.add('first_lesson');
  if (s.tasksSolved >= 1) out.add('first_task');
  for (const n of [3, 7, 14, 30, 100, 365]) if (s.longestStreak >= n) out.add(`streak_${n}`);
  if (s.tasksSolved >= 100) out.add('tasks_100');
  if (s.lessonsCompleted >= 50) out.add('lessons_50');
  if (s.projectLessonsCompleted >= 1) out.add('first_project');
  if (s.perfectQuizzes >= 1) out.add('quiz_perfect');
  if (s.notesRewritten >= 10) out.add('notes_10');
  if (s.savedPrograms >= 1) out.add('first_program');
  if (s.totalXp >= 1000) out.add('xp_1000');
  return out;
}

/** Сравнение текстового ответа: без лишних пробелов по краям строк, кавычки вокруг ответа не важны. */
export function answersMatch(given, expected) {
  const norm = (s) =>
    String(s || '').replace(/\r\n/g, '\n').trim().split('\n').map((l) => l.trim().replace(/\s+/g, ' ')).join('\n');
  const a = norm(given);
  const b = norm(expected);
  if (a === b) return true;
  const unq = (s) => (s.length >= 2 && (s[0] === "'" || s[0] === '"') && s[s.length - 1] === s[0] ? s.slice(1, -1) : s);
  return unq(a) === unq(b);
}

// ------------------------------------------------------------------ сводка

export function summary(course, D, t = today()) {
  const lessonsCompleted = course.lessons.filter((l) => D.lessons[l.id]?.completed).length;
  const tasksSolved = Object.values(D.tasks).filter((x) => x.solved).length;
  const notesRewritten = Object.values(D.notes).filter((n) => n.status === 2).length;
  const totalXp = Object.values(D.events).reduce((a, e) => a + (e.xp || 0), 0);
  const activeDays = Object.entries(D.days).filter(([, s]) => isActive(s)).map(([d]) => Number(d));
  const frozenDays = Object.entries(D.days).filter(([, s]) => s.frozen).map(([d]) => Number(d));
  const streak = computeStreak(activeDays, frozenDays, t);
  const l = course.lessons.length ? lessonsCompleted / course.lessons.length : 0;
  const tk = course.totalTasks ? tasksSolved / course.totalTasks : 0;
  const currentLesson = course.lessons.find((x) => !D.lessons[x.id]?.completed) || course.lessons[course.lessons.length - 1];
  const todayStats = D.days[t] || { lessons: 0, tasks: 0, quizzes: 0, notes: 0, dailyTasks: 0, xp: 0, studySeconds: 0 };
  return {
    lessonsCompleted,
    tasksSolved,
    notesRewritten,
    quizzesPassed: Object.values(D.lessons).filter((x) => (x.bestQuizPercent || 0) >= Xp.PASS_PERCENT).length,
    totalXp,
    totalSeconds: Object.values(D.days).reduce((a, s) => a + (s.studySeconds || 0), 0),
    streak,
    xp: xpLevel(totalXp),
    percent: Math.max(0, Math.min(100, Math.floor((l * 0.6 + tk * 0.4) * 100))),
    currentLesson,
    allDone: lessonsCompleted === course.lessons.length,
    todayStats,
    today: t,
    freezes: D.freezes,
    levelProgress: (levelId) => {
      const ls = course.levels.find((x) => x.id === levelId)?.lessons || [];
      return [ls.filter((x) => D.lessons[x.id]?.completed).length, ls.length];
    },
  };
}

// ------------------------------------------------------------------ события и награды

function event(D, key, type, xp, streak, stats) {
  if (D.events[key]) return null;
  const now = Date.now();
  const day = dayOf(now);
  D.events[key] = { type, day, ts: now, xp, streak };
  const s = dayStats(D, day);
  if (stats) stats(s);
  s.xp = (s.xp || 0) + xp;
  return { xp };
}

const add = (a, b) =>
  !b
    ? a
    : {
        xp: (a.xp || 0) + (b.xp || 0),
        achievements: [...(a.achievements || []), ...(b.achievements || [])],
        milestone: b.milestone ?? a.milestone ?? null,
        lessonCompleted: !!(a.lessonCompleted || b.lessonCompleted),
        dailyTaskDone: !!(a.dailyTaskDone || b.dailyTaskDone),
      };
const EMPTY = { xp: 0, achievements: [], milestone: null, lessonCompleted: false, dailyTaskDone: false };

function finish(course, D, base) {
  let reward = { ...EMPTY, ...base };
  const s = summary(course, D);
  const streak = s.streak;
  for (const m of MILESTONES) {
    if (streak.current >= m && isActive(s.todayStats)) {
      const r = event(D, `streak_milestone:${m}`, 'streak', Xp.streakMilestone(m), false);
      if (r) reward = add(reward, { ...r, milestone: m });
    }
  }
  if (streak.current > 0 && streak.current % 7 === 0 && streak.chainStart !== null) {
    const key = `freeze_earned:${streak.chainStart}:${streak.current}`;
    if (!D.events[key]) {
      event(D, key, 'freeze', 0, false);
      D.freezes = Math.min(MAX_FREEZES, (D.freezes || 0) + 1);
    }
  }
  reward = add(reward, checkAchievements(course, D));
  return reward;
}

export function checkAchievements(course, D) {
  const s = summary(course, D);
  const stats = {
    lessonsCompleted: s.lessonsCompleted,
    tasksSolved: s.tasksSolved,
    longestStreak: s.streak.longest,
    perfectQuizzes: Object.values(D.lessons).filter((x) => x.bestQuizPercent === 100).length,
    notesRewritten: s.notesRewritten,
    savedPrograms: D.programs.length,
    projectLessonsCompleted: course.lessons.filter((l) => l.isProject && D.lessons[l.id]?.completed).length,
    totalXp: s.totalXp,
  };
  const unlocked = [];
  for (const id of earnedAchievements(stats)) {
    if (!D.achievements[id]) {
      D.achievements[id] = Date.now();
      unlocked.push(ACHIEVEMENTS.find((a) => a.id === id));
    }
  }
  return { achievements: unlocked };
}

export const isRewardEmpty = (r) => !r || (!r.xp && !r.achievements?.length && !r.milestone && !r.lessonCompleted && !r.dailyTaskDone);

// ------------------------------------------------------------------ действия

const lessonState = (D, lesson) => (D.lessons[lesson.id] ||= { levelId: lesson.levelId, theoryRead: false, completed: false, bestQuizPercent: 0 });
const taskState = (D, taskId, lessonId) => (D.tasks[taskId] ||= { lessonId, attempts: 0, solved: false, lastCode: '', hintsShown: 0, solutionShown: false });

export function openLesson(D, lesson) {
  lessonState(D, lesson).lastOpenedAt = Date.now();
}
export function markTheoryRead(D, lesson) {
  lessonState(D, lesson).theoryRead = true;
}
export function saveDraft(D, taskId, lessonId, code) {
  taskState(D, taskId, lessonId).lastCode = code;
}
export function recordHint(D, taskId, lessonId, shown) {
  const t = taskState(D, taskId, lessonId);
  if (shown > t.hintsShown) t.hintsShown = shown;
}

export const reviewKeys = {
  quiz: (lessonId, i) => `quiz:${lessonId}:${i}`,
  task: (taskId) => `task:${taskId}`,
};
const isDue = (item, t) => !item.done && item.dueDay <= t;
export const stageLabel = (stage) => (stage === 0 ? 'первое повторение' : stage === 1 ? 'второе повторение' : 'последнее повторение');

function addReview(D, key, kind, lessonId, ref) {
  const t = today();
  const existing = D.reviews[key];
  D.reviews[key] = { ...(existing || { key, kind, lessonId, ref, createdAt: Date.now() }), stage: 0, dueDay: t + INTERVALS[0], done: false };
}

function reviewAnswered(D, item, correct, t) {
  if (!correct) {
    Object.assign(item, { stage: 0, dueDay: t + INTERVALS[0], lastReviewedDay: t, done: false });
    return null;
  }
  const next = item.stage + 1;
  const stage = item.stage;
  if (next >= INTERVALS.length) Object.assign(item, { stage: next, lastReviewedDay: t, done: true });
  else Object.assign(item, { stage: next, dueDay: t + INTERVALS[next], lastReviewedDay: t });
  return event(D, `review:${item.key}:${stage}`, 'review', Xp.REVIEW, false);
}

export function dueReviews(D, t = today()) {
  return Object.values(D.reviews).filter((r) => isDue(r, t)).sort((a, b) => a.dueDay - b.dueDay);
}
export const activeReviewCount = (D) => Object.values(D.reviews).filter((r) => !r.done).length;

export function answerReview(course, D, key, correct) {
  const item = D.reviews[key];
  if (!item) return EMPTY;
  return finish(course, D, reviewAnswered(D, item, correct, today()) || {});
}

export function recordSolutionShown(D, taskId, lessonId) {
  taskState(D, taskId, lessonId).solutionShown = true;
  addReview(D, reviewKeys.task(taskId), 'task', lessonId, taskId);
}

/** Попытка проверки; решённая задача засчитывается один раз. */
export function recordAttempt(course, D, taskId, code, passed) {
  const lesson = course.lessonOfTask.get(taskId);
  const task = course.taskById.get(taskId);
  if (!lesson || !task) return EMPTY;
  const st = taskState(D, taskId, lesson.id);
  const wasSolved = st.solved;
  st.attempts += 1;
  st.lastCode = code;
  if (passed && !st.solved) {
    st.solved = true;
    st.solvedAt = Date.now();
  }
  if (!passed) return EMPTY;
  let reward = { ...EMPTY };
  const t = today();
  const item = D.reviews[reviewKeys.task(taskId)];
  if (item && isDue(item, t)) reward = add(reward, reviewAnswered(D, item, true, t));
  if (!wasSolved) reward = add(reward, event(D, `task:${taskId}`, 'task', Xp.task(task.difficulty), true, (s) => s.tasks++));
  const daily = D.daily[t];
  if (daily && daily.taskId === taskId) {
    const r = event(D, `daily_task:${t}`, 'daily_task', Xp.DAILY_TASK, true, (s) => s.dailyTasks++);
    if (r) {
      daily.taskSolved = true;
      reward = add(reward, { ...r, dailyTaskDone: true });
    }
  }
  return finish(course, D, reward);
}

/** Результат теста. От 60% урок считается пройденным. */
export function submitQuiz(course, D, lesson, correct, total, answers, wrong) {
  const t = today();
  let reward = { ...EMPTY };
  lesson.quiz.forEach((_, i) => {
    const key = reviewKeys.quiz(lesson.id, i);
    if (wrong.has(i)) addReview(D, key, 'quiz', lesson.id, String(i));
    else if (D.reviews[key] && isDue(D.reviews[key], t)) reward = add(reward, reviewAnswered(D, D.reviews[key], true, t));
  });
  const percent = total ? Math.floor((correct * 100) / total) : 0;
  const id = (D.quizzes.reduce((m, q) => Math.max(m, q.id), 0) || 0) + 1;
  D.quizzes.push({ id, lessonId: lesson.id, correct, total, takenAt: Date.now(), answers });
  const st = lessonState(D, lesson);
  const passed = percent >= Xp.PASS_PERCENT;
  st.bestQuizPercent = Math.max(st.bestQuizPercent || 0, percent);
  st.theoryRead = true;
  if (passed && !st.completed) {
    st.completed = true;
    st.completedAt = Date.now();
  }
  if (passed) {
    reward = add(reward, event(D, `quiz:${lesson.id}`, 'quiz', Xp.QUIZ_PASSED, true, (s) => s.quizzes++));
    const l = event(D, `lesson:${lesson.id}`, 'lesson', Xp.LESSON, true, (s) => s.lessons++);
    if (l) reward = add(reward, { ...l, lessonCompleted: true });
    if (percent === 100) reward = add(reward, event(D, `quiz_perfect:${lesson.id}`, 'quiz_perfect', Xp.QUIZ_PERFECT, false));
  }
  return { id, percent, passed, reward: finish(course, D, reward) };
}

export function startNote(D, lesson) {
  const n = (D.notes[lesson.id] ||= { levelId: lesson.levelId, status: 0 });
  if (n.status === 0) Object.assign(n, { status: 1, startedAt: Date.now() });
}
export function markNoteRewritten(course, D, lesson) {
  const n = (D.notes[lesson.id] ||= { levelId: lesson.levelId, status: 0 });
  const now = Date.now();
  Object.assign(n, { status: 2, startedAt: n.startedAt || now, rewrittenAt: now });
  return finish(course, D, event(D, `note:${lesson.id}`, 'note', Xp.NOTE_REWRITTEN, false, (s) => s.notes++) || {});
}
export function reopenNote(D, lesson) {
  const n = D.notes[lesson.id];
  if (n) Object.assign(n, { status: 1, startedAt: Date.now() });
}

export function addStudyTime(D, seconds) {
  if (seconds <= 0) return;
  const s = dayStats(D, today());
  s.studySeconds = Math.min((s.studySeconds || 0) + seconds, 24 * 3600);
}

export function programSaved(course, D) {
  return finish(course, D, {});
}

/** Применяет заморозки к пропущенным дням (вызывается при запуске). */
export function maintainStreak(D) {
  const t = today();
  const active = Object.entries(D.days).filter(([, s]) => isActive(s)).map(([d]) => Number(d));
  const frozen = Object.entries(D.days).filter(([, s]) => s.frozen).map(([d]) => Number(d));
  const toFreeze = daysToFreeze(active, frozen, t, D.freezes || 0);
  for (const d of toFreeze) dayStats(D, d).frozen = true;
  if (toFreeze.length) D.freezes -= toFreeze.length;
  return toFreeze.length;
}

// ------------------------------------------------------------------ задание и вопрос дня

/** Детерминированный генератор (как Random(seed) — не обязательно тот же ряд, но стабильный для дня). */
function rng(seed) {
  let s = seed >>> 0 || 1;
  return () => {
    s ^= s << 13;
    s >>>= 0;
    s ^= s >>> 17;
    s ^= s << 5;
    s >>>= 0;
    return s / 4294967296;
  };
}
const pick = (r, arr) => arr[Math.floor(r() * arr.length)];
function shuffled(r, arr) {
  const a = [...arr];
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(r() * (i + 1));
    [a[i], a[j]] = [a[j], a[i]];
  }
  return a;
}

export function dailyState(course, D) {
  const t = today();
  if (!D.daily[t]) {
    const s = summary(course, D, t);
    const r = rng(t * 7919 + 17);
    const idx = Math.max(0, course.indexOf(s.currentLesson.id));
    const upto = course.lessons.slice(0, Math.max(idx + 1, 3));
    const pool = upto.flatMap((l) => l.quiz.map((q, i) => [l.id, i, q]).filter(([, , q]) => q.type !== 'text' && q.options.length >= 2));
    const [lessonId, qIndex, q] = pick(r, pool);
    const distractors = shuffled(r, q.options.map((_, i) => i).filter((i) => i !== q.correct)).slice(0, 2);
    const order = shuffled(r, [...distractors, q.correct]);
    const solved = new Set(Object.entries(D.tasks).filter(([, x]) => x.solved).map(([id]) => id));
    const all = (ls) => ls.flatMap((l) => l.tasks);
    let candidates = all(upto).filter((x) => !solved.has(x.id) && x.kind !== 'predict');
    if (!candidates.length) candidates = all(upto).filter((x) => !solved.has(x.id));
    if (!candidates.length) candidates = all(course.lessons).filter((x) => !solved.has(x.id));
    if (!candidates.length) candidates = all(course.lessons);
    let preferred = candidates.filter((x) => x.difficulty !== 'hard').slice(-12);
    if (!preferred.length) preferred = candidates.slice(-12);
    D.daily[t] = { day: t, questionLessonId: lessonId, questionIndex: qIndex, order, taskId: pick(r, preferred).id, chosen: null, correct: null, taskSolved: false };
    // Старые записи не нужны.
    for (const k of Object.keys(D.daily)) if (Number(k) < t - 60) delete D.daily[k];
  }
  const e = D.daily[t];
  const lesson = course.lessonById.get(e.questionLessonId) || course.lessons[0];
  const question = lesson.quiz[e.questionIndex] || lesson.quiz[0];
  const task = course.taskById.get(e.taskId) || course.lessons[0].tasks[0];
  return { entry: e, lesson, question, options: e.order.map((i) => [i, question.options[i]]), task, taskLesson: course.lessonOfTask.get(task.id) };
}

export function answerDaily(course, D, originalIndex) {
  const st = dailyState(course, D);
  if (st.entry.chosen !== null) return EMPTY;
  const ok = originalIndex === st.question.correct;
  st.entry.chosen = originalIndex;
  st.entry.correct = ok;
  if (!ok) return EMPTY;
  return finish(course, D, event(D, `daily_question:${st.entry.day}`, 'daily_question', Xp.DAILY_QUESTION, false) || {});
}

// ------------------------------------------------------------------ поиск

export function searchCourse(course, query) {
  const q = query.trim().toLowerCase();
  if (q.length < 2) return [];
  const out = [];
  for (const l of course.lessons) {
    let score = 0;
    let where = '';
    if (l.title.toLowerCase().includes(q)) {
      score += 10;
      where = 'Название урока';
    }
    if (l.summary.toLowerCase().includes(q)) {
      score += 4;
      where ||= 'Описание';
    }
    const ti = l.theory.toLowerCase().indexOf(q);
    if (ti >= 0) {
      score += 3;
      where ||= 'Теория';
    }
    if ((l.note?.definition || '').toLowerCase().includes(q) || (l.note?.syntax || '').toLowerCase().includes(q)) {
      score += 2;
      where ||= 'Конспект';
    }
    if (score) {
      let snippet = l.summary;
      if (ti >= 0) {
        const raw = l.theory.replace(/[#*`>!]/g, '');
        const i = raw.toLowerCase().indexOf(q);
        if (i >= 0) snippet = (i > 40 ? '…' : '') + raw.slice(Math.max(0, i - 40), i + 80).replace(/\s+/g, ' ') + '…';
      }
      out.push({ kind: 'lesson', lesson: l, score, where, snippet });
    }
    for (const t of l.tasks) {
      if (t.title.toLowerCase().includes(q) || t.prompt.toLowerCase().includes(q)) {
        out.push({ kind: 'task', lesson: l, task: t, score: t.title.toLowerCase().includes(q) ? 5 : 1, where: 'Задача', snippet: t.prompt });
      }
    }
  }
  return out.sort((a, b) => b.score - a.score).slice(0, 60);
}

export const LABELS = {
  difficulty: { easy: 'Лёгкая', medium: 'Средняя', hard: 'Сложная' },
  kind: {
    write: 'Напиши программу',
    complete: 'Допиши код',
    fix: 'Исправь ошибку',
    predict: 'Предскажи результат',
    practical: 'Практическая задача',
  },
};
