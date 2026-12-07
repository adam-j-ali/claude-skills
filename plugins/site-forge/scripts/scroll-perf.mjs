// Scroll-smoothness measurement: wheels through each section under a Chrome trace and sums the browser's own
// work, so "slow and choppy" can be told apart from a busy machine (PERM Tracker, Oct 21 2026: a card stack spent
// 1,110 ms restyling over one scroll; after registering its scroll variables non-inherited, 76 ms).
//
//   cd <project with @playwright/test or playwright-core> && \
//   node ~/.claude/skills/site-forge/scripts/scroll-perf.mjs <base-url> '<path>=<css selector>' [...] [--label before]
//
// For each page: scroll the section through once to load it, then wheel it through in 60px steps while tracing.
// Prints and writes scroll-perf-<label>.json: frames, frames over 25 ms, and ms of UpdateLayoutTree (style),
// Layout, Paint, PrePaint, Layerize and FunctionCall (script) on the page's main thread. Run before and after a
// change, interleaved (A B B A). One headless Chrome, only when no other is running (any session).
import fs from "node:fs";
import { execSync } from "node:child_process";
import { createRequire } from "node:module";
import path from "node:path";
import { pathToFileURL } from "node:url";

const USAGE =
  "usage: node scroll-perf.mjs <base-url> '<path>=<css selector>' [...] [--label name] [--width 1440] [--height 860]";
const args = process.argv.slice(2);
if (args.length < 2 || args.includes("--help")) {
  console.log(USAGE);
  process.exit(args.includes("--help") ? 0 : 2);
}
const opt = (name, dflt) => {
  const i = args.indexOf(name);
  return i === -1 ? dflt : args[i + 1];
};
const label = opt("--label", "run");
const width = Number(opt("--width", "1440"));
const height = Number(opt("--height", "860"));
const base = args[0];
const pages = args
  .slice(1)
  .filter((a, i, all) => !a.startsWith("--") && !(all[i - 1] ?? "").startsWith("--"))
  .map((a) => {
    const at = a.indexOf("=");
    return at === -1 ? [a, "main"] : [a.slice(0, at), a.slice(at + 1)];
  });

let chromium;
for (const name of ["@playwright/test", "playwright-core", "playwright"]) {
  try {
    const entry = createRequire(path.join(process.cwd(), "noop.js")).resolve(name);
    const mod = await import(pathToFileURL(entry).href);
    chromium = mod.chromium ?? mod.default?.chromium;
    if (chromium) break;
  } catch {}
}
if (!chromium) {
  console.error("scroll-perf: run it from a project with @playwright/test or playwright-core installed");
  process.exit(2);
}

// Another session's headless Chrome may be running: wait up to 3 minutes, then refuse.
for (let i = 0; ; i++) {
  let busy = false;
  try {
    busy = execSync('pgrep -f -- "--headless"', { stdio: ["ignore", "pipe", "ignore"] }).toString().trim() !== "";
  } catch {}
  if (!busy) break;
  if (i >= 90) {
    console.error("scroll-perf: another headless browser kept running for 3 minutes; not starting");
    process.exit(3);
  }
  await new Promise((r) => setTimeout(r, 2000));
}

const MAIN = new Set(["UpdateLayoutTree", "Layout", "Paint", "PrePaint", "Layerize", "FunctionCall"]);
const exe = ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"].find((p) => fs.existsSync(p));
const browser = await chromium.launch({ headless: true, ...(exe ? { executablePath: exe } : {}) });
const out = {};
try {
  for (const [p, sel] of pages) {
    const ctx = await browser.newContext({ viewport: { width, height } });
    const page = await ctx.newPage();
    await page.goto(base + p, { waitUntil: "load", timeout: 300000 });
    await page.waitForTimeout(2500);
    const span = await page.evaluate((s) => {
      const el = document.querySelector(s) ?? document.body;
      const r = el.getBoundingClientRect();
      return {
        top: Math.max(0, r.top + scrollY - innerHeight),
        bottom: Math.min(document.documentElement.scrollHeight - innerHeight, r.bottom + scrollY),
      };
    }, sel);
    for (let y = span.top; y < span.bottom; y += 400) {
      await page.evaluate((y) => window.scrollTo(0, y), y);
      await page.waitForTimeout(120);
    }
    await page.evaluate((y) => window.scrollTo(0, y), span.top);
    await page.waitForTimeout(1500);
    await page.mouse.move(width / 2, height / 2);
    await page.evaluate(() => {
      window.__f = [];
      let last = performance.now();
      const tick = (t) => {
        window.__f.push(t - last);
        last = t;
        window.__raf = requestAnimationFrame(tick);
      };
      window.__raf = requestAnimationFrame(tick);
    });
    await browser.startTracing(page, { categories: ["devtools.timeline", "disabled-by-default-devtools.timeline"] });
    for (let i = 0; i < Math.ceil((span.bottom - span.top) / 60); i++) {
      await page.mouse.wheel(0, 60);
      await page.waitForTimeout(16);
    }
    await page.waitForTimeout(500);
    const trace = JSON.parse((await browser.stopTracing()).toString()).traceEvents;
    const frames = await page.evaluate(() => {
      cancelAnimationFrame(window.__raf);
      return window.__f.slice(2);
    });
    const threads = {};
    for (const e of trace) if (e.ph === "M" && e.name === "thread_name") threads[`${e.pid}:${e.tid}`] = e.args.name;
    const ms = {};
    for (const e of trace) {
      if (e.ph !== "X" || !e.dur) continue;
      if (threads[`${e.pid}:${e.tid}`] === "CrRendererMain" && MAIN.has(e.name)) ms[e.name] = (ms[e.name] ?? 0) + e.dur / 1000;
    }
    const slow = frames.filter((d) => d > 25).length;
    out[p] = {
      scrolled: Math.round(span.bottom - span.top),
      frames: frames.length,
      slowFrames: slow,
      slowShare: +(slow / Math.max(1, frames.length)).toFixed(3),
      ms: Object.fromEntries(Object.entries(ms).map(([k, v]) => [k, Math.round(v)])),
    };
    console.log(p, JSON.stringify(out[p]));
    await ctx.close();
  }
} finally {
  await browser.close();
}
fs.writeFileSync(`scroll-perf-${label}.json`, JSON.stringify(out, null, 2));
