/*!
 * CSSTools.io — site-wide notifications
 * ------------------------------------------------------------------
 * This is the ONLY file you edit to announce something on the site.
 * Every page loads it with:  <script src="/notifications.js" defer></script>
 *
 * How it behaves
 *   • A bell button appears in the top bar. Its dot shows how many
 *     notifications the visitor hasn't read yet. Clicking it opens a
 *     small panel listing every active notification.
 *   • Notifications NEVER open by themselves. Visitors only see them
 *     when they click the bell. (AUTO_POPUP below is the master switch:
 *     while it is false, the `toast` field is ignored for every
 *     notification, old or new.)
 *
 * Adding a new notification
 *   Add an object to the top of NOTIFICATIONS with a NEW, unique `id`.
 *   Everyone will see it as unread, even people who closed older ones.
 *   Reusing an id means people who already dismissed it won't see it.
 *
 * Fields
 *   id          (required) unique string, e.g. 'color-shades-2026-09'
 *   date        'YYYY-MM-DD' shown in the panel, used for sorting
 *   title       short headline
 *   message     one or two sentences
 *   link        URL to open (optional)
 *   linkText    button label for the link (optional)
 *   swatches    array of hex colors drawn as a strip on the card (optional)
 *   toast       true = pop up once as a toast (only if AUTO_POPUP is true)
 *   toastDelay  ms to wait after page load before the toast appears (default 1200)
 *   maxToastViews  stop popping up after this many page views even if the
 *                  visitor never closed it (default 3, use 0 for unlimited)
 *   pages       only show on these paths (prefix match), e.g. ['/color-palette']
 *   excludePages  never show on these paths (prefix match)
 *   expires     'YYYY-MM-DD' — hidden everywhere after this date
 *
 *   title / message / linkText can be a plain string or a per-language
 *   object: { en: 'New', es: 'Nuevo', 'pt-br': 'Novo', zh: '新' }.
 *   Missing languages fall back to `en`.
 * ------------------------------------------------------------------
 */
(function () {
  'use strict';

  // Master switch: false = notifications only open when the visitor clicks the bell.
  var AUTO_POPUP = false;

  var NOTIFICATIONS = [
    {
      id: 'html-viewer-share-2026-10',
      date: '2026-10-29',
      title: {
        en: 'New: shareable HTML viewer',
        es: 'Nuevo: visor HTML para compartir',
        'pt-br': 'Novo: visualizador HTML compartilhável',
        zh: '新增：可分享的 HTML 查看器',
        ja: '新着：共有できるHTMLビューアー'
      },
      message: {
        en: 'Paste HTML and see a live preview on desktop, tablet and mobile. Click Share to send a link that opens your code, or test any generator\u2019s CSS with one click.',
        es: 'Pega HTML y míralo en vivo en escritorio, tablet y móvil. Pulsa Compartir para enviar un enlace que abre tu código, o prueba el CSS de cualquier generador con un clic.',
        'pt-br': 'Cole HTML e veja a prévia ao vivo em desktop, tablet e celular. Clique em Compartilhar para enviar um link que abre seu código, ou teste o CSS de qualquer gerador com um clique.',
        zh: '粘贴 HTML，即可在桌面、平板和手机尺寸下实时预览。点击“分享”发送可打开代码的链接，或一键测试任意生成器的 CSS。',
        ja: 'HTMLを貼り付けると、デスクトップ・タブレット・スマホのサイズでライブプレビューできます。「共有」でコードを開けるリンクを送ったり、各ジェネレーターのCSSをワンクリックで試せます。'
      },
      link: '/html-viewer',
      linkText: { en: 'Open the HTML viewer', es: 'Abrir el visor HTML', 'pt-br': 'Abrir o visualizador', zh: '打开 HTML 查看器', ja: 'HTMLビューアーを開く' },
      excludePages: ['/html-viewer'],
      expires: '2027-01-31'
    },
    {
      id: 'color-shades-2026-09',
      date: '2026-09-27',
      title: {
        en: 'New: color shade collections',
        es: 'Nuevo: colecciones de tonos de color',
        'pt-br': 'Novo: coleções de tons de cores',
        zh: '新增：颜色色调合集',
        ja: '新着：カラーシェードコレクション'
      },
      message: {
        en: 'Hundreds of named shades of blue, green, red, purple and yellow. Click any swatch to copy its hex code.',
        es: 'Cientos de tonos con nombre de azul, verde, rojo, morado y amarillo. Haz clic en cualquier muestra para copiar su código hex.',
        'pt-br': 'Centenas de tons nomeados de azul, verde, vermelho, roxo e amarelo. Clique em qualquer amostra para copiar o código hex.',
        zh: '数百种命名的蓝、绿、红、紫、黄色调。点击任意色块即可复制十六进制代码。',
        ja: '青・緑・赤・紫・黄の名前付きシェードを数百色収録。スウォッチをクリックするとHEXコードをコピーできます。'
      },
      link: '/color-palette#shade-collections',
      linkText: { en: 'Browse shades', es: 'Ver tonos', 'pt-br': 'Ver tons', zh: '浏览色调', ja: 'シェードを見る' },
      swatches: ['#4169E1', '#228B22', '#DC143C', '#800080', '#FFD700'],
      toast: true,
      excludePages: ['/shades-of-'],
      expires: '2026-12-31'
    }
  ];

  /* ---------------------------------------------------------------- */
  /* Nothing below needs editing for day-to-day announcements.         */
  /* ---------------------------------------------------------------- */

  var STORE_KEY = 'csstools-notifications';
  var path = location.pathname.replace(/\/+$/, '') || '/';
  var lang = detectLang();
  var UI = {
    en: { bell: 'Updates', empty: 'No updates right now.', close: 'Close', dismiss: 'Dismiss notification', heading: "What's new" },
    es: { bell: 'Novedades', empty: 'No hay novedades por ahora.', close: 'Cerrar', dismiss: 'Descartar notificación', heading: 'Novedades' },
    'pt-br': { bell: 'Novidades', empty: 'Nenhuma novidade no momento.', close: 'Fechar', dismiss: 'Dispensar notificação', heading: 'Novidades' },
    zh: { bell: '更新', empty: '暂无更新。', close: '关闭', dismiss: '关闭通知', heading: '最新动态' },
    ja: { bell: 'お知らせ', empty: '現在お知らせはありません。', close: '閉じる', dismiss: '通知を閉じる', heading: 'お知らせ' }
  };
  var ui = UI[lang] || UI.en;

  function detectLang() {
    var seg = path.split('/')[1];
    if (['es', 'pt-br', 'zh', 'ja'].indexOf(seg) !== -1) return seg;
    var l = (document.documentElement.lang || 'en').toLowerCase();
    if (l.indexOf('pt') === 0) return 'pt-br';
    if (l.indexOf('zh') === 0) return 'zh';
    return l.split('-')[0];
  }

  function t(val) {
    if (val == null) return '';
    if (typeof val === 'string') return val;
    return val[lang] || val.en || '';
  }

  // Strip a language prefix so page rules written for '/color-palette' also match '/es/color-palette'
  function basePath() {
    return path.replace(/^\/(es|pt-br|zh|ja)(?=\/|$)/, '') || '/';
  }

  function matches(list) {
    var p = basePath();
    return list.some(function (prefix) {
      prefix = prefix.replace(/\/+$/, '') || '/';
      return prefix === '/' ? p === '/' : p.indexOf(prefix) === 0;
    });
  }

  function load() {
    try {
      var s = JSON.parse(localStorage.getItem(STORE_KEY) || '{}');
      return { read: s.read || [], dismissed: s.dismissed || [], views: s.views || {} };
    } catch (e) {
      return { read: [], dismissed: [], views: {} };
    }
  }
  var store = load();
  function save() {
    try { localStorage.setItem(STORE_KEY, JSON.stringify(store)); } catch (e) { /* private mode: fail quietly */ }
  }
  function add(list, id) { if (store[list].indexOf(id) === -1) store[list].push(id); }

  var today = new Date().toISOString().slice(0, 10);
  var active = NOTIFICATIONS.filter(function (n) {
    if (!n || !n.id) return false;
    if (n.expires && today > n.expires) return false;
    if (n.pages && n.pages.length && !matches(n.pages)) return false;
    if (n.excludePages && n.excludePages.length && matches(n.excludePages)) return false;
    return true;
  }).sort(function (a, b) { return (b.date || '').localeCompare(a.date || ''); });

  // Forget ids that no longer exist so storage never grows forever
  var allIds = NOTIFICATIONS.map(function (n) { return n.id; });
  store.read = store.read.filter(function (id) { return allIds.indexOf(id) !== -1; });
  store.dismissed = store.dismissed.filter(function (id) { return allIds.indexOf(id) !== -1; });
  Object.keys(store.views).forEach(function (id) { if (allIds.indexOf(id) === -1) delete store.views[id]; });

  /* ---------------- styles ---------------- */
  var css = '' +
    '.ctn-bell{position:relative;display:inline-flex;align-items:center;justify-content:center;width:34px;height:34px;padding:0;border-radius:8px;border:1px solid var(--border,#2a2a3d);background:var(--surface2,#1c1c28);color:var(--text,#f0f0ff);cursor:pointer;transition:border-color .15s,background .15s;flex-shrink:0}' +
    '.ctn-bell:hover{border-color:var(--accent,#7c6fff)}' +
    '.ctn-bell:focus-visible,.ctn-close:focus-visible,.ctn-link:focus-visible{outline:2px solid var(--accent,#7c6fff);outline-offset:2px}' +
    '.ctn-bell svg{width:17px;height:17px}' +
    '.ctn-bell[data-fixed]{position:fixed;top:16px;right:68px;width:44px;height:44px;border-radius:10px;z-index:201;box-shadow:0 2px 8px rgba(0,0,0,.3)}' +
    '.ctn-bell[data-fixed="solo"]{right:16px}' +
    '.ctn-dot{position:absolute;top:-5px;right:-5px;min-width:18px;height:18px;padding:0 5px;border-radius:9px;background:var(--accent2,#ff6fb0);color:#fff;font:700 .62rem/18px var(--font,sans-serif);text-align:center;box-shadow:0 0 0 2px var(--bg,#0a0a0f)}' +
    '.ctn-dot[hidden]{display:none}' +
    '.ctn-panel{position:fixed;z-index:1001;width:min(340px,calc(100vw - 24px));max-height:min(70vh,520px);overflow-y:auto;background:var(--surface,#13131a);border:1px solid var(--border,#2a2a3d);border-radius:14px;box-shadow:0 18px 50px rgba(0,0,0,.45);font-family:var(--font,sans-serif);color:var(--text,#f0f0ff)}' +
    '.ctn-panel[hidden]{display:none}' +
    '.ctn-panel-head{display:flex;align-items:center;justify-content:space-between;padding:14px 16px 10px;border-bottom:1px solid var(--border,#2a2a3d);font-weight:800;font-size:.9rem}' +
    '.ctn-item{padding:14px 16px;border-bottom:1px solid var(--border,#2a2a3d)}' +
    '.ctn-item:last-child{border-bottom:0}' +
    '.ctn-item.is-unread{background:color-mix(in srgb,var(--accent,#7c6fff) 7%,transparent)}' +
    '.ctn-empty{padding:28px 16px;text-align:center;color:var(--muted,#7070a0);font-size:.8rem}' +
    '.ctn-date{font-size:.66rem;color:var(--muted,#7070a0);margin-bottom:4px;font-family:var(--mono,monospace)}' +
    '.ctn-title{font-weight:800;font-size:.86rem;line-height:1.3;margin-bottom:4px}' +
    '.ctn-msg{font-size:.76rem;line-height:1.55;color:var(--muted,#7070a0)}' +
    '.ctn-strip{display:flex;height:6px;border-radius:3px;overflow:hidden;margin-bottom:10px}' +
    '.ctn-strip span{flex:1}' +
    '.ctn-link{display:inline-block;margin-top:10px;font-weight:700;font-size:.74rem;color:#fff;text-decoration:none;padding:6px 12px;border-radius:7px;background:linear-gradient(135deg,var(--accent,#7c6fff),var(--accent2,#ff6fb0))}' +
    '.ctn-link:hover{opacity:.9}' +
    '.ctn-close{flex-shrink:0;width:26px;height:26px;border:0;border-radius:6px;background:transparent;color:var(--muted,#7070a0);font-size:1.1rem;line-height:1;cursor:pointer}' +
    '.ctn-close:hover{background:var(--surface2,#1c1c28);color:var(--text,#f0f0ff)}' +
    '.ctn-toast{position:fixed;right:24px;bottom:24px;z-index:1000;width:min(340px,calc(100vw - 24px));background:var(--surface,#13131a);border:1px solid var(--border,#2a2a3d);border-radius:14px;box-shadow:0 18px 50px rgba(0,0,0,.45);font-family:var(--font,sans-serif);color:var(--text,#f0f0ff);overflow:hidden;opacity:0;transform:translateY(14px);transition:opacity .3s,transform .35s cubic-bezier(.16,1,.3,1)}' +
    '.ctn-toast.is-in{opacity:1;transform:none}' +
    '.ctn-toast .ctn-strip{height:8px;border-radius:0;margin:0}' +
    '.ctn-toast-body{display:flex;gap:10px;align-items:flex-start;padding:14px 12px 14px 16px}' +
    '.ctn-toast-text{flex:1;min-width:0}' +
    '@media (max-width:768px){.ctn-bell[data-fixed]{top:9px;right:58px;width:34px;height:34px;border-radius:8px;box-shadow:none}.ctn-bell[data-fixed="solo"]{right:12px}.ctn-toast{right:12px;left:12px;bottom:auto;top:64px;width:auto;transform:translateY(-14px)}}' +
    '@media (prefers-reduced-motion:reduce){.ctn-toast{transition:opacity .2s;transform:none}}';

  var bellSvg = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 8a6 6 0 1 1 12 0c0 7 3 9 3 9H3s3-2 3-9"/><path d="M10.3 21a1.94 1.94 0 0 0 3.4 0"/></svg>';

  function esc(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function strip(n) {
    if (!n.swatches || !n.swatches.length) return '';
    return '<div class="ctn-strip" aria-hidden="true">' + n.swatches.map(function (c) {
      return '<span style="background:' + esc(c) + '"></span>';
    }).join('') + '</div>';
  }
  function fmtDate(d) {
    if (!d) return '';
    try {
      return new Date(d + 'T00:00:00').toLocaleDateString(document.documentElement.lang || 'en', { year: 'numeric', month: 'short', day: 'numeric' });
    } catch (e) { return d; }
  }
  function linkHtml(n) {
    if (!n.link) return '';
    return '<a class="ctn-link" href="' + esc(n.link) + '" data-id="' + esc(n.id) + '">' + esc(t(n.linkText) || 'Learn more') + '</a>';
  }

  /* ---------------- bell + panel ---------------- */
  var bells = [];
  var panel, openBell = null;

  function unreadCount() {
    return active.filter(function (n) { return store.read.indexOf(n.id) === -1; }).length;
  }

  function updateDots() {
    var c = unreadCount();
    bells.forEach(function (b) {
      var dot = b.querySelector('.ctn-dot');
      dot.textContent = c > 9 ? '9+' : String(c);
      dot.hidden = c === 0;
      b.setAttribute('aria-label', ui.bell + (c ? ' (' + c + ')' : ''));
    });
  }

  function makeBell(fixedMode) {
    var b = document.createElement('button');
    b.type = 'button';
    b.className = 'ctn-bell';
    b.setAttribute('aria-haspopup', 'dialog');
    b.setAttribute('aria-expanded', 'false');
    if (fixedMode) b.setAttribute('data-fixed', fixedMode);
    b.innerHTML = bellSvg + '<span class="ctn-dot" hidden></span>';
    b.addEventListener('click', function (e) {
      e.stopPropagation();
      if (openBell === b) closePanel(); else openPanel(b);
    });
    bells.push(b);
    return b;
  }

  function renderPanel() {
    var items = active.length ? active.map(function (n) {
      var unread = store.read.indexOf(n.id) === -1;
      return '<div class="ctn-item' + (unread ? ' is-unread' : '') + '">' + strip(n) +
        (n.date ? '<div class="ctn-date">' + esc(fmtDate(n.date)) + '</div>' : '') +
        '<div class="ctn-title">' + esc(t(n.title)) + '</div>' +
        '<div class="ctn-msg">' + esc(t(n.message)) + '</div>' + linkHtml(n) + '</div>';
    }).join('') : '<div class="ctn-empty">' + esc(ui.empty) + '</div>';
    panel.innerHTML = '<div class="ctn-panel-head"><span>' + esc(ui.heading) + '</span>' +
      '<button type="button" class="ctn-close" aria-label="' + esc(ui.close) + '">×</button></div>' + items;
    panel.querySelector('.ctn-close').addEventListener('click', function () { closePanel(true); });
  }

  function positionPanel(bell) {
    var r = bell.getBoundingClientRect();
    var w = panel.offsetWidth;
    var left = Math.min(Math.max(12, r.right - w), window.innerWidth - w - 12);
    panel.style.top = (r.bottom + 8) + 'px';
    panel.style.left = left + 'px';
  }

  function openPanel(bell) {
    if (!panel) {
      panel = document.createElement('div');
      panel.className = 'ctn-panel';
      panel.setAttribute('role', 'dialog');
      panel.setAttribute('aria-label', ui.heading);
      panel.hidden = true;
      document.body.appendChild(panel);
      panel.addEventListener('click', function (e) { e.stopPropagation(); });
    }
    renderPanel();
    panel.hidden = false;
    positionPanel(bell);
    if (openBell) openBell.setAttribute('aria-expanded', 'false');
    openBell = bell;
    bell.setAttribute('aria-expanded', 'true');
    // Opening the panel counts as reading everything in it, and retires any pending toast
    active.forEach(function (n) { add('read', n.id); if (n.toast) add('dismissed', n.id); });
    save();
    updateDots();
    removeToast();
    var first = panel.querySelector('.ctn-link, .ctn-close');
    if (first) first.focus({ preventScroll: true });
  }

  function closePanel(returnFocus) {
    if (!panel || panel.hidden) return;
    panel.hidden = true;
    if (openBell) {
      openBell.setAttribute('aria-expanded', 'false');
      if (returnFocus) openBell.focus();
    }
    openBell = null;
  }

  function mountBells() {
    var hasSbTab = !!document.getElementById('sbTab');
    var slot = document.querySelector('[data-notifications-slot]');
    var mobileSlot = document.querySelector('.sbtb-right, .topbar-right');
    var headerNav = document.querySelector('header nav');

    if (slot) {
      slot.appendChild(makeBell());
      return;
    }
    if (hasSbTab) {
      // Desktop: floats beside the hamburger. Mobile: sits inside the top bar.
      var desk = makeBell('beside');
      document.body.appendChild(desk);
      var mq = window.matchMedia('(max-width: 768px)');
      var mob = null;
      if (mobileSlot) {
        mob = makeBell();
        mobileSlot.insertBefore(mob, mobileSlot.firstChild);
      }
      // Hide whichever bell doesn't apply; with no mobile bar, the floating bell moves to the corner
      var sync = function () {
        if (mob) desk.style.display = mq.matches ? 'none' : '';
        else desk.setAttribute('data-fixed', mq.matches ? 'solo' : 'beside');
        if (openBell) closePanel();
      };
      sync();
      if (mq.addEventListener) mq.addEventListener('change', sync); else mq.addListener(sync);
      return;
    }
    if (headerNav) {
      var toggle = headerNav.querySelector('.theme-toggle');
      var b = makeBell();
      if (toggle) headerNav.insertBefore(b, toggle); else headerNav.appendChild(b);
      return;
    }
    document.body.appendChild(makeBell('solo'));
  }

  /* ---------------- toast ---------------- */
  var toastEl = null;

  function removeToast() {
    if (!toastEl) return;
    var el = toastEl;
    toastEl = null;
    el.classList.remove('is-in');
    setTimeout(function () { if (el.parentNode) el.parentNode.removeChild(el); }, 350);
  }

  function dismissToast(n) {
    add('dismissed', n.id);
    add('read', n.id);
    save();
    updateDots();
    removeToast();
  }

  function showToast(n) {
    var max = n.maxToastViews == null ? 3 : n.maxToastViews;
    store.views[n.id] = (store.views[n.id] || 0) + 1;
    if (max && store.views[n.id] >= max) add('dismissed', n.id); // last automatic appearance
    save();

    toastEl = document.createElement('div');
    toastEl.className = 'ctn-toast';
    toastEl.setAttribute('role', 'status');
    toastEl.setAttribute('aria-live', 'polite');
    toastEl.innerHTML = strip(n) + '<div class="ctn-toast-body"><div class="ctn-toast-text">' +
      '<div class="ctn-title">' + esc(t(n.title)) + '</div>' +
      '<div class="ctn-msg">' + esc(t(n.message)) + '</div>' + linkHtml(n) + '</div>' +
      '<button type="button" class="ctn-close" aria-label="' + esc(ui.dismiss) + '">×</button></div>';
    document.body.appendChild(toastEl);
    toastEl.querySelector('.ctn-close').addEventListener('click', function () { dismissToast(n); });
    var a = toastEl.querySelector('.ctn-link');
    if (a) a.addEventListener('click', function () { add('dismissed', n.id); add('read', n.id); save(); });
    requestAnimationFrame(function () { requestAnimationFrame(function () { if (toastEl) toastEl.classList.add('is-in'); }); });
  }

  function maybeToast() {
    if (!AUTO_POPUP) return; // notifications only open from the bell
    var n = active.filter(function (x) {
      return x.toast && store.dismissed.indexOf(x.id) === -1 && store.read.indexOf(x.id) === -1;
    })[0];
    if (!n) return;
    setTimeout(function () { if (!openBell) showToast(n); }, n.toastDelay == null ? 1200 : n.toastDelay);
  }

  /* ---------------- init ---------------- */
  function init() {
    var style = document.createElement('style');
    style.textContent = css;
    document.head.appendChild(style);

    // Links inside the panel mark that notification as read
    document.addEventListener('click', function (e) {
      var a = e.target.closest && e.target.closest('.ctn-link');
      if (a && a.getAttribute('data-id')) { add('read', a.getAttribute('data-id')); save(); }
      if (panel && !panel.hidden && !(e.target.closest && e.target.closest('.ctn-panel'))) closePanel();
    });
    document.addEventListener('keydown', function (e) {
      if (e.key !== 'Escape') return;
      if (panel && !panel.hidden) closePanel(true);
      else if (toastEl) toastEl.querySelector('.ctn-close').click();
    });
    window.addEventListener('resize', function () { if (openBell && panel && !panel.hidden) positionPanel(openBell); });
    window.addEventListener('scroll', function () { if (openBell && panel && !panel.hidden) positionPanel(openBell); }, { passive: true });

    mountBells();
    updateDots();
    save();
    maybeToast();
  }

  // Small public API for testing from the console:
  //   CSSToolsNotifications.reset()  → forget everything this browser has seen
  window.CSSToolsNotifications = {
    list: function () { return active.slice(); },
    reset: function () { try { localStorage.removeItem(STORE_KEY); } catch (e) {} location.reload(); }
  };

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
