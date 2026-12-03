import { render } from 'preact';
import { useEffect } from 'preact/hooks';
import '@fontsource/inter/400.css';
import '@fontsource/inter/500.css';
import '@fontsource/inter/600.css';
import '@fontsource/inter/700.css';
import '@fontsource/jetbrains-mono/400.css';
import '@fontsource/jetbrains-mono/600.css';
import './styles.css';
import { app, boot, useApp, useRoute, go, startStudyTimer } from './state.js';
import { dueReviews } from './domain.js';
import { Icon, Emoji } from './ui.jsx';
import { Home } from './screens/home.jsx';
import { Course, Lesson } from './screens/course.jsx';
import { Task } from './screens/task.jsx';
import { Quiz } from './screens/quiz.jsx';
import { Notes, Review, Editor, Search, Profile, Settings, Onboarding } from './screens/more.jsx';

const NAV = [
  ['home', 'Главная', 'home'],
  ['course', 'Курс', 'book'],
  ['notes', 'Конспекты', 'notes'],
  ['review', 'Повторение', 'repeat'],
  ['editor', 'Редактор', 'code'],
  ['search', 'Поиск', 'search'],
  ['profile', 'Профиль', 'user'],
  ['settings', 'Настройки', 'settings'],
];
const SECTION = { lesson: 'course', task: 'course', quiz: 'course' };

function Shell() {
  useApp();
  const route = useRoute();
  useEffect(() => {
    document.querySelector('.content')?.scrollTo(0, 0);
  }, [route.name, route.params.join('/')]);
  useEffect(() => {
    const f = (e) => {
      // Масштаб и полный экран (строки меню на Windows/Linux нет, чтобы Alt её не открывал).
      if ((e.ctrlKey || e.metaKey) && !e.altKey && ['=', '+', 'Equal', 'NumpadAdd'].some((k) => e.key === k || e.code === k)) {
        e.preventDefault();
        return window.pa.zoom(1);
      }
      if ((e.ctrlKey || e.metaKey) && !e.altKey && (e.key === '-' || e.code === 'Minus' || e.code === 'NumpadSubtract')) {
        e.preventDefault();
        return window.pa.zoom(-1);
      }
      if ((e.ctrlKey || e.metaKey) && !e.altKey && (e.code === 'Digit0' || e.code === 'Numpad0')) {
        e.preventDefault();
        return window.pa.zoom(0);
      }
      if (e.key === 'F11') {
        e.preventDefault();
        return window.pa.toggleFullscreen();
      }
      if ((e.ctrlKey || e.metaKey) && (e.key === 'k' || e.key === 'K' || (e.key === 'f' && !e.target.closest?.('.cm-editor')))) {
        e.preventDefault();
        go('/search');
      }
    };
    window.addEventListener('keydown', f);
    return () => window.removeEventListener('keydown', f);
  }, []);

  if (app.error) return <pre class="fatal">Не удалось загрузить приложение:{'\n'}{app.error}</pre>;
  if (!app.ready) return <div class="loading"><Emoji name="snake" size={64} /></div>;
  if (!app.D.profile.onboarded) return <Onboarding />;

  const section = SECTION[route.name] || route.name;
  const due = dueReviews(app.D).length;
  let page;
  const [a, b] = route.params;
  switch (route.name) {
    case 'course': page = <Course />; break;
    case 'lesson': page = <Lesson id={a} tab={b} key={a} />; break;
    case 'task': page = <Task id={a} key={a} />; break;
    case 'quiz': page = <Quiz id={a} key={a} />; break;
    case 'notes': page = <Notes id={a} key={a || 'list'} />; break;
    case 'review': page = <Review />; break;
    case 'editor': page = <Editor />; break;
    case 'search': page = <Search q={route.query.get('q') || ''} />; break;
    case 'profile': page = <Profile />; break;
    case 'settings': page = <Settings />; break;
    default: page = <Home />;
  }
  return (
    <div class="shell">
      <nav class="sidebar" aria-label="Разделы">
        <div class="brand"><Emoji name="snake" size={28} /><span>Python Academy</span></div>
        {NAV.map(([k, label, icon]) => (
          <a href={`#/${k}`} class={`nav-item ${section === k ? 'active' : ''}`} title={label}>
            <Icon name={icon} />
            <span class="nav-label">{label}</span>
            {k === 'review' && due > 0 && <span class="badge">{due}</span>}
          </a>
        ))}
      </nav>
      <main class="content">{page}</main>
      <div class="toasts">
        {app.toasts.map((t) => (
          <div class="toast" key={t.id}>{t.emoji && <Emoji name={t.emoji} size={22} />}<span>{t.text}</span></div>
        ))}
      </div>
    </div>
  );
}

render(<Shell />, document.getElementById('root'));
boot();
startStudyTimer();
