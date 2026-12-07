// Frame-by-frame recorder for loading transitions. One Chrome at a time.
// Doctrine and how to read the output: references/load-transitions.md.
// Built on permtracker, Sep 30 2026. Needs the installed Chrome, and
// @playwright/test installed in the project you run it FROM: it resolves the
// package from the current working directory. (An ES module resolves a bare
// `import "@playwright/test"` from its own folder and ignores NODE_PATH, so the
// old static import failed whenever the script ran from the skill.) No install
// happens here; with no package in reach it says so and exits 2.
//
//   cd <project with @playwright/test> && node ~/.claude/skills/site-forge/scripts/film-load.mjs \
//     <outDir> <url> [--soft <href>] [--mobile] [--cpu 4] [--settle 2500] [--max 12000]
//
// Hard mode loads <url> and records until the page has been still for
// --settle ms. Soft mode loads <url>, waits, then clicks the first link whose
// href is exactly <href> and records the client-side navigation.
//
// Writes <outDir>/frames/<ms>.jpg (screencast frames, t relative to the
// navigation start), <outDir>/timeline.json (skeleton count, visible text,
// curtain state and layout shifts over time) and <outDir>/summary.json.
import fs from "node:fs";
import { createRequire } from "node:module";
import path from "node:path";
import { pathToFileURL } from "node:url";

const USAGE =
  "usage: node film-load.mjs <outDir> <url> [--soft <href>] [--mobile] [--cpu 4] [--settle 2500] [--max 12000]\n" +
  "       run it from a project that has @playwright/test installed (it is resolved from the working directory)";
const args = process.argv.slice(2);
if (args.length < 2 || args.includes("--help") || args.includes("-h") || args[0].startsWith("--") || args[1].startsWith("--")) {
  console.log(USAGE);
  process.exit(args.includes("--help") || args.includes("-h") ? 0 : 2);
}
const outDir = args[0];
const url = args[1];
const opt = (name, dflt) => {
  const i = args.indexOf(name);
  return i === -1 ? dflt : args[i + 1];
};
const soft = opt("--soft", null);
const mobile = args.includes("--mobile");
const cpu = Number(opt("--cpu", "4"));
const settle = Number(opt("--settle", "2500"));
const maxMs = Number(opt("--max", "12000"));

// Resolve Playwright from the working directory, after the arguments are known
// to be sane, so `--help` and a bad call never need the package.
let chromium;
try {
  const entry = createRequire(path.join(process.cwd(), "noop.js")).resolve("@playwright/test");
  const mod = await import(pathToFileURL(entry).href);
  chromium = mod.chromium ?? mod.default?.chromium;
} catch (e) {
  console.error(`film-load: can't load @playwright/test from ${process.cwd()} (${e.code || e.message}).\n` +
    "Run it from a project that has @playwright/test installed.");
  process.exit(2);
}
if (!chromium) {
  console.error("film-load: @playwright/test loaded but exports no chromium");
  process.exit(2);
}

fs.rmSync(outDir, { recursive: true, force: true });
fs.mkdirSync(path.join(outDir, "frames"), { recursive: true });

// Probe injected before any page script: logs the state that matters for
// "did it flash" every time the DOM changes, plus every layout shift.
const PROBE = `
(() => {
  const log = [];
  window.__film = log;
  window.__filmT0 = performance.now();
  const SK = '[data-slot="skeleton"], .skeleton-pulse, .animate-pulse, [aria-busy="true"]';
  let last = "";
  const snap = (why) => {
    const main = document.querySelector("main");
    const vis = (el) => { if (!el) return 0; const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
    let sk = 0;
    document.querySelectorAll(SK).forEach((el) => { if (vis(el)) sk++; });
    const text = main ? (main.innerText || "").replace(/\\s+/g, " ").trim().length : 0;
    const pre = document.documentElement.getAttribute("data-pre") || "";
    const spin = document.querySelectorAll('.animate-spin').length;
    const key = sk + "|" + Math.round(text / 20) + "|" + pre + "|" + spin + "|" + location.pathname;
    if (key === last && why === "mut") return;
    last = key;
    log.push({ t: Math.round(performance.now()), why, sk, text, pre, spin, path: location.pathname });
  };
  const start = () => {
    new MutationObserver(() => snap("mut")).observe(document.documentElement, { subtree: true, childList: true, attributes: true, characterData: true });
    snap("start");
  };
  if (document.documentElement) start(); else document.addEventListener("DOMContentLoaded", start);
  try {
    new PerformanceObserver((l) => { for (const e of l.getEntries()) if (!e.hadRecentInput) log.push({ t: Math.round(e.startTime), why: "shift", value: +e.value.toFixed(4), nodes: (e.sources || []).map(s => s.node && (s.node.id || s.node.className || s.node.nodeName)).map(String).map(s => s.slice(0, 60)) }); }).observe({ type: "layout-shift", buffered: true });
  } catch {}
})();
`;

const browser = await chromium.launch({ channel: "chrome", headless: true });
try {
  const ctx = await browser.newContext(
    mobile
      ? { viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true }
      : { viewport: { width: 1440, height: 900 } }
  );
  await ctx.addInitScript(PROBE);
  const page = await ctx.newPage();
  const cdp = await ctx.newCDPSession(page);
  await cdp.send("Emulation.setCPUThrottlingRate", { rate: cpu });
  await cdp.send("Network.enable");
  await cdp.send("Network.emulateNetworkConditions", {
    offline: false, latency: 80, downloadThroughput: (12 * 1024 * 1024) / 8, uploadThroughput: (3 * 1024 * 1024) / 8,
  });

  let recording = false;
  let t0 = 0;
  let lastFrameAt = Date.now();
  const frames = [];
  cdp.on("Page.screencastFrame", async (f) => {
    try { await cdp.send("Page.screencastFrameAck", { sessionId: f.sessionId }); } catch {}
    if (!recording) return;
    const ms = Math.round(f.metadata.timestamp * 1000 - t0);
    const file = path.join(outDir, "frames", `${String(Math.max(ms, 0)).padStart(6, "0")}.jpg`);
    fs.writeFileSync(file, Buffer.from(f.data, "base64"));
    frames.push(ms);
    lastFrameAt = Date.now();
  });
  const startCast = () => cdp.send("Page.startScreencast", { format: "jpeg", quality: 60, maxWidth: mobile ? 390 : 720, everyNthFrame: 1 });

  const waitStill = async () => {
    const began = Date.now();
    while (Date.now() - began < maxMs) {
      await new Promise((r) => setTimeout(r, 250));
      if (Date.now() - lastFrameAt > settle) break;
    }
  };

  let timeline;
  if (!soft) {
    await startCast();
    recording = true;
    t0 = Date.now();
    lastFrameAt = Date.now();
    await page.goto(url, { waitUntil: "commit" });
    await waitStill();
    timeline = await page.evaluate(() => window.__film);
  } else {
    await page.goto(url, { waitUntil: "load" });
    await page.waitForTimeout(3500);
    const link = page.locator(`a[href="${soft}"]:visible`).first();
    await link.scrollIntoViewIfNeeded().catch(() => {});
    await page.waitForTimeout(1500); // let Link prefetch the target, as a real visitor's pause would
    const mark = await page.evaluate(() => { const n = window.__film.length; window.__filmMark = performance.now(); return n; });
    await startCast();
    recording = true;
    t0 = Date.now();
    lastFrameAt = Date.now();
    await link.click();
    await waitStill();
    timeline = await page.evaluate((m) => {
      const base = window.__filmMark;
      return window.__film.slice(m).map((e) => ({ ...e, t: Math.round(e.t - base) }));
    }, mark);
  }
  await cdp.send("Page.stopScreencast").catch(() => {});
  fs.writeFileSync(path.join(outDir, "timeline.json"), JSON.stringify(timeline, null, 1));

  // Skeleton cycles: how many times the count rose from zero. More than one
  // (or a rise after real text was on screen) is the "loaded, then loading
  // again" defect this recorder exists to catch.
  let cycles = 0, prev = 0, shift = 0, textDrop = 0, maxText = 0;
  for (const e of timeline) {
    if (e.why === "shift") { shift += e.value; continue; }
    if (e.sk > 0 && prev === 0) cycles++;
    prev = e.sk;
    if (e.text > maxText) maxText = e.text;
    if (maxText > 200 && e.text < maxText * 0.5) textDrop++;
  }
  const summary = { url, soft, mobile, cpu, frames: frames.length, skeletonCycles: cycles, cls: +shift.toFixed(4), textDrops: textDrop, finalPath: page.url() };
  fs.writeFileSync(path.join(outDir, "summary.json"), JSON.stringify(summary, null, 1));
  console.log(JSON.stringify(summary));
} finally {
  await browser.close();
}
