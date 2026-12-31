// Python Academy для компьютера — главный процесс Electron.
'use strict';

const { app, BrowserWindow, ipcMain, shell, dialog, nativeTheme, Menu, net, safeStorage } = require('electron');
const fs = require('node:fs');
const path = require('node:path');
const { PythonEngine, findPython } = require('./python');
const { JsonStore } = require('./store');
const { GoogleSync } = require('./google');

// ---------------------------------------------------------------- Linux / Wayland
if (process.platform === 'linux') {
  // Hyprland, Sway, GNOME и KDE на Wayland: Electron сам выбирает Wayland, если он есть,
  // иначе работает через X11/XWayland. Ввод текста через fcitx5/ibus на Wayland
  // требует text-input-v3 (так настроены браузеры в Omarchy).
  app.commandLine.appendSwitch('ozone-platform-hint', 'auto');
  const wayland = process.env.XDG_SESSION_TYPE === 'wayland' || !!process.env.WAYLAND_DISPLAY;
  if (wayland && !process.env.PA_NO_WAYLAND_IME) {
    app.commandLine.appendSwitch('enable-wayland-ime');
    app.commandLine.appendSwitch('wayland-text-input-version', '3');
  }
  // AppImage не может выставить SUID для chrome-sandbox, а в Ubuntu 24.04+ AppArmor
  // запрещает user namespaces — без этого флага AppImage там не запускается.
  // Приложение показывает только собственные локальные страницы.
  if (process.env.APPIMAGE) app.commandLine.appendSwitch('no-sandbox');
}

app.setName('Python Academy');
// Отдельная папка данных (для автотестов и «переносной» установки).
if (process.env.PA_USERDATA) app.setPath('userData', path.resolve(process.env.PA_USERDATA));
if (process.platform === 'win32') app.setAppUserModelId('com.pythonacademy.desktop');

const gotLock = app.requestSingleInstanceLock();
if (!gotLock) app.quit();

const resources = app.isPackaged ? process.resourcesPath : path.join(__dirname, '..', '..', 'gen');
const courseDir = path.join(resources, 'course');
const runnerDir = path.join(resources, app.isPackaged ? 'runner' : 'python');

let win = null;
let store = null;
let engine = null;
let google = null;
let quitting = false;
let closing = false; // окно ждёт последней синхронизации перед закрытием

function createWindow() {
  const settings = store.get().settings || {};
  const theme = settings.theme || 'system';
  nativeTheme.themeSource = theme;
  const bounds = store.get().window || {};
  win = new BrowserWindow({
    width: bounds.width || 1200,
    height: bounds.height || 800,
    x: bounds.x,
    y: bounds.y,
    minWidth: 380,
    minHeight: 480,
    title: 'Python Academy',
    backgroundColor: nativeTheme.shouldUseDarkColors ? '#0b0b0d' : '#f5f5f7',
    icon: path.join(__dirname, '..', '..', 'assets', 'icon.png'),
    show: false,
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      contextIsolation: true,
      nodeIntegration: false,
      sandbox: true,
      spellcheck: false,
    },
  });
  if (bounds.maximized) win.maximize();
  if (process.platform !== 'darwin') {
    win.setMenuBarVisibility(false);
  }
  win.once('ready-to-show', () => win.show());
  win.loadFile(path.join(__dirname, '..', '..', 'dist', 'index.html'));

  // Внешние ссылки (документация Python) — в браузере системы, не внутри приложения.
  win.webContents.setWindowOpenHandler(({ url }) => {
    if (/^https:\/\//.test(url)) shell.openExternal(url);
    return { action: 'deny' };
  });
  win.webContents.on('will-navigate', (e, url) => {
    if (!url.startsWith('file://')) {
      e.preventDefault();
      if (/^https:\/\//.test(url)) shell.openExternal(url);
    }
  });

  const saveBounds = () => {
    if (!win || win.isDestroyed()) return;
    const b = win.getNormalBounds();
    store.update((s) => ({ ...s, window: { ...b, maximized: win.isMaximized() } }));
  };
  win.on('close', (e) => {
    saveBounds();
    // Последние решённые задачи отправляем на Диск перед выходом, но не дольше нескольких секунд.
    if (closing || !google.status().signedIn) return;
    e.preventDefault();
    closing = true;
    win.hide();
    win.webContents.send('sync:beforeClose');
    setTimeout(finishClose, 8000);
  });
  win.on('closed', () => {
    engine.stopAll();
    win = null;
    closing = false;
    if (quitting) app.quit();
  });
}

function finishClose() {
  if (closing && win && !win.isDestroyed()) win.close();
}

/** Ответ для интерфейса: ошибка передаётся данными, чтобы не терялся её вид (нет связи, нужен вход). */
const answer = (fn) => async (_e, ...args) => {
  try {
    return { value: await fn(...args) };
  } catch (e) {
    return { error: String(e?.message || e), code: e?.code || '' };
  }
};

function createGoogle() {
  let client = null;
  try {
    client = JSON.parse(fs.readFileSync(path.join(__dirname, '..', '..', 'dist', 'google-client.json'), 'utf8'));
  } catch {
    /* сборка без входа через Google (например, форк) */
  }
  // Проверка на поддельном Google без настоящего аккаунта — только при запуске из исходников.
  const endpoints = !app.isPackaged && process.env.PA_GOOGLE_ENDPOINTS ? JSON.parse(process.env.PA_GOOGLE_ENDPOINTS) : undefined;
  const encrypted = safeStorage.isEncryptionAvailable();
  return new GoogleSync({
    client,
    endpoints,
    dir: app.getPath('userData'),
    fetch: (url, init) => net.fetch(url, init),
    openUrl: (url) => shell.openExternal(url),
    cipher: encrypted
      ? {
          encrypt: (s) => safeStorage.encryptString(s).toString('base64'),
          decrypt: (s) => safeStorage.decryptString(Buffer.from(s, 'base64')),
        }
      : null,
  });
}

function buildMenu() {
  const isMac = process.platform === 'darwin';
  // Windows и Linux: без строки меню. Иначе Alt (в Omarchy язык переключается двойным Alt)
  // открывает меню «Файл / Правка / Вид». Копирование, вставка и отмена работают и без меню,
  // масштаб (Ctrl +/−/0) и полный экран (F11) обрабатывает интерфейс.
  if (!isMac) {
    Menu.setApplicationMenu(null);
    return;
  }
  const template = [
    ...(isMac ? [{ role: 'appMenu' }] : []),
    {
      label: 'Файл',
      submenu: [isMac ? { role: 'close', label: 'Закрыть окно' } : { role: 'quit', label: 'Выход' }],
    },
    {
      label: 'Правка',
      submenu: [
        { role: 'undo', label: 'Отменить' },
        { role: 'redo', label: 'Повторить' },
        { type: 'separator' },
        { role: 'cut', label: 'Вырезать' },
        { role: 'copy', label: 'Копировать' },
        { role: 'paste', label: 'Вставить' },
        { role: 'selectAll', label: 'Выделить всё' },
      ],
    },
    {
      label: 'Вид',
      submenu: [
        { role: 'zoomIn', label: 'Крупнее' },
        { role: 'zoomOut', label: 'Мельче' },
        { role: 'resetZoom', label: 'Обычный размер' },
        { type: 'separator' },
        { role: 'togglefullscreen', label: 'Во весь экран' },
        ...(app.isPackaged ? [] : [{ role: 'toggleDevTools' }]),
      ],
    },
  ];
  Menu.setApplicationMenu(Menu.buildFromTemplate(template));
}

function registerIpc() {
  ipcMain.handle('course:load', () => {
    const index = JSON.parse(fs.readFileSync(path.join(courseDir, 'index.json'), 'utf8'));
    const levels = index.levels.map((l) => JSON.parse(fs.readFileSync(path.join(courseDir, l.file), 'utf8')));
    return { version: index.version, levels };
  });

  ipcMain.handle('store:load', () => store.get().data || null);
  ipcMain.handle('store:save', (_e, data) => {
    store.update((s) => ({ ...s, data }));
    return true;
  });
  // То же, но сразу на диск: синхронизации важно, чтобы прогресс записался раньше её отметки.
  ipcMain.handle('store:saveNow', (_e, data) => {
    store.update((s) => ({ ...s, data }));
    store.flush();
    return true;
  });

  ipcMain.handle('sync:status', () => google.status());
  ipcMain.handle('sync:signIn', answer(async () => {
    const status = await google.signIn();
    if (win) {
      if (win.isMinimized()) win.restore();
      win.focus();
    }
    return status;
  }));
  ipcMain.handle('sync:cancelLogin', () => google.cancelLogin());
  ipcMain.handle('sync:signOut', () => {
    google.signOut();
    return google.status();
  });
  ipcMain.handle('sync:pull', answer(() => google.pull()));
  ipcMain.handle('sync:push', answer((text, files) => google.push(String(text), files)));
  ipcMain.handle('sync:loadBase', answer((rev) => google.loadBase(rev)));
  ipcMain.handle('sync:saveBase', answer((rev, doc) => google.saveBase(rev, doc)));
  ipcMain.on('sync:closed', finishClose);

  ipcMain.handle('settings:theme', (_e, theme) => {
    nativeTheme.themeSource = ['light', 'dark'].includes(theme) ? theme : 'system';
    store.update((s) => ({ ...s, settings: { ...(s.settings || {}), theme } }));
    return nativeTheme.shouldUseDarkColors;
  });

  ipcMain.handle('py:info', async () => ({
    version: await engine.probe(),
    path: engine.pythonPath,
    sandbox: engine.sandboxDir,
  }));
  ipcMain.handle('py:start', (e, request) => {
    const sender = e.sender;
    const allowed = ['run', 'check', 'syntax'];
    if (!request || !allowed.includes(request.mode)) throw new Error('bad request');
    const id = engine.start(
      {
        mode: request.mode,
        code: String(request.code || ''),
        stdin: String(request.stdin || ''),
        tests: Array.isArray(request.tests) ? request.tests : [],
        timeout: Math.min(Math.max(Number(request.timeout) || 0, 1), 60) || undefined,
        interactive: request.interactive !== false,
      },
      (ev) => {
        if (!sender.isDestroyed()) sender.send('py:event', { id, ...ev });
      },
    );
    return id;
  });
  ipcMain.on('py:input', (_e, id, line) => engine.sendInput(id, line === null ? null : String(line)));
  ipcMain.on('py:stop', (_e, id) => engine.stop(id));
  ipcMain.handle('py:openSandbox', () => shell.openPath(engine.sandboxDir));

  ipcMain.handle('backup:export', async (_e, json) => {
    const stamp = new Date().toISOString().slice(0, 10);
    const r = await dialog.showSaveDialog(win, {
      title: 'Сохранить резервную копию',
      defaultPath: path.join(app.getPath('documents'), `python-academy-backup-${stamp}.json`),
      filters: [{ name: 'JSON', extensions: ['json'] }],
    });
    if (r.canceled || !r.filePath) return null;
    fs.writeFileSync(r.filePath, json, 'utf8');
    return r.filePath;
  });
  ipcMain.handle('backup:import', async () => {
    const r = await dialog.showOpenDialog(win, {
      title: 'Восстановить из резервной копии',
      filters: [{ name: 'JSON', extensions: ['json'] }],
      properties: ['openFile'],
    });
    if (r.canceled || !r.filePaths[0]) return null;
    return fs.readFileSync(r.filePaths[0], 'utf8');
  });
  ipcMain.handle('app:info', () => ({
    version: app.getVersion(),
    platform: process.platform,
    arch: process.arch,
    electron: process.versions.electron,
    session: process.platform === 'linux' ? process.env.XDG_SESSION_TYPE || '' : '',
    desktop: process.platform === 'linux' ? process.env.XDG_CURRENT_DESKTOP || '' : '',
    dataDir: app.getPath('userData'),
  }));
  ipcMain.handle('update:check', () => checkForUpdate());
  ipcMain.on('win:fullscreen', () => win && win.setFullScreen(!win.isFullScreen()));
  ipcMain.handle('app:openExternal', (_e, url) => {
    if (/^https:\/\//.test(String(url))) shell.openExternal(String(url));
  });
}

// ---------------------------------------------------------------- обновления
// Приложение раз в запуск смотрит последний релиз desktop-v* на GitHub и, если он новее,
// показывает на главной, какой файл скачать для этой системы и способа установки.
const RELEASES = 'https://api.github.com/repos/Kaspero8/python-academy/releases?per_page=20';

function installKind() {
  const exe = process.execPath;
  if (process.platform === 'win32') return /AppData[\\/]Local[\\/]Programs/i.test(exe) ? 'windows-setup' : 'windows-zip';
  if (process.platform === 'darwin') return `mac-${process.arch}`;
  if (process.env.APPIMAGE) return 'appimage';
  if (exe.startsWith('/opt/')) {
    if (fs.existsSync('/usr/bin/pacman')) return 'pacman';
    if (fs.existsSync('/usr/bin/dpkg')) return 'deb';
  }
  return 'linux-tar';
}

const newer = (a, b) => {
  const pa = a.split('.').map(Number);
  const pb = b.split('.').map(Number);
  for (let i = 0; i < 3; i++) if ((pa[i] || 0) !== (pb[i] || 0)) return (pa[i] || 0) > (pb[i] || 0);
  return false;
};

async function checkForUpdate() {
  try {
    const res = await net.fetch(RELEASES, { headers: { Accept: 'application/vnd.github+json', 'User-Agent': 'PythonAcademy-Desktop' } });
    if (!res.ok) return { error: `GitHub: ${res.status}` };
    const list = await res.json();
    const rel = list.find((r) => !r.draft && !r.prerelease && /^desktop-v\d+\.\d+\.\d+$/.test(r.tag_name));
    if (!rel) return { current: app.getVersion(), available: false };
    const latest = rel.tag_name.replace('desktop-v', '');
    const kind = installKind();
    const pattern = {
      'windows-setup': /windows-setup\.exe$/,
      'windows-zip': /win-x64\.zip$/,
      'mac-arm64': /mac-arm64\.dmg$/,
      'mac-x64': /mac-x64\.dmg$/,
      appimage: /\.AppImage$/,
      pacman: /\.pacman$/,
      deb: /\.deb$/,
      'linux-tar': /linux-x64\.tar\.gz$/,
    }[kind];
    const asset = rel.assets.find((a) => pattern.test(a.name));
    return {
      current: app.getVersion(),
      latest,
      available: newer(latest, app.getVersion()),
      kind,
      page: rel.html_url,
      file: asset ? asset.name : null,
      url: asset ? asset.browser_download_url : rel.html_url,
    };
  } catch (e) {
    return { error: String(e && e.message ? e.message : e) };
  }
}

app.on('second-instance', () => {
  if (win) {
    if (closing) {
      // Приложение открыли снова, пока оно досинхронизировалось перед выходом.
      closing = false;
      quitting = false;
      win.show();
    }
    if (win.isMinimized()) win.restore();
    win.focus();
  }
});

app.whenReady().then(() => {
  store = new JsonStore(path.join(app.getPath('userData'), 'python-academy.json'));
  engine = new PythonEngine({
    pythonPath: findPython(process.resourcesPath, app.isPackaged),
    runnerDir,
    sandboxDir: path.join(app.getPath('userData'), 'programs-sandbox'),
  });
  google = createGoogle();
  buildMenu();
  registerIpc();
  createWindow();
  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) createWindow();
  });
});

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') app.quit();
});

app.on('before-quit', () => {
  quitting = true;
  if (engine) engine.stopAll();
  if (store) store.flush();
});
