// Редактор кода (CodeMirror 6) и статическая подсветка для блоков кода.
import { useEffect, useRef } from 'preact/hooks';
import { EditorView, basicSetup } from 'codemirror';
import { EditorState, Compartment, StateEffect, StateField, Prec } from '@codemirror/state';
import { keymap, Decoration } from '@codemirror/view';
import { indentWithTab } from '@codemirror/commands';
import { indentUnit } from '@codemirror/language';
import { python, pythonLanguage } from '@codemirror/lang-python';
import { oneDark } from '@codemirror/theme-one-dark';
import { highlightCode, classHighlighter } from '@lezer/highlight';

const lightTheme = EditorView.theme({
  '&': { backgroundColor: 'var(--code-bg)', color: 'var(--text)' },
  '.cm-gutters': { backgroundColor: 'var(--code-bg)', color: 'var(--muted)', border: 'none' },
  '.cm-activeLine, .cm-activeLineGutter': { backgroundColor: 'var(--code-active)' },
});

const setErrorLine = StateEffect.define();
const errorLineField = StateField.define({
  create: () => Decoration.none,
  update(deco, tr) {
    deco = deco.map(tr.changes);
    for (const e of tr.effects) {
      if (e.is(setErrorLine)) {
        const n = e.value;
        if (!n || n < 1 || n > tr.state.doc.lines) deco = Decoration.none;
        else deco = Decoration.set([Decoration.line({ class: 'cm-error-line' }).range(tr.state.doc.line(n).from)]);
      }
    }
    if (tr.docChanged) deco = Decoration.none;
    return deco;
  },
  provide: (f) => EditorView.decorations.from(f),
});

/**
 * value — начальный текст (меняется снаружи через key или resetToken),
 * onChange(text), onRun() — Ctrl/Cmd+Enter, dark — тёмная тема, errorLine — строка ошибки.
 */
export function CodeEditor({ value, onChange, onRun, dark, errorLine, fontSize = 15, minHeight = 220, resetToken, autofocus }) {
  const host = useRef(null);
  const view = useRef(null);
  const themeComp = useRef(new Compartment());
  const cb = useRef({ onChange, onRun });
  cb.current = { onChange, onRun };

  useEffect(() => {
    const state = EditorState.create({
      doc: value || '',
      extensions: [
        basicSetup,
        python(),
        indentUnit.of('    '),
        EditorState.tabSize.of(4),
        // Prec.highest: иначе Ctrl+Enter перехватывает стандартная «вставить пустую строку».
        Prec.highest(
          keymap.of([
            { key: 'Mod-Enter', run: () => (cb.current.onRun && cb.current.onRun(), true) },
            { key: 'Shift-Enter', run: () => (cb.current.onRun && cb.current.onRun(), true) },
          ]),
        ),
        keymap.of([indentWithTab]),
        themeComp.current.of(dark ? oneDark : lightTheme),
        errorLineField,
        EditorView.updateListener.of((u) => {
          if (u.docChanged && cb.current.onChange) cb.current.onChange(u.state.doc.toString());
        }),
        EditorView.contentAttributes.of({ spellcheck: 'false', autocorrect: 'off', autocapitalize: 'off', 'aria-label': 'Редактор кода' }),
      ],
    });
    view.current = new EditorView({ state, parent: host.current });
    if (autofocus) view.current.focus();
    return () => view.current.destroy();
  }, []);

  useEffect(() => {
    const v = view.current;
    if (v && resetToken !== undefined && v.state.doc.toString() !== value) {
      v.dispatch({ changes: { from: 0, to: v.state.doc.length, insert: value || '' } });
    }
  }, [resetToken]);

  useEffect(() => {
    view.current?.dispatch({ effects: themeComp.current.reconfigure(dark ? oneDark : lightTheme) });
  }, [dark]);

  useEffect(() => {
    view.current?.dispatch({ effects: setErrorLine.of(errorLine || 0) });
  }, [errorLine]);

  return <div class="editor" ref={host} style={{ '--editor-font': `${fontSize}px`, minHeight: `${minHeight}px` }} />;
}

const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

/** HTML с подсветкой Python для блоков «только чтение». */
export function highlightPython(code) {
  let html = '';
  try {
    const tree = pythonLanguage.parser.parse(code);
    highlightCode(
      code,
      tree,
      classHighlighter,
      (text, classes) => {
        html += classes ? `<span class="${classes}">${esc(text)}</span>` : esc(text);
      },
      () => {
        html += '\n';
      },
    );
  } catch {
    html = esc(code);
  }
  return html;
}
