// Мост между интерфейсом и главным процессом: только нужные функции, без доступа к Node.
'use strict';

const { contextBridge, ipcRenderer } = require('electron');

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
  sendInput: (id, line) => ipcRenderer.send('py:input', id, line),
  stopPython: (id) => ipcRenderer.send('py:stop', id),
});
