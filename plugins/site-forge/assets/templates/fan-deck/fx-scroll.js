// fx-scroll.js: scroll-keyed layers, the engine behind the fan deck (a client site, Oct 2026). No dependencies, about 4 KB before minifying.
// A scope ([data-fx-scope], or [data-xhero] for a page's hero) is a tall section with one sticky stage. Every [data-fx]
// layer inside it carries keyframes against the section's scroll share p (0 as the stage pins, 1 as it lets go):
//   data-fx="x: 0 4, .4 -15; y: 0 1, .4 -17; r: 0 -4, .4 -2; s: 0 1.06, .4 1; o: .34 0, .42 1"
// Tracks: o opacity, s scale, x and y offsets in vw and vh, r rotation in degrees, c a circular reveal (radius, % of the
// stage's diagonal). Each track is "p value" pairs; values ease (smoothstep) between keyframes and hold outside them.
// data-fx-sm replaces data-fx at 960 px and below; data-fx-still replaces it under reduced motion. With reduced motion a
// [data-xhero] scope holds its opening state (p 0) and a [data-fx-scope] its finished state (p 1), and nothing moves.
// It writes only transform, opacity, visibility and clip-path through the CSSOM, so a strict CSP needs no 'unsafe-inline'.
(() => {
  const scopes = [...document.querySelectorAll("[data-xhero], [data-fx-scope]")];
  if (!scopes.length) return;
  const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  const parse = (spec) => {
    const out = {};
    for (const part of spec.split(";")) {
      const [k, v] = part.split(":");
      if (!v) continue;
      out[k.trim()] = v.split(",").map((pair) => pair.trim().split(/\s+/).map(Number));
    }
    return out;
  };
  const at = (track, p) => {
    if (p <= track[0][0]) return track[0][1];
    for (let i = 1; i < track.length; i++) {
      const [p1, v1] = track[i], [p0, v0] = track[i - 1];
      if (p <= p1) { let t = (p - p0) / Math.max(1e-6, p1 - p0); t = t * t * (3 - 2 * t); return v0 + (v1 - v0) * t; }
    }
    return track[track.length - 1][1];
  };
  // a phone can have its own path (data-fx-sm), read again if the window crosses the break
  const small = matchMedia("(max-width: 960px)");
  const groups = scopes.map((scope) => ({
    scope,
    layers: [...scope.querySelectorAll("[data-fx]")].filter((el) => el.closest("[data-xhero], [data-fx-scope]") === scope).map((el) => ({ el, fx: {}, last: "" })),
  }));
  const read = () => groups.forEach((g) => g.layers.forEach((L) => {
    const d = L.el.dataset;
    L.fx = parse((still && d.fxStill) || (small.matches && d.fxSm) || d.fx);
    L.last = "";
  }));
  read();
  const apply = (layers, p) => {
    for (const L of layers) {
      const { el, fx } = L;
      const parts = [];
      if (fx.x || fx.y) parts.push(`translate(${fx.x ? at(fx.x, p).toFixed(2) : 0}vw, ${fx.y ? at(fx.y, p).toFixed(2) : 0}vh)`);
      if (fx.r) parts.push(`rotate(${at(fx.r, p).toFixed(2)}deg)`);
      if (fx.s) parts.push(`scale(${at(fx.s, p).toFixed(4)})`);
      const o = fx.o ? Math.round(at(fx.o, p) * 1000) / 1000 : 1;
      const c = fx.c ? at(fx.c, p).toFixed(2) : "";
      const key = `${parts.join(" ")}|${o}|${c}`;
      if (key === L.last) continue;
      L.last = key;
      el.style.transform = parts.join(" ");   // empty clears a desktop path after the window narrows
      el.style.opacity = o;
      el.style.visibility = o > 0.001 ? "visible" : "hidden";
      if (c) el.style.clipPath = `circle(${c}% at 50% 50%)`;
    }
  };
  // reduced motion: each layer's still state (its data-fx-still if it has one, else its opening keyframe)
  if (still) { groups.forEach((g) => apply(g.layers, g.scope.hasAttribute("data-xhero") ? 0 : 1)); return; }
  let pending = false;
  const frame = () => {
    pending = false;
    for (const g of groups) {
      const r = g.scope.getBoundingClientRect();
      if (r.bottom < -innerHeight || r.top > 2 * innerHeight) continue;   // far off screen: nothing to move
      const p = clamp(-r.top / Math.max(1, r.height - innerHeight));
      apply(g.layers, p);
      g.scope.classList.toggle("moved", p > 0.02);
    }
  };
  const request = () => { if (!pending) { pending = true; requestAnimationFrame(frame); } };
  small.addEventListener("change", () => { read(); request(); });
  addEventListener("scroll", request, { passive: true });
  addEventListener("resize", request);
  frame();
})();
