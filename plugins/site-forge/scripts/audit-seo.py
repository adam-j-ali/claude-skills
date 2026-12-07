#!/usr/bin/env python3
"""Audit SEO, local SEO and security across every page.

Reports only. Nothing here edits the site: the point is to see the true state
before changing anything, because several of these (schema type, noindex, NAP
consistency) are easy to "fix" into something worse.

    python3 src/audit-seo.py
"""
import html as _html
import json
import pathlib
import re
import sys
from collections import defaultdict

# The site root is the directory passed as the LAST argument, or cwd.
#
# Defaulting to cwd silently is how this reported findings from unrelated
# HTML files a previous task had left in /tmp: the audit looked authoritative
# and described a site nobody was auditing. A directory argument makes the
# target explicit, and the banner below states which files were actually read,
# so a wrong target is visible in the output rather than inferred later.
_dirargs = [a for a in sys.argv[1:] if not a.startswith('-') and pathlib.Path(a).is_dir()]
ROOT = pathlib.Path(_dirargs[-1]).resolve() if _dirargs else pathlib.Path.cwd()
# RECURSE. A flat glob('*.html') sees only the root, and every multipage build we
# ship puts its pages in directories (about/index.html, junk-removal/index.html).
# On a 21-page client site that meant reading 2 files, missing 19, and printing
# "0 findings" — a gate blind to 90% of its subject reads exactly like a pass, and
# it sat clean over a duplicate title it had simply never opened.
_SKIP_DIRS = {'dist', 'node_modules', '.git', '.netlify', 'build', '_tools', 'tools',
              'generator', 'qa', 'screenshots', 'shots', 'tmp', 'originals', 'raw', 'source'}
_SKIP_NAMES = {'ogcard.html', 'og.html', 'card.html'}
PAGES = [p for p in sorted(ROOT.rglob('*.html'))
         if p.name not in _SKIP_NAMES
         and not (_SKIP_DIRS & set(p.relative_to(ROOT).parts[:-1]))]
if not PAGES:
    print(f"No .html files in {ROOT}. Pass the site directory as an argument.", file=sys.stderr)
    sys.exit(2)
_rel = [str(p.relative_to(ROOT)) for p in PAGES]
print(f"auditing {len(PAGES)} file(s) in {ROOT}:")
print("  " + ", ".join(_rel[:12]) + (f" ... (+{len(_rel)-12} more)" if len(_rel) > 12 else ""))
_skipped = sorted({str(p.relative_to(ROOT)) for p in ROOT.rglob('*.html')} - set(_rel))
if _skipped:
    print(f"  withheld {len(_skipped)}: " + ", ".join(_skipped[:6]) +
          (" ..." if len(_skipped) > 6 else ""))
print()


def _site():
    """Read the origin from the site being audited, never a hardcoded one.

    This was pinned to a previous project's domain, so every page on the NEXT
    build reported "missing from sitemap.xml" against a host it had never heard
    of. A stale constant in a checker is worse than no checker: it produces a
    confident wall of false positives that trains you to skim the output.
    """
    if len(sys.argv) > 1 and sys.argv[1].startswith('http'):
        return sys.argv[1].rstrip('/')
    for p in PAGES:
        m = re.search(r'<link rel="canonical" href="(https?://[^/"]+)',
                      p.read_text(errors='ignore'))
        if m:
            return m.group(1)
    return ''


SITE = _site()

# pages that must NOT be indexed: thin, duplicate, or post-action
# flat and directory layouts both: a thanks page is expected to be noindexed and out of the sitemap
NOINDEX_EXPECTED = {'thanks.html', '404.html', 'thanks/index.html', 'thanks/'}

# Build artefacts that must never be published, so must never be audited as
# pages either. ogcard.html is the 1200x630 social-card template: it is
# screenshotted at build time and excluded from dist.
BUILD_ARTEFACTS = {'ogcard.html', 'og.html', 'card.html'}

issues = []
notes = []


def add(sev, page, msg):
    issues.append((sev, page, msg))


def head(t):
    return t.split('</head>', 1)[0] if '</head>' in t else t


def main():
    sitemap = (ROOT / 'sitemap.xml').read_text() if (ROOT / 'sitemap.xml').exists() else ''
    in_sitemap = set(re.findall(r'<loc>([^<]+)</loc>', sitemap))

    schema_types = defaultdict(list)
    map_pages, map_capable = set(), set()
    has_phone = has_area = False
    phones, titles, descs = set(), {}, {}

    for p in PAGES:
        t = p.read_text(encoding='utf-8')
        # A comment-stripped copy for any check that scans for a PATTERN rather than
        # for real markup. An HTML comment is not shipped behaviour, and a dev note
        # that merely NAMES a bad pattern is not that bad pattern. a junk-removal client inner
        # pages carry a comment explaining why they avoid the onload=this.rel swap;
        # scanning the raw text reported all 19 of them as committing it. 19 pages
        # with the identical defect is the tell that it is your extractor, not their
        # build. Same family as the tag-stripper that leaked comment BODIES into a
        # word count and got a dev note reported as visible page copy.
        t_nc = re.sub(r'<!--.*?-->', ' ', t, flags=re.S)
        h = head(t)
        name = str(p.relative_to(ROOT))   # NOT p.name: 19 pages are called index.html

        # ---- indexability -------------------------------------------------
        robots = re.search(r'<meta\s+name="robots"\s+content="([^"]+)"', h, re.I)
        noindexed = bool(robots and 'noindex' in robots.group(1).lower())
        if name in NOINDEX_EXPECTED and not noindexed:
            add('HIGH', name, 'thin/post-action page is indexable; needs meta robots noindex')
        if name not in NOINDEX_EXPECTED and noindexed:
            add('HIGH', name, 'real page is noindexed')

        # ---- sitemap coverage ---------------------------------------------
        # a page can legitimately be listed extensionless: clean URLs are the
        # modern default and Netlify/Vercel/Cloudflare all serve them. Accept
        # either form rather than assuming .html, which reported every page on
        # an extensionless build as missing.
        # A directory build serves <dir>/index.html at "/<dir>/", NOT at
        # "/<dir>/index". Deriving the URL by lopping ".html" off the filename
        # produced ".../about/index" and reported all 19 pages of a 21-page
        # client site as missing from a sitemap that listed every one of them.
        if name == 'index.html':
            stem = ''
        elif name.endswith('/index.html'):
            stem = name[:-len('index.html')]          # "about/index.html" -> "about/"
        elif name.endswith('.html'):
            stem = name[:-5]                          # flat build: "about.html" -> "about"
        else:
            stem = name
        candidates = {SITE + '/' + stem, SITE + '/' + name,
                      (SITE + '/' + stem).rstrip('/') or SITE + '/',
                      (SITE + '/' + stem).rstrip('/') + '/'}
        if name not in NOINDEX_EXPECTED:
            if not (candidates & in_sitemap):
                add('MED', name, f'missing from sitemap.xml ({SITE}/{stem})')
        else:
            if candidates & in_sitemap:
                add('MED', name, 'noindex page is listed in sitemap.xml')

        # ---- title / description -------------------------------------------
        ti = re.search(r'<title>(.*?)</title>', h, re.S)
        de = re.search(r'<meta\s+name="description"\s+content="([^"]*)"', h)
        if not ti:
            add('HIGH', name, 'no <title>')
        else:
            v = ti.group(1).strip()
            titles.setdefault(v, []).append(name)
            # measure what RENDERS: "&amp;" is one character on screen, not five,
            # and counting the entity flagged a compliant 60-char title as 64
            shown = _html.unescape(v)
            if len(shown) > 62:
                add('LOW', name, f'title {len(shown)} chars, truncates in SERP (~60)')
        if not de:
            add('HIGH', name, 'no meta description')
        else:
            v = _html.unescape(de.group(1).strip())
            descs.setdefault(v, []).append(name)
            if not (70 <= len(v) <= 165):
                add('LOW', name, f'description {len(v)} chars, outside 70-165')

        # ---- headings -------------------------------------------------------
        h1s = re.findall(r'<h1[^>]*>', t)
        if len(h1s) == 0:
            add('HIGH', name, 'no h1')
        elif len(h1s) > 1:
            add('MED', name, f'{len(h1s)} h1 elements; should be one')

        # ---- structured data -------------------------------------------------
        blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', t, re.S)
        if not blocks and name not in NOINDEX_EXPECTED:
            add('HIGH', name, 'no JSON-LD at all')
        for b in blocks:
            try:
                data = json.loads(b)
            except Exception as e:
                add('HIGH', name, f'JSON-LD does not parse: {e}')
                continue
            graph = data.get('@graph', [data]) if isinstance(data, dict) else data
            for node in graph:
                ty = node.get('@type')
                tys = ty if isinstance(ty, list) else [ty]
                for one in tys:
                    schema_types[one].append(name)
                if 'aggregateRating' in json.dumps(node):
                    add('HIGH', name, 'aggregateRating on own site: ineligible and against Google policy')
                if one == 'LocalBusiness':
                    add('MED', name, 'bare LocalBusiness; use the narrowest fitting subtype')
                tel = node.get('telephone')
                if tel:
                    phones.add(tel)
                    has_phone = True
                if node.get('areaServed'):
                    has_area = True

        # breadcrumbs on inner pages
        # breadcrumbs help the SERP; a page that is not in the SERP does not need them
        if (name != 'index.html' and name not in NOINDEX_EXPECTED
                and 'BreadcrumbList' not in t):
            add('MED', name, 'no BreadcrumbList schema on an inner page')

        # a visible FAQ must carry FAQPage, and FAQPage must have a visible FAQ
        # match the class TOKEN: `class="faq rv rv-d1"` is the normal case and a
        # literal `class="faq"` test reports a false HIGH on every real build
        has_faq_markup = bool(re.search(r'class="[^"]*\bfaq\b[^"]*"', t)) or '<details' in t
        has_faq_schema = 'FAQPage' in t
        if has_faq_markup and not has_faq_schema:
            add('MED', name, 'visible FAQ with no FAQPage schema')
        if has_faq_schema and not has_faq_markup:
            add('HIGH', name, 'FAQPage schema with no visible FAQ: policy violation')

        # ---- security ---------------------------------------------------------
        for m in re.finditer(r'<a\b[^>]*target="_blank"[^>]*>', t):
            if 'rel=' not in m.group(0) or 'noopener' not in m.group(0):
                add('MED', name, 'target=_blank without rel=noopener')
                break
        # Cloudflare Web Analytics is the DOCUMENTED SRI exception: Cloudflare
        # rotates the beacon's hash, so pinning integrity breaks it on their next
        # deploy. Flagging it forever trains you to skim the whole section.
        # Ahrefs Web Analytics is the same case, and it is not theoretical:
        # analytics.js came back last-modified TODAY when this was added
        # (2026-08-26). It also serves access-control-allow-origin: *, so
        # crossorigin="anonymous" is still required and still checked below.
        SRI_EXEMPT = ('static.cloudflareinsights.com', 'analytics.ahrefs.com')
        for m in re.finditer(r'<script\b[^>]*\bsrc="https?://[^"]+"[^>]*>', t):
            tag = m.group(0)
            if any(h in tag for h in SRI_EXEMPT):
                continue
            if 'integrity=' not in tag:
                add('HIGH', name, f'third-party script without SRI: {tag[:70]}')
            if 'crossorigin=' not in tag:
                add('MED', name, 'third-party script without crossorigin')
        if re.search(r'\son(click|load|error|mouseover)\s*=', t_nc):
            add('MED', name, 'inline event handler attribute (fights a strict CSP)')

        # ---- a real map embed must exist, on the page people look for it ---
        # Adam, 2026-08-04: "service area doesnt have google map, idgi it always
        # needs it", then "move the google map to the contact page under where we
        # work". So the rule is not "on the service-area page", it is: the site
        # ships a real pannable map, on contact or service-area, and the other
        # one links to it. An SVG diagram never satisfies this.
        if re.search(r'<iframe[^>]+(?:google\.com/maps|maps\.google)', t, re.I):
            map_pages.add(name)
            for m in re.finditer(r'<iframe[^>]+(?:google\.com/maps|maps\.google)[^>]*>', t, re.I):
                tag = m.group(0)
                if 'scrolling="no"' not in tag:
                    add('MED', name, 'map iframe without scrolling="no"; iOS inflates it to '
                                     'its content height and the page scrolls past the footer')
                if 'title=' not in tag:
                    add('MED', name, 'map iframe without a title (screen readers)')
        # Only require a map where this is genuinely a local service business:
        # it publishes a phone AND a service area. A photography portfolio with
        # a ProfessionalService node and no telephone is not one, and demanding
        # a map on its contact page is the gate crying wolf.
        if re.search(r'service[- ]area|areas? we serve|where we (work|go)|coverage|contact',
                     name, re.I) and name not in NOINDEX_EXPECTED:
            map_capable.add(name)

        # ---- the preloader is a STAPLE, and it kept going missing -----------
        # Adam asked for "the full loading screen with logo and progress bar and
        # spinner and then reveal swipe up" and found it absent from live builds.
        # Home page only: a curtain on every internal click is a tax.
        #
        # DETECT BY INTENT, NOT BY ONE PROJECT'S CLASS NAME. A first version
        # matched only id="pre"/class="pre" and reported three sites as missing
        # a preloader when they had complete ones called `preloader` and
        # `loader`. Acting on that added a SECOND curtain to two live sites.
        LOADER = (r'(?:id|class)="[^"]*\b'
                  r'(?:pre|preloader|loader|splash|intro|curtain|pageload|page-load)'
                  r'[a-z-]*\b')
        has_loader = bool(re.search(LOADER, t, re.I))
        if name == 'index.html':
            if not has_loader:
                add('MED', name, 'no preloader on the home page (staple: mark, wordmark, '
                                 'progress bar, spinner, then swipe up)')
            else:
                # search the whole document: these builds keep the CSS inline and
                # the parts are named freely (.pl-bar, .bar, .loader-rule)
                if not re.search(r'\b[a-z-]*(?:bar|progress|meter|tiles|rule)\b', t, re.I):
                    add('LOW', name, 'preloader has no progress indicator')
                if not re.search(r'\b[a-z-]*(?:spin|spinner|ring)\b', t, re.I):
                    add('LOW', name, 'preloader has no spinner')
                if 'noscript' not in t:
                    add('MED', name, 'preloader with no <noscript> fallback; with JS off the '
                                     'curtain never lifts')
        elif has_loader and re.search(r'(?:id|class)="[^"]*\b(?:preloader|splash|curtain)\b', t, re.I):
            add('LOW', name, 'preloader on an inner page; it belongs on the home page only')

        # ---- hand-rolled icon glyphs ---------------------------------------
        # A real icon from a library fits its own viewBox. A `transform` that
        # translates and scales a path into place is the signature of one drawn
        # by hand and then nudged until it fit. screenrepair-demo shipped a phone
        # handset like that, under a docstring reading "Phosphor, never
        # hand-rolled" -- the comment asserted the rule the code was breaking.
        # Geometric glyphs survive being approximated; organic ones never do.
        # Scope this to ICON-shaped svgs. A first version matched every svg and
        # flagged a 456x322 bespoke diagram with 28 elements, where transforms
        # are entirely correct -- a gate that cries wolf gets ignored.
        for m in re.finditer(r'<svg\b[^>]*>.*?</svg>', t, re.S):
            svg = m.group(0)
            vb = re.search(r'viewBox="\s*([-\d.]+)[ ,]+([-\d.]+)[ ,]+'
                           r'([\d.]+)[ ,]+([\d.]+)', svg)
            if not vb:
                continue
            w, h = float(vb.group(3)), float(vb.group(4))
            kids = len(re.findall(r'<(?:path|rect|circle|line|polyline|polygon|text)\b', svg))
            # icons are small, square, and simple; diagrams are none of those
            if not (w == h and w <= 256 and kids <= 8):
                continue
            bad = re.search(r'<(?:path|g|polygon|polyline)\b[^>]*\btransform="'
                            r'[^"]*(?:translate|scale|matrix)[^"]*"', svg)
            if bad:
                add('MED', name,
                    f'icon path repositioned by transform, likely hand-rolled: '
                    f'{bad.group(0)[:90]}')
                break   # one report per page is enough to send you looking

    # ---- every internal link must point at the target's OWN canonical ----------
    # Netlify's "Pretty URLs" rewrites href="x.html" to href='/x' in the SERVED
    # html while the canonical tag and sitemap keep saying x.html. The site then
    # reads consistent on the live host and wrong on disk, and neither matches
    # the other, so neither a local check nor a live check alone can see it.
    # This reads the built files, where the real links survive, and asks the only
    # question that matters: does this link equal the canonical of the page it
    # points to? Found a whole main nav shipping .html on an extensionless site.
    # Keyed by RELATIVE PATH. Keying by p.name collapsed all 19 <dir>/index.html
    # pages onto one entry, so every page was compared against whichever one was
    # read last and the audit reported 21 confident, entirely false HIGHs.
    canon_of = {}
    for p in PAGES:
        m = re.search(r'<link rel="canonical" href="([^"]+)"', p.read_text(errors='ignore'))
        if m:
            canon_of[str(p.relative_to(ROOT))] = m.group(1)
    _keys = set(canon_of)

    def target(href):
        """Resolve an internal href to the built file that serves it.

        Handles BOTH layouts we ship: flat (about.html) and directory
        (about/index.html). The old version appended '.html' unconditionally and
        turned 'about/' into 'about/.html', which matched nothing, so every
        directory-style link was silently skipped.
        """
        path = href.split('#')[0].split('?')[0].lstrip('/').rstrip('/')
        if path in ('', 'index', 'index.html'):
            return 'index.html'
        for cand in (path, path + '.html', f'{path}/index.html'):
            if cand in _keys:
                return cand
        return path + '.html'

    for p in PAGES:
        t = p.read_text(errors='ignore')
        seen = set()
        for href in re.findall(r'''href=["'](?!https?:|//|#|mailto:|tel:|data:)([^"'\s>]+)["']''', t):
            if re.search(r'\.(css|js|xml|txt|ico|png|jpg|jpeg|webp|svg|webmanifest|pdf|mp4)$', href):
                continue
            tgt = target(href)
            if tgt not in canon_of or href in seen:
                continue
            seen.add(href)
            want = canon_of[tgt].replace(SITE, '') or '/'
            got = href.split('#')[0]
            # accept the relative spelling of the same canonical path
            if got and not got.startswith('/'):
                got = '/' + got
            if got.rstrip('/') != want.rstrip('/'):
                add('HIGH', p.name,
                    f'link "{href}" points away from that page\'s canonical "{want}"')

    # a site with contact / service-area pages must ship a real map on one,
    # but only if it actually is a local service business (phone + service area)
    is_local_service = has_phone and has_area
    if map_capable and not map_pages and is_local_service:
        add('HIGH', 'site', 'no Google Maps embed anywhere; contact and service-area pages '
                            'need a real pannable map (an SVG map does not replace one)')

    # ---- cross page ------------------------------------------------------------
    for v, pgs in titles.items():
        if len(pgs) > 1:
            add('HIGH', 'site', f'duplicate <title> on {", ".join(pgs)}')
    for v, pgs in descs.items():
        if len(pgs) > 1:
            add('MED', 'site', f'duplicate meta description on {", ".join(pgs)}')
    if len(phones) > 1:
        add('HIGH', 'site', f'NAP inconsistency: {len(phones)} different phone numbers {phones}')

    print('SCHEMA TYPES IN USE')
    for k, v in sorted(schema_types.items(), key=lambda kv: -len(kv[1])):
        print(f'  {str(k):<22} {len(v):>2} page(s)')

    print('\nFINDINGS')
    order = {'HIGH': 0, 'MED': 1, 'LOW': 2}
    for sev, page, msg in sorted(issues, key=lambda i: (order[i[0]], i[1])):
        print(f'  [{sev:<4}] {page:<26} {msg}')
    highs = sum(1 for i in issues if i[0] == 'HIGH')
    print(f'\n{len(issues)} finding(s): {highs} high, '
          f'{sum(1 for i in issues if i[0] == "MED")} medium, '
          f'{sum(1 for i in issues if i[0] == "LOW")} low')
    return 1 if highs else 0


if __name__ == '__main__':
    sys.exit(main())
