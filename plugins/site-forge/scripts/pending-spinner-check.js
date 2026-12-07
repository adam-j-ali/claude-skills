// drive.mjs --preload: check pending-link spinners (the PERM Tracker / a client site pattern: a link that loads another page
// shows a .spin after 150 ms; an arrow icon swaps for it, a .btn hides its text and spins centred, a plain link gets it
// just after its text). __pend(a) puts a link in that state exactly as a click does (adjust to the site's own chrome.js);
// __overlaps() lists, per spinner, its size, opacity and any other text, link or button it overlaps.
// In headless Chrome an animated spinner inside a position:fixed header doesn't paint in screenshots although its styles
// say visible: freeze it (style.animation = "none"; style.opacity = "1") to look at it. Trust __overlaps() for geometry.
window.__pend = (a) => {
  a.classList.add("is-pending"); a.setAttribute("aria-busy", "true");
  const ic = !a.classList.contains("btn") && a.querySelector("svg.ic");
  if (ic) { a.classList.add("swap"); ic.insertAdjacentHTML("afterend", '<span class="spin" aria-hidden="true"></span>'); }
  else a.insertAdjacentHTML("beforeend", '<span class="spin" aria-hidden="true"></span>');
};
window.__overlaps = () => [...document.querySelectorAll(".is-pending .spin")].map((s) => {
  const r = s.getBoundingClientRect(); const a = s.closest("a");
  const hits = [...document.querySelectorAll("a, button, p, h1, h2, h3, li, span, b")].filter((el) => {
    if (el === a || a.contains(el) || el.contains(a) || el.contains(s)) return false;
    const q = el.getBoundingClientRect(); if (!q.width || !q.height) return false;
    return r.left < q.right && r.right > q.left && r.top < q.bottom && r.bottom > q.top;
  }).map((el) => `${el.tagName}.${String(el.className).split(" ")[0]}: ${(el.textContent || "").trim().slice(0, 24)}`);
  return [(a.textContent || "").trim().slice(0, 22), Math.round(r.width), getComputedStyle(s).opacity, hits.slice(0, 3)];
});
