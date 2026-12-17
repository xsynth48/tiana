// Session-persistence proof: write a cookie + localStorage value into the
// persist:chatgpt partition, quit, restart, read them back.
const { app, BrowserWindow, session } = require('electron');
const mode = process.env.TIANA_PERSIST_MODE || 'read';
app.setName('Tiana');

app.whenReady().then(async () => {
  const ses = session.fromPartition('persist:chatgpt');
  const win = new BrowserWindow({ show: false, width: 900, height: 600, webPreferences: { session: ses } });
  await win.loadURL('https://chatgpt.com/');
  if (mode === 'write') {
    const v = 'tiana-' + Date.now();
    await win.webContents.executeJavaScript(
      "localStorage.setItem('tiana_session_test', " + JSON.stringify(v) + ");" +
      "document.cookie = 'tiana_session_test=' + " + JSON.stringify(v) + " + '; path=/; max-age=86400'; 'ok'");
    const echo = await win.webContents.executeJavaScript(
      "JSON.stringify({ls: localStorage.getItem('tiana_session_test'), cookie: document.cookie.indexOf('tiana_session_test') >= 0})");
    console.log('[persist] write', v, echo);
  } else {
    const echo = await win.webContents.executeJavaScript(
      "JSON.stringify({ls: localStorage.getItem('tiana_session_test'), cookie: document.cookie.indexOf('tiana_session_test') >= 0})");
    console.log('[persist] read-after-restart', echo);
  }
  app.quit();
});
