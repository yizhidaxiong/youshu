(function () {
  var cfg = window.YOUSHU_SITE || {};
  var files = cfg.files || {};

  function $(sel, root) { return (root || document).querySelector(sel); }
  function $all(sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); }

  var header = $('.site-header');
  function onScroll() {
    if (!header) return;
    header.classList.toggle('scrolled', window.scrollY > 8);
  }
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  var navToggle = $('.nav-toggle');
  if (navToggle) {
    navToggle.addEventListener('click', function () {
      var open = document.body.classList.toggle('menu-open');
      navToggle.setAttribute('aria-expanded', open ? 'true' : 'false');
      navToggle.innerHTML = open
        ? '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M6 6l12 12M18 6L6 18"/></svg>'
        : '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M4 7h16M4 12h16M4 17h16"/></svg>';
    });
    $all('.mobile-menu a').forEach(function (a) {
      a.addEventListener('click', function () {
        document.body.classList.remove('menu-open');
        navToggle.setAttribute('aria-expanded', 'false');
      });
    });
  }

  $all('[data-year]').forEach(function (el) { el.textContent = String(new Date().getFullYear()); });

  function bindFileLinks() {
    $all('[data-file]').forEach(function (el) {
      var key = el.getAttribute('data-file');
      var f = files[key];
      if (!f) return;
      if (f.raw) el.setAttribute('href', f.raw);
      if (el.hasAttribute('download')) el.setAttribute('download', f.name || '');
    });
    $all('[data-file-name]').forEach(function (el) {
      var key = el.getAttribute('data-file-name');
      var f = files[key];
      if (f && f.name) el.textContent = f.name;
    });
    $all('[data-file-size]').forEach(function (el) {
      var key = el.getAttribute('data-file-size');
      var f = files[key];
      if (f && f.size) el.textContent = f.size;
    });
    $all('[data-file-sha]').forEach(function (el) {
      var key = el.getAttribute('data-file-sha');
      var f = files[key];
      if (f && f.sha256) el.textContent = f.sha256;
    });
    $all('[data-version]').forEach(function (el) { if (cfg.version) el.textContent = cfg.version; });
    $all('[data-version-full]').forEach(function (el) { if (cfg.versionFull) el.textContent = cfg.versionFull; });
    $all('[data-release-date]').forEach(function (el) { if (cfg.releaseDate) el.textContent = cfg.releaseDate; });
    $all('[data-repo-url]').forEach(function (el) { if (cfg.repoUrl) el.setAttribute('href', cfg.repoUrl); });
    $all('[data-pages-url]').forEach(function (el) { if (cfg.pagesUrl) el.setAttribute('href', cfg.pagesUrl); });
    $all('[data-sponsor-url]').forEach(function (el) { if (cfg.sponsorUrl) el.setAttribute('href', cfg.sponsorUrl); });
  }
  bindFileLinks();

  var dialog = $('#site-dialog');
  function showDialog(title, text, actionHtml) {
    if (!dialog) return;
    var t = $('[data-dialog-title]', dialog);
    var p = $('[data-dialog-text]', dialog);
    var extra = $('[data-dialog-extra]', dialog);
    if (t) t.textContent = title || '';
    if (p) p.textContent = text || '';
    if (extra) extra.innerHTML = actionHtml || '';
    if (dialog.showModal) dialog.showModal(); else dialog.setAttribute('open', 'open');
  }
  if (dialog) {
    $all('[data-dialog-close]', dialog).forEach(function (b) {
      b.addEventListener('click', function () {
        if (dialog.close) dialog.close(); else dialog.removeAttribute('open');
      });
    });
    dialog.addEventListener('click', function (e) {
      if (e.target === dialog) { if (dialog.close) dialog.close(); }
    });
  }

  $all('[data-quark]').forEach(function (el) {
    if (cfg.quarkUrl) {
      el.setAttribute('href', cfg.quarkUrl);
      el.setAttribute('target', '_blank');
      el.setAttribute('rel', 'noopener');
      $all('[data-quark-empty]').forEach(function (n) { n.hidden = true; });
      $all('[data-quark-url-note]').forEach(function (n) { n.hidden = !!cfg.quarkCode; });
    } else {
      el.setAttribute('href', '#');
    }
    el.addEventListener('click', function (e) {
      if (cfg.quarkUrl) return;
      e.preventDefault();
      var winHref = (files.windows && files.windows.raw) || (cfg.repoUrl ? cfg.repoUrl + '/tree/main/downloads' : '#');
      showDialog(
        '夸克网盘下载',
        '夸克网盘分享链接尚未配置。你可以直接使用 GitHub 直链下载 Windows 或 Android 安装包，速度同样稳定。',
        '<a class="btn btn-primary btn-sm" href="' + winHref + '" target="_blank" rel="noopener">改用 GitHub 下载</a>'
      );
    });
  });

  if (cfg.quarkCode) {
    $all('[data-quark-code]').forEach(function (el) { el.textContent = cfg.quarkCode; });
    $all('[data-quark-copy]').forEach(function (el) { el.setAttribute('data-copy', cfg.quarkCode); });
    $all('[data-quark-code-wrap]').forEach(function (el) { el.hidden = false; });
    $all('[data-quark-empty]').forEach(function (el) { el.hidden = true; });
  }

  $all('[data-copy]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var text = btn.getAttribute('data-copy');
      var done = function () {
        var old = btn.textContent;
        btn.textContent = '已复制';
        setTimeout(function () { btn.textContent = old; }, 1600);
      };
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(done, function () {});
      } else {
        var ta = document.createElement('textarea');
        ta.value = text; document.body.appendChild(ta); ta.select();
        try { document.execCommand('copy'); done(); } catch (e) {}
        ta.remove();
      }
    });
  });

  var revealEls = $all('[data-reveal]');
  var reduceMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if ('IntersectionObserver' in window && revealEls.length && !reduceMotion) {
    document.documentElement.classList.add('reveal-on');
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) {
          en.target.classList.add('in');
          io.unobserve(en.target);
        }
      });
    }, { threshold: 0.06, rootMargin: '0px 0px -30px 0px' });
    revealEls.forEach(function (el, i) {
      el.style.transitionDelay = (Math.min(i % 4, 3) * 55) + 'ms';
      io.observe(el);
    });
    var revealAll = function () { revealEls.forEach(function (el) { el.classList.add('in'); }); };
    setTimeout(revealAll, 1100);
    window.addEventListener('load', function () { setTimeout(revealAll, 500); });
  }
})();
