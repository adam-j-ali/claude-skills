# Load transitions: one picture per load

Adam, Sep 30 2026, on permtracker: *"no multiple loads, or flashes and then load again, or like
load, and the flash and then be all loaded"*. A page must arrive as ONE picture: nothing, or its
own skeleton, then its content. Everything below was a defect measured frame by frame on a live
site first (two to four different pictures per load), then fixed and re-measured.

Applies to any site or app, static or framework. The Next.js specifics are marked.

## The rules

1. **One loading picture per page, and it is the page's own.** A route-level loading state that
   draws its own skeleton drifts from the skeleton the page renders while its data loads; a click
   then shows both, back to back. Build the route's loading state FROM the page's components
   (each widget exports its loading component; the route composes them in the page's layout), or
   render the page itself when it already holds its own frame.
2. **Draw the skeleton to the real thing's measured size.** Measure the loaded element
   (`getBoundingClientRect` on the live page) and size the placeholder to it. Render the parts
   that never change (headings, labels, the icon) as the real markup, and hold only what waits.
   Guessed sizes were off by 28 to 60 px on four of five permtracker widgets.
   A static element above the content (a chart's colour key) renders in the skeleton in the
   same place, or it arrives with the data and pushes the chart down: permtracker's timeline key
   moved above the grid on 2026-09-30 and its skeleton renders the same key (field lesson 383).
3. **No loading state on a prerendered page.** A static page prefetches whole; its skeleton only
   showed on a click that had not prefetched yet, and never matched. (Next: a section's
   `loading.tsx` also wraps its `[slug]` children, so an article opened from outside the section
   showed the LIST skeleton.)
4. **No keyed page transition.** A fade keyed on the path fades whatever commits with the path,
   which is the loading state, not the page; it remounts shared chrome (a sidebar lost its
   collapsed state) and, when it swaps element type under reduced motion, remounts the page.
5. **Nothing above the fold animates in on mount.** After a skeleton, a fade is a second arrival.
   Entrance motion is for content scrolled to, and for answering an action (tab switch, filter,
   modal). Motion: `initial={false}`, and `AnimatePresence initial={false}` so only later items
   animate.
6. **Never delay an entrance animation on a loading state with tw-animate.** `animate-in` with an
   `animationDelay` does not hold the first frame (fill mode none): the block shows, vanishes, then
   fades back. `fill-mode-both` holds it, but a skeleton should simply not animate.
7. **Keep the rows while the next page loads.** Dim the old table (`opacity-60`, `aria-busy`)
   instead of collapsing it to one "Loading…" line and growing it back.
8. **Reserve what arrives late.** A third-party widget (Turnstile: 65px when visible), a fixed
   header whose height depends on width (set the CSS default per breakpoint to the measured
   height, so the page does not slide when the script publishes the real one), a strip that used
   to render nothing while loading.
9. **Read saved state before the first query, not after it.** Restoring saved filters in an effect
   sent the default query, threw its answer away and asked again: the list loaded twice.
10. **A client-rendered URL reader must not blank its section in the prerender.** (Next:
    `useSearchParams` bails its Suspense boundary out of static rendering, so the prerender holds
    only the fallback. Make the fallback the component itself with empty params:
    `SearchParamsBoundary` in permtracker `src/hooks/useUrlSearchParams.ts`. And Next prerenders a
    route's `loading.tsx` at BUILD time, so a URL read there needs its own boundary; only a
    production build catches it.)
11. **Keep data warm across navigations in an app.** Subscribe the main pages' queries in the app
    shell with the pages' EXACT arguments (share the builder: a different argument is a second
    subscription that warms nothing), and let the router reuse visited pages (Next:
    `experimental.staleTimes.dynamic`). Measured: every click went from "skeleton for 0.5 to 1.3s"
    to "one step, no skeleton".
12. **A load curtain is server markup at the top of `<body>`, CSS inline in `<head>`, lifted no
    earlier than DOMContentLoaded (permtracker lifts it there), sliding over the finished page.**
    When it lifts on a site is the one rule in `components.md#curtain-lift`. Injected by script it waited for the
    whole document; lifted on window load it held a finished page for seconds; with a second cover
    behind it the logo slid away over a blank screen. Hard loads only: a client navigation to a
    prefetched page is instant, and a curtain there is pure delay. **Once per session, with no flash
    on a repeat visit, under a strict CSP:** a tiny inline head script reads `sessionStorage` and
    adds a class that hides it, and the build adds that script's sha256 to `script-src`
    (`signature-pieces.md` 19, agency.example, 2026-10-05).

## Measure it: the frame recorder

`scripts/film-load.mjs` records a load or a click frame by frame (CDP screencast) with a DOM probe
logging skeleton count, visible text, the curtain attribute and every layout shift.
`scripts/film-sheet.py` turns the frames into a contact sheet of only the frames that changed, so
the number of distinct pictures IS the answer (a clean load is 2 to 4: blank, skeleton or curtain,
content). `film-load.mjs` and `header-heights.mjs` resolve `@playwright/test` from the WORKING
DIRECTORY, so run them from a project that has Playwright installed (your web app's own folder), calling the skill script by its absolute path; `NODE_PATH` does nothing for ES modules.
They also need the installed Chrome.

```bash
SF=~/.claude/skills/site-forge/scripts       # run these from a folder that has @playwright/test
node $SF/film-load.mjs out/start https://site/                # hard load
node $SF/film-load.mjs out/nav https://site/a --soft /b        # click a link to /b
node $SF/film-load.mjs out/m https://site/ --mobile --cpu 4    # phone, 4x CPU throttle
python3 $SF/film-sheet.py out/start --threshold 2 --cols 5     # -> out/start/sheet.jpg
node $SF/header-heights.mjs https://site / /other              # header height at 27 widths
```

`summary.json` reports `skeletonCycles` (more than one, or one after real text, is the defect),
`cls` and `textDrops`. Read the sheet as well: a skeleton the probe cannot see (a plain grey div)
still shows in the frames.

**Signed-in pages** cannot be filmed headless without credentials. Measure them in the owner's own
signed-in Chrome (Claude-in-Chrome, navigation only): inject a MutationObserver that logs, per
change, the path, the visible skeleton count and each main section's top and height, then click
the header links with `a.click()` and read the log. It works in the hidden automation tab (React
commits without paint); a screenshot forces a paint when one is needed. Two states per click
(skeleton, content) with matching section tops is the target; one state is better.

## Gate it

A source test that fails when a route loading file draws its own skeleton, when a staggered
`animate-in` delay appears on a loading state, and when the curtain loses its first-in-body
position or its DOMContentLoaded lift (permtracker `src/app/__tests__/loading-transitions.test.ts`).
Probe it by breaking each rule once and watching it go red.

## A loading card's cut-off must count only visible time (a client site, Oct 21 2026)

A tab opened in the background gets no animation frames, so a 3D scene can't build there, but `setTimeout` keeps
running. The card's 25 s cut-off fired in the background, marked the page loaded, and when Adam switched to the tab
he watched the card swipe away and the 3D film build ("its swiping up and showing me before disc thing fully loaded").
Fix: every cut-off (the whole card's and each step's) uses a timer that, if it runs out while `document.hidden`, starts
over on `visibilitychange`. Test it with a `--preload` stub that makes `document.hidden` true and holds rAF callbacks
for 30 s, then shows the tab: the old code lifted with the scene unbuilt, the fixed code lifted only after it.
Also: a CSS fail-safe timer on the card must stand down once the loader script runs (`.card-run .loader {animation:
none}`), or it lifts the card on a slow machine regardless.
Test helper: `scripts/hidden-tab-preload.js` (`drive.mjs --preload`). And a card that hides heavy scenes shows on every
load, not once a session: on a reload the scenes build again, in plain view (Adam, Oct 22 2026).

