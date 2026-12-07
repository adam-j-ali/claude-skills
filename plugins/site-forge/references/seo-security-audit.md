# SEO, local SEO and security: the audit, and what it keeps catching

Run `scripts/audit-seo.py` from the site root. It reports only, deliberately:
several of these are easy to "fix" into something worse.

```bash
python3 ~/.claude/skills/site-forge/scripts/audit-seo.py     # exit 1 on any HIGH
```

It checks indexability vs sitemap membership, title/description length and
uniqueness, one h1, JSON-LD parse + required properties, bare `LocalBusiness`,
`aggregateRating` on your own site, breadcrumbs on inner pages, FAQ schema
matching visible content, `target=_blank` without `noopener`, third-party scripts
without SRI or crossorigin, inline event handlers, and NAP consistency.

---

## The findings that recur

### FAQ schema drifting from the visible page
The single most common real defect. Schema said *"Do you shoot film or digital?"*,
the page said *"Film or digital?"*. Four answers had drifted too. Google requires
the marked-up content to match what the visitor sees; paraphrase is a rich-result
risk and, at the extreme, a manual action.

**Generate the schema FROM the markup rather than writing it twice.** Pull the
questions out of the buttons and the answers out of the panels, then serialise.

### `X-Robots-Tag: index, follow` sent site-wide
It was going out on every response including the two pages carrying a `noindex`
meta tag. The rules combine and the restrictive one should win, but sending an
explicit *index* header for a page you are asking not to be indexed is a
contradiction no crawler should have to resolve.

Indexable is the default. **State only the exception:**

```
/thanks.html
  X-Robots-Tag: noindex, nofollow
/404.html
  X-Robots-Tag: noindex, nofollow
```

### Structured data missing on a page you forgot was indexed
Credits, colophon and licence pages are real indexed pages. They need at least
`WebPage` + `BreadcrumbList`. A `noindex` page needs neither, and the audit
exempts them rather than nagging.

### The business node is thin
`name` + `url` + `address` is not local SEO. What is worth adding, when true:
`geo`, `serviceArea` (a `GeoCircle` for a service-area business), `logo` as an
`ImageObject` with real dimensions, `foundingDate`, `founder`, `knowsAbout`,
`contactPoint`, `additionalType` pointing at a Wikipedia concept,
`currenciesAccepted`.

---

## Local SEO: the three things not to invent

A demo or a thin brief tempts you to fill the schema in. Do not.

1. **No phone number that does not exist.** If the site takes enquiries by form
   only, the `contactPoint` is the form URL. An invented number is worse than an
   absent one: it is the N and the P of NAP, and it is wrong everywhere it is
   scraped.
2. **No `sameAs` without real profiles.** Linking to nothing is worse than not
   linking.
3. **No street address for a service-area business.** This is Google's own
   guidance, not a shortcut. `PostalAddress` with locality, region and country,
   plus `geo` and `serviceArea`, is the correct shape.

## Picking the schema type

Use the narrowest `LocalBusiness` subtype **that actually fits**, and verify
against the page content rather than the business name. But also know when the
narrowing stops: schema.org has **no photographer subtype**, so
`ProfessionalService` is the correct narrowest type there, not a lazy fallback.
Reaching for something more specific than exists is how you end up with
`MotorcycleRepair` on a shop that services mowers.

Never `aggregateRating` on a business's own site: a business that controls the
reviews about itself is ineligible for the star feature, and republishing another
platform's score breaks the "don't aggregate ratings from other websites" rule at
the same time. Show it as visible, linked copy.

---

<a id="security-headers"></a>
## Security headers: the one set (every other file points here)

**What the fleet ships now: eight headers, with a hash-based CSP and no `'unsafe-inline'`.**
Read from the two newest builds' `_headers` on Oct 13 2026: agency.example (Oct 11) and the seafood build
Stone Crab (Sep 30) ship the same set:

```
/*
  X-Frame-Options: DENY
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  Permissions-Policy: geolocation=(), microphone=(), camera=(), payment=(), usb=(), interest-cohort=()
  Strict-Transport-Security: max-age=31536000; includeSubDomains
  Cross-Origin-Opener-Policy: same-origin
  Cross-Origin-Resource-Policy: same-origin
  Content-Security-Policy: default-src 'self'; script-src 'self' 'sha256-<inline script>';
    style-src 'self' 'sha256-<each inline style block>'; img-src 'self' data:; media-src 'self';
    font-src 'self'; connect-src 'self' <only the APIs the page calls>;
    frame-src <only the embed origins, e.g. https://www.google.com https://maps.google.com>;
    form-action 'self'; frame-ancestors 'none'; base-uri 'self'; object-src 'none';
    manifest-src 'self'; upgrade-insecure-requests
```
(The CSP is one line in the file; it's wrapped here to read. Leave out a `frame-src` or
`media-src` the site doesn't need.)

**Why hashes and not `'unsafe-inline'`:** the old objection (deploy.md's 2026-07-28 baseline,
"hash-based CSP breaks on every content edit") goes away when the BUILD writes the hashes. Every
build computes the sha256 of each inline `<script>` and `<style>` (the critical CSS included) and
writes them into `_headers` on every run, so a content edit re-hashes itself
(`signature-pieces.md` 14 and 19; `scripts/qa-static.py` checks the hashes match). What it costs:
`style=""` attributes are blocked, so positions come from attribute selectors
(`signature-pieces.md` 18), and a preload `onload` swap is blocked too (`performance.md`).

**Older sets still live on older builds**, and that's why the docs disagreed: the junk-removal client (Sep 23) ships
nine, with `X-Permitted-Cross-Domain-Policies: none`, `'unsafe-inline'` styles,
`frame-ancestors 'self'` and HSTS `preload`; the 2026-07-28 baseline in `deploy.md` had
`'unsafe-inline'` scripts as well. `X-Permitted-Cross-Domain-Policies: none` is a harmless extra
if a build wants it.

**Do not add COEP** unless you have checked every cross-origin asset sends CORP.
It breaks Google Fonts.

### Verify the CSP against what the page ACTUALLY requests

Reading the policy and nodding is how a CSP that blocks your own fonts ships.
Parse the header, collect every external origin from the markup **and from
`@import` inside the stylesheet** (fonts are loaded by the imported CSS, not by
the markup, which is exactly the origin people forget), and diff them.

`scripts/audit-seo.py` does the markup half; the CSS `@import` half is worth a
separate three lines whenever the font strategy changes.

A CSP with no `frame-src` silently blocks every embed, which is how a map that
was written down and paid for never appears.

## A client-side password is not a gate (found live, 2026-08-12)

Two live sites in this fleet were "password protected" by a JavaScript check over a fully-served
document. The whole page, **118KB**, reaches every visitor; the password only decides what the
browser paints. Both were publicly serving the **Lead & Call Tracker password** and a personal
email address.

- **Never put a credential in a document that is served**, whatever gate sits in front of it.
- **Test a gate by fetching with no session and grepping the raw body.** A prompt in a browser
  proves nothing:
  ```bash
  curl -s https://<host>/ | grep -c '<the secret>'   # must be 0
  ```
- **Anything publicly fetchable is burned.** Editing the file does not un-publish it. Rotate.
- Real protection is server-side: Netlify's own password protection, or a function that checks
  before returning content.

Add to the pre-ship sweep for every build, against the built `dist/`:
```python
BAD = {"owner home address": r'\d+\s+\w+\s+(St|Ave|Rd|Dr)\b',
       "personal gmail": r'<your-personal-address>', "tracker password": r'<tracker password: ~/.config/adam-private/passwords.md>',
       "research docs": r'BRIEF\.md|FB-REVIEWS', "aggregateRating": r'aggregateRating|ratingValue'}
```
and repeat it against the LIVE host after deploying.


---

## LOCAL SEO AND AI SEARCH ARE A SEPARATE AUDIT, AND THEY LIVE IN THEIR OWN FILE

`audit-seo.py` checks the page. It does not check whether the business is findable, which
is a different question with different answers. Read
**`references/local-seo-and-ai-search.md`** before any local-business build or audit. It
carries the six moves the $100M home-service brands run, Google's Business Profile rules
quoted from the primary source (two of the six moves are against them), the measured state
of our own fleet, and the gate:

```bash
python3 ~/.claude/skills/site-forge/scripts/audit-local-seo.py <site-dir>
python3 ~/.claude/skills/site-forge/scripts/audit-local-seo.py --fleet ~/money
```

One H1, meta description, a sticky element containing a `tel:` link, JSON-LD, `robots.txt`
AI-crawler policy, sitemap, phone-number consistency, per-city pages.

**Check `robots.txt` for an AI-crawler block on every inherited site.** Some hosts and
prior agencies ship one by default, and it silently removes the client from every language
model. Our fleet blocks none of them; a client's old site may.

---

## Two defects a page-walking audit structurally cannot find (2026-09-05)

Both found on permtracker.app *after* a 41-place sweep of its live pages came
back clean, because neither surface is a page.

**1. A schema subtype can be the rejected answer.** Search Console flagged a
Dataset's `creator` as *"Invalid object type"*. The value was
`GovernmentOrganization` - which IS an `Organization` by schema.org's own class
hierarchy. **Google's structured-data parsers match `@type` literally and do not
walk that hierarchy**, so the more precise answer was the wrong one. Use the bare
type the Google docs name (`Organization`, `Person`) and put the specificity in
`name`, which loses nothing.

Only one item was affected because every other Dataset on that site took its
creator as an `@id` reference to a shared Organization node. **A hand-rolled
inline schema object beside a shared helper is where this class of defect
lives** - grep for inline `"@type"` literals that the helper would otherwise
have supplied.

**2. Enumerate surfaces by how they are READ, not by whether they are pages.**
The two most machine-read surfaces on that site were a route handler
(`llms.txt`, whose blockquote summary is the single most quotable line for an
LLM) and a JSON-LD `description` living in a lib and rendering on every page.
An audit that crawled live pages saw neither, so both still carried the exact
product misdescription the audit existed to remove - and it was that
misdescription that had made Google's AI Mode state the product's capabilities
wrongly in the first place.

Checklist of non-page surfaces to include in any copy or framing audit:

- `llms.txt` (and `llms-full.txt` if present)
- JSON-LD emitted from shared helpers, not just from page files
- `robots.txt` and the sitemap index (a sitemap INDEX lists sitemaps, not pages -
  a submitter that walks `<loc>` one level deep submits five XML files and reports
  success)
- OG/Twitter descriptions set in a root layout
- web app manifest `description`
- email templates, which quote the product back to users

**And gate framing on FACTS, not phrasing.** The gate written here asserts that
each surface names all three program prefixes. A gate that tried to judge whether
the framing "felt" right would flag every honest mention of the main product on a
site about that product.

## The glued-text tool's number needs a control before you act on it (2026-09-05)

`fix-glued-text.py` is tuned for the STATIC fleet, where a build step rewrites
emitted HTML and the sites end up unusually clean. Pointed at a React/Next app it
returns a large number that is mostly **not a defect**, and the first instinct is
to go fix it.

Run it against permtracker.app: **167 joins**. Ground truth from an actual
`textContent` walk: **317**. Then the control, which is the step that matters:

| | glue per 1k words |
|---|---|
| a static fleet site (the truck client) | 6.7 |
| junkremoval-demo.example | 12.0 |
| **permtracker.app** | **34.7** |
| react.dev | 171.9 |
| stripe.com | 182.9 |
| vercel.com | 729.2 |

The static sites score low because the build step pads block boundaries too -
something react.dev and Stripe do not bother with. **Any two adjacent block
elements concatenate in `textContent`.** `</p><h2>Next</h2>` reads as one run on
every website ever built, which is why a raw count over a whole page is mostly
counting HTML.

**The class that actually damages a SERP is narrower: ONE PHRASE split across
inline siblings.** the junk-removal client's was `<b>Northeast <State></b><span>Junk Removal</span>`
- a business name reading as one word, and Google printed it that way. Test for
exactly that, and nothing else:

```python
# split-phrase glue INSIDE a single heading - the only shape worth chasing
for tag in ("h1", "h2", "h3"):
    for m in re.finditer(rf"<{tag}\b[^>]*>(.*?)</{tag}>", html, re.S | re.I):
        text = unescape(re.sub(r"<[^>]+>", "", m.group(1))).strip()
        if re.search(r"[a-z][A-Z]", text):
            print(f"<{tag}>: {text!r}")
```

Measured across the fleet on 2026-09-05: **zero** on permtracker, **zero** on
the truck client, and **zero on the junk-removal client, which is fixed** - its lockup reads as its full
name again.

**And read the live SERP before spending anything.** For the junk-removal client the damage was
proven by reading the listing. permtracker's listings are clean, which downgrades
its 317 from an active defect to the portfolio build one and settles whether the work is
worth doing.

**On a React app the fix is also more expensive than it looks.** Only shared
chrome can be fixed once; the rest is spread across page components. And a
whitespace text node between table cells is invalid HTML and a hydration error,
so a blanket pass breaks tables. Fix the shared chrome, leave the rest.


## Read the Firewall traffic tab before cutting pages (permtracker, 2026-09-06)

A $40/6-day Vercel bill was attributed to "too many entity pages". The
Firewall Traffic tab said otherwise in one screen: **Facebook, Inc. (AS32934)
sent 553,800 of ~852,000 requests in 24 hours**, one JA4 digest for all of it
(one program), rotating through dozens of IPs, 87% of it wearing browser user
agents and ignoring robots.txt. Entity pages were 2.6% of requests. Cutting
them would have moved nothing.

Identify a crawler by **ASN + JA4**, never by user agent or IP, and scope the
response by path: deny on the expensive dynamic path (already `Disallow`ed, so
no good crawler is affected), rate-limit the ASN keyed on JA4 elsewhere (30/min
lets it index every page daily and cuts it 92%), exempt `facebookexternalhit`
and `WhatsApp` so shared links keep their preview cards. Leave the managed
"Bot Protection" and "AI Bots" toggles in Log mode: enforcing them challenges
your own revalidation POSTs and the AI crawlers you want for AEO. The natural-
language rule generator inverts "does not contain"; check every operator
before publishing.

Vercel Hobby's 1M edge requests/month counts CACHED hits and pauses the project
when exceeded; a site with ~2M human requests a month cannot fit whatever it
cuts. Get the plan's real table from the docs page before promising "free".

## Split the load by what it is before blaming bots (permtracker, 2026-10-20)

Two lessons from one busy afternoon on a self-hosted Next.js site:

- **Query-string search pages are a crawl sink.** Every entity page linked a search
  (`/case-search?q=<name>`); each named the bare page as canonical, so none could be
  indexed, and AI crawlers still fetched about 18,000 of them in 16 hours, each the
  heaviest render on the site. Canonical doesn't stop crawling; `Disallow: /case-search?`
  in robots.txt does, and keeps the bare page open (robots paths are prefixes).
- **Link pre-loads were 87% of browser requests**, not a scraper: Next pre-loads every
  link in view (`next-router-prefetch: 1`). On a host you run yourself, cap pre-loads'
  share of the app's in-flight slots in the proxy; a refused pre-load costs the reader
  nothing. And check a "suspicious" browser label against real page views before
  challenging it: the one picked that day was the current Chrome.

Detail: `~/.claude/reference/web-infra-and-seo.md`.

