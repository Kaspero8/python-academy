import { useEffect, useState } from 'preact/hooks';
import { app, mutate, go, useApp, usePython } from '../state.js';
import { summary, openLesson, markTheoryRead, startNote, markNoteRewritten, reopenNote, LABELS } from '../domain.js';
import { Card, Button, Emoji, Pill, DifficultyPill, ProgressBar, Header, RichText, CodeBlock, Console, Icon, Inline } from '../ui.jsx';

export function Course() {
  useApp();
  const { course, D } = app;
  const s = summary(course, D);
  return (
    <div class="page">
      <Header title="Курс" subtitle={`${course.levels.length} уровней · ${course.lessons.length} уроков · ${course.totalTasks} задач`} />
      {course.levels.map((lv) => {
        const [done, total] = s.levelProgress(lv.id);
        return (
          <section class="level" key={lv.id}>
            <div class="level-head">
              <div>
                <div class="eyebrow">Уровень {lv.id}</div>
                <h2>{lv.title}</h2>
                <p class="muted">{lv.description}</p>
              </div>
              <div class="level-progress">
                <span>{done}/{total}</span>
                <ProgressBar value={total ? done / total : 0} />
              </div>
            </div>
            <div class="lesson-list">
              {lv.lessons.map((l, i) => {
                const p = D.lessons[l.id];
                const solved = l.tasks.filter((t) => D.tasks[t.id]?.solved).length;
                const isCurrent = l.id === s.currentLesson.id;
                return (
                  <Card key={l.id} onClick={() => go(`/lesson/${l.id}`)} class={`lesson-item ${isCurrent ? 'current' : ''}`}>
                    <div class={`lesson-num ${p?.completed ? 'done' : ''}`}>{p?.completed ? <Icon name="check" size={18} stroke={2.6} /> : i + 1}</div>
                    <div class="grow">
                      <div class="lesson-title">{l.isProject && <Emoji name="rocket" size={18} />} {l.title}</div>
                      <div class="muted small">{l.summary}</div>
                    </div>
                    <div class="lesson-meta muted small">
                      <span>{l.minutes} мин</span>
                      <span>задач {solved}/{l.tasks.length}</span>
                      {p?.bestQuizPercent > 0 && <span>тест {p.bestQuizPercent}%</span>}
                    </div>
                  </Card>
                );
              })}
            </div>
          </section>
        );
      })}
    </div>
  );
}

const TABS = [
  ['theory', 'Теория'],
  ['examples', 'Примеры'],
  ['note', 'Конспект'],
  ['practice', 'Практика'],
];

export function Lesson({ id, tab = 'theory' }) {
  useApp();
  const { course, D } = app;
  const lesson = course.lessonById.get(id);
  useEffect(() => {
    if (lesson) mutate((D) => openLesson(D, lesson));
  }, [id]);
  if (!lesson) return <div class="page">Урок не найден</div>;
  const level = course.levels.find((l) => l.id === lesson.levelId);
  const p = D.lessons[lesson.id];
  const idx = course.indexOf(lesson.id);
  const next = course.lessons[idx + 1];
  return (
    <div class="page">
      <Header
        backTo="/course"
        title={lesson.title}
        subtitle={`Уровень ${level.id}. ${level.title} · ${lesson.minutes} мин`}
        actions={p?.completed ? <Pill tone="green">✓ Пройден · тест {p.bestQuizPercent}%</Pill> : null}
      />
      <nav class="tabs" role="tablist">
        {TABS.map(([k, label]) => (
          <button role="tab" aria-selected={tab === k} class={`tab ${tab === k ? 'active' : ''}`} onClick={() => go(`/lesson/${id}/${k}`)}>
            {label}
            {k === 'practice' && <span class="tab-badge">{lesson.tasks.filter((t) => D.tasks[t.id]?.solved).length}/{lesson.tasks.length}</span>}
          </button>
        ))}
        <button class="tab" onClick={() => go(`/quiz/${id}`)}>Тест <span class="tab-badge">{lesson.quiz.length}</span></button>
      </nav>

      {tab === 'theory' && (
        <div class="reading">
          <RichText src={lesson.theory} />
          {lesson.sources?.length > 0 && (
            <div class="sources">
              <div class="muted small">Источники:</div>
              {lesson.sources.map((s) => (
                <a href={s.url} target="_blank" rel="noreferrer" class="source-link">
                  <Icon name="external" size={14} /> {s.title}
                </a>
              ))}
            </div>
          )}
          <div class="row gap wrap mt">
            <Button onClick={() => { mutate((D) => markTheoryRead(D, lesson)); go(`/lesson/${id}/examples`); }}>Понятно, к примерам</Button>
          </div>
        </div>
      )}

      {tab === 'examples' && (
        <div class="reading">
          {lesson.examples.map((e, i) => <Example key={`${id}-${i}`} ex={e} n={i + 1} />)}
          <div class="row gap wrap mt">
            <Button onClick={() => go(`/lesson/${id}/practice`)}>К практике</Button>
            <Button kind="ghost" onClick={() => go(`/lesson/${id}/note`)}>Конспект урока</Button>
          </div>
        </div>
      )}

      {tab === 'note' && <NoteView lesson={lesson} />}

      {tab === 'practice' && (
        <div class="reading">
          <p class="muted">Задачи идут от лёгких к сложным. Подсказки открываются по одной, решение — после {3} попыток.</p>
          <div class="task-list">
            {lesson.tasks.map((t, i) => {
              const tp = D.tasks[t.id];
              return (
                <Card key={t.id} onClick={() => go(`/task/${t.id}`)} class="task-item">
                  <span class={`dot ${tp?.solved ? 'dot-ok' : ''}`}>{tp?.solved ? <Icon name="check" size={14} stroke={3} /> : null}</span>
                  <div class="grow">
                    <div class="task-title">{i + 1}. {t.title}</div>
                    <div class="row gap-s wrap">
                      <DifficultyPill d={t.difficulty} />
                      <Pill>{LABELS.kind[t.kind] || t.kind}</Pill>
                    </div>
                  </div>
                  {tp?.attempts > 0 && !tp.solved && <span class="muted small">попыток: {tp.attempts}</span>}
                </Card>
              );
            })}
          </div>
          <div class="row gap wrap mt">
            <Button onClick={() => go(`/quiz/${id}`)}>Перейти к тесту</Button>
            {p?.completed && next && <Button kind="ghost" onClick={() => go(`/lesson/${next.id}`)}>Следующий урок</Button>}
          </div>
        </div>
      )}
    </div>
  );
}

function Example({ ex, n }) {
  const py = usePython();
  const codeLines = ex.code.split('\n').filter((l) => l.trim());
  const [showLines, setShowLines] = useState(false);
  return (
    <Card class="example">
      <h3>Пример {n}. {ex.title}</h3>
      <CodeBlock code={ex.code} />
      {ex.stdin && <div class="muted small">Ввод: <span class="mono">{ex.stdin.replace(/\n/g, ' ⏎ ')}</span></div>}
      <div class="row gap wrap">
        {!ex.noRun && (
          py.running ? <Button kind="danger" icon="stop" small onClick={py.stop}>Стоп</Button>
            : <Button kind="ghost" icon="play" small onClick={() => py.run(ex.code, ex.stdin || '')}>Запустить</Button>
        )}
        <Button kind="ghost" small onClick={() => setShowLines(!showLines)}>{showLines ? 'Скрыть разбор' : 'Разбор по строкам'}</Button>
      </div>
      {(py.result || py.running) ? <Console py={py} /> : (
        <div class="output-static">
          <div class="muted small">Вывод:</div>
          <pre class="mono">{ex.output}</pre>
        </div>
      )}
      {ex.noRun && <p class="muted small">Этот пример обращается к сети, поэтому показан готовый вывод.</p>}
      {showLines && (
        <table class="lines">
          <tbody>
            {codeLines.map((l, i) => (
              <tr><td class="mono">{l}</td><td><Inline text={ex.lines[i] || ''} /></td></tr>
            ))}
          </tbody>
        </table>
      )}
      {ex.why && <div class="callout callout-tip"><Emoji name="bulb" size={18} /><div><Inline text={ex.why} /></div></div>}
    </Card>
  );
}

export function NoteView({ lesson }) {
  useApp();
  const { course, D } = app;
  const n = lesson.note;
  const status = D.notes[lesson.id]?.status || 0;
  return (
    <div class="reading">
      <Card class="note-paper">
        <h2>{n.title}</h2>
        <p><strong>Определение.</strong> <Inline text={n.definition} /></p>
        {n.rules?.length > 0 && (
          <>
            <h3>Правила</h3>
            <ol>{n.rules.map((r) => <li><Inline text={r} /></li>)}</ol>
          </>
        )}
        {n.syntax && (
          <>
            <h3>Синтаксис</h3>
            <pre class="mono syntax">{n.syntax}</pre>
          </>
        )}
        {n.code && (
          <>
            <h3>Пример</h3>
            <CodeBlock code={n.code} />
            {n.output && <><div class="muted small">Вывод:</div><pre class="mono output-static">{n.output}</pre></>}
          </>
        )}
        {n.remarks?.length > 0 && (
          <>
            <h3>Важно</h3>
            <ul>{n.remarks.map((r) => <li><Inline text={r} /></li>)}</ul>
          </>
        )}
      </Card>
      <Card>
        <p class="muted">Перепишите конспект от руки в тетрадь — так материал запоминается заметно лучше.</p>
        <div class="row gap wrap no-print">
          {status === 0 && <Button kind="ghost" onClick={() => mutate((D) => startNote(D, lesson))}><Emoji name="writing" size={18} /> Начинаю переписывать</Button>}
          {status !== 2 && <Button onClick={() => mutate((D) => markNoteRewritten(course, D, lesson))}><Emoji name="memo" size={18} /> Переписал(а) в тетрадь</Button>}
          {status === 2 && <><Pill tone="green">✓ Переписан</Pill><Button kind="ghost" small onClick={() => mutate((D) => reopenNote(D, lesson))}>Открыть заново</Button></>}
          <Button kind="ghost" icon="print" onClick={() => window.print()}>Печать</Button>
        </div>
      </Card>
    </div>
  );
}
