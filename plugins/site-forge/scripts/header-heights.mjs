// The fixed header's height at 27 widths, per page, on a live site. A header
// whose height changes with width needs a CSS default per breakpoint for any
// space reserved under it, or the page slides when a script publishes the real
// height (references/load-transitions.md, rule 8). Also shows where the header
// wraps: permtracker's wrapped to two lines from 1024 to 1199px.
//
//   cd <project with @playwright/test> && node ~/.claude/skills/site-forge/scripts/header-heights.mjs https://site / /other-page
//
// Needs the installed Chrome, and @playwright/test installed in the project you
// run it FROM: it resolves the package from the current working directory,
// because an ES module resolves a bare import from its own folder and ignores
// NODE_PATH. No install happens here; with no package in reach it exits 2.
import { createRequire } from "node:module";
import { join } from "node:path";
import { pathToFileURL } from "node:url";

const USAGE = "usage: node header-heights.mjs <base-url> [path ...]   (paths default to /)\n" +
  "       run it from a project that has @playwright/test installed (it is resolved from the working directory)";
const argv = process.argv.slice(2);
if (!argv.length || argv.includes("--help") || argv.includes("-h") || !/^https?:\/\//.test(argv[0])) {
  console.log(USAGE);
  process.exit(argv.includes("--help") || argv.includes("-h") ? 0 : 2);
}
const [base, ...pages] = argv;

let chromium;
try {
  const entry = createRequire(join(process.cwd(), "noop.js")).resolve("@playwright/test");
  const mod = await import(pathToFileURL(entry).href);
  chromium = mod.chromium ?? mod.default?.chromium;
} catch (e) {
  console.error(`header-heights: can't load @playwright/test from ${process.cwd()} (${e.code || e.message}).\n` +
    "Run it from a project that has @playwright/test installed.");
  process.exit(2);
}
if (!chromium) {
  console.error("header-heights: @playwright/test loaded but exports no chromium");
  process.exit(2);
}
const widths = [320, 360, 375, 390, 400, 412, 414, 430, 480, 600, 640, 700, 768, 800, 900, 1000, 1023, 1024, 1050, 1080, 1100, 1150, 1200, 1280, 1366, 1440, 1600];
const b = await chromium.launch({ channel: "chrome", headless: true });
try {
  const p = await (await b.newContext()).newPage();
  for (const path of pages.length ? pages : ["/"]) {
    const row = [];
    for (const w of widths) {
      await p.setViewportSize({ width: w, height: 900 });
      await p.goto(base.replace(/\/$/, "") + path, { waitUntil: "domcontentloaded" });
      await p.waitForTimeout(300);
      const h = await p.evaluate(() => {
        const e = document.querySelector("header");
        return e ? Math.round(e.getBoundingClientRect().height) : -1;
      });
      row.push(`${w}:${h}`);
    }
    console.log(path, row.join(" "));
  }
} finally {
  await b.close();
}
