/* sweep-frames.js: the rendered size sweep, one call per viewport width.

   Paste this function into the chrome-devtools MCP `evaluate_script` while the page is
   `/__qa/host.html` on a `preview.py <port> dist --qa` server, after `emulate` has set the width
   (390x844x3,mobile,touch / 768x1024x2,mobile,touch / 1440x900x1). It reads the page list from
   /sitemap.xml, adds a path that must 404, loads each in a same-origin iframe, walks it top to
   bottom so scroll-driven content settles, and reports per page:
     over     document overflow in px (must be 0)
     small    own-text elements under 14px
     taps     controls whose EFFECTIVE hit box (the element plus any absolutely positioned
              ::before/::after extension) is under 43x40; links inside a sentence are exempt
     edge     elements past the viewport edge that are NOT inside a scroller or clipper
     clip     own text cut off by an overflow:hidden/clip box
     broken   images that finished loading with no pixels
   `W` in the result must equal the width you emulated: a host page without a viewport meta
   lays out at 980 under mobile emulation and the whole sweep measures the wrong width.

   Why each rule exists: site-forge field lessons #327 and #349, and quality-checklist.md. */
async () => {
  const W = innerWidth, H = innerHeight;
  const sm = await (await fetch('/sitemap.xml')).text();
  const pages = [...sm.matchAll(/<loc>([^<]+)<\/loc>/g)].map(m => new URL(m[1]).pathname);
  pages.push('/__qa/this-path-must-404');
  const tag = el => (el.getAttribute('class') || el.tagName).toString().slice(0, 40);
  const out = [];
  for (const p of pages) {
    const f = document.createElement('iframe');
    f.style.cssText = `position:fixed;left:0;top:0;width:${W}px;height:${H}px;border:0`;
    document.body.appendChild(f);
    await new Promise(r => { f.onload = r; f.src = p; });
    await new Promise(r => setTimeout(r, 1800));
    const d = f.contentDocument, w = f.contentWindow;
    if (!d) { out.push({ p, err: 'null document: is this a --qa server?' }); f.remove(); continue; }
    const total = d.documentElement.scrollHeight;
    for (let y = 0; y < total; y += H * .8) { w.scrollTo(0, y); await new Promise(r => setTimeout(r, 60)); }
    w.scrollTo(0, 0); await new Promise(r => setTimeout(r, 300));
    const vw = d.documentElement.clientWidth;
    const inClipper = el => {
      for (let a = el.parentElement; a && a !== d.body; a = a.parentElement) {
        if (/auto|scroll|hidden|clip/.test(w.getComputedStyle(a).overflowX)) return true;
      }
      return false;
    };
    const small = new Set(), taps = new Set(), edge = new Set(), clip = new Set();
    d.querySelectorAll('body *').forEach(el => {
      const cs = w.getComputedStyle(el);
      if (cs.display === 'none' || cs.visibility === 'hidden') return;
      const r = el.getBoundingClientRect();
      if (!r.width || !r.height) return;
      const own = [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim().length > 1);
      const hidden = el.closest('.vh,.sr-only,.visually-hidden,[aria-hidden=true]');
      // SVG text reports its size in the drawing's own units, not on screen: a 13-unit label in a
      // 700-wide viewBox shown 350px wide is 6.5px, and this line used to call it 13px (the junk-removal client and
      // the metro diagrams, 2026-09-23: reported 11-13px, really 2.7-8px). Scale by the screen CTM.
      const svgScale = el.ownerSVGElement && el.getScreenCTM() ? Math.hypot(el.getScreenCTM().a, el.getScreenCTM().b) : 1;
      const px = parseFloat(cs.fontSize) * svgScale;
      if (own && !hidden && px < 14) small.add(`${tag(el)} ${px.toFixed(1)}px${svgScale !== 1 ? ' (svg)' : ''}`);
      if (own && !hidden && el.clientWidth > 1 && el.scrollWidth > el.clientWidth + 2 && /hidden|clip/.test(cs.overflowX)) clip.add(`${tag(el)} ${el.scrollWidth}>${el.clientWidth}`);
      if (el.matches('a[href],button,input:not([type=hidden]),select,textarea,[role=button],summary') && !el.closest('[aria-hidden=true],[inert]')) {
        let hw = r.width, hh = r.height;
        for (const ps of ['::before', '::after']) {
          const pc = w.getComputedStyle(el, ps);
          if (pc.content === 'none' || pc.position !== 'absolute') continue;
          const L = parseFloat(pc.left), R = parseFloat(pc.right), T = parseFloat(pc.top), B = parseFloat(pc.bottom);
          if (L <= 0 && R <= 0) hw = Math.max(hw, r.width - L - R);
          if (T <= 0 && B <= 0) hh = Math.max(hh, r.height - T - B);
        }
        const sentence = /inline/.test(cs.display) && el.parentElement &&
          [...el.parentElement.childNodes].some(n => n.nodeType === 3 && n.textContent.trim().length > 2);
        if ((hw < 43 || hh < 40) && !sentence) taps.add(`${tag(el)} ${Math.round(hw)}x${Math.round(hh)} '${(el.textContent || el.getAttribute('aria-label') || '').trim().slice(0, 20)}'`);
      }
      if ((r.right > vw + 1 || r.left < -1) && cs.position !== 'fixed' && !inClipper(el)) edge.add(`${tag(el)} ${Math.round(r.left)}..${Math.round(r.right)}`);
    });
    const broken = [...d.images].filter(i => i.complete && i.getAttribute('src') && i.naturalWidth === 0).length;
    out.push({ p, over: d.documentElement.scrollWidth - vw, small: [...small].slice(0, 8), taps: [...taps].slice(0, 8), edge: [...edge].slice(0, 8), clip: [...clip].slice(0, 5), broken });
    f.remove();
  }
  return { W, H, pages: pages.length, out };
}
