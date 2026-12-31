import { useState, useEffect, useRef } from 'preact/hooks';
import { app, mutate, go, useApp, usePython } from '../state.js';
import { recordAttempt, recordHint, recordSolutionShown, saveDraft, answersMatch, dailyState, LABELS, SOLUTION_AFTER } from '../domain.js';
import { Card, Button, Emoji, Pill, DifficultyPill, Header, RichText, CodeBlock, Console, ErrorExplanation, Modal } from '../ui.jsx';
import { CodeEditor } from '../editor.jsx';

export function Task({ id }) {
  useApp();
  const { course, D } = app;
  const task = course.taskById.get(id);
  const lesson = course.lessonOfTask.get(id);
  if (!task) return <div class="page">Задача не найдена</div>;
  return <TaskInner key={id} task={task} lesson={lesson} />;
}

function TaskInner({ task: t, lesson }) {
  const { course, D } = app;
  const tp = D.tasks[t.id];
  const isPredict = t.kind === 'predict';
  const daily = dailyState(course, D);
  const isDaily = daily.task.id === t.id;
  const [code, setCode] = useState(!isPredict && tp?.lastCode?.trim() ? tp.lastCode : t.starter);
  const [resetToken, setResetToken] = useState(0);
  const [stdin, setStdin] = useState(t.tests.find((x) => !x.hidden)?.stdin || '');
  const [answer, setAnswer] = useState('');
  const [verdict, setVerdict] = useState(null);
  const [confirm, setConfirm] = useState(false);
  const py = usePython();
  const codeRef = useRef(code);
  codeRef.current = code;
  const draftRef = useRef(code);

  const attempts = tp?.attempts || 0;
  const solved = !!tp?.solved;
  const hints = tp?.hintsShown || 0;
  const solutionShown = !!tp?.solutionShown;
  const dark = document.documentElement.dataset.theme === 'dark';

  // Черновик сохраняется при уходе со страницы и раз в несколько секунд.
  useEffect(() => {
    if (isPredict) return;
    // Только если код правили: иначе открытая задача затирала бы черновик с другого устройства.
    const saveIfEdited = () => {
      if (codeRef.current === draftRef.current) return;
      draftRef.current = codeRef.current;
      mutate((D) => saveDraft(D, t.id, lesson.id, codeRef.current));
    };
    const timer = setInterval(saveIfEdited, 5000);
    return () => {
      clearInterval(timer);
      saveIfEdited();
    };
  }, []);

  const run = () => !py.running && py.run(code, stdin);
  const check = async () => {
    if (py.running) return;
    if (isPredict) {
      const ok = answersMatch(answer, t.answer || '');
      setVerdict(ok);
      mutate((D) => recordAttempt(course, D, t.id, answer, ok));
      return;
    }
    const r = await py.check(code, t.tests);
    mutate((D) => recordAttempt(course, D, t.id, code, r.passed === r.total && r.total > 0));
  };
  const idx = lesson.tasks.findIndex((x) => x.id === t.id);
  const next = lesson.tasks[idx + 1];

  const errorLine = py.result?.error?.line || py.checkResult?.results?.find((r) => r.error && !r.error.fromCheck)?.error?.line;

  return (
    <div class="page page-wide">
      <Header backTo={`/lesson/${lesson.id}/practice`} title={isDaily ? 'Задание дня' : t.title} subtitle={`${lesson.title} · задача ${idx + 1} из ${lesson.tasks.length}`} />
      <div class="task-layout">
        <div class="task-left">
          <div class="row gap-s wrap">
            <DifficultyPill d={t.difficulty} />
            <Pill>{LABELS.kind[t.kind]}</Pill>
            {solved && <Pill tone="green">✓ решено</Pill>}
            {isDaily && <Pill tone="yellow">★ задание дня</Pill>}
          </div>
          {isDaily && <h2>{t.title}</h2>}
          <RichText src={t.prompt} />

          {t.hints.length > 0 && (
            <Card>
              <h3>Подсказки ({hints} из {t.hints.length})</h3>
              {t.hints.slice(0, hints).map((h, i) => <div class="hint"><Emoji name="bulb" size={16} /><RichText src={`**${i + 1}.** ${h}`} /></div>)}
              {hints < t.hints.length && (
                <Button kind="ghost" small onClick={() => mutate((D) => recordHint(D, t.id, lesson.id, hints + 1))}>Показать подсказку</Button>
              )}
            </Card>
          )}

          <Card>
            <h3>Решение</h3>
            {solutionShown || solved ? (
              <>
                <CodeBlock code={t.solution} />
                {t.explanation && <p class="muted">{t.explanation}</p>}
                {!solutionShown && solved && <p class="muted small">Сравните со своим вариантом: разные решения могут быть верными.</p>}
              </>
            ) : attempts >= SOLUTION_AFTER ? (
              <>
                <p>Вы сделали {attempts} попыток. Можно посмотреть решение — но сначала попробуйте последнюю подсказку.</p>
                <Button kind="ghost" small onClick={() => setConfirm(true)}>Показать решение</Button>
              </>
            ) : (
              <p class="muted">Решение откроется после {SOLUTION_AFTER} попыток проверки (сейчас: {attempts}).</p>
            )}
          </Card>
        </div>

        <div class="task-right">
          {isPredict ? (
            <>
              <CodeBlock code={t.starter} actions={false} />
              {t.tests[0]?.stdin && <div class="muted small">Пользователь вводит: <span class="mono">{t.tests[0].stdin.replace(/\n/g, ' ⏎ ')}</span></div>}
              <label class="field">
                <span>Что выведет программа?</span>
                <textarea class="mono" rows={4} value={answer} onInput={(e) => setAnswer(e.currentTarget.value)}
                  onKeyDown={(e) => (e.ctrlKey || e.metaKey) && e.key === 'Enter' && answer.trim() && check()} />
              </label>
              <Button onClick={check} disabled={!answer.trim()}>Проверить ответ</Button>
              {verdict !== null && (
                <Card tone={verdict ? 'green' : 'red'}>
                  <strong>{verdict ? 'Верно!' : 'Не совсем. Попробуйте ещё раз.'}</strong>
                  {verdict && t.explanation && <p>{t.explanation}</p>}
                </Card>
              )}
              {(solved || solutionShown) && (
                <>
                  <Button kind="ghost" icon="play" onClick={() => py.run(t.starter, t.tests[0]?.stdin || '')}>Запустить этот код</Button>
                  {(py.result || py.running) && <Console py={py} />}
                </>
              )}
            </>
          ) : (
            <>
              <CodeEditor value={code} onChange={setCode} onRun={run} dark={dark} errorLine={errorLine} fontSize={D.settings.fontSize} resetToken={resetToken} minHeight={260} autofocus />
              <label class="field">
                <span>Ввод для запуска (каждая строка — ответ на один input())</span>
                <textarea class="mono" rows={2} value={stdin} onInput={(e) => setStdin(e.currentTarget.value)} />
              </label>
              <div class="row gap wrap">
                {py.running ? (
                  <Button kind="danger" icon="stop" onClick={py.stop}>Стоп</Button>
                ) : (
                  <>
                    <Button kind="ghost" icon="play" onClick={run} title="Ctrl+Enter">Запустить</Button>
                    <Button icon="check" onClick={check}>Проверить решение</Button>
                  </>
                )}
                <span class="grow" />
                <Button kind="text" small onClick={() => { setCode(t.starter); setResetToken((x) => x + 1); py.clear(); }}>Сбросить код</Button>
              </div>
              {(py.mode === 'run' || py.result) && <Console py={py} />}
              {py.running && py.mode === 'check' && <p class="muted">Проверяем решение на тестах…</p>}
              {py.checkResult && <CheckResult r={py.checkResult} t={t} />}
            </>
          )}

          {solved && (
            next ? <Button onClick={() => go(`/task/${next.id}`)}>Следующая задача</Button>
              : <Button onClick={() => go(`/quiz/${lesson.id}`)}>Все задачи урока — к тесту</Button>
          )}
        </div>
      </div>

      {confirm && (
        <Modal title="Показать решение?" onClose={() => setConfirm(false)}
          actions={<>
            <Button kind="ghost" onClick={() => setConfirm(false)}>Ещё попробую</Button>
            <Button onClick={() => { setConfirm(false); mutate((D) => recordSolutionShown(D, t.id, lesson.id)); }}>Показать</Button>
          </>}>
          <p>Задача всё равно засчитается, когда вы сами напишете код и пройдёте проверку. Задача попадёт в «Повторение», чтобы через день решить её снова самостоятельно.</p>
        </Modal>
      )}
    </div>
  );
}

function CheckResult({ r, t }) {
  const ok = r.passed === r.total && r.total > 0;
  return (
    <Card tone={ok ? 'green' : 'red'} class="check-result">
      <strong>{ok ? `Все проверки пройдены (${r.passed}/${r.total})` : `Пройдено ${r.passed} из ${r.total} проверок`}</strong>
      {r.results.map((tr) => (
        <div class="test-row">
          <div class={tr.passed ? 'ok-text' : 'err-text'}>{tr.passed ? '✓' : '✗'} Тест {tr.index}{tr.hidden ? ' (скрытый)' : ''}</div>
          {!tr.passed && (
            <>
              {tr.reason && <div>{tr.reason}</div>}
              {!tr.hidden ? (
                <div class="test-io">
                  {tr.stdin && <div class="small">Ввод: <span class="mono">{tr.stdin.replace(/\n/g, ' ⏎ ')}</span></div>}
                  {tr.expected !== null && tr.expected !== undefined && (
                    <div class="io-grid">
                      <div><div class="muted small">Ожидалось</div><pre class="mono">{tr.expected}</pre></div>
                      <div><div class="muted small">Получено</div><pre class="mono">{tr.got || '(пусто)'}</pre></div>
                    </div>
                  )}
                </div>
              ) : (
                <div class="muted small">Это скрытый тест: проверьте особые случаи (пустой ввод, ноль, отрицательные числа).</div>
              )}
              {tr.error && !tr.error.fromCheck && <ErrorExplanation error={tr.error} />}
            </>
          )}
        </div>
      ))}
      {ok && t.explanation && <p>{t.explanation}</p>}
    </Card>
  );
}
