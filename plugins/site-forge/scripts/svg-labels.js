/* svg-labels.js: every VISIBLE label inside every SVG, measured at its real on-screen size,
   plus labels that run outside their drawing and labels that collide. One call per width.

   Paste into the chrome-devtools MCP `evaluate_script` on `/__qa/host.html` of a
   `preview.py <port> dist --qa` server, after `emulate` has set the width. It walks the
   sitemap in same-origin iframes, like sweep-frames.js.

   Why it exists (2026-09-23): the sweep read SVG text sizes in the drawing's own units, so
   the junk-removal client and the truck client diagram labels "measured" 11-13px while they rendered 2.7-8px on a 390px
   phone. Rendered size = font-size x the SVG's screen scale (getScreenCTM). A label is only
   counted if it is displayed, so a phone layout that hides the drawing's words and shows
   them as a list reads as "labels hidden", and a legend that is present but never shown is
   reported too. The 14px floor applies to whatever is visible. */
async () => {
  const W = innerWidth, H = innerHeight, out = [];
  const sm = await (await fetch('/sitemap.xml')).text();
  const pages = [...sm.matchAll(/<loc>([^<]+)<\/loc>/g)].map(m => new URL(m[1]).pathname);
  for (const p of pages) {
    const f = document.createElement('iframe');
    f.style.cssText = `position:fixed;left:0;top:0;width:${W}px;height:${H}px;border:0`;
    document.body.appendChild(f);
    await new Promise(r => { f.onload = r; f.src = p; });
    await new Promise(r => setTimeout(r, 900));
    const d = f.contentDocument, w = f.contentWindow;
    if (!d) { out.push(`${p}: null document (is this a --qa server?)`); f.remove(); continue; }
    for (const s of d.querySelectorAll('svg')) {
      const sr = s.getBoundingClientRect();
      if (!sr.width || w.getComputedStyle(s).display === 'none' || s.closest('[aria-hidden=true]')) continue;
      const ctm = s.getScreenCTM(); if (!ctm) continue;
      const sc = Math.hypot(ctm.a, ctm.b);
      const vis = [...s.querySelectorAll('text')].filter(t => t.textContent.trim()
        && w.getComputedStyle(t).display !== 'none' && t.getBoundingClientRect().width > 0);
      if (!vis.length) { if (s.querySelector('text')) out.push(`${p} ${Math.round(sr.width)}px: labels hidden at this width`); continue; }
      const px = vis.map(t => parseFloat(w.getComputedStyle(t).fontSize) * sc);
      const b = vis.map(t => t.getBoundingClientRect());
      const outside = vis.filter((_t, i) => b[i].left < sr.left - 1 || b[i].right > sr.right + 1
        || b[i].top < sr.top - 1 || b[i].bottom > sr.bottom + 1).map(t => t.textContent.trim().slice(0, 20));
      const overlap = [];
      for (let i = 0; i < b.length; i++) for (let j = i + 1; j < b.length; j++) {
        if (Math.min(b[i].right, b[j].right) - Math.max(b[i].left, b[j].left) > 2
          && Math.min(b[i].bottom, b[j].bottom) - Math.max(b[i].top, b[j].top) > 2)
          overlap.push(vis[i].textContent.trim().slice(0, 12) + ' x ' + vis[j].textContent.trim().slice(0, 12));
      }
      out.push(`${p} ${Math.round(sr.width)}px: ${px.length} labels, ${px.filter(x => x < 14).length} under 14px, `
        + `smallest ${Math.min(...px).toFixed(1)}px`
        + (outside.length ? ` | OUTSIDE ${outside.join('; ')}` : '')
        + (overlap.length ? ` | OVERLAP ${overlap.slice(0, 4).join('; ')}` : ''));
    }
    const legends = [...d.querySelectorAll('.dia-legend, .fig-legend')];
    if (legends.length) out.push(`${p} legends: ${legends.length} present, `
      + `${legends.filter(l => w.getComputedStyle(l).display !== 'none').length} shown`);
    f.remove();
  }
  return { W, out };
}
