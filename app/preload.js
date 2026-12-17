'use strict';
const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('tiana', {
  getConfig: () => ipcRenderer.invoke('app:get-config'),
  setPref: (key, value) => ipcRenderer.invoke('app:set-pref', key, value),
  openExternal: (url) => ipcRenderer.invoke('app:open-external', url),
  quit: () => ipcRenderer.invoke('app:quit'),
  onShortcut: (cb) => ipcRenderer.on('shortcut', (_e, name) => cb(name))
});
