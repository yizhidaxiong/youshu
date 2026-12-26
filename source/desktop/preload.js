const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('youshuBridge', {
  autoBackup: (json) => {
    const data = json || localStorage.getItem('youshu_luhuo_v1');
    if (data) ipcRenderer.send('auto-backup', String(data));
  },
  backupDir: () => ipcRenderer.invoke('backup-dir'),
  quit: () => ipcRenderer.invoke('app-quit'),
  openExternal: (url) => ipcRenderer.invoke('open-external', String(url || '')),
  openInApp: (url, title) => ipcRenderer.invoke('open-in-app', String(url || ''), String(title || '')),
  httpGet: (url, key) => ipcRenderer.invoke('http-get', String(url || ''), String(key || '')),
  fetchUrl: (url) => ipcRenderer.invoke('fetch-url', String(url || '')),
  photoInfo: () => ipcRenderer.invoke('photo-info'),
  choosePhotoDir: () => ipcRenderer.invoke('choose-photo-dir'),
  savePhoto: (file, dataUrl) => ipcRenderer.invoke('save-photo', String(file || ''), String(dataUrl || '')),
  readPhoto: (file) => ipcRenderer.invoke('read-photo', String(file || '')),
  deletePhoto: (file) => ipcRenderer.invoke('delete-photo', String(file || '')),
  resetPhotoDir: () => ipcRenderer.invoke('reset-photo-dir'),
  openPhotoDir: () => ipcRenderer.invoke('open-photo-dir'),
  wipeData: () => ipcRenderer.invoke('wipe-data')
});
