/* axe-site.mjs: axe-core over a site-forge site's rendered pages, to WCAG 2.1 AA (the house floor).

     node ~/.claude/skills/site-forge/scripts/axe-site.mjs <base-url> [path ...] [--json out.json]
     (no paths: reads <base-url>/sitemap.xml, and adds a path that must 404)

   Run it through solo-headless.sh: one headless browser on this Mac at a time.
   Each page is checked at 1440x900 and 390x844 with reduced motion, after a walk to the bottom so
   lazy and scroll-driven content exists. Exits 1 on any serious or critical finding, or a page that
   didn't load.

   Why this exists (Nov 2 2026, the seafood build): PERM Tracker's scripts/audit_axe.mjs injects a style tag,
   and every site-forge site ships `style-src 'self'` plus hashes, so it failed all 28 runs on the
   CSP before axe looked at anything. This runner sets bypassCSP on the TEST browser only; the
   site's real headers are untouched. Modules come from an existing project's node_modules (AXE_NODE_MODULES, or
   ./node_modules where you run it), so nothing is installed here.

   axe is the floor, not the verdict: it skips contrast over images and says nothing about whether
   a label makes sense. Do the keyboard pass and look. */
import { writeFileSync } from "node:fs";

// Any node_modules that holds playwright-core and @axe-core/playwright.
const NM = process.env.AXE_NODE_MODULES || `${process.cwd()}/node_modules`;
const { chromium } = await import(`${NM}/playwright-core/index.mjs`);
const { AxeBuilder } = await import(`${NM}/@axe-core/playwright/dist/index.mjs`);
const CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";

const args = process.argv.slice(2);
const ji = args.indexOf("--json");
const jsonOut = ji > -1 ? args.splice(ji, 2)[1] : null;
const base = (args.shift() || "").replace(/\/$/, "");
if (!base) { console.error("usage: axe-site.mjs <base-url> [path ...] [--json out.json]"); process.exit(2); }
let paths = args;
if (!paths.length) {
  const sm = await (await fetch(`${base}/sitemap.xml`)).text();
  paths = [...sm.matchAll(/<loc>([^<]+)<\/loc>/g)].map((m) => new URL(m[1]).pathname);
  paths.push("/axe-site-this-path-must-404");
}
const VIEWS = [{ w: 1440, h: 900 }, { w: 390, h: 844, mobile: true }];
const TAGS = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"];

const browser = await chromium.launch({ executablePath: CHROME, headless: true });
const results = [];
let bad = 0;
try {
  for (const path of paths) {
    for (const v of VIEWS) {
      const ctx = await browser.newContext({ viewport: { width: v.w, height: v.h }, isMobile: !!v.mobile, hasTouch: !!v.mobile, reducedMotion: "reduce", bypassCSP: true });
      const page = await ctx.newPage();
      const errors = [];
      page.on("pageerror", (e) => errors.push(String(e)));
      page.on("console", (m) => { if (m.type() === "error") errors.push(m.text()); });
      const tag = `${path} ${v.w}`;
      try {
        await page.goto(base + path, { waitUntil: "load", timeout: 30000 });
        await page.evaluate(async () => {
          for (let y = 0; y < document.documentElement.scrollHeight; y += innerHeight * 0.8) { scrollTo(0, y); await new Promise((r) => setTimeout(r, 80)); }
          scrollTo(0, 0);
        });
        await page.waitForTimeout(400);
        const r = await new AxeBuilder({ page }).withTags(TAGS).analyze();
        const serious = r.violations.filter((x) => x.impact === "serious" || x.impact === "critical");
        bad += serious.length;
        results.push({ path, width: v.w, violations: r.violations.map((x) => ({ id: x.id, impact: x.impact, n: x.nodes.length, example: x.nodes[0]?.target?.join(" ") })), errors });
        const line = r.violations.map((x) => `${x.impact}:${x.id}(${x.nodes.length})`).join(" ");
        console.log(`${r.violations.length ? "FAIL" : "ok  "}  ${tag}  ${line}${errors.length ? `  console errors: ${errors.length}` : ""}`);
        for (const x of r.violations) console.log(`        ${x.id}: ${x.help}\n          e.g. ${x.nodes[0]?.target?.join(" ")}`);
        for (const e of errors.slice(0, 3)) console.log(`        console: ${e.slice(0, 200)}`);
      } catch (e) {
        bad++;
        results.push({ path, width: v.w, loadError: String(e) });
        console.log(`FAIL  ${tag}  did not load: ${String(e).slice(0, 160)}`);
      } finally {
        await ctx.close();
      }
    }
  }
} finally {
  await browser.close();
}
if (jsonOut) writeFileSync(jsonOut, JSON.stringify(results, null, 1));
console.log(`\n${results.length} run(s), ${bad} serious or critical`);
process.exit(bad ? 1 : 0);
