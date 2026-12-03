// Python Academy для компьютера — главный процесс Electron.
'use strict';

const { app, BrowserWindow, ipcMain, shell, dialog, nativeTheme, Menu } = require('electron');
const fs = require('node:fs');
const path = require('node:path');
const { PythonEngine, findPython } = require('./python');
const { JsonStore } = require('./store');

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
    autoHideMenuBar: true,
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
  win.on('close', saveBounds);
  win.on('closed', () => {
    engine.stopAll();
    win = null;
  });
}

function buildMenu() {
  const isMac = process.platform === 'darwin';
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
  ipcMain.handle('app:openExternal', (_e, url) => {
    if (/^https:\/\//.test(String(url))) shell.openExternal(String(url));
  });
}

app.on('second-instance', () => {
  if (win) {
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
  if (engine) engine.stopAll();
  if (store) store.flush();
});
