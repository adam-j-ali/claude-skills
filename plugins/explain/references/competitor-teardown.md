# Competitor / Live-Web-Product / Data-Product Teardown Playbook

> Loaded by `/explain` when the subject is a LIVE web product, a competitor, a data product, an
> algorithm/calculator, or a whole competitive landscape. This is the "full shebang" mode:
> Workflow-orchestrated, browser-grounded, reverse-engineered-to-runnable-code, evidence-based.
> Battle-tested on large multi-competitor teardowns. Scale every knob to the ask.

## When this mode fires
- A live URL that is a PRODUCT/app/SaaS/tool (not just docs) — esp. framed as "competitor", "rival", "vs us", "teardown", "how do they do X".
- A calculator / estimator / predictor / pricing engine / ranking algorithm to reverse-engineer.
- "Find all the others / the whole landscape / everyone in this space."
- A data product (who has the data, where from, how fresh, how to replicate).

## Non-negotiable scope boundary (read first, every run)
Competitive recon is legal and normal — on PUBLIC surfaces only.
- **ALLOWED**: fetch public pages/assets; read public OpenAPI/Swagger/`/docs`; read & parse public JS bundles; a MODEST, POLITE grid (~15-40 total, low rate, no tight loops) of normal user-level requests to public estimator/search/data endpoints to derive a formula; fingerprint via response headers; WHOIS/DNS; app-store/press research.
- **FORBIDDEN** (refuse, and tell the user why): defeating CAPTCHA / Cloudflare / bot-challenges; bypassing auth; bulk-harvesting/exfiltrating whole datasets (sample only to learn schema); stress/load testing; invoking admin/mutating/destructive endpoints (`reset`, `clear-cache`, `block-ip`, `scraper/run`) — DOCUMENT their existence as a finding, never call them; anything illegal.
- Observe exposures; never exploit them. Report them as findings ("observed passively, not invoked").
- If a site is bot-defended and won't render, document what IS reachable (curl DOM, bundle, search) and flag the gap — do not bypass.

## The flow (scout → confirm → deep → synthesize)

### 0. Ground in prior work
Check memory + `~/.claude/explanations/` for any prior analysis of this subject. Don't re-derive what's known; extend it and correct it.

### 1. Scout pass (cheap, fast) — before committing to the deep dive
One light passive-recon agent per target (WebFetch + WebSearch + headers). Goal: confirm what each thing actually IS, its stack/status, and what will need a real browser. Surface surprises. This grounds the plan in reality instead of assumptions.

### 2. Confirm gate
Present the grounded snapshot + the proposed deep-dive scope + the scope boundary. Use `AskUserQuestion` to confirm: go/trim/redirect, recon depth (passive vs deeper user-level probing — get explicit authorization for anything beyond passive), and browser use (real Chrome vs headless). **Do not start the expensive phase until confirmed** — unless the user already said "full shebang / go deep / everything."

### 3. Deep recon — Workflow-orchestrated, one structured agent per subject
Use the **Workflow tool** (not loose Task calls) for anything past ~3 subjects or multi-phase work: `pipeline()` by default, `parallel()` only when you need all results together, structured-output `schema` per agent so outputs are consistent and mineable, and **resume** (`resumeFromRunId`) if a run dies or hits a limit. Give every subject the SAME schema (below) so they slot into one comparison.

Per-subject teardown schema (adapt fields to the domain):
`url · name · summary · techStack (frontend+build, backend, hosting, CDN, analytics, fonts, libs, mobile, ad/monetization stack — with header evidence) · pages[] · apiCatalog[] (EXHAUSTIVE: method, url, params, responseShape, auth, notes — from OpenAPI/bundle/observed) · estimator{name, inputs, exactFormula (every constant named), referenceImplementation (RUNNABLE TypeScript), observedExamples (live input→output grid), validation (how closely the impl matches; residuals), accuracyVsReality} · dataModel{sources, schemaFields, sizeAndCoverage, freshness, pipeline, staticVsLive} · security{authModel, reachableUnauth, protected, exposures (passive obs only), headersAndWaf} · seo{keywordTargets, contentInventory, aiCrawlerPosture, structuredData, trafficSignals} · monetization · replication{dataStep, backendStep, frontendStep, formulaStep, effort, hardParts, inYourStack} · noteworthy[] · browserGaps[]`

### 4. Browser recon (Claude-in-Chrome) — for what headless can't reach
Load the core tools in ONE `ToolSearch` call (`tabs_context_mcp,navigate,computer,read_page,read_network_requests,get_page_text,javascript_tool,find,form_input`). Then per target:
- `tabs_context_mcp` once; new tab per session (don't reuse).
- Capture the **on-load network sequence** (reload after the first `read_network_requests` call so tracking is active) → the exact `/api/*` calls each page fires + params.
- For SPAs (empty `<div id=root>` to curl): render, read the DOM, find globals (`window.__NEXT_DATA__`, `__TSR_ROUTER__`, baked `window.DASHBOARD_DATA`, etc.).
- **Live-probe the estimator**: drive the form (`form_input` + click) OR same-origin `fetch()` via `javascript_tool` (CORS-locked APIs are reachable from their own origin) across a small input grid → capture input→output pairs to pin the formula.
- Grab security headers (`curl -sD-` across all targets for an apples-to-apples table), paywall/auth/OAuth flow copy (read, don't submit your data), reCAPTCHA presence (don't solve), ad/analytics beacons.
- Persist captures to an artifacts file AS YOU GO (a browser session can't be re-run cheaply).
- Stay on the boundary: never solve a challenge, never submit the user's real data, never call a mutating endpoint.

### 5. Reverse-engineer to validated code (the crown jewel for any calculator)
For every formula/algorithm: derive the exact math with every constant → write a **runnable reference implementation** → **validate** it against the live input→output grid → state residuals/unknowns → benchmark against ground truth (the authoritative upstream, not the competitor's own claim). "Cracked & validated N/N" is the bar.

### 6. Namespace / landscape discovery (when asked "any others?")
DNS-resolve + curl (browser-UA) a candidate-domain list; run 8-12 web searches; App/Play store. Classify each: live/parked/dead/no-dns/off-topic-namesake, type, operator/cluster, and **worthFullTeardown** (a genuinely distinct live product) vs NO (SEO-junk/parked/duplicate). Find operator clusters (shared analytics IDs, AdSense pub, infra, co-registration). Flag unregistered defensive-buy domains. Then teardown only the YES set.

### 7. Ground-truth verification
For data products, verify against the AUTHORITATIVE upstream (gov site, primary API, source-of-truth doc) — browser-verify the defended ones (note clean vs gated vs bot-defended). Half of "data-driven" tools are stale or fabricate; checking source-of-truth is what separates a real teardown from repeating their marketing.

### 8. Synthesis
Fan out synthesis agents (each reads only its slice — see "big outputs" below): per-subject `DETAILED-<slug>.md`, plus cross-cutting `ESTIMATORS.md` (every calculator → code + validation), `COMPARISON.md` (master matrix + accuracy + security + data-integrity + threats/opportunities), `ARCHITECTURE.md` (ASCII per subject), `REPLICATION-BLUEPRINT.md` (build-it-in-OUR-stack), `NAMESPACE.md`, `SOURCES-*.md`, and `SUMMARY.md` (exec read + full file index). Always include a **data-integrity** section (who fabricates/extrapolates/ships stale) and an **operator-cluster + brand** section — these are the highest-value, least-obvious findings.

## Handling big outputs (context hygiene)
A Workflow result over ~25K tokens won't fully page into context. Split it to disk first (`node` one-liner: parse the result JSON, write one file per subject), then have synthesis agents read only the file they need. Read the full raw output yourself only when you specifically need the detail — it fits in a 1M window, it's just wasteful to carry every turn.

## Resilience
- Launch heavy research as a **background Workflow** so a session-limit cutoff can't lose it; resume with `resumeFromRunId` (cached agents return instantly, only the failed/edited step re-runs).
- Persist incrementally (browser captures, split files) so partial progress survives.
- If an agent dies on a stream/network error, re-run just that one (filter `.filter(Boolean)`), don't restart the batch.

## Output doc set (scale to the ask)
`SUMMARY.md` · `COMPARISON.md` · `ESTIMATORS.md` · `REPLICATION-BLUEPRINT.md` · `ARCHITECTURE.md` · `NAMESPACE.md` · `SOURCES-*.md` · `DETAILED-<slug>.md` (one per subject) · `artifacts/` (raw structured recon JSON, browser captures, source-verification). Display the exec summary + file index in the conversation; save everything to `~/.claude/explanations/<date>_<slug>/`.

---

## Crawl-first for marketing sites (added 2026-08-08, from a 240-page agency teardown)

For a **content/marketing** target — an agency, a local business, a competitor's public
site — the cheap high-yield move is not an agent fan-out. It is: **enumerate every URL from
robots→sitemap, fetch them all to disk in Python, and analyse the corpus.** 240 pages took
under two minutes and produced findings no page-by-page read would have surfaced, because
the findings were *distributional*.

**Do it in Python, not shell** (the ugrep/BSD-grep dialect trap), 4 workers, small delay,
and save raw HTML — you will want to re-measure after you find a bug in your extractor,
and re-fetching is rude.

### The five checks that paid off, in order of yield

1. **`md5` every page.** One hash across N pages = client-rendered SPA. Then the only
   thing raw HTML can tell you is what a crawler sees in the `<head>` on **every** URL —
   which is often the biggest finding available. example-business.com: 87 files, one hash, one
   canonical (`/`) for the whole site.
2. **Canonical vs self, per page.** A wrong canonical is an *active* de-index instruction,
   strictly worse than a missing one. Distinguish "canonicalises to the homepage" (fatal)
   from "canonical missing" (untidy).
3. **Duplication with chrome subtracted.** Strip comments → drop sentences on >40% of pages
   → report unique body words → then pairwise overlap. >60% across a programmatic set is a
   doorway grid. Length is no defence: 36 pages × 1,459 words at 94.6% overlap.
4. **Price extraction across the whole corpus, deduped by sentence.** This is where the
   commercially useful stuff lives, and it catches **stale conflicting price lists** that
   no single-page read would ever reveal (one target had $1,600 / $1,400 / $900 live for
   the same service).
5. **Claim inventory.** Regex the corpus for `#1|best|award[- ]winning|guarantee|\d+\+? years|
   \d+\+? clients|100%|proven`, dedupe, count. Then check each against the target's own
   other pages first — the cheapest contradictions are internal ("over 15 years" on 38
   pages vs "It all started back in 2015" on the About page).

### Then, and only then, the browser

Use it for what curl cannot reach, and script the walk. For an SPA, `history.pushState()` +
`dispatchEvent(new PopStateEvent('popstate'))` in a loop captures rendered head + content
for N routes **without N full page loads**. Note the caveat when you report it: a pushState
walk can carry state between routes, so anything surprising (a route that does not set its
own `<title>`) needs one real navigation to confirm before you call it a defect.

Cold **and** warm perf readings, at `390x844x3`. Warm-but-still-slow means execution, not
payload.

### Ground truth

Verify the target's marquee claim against the **client's own live site**, not the target's
retelling. A case study claiming "102 five-star Google reviews" was confirmed by loading
the client's site and finding "5.0 · 120 Google Reviews" — which both corroborates the
claim and dates it. That single check is the difference between "they claim" and "verified".

### Say what you retracted

If a measurement changes mid-run, put the retraction in the SUMMARY, not just the fix. A
teardown that never corrects itself is not more trustworthy, it is less.

---

## Recon technique, from a landscaping-company teardown (2026-08-12)

A scout of a four-month-old state corporation that looked like a startup and turned
out to be a nine-year operator mid-rebrand. What generalises:

### The phone number is the join key, not the name

Searching the exact business name returned competitors and nothing else. Searching
the **raw phone number** in quotes returned the whole picture in one query: the
owner's personal profile, two sibling brands, a legacy LLC, a Yelp listing under a
different name, and community-group posts. **When a small operator has a thin brand,
the phone number is the identifier that actually resolves.** Search it in every format
(with dashes, with parentheses, digits only), and the email too.

That query exposed an **operator cluster**: one person, three registered entities, one
number. Expect this shape on small trades and check for it explicitly, because tearing
down "the company" while missing that two more brands share its phone gives a wrong
picture of size, history and reputation.

### Bot walls, ranked by what opens them

| Surface | `WebFetch` | `r.jina.ai` | Real browser |
|---|---|---|---|
| The state corporate registry | 403 always | **works** | works |
| Facebook business page | title only | **works** | works |
| Facebook photo permalink | login wall | login wall | works |
| Yelp | 403 | CAPTCHA | **works** |
| Google Maps / GBP | JS shell | 403 | **works** |
| Bizapedia / OpenCorporates | CAPTCHA | CAPTCHA | not attempted |
| County property appraiser | CAPTCHA | CAPTCHA | **its GIS REST API, no browser** |

Two worth remembering. **A county property appraiser almost always fronts a public
ArcGIS REST service** that returns parcel JSON with no CAPTCHA: query the site-address
layer for the parcel id, then the parcels layer for the record. That produced the
owner of record and the land-use code when every listing site 403'd or challenged.
And **never solve a CAPTCHA** — report the gap and route around it.

### Flattening a page destroys containment, and the failure is selective

Three wrong claims in one teardown, all from reading text dumps:

| Claim | What it really was |
|---|---|
| "2026 Neighborhood Favorite Winner" | a badge on the **neighbourhood** card, not the business |
| "nine years of trading" | a Nextdoor **commenter's** address-verification date |
| "N likes · M talking" | a stale `og:description`; the live page is a **profile** with followers, not likes |

**Strings that can only mean one thing survive flattening**: phone numbers, emails,
domains, document numbers, EINs. **Badges, dates, counts and ratings do not**, because
their meaning lives in what they are attached to. Anything destined to be published as
a credential or a tenure claim gets **rendered and read in position** first.

A related tell: when a scraped metric has the **wrong shape** for the object (likes on
something that only has followers), the source described a different object.

### Verifying a licence claim is a clean negative or nothing

The operator advertised well work on three listings he controlled. Checking it meant
knowing that the state licenses water-well contractors through a **regional water
agency**, not the trade licensing board. The agency publishes the full licensee table; probing it for
exact strings gave a negative, and **calibrating that negative against the same list
carrying his direct local counterparts** is what made it meaningful rather than a
coverage gap. State clearly when a registry defeated you — "not determined" is a
finding, "no licence found" when you could not search is a fabrication.

---

## ASK WHAT THE TEARDOWN IS *FOR* — compete or recreate (added 2026-08-19)

**This is now a required question at B2, and it changes the deliverable, not just the emphasis.**

On one competitor run I produced a complete competitive-intelligence doc set — business
model, offer, stack, SEO, data integrity, threat assessment, a cracked estimator — and the user's
reply was *"i prob want to recreate it… esp the clean photo images and the creatives, media,
diagrams, graphics, infographics, visuals, structure."* **None of that was in it.** I had not
downloaded a single image, looked at one creative, worked out how any of it was produced, or
mapped the section structure. A second full pass was needed.

The schema in this file is competition-shaped by default (`apiCatalog`, `estimator`,
`monetization`, `security`, threats). That is right for "should we worry about them" and wrong
for "I want to build one of these."

### The two shapes
| | **COMPETE** | **RECREATE** |
|---|---|---|
| Question | Are they a threat, what do they know | How do I build this |
| Core docs | `COMPARISON.md`, `ESTIMATORS.md`, data integrity, operator cluster | `REPLICATION-BLUEPRINT.md`, `CREATIVE-SYSTEM.md` |
| Assets | filenames are enough | **download every one and LOOK at it** |
| CSS | tokens + defects | **component recipes, verbatim, with the cascade** |
| Structure | page list | **section-by-section skeleton per page template** |
| Copy | positioning summary | **the section-by-section job of each block** |

**Default to asking. If the user already said "recreate / rebuild / I want to make one",
skip straight to RECREATE and do both.**

### RECREATE adds five passes that COMPETE never runs
1. **Harvest every asset and build a contact sheet.** Every `src|href|content|poster|srcset`
   matching an image/video extension, downloaded, dimensions + format + alpha + frame count
   tabulated, composited onto a checkerboard, and **actually viewed**. This is where the real
   finding usually is — on that run it was that the entire "infographic" layer was three phone
   mockups and **there were no diagrams at all**, which is only visible once you look.
2. **Upscale and read anything containing UI.** Their product mechanic (a two-field form; a
   personalised whiteboard photo) was legible only after resizing a 425px GIF frame 3×. A
   competitor's own screenshots are the cheapest product intel available.
3. **Section skeleton per page type.** Walk `<section|header|footer|nav>`, print class, id, the
   eyebrow and the first heading. Five page templates fell out of that site in one pass, and the
   universal `FAQ → CTA` ending with it.
4. **Component CSS verbatim**, not just `:root`. Grep the stylesheet for the signature selectors
   and print the declarations. Their CSS carried the author's own **reasoning in comments**
   (why `min(100vh,1000px)` beats `100vh`), which no amount of inspection would have recovered.
5. **How each creative was produced, and never guess.** Asserting
   provenance from style is a fabrication. Metadata, C2PA, reverse-image or the
   client's word — otherwise "origin undetermined."

### And the truncation rule, because it bit here
`text[:7000]` of a homepage read exactly like the whole homepage and **cost an entire pricing
section** with a billing toggle and eight features. **Print the total length beside any slice,
and never form a verdict about a document from a slice of it.**

## Field lessons from the brag + HyperFrames teardown (2026-09-23)

### Adoption numbers come from the registries, not from articles
An aggregator said Remotion drew "~60k" npm downloads a week; `api.npmjs.org` said **1,230,349**
(20x). The same aggregator overstated two smaller tools. Take downloads from
`api.npmjs.org/downloads/point/last-week/<pkg>`, stars and creation dates from the GitHub API, and
release cadence from `npm view <pkg> time --json`. Registry calls are free, fast and primary.

### For a tool, prove the mechanism with a toy, then run the real thing on the target machine
A 178-line reproduction of HyperFrames' render loop (clock shim, seek, screenshot, FFmpeg pipe)
rendered a correct clip twice with byte-identical output. That turned "how it works" from a
paraphrase into a measurement and sized "what would it take to build your own". Then the real
tool, run on the user's own Mac, rendered three **blank** videos while printing "artifact validated".
Neither finding exists in any doc: an explainer that never runs the tool can't know either.

### A delegated code map is a claim; spot-check its load-bearing lines
The pipeline-mapping agent's report held up on all twelve lines re-read at their citations, and
that re-read is what made its numbers safe to publish. Verify before quoting, even when it
usually holds.

### Licences: read the text, not the tag, and the product-specific terms over the general ones
- A model card tagged MIT (VibeVoice) also said "research and development purposes only".
- A pricing table's missing row is not the terms: ElevenLabs' *general* terms make free-plan
  output non-commercial, while its *music* terms allow free-plan commercial use with a credit.
- Some Remotion sound effects are labelled on their own detail pages as "not explicitly released
  under a free license": a package's MIT licence covers its code, not the media it points at.

### Two summaries of one page can both be wrong
A search summary said "AI-assisted"; a fetch summary quoted "No AI assistance". The raw page text
showed the quote was the site's header and the track page said neither. When a summary carries a
decision, fetch the page and read the text yourself.
