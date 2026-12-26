const { app, BrowserWindow, Menu, ipcMain, dialog, shell } = require('electron');
const fs = require('fs');
const path = require('path');
const https = require('https');

let settings = { photoDir: '' };
function settingsFile(){ return path.join(app.getPath('userData'), 'settings.json'); }
function loadSettings(){
  try{ settings = Object.assign({ photoDir: '' }, JSON.parse(fs.readFileSync(settingsFile(), 'utf8'))); }
  catch(e){ settings = { photoDir: '' }; }
}
function saveSettings(){
  try{ fs.mkdirSync(app.getPath('userData'), { recursive:true }); fs.writeFileSync(settingsFile(), JSON.stringify(settings, null, 2), 'utf8'); }
  catch(e){ console.error('save settings failed', e); }
}
function backupDir(){
  return path.join(app.getPath('documents'), '有数-自动备份');
}
function stamp(){
  const d = new Date(), p = n => String(n).padStart(2,'0');
  return '' + d.getFullYear() + p(d.getMonth()+1) + p(d.getDate()) + '-' + p(d.getHours()) + p(d.getMinutes()) + p(d.getSeconds());
}
function doBackup(json){
  try{
    const dir = backupDir();
    fs.mkdirSync(dir, { recursive:true });
    const file = path.join(dir, `有数-自动备份-${stamp()}.json`);
    fs.writeFileSync(file, json, 'utf8');
    const list = fs.readdirSync(dir).filter(f=>/^有数-自动备份-.*\.json$/.test(f)).sort();
    while(list.length > 20){ try{ fs.unlinkSync(path.join(dir, list.shift())); }catch(e){} }
    return file;
  }catch(e){ console.error('auto backup failed', e); return ''; }
}
function photoDir(){
  const d = String(settings.photoDir || '');
  if(!d) return '';
  try{
    if(!fs.existsSync(d)) fs.mkdirSync(d, { recursive:true });
    return d;
  }catch(e){ return ''; }
}
function photoFilePattern(){ return /^ys-photo-[A-Za-z0-9_-]+\.(jpg|jpeg|png)$/i; }
function listPhotoFiles(dir){
  try{ return fs.readdirSync(dir).filter(f=>photoFilePattern().test(f)); }catch(e){ return []; }
}
function isSafePhotoName(name){ return /^ys-photo-[A-Za-z0-9_-]+\.(jpg|jpeg|png)$/i.test(String(name || '')); }
function mimeByFile(name){ return /\.png$/i.test(name) ? 'image/png' : 'image/jpeg'; }

ipcMain.handle('backup-dir', ()=>backupDir());
ipcMain.on('auto-backup', (e, json)=>{ doBackup(String(json||'')); });
ipcMain.handle('app-quit', ()=>{ app.quit(); });
ipcMain.handle('open-external', (e, url)=>{
  const u = String(url||'').trim();
  if(/^https?:\/\//i.test(u)){ try{ shell.openExternal(u); }catch(err){} }
  return true;
});

ipcMain.handle('photo-info', ()=>({ ok:true, dir:photoDir(), platform:process.platform }));
ipcMain.handle('choose-photo-dir', async (e)=>{
  const win = BrowserWindow.fromWebContents(e.sender) || undefined;
  const r = await dialog.showOpenDialog(win, { title:'选择库存照片存储位置', buttonLabel:'使用此文件夹', properties:['openDirectory','createDirectory'] });
  if(r.canceled || !r.filePaths || !r.filePaths[0]) return { ok:false, canceled:true, dir:photoDir() };
  const target = r.filePaths[0];
  const old = photoDir();
  if(old && old !== target){
    try{ fs.mkdirSync(target, { recursive:true }); }catch(err){}
    if(fs.existsSync(old)){
      for(const f of listPhotoFiles(old)){
        try{ fs.copyFileSync(path.join(old, f), path.join(target, f)); fs.unlinkSync(path.join(old, f)); }catch(err){}
      }
    }
  }
  settings.photoDir = target;
  saveSettings();
  return { ok:true, dir:target };
});
ipcMain.handle('save-photo', (e, file, dataUrl)=>{
  try{
    const dir = photoDir();
    if(!dir) return { ok:false, error:'no photo dir' };
    const name = String(file || '');
    if(!isSafePhotoName(name)) return { ok:false, error:'bad name' };
    const m = /^data:image\/[a-z0-9.+-]+;base64,(.+)$/i.exec(String(dataUrl || ''));
    if(!m) return { ok:false, error:'bad data' };
    const buf = Buffer.from(m[1], 'base64');
    if(!buf.length || buf.length > 20 * 1024 * 1024) return { ok:false, error:'bad size' };
    fs.writeFileSync(path.join(dir, name), buf);
    return { ok:true, file:name };
  }catch(err){ return { ok:false, error:String(err && err.message || err) }; }
});
ipcMain.handle('read-photo', (e, file)=>{
  try{
    const dir = photoDir();
    const name = String(file || '');
    if(!dir || !isSafePhotoName(name)) return { ok:false };
    const p = path.join(dir, name);
    if(!fs.existsSync(p)) return { ok:false };
    const b = fs.readFileSync(p);
    return { ok:true, dataUrl:'data:' + mimeByFile(name) + ';base64,' + b.toString('base64') };
  }catch(err){ return { ok:false }; }
});
ipcMain.handle('delete-photo', (e, file)=>{
  try{
    const dir = photoDir();
    const name = String(file || '');
    if(!dir || !isSafePhotoName(name)) return { ok:false };
    const p = path.join(dir, name);
    if(fs.existsSync(p)) fs.unlinkSync(p);
    return { ok:true };
  }catch(err){ return { ok:false }; }
});
ipcMain.handle('reset-photo-dir', ()=>{ try{ const dir = photoDir(); for(const f of listPhotoFiles(dir)){ try{ fs.unlinkSync(path.join(dir, f)); }catch(e){} } }catch(e){} settings.photoDir = ''; saveSettings(); return { ok:true }; });
ipcMain.handle('open-photo-dir', async ()=>{
  const dir = photoDir();
  if(!dir) return { ok:false };
  const r = await shell.openPath(dir);
  return { ok:!r, error:r || '' };
});
ipcMain.handle('wipe-data', async ()=>{
  try{
    const dir = photoDir();
    if(dir){ for(const f of listPhotoFiles(dir)){ try{ fs.unlinkSync(path.join(dir, f)); }catch(e){} } }
  }catch(e){}
  try{
    const b = backupDir();
    if(fs.existsSync(b)){
      for(const f of fs.readdirSync(b)){
        if(/^有数-自动备份-.*\.json$/.test(f)){ try{ fs.unlinkSync(path.join(b, f)); }catch(e){} }
      }
    }
  }catch(e){}
  settings.photoDir = '';
  saveSettings();
  return { ok:true };
});

function isAllowedApi(url){
  try{ const u = new URL(String(url || '')); return u.protocol === 'https:' && /(^|\.)uapis\.cn$/i.test(u.hostname); }catch(e){ return false; }
}
ipcMain.handle('http-get', (e, url, key)=>{
  return new Promise(resolve=>{
    const target = String(url || '');
    if(!isAllowedApi(target)) return resolve({ ok:false, status:0, error:'仅支持 uapis.cn 的 HTTPS 查询接口' });
    const headers = { 'User-Agent':'Youshu/1.2', 'Accept':'application/json' };
    const k = String(key || '').trim();
    if(k) headers.Authorization = 'Bearer ' + k;
    let req;
    try{
      req = https.get(target, { headers, timeout: 9000 }, res=>{
        let body = ''; res.setEncoding('utf8');
        res.on('data', c=>{ body += c; });
        res.on('end', ()=>resolve({ ok:true, status:res.statusCode || 0, body }));
      });
    }catch(err){ return resolve({ ok:false, status:0, error:'请求发起失败' }); }
    req.on('timeout', ()=>{ try{ req.destroy(); }catch(e){} resolve({ ok:false, status:0, error:'请求超时，请检查网络后重试' }); });
    req.on('error', err=>resolve({ ok:false, status:0, error:(err && err.message) || '网络请求失败' }));
  });
});

function fetchText(url, redirects){
  return new Promise(resolve=>{
    const count = redirects || 0;
    let u;
    try{ u = new URL(String(url || '')); }catch(e){ return resolve({ ok:false, status:0, body:'' }); }
    if(u.protocol !== 'https:') return resolve({ ok:false, status:0, body:'' });
    const req = https.get(u.toString(), { headers:{ 'User-Agent':'Youshu/1.2', 'Accept':'application/json,text/plain,*/*' }, timeout:8000 }, res=>{
      const code = res.statusCode || 0;
      if(code >= 300 && code < 400 && res.headers.location && count < 3){
        res.resume();
        return fetchText(new URL(res.headers.location, u).toString(), count + 1).then(resolve);
      }
      let body = ''; res.setEncoding('utf8');
      res.on('data', c=>{ if(body.length < 400000) body += c; });
      res.on('end', ()=>resolve({ ok:code >= 200 && code < 300, status:code, body }));
    });
    req.on('timeout', ()=>{ try{ req.destroy(); }catch(e){} resolve({ ok:false, status:0, body:'' }); });
    req.on('error', ()=>resolve({ ok:false, status:0, body:'' }));
  });
}
ipcMain.handle('fetch-url', (e, url)=>fetchText(String(url || ''), 0));

let docWin = null;
ipcMain.handle('open-in-app', (e, url, title)=>{
  const u = String(url||'').trim();
  if(!/^https?:\/\//i.test(u)) return false;
  try{
    if(docWin && !docWin.isDestroyed()){ docWin.loadURL(u); docWin.setTitle(String(title||'在线文档')); docWin.focus(); return true; }
    docWin = new BrowserWindow({
      width: 1080, height: 760, minWidth: 700, minHeight: 500,
      parent: BrowserWindow.fromWebContents(e.sender) || undefined,
      title: String(title||'在线文档'), backgroundColor: '#ffffff', autoHideMenuBar: true,
      webPreferences: { nodeIntegration:false, contextIsolation:true, sandbox:true, spellcheck:false }
    });
    docWin.setMenuBarVisibility(false);
    docWin.loadURL(u);
    docWin.on('closed', ()=>{ docWin = null; });
    return true;
  }catch(err){ try{ shell.openExternal(u); }catch(e2){} return false; }
});

function createWindow(){
  const win = new BrowserWindow({
    width: 1280,
    height: 860,
    minWidth: 900,
    minHeight: 600,
    title: '有数 · 撸货记账',
    backgroundColor: '#f7f8fa',
    icon: path.join(__dirname, 'icon.ico'),
    webPreferences: {
      nodeIntegration: false,
      contextIsolation: true,
      spellcheck: false,
      preload: path.join(__dirname, 'preload.js')
    }
  });
  Menu.setApplicationMenu(null);
  win.webContents.setWindowOpenHandler(({ url }) => {
    if(/^https?:\/\//i.test(String(url||''))){ try{ shell.openExternal(url); }catch(e){} }
    return { action: 'deny' };
  });
  win.loadFile(path.join(__dirname, '有数-撸货记账.html'));
}

app.whenReady().then(()=>{ loadSettings(); createWindow(); });
app.on('window-all-closed', () => { if(process.platform !== 'darwin') app.quit(); });
app.on('activate', () => { if(BrowserWindow.getAllWindows().length === 0) createWindow(); });
