#!/usr/bin/env python3
"""Local SEO + AI-search gate.

Checks the things Move 4 and Move 6 of the $100M-brand playbook actually require, and
that a page-level markup gate misses. See references/local-seo-and-ai-search.md.

Every detector here replaced an earlier one that produced FALSE POSITIVES on the fleet:
  - sticky bar  -> structural (tel: classes INTERSECT position:fixed/sticky classes),
                   never a class-name regex ('ctabar' has no hyphen)
  - meta desc   -> attributes matched independently, never in a fixed order
  - JSON-LD     -> a failed structured parse is REPORTED as failed, never printed degraded
  - robots      -> User-agent blocks parsed; disallow must be exactly '/', because
                   grep 'disallow: /' also matches 'Disallow: /thanks.html'

Usage:
    audit-local-seo.py <site-dir>
    audit-local-seo.py --fleet ~/money
Exit 1 on any HIGH finding.
"""
import os, re, sys, json, glob, argparse, collections

AI_BOTS = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "anthropic-ai",
           "Claude-Web", "PerplexityBot", "Perplexity-User", "Google-Extended", "CCBot",
           "Applebot-Extended", "Bytespider", "meta-externalagent", "Amazonbot"]

# LocalBusiness subtypes we ship. schema.org has ~200; these are the ones that appear
# in this fleet. NailSalon was reported as "no LocalBusiness-family type" and is one.
LOCAL_TYPES = {"ProfessionalService", "AutoRepair", "TireShop", "NailSalon", "HairSalon",
               "BeautySalon", "Plumber", "Electrician", "RoofingContractor", "HVACBusiness",
               "MovingCompany", "Locksmith", "HousePainter", "Restaurant", "Store",
               "AutomotiveBusiness", "LegalService", "MedicalBusiness", "Dentist"}

POS = re.compile(r"position\s*:\s*(fixed|sticky)", re.I)
H1 = re.compile(r"<h1\b", re.I)
TEL = re.compile(r'href=["\']tel:\+?1?[-.\s]?(\d{3})[-.\s)]*(\d{3})[-.\s]?(\d{4})')

# Town names as they appear in your page filenames ("junk-removal-<town>-tx.html"):
# set LOCAL_SEO_TOWNS="town-a,town-b". Without it, a page under service-area(s)/
# or one whose name ends in a state code ("-tx") counts as a city page.
_TOWNS = [x.strip() for x in os.environ.get("LOCAL_SEO_TOWNS", "").split(",") if x.strip()]
CITY_HINT = re.compile(
    "(" + "|".join(map(re.escape, _TOWNS)) + ")" if _TOWNS else
    r"(service-areas?/|-(?:al|ak|az|ar|ca|co|ct|de|fl|ga|hi|id|il|in|ia|ks|ky|la|md|ma|mi|mn|ms|mo"
    r"|mt|ne|nv|nh|nj|nm|ny|nc|nd|oh|ok|or|pa|ri|sc|sd|tn|tx|ut|vt|va|wa|wv|wi|wy)(?:\.html|/|$))", re.I)

BOILER = {"index.html", "404.html", "thanks.html", "thank-you.html", "privacy.html",
          "terms.html", "about.html", "contact.html", "reviews.html", "gallery.html",
          "faq.html", "sitemap.html", "estimate.html", "quote.html", "financing.html",
          "careers.html", "blog.html", "projects.html", "services.html"}


def attr(tag, name):
    """QUOTE-AWARE attribute read. A [^"\']* class truncates at the first APOSTROPHE, so
    content="Zones that won't start..." read as 14 chars and the page was reported as
    having no description. Our copy is contraction-heavy by house rule, so this misfired
    on our own writing style specifically."""
    m = re.search(r'%s\s*=\s*(["\'])(.*?)\1' % name, tag, re.I | re.S)
    return m.group(2) if m else None


def has_meta_description(src):
    """Attributes matched INDEPENDENTLY (order-dependent regex flagged 3 good pages)
    and QUOTE-AWARE (see attr)."""
    for tag in re.findall(r"<meta\b[^>]*>", src, re.I):
        if (attr(tag, "name") or "").lower() != "description":
            continue
        c = attr(tag, "content")
        if c and len(c.strip()) >= 20:
            return True
    return False


def sticky_call(html, css):
    """Structural: classes on elements containing a tel: link, intersected with classes
    carrying position:fixed|sticky. A class-NAME regex flagged 10 correct sites."""
    tel_classes = set()
    for m in re.finditer(r'class=["\']([^"\']+)["\']', html):
        if "tel:" in html[m.start():m.start() + 2500]:
            tel_classes.update(m.group(1).split())
    fixed = set()
    for blk in css.split("}"):                      # split, never a {..} regex: it backtracks
        if "{" not in blk:
            continue
        sel, body = blk.rsplit("{", 1)
        if POS.search(body):
            fixed.update(re.findall(r"\.([A-Za-z0-9_-]+)", sel))
    return sorted(tel_classes & fixed)


def ld_types(src):
    """Returns (types, parse_ok). A degraded regex result is never passed off as the truth."""
    types, ok = set(), True
    blocks = re.findall(r"<script[^>]+application/ld\+json[^>]*>(.*?)</script>", src, re.S | re.I)
    if not blocks:
        return types, True
    for blk in blocks:
        try:
            data = json.loads(blk.strip())
        except Exception:
            ok = False
            continue
        stack = [data]
        while stack:
            node = stack.pop()
            if isinstance(node, list):
                stack.extend(node)
            elif isinstance(node, dict):
                t = node.get("@type")
                if isinstance(t, str):
                    types.add(t)
                elif isinstance(t, list):
                    types.update(x for x in t if isinstance(x, str))
                stack.extend(v for v in node.values() if isinstance(v, (dict, list)))
    return types, ok


def blocked_agents(robots):
    """Parse User-agent blocks. Disallow must be EXACTLY '/', because a substring match
    on 'disallow: /' also hits 'Disallow: /thanks.html'."""
    out = []
    for blk in re.split(r"(?im)^user-agent:\s*", robots)[1:]:
        lines = blk.strip().split("\n")
        ua, body = lines[0].strip(), "\n".join(lines[1:])
        if re.search(r"(?im)^\s*disallow:\s*/\s*$", body):
            out.append(ua)
    return out


# Folders that hold no published pages, pruned at EVERY depth. The union of this
# script's old list and audit-seo.py's, so the two gates read the same pages.
SKIP_DIRS = {"assets", "dist", "research", "src", "node_modules", "build", "qa",
             ".git", ".netlify", "_tools", "tools", "generator", "screenshots", "shots",
             "tmp", "originals", "raw", "source"}
SKIP_NAMES = {"ogcard.html", "og.html", "card.html"}


def find_pages(base):
    """Every page at every folder depth. The old walk read root *.html plus
    */index.html, one level down, so a site on clean URLs with a second level
    (tree-care/palm-trimming/index.html) lost those pages: on lawn-study it read
    11 of 19 while printing a verdict for the whole site."""
    pages = []
    for d, dirs, files in os.walk(base):
        dirs[:] = sorted(x for x in dirs if x not in SKIP_DIRS and not x.startswith("."))
        pages += [os.path.join(d, f) for f in sorted(files)
                  if f.endswith(".html") and f not in SKIP_NAMES]
    return pages


def page_key(rel):
    """A page's name as a URL: about/index.html -> about.html, so the boilerplate
    list and the city-name hint work on clean-URL sites too (every one of their
    pages is literally named index.html)."""
    rel = rel.replace(os.sep, "/")
    if rel.endswith("/index.html"):
        return rel[: -len("/index.html")] + ".html"
    return rel


def pick_base(site_dir):
    """The folder that holds the site's home page: the built dist first, then a
    project that keeps its site in site/ (seafood-demo), then the folder
    itself. None when no candidate has an index.html."""
    for c in ("dist", os.path.join("site", "dist"), "site", "."):
        d = os.path.normpath(os.path.join(site_dir, c))
        if os.path.isfile(os.path.join(d, "index.html")):
            return d
    return None


def audit(site_dir, need_home=False):
    site = os.path.basename(os.path.abspath(site_dir.rstrip("/")))
    base = pick_base(site_dir)
    if base is None:
        if need_home:          # --fleet: a folder with no home page is not a site
            return None
        base = os.path.join(site_dir, "dist") if os.path.isdir(os.path.join(site_dir, "dist")) else site_dir
    pages = find_pages(base)
    if not pages:
        return None

    css = ""
    for c in glob.glob(os.path.join(base, "*.css")) + glob.glob(os.path.join(base, "assets", "*.css")):
        css += open(c, encoding="utf-8", errors="replace").read()

    hi, lo, notes = [], [], []
    phones = collections.Counter()
    city_pages, svc_pages = [], []

    for p in pages:
        name = page_key(os.path.relpath(p, base))
        src = open(p, encoding="utf-8", errors="replace").read()
        n = len(H1.findall(src))
        if n != 1:
            hi.append(f"{name}: {n} H1 tags (want exactly 1)")
        if not has_meta_description(src):
            hi.append(f"{name}: no usable meta description")
        for a, b, c in TEL.findall(src):
            phones[a + b + c] += 1
        if CITY_HINT.search(name):
            city_pages.append(name)
        elif os.path.basename(name) not in BOILER:
            svc_pages.append(name)

    idx = os.path.join(base, "index.html")
    if os.path.exists(idx):
        html = open(idx, encoding="utf-8", errors="replace").read()
        if not sticky_call(html, css + html):
            hi.append("no fixed/sticky element containing a tel: link (mobile call bar)")
        types, ok = ld_types(html)
        if not ok:
            hi.append("JSON-LD present but failed to parse (invalid JSON)")
        elif not types:
            hi.append("homepage has no JSON-LD structured data")
        elif not (types & LOCAL_TYPES) and not any("Business" in t for t in types):
            lo.append(f"no LocalBusiness-family @type (found: {', '.join(sorted(types)) or 'none'})")
        if types and "FAQPage" not in types:
            notes.append("no FAQPage schema (helps AI search, not required)")

    rb = os.path.join(base, "robots.txt")
    if not os.path.exists(rb):
        hi.append("no robots.txt")
    else:
        blocked = blocked_agents(open(rb, encoding="utf-8", errors="replace").read())
        ai = [b for b in blocked if b == "*" or any(b.lower() == x.lower() for x in AI_BOTS)]
        if ai:
            hi.append(f"robots.txt BLOCKS AI/all crawlers: {', '.join(ai)}")

    if not os.path.exists(os.path.join(base, "sitemap.xml")):
        lo.append("no sitemap.xml")
    if len(phones) > 1:
        lo.append("%d distinct phone numbers on the site: %s -- NAP wants ONE matching the GBP"
                  % (len(phones), ", ".join(sorted(phones))))
    if len(pages) > 4 and not city_pages:
        lo.append("multipage build with no per-city location pages")

    return dict(site=site, pages=len(pages), city=len(city_pages), svc=len(svc_pages),
                base=os.path.relpath(base, site_dir),
                high=hi, low=lo, notes=notes)


def report(r, verbose=True):
    print(f"\n{r['site']}  ({r['pages']} pages read from {r['base']}, "
          f"{r['city']} city, {r['svc']} service)")
    for m in r["high"]:
        print(f"  HIGH  {m}")
    for m in r["low"]:
        print(f"  LOW   {m}")
    if verbose:
        for m in r["notes"]:
            print(f"  note  {m}")
    if not (r["high"] or r["low"]):
        print("  clean")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("target")
    ap.add_argument("--fleet", action="store_true")
    a = ap.parse_args()

    if a.fleet:
        root = os.path.expanduser(a.target)
        results, not_sites = [], []
        for s in sorted(os.listdir(root)):
            d = os.path.join(root, s)
            if not os.path.isdir(d) or s.startswith((".", "_")):
                continue
            r = audit(d, need_home=True)
            if r:
                results.append(r)
            else:
                not_sites.append(s)
        # counts BEFORE the verdict: a gate that cannot see its subject reads like a pass
        print(f"audited {len(results)} sites under {root}; "
              f"{len(not_sites)} folder(s) with no index.html in dist/, site/dist/, site/ or "
              f"the root were skipped: {', '.join(not_sites) or 'none'}")
        for r in results:
            report(r, verbose=False)
        nh = sum(1 for r in results if r["high"])
        print(f"\n{nh} site(s) with HIGH findings, "
              f"{sum(1 for r in results if r['low'] and not r['high'])} with LOW only")
        sys.exit(1 if nh else 0)

    r = audit(os.path.expanduser(a.target))
    if not r:
        print("no HTML found -- wrong directory?")
        sys.exit(2)
    report(r)
    sys.exit(1 if r["high"] else 0)


if __name__ == "__main__":
    main()
