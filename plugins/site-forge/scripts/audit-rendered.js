/* audit-rendered.js — the craft-floor checks that ONLY a real viewport can see.
 *
 * WHY THIS EXISTS
 * ---------------
 * audit-seo.py reads markup, so it can check an <h1> but it can never check
 * whether a button is 44px tall or whether an image is four times bigger than
 * the box it lands in. Those need layout. A 2026-08-08 competitor teardown
 * measured four such defects on other people's sites and then found that
 * EVERY ONE OF THEM WAS UNGATED IN OURS — four rules with no check, which is
 * the exact "having the rule is not having the check" failure.
 *
 * HOW TO RUN
 * ----------
 * chrome-devtools MCP:
 *   1. new_page <url>
 *   2. emulate  viewport: "390x844x3,mobile,touch"      <- REQUIRED. Desktop
 *      hides every one of these; resize_page is floored at ~500px and is NOT
 *      a phone-width check.
 *   3. navigate_page type=reload ignoreCache=true       <- cold, or the weight
 *      numbers are fiction
 *   4. evaluate_script with the body of this file as the function
 *
 * Run it a SECOND time without ignoreCache. Cold-vs-warm is a diagnosis: if a
 * page is still slow warm (near-zero transfer), the cost is execution, not
 * payload.
 *
 * IT PRINTS ITS COUNTS BEFORE ITS VERDICTS. A gate that cannot see its subject
 * reads exactly like a pass, so `inspected` is always reported and a zero
 * count returns BLIND rather than OK.
 *
 * CHECKS
 * ------
 *   tap-targets · lazy-below-fold · image-sized-to-box · page weight
 *   h-overflow          the page scrolls sideways
 *   clipped-overflow    the page does NOT scroll sideways and content is cut off
 *                       anyway. These are different failures and the first check
 *                       is structurally blind to the second: an overflow:hidden
 *                       ancestor absorbs the excess, so scrollWidth-clientWidth
 *                       reads a clean 0 while content is unreachable. Added
 *                       2026-08-10 after shipping 6,627px of clipped card header
 *                       past a mobile pass that reported 0px of overflow.
 *   scrollbar-gutter · rendered <head> (the SPA trap)
 *
 * TUNING NOTE for clipped-overflow: six exclusions, each learned from a
 * different real site (display:contents parents, position:fixed, non-clipping
 * parents, SVG internals, off-canvas skip links, and carousel slides parked
 * off-frame). Do not simplify it to "wider than its parent" — that fires on
 * every site we build. Validated 0/0/0 on three live builds and 12 on the same
 * build with the original CSS injected back in.
 */
() => {
  const R = (n) => Math.round(n);
  const vw = innerWidth, vh = innerHeight;
  const out = { viewport: `${vw}x${vh}@${devicePixelRatio}`, inspected: {}, findings: [], notes: [] };
  const F = (sev, code, msg, detail) =>
    out.findings.push(detail ? { sev, code, msg, detail } : { sev, code, msg });

  if (vw > 500) out.notes.push(
    `viewport is ${vw}px — NOT a phone. Re-run under emulate "390x844x3,mobile,touch"; ` +
    `every finding below is desktop-only and the mobile ones are invisible from here.`);

  /* ---- 1. TAP TARGETS -------------------------------------------------
     Craft floor: 44px for a STANDALONE control. WCAG 2.5.8 exempts links
     inline in a sentence, and so do we — a 20px word inside a paragraph is
     not a button and flagging it is how a gate gets ignored. */
  const inlineProse = (e) => {
    const p = e.parentElement;
    if (!p) return false;
    if (!/^(P|LI|SPAN|SMALL|EM|STRONG|TD|FIGCAPTION|BLOCKQUOTE|LABEL)$/.test(p.tagName)) return false;
    const own = (e.textContent || '').trim();
    const all = (p.textContent || '').trim();
    return all.length > own.length + 12;          // real surrounding sentence
  };
  /* Our own build standard REQUIRES an opacity:0 native <select> and file
     <input> sitting under a themed control — the UA file button is never
     shown. Those are proxies, not tap targets, and flagging them is a false
     positive that got this gate corrected on its first fleet run (2 of 7 hits
     on a live client site). Effective opacity must be walked up the
     ancestors, since the wrapper is usually what hides them. */
  const effOpacity = (e) => {
    let o = 1, n = e;
    while (n && n !== document.body) { o *= +getComputedStyle(n).opacity; n = n.parentElement; }
    return o;
  };
  const all = [...document.querySelectorAll(
    'a[href],button,[role=button],input:not([type=hidden]),select,textarea,summary,[tabindex]:not([tabindex="-1"])')]
    .filter(e => {
      const r = e.getBoundingClientRect(), s = getComputedStyle(e);
      return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none';
    });
  /* Name the ancestor doing the hiding. That single field is what makes an
     exclusion auditable: on a real run it separated "themed-select proxy"
     (correct to skip) from "closed mobile submenu" (correct to skip) from a
     scroll-reveal `.rv{opacity:0}` block (NOT correct to skip — the gate
     would go blind over most of the page). */
  const hiddenBy = (e) => {
    let n = e;
    while (n && n !== document.body) {
      if (+getComputedStyle(n).opacity < 0.05)
        return n === e ? 'self' : n.tagName + '.' + ((n.className + '').split(' ')[0] || '');
      n = n.parentElement;
    }
    return '?';
  };
  const hidden = all.filter(e => effOpacity(e) < 0.05);
  const controls = all.filter(e => effOpacity(e) >= 0.05);
  out.inspected.controls = controls.length;
  out.inspected.hiddenControlsExcluded = hidden.length;
  if (hidden.length) {
    const grouped = {};
    hidden.forEach(e => { const k = `${e.tagName.toLowerCase()} hidden by ${hiddenBy(e)}`;
      grouped[k] = (grouped[k] || 0) + 1; });
    out.notes.push(`excluded ${hidden.length} opacity-0 control(s): ` +
      Object.entries(grouped).map(([k, v]) => `${v}x ${k}`).join('; '));
    /* Blindness guard. If a large share of the page's controls are invisible,
       this is probably unrevealed scroll-reveal content and the run is not a
       pass — it is a partial measurement wearing a pass. */
    if (hidden.length > 0.15 * all.length) F('BLIND', 'reveal-gated',
      `${hidden.length}/${all.length} controls are opacity-0 — if these are scroll-reveal ` +
      `(.rv/.reveal) rather than themed-control proxies, this run measured only part of the ` +
      `page. Scroll to the bottom, or force the reveal class on, and re-run.`);
  }
  /* A control's BOX is not its TAP AREA. The documented pattern for a small visual
     control is to leave the element small and expand the hit region with a centred
     absolutely-positioned ::before/::after — pseudo-elements are hit-testable, so the
     thumb target is 44px even though getBoundingClientRect() reports 30x16.
     Measuring the box flagged five hero rotator dots on a PAYING CLIENT's site that
     already had a working 44x44 ::after expander, and "fixing" them stretched the
     visible dot into a 44px bar. So: measure first (cheap), then HIT-TEST anything
     that looks small before calling it a failure (authoritative). */
  const hitOK = (e) => {
    const r = e.getBoundingClientRect();
    const cx = r.left + r.width / 2, cy = r.top + r.height / 2;
    if (cy < 0 || cy > innerHeight || cx < 0 || cx > innerWidth) return null;  // offscreen: cannot test
    // 21, not 22. A 44px expander spans exactly centre±22, so probing AT 22 samples
    // the boundary pixel and flips on rounding: measured true at ±21.5 and false at
    // ±22 on the same element. 21 confirms >=42px, inside the floor's rounding.
    const need = 21;
    const owns = (x, y) => { const t = document.elementFromPoint(x, y);
                             return !!t && (t === e || e.contains(t)); };
    const vert = (r.height >= 44) || (owns(cx, cy - need) && owns(cx, cy + need));
    const horz = (r.width  >= 44) || (owns(cx - need, cy) && owns(cx + need, cy));
    return vert && horz;
  };
  let unverifiable = 0;
  const small = controls.filter(e => {
    if (inlineProse(e)) return false;
    const r = e.getBoundingClientRect();
    if (!(r.height < 44 || r.width < 24)) return false; // box already passes
    const ok = hitOK(e);
    if (ok === null) { unverifiable++; return false; }   // offscreen, not a finding
    return !ok;                                          // small box AND small hit area
  });
  if (unverifiable) out.notes.push(
    `${unverifiable} small control(s) were off-screen so their hit area could not be ` +
    `probed; scroll them into view and re-run if they matter.`);
  if (!controls.length) F('BLIND', 'tap-targets',
    'found ZERO interactive controls — the gate cannot see its subject');
  else if (small.length) F('HIGH', 'tap-targets',
    `${small.length}/${controls.length} standalone controls under the 44px floor`,
    small.slice(0, 12).map(e => ({
      tag: e.tagName, cls: (e.className + '').slice(0, 34),
      txt: (e.innerText || e.value || e.getAttribute('aria-label') || '').trim().slice(0, 26),
      h: R(e.getBoundingClientRect().height), w: R(e.getBoundingClientRect().width) })));

  /* ---- 2 & 3. IMAGES: oversizing and eager-below-the-fold ------------- */
  const imgs = [...document.images].filter(i => i.getBoundingClientRect().width > 0);
  out.inspected.images = document.images.length;
  if (!document.images.length) {
    out.notes.push('no <img> on this page — image checks skipped, not passed');
  } else {
    /* Oversizing. Compare intrinsic pixels to the CSS box AT THIS DPR. A 3x
       phone legitimately wants ~3x the CSS width, so the floor is dpr*1.6 —
       anything past that is bytes nobody can see. */
    const cap = Math.max(2, devicePixelRatio * 1.6);
    const over = imgs.map(i => {
      const w = i.getBoundingClientRect().width;
      return { src: (i.currentSrc || i.src).split('/').pop().split('?')[0].slice(0, 46),
               nat: i.naturalWidth, css: R(w), ratio: +(i.naturalWidth / w).toFixed(1) };
    }).filter(x => x.nat > 0 && x.ratio > cap).sort((a, b) => b.ratio - a.ratio);
    if (over.length) F('MED', 'image-oversized',
      `${over.length}/${imgs.length} images have more than ${cap.toFixed(1)}x the intrinsic ` +
      `pixels their box can show`, over.slice(0, 10));

    /* Eager below the fold. Deferring the FETCH is right; the decode warm-up
       after reveal is the separate half of that rule and is not checked here. */
    const below = imgs.filter(i => i.getBoundingClientRect().top > vh);
    const eagerBelow = below.filter(i => i.loading !== 'lazy');
    out.inspected.imagesBelowFold = below.length;
    if (below.length && eagerBelow.length > 6) F('HIGH', 'eager-below-fold',
      `${eagerBelow.length} of ${below.length} below-fold images are NOT lazy — they ` +
      `compete with the hero for bandwidth`,
      eagerBelow.slice(0, 8).map(i => (i.currentSrc || i.src).split('/').pop().slice(0, 44)));

    const noDim = imgs.filter(i => !i.getAttribute('width') || !i.getAttribute('height'));
    if (noDim.length) F('LOW', 'image-no-dims',
      `${noDim.length}/${imgs.length} images have no width/height attributes (layout shift)`);
  }

  /* ---- 4. WEIGHT ------------------------------------------------------
     One total is a complaint; a breakdown is a diagnosis. And sort by size
     first: "heavy page" and "two bad exports" need opposite advice. */
  const res = performance.getEntriesByType('resource');
  const nav = performance.getEntriesByType('navigation')[0] || {};
  out.inspected.requests = res.length;
  const kb = (n) => R(n / 1024);
  const total = res.reduce((s, r) => s + (r.transferSize || 0), 0) + (nav.transferSize || 0);
  const warm = total < 60 * 1024 && res.length > 12;
  const byType = {};
  res.forEach(r => { const t = r.initiatorType || 'other';
    (byType[t] = byType[t] || { n: 0, kb: 0 }).n++; byType[t].kb += (r.transferSize || 0) / 1024; });
  out.weight = {
    cacheState: warm ? 'WARM (weight numbers are meaningless; timings are execution-only)' : 'cold',
    totalKB: kb(total), requests: res.length,
    byType: Object.fromEntries(Object.entries(byType)
      .sort((a, b) => b[1].kb - a[1].kb).map(([k, v]) => [k, `${v.n} req / ${R(v.kb)}KB`])),
    biggest: res.map(r => ({ f: r.name.split('/').pop().split('?')[0].slice(0, 46), kb: kb(r.transferSize || 0) }))
      .sort((a, b) => b.kb - a.kb).slice(0, 6),
    domContentLoaded: R(nav.domContentLoadedEventEnd || 0),
    loadEvent: R(nav.loadEventEnd || 0),
    responseEnd: R(nav.responseEnd || 0),
  };
  if (!warm) {
    if (total > 2.5 * 1024 * 1024) F('HIGH', 'page-weight',
      `${kb(total)}KB over ${res.length} requests on a phone`);
    const hogs = res.filter(r => (r.transferSize || 0) > 400 * 1024);
    if (hogs.length) F('HIGH', 'asset-too-big',
      `${hogs.length} single asset(s) over 400KB` +
      (total ? ` — they are ${R(hogs.reduce((s, r) => s + r.transferSize, 0) / total * 100)}% of the page` : ''),
      hogs.map(r => ({ f: r.name.split('/').pop().split('?')[0].slice(0, 46), kb: kb(r.transferSize) })));
    if ((nav.loadEventEnd || 0) > 5000) F('HIGH', 'slow-load',
      `load event at ${R(nav.loadEventEnd)}ms`);
  } else {
    out.notes.push('WARM cache: re-run with ignoreCache:true for real weight. ' +
      'If timings are still slow at this transfer size, the cost is EXECUTION, not payload.');
  }

  /* ---- 5. LAYOUT ------------------------------------------------------ */
  const de = document.documentElement;

  /* SCROLLABLE overflow: the page itself is wider than the viewport. */
  if (de.scrollWidth > vw + 1) {
    const wide = [...document.querySelectorAll('body *')]
      .filter(e => { const r = e.getBoundingClientRect(); return r.width > 0 && r.right > vw + 2; })
      .sort((a, b) => b.getBoundingClientRect().right - a.getBoundingClientRect().right);
    F('HIGH', 'h-overflow', `page scrolls horizontally (${de.scrollWidth}px vs ${vw}px viewport)`,
      wide.slice(0, 5).map(e => ({ tag: e.tagName, cls: (e.className + '').slice(0, 40),
        right: R(e.getBoundingClientRect().right) })));
  }

  /* CLIPPED overflow — the one the page-level scalar above is structurally blind to.
     `scrollWidth - clientWidth === 0` says the page does not SCROLL sideways. It does
     NOT say the content fits: an ancestor with overflow:hidden (every card with a
     border-radius has one) absorbs the excess, so the page measures perfectly clean
     while content is cut off and UNREACHABLE — no scrollbar, no gesture, nothing.
     Reported live as "cut off sideways and i cant scroll to get to it" on a build
     whose page-level check read 0px, hiding 351px of card header.

     TUNED, because the naive form ("wider than its parent") cried wolf three ways on
     the first real site and every one was a different false positive:
       picture{display:contents}  a parent with NO BOX measures 0 wide, so every
                                  responsive <img> we ship looked like a 390px overflow
       position:fixed dropdown    anchored to the viewport, not the parent, on purpose
       a 46px burger in a 38px    overflows a non-clipping cell and paints fine
     The mechanism that actually loses content is a CLIPPING ANCESTOR, so ask that
     directly: find the nearest ancestor that clips, and test the element against
     ITS edges. That is the same question the user asks - "can I see it?" */
  {
    const clipperOf = (el) => {
      let n = el.parentElement;
      while (n && n !== document.documentElement) {
        const cs = getComputedStyle(n);
        const ox = cs.overflowX, oy = cs.overflowY;
        if (ox === 'auto' || ox === 'scroll') return null;      // reachable by scrolling
        if (ox === 'hidden' || ox === 'clip' ||
            ((oy === 'hidden' || oy === 'clip') && ox === 'visible')) return n;
        n = n.parentElement;
      }
      return null;
    };
    const lost = [];
    let inspected = 0, skipped = 0;
    for (const c of document.querySelectorAll('body *')) {
      // SVG internals are laid out by viewBox, not the CSS box model, so a <path>
      // "wider than its <svg>" is meaningless (and the <svg> often measures 0).
      if (c.namespaceURI === 'http://www.w3.org/2000/svg') { skipped++; continue; }
      const cs = getComputedStyle(c);
      if (cs.position === 'fixed') { skipped++; continue; }     // viewport-anchored by design
      if (cs.textOverflow === 'ellipsis') { skipped++; continue; } // deliberate truncation
      const r = c.getBoundingClientRect();
      if (r.width <= 0 || r.height <= 0) { skipped++; continue; }
      // Parked entirely off-canvas on purpose: skip links (left:-9999px), closed
      // drawers, offscreen carousel clones. The bug this hunts is content that is
      // PARTLY visible and cut off, never content deliberately parked out of frame.
      if (r.right < 0 || r.left > vw || r.bottom < 0) { skipped++; continue; }
      const clip = clipperOf(c);
      if (!clip) { skipped++; continue; }
      if (getComputedStyle(clip).textOverflow === 'ellipsis') { skipped++; continue; }
      inspected++;
      const cr = clip.getBoundingClientRect();
      // A carousel's next slide is parked off-frame and clipped ON PURPOSE. It is told
      // apart from cut-off content by WHERE IT BEGINS: a parked slide starts at or past
      // the clipper's far edge, while lost content starts INSIDE and runs out. Measured:
      // the real bug had left=+16 inside a 362px clipper; the carousel slide had
      // left = clipper.right - 3. Fraction-visible cannot separate them - the real bug
      // was 95% hidden, more than the slide.
      const beginsInside = r.left < cr.right - 8 && r.right > cr.left + 8;
      if (!beginsInside) { inspected--; skipped++; continue; }
      const over = Math.round(Math.max(r.right - cr.right, cr.left - r.left));
      if (over > 2) lost.push({
        el: c.tagName + '.' + ((c.className + '').split(' ').filter(Boolean)[0] || ''),
        clippedBy: clip.tagName + '.' + ((clip.className + '').split(' ').filter(Boolean)[0] || ''),
        hiddenPx: over, elW: R(r.width), clipperW: R(cr.width) });
    }
    out.inspected.elementsInsideClippers = inspected;
    out.inspected.elementsSkipped = skipped;
    if (!inspected && skipped) {
      out.notes.push('clipped-overflow: no element sits inside a clipping ancestor — ' +
        'unusual but not impossible on a page with no cards or masks');
    } else if (lost.length) {
      const seen = new Map();
      lost.forEach(o => { const k = o.clippedBy + '>' + o.el;
        if (!seen.has(k) || seen.get(k).hiddenPx < o.hiddenPx) seen.set(k, o); });
      const worst = [...seen.values()].sort((a, b) => b.hiddenPx - a.hiddenPx);
      F('HIGH', 'clipped-overflow',
        `${worst.length} element(s) cut off by a clipping ancestor with no way to scroll to ` +
        `the rest (the page-level check reads ${R(de.scrollWidth - de.clientWidth)}px and ` +
        'cannot see this)', worst.slice(0, 6));
    }
  }
  if (getComputedStyle(de).scrollbarGutter !== 'stable') F('MED', 'scrollbar-gutter',
    'html has no scrollbar-gutter:stable — content shifts left when the scrollbar appears ' +
    '(measured -15px on nav/hero the frame a preloader releases)');

  /* ---- 6. RENDERED HEAD (the SPA trap) -------------------------------- */
  const g = (s, a) => { const e = document.querySelector(s); return e ? e.getAttribute(a) : null; };
  const strip = (u) => (u || '').split('#')[0].replace(/\/$/, '');
  const canon = g('link[rel=canonical]', 'href'), ogu = g('meta[property="og:url"]', 'content');
  out.head = { title: document.title, canonical: canon, ogUrl: ogu,
               h1: [...document.querySelectorAll('h1')].map(e => e.innerText.trim()).slice(0, 3) };
  /* strip() deliberately ignores protocol and www so www/non-www does not cry
     wolf — but that ALSO masks a real defect, so protocol is checked on its
     own. Caught live: a Squarespace site served over https whose canonical and
     og:url both declared http://, which is a self-inflicted redirect hop on
     every page and an inconsistent signal to every crawler. */
  [['canonical', canon], ['og:url', ogu]].forEach(([label, v]) => {
    if (v && location.protocol === 'https:' && v.startsWith('http://'))
      F('MED', 'canonical-protocol',
        `${label} declares http:// on a page served over https:// (${v})`);
  });
  if (!canon) F('HIGH', 'canonical-missing', 'no canonical tag in the rendered document');
  else if (strip(canon) !== strip(location.href)) F('HIGH', 'canonical-wrong',
    `canonical points elsewhere: ${canon} (page is ${location.href}). A WRONG canonical is ` +
    `an active de-index instruction, worse than a missing one. On an SPA this usually means ` +
    `JS rewrites the title but not the head.`);
  if (ogu && strip(ogu) !== strip(location.href)) F('HIGH', 'ogurl-wrong',
    `og:url is not self-referential: ${ogu} — every share of this page previews that one instead`);
  const h1n = document.querySelectorAll('h1').length;
  if (h1n !== 1) F(h1n ? 'MED' : 'HIGH', 'h1-count', `${h1n} <h1> elements; should be exactly one`);

  /* ---- 7. HEADING ORDER ----------------------------------------------- */
  const hs = [...document.querySelectorAll('h1,h2,h3,h4,h5,h6')].map(e => +e.tagName[1]);
  out.inspected.headings = hs.length;
  const skips = [];
  for (let i = 1; i < hs.length; i++) if (hs[i] - hs[i - 1] > 1) skips.push(`h${hs[i - 1]}→h${hs[i]}`);
  if (skips.length) F('MED', 'heading-skip',
    `${skips.length} skipped heading level(s): ${[...new Set(skips)].join(', ')} ` +
    `(a screen-reader user lands on these directly)`, skips.slice(0, 6));

  out.summary = out.findings.length
    ? `${out.findings.filter(f => f.sev === 'HIGH').length} HIGH, ` +
      `${out.findings.filter(f => f.sev === 'MED').length} MED, ` +
      `${out.findings.filter(f => f.sev === 'LOW').length} LOW ` +
      `over ${out.inspected.controls || 0} controls / ${out.inspected.images || 0} images / ${res.length} requests`
    : `clean over ${out.inspected.controls || 0} controls / ${out.inspected.images || 0} images / ${res.length} requests`;
  return out;
}
