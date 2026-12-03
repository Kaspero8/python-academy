// Общие элементы интерфейса.
import { useState, useRef, useEffect } from 'preact/hooks';
import { highlightPython } from './editor.jsx';
import { go } from './state.js';

export const Emoji = ({ name, size = 22, alt = '' }) => (
  <img class="emoji" src={`emoji/emoji_${name}.webp`} width={size} height={size} alt={alt} draggable={false} />
);

const ICONS = {
  home: 'M3 10.5 12 3l9 7.5V20a1 1 0 0 1-1 1h-5v-6h-6v6H4a1 1 0 0 1-1-1z',
  book: 'M4 4.5A2.5 2.5 0 0 1 6.5 2H20v17H6.5A2.5 2.5 0 0 0 4 21.5zM4 21.5A2.5 2.5 0 0 0 6.5 22H20M8 6h8M8 10h6',
  notes: 'M5 3h10l4 4v14H5zM14 3v5h5M8 12h8M8 16h6',
  code: 'm8 7-5 5 5 5M16 7l5 5-5 5M14 4l-4 16',
  user: 'M12 12a4.5 4.5 0 1 0 0-9 4.5 4.5 0 0 0 0 9zM3.5 21a8.5 8.5 0 0 1 17 0',
  settings:
    'M12 15a3 3 0 1 0 0-6 3 3 0 0 0 0 6zM19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.8-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.7 1.7 0 0 0-1.1-1.5 1.7 1.7 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.8 1.7 1.7 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1a1.7 1.7 0 0 0 1.5-1.1 1.7 1.7 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.8.3H9a1.7 1.7 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.8V9a1.7 1.7 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z',
  search: 'M11 18a7 7 0 1 0 0-14 7 7 0 0 0 0 14zM21 21l-4.3-4.3',
  repeat: 'M17 2l4 4-4 4M3 11V9a3 3 0 0 1 3-3h15M7 22l-4-4 4-4M21 13v2a3 3 0 0 1-3 3H3',
  back: 'M15 18l-6-6 6-6',
  play: 'M7 4v16l13-8z',
  stop: 'M6 6h12v12H6z',
  check: 'M4 12.5 9.5 18 20 6',
  copy: 'M9 9h11v11H9zM5 15H4V4h11v1',
  trash: 'M4 7h16M10 11v6M14 11v6M6 7l1 13h10l1-13M9 7V4h6v3',
  plus: 'M12 5v14M5 12h14',
  folder: 'M3 6a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z',
  print: 'M6 9V3h12v6M6 18H4v-7h16v7h-2M8 14h8v7H8z',
  external: 'M14 4h6v6M20 4l-9 9M18 14v6H4V6h6',
  lock: 'M6 11h12v10H6zM8 11V7a4 4 0 0 1 8 0v4',
};

export const Icon = ({ name, size = 20, stroke = 1.8 }) => (
  <svg class="icon" width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width={stroke} stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
    <path d={ICONS[name]} />
  </svg>
);

export const Card = ({ children, class: cls = '', onClick, tone }) => (
  <div class={`card ${tone ? `tone-${tone}` : ''} ${onClick ? 'clickable' : ''} ${cls}`} onClick={onClick} role={onClick ? 'button' : undefined} tabIndex={onClick ? 0 : undefined}
    onKeyDown={onClick ? (e) => (e.key === 'Enter' || e.key === ' ') && (e.preventDefault(), onClick()) : undefined}>
    {children}
  </div>
);

export const Button = ({ children, kind = 'primary', onClick, disabled, icon, title, small, type = 'button' }) => (
  <button type={type} class={`btn btn-${kind} ${small ? 'btn-small' : ''}`} onClick={onClick} disabled={disabled} title={title}>
    {icon && <Icon name={icon} size={small ? 16 : 18} />}
    {children && <span>{children}</span>}
  </button>
);

export const Pill = ({ children, tone = 'neutral' }) => <span class={`pill pill-${tone}`}>{children}</span>;

export const DifficultyPill = ({ d }) => (
  <Pill tone={d === 'easy' ? 'green' : d === 'medium' ? 'yellow' : 'red'}>{{ easy: 'Лёгкая', medium: 'Средняя', hard: 'Сложная' }[d] || d}</Pill>
);

export function ProgressRing({ value, size = 96, stroke = 9, label }) {
  const r = (size - stroke) / 2;
  const c = 2 * Math.PI * r;
  return (
    <div class="ring" style={{ width: size, height: size }}>
      <svg width={size} height={size}>
        <circle cx={size / 2} cy={size / 2} r={r} stroke="var(--track)" stroke-width={stroke} fill="none" />
        <circle cx={size / 2} cy={size / 2} r={r} stroke="var(--accent)" stroke-width={stroke} fill="none" stroke-linecap="round"
          stroke-dasharray={c} stroke-dashoffset={c * (1 - Math.max(0, Math.min(1, value)))} transform={`rotate(-90 ${size / 2} ${size / 2})`} />
      </svg>
      <span>{label}</span>
    </div>
  );
}

export const ProgressBar = ({ value, tone = 'accent' }) => (
  <div class="bar"><div class={`bar-fill bar-${tone}`} style={{ width: `${Math.round(Math.max(0, Math.min(1, value)) * 100)}%` }} /></div>
);

export const Header = ({ title, subtitle, backTo, actions }) => (
  <header class="page-header">
    {backTo !== undefined && (
      <button class="icon-btn" onClick={() => (backTo ? go(backTo) : history.back())} title="Назад" aria-label="Назад">
        <Icon name="back" />
      </button>
    )}
    <div class="page-title">
      <h1>{title}</h1>
      {subtitle && <p class="muted">{subtitle}</p>}
    </div>
    {actions && <div class="header-actions">{actions}</div>}
  </header>
);

// ------------------------------------------------------------------ разметка теории

function parseTheory(src) {
  const out = [];
  const lines = String(src || '').replace(/\r\n/g, '\n').split('\n');
  let para = [];
  const flush = () => {
    if (para.join('').trim()) out.push({ t: 'p', s: para.join(' ').trim() });
    para = [];
  };
  for (let i = 0; i < lines.length; i++) {
    const l = lines[i];
    if (l.trimStart().startsWith('```')) {
      flush();
      const code = [];
      i++;
      while (i < lines.length && !lines[i].trimStart().startsWith('```')) code.push(lines[i++]);
      out.push({ t: 'code', s: code.join('\n') });
    } else if (l.startsWith('## ')) {
      flush();
      out.push({ t: 'h', s: l.slice(3).trim() });
    } else if (l.startsWith('# ')) {
      flush();
      out.push({ t: 'h', s: l.slice(2).trim() });
    } else if (l.startsWith('- ')) {
      flush();
      out.push({ t: 'li', s: l.slice(2).trim() });
    } else if (l.startsWith('> ')) {
      flush();
      out.push({ t: 'tip', s: l.slice(2).trim() });
    } else if (l.startsWith('! ')) {
      flush();
      out.push({ t: 'warn', s: l.slice(2).trim() });
    } else if (!l.trim()) flush();
    else para.push(l.trim());
  }
  flush();
  return out;
}

/** **жирный** и `код` внутри строки. */
export function Inline({ text }) {
  const parts = [];
  const s = String(text || '');
  let i = 0;
  let buf = '';
  while (i < s.length) {
    if (s.startsWith('**', i)) {
      const e = s.indexOf('**', i + 2);
      if (e > 0) {
        if (buf) parts.push(buf), (buf = '');
        parts.push(<strong>{s.slice(i + 2, e)}</strong>);
        i = e + 2;
        continue;
      }
    }
    if (s[i] === '`') {
      const e = s.indexOf('`', i + 1);
      if (e > 0) {
        if (buf) parts.push(buf), (buf = '');
        parts.push(<code class="inline-code">{s.slice(i + 1, e)}</code>);
        i = e + 1;
        continue;
      }
    }
    buf += s[i++];
  }
  if (buf) parts.push(buf);
  return <>{parts}</>;
}

export function RichText({ src }) {
  const blocks = parseTheory(src);
  const out = [];
  let list = null;
  blocks.forEach((b, i) => {
    if (b.t === 'li') {
      if (!list) out.push((list = { t: 'ul', items: [] }));
      list.items.push(b.s);
      return;
    }
    list = null;
    out.push(b);
  });
  return (
    <div class="rich">
      {out.map((b, i) => {
        if (b.t === 'h') return <h3 key={i}>{b.s}</h3>;
        if (b.t === 'p') return <p key={i}><Inline text={b.s} /></p>;
        if (b.t === 'ul') return <ul key={i}>{b.items.map((x, j) => <li key={j}><Inline text={x} /></li>)}</ul>;
        if (b.t === 'tip') return <div key={i} class="callout callout-tip"><Emoji name="bulb" size={20} /><div><Inline text={b.s} /></div></div>;
        if (b.t === 'warn') return <div key={i} class="callout callout-warn"><Emoji name="warning" size={20} /><div><Inline text={b.s} /></div></div>;
        return <CodeBlock key={i} code={b.s} />;
      })}
    </div>
  );
}

export function CodeBlock({ code, actions = true }) {
  const [copied, setCopied] = useState(false);
  const copy = () => {
    navigator.clipboard.writeText(code).then(() => {
      setCopied(true);
      setTimeout(() => setCopied(false), 1200);
    });
  };
  const openInEditor = () => {
    sessionStorage.setItem('pa.editor.incoming', code);
    go('/editor');
  };
  return (
    <div class="codeblock">
      <pre><code dangerouslySetInnerHTML={{ __html: highlightPython(code) }} /></pre>
      {actions && (
        <div class="codeblock-actions">
          <button class="mini" onClick={copy} title="Копировать">{copied ? 'Скопировано' : 'Копировать'}</button>
          <button class="mini" onClick={openInEditor} title="Открыть в редакторе">В редактор</button>
        </div>
      )}
    </div>
  );
}

// ------------------------------------------------------------------ консоль и ошибки

export function ErrorExplanation({ error }) {
  if (!error) return null;
  return (
    <div class="error-box">
      <div class="error-title"><Emoji name="warning" size={18} /> {error.type}{error.line ? ` · строка ${error.line}` : ''}</div>
      <p>{error.explanation}</p>
      {error.traceback && (
        <details>
          <summary>Подробности (traceback)</summary>
          <pre class="mono small">{error.traceback}</pre>
        </details>
      )}
    </div>
  );
}

/** Консоль: вывод программы, поле для input(), итог. */
export function Console({ py, emptyText = 'Нажмите «Запустить» (Ctrl+Enter), и здесь появится вывод программы.' }) {
  const [line, setLine] = useState('');
  const inputRef = useRef(null);
  const boxRef = useRef(null);
  const text = py.chunks.map((c) => c.s).join('');
  useEffect(() => {
    if (py.waiting && inputRef.current) inputRef.current.focus();
  }, [py.waiting]);
  useEffect(() => {
    if (boxRef.current) boxRef.current.scrollTop = boxRef.current.scrollHeight;
  }, [text, py.waiting]);
  const submit = (e) => {
    e.preventDefault();
    py.sendInput(line);
    setLine('');
  };
  const r = py.result;
  const showRun = py.mode === 'run' || r;
  return (
    <div class="console-wrap">
      <div class="console" ref={boxRef} aria-live="polite">
        {!showRun && <span class="muted">{emptyText}</span>}
        {showRun && <pre class="console-out">{text || (r ? <span class="muted">(вывода нет)</span> : '')}</pre>}
        {py.waiting && (
          <form class="console-input" onSubmit={submit}>
            <span class="prompt-mark">›</span>
            <input ref={inputRef} value={line} onInput={(e) => setLine(e.currentTarget.value)} placeholder="Программа ждёт ввод — напишите и нажмите Enter" spellcheck={false} />
          </form>
        )}
        {py.running && py.mode === 'run' && !py.waiting && <div class="muted small running-dots">Выполняется…</div>}
      </div>
      {r && (
        <div class="console-status">
          {r.error?.type === 'StopExecution' ? <span class="muted">Остановлено</span> : r.error ? <span class="status-err">Ошибка</span> : <span class="status-ok">Готово</span>}
          <span class="muted small">{r.durationMs} мс</span>
        </div>
      )}
      {r && r.error && r.error.type !== 'StopExecution' && <ErrorExplanation error={r.error} />}
    </div>
  );
}

export function Modal({ title, children, onClose, actions }) {
  useEffect(() => {
    const f = (e) => e.key === 'Escape' && onClose();
    window.addEventListener('keydown', f);
    return () => window.removeEventListener('keydown', f);
  }, []);
  return (
    <div class="modal-backdrop" onClick={onClose}>
      <div class="modal" role="dialog" aria-modal="true" onClick={(e) => e.stopPropagation()}>
        <h2>{title}</h2>
        <div class="modal-body">{children}</div>
        <div class="modal-actions">{actions}</div>
      </div>
    </div>
  );
}

export const Empty = ({ emoji = 'seedling', title, text, children }) => (
  <div class="empty">
    <Emoji name={emoji} size={56} />
    <h3>{title}</h3>
    {text && <p class="muted">{text}</p>}
    {children}
  </div>
);

export const fmtMinutes = (sec) => {
  const m = Math.round(sec / 60);
  if (m < 60) return `${m} мин`;
  return `${Math.floor(m / 60)} ч ${m % 60} мин`;
};

export const fmtDate = (ms) => new Date(ms).toLocaleDateString('ru-RU', { day: 'numeric', month: 'long', year: 'numeric' });
