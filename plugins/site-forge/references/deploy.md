> **Deploy from an explicit `dist/`, never from the project root.** `.netlifyignore` is NOT
> honoured by `netlify deploy --dir .`. Doing so once published `research/BRIEF.md`, which
> contained the client's HOME ADDRESS, plus every build script and the stock image library.
> Recipe and the live 404 proof: `quality-checklist.md#clean-publish`.
>
> ```bash
> python3 scripts/make-dist.py .
> netlify deploy --prod --dir dist
> scripts/verify-published.sh <host> [owner-street-name]
> ```
> `./site-dir` below means the PUBLISH directory, never the project root. On a no-build
> static site those look identical, which is exactly how this went wrong on 8 of 26 sites.

# Deploy

> ## STOP. Deploying is gated.
> **Ask immediately before every deploy, every time.** Approval for one deploy is not
> approval for the next.
>
> **Default is local:** `python3 <skill>/scripts/preview.py 8096 dist`, then iterate at
> `http://127.0.0.1:8096`. Never `python3 -m http.server`: it has no HTTP Range, no
> extensionless URLs and no custom 404 (SKILL.md Phase 7). `preview.py` sends the site's own
> `_headers`, so the CSP is testable locally too; only Netlify Forms and Netlify's edge
> redirects need the live host.
>
> Deploy only for (1) a **paying client**, or (2) a **scheduled demo** that needs a live
> URL. Then batch every outstanding fix into ONE deploy.
>
> **Why:** 38 one-fix-at-a-time deploys to a single site in one session exhausted the
> 1,000-credit monthly allowance and forced a paid plan upgrade. Credits, not bandwidth,
> are the binding limit on this account.
>
> **Mobile QA happens BEFORE the first deploy, on the real phone, over a LAN preview of
> `dist/`** ([#lan-preview](#lan-preview)). This box used to say the opposite ("it cannot be
> verified locally"); that was corrected 2026-08-11 and cost deploys while it stood.


Netlify is the default host: instant, custom subdomain, and (the deciding
factor) **built-in Forms that email leads to ANY address with no recipient
verification** (the account itself is on a paid plan: [Netlify plan reality](#netlify-plan-reality-checked-live-2026-07-28)) (Web3Forms/Formspree make the recipient confirm first; Netlify
doesn't). Install the CLI only here, at deploy time.

## Contents
- [One-shot script](#one-shot-script)
- [Manual steps](#manual-steps)
- [Netlify Forms: the one recipe (detection, notification, verify)](#netlify-forms-the-one-recipe-detection-notification-verify)
- [Netlify CLI/API gotchas](#netlify-cliapi-gotchas)
- [Notification email](#notification-email)
- [Cloudflare Web Analytics (default — add on every deploy)](#cloudflare-web-analytics-default--add-on-every-deploy)
- [Security baseline (ship on EVERY build, added 2026-07-28)](#security-baseline-ship-on-every-build-added-2026-07-28)
- [Netlify plan reality (checked live 2026-07-28)](#netlify-plan-reality-checked-live-2026-07-28)
- [Submissions & rename](#submissions--rename)
- [here.now alternative](#herenow-alternative)
- [AI-crawler opt-in in robots.txt (added 2026-07-30, from the Liquid Agency teardown)](#ai-crawler-opt-in-in-robotstxt-added-2026-07-30-from-the-liquid-agency-teardown)
- [Netlify processing settings: two traps (2026-08-01)](#netlify-processing-settings-two-traps-2026-08-01)
- [Verify on the LIVE host, and verify the homepage](#verify-on-the-live-host-and-verify-the-homepage)
- [Asset versions must be content hashes](#asset-versions-must-be-content-hashes)
- [Before the first deploy: put it on the phone, not on Netlify](#before-the-first-deploy-put-it-on-the-phone-not-on-netlify)
- [Pre-deploy gates added 2026-08-11 (the concrete-scanning client, first live deploy)](#pre-deploy-gates-added-2026-08-11-the-concrete-scanning-client-first-live-deploy)
- [A brand-new site with a form: ONE deploy, not two (agency.example, 2026-10-05)](#a-brand-new-site-with-a-form-one-deploy-not-two-agencyexample-2026-10-05)
- [Netlify forms are OFF by default on new sites (2026-08-12)](#netlify-forms-are-off-by-default-on-new-sites-2026-08-12)
- [Publishing: two things that silently removed files (2026-08-18)](#publishing-two-things-that-silently-removed-files-2026-08-18)
- [Starting a local preview: never pipe it](#starting-a-local-preview-never-pipe-it)
- [Post-deploy checklist (added 2026-08-26, each item from a real miss)](#post-deploy-checklist-added-2026-08-26-each-item-from-a-real-miss)
- [The link file can empty itself, and `--site` alone does not save you (2026-09-14)](#the-link-file-can-empty-itself-and---site-alone-does-not-save-you-2026-09-14)

## One-shot script

```bash
bash ${CLAUDE_SKILL_DIR}/scripts/deploy-netlify.sh dist my-site-name [account-slug]
```

It takes only a built `dist/` (make-dist, then prune-dist) and refuses any other folder,
a project root included. It installs nothing: with no `netlify` CLI it prints how to install
it and exits 1, so ask Adam before installing. Then it creates-or-reuses the site, deploys
`--prod`, and if it finds an HTML `<form>` it enables Forms (the recipe in [#forms](#forms)).
Login is interactive the first time: if `netlify status` shows logged-out, ask the user to
run `netlify login` (don't try to automate the browser auth). Ask before running it, every
time: a deploy is outward-facing.

## Manual steps

```bash
# install (only at deploy time, and only after asking Adam: installing anything is his call)
npm i -g netlify-cli            # or: npx netlify-cli ...

# create the site (idempotent: reuse if the name exists)
netlify sites:create --name my-site-name --account-slug my-account

# deploy the built publish folder to production (never the project root)
netlify deploy --prod --dir dist --site <site-id>
# → prints the live URL: https://<client>.netlify.app
```

**No CLI on the machine (Nov 2 2026: it lived in an nvm Node that was removed).** The CLI's saved login in
`~/Library/Preferences/netlify/config.json` still works through the API, with nothing installed:
```bash
python3 <skill>/scripts/netlify-api-deploy.py --site <site-id> --dir dist --host <expected-host>
```
It sends each file's SHA1, uploads only what Netlify lacks, waits for `ready`, and refuses a site whose host isn't
`--host` or a folder that isn't a built `dist/` (both probed). the seafood build's Nov 2 deploy: 213 files, 19 uploaded,
then `dist-vs-live.py` read 6/6 pages and 200/200 assets identical. The token is never printed.

<a id="forms"></a>
## Netlify Forms: the one recipe (detection, notification, verify)

Every other mention of forms in this skill points here. New sites default
`processing_settings.ignore_html_forms` to **true**, which turns the build-time form
scraper **off**: a perfectly good `data-netlify="true"` form is never registered,
`listSiteForms` returns `[]`, and every submission 404s. Detection happens at deploy
time, so the setting alone does nothing. Three rules for every `updateSite` call:
wrap the fields in `body` (a top-level field silently does nothing, see the gotchas
below); put `ignore_html_forms` beside `html`, which is where Netlify returns it and
where `scripts/audit-forms.py` reads it (two older examples in this file nested it
inside `html`, which may be why they read as silent no-ops); and set
`pretty_urls:false` in the same object, because it rides there and must stay off
([processing settings](#netlify-processing-settings-two-traps-2026-08-01)).

**A brand-new site: one deploy** (agency.example, 2026-10-05). Set the settings BEFORE the
first deploy and the form is detected on that deploy (full sequence:
[A brand-new site with a form](#new-site-form)):
```bash
netlify api updateSite --data '{"site_id":"<ID>","body":{"processing_settings":{"html":{"pretty_urls":false},"ignore_html_forms":false}}}'
```

**An existing site:** flip the same setting, then redeploy, and force a re-upload of any
page whose form predates the flip (detection only re-scans files that are re-uploaded):
```bash
printf '\n' >> dist/contact.html                                 # any byte-level change
netlify deploy --prod --dir dist --site "$SITE_ID"
netlify api listSiteForms --data '{"site_id":"<SITE_ID>"}'       # check the field COUNT, not just the name
```

**Never delete a client's email alert to test quietly (2026-11-27, the junk-removal client).** Netlify now makes an
address outside the team confirm by email before any alert reaches it, or refuses it outright where that
isn't rolled out ("must be the email of a team member"). Addresses added before the rule keep working, so
deleting and re-adding one can stop the client's leads. `disabled` in `updateHook` is accepted and ignored.
A test that must not reach the client: fill the honeypot (Netlify discards it, nothing stored, no email),
or let the owner test from his own phone. A submission Akismet files as spam emails nobody.

**Notification:** recipients live on the SITE, not in the repo, so nothing local reveals
where leads go. A registered form with no hook drops leads into a dashboard nobody opens
(field lesson #209). Create the hook with the `body` wrapper (the bare form 422s; the REST
fallback is under [Notification email](#notification-email)), and read it back:
```bash
netlify api createHookBySiteId --data '{"site_id":"<ID>","body":{"type":"email","event":"submission_created","data":{"email":"leads@<domain>","form_id":"<FORM_ID>"}}}'
netlify api listHooksBySiteId --data '{"site_id":"<ID>"}'
# move an existing hook to another inbox (a client site, Oct 22 2026: verified by reading it back; the only hook on the site)
netlify api updateHook --data '{"hook_id":"<HOOK_ID>","body":{"type":"email","event":"submission_created","data":{"email":"<new@inbox>"}}}'
netlify api getHook --data '{"hook_id":"<HOOK_ID>"}'    # read data.email back; mask personal addresses in anything printed
```
Send leads to an address ON the client's (or Adam's) domain that forwards to the real
inbox, never straight to a persona Gmail: the domain address can move later without
touching Netlify. Fleet check for both halves: `scripts/audit-forms.py`.

The form markup itself (see `components.md`) needs: `name="..."
data-netlify="true"`, a hidden `form-name` input matching that name, a honeypot
(`netlify-honeypot="..."`), and real `name=` on every field.

## Netlify CLI/API gotchas

These four cost real debugging time on a multi-page build. Read before touching
`netlify api`.

**`updateSite` SILENTLY IGNORES top-level fields — everything but `site_id`
MUST be wrapped in `body`.** A top-level `name` no-ops (no error, exit 0), so a
*free* subdomain looks "taken" when nothing was ever written. Same trap for the
forms flip. Wrap it:

```bash
# rename — top-level "name" silently does nothing; "body" makes it stick
netlify api updateSite --data '{"site_id":"<SITE_ID>","body":{"name":"newname"}}'
# enable forms — same wrapper
netlify api updateSite --data '{"site_id":"<SITE_ID>","body":{"processing_settings":{"html":{"ignore_html_forms":false}}}}'
```

(Every example in this file now uses the `body`-wrapped form.)

**If even the `body`-wrapped form silently no-ops** (confirmed on CLI v26.1.0 —
the update call exits 0, but an independent `getSite` right after still shows
the old value), skip the CLI entirely and PATCH the raw REST API with the
account's token:

```bash
TOKEN=$(python3 -c "import json;d=json.load(open('$HOME/Library/Preferences/netlify/config.json'));print(list(d['users'].values())[0]['auth']['token'])")
curl -s -X PATCH "https://api.netlify.com/api/v1/sites/<SITE_ID>" \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"processing_settings":{"ignore_html_forms":false,"html":{"pretty_urls":false}}}'
```
This has been 100% reliable when the CLI wrapper wasn't. Verify with an
independent `netlify api getSite` afterward, don't trust the PATCH response
alone.

**`deploy --prod` resolves the site by ID, not name** — `--dir .` alone targets
whatever site is *linked*, which silently isn't the one you just created. Parse
the id and pass it explicitly:

```bash
SITE_ID=$(netlify api listSites | jq -r '.[] | select(.name=="my-site-name") | .id')
netlify deploy --prod --dir ./site-dir --site "$SITE_ID"
```

**Form detection only re-scans HTML files that are RE-UPLOADED in a deploy.** The
CDN diff skips unchanged files, so a page that already existed never gets its
`<form>` registered after you flip `ignore_html_forms`. Force a re-upload —
append a harmless newline so the file's hash changes — then redeploy and verify:

```bash
printf '\n' >> ./site-dir/contact.html      # any byte-level change forces re-upload
netlify deploy --prod --dir ./site-dir --site "$SITE_ID"
netlify api listSiteForms --data '{"site_id":"<SITE_ID>"}'   # confirm the form appears
```

**Delete a stale/registered form — needs BOTH ids.** `form_id` alone errors
`Missing required path variable site_id`:

```bash
netlify api deleteSiteForm --data '{"site_id":"<SITE_ID>","form_id":"<FORM_ID>"}'
```

## Notification email

Send every submission to any inbox — no action required from that inbox:

```bash
# find the form id
netlify api listSiteForms --data '{"site_id":"<SITE_ID>"}'

# create an email notification hook for that form (body-wrapped; the bare form 422s)
netlify api createHookBySiteId --data '{"site_id":"<SITE_ID>","body":{
  "type":"email",
  "event":"submission_created",
  "data":{"email":"leads@example.com","form_id":"<FORM_ID>"}
}}'
```

If that CLI call 422s ("Unprocessable Entity") with no useful detail, POST the
raw endpoint instead (same token-extraction trick as above) — `data.email` is
required, `data.to` 400s with "email can't be blank", and `form_id` is optional
(omit it to notify on every form on the site, useful when there's only one):

```bash
curl -s -X POST "https://api.netlify.com/api/v1/hooks" \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"site_id":"<SITE_ID>","type":"email","event":"submission_created","data":{"email":"leads@example.com"}}'
# list existing hooks (note: NOT /sites/<id>/hooks, that 404s):
curl -s "https://api.netlify.com/api/v1/hooks?site_id=<SITE_ID>" -H "Authorization: Bearer $TOKEN"
```

That zero-friction routing is why Netlify Forms beats the alternatives for a demo
you're handing to someone else.

## Cloudflare Web Analytics (default — add on every deploy)

Free, privacy-first pageview + referrer tracking, and the **default for every site-forge
deploy** (the user usually wants it). For a demo URL you've handed to one prospect, **any
visit that isn't you means the prospect looked**, and the referrer tells you which channel
they came from (Facebook DM, email, text). No cookies, so no consent banner needed.

It needs a token the user generates — it cannot be scripted. After the first `--prod` deploy:

1. Ask the user: in Cloudflare → **Analytics & Logs → Web Analytics → Add a site**, enter the
   deployed hostname (`<site>.netlify.app`), and paste back the `<script>` snippet.
2. Inject the beacon right before `</body>` (the snippet carries the token):

```html
<!-- Cloudflare Web Analytics -->
<script defer src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{"token": "THE_TOKEN"}'></script>
<!-- End Cloudflare Web Analytics -->
```

3. Redeploy (`netlify deploy --prod --dir ./site-dir --site "$SITE_ID"`).

**No `integrity=` SRI on this one** — Cloudflare rotates `beacon.min.js`, so a pinned hash
breaks analytics on their next update. This is the documented SRI exception (every other CDN
tag stays SRI-pinned). The token sits in the page in plain sight; that's fine for a private demo.

`auto` mode: this is a "needs the user" step → surface it in the Skipped/upgrade-later list
with the exact hostname to add in Cloudflare. `full` mode: ask for the token at deploy time.

## Security baseline (ship on EVERY build, added 2026-07-28)

Two files in the site root. Free, seconds to add. The whole 22-site portfolio was swept to this standard on 2026-07-28.

### `_headers`

The header set itself, and why it's hash-based now, lives in one place:
`seo-security-audit.md#security-headers` (eight headers, read from the two newest builds on
Oct 13 2026). This section's 2026-07-28 version used `X-Frame-Options: SAMEORIGIN`,
`frame-ancestors 'self'` and `'unsafe-inline'` for scripts and styles, on the reasoning that a
hash-based CSP breaks on every content edit; the build now writes the hashes on every run, which
removes that objection.

**The CSP must still be generated per site** from what that site actually loads, or it
silently breaks GSAP, Lenis, fonts and map embeds. Generate it by scanning every `.html` for
`<script src>`, `<link rel=stylesheet>`, `<iframe src>`, `<form action>` and fetch/sendBeacon
origins, plus the hashes of every inline block.

**Verify before shipping.** A wrong CSP fails silently and just looks like a broken site. Serve locally with the real headers applied, then in the browser confirm `typeof gsap`, `typeof Lenis`, `document.fonts.size`, and the computed `font-family` on `h1`. Do NOT trust an empty console or `transferSize: 0`: cross-origin resources report 0 without `Timing-Allow-Origin`, so that proves nothing either way.

<a id="robots"></a>
### `robots.txt`

Explicitly ALLOW the AI crawlers. Most agencies block them by reflex; being indexed by answer
engines is the point. This is the one list (the two that used to live in this file are merged
here; the second added `anthropic-ai`, the first had `Claude-SearchBot`, `Applebot` and
`bingbot`). Which bots matter for visibility: `OAI-SearchBot`, `PerplexityBot` and
`Claude-SearchBot` fetch for search; `GPTBot` and `ClaudeBot` are training only, so blocking them
costs no visibility, and `Google-Extended` governs Gemini training and grounding (AI Overviews
are Googlebot's, `local-seo-and-ai-search.md`, corrections 4). We allow them all anyway: the content is public and
we want it repeated with the business name attached.

```
User-agent: *
Allow: /

User-agent: OAI-SearchBot
Allow: /
User-agent: ChatGPT-User
Allow: /
User-agent: GPTBot
Allow: /
User-agent: Claude-SearchBot
Allow: /
User-agent: ClaudeBot
Allow: /
User-agent: anthropic-ai
Allow: /
User-agent: PerplexityBot
Allow: /
User-agent: Google-Extended
Allow: /
User-agent: Applebot
Allow: /
User-agent: Applebot-Extended
Allow: /
User-agent: bingbot
Allow: /

Sitemap: <canonical-host>/sitemap.xml   # only when sitemap.xml exists
```
Placement: after the `User-agent: *` block and any `Disallow` rules, before the `Sitemap:`
line, which goes last.

### Form spam

Honeypot on every form, which the builds already do correctly:
```html
<form data-netlify="true" netlify-honeypot="bot-field" method="POST">
  <input name="bot-field" hidden>
```
Honeypot stops naive bots, not headless ones. Escalate a single site to `data-netlify-recaptcha="true"` only after it actually gets spammed; reCAPTCHA costs conversion.

Netlify Forms already runs every submission through Akismet and files flagged ones in a Spam list, which notifies
nobody: check `?state=spam` before calling a lead lost (`quality-checklist.md`). A site whose form posts somewhere
Netlify can't see (its own backend) has none of that and needs the same four parts PERM Tracker built on Oct 25
2026: a honeypot; an invisible Turnstile check (a bad token refused, a missing one only counted against it, since
a fast person may send before it arrives); a content check that only ever **holds** (stored, listed for the owner
with "Not spam" and "Delete", deleted after 30 days, never bounced); and replies to the owner's own mail always let
through. Its write-up: `~/cc/perm-tracker/v2/CLAUDE.md`, "Oct 25 2026 (afternoon)".

### Known gap, accepted

Phone and email sit in plain text and get harvested, so clients start getting spam calls and "rank you #1" emails, and they notice it began after the build. Mitigation: route contact through the form, keep `tel:` (unavoidable, and a ringing phone is the goal), avoid a plain `mailto:`.

## Netlify plan reality (checked live 2026-07-28)

Every figure in this section is as of 2026-07-28 and hasn't been re-read since: the discount
it mentions was due to end on 2026-09-23. Re-read `Usage & billing` before quoting any of it.

The account is **NOT on the free tier**, so the widely-quoted "100 form submissions/month free cap" does not apply.

- Plan: **Personal**, $9/mo showing at **$4.50** until the 50% discount ends 2026-09-23.
- Allowance: **1,000 credits/month**. Billing period runs 23rd to 22nd.
- Projects: **22 of 500**. Concurrent builds 1.
- **Form submissions are effectively zero** (daily chart tops out at 2), so forms are not the constraint anyone assumes they are.

**The real constraint is credits, and it has already been breached.** Usage by period: 337 → **1.4K** → 559 current. The June-July period went **40% over the 1,000 allowance**, and one single day hit 435 credits. Credits are consumed by builds, bandwidth, web requests, compute and image transformations, not by forms.

Practical rule: **watch credits, not form quota.** Video builds and image-heavy rebuilds are what spike it. Check `Usage & billing → Account usage insights → Credits` before a batch of rebuilds.

## Submissions & rename

```bash
netlify api listFormSubmissions --data '{"form_id":"<FORM_ID>"}'   # read leads
netlify api deleteSubmission --data '{"submission_id":"<ID>"}'      # clear a test
netlify api updateSite --data '{"site_id":"<SITE_ID>","body":{"name":"cleaner-name"}}'  # rename → <client>.netlify.app
```

Prefer a clean subdomain with no dashes when the name is available.

## here.now alternative

`here.now` is an agent-hosting option (publish → upload → finalize via its API/
skill) — fine for a quick static drop, but it has **no built-in forms**, so for
any lead-capture site Netlify wins. Mention it only if Netlify is unavailable.

## AI-crawler opt-in in robots.txt (added 2026-07-30, from the Liquid Agency teardown)

**Ship the opt-in block in EVERY `robots.txt`**, ours and every client build: the list and its
placement are in [`robots.txt`](#robotstxt) above. Most sites either ignore the question or
silently block these; liquidagency.eu opts in **by name**, which is why it surfaces in AI
answers. Applied to a junk-removal client-v2 and smallengine-demo 2026-07-30 (8/8 agents each).

For a local trade, being quotable by ChatGPT/Claude/Perplexity when someone asks *"who does junk
removal in an exurban town"* is free distribution. There is no downside for a marketing site: the
content is already public and we WANT it repeated with the business name and phone attached.

**It is also a sellable line item.** Liquid productised it as a service page (`/geo-ai-search`)
plus two guides, and sells GEO/Generative Engine Optimization as its own engagement. The
technique is in `local-seo-and-ai-search.md` (move 6); this is the packaging.

---

## Netlify processing settings: two traps (2026-08-01)

**Pretty URLs rewrites your internal links and breaks the canonical.** With it on,
every `href="/x.html"` is SERVED as `href='/x'` while `<link rel=canonical>` and
the sitemap still say `/x.html`. Every internal link then points at a
non-canonical URL. It also reorders attributes, which makes a local-vs-live diff
look like a version mismatch when nothing actually differs. Two live sites had
this. **Keep it off** so what the build emits is what ships:

```bash
netlify api updateSite --data '{"site_id":"<ID>","body":{"processing_settings":
  {"html":{"pretty_urls":false},"ignore_html_forms":false}}}'
```

**It is easy to enable by accident**, because it rides in the same
`processing_settings` object as `ignore_html_forms`, which you must set to
`false` to get form detection. Set both explicitly, every time.

**Form detection needs `ignore_html_forms:false` PLUS a redeploy:** the recipe is
[#forms](#forms).

## Verify on the LIVE host, and verify the homepage

`netlify deploy` prints "Deploy complete" even when the publish directory was
wrong. One project keeps its HTML in `site/`, so a dist built from the project
root nested `index.html` one level down and **404'd the live homepage** while the
deploy log said success.

```bash
curl -s -o /dev/null -w '%{http_code}\n' https://<host>/          # must be 200
curl -s -o /dev/null -w '%{http_code}\n' https://<host>/zzz-nope  # must be 404
```

## Asset versions must be content hashes

A hand-bumped `?v=<int>` is one you forget to bump. `site.css?v=1` served the
FIRST stylesheet for hours while two CSS-only fixes sat live and correct, and
both were reported as "still broken" because the browser never refetched.

```python
CSS_V = hashlib.md5(open("assets/css/site.css","rb").read()).hexdigest()[:8]
```


<a id="lan-preview"></a>
## Before the first deploy: put it on the phone, not on Netlify

*Added 2026-08-11. The doctrine used to say mobile QA had to wait for a live URL.
It did not, and believing so cost deploys and Netlify credits.*

```bash
python3 <skill>/scripts/make-dist.py .
python3 <skill>/scripts/preview.py 8099 dist 0.0.0.0
#   http://127.0.0.1:8099
#   http://192.168.1.153:8099   <- from your phone, same Wi-Fi
```

`preview.py` is the ONLY preview to use. It does extensionless URLs (so `/services`
resolves the way Netlify resolves it), a real 404 status from `404.html` (so the
did-you-mean can be tested), and HTTP Range (so video seeks instead of snapping to 0).

**The macOS firewall blocked the phone from the LAN preview on Aug 24 2026**
(ERR_CONNECTION_TIMED_OUT on the phone while the Mac curled its own LAN IP fine: a
self-curl never crosses the network, so it proves binding, not reachability). Since then
both Pythons that run `preview.py` (`/opt/homebrew/Caskroom/miniconda/base/bin/python3.13` and
the Command Line Tools' Python 3.9) have been allowed incoming connections, with the
firewall still on (read Oct 13 2026). **Re-read Nov 2 2026: only the 3.9 one is still listed**, so a phone preview
runs as `/usr/bin/python3 <skill>/scripts/preview.py <port> dist 0.0.0.0`. Only a real phone loading the LAN URL proves it
works. Leave the firewall's settings to Adam. The fallback that worked when the phone
couldn't reach it: ship the diagnostic INSIDE the deployed product, gated on a query param
(`?diag=1` renders a measurement overlay, inert otherwise); the production URL is the one
page the phone can always reach.

**Serve `dist/`, never the project root.** The guard enforces this: a non-loopback bind
is refused for any directory containing `research/`, `build/`, `qa/`, `src/`, `video/`,
`assets/source/`, `.env` or `package.json`. It is not advisory, because the failure is
silent and severe. An orphaned root preview was once found serving 132 client phone
numbers, and a build root routinely holds a client's home address.

That guard earns its place immediately: the first time it ran it refused `dist/` itself,
because `make-dist.py` had been copying the whole Remotion project in (13 duplicate
stills, the music bed, the raw VO mp3 and the VO script, 15MB). Fixed. Note the fix
that was too broad: adding `video` to the any-depth skip list also dropped
`assets/video/promo.mp4`, the one file the Remotion project exists to produce. Names
that are a build directory at the TOP level but a legitimate asset folder deeper down
need a top-level-only rule.

**Check on the phone, before asking to deploy:** the sticky call bar is present and
measures itself, the menu has no gap under the header mid-animation, the footer clears
the bar, nothing overflows, the hero CTAs are reachable without scrolling, and every
tap target is comfortable with a thumb.

Order of operations, every build: **build, gates, rendered audit
(`quality-checklist.md`, "Ship a RENDERED audit"), LAN preview on the real phone, fix
everything, THEN ask to deploy**, and one deploy per review round, never one per fix
(38 per-fix deploys to one site exhausted the 1,000-credit monthly allowance). The cadence that worked on the land-clearing client
(2026-08-11): say up front "one deploy, then I batch every fix from QA into a single
redeploy", and hold to it; three deploys covered the first ship, a full live and mobile QA
round and a follow-up review. Keep asking before each one; when Adam is in a live-review
loop, offer him the option to waive the ask rather than assuming it. (The global rule now
wins over that last suggestion: ask before every deploy, and one yes never covers the next,
`~/.claude/CLAUDE.md` "Ask first".)

---

## Pre-deploy gates added 2026-08-11 (the concrete-scanning client, first live deploy)

Three faults reached production on the first deploy of a build that had passed every
existing gate. All three are now mechanical checks. Run them in this order:

```bash
python3 <skill>/scripts/make-dist.py .        # withhold by TYPE
python3 <skill>/scripts/prune-dist.py dist    # withhold by REFERENCE
python3 <skill>/scripts/audit-dead-targets.py dist --host <domain>   # did the prune eat a font or a card?
du -sh dist                                   # LOOK at it
netlify deploy --prod --dir dist --site <id>
bash <skill>/scripts/verify-published.sh <host> <owner-street-name>
python3 <skill>/scripts/dist-vs-live.py <host> dist                  # live == dist, byte for byte
```

### 1. `make-dist.py` alone is not enough: it withholds by TYPE, not by USE
It cannot know that `assets/gbp/` is a 177MB pool of raw client-photo originals that the
responsive ladder reads FROM and the site never links TO. First `dist/` for the concrete-scanning client was
**321MB**, of which **222MB was referenced by nothing** — including 69MB of raw harvest
folders sitting in the project root. `prune-dist.py` removes media no HTML/CSS/JS/manifest
references. **Raw harvest belongs under `research/`**, which make-dist already withholds.

**Look at `du -sh dist` every time.** A 17-page site is tens of MB. Hundreds means
something unreferenced is riding along.

### 2. A reference-based prune WILL eat your social cards unless it normalises URLs
`og:image`/`twitter:image` are absolute (`https://host/assets/og/home.jpg`), so a naive
comparison against relative paths marks all of them orphaned. **This has now happened
twice on this fleet.** `prune-dist.py` reduces every reference to a root path, scans CSS
and JS as well as HTML, **computes the deletion set before deleting anything**, and
refuses outright if `assets/og`, `assets/img` or `assets/fonts` would come out empty.
Probe it with a known-bad input after any edit; the first version validated *after*
deleting and reported "refusing to publish" about files it had already removed.

### 3. `SITE` must equal the host you actually deploy to
Every canonical, all sixteen og/twitter tags and the `sitemap.xml` line are built from one
constant. It was still set to a placeholder host that had never been registered, so the
whole site pointed at a domain that does not resolve — and **every SEO gate passed**,
because they check the tags are present and self-consistent, not that the host exists.

```bash
# after deploy, one curl settles it
curl -s https://$H/robots.txt | grep Sitemap
curl -s https://$H/ | grep -o '<link rel="canonical"[^>]*>'
```

### Post-deploy smoke test that is worth the 20 seconds
```bash
for p in "" services projects contact about faq; do
  printf "  /%-24s %s\n" "$p" "$(curl -s -o /dev/null -w '%{http_code}' https://$H/$p)"; done
curl -s -o /dev/null -w "  404 -> %{http_code}\n" https://$H/nonsense
for c in home services projects contact about area faq how condo; do
  curl -s -o /dev/null -w "  og/$c %{http_code}\n" https://$H/assets/og/$c.jpg; done
netlify api listSiteForms --data '{"site_id":"<id>"}'   # must list the form name
```
The OG loop is what caught the deleted cards. **A social card that 404s is invisible until
somebody shares the link**, which is exactly when it matters.

### Creating a new site with the CLI
`netlify deploy --site <name>` fails with *"Project not found"* when the site does not
exist yet and the directory is unlinked. Create it first, then deploy by **ID**:
```bash
netlify sites:create --name <slug> --disable-linking     # prints the Project ID
netlify deploy --prod --dir dist --site <project-id>
```

<a id="new-site-form"></a>
## A brand-new site with a form: ONE deploy, not two (agency.example, 2026-10-05)

Set the processing settings BEFORE the first deploy and the form is detected on that deploy, so the
"budget a second deploy" note below doesn't apply to a new site:
```bash
netlify sites:create --name <slug> --disable-linking          # prints the Project ID
netlify api updateSite --data '{"site_id":"<ID>","body":{"processing_settings":{"html":{"pretty_urls":false},"ignore_html_forms":false}}}'
# build, make-dist, prune-dist, audit-dead-targets --host <slug>.netlify.app, then:
netlify link --id <ID>                                         # from the folder that holds dist/
netlify deploy --prod --dir dist --site <ID>
netlify api listSiteForms --data '{"site_id":"<ID>"}'          # the agency site: 'audit', 7 fields, first time
```
The notification hook (recipe in [#forms](#forms)) came back with `form_id: None`, which means it
fires for every form on the site.
Going live on the custom domain the same night: `domains-and-email.md` section 11.

## Netlify forms are OFF by default on new sites (2026-08-12)

The recipe that came out of this (detection, a hook on the site, verify) is [#forms](#forms).
This section's own example set `"pretty_urls":true` and pointed the hook at the personal Gmail,
both of which the rest of this file forbids; they're gone. What stays: audit the whole fleet
periodically. A 2026-08-12 sweep found **26 of 38 sites** still notifying the personal gmail.
Change ours with `updateHook` to an address on the domain; leave client addresses alone.

**Verify security headers on the LIVE response, never the source file:**
```bash
curl -sI https://<host>/ | grep -iE '^(strict-transport|x-frame|content-security|cross-origin)'
```
And prove the published surface is clean by asking for what should NOT exist:
`/research/BRIEF.md`, `/build/shell.py`, `/PLAN.md` must all return 404.

## Publishing: two things that silently removed files (2026-08-18)

**`prune-dist.py` resolved every CSS `url()` against the SITE ROOT.** It does scan `.css` and does
collect `.woff2`, so it read as correct. But `assets/fonts/fonts.css` names its files as bare
`url(k3kPo8….woff2)`, which resolves against **that stylesheet's own directory**: so it never
matched `assets/fonts/k3kPo8….woff2` and **7 of 10 font files were deleted from `dist/`**. The
three survivors were only safe because the HTML also preloaded them with absolute paths.

Fixed in the shared script by registering both readings (over-keeping is harmless, under-keeping
ships 404s):

```python
here = os.path.relpath(root, DIST)
if not u.startswith(("/", "http")):
    refs.add(os.path.normpath(os.path.join(here, u)))
```

This is the **third** time this pruner has removed something invisible: social cards twice,
now fonts. **Gate it per site**: walk every `url()` in every shipped stylesheet and assert the
target exists. Verify by moving one file aside and confirming the gate fires.

**Verify a fresh deploy with a cache-buster.** A live sweep immediately after deploying reported a
copy defect that was absent from source, from `dist/` **and** from the deployed file, and it had read
a stale CDN copy. Append `?cb=<ms>` and send `Cache-Control: no-cache`, or you will chase a
phantom, or worse, believe a fix landed when it did not.

## Starting a local preview: never pipe it

`preview.py 8140 dist 127.0.0.1 | head -12 &` produced a process that `lsof` reported **LISTENING**
while `curl` returned **status 000**. `head` closed the pipe, the server died partway up, and the
socket lingered. `setsid` does not exist on macOS to work around it.

Use the harness's own background mechanism, then prove it with content, not a status code:

```bash
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:PORT/
curl -s http://127.0.0.1:PORT/ | grep -o '<title>[^<]*'     # assert the TITLE
curl -sI http://127.0.0.1:PORT/ | grep -i content-security  # preview.py sends the real headers
```

---

## Post-deploy checklist (added 2026-08-26, each item from a real miss)

1. **Assert the Production URL is the expected host.** A bare `netlify deploy --prod --dir dist`
   with a missing `siteId` **creates a new site**, publishes the whole client site to it, and
   prints `Deploy complete` with a green URL. Always `--site <id>`. (Field lesson 291.)
2. **Verify the change on the live domain**, not in the deploy output. One `curl | grep` for the
   thing you actually changed.
3. **Run IndexNow.** `python3 build/indexnow.py` — it cannot live in the build (the key file must
   be live first), so it is an orphan nobody calls. Want `HTTP 200 for N url(s)`.
4. **If the deploy added a third-party script, verify the beacon, not the markup.** Under this
   fleet's `default-src 'self'`, a blocked script sits in the DOM looking perfect and collects
   nothing. `performance.getEntriesByType('resource').filter(r => r.name.includes('<vendor>'))`
   must show the event request. (Field lesson 296.)
5. **Renamed or regenerated an image?** `/assets/img/*` is `immutable, max-age=31536000` — a
   returning visitor will not see a replacement at the same filename for a year, while
   Netlify's own edge updates on deploy, so `curl` shows the new bytes and it looks fine.
   Rename it (`trailer-loaded` -> `dump-trailer`; the references all live in the build
   source, so it's a one-line regex). Caught on the junk-removal client 2026-08-22 by checking the LIVE
   `content-length` against the retired file's byte count BEFORE deploying. Regenerated OG
   cards need the same: a content-hashed name or `?v=<content hash>`, never a hand-bumped
   `?v=1`. A cache-buster then breaks any gate that resolves the URL to a path: split on `?`
   before `Path.exists()`, and re-probe by deleting a card to prove the gate still catches a
   real miss.
6. **Prove live == dist** (2026-09-23): `scripts/dist-vs-live.py <host> dist`. Every page and
   file should be byte-identical; the page with the Netlify form differs only inside its
   `<form>` tag, because Netlify rewrites that tag at deploy. Anything else is a stale CDN copy
   or a publish that is not what you think.
7. **Take the phone score from Google, before AND after the deploy**, through the
   pagespeed.web.dev page in the browser (the keyless API is out of quota; the read is in
   `performance.md`). 2026-09-23: the junk-removal client 82 to 97, the truck client 83 to 92. One run each, and say so.
8. **"Deploy everything" when nothing changed since the last deploy is a check, not a deploy.**
   `find dist -type f -newer <that deploy's log>` returning nothing, plus a clean step 6, proves
   the live site is the committed one. A second deploy of identical files spends credits and
   proves less. Say that to Adam rather than silently skipping or silently redeploying.


## The link file can empty itself, and `--site` alone does not save you (2026-09-14)

After 28 clean deploys with `--site <id>`, `netlify deploy` refused twice with
`Error: Project not found. Please rerun "netlify link"`. `.netlify/state.json` read `{}`.
netlify-cli 26.1.0 treats an EMPTY link file differently from a MISSING one: empty refuses
(good), missing creates a stray site (the 2026-08-26 the junk-removal client accident). Fix without a new site:
`netlify link --id <id>`. Every deploy step now runs:

```bash
test -s .netlify/state.json || netlify link --id "$SITE_ID"
netlify deploy --prod --dir dist --site "$SITE_ID" | tee /tmp/deploy.txt
grep -q "https://$HOST" /tmp/deploy.txt || echo "WRONG HOST, STOP"
```

Then compare a changed asset's live byte size with local (`curl -s -o /dev/null -w
'%{size_download}' "URL?cb=$(date +%s)"`) rather than trusting "Deploy complete".

**Dead-target sweep is a gate now.** `scripts/audit-dead-targets.py <root>` (self-test with
`--probe`): every `href`, `src`, `poster`, `srcset` and root-relative `content=` must resolve
under Netlify's static rules. The orphan audit cannot see a link to nowhere; a card href built
from a content slug 404'd live for a whole round.

**One deploy per review round.** This demo took 34 deploys in 20 hours because the owner
reviewed live and the early rounds shipped per fix; the later rounds batched to one. The
finishing chain that fits one Bash call: remix, posters, copy, rebuild, gates, dead-target
sweep, link-file check, dist, deploy, live byte check.

## Preview to live: one switch in the generator (a client site, Oct 25 2026)

A preview build for the client's review carries `noindex` (meta and `X-Robots-Tag`), a preview footer line and the
`.netlify.app` host. Put it behind one setting (`site.json`: `mode` "preview" or "live", and `host`): live drops the
noindex and the footer line, sets every canonical, `og:url` and sitemap entry to the real host, and adds the forced
`https://` and `http://<name>.netlify.app/* -> host 301!` rules. The deploy scripts read the host from the same file.
Test a trial live build (gates, `audit-dead-targets.py --host`, no `.netlify.app` left in any page) and restore preview
before the domain resolves. The post-deploy check must branch by mode: in live, no noindex header, `index, follow`, and
every alternate address 301s to the host. Domain moves: `domains-and-email.md` section 12.

