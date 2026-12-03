import { useState } from 'preact/hooks';
import { app, mutate, go, useApp } from '../state.js';
import { summary, dailyState, answerDaily, nextMilestone, daysWord, dueReviews } from '../domain.js';
import { Card, Button, Emoji, ProgressRing, ProgressBar, Pill, CodeBlock, Inline } from '../ui.jsx';

export function Home() {
  useApp();
  const { course, D } = app;
  const s = summary(course, D);
  const daily = dailyState(course, D);
  const level = course.levels.find((l) => l.id === s.currentLesson.levelId);
  const [lvDone, lvTotal] = s.levelProgress(level.id);
  const goalSec = (D.profile.goalMin || 20) * 60;
  const studied = s.todayStats.studySeconds || 0;
  const due = dueReviews(D).length;
  const st = s.streak;
  const hello = D.profile.name ? `Привет, ${D.profile.name}!` : 'Привет!';
  const next = nextMilestone(st.current);

  const streakText = {
    none: 'Решите первую задачу, чтобы начать серию',
    done: 'Сегодня уже засчитано — так держать!',
    risk: 'Позанимайтесь сегодня, чтобы не прервать серию',
    broken: 'Серия прервалась. Начните новую сегодня',
  }[st.status];

  return (
    <div class="page">
      <h1 class="hello">{hello} <Emoji name="wave" size={34} /></h1>
      {app.update?.available && <UpdateCard u={app.update} />}
      <div class="grid-home">
        <Card tone="accent" class="hero">
          <div class="hero-row">
            <ProgressRing value={s.percent / 100} label={`${s.percent}%`} />
            <div class="hero-text">
              <div class="eyebrow">Уровень {level.id} из {course.levels.length} · {lvDone}/{lvTotal} уроков</div>
              <h2>{level.title}</h2>
              <p>{s.allDone ? 'Весь курс пройден! Повторяйте и решайте задачи.' : <>Сейчас: {s.currentLesson.title}</>}</p>
            </div>
          </div>
          <Button onClick={() => go(`/lesson/${s.currentLesson.id}`)}>
            {s.lessonsCompleted === 0 && !D.lessons[s.currentLesson.id] ? 'Начать обучение' : 'Продолжить'}
          </Button>
        </Card>

        <Card class="streak-card">
          <div class="row gap">
            <Emoji name={st.status === 'broken' ? 'ice' : 'fire'} size={48} />
            <div>
              <h2 class="big">{st.current} {daysWord(st.current)} подряд</h2>
              <div>Рекорд: {st.longest} · заморозок: {D.freezes}</div>
              <div class="muted small">{streakText}</div>
              {next && st.current > 0 && <div class="muted small">До вехи {next}: {next - st.current} {daysWord(next - st.current)}</div>}
            </div>
          </div>
        </Card>

        <Card>
          <h3>Цель на сегодня</h3>
          <div class="goal-num">{Math.min(Math.round(studied / 60), 999)} из {D.profile.goalMin} мин</div>
          <ProgressBar value={studied / goalSec} />
          <div class="muted small mt">
            Сегодня: уроков {s.todayStats.lessons}, задач {s.todayStats.tasks}, тестов {s.todayStats.quizzes}
          </div>
        </Card>

        <Card tone="yellow">
          <h3><Emoji name="star" size={22} /> Задание дня</h3>
          <h2>{daily.task.title}</h2>
          <p class="muted">Из урока «{daily.taskLesson?.title}»</p>
          {daily.entry.taskSolved ? (
            <div class="row gap"><Emoji name="check" size={20} /> Выполнено. Завтра будет новое.</div>
          ) : (
            <Button kind="yellow" onClick={() => go(`/task/${daily.task.id}`)}>Решить задание дня</Button>
          )}
        </Card>

        <DailyQuestion daily={daily} />

        {due > 0 && (
          <Card onClick={() => go('/review')} tone="red">
            <h3><Emoji name="brain" size={22} /> Повторение ошибок</h3>
            <p>Сегодня к повторению: {due}. Ошибки закрепляются через 1, 3 и 7 дней.</p>
          </Card>
        )}

        <Card onClick={() => go('/editor')}>
          <h3><Emoji name="laptop" size={22} /> Редактор</h3>
          <p class="muted">Пишите и запускайте свои программы — настоящий Python {app.python?.version || '3.13'} уже внутри приложения.</p>
        </Card>
      </div>
    </div>
  );
}

function DailyQuestion({ daily }) {
  const { course } = app;
  const q = daily.question;
  const e = daily.entry;
  const answered = e.chosen !== null;
  return (
    <Card>
      <h3><Emoji name="question" size={22} /> Вопрос дня</h3>
      <p class="muted small">Из урока «{daily.lesson.title}»</p>
      <p><Inline text={q.question} /></p>
      {q.code && <CodeBlock code={q.code} actions={false} />}
      <div class="options">
        {daily.options.map(([orig, text], i) => {
          const cls = answered ? (orig === q.correct ? 'opt-correct' : orig === e.chosen ? 'opt-wrong' : '') : '';
          return (
            <button class={`option ${cls}`} disabled={answered} onClick={() => mutate((D) => answerDaily(course, D, orig))}>
              <span class="opt-letter">{'ABC'[i]}</span> <span class="mono-ish">{text}</span>
            </button>
          );
        })}
      </div>
      {answered && (
        <p class={e.correct ? 'ok-text' : 'err-text'}>
          {e.correct ? 'Верно! +5 XP. ' : 'Не совсем. '}
          <span class="muted"><Inline text={q.explanation} /></span>
        </p>
      )}
      {answered && <Pill>Новый вопрос — завтра</Pill>}
    </Card>
  );
}

function UpdateCard({ u }) {
  const [copied, setCopied] = useState(false);
  const cmd = u.kind === 'pacman' && u.file
    ? `cd ~/Downloads && curl -LO ${u.url} && sudo pacman -U ${u.file}`
    : u.kind === 'deb' && u.file
      ? `cd ~/Downloads && curl -LO ${u.url} && sudo apt install ./${u.file}`
      : null;
  const copy = () => navigator.clipboard.writeText(cmd).then(() => { setCopied(true); setTimeout(() => setCopied(false), 1500); });
  return (
    <Card tone="green" class="update-card">
      <h3><Emoji name="sparkles" size={22} /> Вышла новая версия {u.latest}</h3>
      <p>У вас {u.current}. Прогресс и программы сохранятся — они хранятся отдельно от приложения.</p>
      {cmd ? (
        <>
          <p>Вставьте в терминал (Super + Enter) — команда скачает и установит обновление:</p>
          <pre class="mono update-cmd">{cmd}</pre>
          <div class="row gap wrap">
            <Button onClick={copy}>{copied ? 'Скопировано' : 'Скопировать команду'}</Button>
            <Button kind="ghost" onClick={() => window.pa.openExternal(u.page)}>Что нового</Button>
          </div>
        </>
      ) : (
        <div class="row gap wrap">
          <Button onClick={() => window.pa.openExternal(u.url)}>Скачать {u.file || 'обновление'}</Button>
          <Button kind="ghost" onClick={() => window.pa.openExternal(u.page)}>Что нового</Button>
        </div>
      )}
    </Card>
  );
}
