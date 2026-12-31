// Мост между интерфейсом и главным процессом: только нужные функции, без доступа к Node.
'use strict';

const { contextBridge, ipcRenderer, webFrame } = require('electron');

const listeners = new Map();
const early = new Map(); // события, пришедшие раньше, чем вернулся id запуска
ipcRenderer.on('py:event', (_e, ev) => {
  const fn = listeners.get(ev.id);
  if (!fn) {
    if (!early.has(ev.id)) early.set(ev.id, []);
    early.get(ev.id).push(ev);
    return;
  }
  fn(ev);
  if (ev.t === 'result') listeners.delete(ev.id);
});

contextBridge.exposeInMainWorld('pa', {
  loadCourse: () => ipcRenderer.invoke('course:load'),
  loadData: () => ipcRenderer.invoke('store:load'),
  saveData: (data) => ipcRenderer.invoke('store:save', data),
  saveDataNow: (data) => ipcRenderer.invoke('store:saveNow', data),
  // signIn, pull, push, loadBase и saveBase отвечают { value } или { error, code }.
  sync: {
    status: () => ipcRenderer.invoke('sync:status'),
    signIn: () => ipcRenderer.invoke('sync:signIn'),
    cancelLogin: () => ipcRenderer.invoke('sync:cancelLogin'),
    signOut: () => ipcRenderer.invoke('sync:signOut'),
    pull: () => ipcRenderer.invoke('sync:pull'),
    push: (text, files) => ipcRenderer.invoke('sync:push', text, files),
    loadBase: (rev) => ipcRenderer.invoke('sync:loadBase', rev),
    saveBase: (rev, doc) => ipcRenderer.invoke('sync:saveBase', rev, doc),
    onBeforeClose: (fn) => ipcRenderer.on('sync:beforeClose', () => fn()),
    closed: () => ipcRenderer.send('sync:closed'),
  },
  setTheme: (theme) => ipcRenderer.invoke('settings:theme', theme),
  appInfo: () => ipcRenderer.invoke('app:info'),
  pythonInfo: () => ipcRenderer.invoke('py:info'),
  openSandbox: () => ipcRenderer.invoke('py:openSandbox'),
  openExternal: (url) => ipcRenderer.invoke('app:openExternal', url),
  exportBackup: (json) => ipcRenderer.invoke('backup:export', json),
  importBackup: () => ipcRenderer.invoke('backup:import'),
  /** Запускает Python; onEvent получает {t:'out'|'input'|'result'}. Возвращает id запуска. */
  startPython: async (request, onEvent) => {
    const id = await ipcRenderer.invoke('py:start', request);
    listeners.set(id, onEvent);
    const queued = early.get(id) || [];
    early.delete(id);
    for (const ev of queued) {
      onEvent(ev);
      if (ev.t === 'result') listeners.delete(id);
    }
    return id;
  },
  /** Масштаб интерфейса: +1, -1 или 0 (сброс). */
  zoom: (step) => webFrame.setZoomLevel(step === 0 ? 0 : Math.max(-3, Math.min(4, webFrame.getZoomLevel() + step * 0.5))),
  getZoom: () => webFrame.getZoomLevel(),
  checkUpdate: () => ipcRenderer.invoke('update:check'),
  toggleFullscreen: () => ipcRenderer.send('win:fullscreen'),
  sendInput: (id, line) => ipcRenderer.send('py:input', id, line),
  stopPython: (id) => ipcRenderer.send('py:stop', id),
});
