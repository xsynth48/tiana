'use strict';

const {
  app, BrowserWindow, Menu, Tray, Notification, ipcMain,
  nativeImage, nativeTheme, session, shell
} = require('electron');
const path = require('node:path');
const fs = require('node:fs');

app.setName('Tiana');
app.setAppUserModelId('com.xsynth48.tiana');

const APP_NAME = 'Tiana';
// A normal desktop Chrome UA: several services gate their app on the UA string.
const CHROME_UA =
  'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36';

const SERVICES = [
  { id: 'chatgpt',  group: 'IA',         label: 'ChatGPT',  url: 'https://chatgpt.com/',          partition: 'persist:chatgpt',  mono: 'C', color: '#10a37f' },
  { id: 'claude',   group: 'IA',         label: 'Claude',   url: 'https://claude.ai/new',         partition: 'persist:claude',   mono: 'C', color: '#d97757' },
  { id: 'gemini',   group: 'IA',         label: 'Gemini',   url: 'https://gemini.google.com/app', partition: 'persist:gemini',   mono: 'G', color: '#4c8dff' },
  { id: 'grok',     group: 'IA',         label: 'Grok',     url: 'https://grok.com/',             partition: 'persist:grok',     mono: 'G', color: '#8b8f9a' },
  { id: 'deepseek', group: 'IA',         label: 'DeepSeek', url: 'https://chat.deepseek.com/',    partition: 'persist:deepseek', mono: 'D', color: '#5a6bff' },
  { id: 'whatsapp', group: 'Messagerie', label: 'WhatsApp', url: 'https://web.whatsapp.com/',     partition: 'persist:whatsapp', mono: 'W', color: '#25d366' },
  { id: 'telegram', group: 'Messagerie', label: 'Telegram', url: 'https://web.telegram.org/a/',   partition: 'persist:telegram', mono: 'T', color: '#2aabee' }
];

// Hosts whose popups are sign-in flows and must stay inside the app (same session).
const AUTH_SUFFIXES = [
  'google.com', 'gstatic.com', 'apple.com', 'microsoftonline.com', 'live.com',
  'openai.com', 'chatgpt.com', 'x.com', 'twitter.com', 'telegram.org',
  'cloudflare.com', 'hcaptcha.com', 'recaptcha.net', 'anthropic.com',
  'deepseek.com', 'grok.com'
];

function isAuthUrl(raw) {
  try {
    const h = new URL(raw).hostname.toLowerCase();
    return AUTH_SUFFIXES.some((s) => h === s || h.endsWith('.' + s));
  } catch { return false; }
}

// ---------- preferences ----------
const prefsFile = () => path.join(app.getPath('userData'), 'prefs.json');

function readPrefs() {
  try { return JSON.parse(fs.readFileSync(prefsFile(), 'utf8')) || {}; } catch { return {}; }
}

function writePrefs(next) {
  try {
    fs.mkdirSync(path.dirname(prefsFile()), { recursive: true });
    fs.writeFileSync(prefsFile(), JSON.stringify(next, null, 2), 'utf8');
  } catch (err) { console.error('[prefs] write failed', err); }
}

let prefs = {};

// ---------- downloads ----------
const downloadsReady = new Set();

function setupDownloads(ses, key) {
  if (downloadsReady.has(key)) return;
  downloadsReady.add(key);
  ses.on('will-download', (event, item) => {
    const dir = app.getPath('downloads');
    const name = item.getFilename() || 'download';
    let target = path.join(dir, name);
    const ext = path.extname(name);
    const base = path.basename(name, ext);
    let n = 1;
    while (fs.existsSync(target)) { target = path.join(dir, `${base} (${n++})${ext}`); }
    item.setSavePath(target);
    item.once('done', (_e, state) => {
      if (state === 'completed' && Notification.isSupported()) {
        new Notification({ title: 'Téléchargement terminé', body: path.basename(target), silent: true }).show();
      }
    });
  });
}

// ---------- window ----------
let win = null;
let tray = null;
let isQuitting = false;
let trayHintShown = false;

function createWindow() {
  win = new BrowserWindow({
    width: 1320,
    height: 880,
    minWidth: 900,
    minHeight: 600,
    show: false,
    backgroundColor: '#0d0f13',
    title: APP_NAME,
    icon: path.join(__dirname, 'assets', 'icon.png'),
    autoHideMenuBar: true,
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      contextIsolation: true,
      nodeIntegration: false,
      webviewTag: true,
      spellcheck: true
    }
  });

  win.loadFile(path.join(__dirname, 'index.html'));
  win.once('ready-to-show', () => win.show());

  // Every guest (webview) gets: auth popups inside the app, real links in the browser.
  win.webContents.on('did-attach-webview', (_event, guest) => {
    setupDownloads(guest.session, guest.session.getStoragePath() || guest.session.partition || 'guest');
    guest.setWindowOpenHandler(({ url }) => {
      if (isAuthUrl(url)) {
        return {
          action: 'allow',
          overrideBrowserWindowOptions: {
            width: 520,
            height: 700,
            autoHideMenuBar: true,
            backgroundColor: '#ffffff',
            webPreferences: { session: guest.session, contextIsolation: true, nodeIntegration: false }
          }
        };
      }
      if (/^https?:/i.test(url)) shell.openExternal(url);
      return { action: 'deny' };
    });
    guest.on('before-input-event', handleInput);
  });

  win.webContents.on('before-input-event', handleInput);

  win.on('close', (e) => {
    if (isQuitting) return;
    e.preventDefault();
    win.hide();
    if (!trayHintShown && Notification.isSupported()) {
      trayHintShown = true;
      new Notification({
        title: APP_NAME,
        body: 'Toujours ouvert dans la zone de notification. Clic droit sur l\'icône pour quitter.',
        silent: true
      }).show();
    }
  });

  win.on('closed', () => { win = null; });
}

// ---------- shortcuts (work whether the app chrome or a service has focus) ----------
function handleInput(event, input) {
  if (input.type !== 'keyDown') return;
  const mod = input.control || input.meta;
  if (!mod || input.alt) return;
  const key = (input.key || '').toLowerCase();
  let name = null;
  if (/^[1-7]$/.test(key)) name = 'tab:' + key;
  else if (key === 'tab') name = input.shift ? 'prev' : 'next';
  else if (key === 'r') name = 'reload';
  else if (key === 'd') name = 'theme';
  if (!name) return;
  console.log('[key]', input.key, 'ctrl=' + input.control, 'shift=' + input.shift, '->', name);
  event.preventDefault();
  if (win && !win.isDestroyed()) win.webContents.send('shortcut', name);
}

// ---------- tray ----------
function createTray() {
  const img = nativeImage.createFromPath(path.join(__dirname, 'assets', 'tray.png'));
  tray = new Tray(img.isEmpty() ? nativeImage.createEmpty() : img);
  tray.setToolTip(APP_NAME);
  const items = SERVICES.map((s, i) => ({
    label: `${s.label}  (Ctrl+${i + 1})`,
    click: () => showService(i)
  }));
  tray.setContextMenu(Menu.buildFromTemplate([
    { label: 'Afficher ' + APP_NAME, click: () => { if (win) { win.show(); win.focus(); } } },
    { type: 'separator' },
    ...items,
    { type: 'separator' },
    { label: 'Quitter', click: () => { isQuitting = true; app.quit(); } }
  ]));
  tray.on('click', () => {
    if (!win) return;
    if (win.isVisible() && win.isFocused()) win.hide();
    else { win.show(); win.focus(); }
  });
}

function showService(index) {
  if (!win) { createWindow(); }
  win.show();
  win.focus();
  win.webContents.send('shortcut', 'tab:' + (index + 1));
}

// ---------- ipc ----------
ipcMain.handle('app:get-config', () => ({
  appName: APP_NAME,
  services: SERVICES,
  prefs
}));

ipcMain.handle('app:set-pref', (_e, key, value) => {
  prefs = { ...prefs, [key]: value };
  writePrefs(prefs);
  if (key === 'theme') nativeTheme.themeSource = value === 'light' ? 'light' : 'dark';
  return true;
});

ipcMain.handle('app:open-external', (_e, url) => {
  if (/^https?:/i.test(url)) shell.openExternal(url);
});

ipcMain.handle('app:quit', () => { isQuitting = true; app.quit(); });

// ---------- lifecycle ----------
const gotLock = app.requestSingleInstanceLock();
if (!gotLock) {
  app.quit();
} else {
  app.on('second-instance', () => {
    if (win) { if (win.isMinimized()) win.restore(); win.show(); win.focus(); }
  });

  app.whenReady().then(() => {
    prefs = readPrefs();
    if (!prefs.theme) prefs.theme = 'dark';
    nativeTheme.themeSource = prefs.theme === 'light' ? 'light' : 'dark';

    app.userAgentFallback = CHROME_UA;
    setupDownloads(session.defaultSession, 'default');
    for (const s of SERVICES) {
      const ses = session.fromPartition(s.partition);
      ses.setUserAgent(CHROME_UA);
      setupDownloads(ses, s.partition);
    }

    Menu.setApplicationMenu(Menu.buildFromTemplate([
      {
        label: 'Édition',
        submenu: [
          { role: 'undo' }, { role: 'redo' }, { type: 'separator' },
          { role: 'cut' }, { role: 'copy' }, { role: 'paste' }, { role: 'selectAll' }
        ]
      },
      {
        label: 'Affichage',
        submenu: [
          { role: 'toggleDevTools' }, { role: 'resetZoom' }, { role: 'zoomIn' }, { role: 'zoomOut' },
          { type: 'separator' }, { role: 'togglefullscreen' }
        ]
      }
    ]));

    createWindow();
    createTray();

    app.on('activate', () => { if (BrowserWindow.getAllWindows().length === 0) createWindow(); else win.show(); });

    if (process.env.TIANA_CAPTURE) runCapture(process.env.TIANA_CAPTURE);
  });

  app.on('window-all-closed', () => { /* keep running in the tray */ });
  app.on('before-quit', () => { isQuitting = true; });
}

// ---------- verification harness (not used in normal runs) ----------
async function runCapture(dir) {
  const { execFile } = require('node:child_process');
  const wait = (ms) => new Promise((r) => setTimeout(r, ms));
  const xwd2png = path.join(__dirname, '..', 'test', 'xwd2png.py');
  const shot = (name) => new Promise((resolve) => {
    const raw = path.join(dir, name + '.xwd');
    execFile('xwd', ['-root', '-display', process.env.DISPLAY || ':99', '-out', raw], () => {
      execFile('python3', [xwd2png, raw, path.join(dir, name + '.png')], () => {
        try { fs.unlinkSync(raw); } catch {}
        resolve();
      });
    });
  });
  try { fs.mkdirSync(dir, { recursive: true }); } catch {}
  const only = (process.env.TIANA_CAPTURE_TABS || '').split(',').filter(Boolean);
  const order = only.length ? only.map((id) => SERVICES.findIndex((s) => s.id === id)).filter((i) => i >= 0) : SERVICES.map((_, i) => i);
  await wait(3000);
  for (let n = 0; n < order.length; n++) {
    const i = order[n];
    win.webContents.send('shortcut', 'tab:' + (i + 1));
    await wait(n === 0 ? 18000 : 7000);
    const png = await win.webContents.capturePage();
    fs.writeFileSync(path.join(dir, '0' + (i + 1) + '-' + SERVICES[i].id + '-win.png'), png.toPNG());
    const guests = require('electron').webContents.getAllWebContents()
      .filter((w) => w.getType() === 'webview')
      .map((w) => ({ url: w.getURL(), title: w.getTitle(), loading: w.isLoading() }));
    console.log('[capture]', SERVICES[i].id, JSON.stringify(guests));
    await shot('0' + (i + 1) + '-' + SERVICES[i].id);
  }
  win.webContents.send('shortcut', 'theme');
  await wait(2500);
  await shot('07-theme-light');
  fs.writeFileSync(path.join(dir, '07-theme-light-win.png'), (await win.webContents.capturePage()).toPNG());
  win.webContents.send('shortcut', 'theme');
  await wait(800);
  isQuitting = true;
  app.quit();
}
