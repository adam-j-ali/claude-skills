/* terrain site script. Every piece checks for its own markup, so one file serves every page.
   Loaded with defer. No inline handlers anywhere: the CSP allows no 'unsafe-inline'. */
(function () {
  'use strict';
  var d = document, root = d.documentElement;
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  function $(s, r) { return (r || d).querySelector(s); }
  function $$(s, r) { return [].slice.call((r || d).querySelectorAll(s)); }

  /* ---- curtain (home page, first visit of the session) --------------------------
     Lifts once the first screen is ready: the hero heading's and lede's faces, and
     the hero photo, which is this layout's LCP element. Never window.load, never a
     lazy image. Its own 1000ms deadline, a 700ms minimum so it never just blinks. */
  var cur = $('.curtain');
  if (cur && !root.classList.contains('no-cur')) {
    var bar = $('.cur-bar', cur), done = 0, raw = [];
    var spec = function (el) {
      if (!el || !d.fonts || !d.fonts.load) { return null; }
      var cs = window.getComputedStyle(el);
      return d.fonts.load(cs.fontWeight + ' ' + cs.fontSize + ' ' + cs.fontFamily);
    };
    raw.push(spec($('.hero h1')), spec($('.hero .lede')));
    var hero = $('.hero-bg img');
    if (hero && hero.decode && hero.loading !== 'lazy') { raw.push(hero.decode()); }
    var jobs = raw.map(function (p) {
      return Promise.resolve(p).catch(function () {}).then(function () {
        done += 1;
        if (bar) { bar.style.setProperty('--cur-p', String(Math.max(0.08, done / raw.length))); }
      });
    });
    var deadline = new Promise(function (r) { setTimeout(r, 1000); });
    var minShow = new Promise(function (r) { setTimeout(r, 700); });
    Promise.all([Promise.race([Promise.all(jobs), deadline]), minShow]).then(function () {
      cur.classList.add('lift');
      try { window.sessionStorage.setItem('terrain-cur', '1'); } catch (e) {}
      setTimeout(function () { cur.remove(); }, 900);
    });
  } else if (cur) {
    cur.remove();
  }

  /* ---- mobile menu --------------------------------------------------------------- */
  var nav = $('#nav'), burger = $('#burger');
  if (nav && burger) {
    var set = function (open) {
      nav.classList.toggle('open', open);
      root.classList.toggle('menu-open', open);
      burger.setAttribute('aria-expanded', String(open));
      burger.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
    };
    burger.addEventListener('click', function () { set(!nav.classList.contains('open')); });
    nav.addEventListener('click', function (e) {
      if (e.target.closest && e.target.closest('.menu a')) { set(false); }
    });
    d.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && nav.classList.contains('open')) { set(false); burger.focus(); }
    });
  }

  /* ---- the phone action bar publishes its real height, so the footer can clear it -- */
  var act = $('.actbar');
  var publish = function () {
    var h = act && window.getComputedStyle(act).display !== 'none' ? Math.round(act.getBoundingClientRect().height) : 0;
    root.style.setProperty('--act-h', h + 'px');
  };
  publish();
  window.addEventListener('resize', publish);

  /* ---- reveal -------------------------------------------------------------------------
     Only what starts BELOW the fold is hidden, and only by this script, so nothing on the
     first screen animates in and nothing is hidden when scripts are off. */
  if (!reduce && 'IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (!e.isIntersecting) { return; }
        e.target.classList.add('rv-in');
        e.target.classList.remove('rv-wait');
        io.unobserve(e.target);
      });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
    var fold = window.innerHeight;
    $$('.rv').forEach(function (el) {
      if (el.getBoundingClientRect().top > fold) { el.classList.add('rv-wait'); io.observe(el); }
    });
    window.addEventListener('beforeprint', function () {
      $$('.rv-wait').forEach(function (el) { el.classList.remove('rv-wait'); });
    });
  }

  /* ---- estimate form: Netlify Forms over fetch, the thanks page as the no-JS path ---- */
  var form = $('#quoteForm'), ok = $('#formOk'), err = $('#formErr');
  if (form && ok && window.fetch && window.FormData) {
    var sending = false;
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      if (sending) { return; }
      sending = true;
      var btn = $('[type=submit]', form), label = btn.textContent;
      btn.disabled = true;
      btn.textContent = 'Sending';
      if (err) { err.hidden = true; }
      window.fetch('/', { method: 'POST', body: new window.FormData(form) })
        .then(function (r) {
          if (!r.ok) { throw new Error(String(r.status)); }
          form.hidden = true;
          ok.hidden = false;
          ok.focus();
        })
        .catch(function () {
          sending = false;
          btn.disabled = false;
          btn.textContent = label;
          if (err) { err.hidden = false; }
        });
    });
  }
})();
