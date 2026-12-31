// Вход через Google и файл прогресса на Google Диске.
//
// Своего сервера нет: приложение обращается к Google напрямую. Доступ запрашивается только
// к drive.appdata — скрытой папке, где лежат данные самого приложения. Остальные файлы
// на Диске человека приложению не видны.
//
// Вход идёт в обычном браузере (так требует Google): открывается страница входа, а ответ
// приходит на временный адрес http://127.0.0.1:<порт> этого же компьютера.
'use strict';

const crypto = require('node:crypto');
const fs = require('node:fs');
const http = require('node:http');
const path = require('node:path');

const SCOPE = 'https://www.googleapis.com/auth/drive.appdata';
const FILE_NAME = 'progress.json';
const LOGIN_TIMEOUT = 5 * 60 * 1000;
const REQUEST_TIMEOUT = 30 * 1000;
const ENDPOINTS = {
  auth: 'https://accounts.google.com/o/oauth2/v2/auth',
  token: 'https://oauth2.googleapis.com/token',
  drive: 'https://www.googleapis.com/drive/v3',
  upload: 'https://www.googleapis.com/upload/drive/v3',
};

const RELOGIN = 'Вход в Google устарел. Войдите ещё раз';
const b64url = (buf) => buf.toString('base64url');

class SyncError extends Error {
  constructor(message, code) {
    super(message);
    this.code = code; // 'login' — нужен повторный вход, 'offline' — нет связи, 'cancelled' — вход отменён
  }
}

const page = (title, text) => `<!doctype html><html lang="ru"><meta charset="utf-8"><title>Python Academy</title>
<body style="font:17px/1.5 system-ui,sans-serif;max-width:28em;margin:18vh auto;padding:0 1em;text-align:center">
<h1 style="font-size:1.5em">${title}</h1><p>${text}</p></body></html>`;

class GoogleSync {
  /**
   * @param {{client: {id: string, secret: string} | null, dir: string, fetch: Function, openUrl: Function,
   *   cipher?: {encrypt: (s: string) => string, decrypt: (s: string) => string} | null, endpoints?: object}} o
   */
  constructor(o) {
    this.client = o.client && o.client.id ? o.client : null;
    this.file = path.join(o.dir, 'google-sync.json');
    this.baseFile = path.join(o.dir, 'google-sync-base.json');
    this.fetch = o.fetch;
    this.openUrl = o.openUrl;
    this.cipher = o.cipher || null;
    this.urls = { ...ENDPOINTS, ...(o.endpoints || {}) };
    this.access = null; // { token, until }
    this.login = null;
    this.state = {};
    try {
      this.state = JSON.parse(fs.readFileSync(this.file, 'utf8'));
    } catch {
      /* ещё не входили */
    }
  }

  status() {
    return { configured: !!this.client, signedIn: !!this.state.token, email: this.state.email || '' };
  }

  // -------------------------------------------------------------- хранение

  write(file, data) {
    fs.mkdirSync(path.dirname(file), { recursive: true });
    fs.writeFileSync(`${file}.tmp`, JSON.stringify(data), { encoding: 'utf8', mode: 0o600 });
    fs.renameSync(`${file}.tmp`, file);
  }

  saveToken(token) {
    // Системное хранилище ключей есть не везде (например, Hyprland без gnome-keyring),
    // тогда ключ лежит в файле, который может читать только сам пользователь.
    this.state.token = this.cipher ? { enc: this.cipher.encrypt(token) } : { plain: token };
    this.write(this.file, this.state);
  }

  refreshToken() {
    const t = this.state.token;
    if (!t) return null;
    if (t.plain) return t.plain;
    try {
      return this.cipher ? this.cipher.decrypt(t.enc) : null;
    } catch {
      return null;
    }
  }

  /** Документ прошлой синхронизации. Подходит только к тем данным и аккаунту, с которыми был сохранён. */
  loadBase(rev) {
    try {
      const b = JSON.parse(fs.readFileSync(this.baseFile, 'utf8'));
      return rev && b.rev === rev && b.account === this.state.account ? b.doc : null;
    } catch {
      return null;
    }
  }

  saveBase(rev, doc) {
    this.write(this.baseFile, { rev, account: this.state.account, doc });
  }

  /** Забывает вход на этом компьютере. Доступ у Google не отзываем: он общий, и телефон вышел бы тоже. */
  signOut() {
    this.cancelLogin();
    this.access = null;
    this.state = {};
    fs.rmSync(this.file, { force: true });
  }

  // -------------------------------------------------------------- вход

  cancelLogin() {
    if (this.login) this.login.cancel();
  }

  async signIn() {
    if (!this.client) throw new SyncError('В этой сборке вход через Google не настроен');
    this.cancelLogin();
    const verifier = b64url(crypto.randomBytes(48));
    const { code, redirect } = await this.askCode(verifier);
    const t = await this.tokenRequest({ grant_type: 'authorization_code', code, code_verifier: verifier, redirect_uri: redirect });
    // На странице Google доступ можно не отметить галочкой — тогда сохранять прогресс некуда.
    if (!String(t.scope || '').split(' ').includes(SCOPE)) {
      throw new SyncError('Нет доступа к данным приложения на Диске. Войдите ещё раз и поставьте галочку на странице Google');
    }
    if (!t.refresh_token) throw new SyncError('Google не выдал постоянный доступ. Попробуйте войти ещё раз');
    this.remember(t);
    const { user } = await this.json(`${this.urls.drive}/about?fields=user(emailAddress,permissionId)`);
    this.state = { account: user.permissionId, email: user.emailAddress || '' };
    this.saveToken(t.refresh_token);
    return this.status();
  }

  askCode(verifier) {
    const state = b64url(crypto.randomBytes(24));
    return new Promise((resolve, reject) => {
      let redirect = '';
      const server = http.createServer((req, res) => {
        const url = new URL(req.url, 'http://127.0.0.1');
        if (url.pathname !== '/' || url.searchParams.get('state') !== state) {
          res.writeHead(404).end();
          return;
        }
        const code = url.searchParams.get('code');
        res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8', Connection: 'close' });
        res.end(code
          ? page('Почти готово', 'Вернитесь в Python Academy, вкладку можно закрыть.')
          : page('Вход отменён', 'Вернитесь в Python Academy и попробуйте ещё раз.'));
        if (code) finish(resolve, { code, redirect });
        else finish(reject, new SyncError('Вход отменён', 'cancelled'));
      });
      const finish = (fn, value) => {
        clearTimeout(timer);
        server.close();
        this.login = null;
        fn(value);
      };
      const timer = setTimeout(() => finish(reject, new SyncError('Время на вход вышло. Попробуйте ещё раз', 'cancelled')), LOGIN_TIMEOUT);
      this.login = { cancel: () => finish(reject, new SyncError('Вход отменён', 'cancelled')) };
      server.on('error', (e) => finish(reject, e));
      server.listen(0, '127.0.0.1', () => {
        redirect = `http://127.0.0.1:${server.address().port}`;
        const q = new URLSearchParams({
          client_id: this.client.id,
          redirect_uri: redirect,
          response_type: 'code',
          scope: SCOPE,
          state,
          code_challenge: b64url(crypto.createHash('sha256').update(verifier).digest()),
          code_challenge_method: 'S256',
          access_type: 'offline',
          prompt: 'consent select_account',
          hl: 'ru',
        });
        this.openUrl(`${this.urls.auth}?${q}`);
      });
    });
  }

  remember(t) {
    this.access = { token: t.access_token, until: Date.now() + (Number(t.expires_in) || 3600) * 1000 - 60000 };
  }

  async request(url, init = {}) {
    try {
      return await this.fetch(url, { ...init, signal: AbortSignal.timeout(REQUEST_TIMEOUT) });
    } catch {
      throw new SyncError('Нет связи с Google. Проверьте интернет', 'offline');
    }
  }

  async tokenRequest(params) {
    const body = new URLSearchParams({ client_id: this.client.id, ...params });
    // У приложений для компьютера этот «секрет» не секретный (так пишет сам Google):
    // он лежит внутри программы, а вход защищает PKCE. Но без него Google отвечает ошибкой.
    if (this.client.secret) body.set('client_secret', this.client.secret);
    const res = await this.request(this.urls.token, {
      method: 'POST',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body: body.toString(),
    });
    const data = await res.json().catch(() => ({}));
    if (res.ok) return data;
    if (data.error === 'invalid_grant') throw new SyncError(RELOGIN, 'login');
    throw new SyncError(`Google не принял вход: ${data.error_description || data.error || res.status}`);
  }

  async accessToken() {
    if (this.access && Date.now() < this.access.until) return this.access.token;
    const refresh = this.refreshToken();
    if (!refresh || !this.client) throw new SyncError(RELOGIN, 'login');
    this.remember(await this.tokenRequest({ grant_type: 'refresh_token', refresh_token: refresh }));
    return this.access.token;
  }

  // -------------------------------------------------------------- Диск

  async api(url, init = {}, retry = true) {
    const token = await this.accessToken();
    const res = await this.request(url, { ...init, headers: { ...(init.headers || {}), Authorization: `Bearer ${token}` } });
    if (res.status === 401 && retry) {
      this.access = null;
      return this.api(url, init, false);
    }
    if (!res.ok) {
      const e = await res.json().catch(() => null);
      const reason = e?.error?.message || res.status;
      if (res.status === 401) throw new SyncError(RELOGIN, 'login');
      throw new SyncError(`Google Диск: ${reason}`, res.status === 404 ? 'missing' : undefined);
    }
    return res;
  }

  async json(url, init) {
    return (await this.api(url, init)).json();
  }

  async list() {
    const q = new URLSearchParams({
      spaces: 'appDataFolder',
      q: `name = '${FILE_NAME}' and trashed = false`,
      orderBy: 'createdTime',
      fields: 'files(id,version)',
    });
    return (await this.json(`${this.urls.drive}/files?${q}`)).files || [];
  }

  /** Все файлы прогресса. Обычно он один; два бывает, если устройства впервые вошли одновременно. */
  async pull() {
    const files = await this.list();
    const texts = await Promise.all(files.map(async (f) => (await this.api(`${this.urls.drive}/files/${f.id}?alt=media`)).text()));
    return { files, texts };
  }

  /** Сохраняет документ. false — за это время файл изменило другое устройство, нужно объединить заново. */
  async push(text, files) {
    const now = await this.list();
    if (JSON.stringify(now) !== JSON.stringify(files)) return false;
    const init = { method: files.length ? 'PATCH' : 'POST' };
    if (files.length) {
      await this.api(`${this.urls.upload}/files/${files[0].id}?uploadType=media`, { ...init, headers: { 'Content-Type': 'application/json' }, body: text });
    } else {
      const mark = `pa-${crypto.randomBytes(12).toString('hex')}`;
      const meta = JSON.stringify({ name: FILE_NAME, parents: ['appDataFolder'] });
      await this.api(`${this.urls.upload}/files?uploadType=multipart`, {
        ...init,
        headers: { 'Content-Type': `multipart/related; boundary=${mark}` },
        body: `--${mark}\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n${meta}\r\n--${mark}\r\nContent-Type: application/json\r\n\r\n${text}\r\n--${mark}--`,
      });
    }
    for (const extra of files.slice(1)) await this.api(`${this.urls.drive}/files/${extra.id}`, { method: 'DELETE' });
    return true;
  }
}

module.exports = { GoogleSync, SyncError, SCOPE };
