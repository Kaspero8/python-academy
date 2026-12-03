// Копирует общий с Android-версией контент: курс, исполнитель pa_runner.py и эмодзи.
// Источник один — app/src/main/..., поэтому курс и проверки на всех платформах одинаковые.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const desktop = path.resolve(here, '..');
const app = path.resolve(desktop, '..', 'app', 'src', 'main');
const gen = path.join(desktop, 'gen');

fs.rmSync(gen, { recursive: true, force: true });
const copyDir = (from, to, filter = () => true) => {
  fs.mkdirSync(to, { recursive: true });
  for (const f of fs.readdirSync(from)) if (filter(f)) fs.copyFileSync(path.join(from, f), path.join(to, f));
};
copyDir(path.join(app, 'assets', 'course'), path.join(gen, 'course'), (f) => f.endsWith('.json'));
copyDir(path.join(app, 'python'), path.join(gen, 'python'), (f) => f.endsWith('.py'));
fs.copyFileSync(path.join(desktop, 'python', 'pa_host.py'), path.join(gen, 'python', 'pa_host.py'));
copyDir(path.join(app, 'res', 'drawable-nodpi'), path.join(gen, 'emoji'), (f) => f.startsWith('emoji_') && f.endsWith('.webp'));

const index = JSON.parse(fs.readFileSync(path.join(gen, 'course', 'index.json'), 'utf8'));
console.log(`Курс v${index.version}: уровней ${index.levels.length}; исполнитель и эмодзи скопированы в gen/`);
