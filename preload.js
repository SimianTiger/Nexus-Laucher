const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('electron', {
  dialogOpen: async (options) => {
    const res = await ipcRenderer.invoke('dialog:open', options || {});
    if (!res) return null;
    return Array.isArray(res) ? res : [res];
  },
  readDir: async (baseDir, opts) => {
    const recursive = !!(opts && opts.recursive);
    const list = await ipcRenderer.invoke('fs:readDir', baseDir, recursive);
    return Array.isArray(list) ? list : [];
  },
  invoke: async (name, args) => {
    return await ipcRenderer.invoke('bridge:invoke', name, args || {});
  },
  convertFileSrc: (path) => {
    const pathStr = String(path || '').replace(/\\/g, '/');
    return `file:///${pathStr}`;
  },
  readBinaryFile: async (path) => ipcRenderer.invoke('fs:readBinary', path),
  pickFolder: () => ipcRenderer.invoke('pick-folder'),
  windowMinimize: () => ipcRenderer.invoke('window:minimize'),
  windowMaximizeOrRestore: () => ipcRenderer.invoke('window:maximizeOrRestore'),
  windowClose: () => ipcRenderer.invoke('window:close'),
  windowToggleFullscreen: () => ipcRenderer.invoke('window:toggleFullscreen'),
});
