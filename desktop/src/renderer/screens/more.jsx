import { useState, useEffect, useRef } from 'preact/hooks';
import { app, mutate, go, useApp, usePython, applyTheme, toast, save, syncNow, syncSignIn, syncSignOut } from '../state.js';
import {
  summary, dueReviews, activeReviewCount, answerReview, stageLabel, ACHIEVEMENTS, xpLevel, daysWord, today, dateOfDay,
  isActive, searchCourse, programSaved, normalizeData, emptyData, Xp,
} from '../domain.js';
import { Card, Button, Emoji, Pill, Header, CodeBlock, Inline, Console, ProgressBar, Empty, Modal, Icon, fmtMinutes, fmtDate } from '../ui.jsx';
import { keepRestored } from '../sync-merge.js';
import { CodeEditor } from '../editor.jsx';
import { NoteView } from './course.jsx';
import { isCorrect } from './quiz.jsx';

// ------------------------------------------------------------------ конспекты

export function Notes({ id }) {
  useApp();
  const { course, D } = app;
  const [filter, setFilter] = useState('all');
  if (id) {
    const lesson = course.lessonById.get(id);
    return (
      <div class="page">
        <Header backTo="/notes" title={`Конспект: ${lesson.title}`} />
        <NoteView lesson={lesson} />
      </div>
    );
  }
  const st = (l) => D.notes[l.id]?.status || 0;
  const counts = [0, 1, 2].map((k) => course.lessons.filter((l) => st(l) === k).length);
  const list = course.lessons.filter((l) => filter === 'all' || st(l) === Number(filter));
  return (
    <div class="page">
      <Header title="Конспекты" subtitle={`Переписано в тетрадь: ${counts[2]} из ${course.lessons.length}`} />
      <div class="chips">
        {[['all', `Все (${course.lessons.length})`], ['0', `Не начаты (${counts[0]})`], ['1', `В процессе (${counts[1]})`], ['2', `Переписаны (${counts[2]})`]].map(([k, label]) => (
          <button class={`chip ${filter === k ? 'active' : ''}`} onClick={() => setFilter(k)}>{label}</button>
        ))}
      </div>
      <div class="note-grid">
        {list.map((l) => (
          <Card onClick={() => go(`/notes/${l.id}`)} class="note-item">
            <div class="row gap">
              <Emoji name={st(l) === 2 ? 'check' : st(l) === 1 ? 'writing' : 'memo'} size={22} />
              <div class="grow">
                <div class="lesson-title">{l.note.title}</div>
                <div class="muted small">Уровень {l.levelId} · <Inline text={l.note.definition.slice(0, 90)} />{l.note.definition.length > 90 ? '…' : ''}</div>
              </div>
            </div>
          </Card>
        ))}
      </div>
    </div>
  );
}

// ------------------------------------------------------------------ повторение

export function Review() {
  useApp();
  const { course, D } = app;
  const due = dueReviews(D);
  const [revealed, setRevealed] = useState({});
  const [answer, setAnswer] = useState({});
  const total = activeReviewCount(D);
  return (
    <div class="page">
      <Header title="Повторение ошибок" subtitle={`Ошибки возвращаются через 1, 3 и 7 дней. В списке: ${total}, сегодня: ${due.length}`} />
      {due.length === 0 && <Empty emoji="brain" title="На сегодня всё повторено" text={total ? 'Следующие вопросы появятся в свой день.' : 'Ошибки из тестов и подсмотренные решения появятся здесь.'} />}
      {due.map((item) => {
        const lesson = course.lessonById.get(item.lessonId);
        if (!lesson) return null;
        if (item.kind === 'task') {
          const t = course.taskById.get(item.ref);
          if (!t) return null;
          return (
            <Card key={item.key}>
              <div class="row gap wrap"><Pill tone="yellow">Задача</Pill><span class="muted small">{lesson.title} · {stageLabel(item.stage)}</span></div>
              <h3>{t.title}</h3>
              <p class="muted">Вы подсматривали решение. Решите задачу заново самостоятельно — повтор засчитается после успешной проверки.</p>
              <Button onClick={() => go(`/task/${t.id}`)}>Решить</Button>
            </Card>
          );
        }
        const q = lesson.quiz[Number(item.ref)];
        if (!q) return null;
        const a = answer[item.key];
        const done = revealed[item.key];
        const submit = (val) => {
          setAnswer({ ...answer, [item.key]: val });
          setRevealed({ ...revealed, [item.key]: true });
        };
        const ok = done && isCorrect(q, a);
        return (
          <Card key={item.key}>
            <div class="row gap wrap"><Pill>Вопрос теста</Pill><span class="muted small">{lesson.title} · {stageLabel(item.stage)}</span></div>
            <h3><Inline text={q.question} /></h3>
            {q.code && <CodeBlock code={q.code} actions={false} />}
            {q.type === 'text' ? (
              <form onSubmit={(e) => { e.preventDefault(); submit(e.currentTarget.elements.ans.value); }} class="row gap">
                <input name="ans" class="text-answer mono grow" disabled={done} placeholder="Ваш ответ" />
                {!done && <Button type="submit">Ответить</Button>}
              </form>
            ) : (
              <div class="options">
                {q.options.map((o, k) => (
                  <button class={`option ${done ? (k === q.correct ? 'opt-correct' : k === a ? 'opt-wrong' : '') : ''}`} disabled={done} onClick={() => submit(k)}>
                    <span class="opt-letter">{k + 1}</span> <span class="mono-ish"><Inline text={o} /></span>
                  </button>
                ))}
              </div>
            )}
            {done && (
              <>
                <div class={`explain ${ok ? 'ok' : 'err'}`}><strong>{ok ? 'Верно!' : 'Неверно.'}</strong> {!ok && q.type === 'text' && <>Ответ: <code class="inline-code">{q.answer}</code>. </>}<Inline text={q.explanation} /></div>
                <Button small onClick={() => mutate((D) => answerReview(course, D, item.key, ok))}>{ok ? 'Дальше' : 'Понятно, повторю завтра'}</Button>
              </>
            )}
          </Card>
        );
      })}
    </div>
  );
}

// ------------------------------------------------------------------ редактор

const NEW_PROGRAM = '# Моя программа\nname = input("Как вас зовут? ")\nprint(f"Привет, {name}!")\n';

export function Editor() {
  useApp();
  const { course, D } = app;
  const incoming = sessionStorage.getItem('pa.editor.incoming');
  const [current, setCurrent] = useState(() => {
    if (incoming) return { id: null, name: 'Пример из урока', code: incoming };
    const last = D.programs.find((p) => p.id === D.settings.lastProgramId);
    return last ? { ...last } : { id: null, name: 'Новая программа', code: sessionStorage.getItem('pa.editor.draft') || NEW_PROGRAM };
  });
  useEffect(() => sessionStorage.removeItem('pa.editor.incoming'), []);
  const [token, setToken] = useState(0);
  const [stdin, setStdin] = useState('');
  const [rename, setRename] = useState(null);
  const py = usePython();
  const dark = document.documentElement.dataset.theme === 'dark';
  const codeRef = useRef(current.code);

  const load = (p) => {
    setCurrent({ ...p });
    codeRef.current = p.code;
    setToken((x) => x + 1);
    py.clear();
    mutate((D) => { D.settings.lastProgramId = p.id; });
  };
  const onChange = (code) => {
    codeRef.current = code;
    if (!current.id) sessionStorage.setItem('pa.editor.draft', code);
  };
  const doSave = (name) => {
    const code = codeRef.current;
    mutate((D) => {
      const now = Date.now();
      if (current.id && !name) {
        const p = D.programs.find((x) => x.id === current.id);
        if (p) Object.assign(p, { code, updatedAt: now });
        // Программу могли удалить на другом устройстве, пока она открыта здесь, — сохраняем заново.
        else D.programs.push({ ...current, code, createdAt: now, updatedAt: now });
      } else {
        const id = (D.programs.reduce((m, x) => Math.max(m, x.id), 0) || 0) + 1;
        const p = { id, name: name || current.name, code, createdAt: now, updatedAt: now };
        D.programs.push(p);
        D.settings.lastProgramId = id;
        setCurrent({ ...p });
      }
      return programSaved(course, D);
    });
    toast({ text: 'Программа сохранена', emoji: 'floppy', ms: 1800 });
  };
  const remove = (p) => {
    mutate((D) => { D.programs = D.programs.filter((x) => x.id !== p.id); });
    if (current.id === p.id) load({ id: null, name: 'Новая программа', code: NEW_PROGRAM });
  };
  const run = () => !py.running && py.run(codeRef.current, stdin, 30);

  useEffect(() => {
    const f = (e) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 's') {
        e.preventDefault();
        current.id ? doSave() : setRename({ mode: 'new', name: current.name });
      }
    };
    window.addEventListener('keydown', f);
    return () => window.removeEventListener('keydown', f);
  });

  return (
    <div class="page page-wide">
      <Header title="Редактор" subtitle={`${current.name}${current.id ? '' : ' (не сохранена)'} · Ctrl+Enter — запуск, Ctrl+S — сохранить`} />
      <div class="editor-layout">
        <aside class="programs">
          <div class="row gap between">
            <strong>Мои программы</strong>
            <button class="icon-btn" title="Новая программа" onClick={() => load({ id: null, name: 'Новая программа', code: NEW_PROGRAM })}><Icon name="plus" /></button>
          </div>
          {D.programs.length === 0 && <p class="muted small">Сохранённых программ пока нет.</p>}
          {[...D.programs].sort((a, b) => b.updatedAt - a.updatedAt).map((p) => (
            <div class={`program ${current.id === p.id ? 'active' : ''}`}>
              <button class="program-name" onClick={() => load(p)}>{p.name}</button>
              <button class="icon-btn small" title="Удалить" onClick={() => remove(p)}><Icon name="trash" size={16} /></button>
            </div>
          ))}
          <button class="mini mt" onClick={() => window.pa.openSandbox()}><Icon name="folder" size={14} /> Рабочая папка программ</button>
          <p class="muted tiny">Программы могут читать и создавать файлы только в рабочей папке.</p>
        </aside>
        <div class="editor-main">
          <CodeEditor value={current.code} onChange={onChange} onRun={run} dark={dark} errorLine={py.result?.error?.line} fontSize={D.settings.fontSize} resetToken={token} minHeight={320} autofocus />
          <div class="row gap wrap">
            {py.running ? <Button kind="danger" icon="stop" onClick={py.stop}>Стоп</Button> : <Button icon="play" onClick={run}>Запустить</Button>}
            <Button kind="ghost" onClick={() => (current.id ? doSave() : setRename({ mode: 'new', name: current.name === 'Новая программа' ? '' : current.name }))}>Сохранить</Button>
            <Button kind="ghost" onClick={() => setRename({ mode: 'new', name: `${current.name} (копия)` })}>Сохранить как…</Button>
            <span class="grow" />
            <details class="stdin-details">
              <summary class="small">Заранее заданный ввод</summary>
              <textarea class="mono" rows={3} value={stdin} onInput={(e) => setStdin(e.currentTarget.value)} placeholder="Каждая строка — ответ на один input(). Если пусто — программа спросит в консоли." />
            </details>
          </div>
          <Console py={py} />
        </div>
      </div>
      {rename && (
        <Modal title="Сохранить программу" onClose={() => setRename(null)}
          actions={<>
            <Button kind="ghost" onClick={() => setRename(null)}>Отмена</Button>
            <Button onClick={() => { doSave(rename.name.trim() || 'Без названия'); setRename(null); }}>Сохранить</Button>
          </>}>
          <input class="text-answer" autofocus value={rename.name} placeholder="Название" onInput={(e) => setRename({ ...rename, name: e.currentTarget.value })}
            onKeyDown={(e) => e.key === 'Enter' && (doSave(rename.name.trim() || 'Без названия'), setRename(null))} />
        </Modal>
      )}
    </div>
  );
}

// ------------------------------------------------------------------ поиск

export function Search({ q: initial = '' }) {
  useApp();
  const { course } = app;
  const [q, setQ] = useState(initial);
  const results = searchCourse(course, q);
  return (
    <div class="page">
      <Header title="Поиск по курсу" />
      <input class="search-input" autofocus value={q} onInput={(e) => setQ(e.currentTarget.value)} placeholder="Например: цикл for, словарь, f-строка…" />
      {q.trim().length >= 2 && results.length === 0 && <p class="muted">Ничего не найдено.</p>}
      <div class="search-results">
        {results.map((r) => (
          <Card onClick={() => go(r.kind === 'task' ? `/task/${r.task.id}` : `/lesson/${r.lesson.id}`)}>
            <div class="row gap wrap"><Pill tone={r.kind === 'task' ? 'yellow' : 'neutral'}>{r.where}</Pill><span class="muted small">{r.lesson.title}</span></div>
            <div class="lesson-title">{r.kind === 'task' ? r.task.title : r.lesson.title}</div>
            <div class="muted small"><Inline text={r.snippet.slice(0, 200)} /></div>
          </Card>
        ))}
      </div>
    </div>
  );
}

// ------------------------------------------------------------------ профиль и статистика

export function Profile() {
  useApp();
  const { course, D } = app;
  const s = summary(course, D);
  const lv = s.xp;
  const t = today();
  const weeks = 12;
  // Колонки — недели (с понедельника), строки — дни недели.
  const start = t - ((dateOfDay(t).getDay() + 6) % 7) - 7 * (weeks - 1);
  const cells = [];
  for (let d = start; d < start + 7 * weeks; d++) cells.push(d);
  const maxXp = Math.max(1, ...Object.values(D.days).map((x) => x.xp || 0));
  const lastWeek = [...Array(7)].map((_, i) => t - 6 + i);
  const maxMin = Math.max(1, ...lastWeek.map((d) => (D.days[d]?.studySeconds || 0) / 60));
  return (
    <div class="page">
      <Header title={D.profile.name || 'Профиль'} subtitle={`С нами с ${fmtDate(D.profile.createdAt || Date.now())}`} />
      <div class="grid-2">
        <Card tone="yellow">
          <div class="row gap">
            <Emoji name="star" size={44} />
            <div class="grow">
              <h2>Уровень {lv.level} · {lv.title}</h2>
              <div>{s.totalXp} XP · до следующего уровня {lv.forNext - lv.inLevel} XP</div>
              <ProgressBar value={lv.progress} tone="yellow" />
            </div>
          </div>
        </Card>
        <Card>
          <div class="row gap">
            <Emoji name="fire" size={44} />
            <div>
              <h2>{s.streak.current} {daysWord(s.streak.current)} подряд</h2>
              <div class="muted">Рекорд {s.streak.longest} · всего активных дней {s.streak.totalActiveDays} · пропущено {s.streak.missed} · заморозок {D.freezes}</div>
            </div>
          </div>
        </Card>
      </div>
      <div class="stats-grid">
        <Stat n={`${s.percent}%`} label="курса пройдено" />
        <Stat n={`${s.lessonsCompleted}/${course.lessons.length}`} label="уроков" />
        <Stat n={`${s.tasksSolved}/${course.totalTasks}`} label="задач решено" />
        <Stat n={s.quizzesPassed} label="тестов сдано" />
        <Stat n={s.notesRewritten} label="конспектов переписано" />
        <Stat n={fmtMinutes(s.totalSeconds)} label="время занятий" />
      </div>
      <Card>
        <h3>Активность за {weeks} недель</h3>
        <div class="heatmap" style={{ gridTemplateRows: 'repeat(7, 1fr)' }}>
          {cells.map((d) => {
            const st = D.days[d];
            const lvl = d > t ? -1 : st?.frozen && !isActive(st) ? 'f' : isActive(st) ? Math.min(4, 1 + Math.floor(((st.xp || 0) / maxXp) * 3.99)) : 0;
            return <div class={`hm hm-${lvl}`} title={`${dateOfDay(d).toLocaleDateString('ru-RU')}${st ? ` · ${st.xp || 0} XP` : ''}${st?.frozen ? ' · заморозка' : ''}`} />;
          })}
        </div>
        <div class="muted tiny mt">Синий — занятия (чем темнее, тем больше XP), голубой с инеем — день сохранён заморозкой.</div>
      </Card>
      <Card>
        <h3>Минут занятий за неделю</h3>
        <div class="week-bars">
          {lastWeek.map((d) => {
            const m = Math.round((D.days[d]?.studySeconds || 0) / 60);
            return (
              <div class="wb">
                <div class="wb-col"><div class="wb-fill" style={{ height: `${(m / maxMin) * 100}%` }} title={`${m} мин`} /></div>
                <div class="tiny muted">{dateOfDay(d).toLocaleDateString('ru-RU', { weekday: 'short' })}</div>
                <div class="tiny">{m}</div>
              </div>
            );
          })}
        </div>
      </Card>
      <h2>Достижения · {Object.keys(D.achievements).length} из {ACHIEVEMENTS.length}</h2>
      <div class="ach-grid">
        {ACHIEVEMENTS.map((a) => {
          const got = D.achievements[a.id];
          return (
            <div class={`ach ${got ? 'got' : ''}`} title={a.description}>
              <Emoji name={got ? a.emoji : 'lock'} size={40} />
              <div class="ach-title">{a.title}</div>
              <div class="tiny muted">{got ? fmtDate(got) : a.description}</div>
            </div>
          );
        })}
      </div>
    </div>
  );
}

const Stat = ({ n, label }) => (
  <div class="stat"><div class="stat-n">{n}</div><div class="muted small">{label}</div></div>
);

// ------------------------------------------------------------------ настройки

export function Settings() {
  useApp();
  const { D, info, python } = app;
  const [confirmReset, setConfirmReset] = useState(false);
  const set = (fn) => mutate((D) => { fn(D); });
  const doExport = async () => {
    const payload = JSON.stringify({ app: 'python-academy-desktop', exportedAt: new Date().toISOString(), data: D }, null, 1);
    const p = await window.pa.exportBackup(payload);
    if (p) toast({ text: 'Резервная копия сохранена', emoji: 'floppy' });
  };
  const doImport = async () => {
    const txt = await window.pa.importBackup();
    if (!txt) return;
    try {
      const parsed = JSON.parse(txt);
      if (parsed.app !== 'python-academy-desktop' || !parsed.data) throw new Error('format');
      app.D = keepRestored(normalizeData(parsed.data), app.D);
      save();
      applyTheme(app.D.settings.theme);
      toast({ text: 'Прогресс восстановлен', emoji: 'check' });
    } catch {
      toast({ text: 'Это не резервная копия Python Academy для компьютера', emoji: 'warning' });
    }
  };
  return (
    <div class="page">
      <Header title="Настройки" />
      <Card>
        <h3>Профиль</h3>
        <label class="field"><span>Имя</span><input value={D.profile.name} onInput={(e) => set((D) => (D.profile.name = e.currentTarget.value.slice(0, 40)))} /></label>
        <div class="field">
          <span>Цель на день</span>
          <div class="chips">
            {[10, 20, 30, 45, 60].map((m) => <button class={`chip ${D.profile.goalMin === m ? 'active' : ''}`} onClick={() => set((D) => (D.profile.goalMin = m))}>{m} мин</button>)}
          </div>
        </div>
      </Card>
      <Card>
        <h3>Внешний вид</h3>
        <div class="field">
          <span>Тема</span>
          <div class="chips">
            {[['system', 'Как в системе'], ['light', 'Светлая'], ['dark', 'Тёмная']].map(([k, label]) => (
              <button class={`chip ${D.settings.theme === k ? 'active' : ''}`} onClick={() => { set((D) => (D.settings.theme = k)); applyTheme(k); }}>{label}</button>
            ))}
          </div>
        </div>
        <div class="field">
          <span>Размер шрифта в редакторе: {D.settings.fontSize}</span>
          <input type="range" min="12" max="22" value={D.settings.fontSize} onInput={(e) => set((D) => (D.settings.fontSize = Number(e.currentTarget.value)))} />
        </div>
        <p class="muted small">Масштаб всего интерфейса: Ctrl + «+» / Ctrl + «−», сброс — Ctrl + 0.</p>
      </Card>
      <SyncCard />
      <Card>
        <h3>Резервная копия</h3>
        <p class="muted">Весь прогресс, программы и настройки — в одном файле. Удобно для переноса на другой компьютер.</p>
        <div class="row gap wrap">
          <Button kind="ghost" onClick={doExport}>Сохранить в файл</Button>
          <Button kind="ghost" onClick={doImport}>Восстановить из файла</Button>
          <Button kind="danger" onClick={() => setConfirmReset(true)}>Сбросить прогресс</Button>
        </div>
      </Card>
      <Card>
        <h3>О программе</h3>
        <table class="about">
          <tbody>
            <tr><td>Версия</td><td>{info?.version}</td></tr>
            <tr><td>Python</td><td>{python ? (python.version ? `CPython ${python.version} (встроенный)` : 'не найден') : 'проверяем…'}</td></tr>
            <tr><td>Система</td><td>{info && `${{ win32: 'Windows', darwin: 'macOS', linux: 'Linux' }[info.platform] || info.platform} ${info.arch}${info.session ? ` · ${info.session}` : ''}${info.desktop ? ` · ${info.desktop}` : ''}`}</td></tr>
            <tr><td>Курс</td><td>версия {app.course.version}: {app.course.lessons.length} уроков, {app.course.totalTasks} задач</td></tr>
            <tr><td>Данные</td><td class="mono small break">{info?.dataDir}</td></tr>
          </tbody>
        </table>
        <p class="muted small">Документация Python © Python Software Foundation (PSF License). Эмодзи — Microsoft Fluent Emoji (MIT). Шрифты Inter и JetBrains Mono (SIL OFL).</p>
      </Card>
      {confirmReset && (
        <Modal title="Сбросить весь прогресс?" onClose={() => setConfirmReset(false)}
          actions={<>
            <Button kind="ghost" onClick={() => setConfirmReset(false)}>Отмена</Button>
            <Button kind="danger" onClick={() => {
              const keep = { profile: { ...D.profile }, settings: { ...D.settings }, programs: D.programs, deletedPrograms: D.deletedPrograms, syncRev: D.syncRev, resetAt: Date.now() };
              app.D = { ...emptyData(), ...keep };
              save();
              setConfirmReset(false);
              toast({ text: 'Прогресс сброшен', emoji: 'seedling' });
              go('/home');
            }}>Сбросить</Button>
          </>}>
          <p>Будут удалены пройденные уроки, решения, серия, XP и достижения. Сохранённые программы и настройки останутся. Сначала можно сохранить резервную копию.{app.sync.signedIn && ' Вы вошли через Google, поэтому прогресс сбросится на всех ваших устройствах.'}</p>
        </Modal>
      )}
    </div>
  );
}

function SyncCard() {
  const s = app.sync;
  if (!s.configured) return null;
  const last = s.lastAt ? new Date(s.lastAt).toLocaleTimeString('ru-RU', { hour: '2-digit', minute: '2-digit' }) : '';
  return (
    <Card>
      <h3>Синхронизация между устройствами</h3>
      {s.signedIn ? (
        <>
          <p>Вы вошли как <strong>{s.email || 'пользователь Google'}</strong>. Войдите в этот же аккаунт на телефоне, и прогресс будет общим.</p>
          <p class="muted small">{s.busy ? 'Синхронизируем…' : last ? `Синхронизировано сегодня в ${last}.` : 'Ещё не синхронизировано после запуска.'}</p>
        </>
      ) : (
        <p class="muted">Войдите через Google, и уроки, задачи, серия и программы будут одинаковыми на телефоне и компьютере. Прогресс хранится в скрытой папке приложения на вашем Google Диске, другие ваши файлы приложению не видны.</p>
      )}
      {s.login && <p class="muted">Открыли страницу Google в браузере. Выберите аккаунт и разрешите доступ, затем вернитесь сюда.</p>}
      {s.error && <div class="explain err">{s.error}</div>}
      <div class="row gap wrap mt">
        {s.signedIn && !s.needLogin && <Button onClick={() => !s.busy && syncNow()}>Синхронизировать</Button>}
        {(!s.signedIn || s.needLogin) && !s.login && <Button onClick={syncSignIn}>Войти через Google</Button>}
        {s.login && <Button kind="ghost" onClick={() => window.pa.sync.cancelLogin()}>Отменить вход</Button>}
        {s.signedIn && !s.login && <Button kind="ghost" onClick={syncSignOut}>Выйти</Button>}
      </div>
    </Card>
  );
}

// ------------------------------------------------------------------ первый запуск

export function Onboarding() {
  const { D } = app;
  const [name, setName] = useState('');
  const [goal, setGoal] = useState(20);
  const finish = () => {
    mutate((D) => {
      D.profile = { ...D.profile, name: name.trim().slice(0, 40), goalMin: goal, onboarded: true, createdAt: D.profile.createdAt || Date.now() };
    });
    go('/home');
  };
  return (
    <div class="onboarding">
      <div class="onb-card">
        <Emoji name="snake" size={72} />
        <h1>Python Academy</h1>
        <p class="muted">Здесь учатся программировать с нуля. Прочитали короткий урок, запустили пример, решили несколько задач. Приложение проверит ответ и подскажет, если застрянете. Python уже внутри, ставить ничего не нужно.</p>
        <label class="field"><span>Как к вам обращаться?</span><input autofocus value={name} onInput={(e) => setName(e.currentTarget.value)} placeholder="Имя (можно пропустить)" onKeyDown={(e) => e.key === 'Enter' && finish()} /></label>
        <div class="field">
          <span>Сколько минут в день готовы заниматься?</span>
          <div class="chips">
            {[10, 20, 30, 45, 60].map((m) => <button class={`chip ${goal === m ? 'active' : ''}`} onClick={() => setGoal(m)}>{m} мин</button>)}
          </div>
        </div>
        <p class="muted small">Совет: 20–30 минут каждый день работают лучше, чем 3 часа раз в неделю. За каждый день занятий растёт серия.</p>
        <Button onClick={finish}>Начать</Button>
      </div>
    </div>
  );
}
