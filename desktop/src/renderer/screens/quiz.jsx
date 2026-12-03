import { useState, useEffect } from 'preact/hooks';
import { app, mutate, go, useApp } from '../state.js';
import { submitQuiz, answersMatch, Xp } from '../domain.js';
import { Card, Button, Emoji, Header, CodeBlock, Inline, ProgressBar, Pill, fmtDate } from '../ui.jsx';

export const isCorrect = (q, a) => (q.type === 'text' ? answersMatch(a ?? '', q.answer ?? '') : a === q.correct);

export function Quiz({ id }) {
  useApp();
  const { course, D } = app;
  const lesson = course.lessonById.get(id);
  const [i, setI] = useState(0);
  const [answers, setAnswers] = useState([]);
  const [current, setCurrent] = useState(null);
  const [checked, setChecked] = useState(false);
  const [result, setResult] = useState(null);
  if (!lesson) return <div class="page">Урок не найден</div>;
  const quiz = lesson.quiz;
  const q = quiz[i];
  const history = D.quizzes.filter((x) => x.lessonId === id).slice(-5).reverse();
  const idx = course.indexOf(id);
  const next = course.lessons[idx + 1];

  const confirm = () => {
    if (!checked) {
      setChecked(true);
      return;
    }
    const all = [...answers, current];
    setAnswers(all);
    setCurrent(null);
    setChecked(false);
    if (i + 1 < quiz.length) setI(i + 1);
    else {
      const wrong = new Set(quiz.map((qq, k) => (isCorrect(qq, all[k]) ? -1 : k)).filter((k) => k >= 0));
      const correct = quiz.length - wrong.size;
      let res;
      mutate((D) => {
        res = submitQuiz(course, D, lesson, correct, quiz.length, all, wrong);
        return res.reward;
      });
      setResult({ ...res, correct, wrong, all });
    }
  };

  useEffect(() => {
    const f = (e) => {
      if (result) return;
      if (e.key === 'Enter' && current !== null && current !== '' && e.target.tagName !== 'TEXTAREA') {
        e.preventDefault();
        confirm();
      }
      if (q && q.type !== 'text' && !checked && /^[1-9]$/.test(e.key) && Number(e.key) <= q.options.length) setCurrent(Number(e.key) - 1);
    };
    window.addEventListener('keydown', f);
    return () => window.removeEventListener('keydown', f);
  });

  if (result) {
    return (
      <div class="page">
        <Header backTo={`/lesson/${id}`} title={`Тест: ${lesson.title}`} />
        <Card tone={result.passed ? 'green' : 'red'} class="quiz-result">
          <Emoji name={result.percent === 100 ? 'trophy' : result.passed ? 'party' : 'muscle'} size={56} />
          <h2>{result.correct} из {quiz.length} · {result.percent}%</h2>
          <p>{result.passed ? 'Тест пройден, урок засчитан.' : `Для прохождения нужно ${Xp.PASS_PERCENT}%. Повторите теорию и попробуйте ещё раз.`}</p>
          <div class="row gap wrap center">
            {result.passed && next && <Button onClick={() => go(`/lesson/${next.id}`)}>Следующий урок</Button>}
            <Button kind="ghost" onClick={() => { setI(0); setAnswers([]); setResult(null); }}>Пройти ещё раз</Button>
            <Button kind="ghost" onClick={() => go(`/lesson/${id}/theory`)}>К теории</Button>
          </div>
        </Card>
        <h3>Разбор ответов</h3>
        {quiz.map((qq, k) => <QuizReview q={qq} a={result.all[k]} n={k + 1} />)}
        {result.wrong.size > 0 && <p class="muted">Вопросы с ошибками добавлены в «Повторение» — они вернутся завтра.</p>}
      </div>
    );
  }

  const correctNow = checked && isCorrect(q, current);
  return (
    <div class="page">
      <Header backTo={`/lesson/${id}`} title={`Тест: ${lesson.title}`} subtitle={`Вопрос ${i + 1} из ${quiz.length} · для прохождения нужно ${Xp.PASS_PERCENT}%`} />
      <ProgressBar value={i / quiz.length} />
      <Card class="quiz-card">
        <h2 class="question"><Inline text={q.question} /></h2>
        {q.code && <CodeBlock code={q.code} actions={false} />}
        {q.type === 'text' ? (
          <input class="text-answer mono" value={current ?? ''} disabled={checked} autofocus placeholder="Ваш ответ"
            onInput={(e) => setCurrent(e.currentTarget.value)} />
        ) : (
          <div class="options">
            {q.options.map((o, k) => {
              const cls = checked ? (k === q.correct ? 'opt-correct' : k === current ? 'opt-wrong' : '') : k === current ? 'opt-selected' : '';
              return (
                <button class={`option ${cls}`} disabled={checked} onClick={() => setCurrent(k)}>
                  <span class="opt-letter">{k + 1}</span> <span class="mono-ish"><Inline text={o} /></span>
                </button>
              );
            })}
          </div>
        )}
        {checked && (
          <div class={`explain ${correctNow ? 'ok' : 'err'}`}>
            <strong>{correctNow ? 'Верно!' : 'Неверно.'}</strong>{' '}
            {!correctNow && q.type === 'text' && <>Правильный ответ: <code class="inline-code">{q.answer}</code>. </>}
            <Inline text={q.explanation} />
          </div>
        )}
        <div class="row gap">
          <Button onClick={confirm} disabled={current === null || current === ''}>
            {!checked ? 'Ответить' : i + 1 < quiz.length ? 'Дальше' : 'Завершить тест'}
          </Button>
        </div>
      </Card>
      {history.length > 0 && (
        <div class="history">
          <h3>Прошлые попытки</h3>
          {history.map((h) => (
            <div class="row gap small">
              <Pill tone={h.correct * 100 / h.total >= Xp.PASS_PERCENT ? 'green' : 'red'}>{h.correct}/{h.total}</Pill>
              <span class="muted">{fmtDate(h.takenAt)}</span>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

function QuizReview({ q, a, n }) {
  const ok = isCorrect(q, a);
  return (
    <Card tone={ok ? undefined : 'red'} class="quiz-review">
      <div class="row gap"><strong>{ok ? '✓' : '✗'} {n}.</strong> <Inline text={q.question} /></div>
      {q.code && <CodeBlock code={q.code} actions={false} />}
      <div class="small">
        Ваш ответ: <span class="mono">{q.type === 'text' ? a || '—' : q.options[a] ?? '—'}</span>
        {!ok && <> · Правильно: <span class="mono">{q.type === 'text' ? q.answer : q.options[q.correct]}</span></>}
      </div>
      <div class="muted small"><Inline text={q.explanation} /></div>
    </Card>
  );
}
