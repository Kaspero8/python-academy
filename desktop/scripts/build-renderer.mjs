// Собирает интерфейс в dist/: app.js, app.css, шрифты, эмодзи и index.html.
import * as esbuild from 'esbuild';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const dist = path.join(root, 'dist');
fs.rmSync(dist, { recursive: true, force: true });
fs.mkdirSync(dist, { recursive: true });

await esbuild.build({
  entryPoints: { app: path.join(root, 'src', 'renderer', 'app.jsx') },
  bundle: true,
  outdir: dist,
  format: 'iife',
  target: 'chrome130',
  jsx: 'automatic',
  jsxImportSource: 'preact',
  minify: process.env.NODE_ENV !== 'development',
  sourcemap: false,
  legalComments: 'linked',
  loader: { '.woff2': 'file', '.woff': 'file' },
  assetNames: 'fonts/[name]-[hash]',
  logLevel: 'warning',
});

fs.copyFileSync(path.join(root, 'src', 'renderer', 'index.html'), path.join(dist, 'index.html'));
const emojiSrc = path.join(root, 'gen', 'emoji');
if (!fs.existsSync(emojiSrc)) throw new Error('Нет gen/emoji — сначала npm run prepare:content');
fs.cpSync(emojiSrc, path.join(dist, 'emoji'), { recursive: true });
const size = fs.readdirSync(dist, { recursive: true }).length;
console.log(`dist/ готов (${size} файлов)`);
