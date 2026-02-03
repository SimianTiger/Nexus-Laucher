import { app, BrowserWindow, ipcMain, dialog } from 'electron';
import { fileURLToPath } from 'url';
import { dirname, join, resolve } from 'path';
import { existsSync, readFileSync, writeFileSync, readdirSync, statSync, mkdirSync } from 'fs';
import { spawn } from 'child_process';
import { randomUUID } from 'crypto';

const __filename = fileURLToPath(import.meta.url);
const __dirname = dirname(__filename);

// GPU enabled for better performance; userData path set to avoid cache permission issues

let pythonProcess = null;
let mainWindow = null;
const pendingRequests = new Map();

function setUserDataPath() {
  try {
    const uaDir = join(app.getPath('appData'), 'NexusLauncher');
    if (!existsSync(uaDir)) mkdirSync(uaDir, { recursive: true });
    app.setPath('userData', uaDir);
    console.log('[Electron] userData path:', uaDir);
  } catch (e) {
    console.error('[Electron] Failed to set userData path', e);
  }
}

function startPythonBackend() {
  const pythonScript = resolve(__dirname, '../src/python/api_server.py');
  
  let pythonPath = 'python';
  const venvPython = resolve(__dirname, '../venv/Scripts/python.exe');
  if (existsSync(venvPython)) {
      pythonPath = venvPython;
  }
  
  console.log('Starting python backend:', pythonScript, 'using', pythonPath);
  
  // Assuming 'python' is in PATH.
  pythonProcess = spawn(pythonPath, [pythonScript]);

  pythonProcess.stdout.on('data', (data) => {
    const str = data.toString();
    // Handle potential multiple lines or partial lines (simple split for now)
    const lines = str.split('\n');
    for (const line of lines) {
      if (!line.trim()) continue;
      try {
        if (line.trim().startsWith('{')) {
          const msg = JSON.parse(line);
          if (msg.id && pendingRequests.has(msg.id)) {
             const { resolve, reject } = pendingRequests.get(msg.id);
             pendingRequests.delete(msg.id);
             if (msg.error) reject(new Error(msg.error));
             else resolve(msg.result);
          }
        } else {
           console.log('[Python]', line);
        }
      } catch (e) {
        console.log('[Python Raw]', line);
      }
    }
  });

  pythonProcess.stderr.on('data', (data) => {
    console.error('[Python Error]', data.toString());
  });

  pythonProcess.on('close', (code) => {
    console.log(`Python process exited with code ${code}`);
    pythonProcess = null;
  });
}

function normalizeFileUrl(p) {
  const pathStr = String(p || '').replace(/\\/g, '/');
  return `file:///${pathStr}`;
}

function createWindow() {
  mainWindow = new BrowserWindow({
    width: 1200,
    height: 800,
    frame: false,
    titleBarOverlay: false,
    autoHideMenuBar: true,
    webPreferences: {
      preload: join(__dirname, 'preload.js'),
      contextIsolation: true,
      nodeIntegration: false,
      sandbox: true,
    },
  });
  const indexPath = join(__dirname, 'src', 'index.html');
  mainWindow.loadFile(indexPath);
  mainWindow.setMenuBarVisibility(false);
}

app.whenReady().then(() => {
  setUserDataPath();
  startPythonBackend();
  createWindow();
  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) createWindow();
  });
});

app.on('window-all-closed', () => {
  if (pythonProcess) pythonProcess.kill();
  if (process.platform !== 'darwin') app.quit();
});

// IPC Handlers

ipcMain.handle('bridge:invoke', (event, cmd, args) => {
  return new Promise((resolve, reject) => {
    if (!pythonProcess) {
       return reject(new Error('Backend not running'));
    }

    const id = randomUUID();
    pendingRequests.set(id, { resolve, reject });
    
    const req = { id, cmd, args };
    try {
        pythonProcess.stdin.write(JSON.stringify(req) + '\n');
    } catch (e) {
        pendingRequests.delete(id);
        reject(e);
    }
  });
});

ipcMain.handle('dialog:open', async (_evt, options) => {
  const opts = options || {};
  const res = await dialog.showOpenDialog({
    properties: [
      opts.directory ? 'openDirectory' : 'openFile',
      opts.multiple ? 'multiSelections' : 'openFile',
    ],
    filters: Array.isArray(opts.filters) ? opts.filters.map(f => ({ name: f.name, extensions: f.extensions })) : undefined,
  });
  if (res.canceled) return null;
  return res.filePaths;
});
ipcMain.handle('pick-folder', async () => {
  const res = await dialog.showOpenDialog({
    properties: ['openDirectory'],
  });
  if (res.canceled) return null;
  const arr = res.filePaths || [];
  return arr.length ? arr[0] : null;
});

ipcMain.handle('fs:readDir', async (_evt, baseDir, recursive) => {
  try {
    const root = resolve(String(baseDir));
    const results = [];
    const stack = [root];
    while (stack.length) {
      const d = stack.pop();
      let entries;
      try { entries = readdirSync(d); } catch { entries = []; }
      for (const name of entries) {
        const full = join(d, name);
        let st;
        try { st = statSync(full); } catch { st = null; }
        if (!st) continue;
        if (st.isDirectory()) {
          if (recursive) stack.push(full);
        } else if (st.isFile() && full.toLowerCase().endsWith('.exe')) {
          results.push(full);
        }
      }
    }
    return results;
  } catch { return []; }
});

ipcMain.handle('fs:readBinary', async (_evt, filePath) => {
  try {
    const buf = readFileSync(String(filePath));
    return Uint8Array.from(buf);
  } catch (e) {
    throw e;
  }
});

ipcMain.handle('window:minimize', () => {
  if (mainWindow) mainWindow.minimize();
});
ipcMain.handle('window:maximizeOrRestore', () => {
  if (mainWindow) {
    if (mainWindow.isMaximized()) mainWindow.restore();
    else mainWindow.maximize();
  }
});
ipcMain.handle('window:close', () => {
  if (mainWindow) mainWindow.close();
});
ipcMain.handle('window:toggleFullscreen', () => {
  if (mainWindow) mainWindow.setFullScreen(!mainWindow.isFullScreen());
});
