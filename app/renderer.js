'use strict';

const state = {
  services: [],
  prefs: {},
  current: null,
  views: new Map()   // id -> { wrap, webview, overlay, loaded }
};

const navEl = document.getElementById('nav');
const viewsEl = document.getElementById('views');
const themeBtn = document.getElementById('themeBtn');
const themeIcon = document.getElementById('themeIcon');
const themeLabel = document.getElementById('themeLabel');

function applyTheme(theme) {
  const light = theme === 'light';
  document.body.classList.toggle('theme-light', light);
  document.body.classList.toggle('theme-dark', !light);
  themeIcon.textContent = light ? '☀' : '☾';
  themeLabel.textContent = light ? 'Thème clair' : 'Thème sombre';
}

function buildNav() {
  let currentGroup = null;
  state.services.forEach((s, i) => {
    if (s.group && s.group !== currentGroup) {
      currentGroup = s.group;
      const title = document.createElement('div');
      title.className = 'group-title';
      title.textContent = s.group;
      navEl.appendChild(title);
    }
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'item';
    btn.dataset.id = s.id;
    btn.title = s.label + '  (Ctrl+' + (i + 1) + ')';

    const mono = document.createElement('span');
    mono.className = 'mono';
    mono.textContent = s.mono;
    mono.style.background = s.color;

    const label = document.createElement('span');
    label.className = 'label';
    label.textContent = s.label;

    const kbd = document.createElement('span');
    kbd.className = 'kbd';
    kbd.textContent = String(i + 1);

    const dot = document.createElement('span');
    dot.className = 'dot';

    btn.append(mono, label, kbd, dot);
    btn.addEventListener('click', () => select(s.id));
    navEl.appendChild(btn);
  });
}

function navItem(id) {
  return navEl.querySelector('.item[data-id="' + id + '"]');
}

function makeOverlay(kind, service, message) {
  const overlay = document.createElement('div');
  overlay.className = 'overlay';
  const box = document.createElement('div');
  box.className = 'box';
  if (kind === 'loading') {
    const sp = document.createElement('div');
    sp.className = 'spinner';
    box.appendChild(sp);
  }
  const text = document.createElement('div');
  text.textContent = message;
  box.appendChild(text);
  if (kind === 'error') {
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.textContent = 'Réessayer';
    btn.addEventListener('click', () => {
      const v = state.views.get(service.id);
      if (v) { overlay.classList.add('hidden'); v.webview.reload(); }
    });
    box.appendChild(btn);
  }
  overlay.appendChild(box);
  return overlay;
}

function createView(service) {
  const wrap = document.createElement('div');
  wrap.className = 'view';
  wrap.dataset.id = service.id;

  const webview = document.createElement('webview');
  webview.setAttribute('partition', service.partition);
  webview.setAttribute('src', service.url);
  webview.setAttribute('allowpopups', '');
  webview.style.flex = '1';
  webview.style.width = '100%';
  webview.style.height = '100%';

  const overlay = makeOverlay('loading', service, 'Connexion à ' + service.label + '…');
  wrap.append(webview, overlay);
  viewsEl.appendChild(wrap);

  const entry = { wrap, webview, overlay, loaded: false };
  state.views.set(service.id, entry);

  webview.addEventListener('did-start-loading', () => {
    const item = navItem(service.id);
    if (item) item.classList.add('loading');
  });

  webview.addEventListener('did-stop-loading', () => {
    const item = navItem(service.id);
    if (item) item.classList.remove('loading');
    entry.loaded = true;
    overlay.classList.add('hidden');
  });

  webview.addEventListener('dom-ready', () => {
    entry.loaded = true;
    overlay.classList.add('hidden');
  });

  webview.addEventListener('did-fail-load', (e) => {
    const item = navItem(service.id);
    if (item) item.classList.remove('loading');
    if (e.errorCode === -3 || !e.isMainFrame) return;  // aborted / sub-resource
    entry.overlay.replaceWith(makeOverlay('error', service,
      service.label + ' ne répond pas (' + (e.errorDescription || e.errorCode) + ')'));
    entry.overlay = wrap.querySelector('.overlay');
  });

  return entry;
}

function select(id) {
  const service = state.services.find((s) => s.id === id);
  if (!service) return;

  let entry = state.views.get(id);
  if (!entry) entry = createView(service);

  for (const [vid, v] of state.views) {
    const on = vid === id;
    v.wrap.classList.toggle('active', on);
    const item = navItem(vid);
    if (item) item.classList.toggle('active', on);
  }

  state.current = id;
  window.tiana.setPref('lastTab', id);

  // give a freshly shown guest a frame to size itself
  requestAnimationFrame(() => {
    try { entry.webview.focus(); } catch (_) {}
  });
}

function handleShortcut(name) {
  if (name.startsWith('tab:')) {
    const idx = parseInt(name.slice(4), 10) - 1;
    if (state.services[idx]) select(state.services[idx].id);
    return;
  }
  if (name === 'next' || name === 'prev') {
    const i = state.services.findIndex((s) => s.id === state.current);
    const n = state.services.length;
    const next = (i + (name === 'next' ? 1 : -1) + n) % n;
    select(state.services[next].id);
    return;
  }
  if (name === 'reload') {
    const v = state.views.get(state.current);
    if (v) v.webview.reload();
    return;
  }
  if (name === 'theme') {
    const next = document.body.classList.contains('theme-light') ? 'dark' : 'light';
    applyTheme(next);
    window.tiana.setPref('theme', next);
  }
}

themeBtn.addEventListener('click', () => handleShortcut('theme'));

(async function boot() {
  const cfg = await window.tiana.getConfig();
  state.services = cfg.services || [];
  state.prefs = cfg.prefs || {};
  applyTheme(state.prefs.theme === 'light' ? 'light' : 'dark');
  buildNav();
  const start = state.services.find((s) => s.id === state.prefs.lastTab) || state.services[0];
  if (start) select(start.id);
  window.tiana.onShortcut(handleShortcut);
})();
