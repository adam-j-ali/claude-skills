// drive.mjs --preload: make the page believe it's in a background tab. document.hidden is true and every
// requestAnimationFrame callback is held until window.__show() "brings the tab forward" (fires visibilitychange and
// releases the held frames). Use it to test a loading card or anything with timers: wait past its cut-off, check it
// hasn't lifted over a half-built page, then __show() and check it lifts only once the page is built (a client site, Oct 22
// 2026: the old loader failed this, the fixed one passed). See site-forge references/load-transitions.md.
window.__hid = true; window.__raf = [];
Object.defineProperty(Document.prototype, "hidden", { get() { return window.__hid; }, configurable: true });
Object.defineProperty(Document.prototype, "visibilityState", { get() { return window.__hid ? "hidden" : "visible"; }, configurable: true });
const realRAF = window.requestAnimationFrame.bind(window);
window.requestAnimationFrame = (cb) => { if (window.__hid) { window.__raf.push(cb); return 0; } return realRAF(cb); };
window.__show = () => {
  window.__hid = false;
  document.dispatchEvent(new Event("visibilitychange")); window.dispatchEvent(new Event("visibilitychange"));
  window.__raf.splice(0).forEach((cb) => realRAF(cb));
};
