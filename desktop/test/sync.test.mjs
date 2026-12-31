// Синхронизация: правила слияния, перевод данных в документ и обратно, обмен с (поддельным) Google.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import http from 'node:http';
import os from 'node:os';
import path from 'node:path';
import { createRequire } from 'node:module';
import { fileURLToPath, pathToFileURL } from 'node:url';
import * as esbuild from 'esbuild';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const load = async (name) => {
  const out = path.join(root, 'test', `.${name}.mjs`);
  await esbuild.build({ entryPoints: [path.join(root, 'src', 'renderer', `${name}.js`)], outfile: out, format: 'esm', bundle: true, logLevel: 'error' });
  const m = await import(pathToFileURL(out).href);
  fs.rmSync(out);
  return m;
};
const m = await load('sync-merge');
const d = await load('domain');
const { runSync } = await load('sync');
const { GoogleSync, SCOPE } = createRequire(import.meta.url)('../src/main/google.js');

const doc = (x) => (x ? { ...m.emptyDoc(), ...x } : null);
const cases = JSON.parse(fs.readFileSync(path.join(root, '..', 'tools', 'sync-fixtures', 'merge.json'), 'utf8'));
for (const c of cases) {
  test(`слияние: ${c.name}`, () => {
    const got = m.merge(doc(c.base), doc(c.local), doc(c.remote));
    assert.deepEqual(got, doc(c.expected));
    // Повторная синхронизация без изменений ничего не меняет.
    assert.deepEqual(m.merge(got, got, got), got);
  });
}

const index = JSON.parse(fs.readFileSync(path.join(root, 'gen', 'course', 'index.json'), 'utf8'));
const course = d.indexCourse({ version: index.version, levels: index.levels.map((l) => JSON.parse(fs.readFileSync(path.join(root, 'gen', 'course', l.file), 'utf8'))) });
const [L1, L2] = course.lessons;
const passLesson = (D, l) => d.submitQuiz(course, D, l, l.quiz.length, l.quiz.length, l.quiz.map(() => 0), new Set());
const solve = (D, t) => d.recordAttempt(course, D, t.id, t.solution || 'x', true);

test('документ и обратно: данные не меняются', () => {
  const D = d.emptyData();
  passLesson(D, L1);
  solve(D, L1.tasks[0]);
  d.recordSolutionShown(D, L1.tasks[1].id, L1.id);
  d.markNoteRewritten(course, D, L1);
  d.dailyState(course, D);
  D.programs.push({ id: 4, name: 'Моя', code: 'print(1)', createdAt: 100, updatedAt: 200 });
  const a = m.toDoc(D);
  assert.deepEqual(m.toDoc(m.applyDoc(D, a)), a);
  assert.deepEqual(m.toDoc(m.applyDoc(d.emptyData(), a)), a);
  assert.equal(D.programs[0].id, 4);
});

test('восстановление из копии: сброс и удаление программ его не стирают', () => {
  const old = { ...d.emptyData(), resetAt: 500, deletedPrograms: { 100: 200 } };
  const copy = { ...d.emptyData(), programs: [{ id: 1, name: 'Моя', code: '1', createdAt: 100, updatedAt: 200 }] };
  solve(copy, L1.tasks[0]);
  const cloud = { ...m.emptyDoc(), resetAt: 500, deletedPrograms: { 100: 200 } };
  const r = m.merge(null, m.toDoc(m.keepRestored(copy, old)), cloud);
  assert.ok(r.tasks[L1.tasks[0].id].solved);
  assert.ok(r.programs[100]);
});

// ------------------------------------------------------------------ поддельный Google

function fakeGoogle() {
  const g = { files: [], valid: new Set(['r1']), offline: false, n: 0, beforePush: null };
  const server = http.createServer(async (req, res) => {
    const chunks = [];
    for await (const c of req) chunks.push(c);
    const body = Buffer.concat(chunks).toString('utf8');
    const url = new URL(req.url, 'http://x');
    const send = (code, x) => {
      res.writeHead(code, { 'Content-Type': 'application/json' });
      res.end(typeof x === 'string' ? x : JSON.stringify(x));
    };
    if (url.pathname === '/token') {
      const p = new URLSearchParams(body);
      if (p.get('client_secret') !== 'secret') return send(400, { error: 'invalid_request' });
      if (p.get('grant_type') === 'refresh_token') return g.valid.has(p.get('refresh_token')) ? send(200, { access_token: 'a', expires_in: 3600 }) : send(400, { error: 'invalid_grant' });
      return p.get('code') === 'good' && p.get('code_verifier') ? send(200, { access_token: 'a', expires_in: 3600, refresh_token: 'r1', scope: g.scope ?? SCOPE }) : send(400, { error: 'invalid_grant' });
    }
    if (req.headers.authorization !== 'Bearer a') return send(401, { error: { message: 'no' } });
    if (url.pathname === '/drive/about') return send(200, { user: { emailAddress: 'me@example.com', permissionId: '42' } });
    if (url.pathname === '/drive/files') return send(200, { files: g.files.map(({ id, version }) => ({ id, version: String(version) })) });
    const id = url.pathname.split('/').pop();
    const f = g.files.find((x) => x.id === id);
    if (req.method === 'GET') return f ? send(200, f.text) : send(404, { error: { message: 'missing' } });
    if (req.method === 'DELETE') {
      g.files = g.files.filter((x) => x !== f);
      res.writeHead(204).end();
      return;
    }
    if (req.method === 'PATCH') Object.assign(f, { text: body, version: f.version + 1 });
    else {
      assert.match(body, /"parents":\["appDataFolder"\]/);
      g.files.push({ id: `f${++g.n}`, version: 1, text: body.split('\r\n\r\n')[2].split('\r\n--')[0] });
    }
    send(200, {});
  });
  return new Promise((resolve) => server.listen(0, '127.0.0.1', () => {
    const base = `http://127.0.0.1:${server.address().port}`;
    g.endpoints = { auth: `${base}/auth`, token: `${base}/token`, drive: `${base}/drive`, upload: `${base}/upload` };
    g.close = () => new Promise((r) => { server.closeAllConnections(); server.close(r); });
    resolve(g);
  }));
}

/** Устройство: свои данные, своя папка, тот же аккаунт. answer — что «нажал» человек на странице Google. */
function device(g, D = d.emptyData(), answer = 'code=good') {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'pa-sync-'));
  const google = new GoogleSync({
    client: { id: 'id', secret: 'secret' }, dir, endpoints: g.endpoints,
    fetch: (u, i) => (g.offline ? Promise.reject(new Error('offline')) : fetch(u, i)),
    openUrl: (u) => {
      const q = new URL(u).searchParams;
      assert.equal(q.get('code_challenge_method'), 'S256');
      assert.equal(q.get('scope'), SCOPE);
      fetch(`${q.get('redirect_uri')}/?state=${q.get('state')}&${answer}`).then((r) => r.text());
    },
  });
  return { D, dir, google, sync: () => runSync(google, () => D, async () => {}) };
}

test('два устройства: прогресс становится общим, программы удаляются на обоих', async () => {
  const g = await fakeGoogle();
  const pc = device(g);
  const phone = device(g);
  assert.equal((await pc.google.signIn()).email, 'me@example.com');
  await phone.google.signIn();
  passLesson(pc.D, L1);
  pc.D.programs.push({ id: 1, name: 'Моя', code: 'print(1)', createdAt: 100, updatedAt: 200 });
  passLesson(phone.D, L2);
  await pc.sync();
  await phone.sync();
  await pc.sync();
  for (const x of [pc, phone]) {
    assert.ok(x.D.lessons[L1.id].completed && x.D.lessons[L2.id].completed);
    assert.equal(d.summary(course, x.D).lessonsCompleted, 2);
    assert.equal(x.D.programs.length, 1);
  }
  phone.D.programs = [];
  solve(phone.D, L1.tasks[0]);
  await phone.sync();
  await pc.sync();
  assert.equal(pc.D.programs.length, 0);
  assert.ok(pc.D.tasks[L1.tasks[0].id].solved);
  assert.equal(g.files.length, 1);
  const v = g.files[0].version;
  await phone.sync();
  await pc.sync();
  assert.equal(g.files[0].version, v, 'без изменений файл не перезаписывается');
  await g.close();
});

test('файл изменили во время синхронизации — объединяем заново; изменения во время отправки не теряются', async () => {
  const g = await fakeGoogle();
  const a = device(g);
  const b = device(g);
  await a.google.signIn();
  await b.google.signIn();
  await a.sync();
  solve(a.D, L1.tasks[0]);
  solve(b.D, L1.tasks[1]);
  const push = a.google.push.bind(a.google);
  let first = true;
  a.google.push = async (text, files) => {
    if (first) {
      first = false;
      await b.sync();
      solve(a.D, L2.tasks[0]);
    }
    return push(text, files);
  };
  await a.sync();
  const all = [L1.tasks[0], L1.tasks[1], L2.tasks[0]];
  assert.ok(all.every((t) => a.D.tasks[t.id].solved));
  await b.sync();
  assert.ok(all.every((t) => b.D.tasks[t.id].solved));
  await g.close();
});

test('два файла прогресса объединяются в один', async () => {
  const g = await fakeGoogle();
  const mk = (t) => { const D = d.emptyData(); solve(D, t); return JSON.stringify(m.toDoc(D)); };
  g.files.push({ id: 'x', version: 1, text: mk(L1.tasks[0]) }, { id: 'y', version: 1, text: mk(L1.tasks[1]) });
  const a = device(g);
  await a.google.signIn();
  await a.sync();
  assert.equal(g.files.length, 1);
  assert.ok(a.D.tasks[L1.tasks[0].id].solved && a.D.tasks[L1.tasks[1].id].solved);
  await g.close();
});

test('ошибки: нет связи, вход отозван, доступ не разрешён, файл новой версии', async () => {
  const g = await fakeGoogle();
  const a = device(g);
  await a.google.signIn();
  solve(a.D, L1.tasks[0]);
  g.offline = true;
  await assert.rejects(a.sync(), { code: 'offline' });
  g.offline = false;
  g.valid.clear();
  a.google.access = null;
  await assert.rejects(a.sync(), { code: 'login' });
  assert.ok(a.D.tasks[L1.tasks[0].id].solved);
  await assert.rejects(device(g, d.emptyData(), 'error=access_denied').google.signIn(), { code: 'cancelled' });
  g.scope = 'openid';
  const denied = device(g);
  await assert.rejects(denied.google.signIn(), /галочку/);
  assert.equal(denied.google.status().signedIn, false);
  g.scope = SCOPE;
  g.files = [{ id: 'z', version: 1, text: JSON.stringify({ ...m.emptyDoc(), v: 99 }) }];
  const b = device(g);
  await b.google.signIn();
  await assert.rejects(b.sync(), /Обновите/);
  assert.equal(g.files[0].version, 1);
  await g.close();
});
