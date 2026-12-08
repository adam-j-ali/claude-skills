# Fact Verification — truth discipline before building or pitching

A demo for a real business carries claims (license, ratings, awards, years,
affiliations). Adam's standard is objective truth, not optimism: every claim is
**verified** or explicitly **labeled aspirational** — never asserted as fact when
it isn't. Getting this wrong embarrasses the prospect (and you) the moment it's
public.

## Contents
- [What to verify + where](#sources)
- [The entity-disambiguation trap](#trap)
- [Verified vs aspirational](#verified-vs-aspirational)
- [The demo disclaimer](#the-demo-disclaimer)
- [Recon sources: what lies, what's broken, what's underused](#recon)

<a id="sources"></a>
## What to verify + where (state/trade-agnostic)
- **Trade / contractor license** — the state licensing board. (ST: the state licensing board at
  `example-business.com` — we found a *delinquent/expired* license that looked
  active on aggregators.) Other states: search "<state> contractor license
  lookup". Confirm: active, not expired, and the name/address match this
  business.
- **Business entity** — the secretary-of-state registry (ST: the state corporate registry). Confirm
  the LLC/Inc is **active** (we found an *inactive* one) and the owner matches.
- **BBB** — accreditation, rating, complaints (`bbb.org`).
- **Manufacturer "find a pro" locators** — for certifications (GAF Master Elite
  for roofing, Trane Comfort Specialist for HVAC, etc.). If a cert is claimed,
  confirm the business is actually listed. We found a Master Elite claim that was
  **not** in GAF's locator.
- **Review platforms** — Google, Yelp, BuildZoom, Angi. Get the *real* rating;
  don't round a 3.0 up to 5★ and call it fact.

<a id="trap"></a>
## The entity-disambiguation trap (this bites)
Common business names repeat across cities and owners. We hit it hard: a
*different* "a roofing client LLC" in another city, owned by a different person,
plus a **wrong license number** on a third-party aggregator. Before trusting any
record, confirm it's THIS business — match on **owner name + address + phone**,
not just the business name. When two records conflict, stop and resolve identity
before building anything.

<a id="labeling"></a>
## Verified vs aspirational
Tag every claim:
- **Verified** — confirmed at the authoritative source. Safe to state.
- **Aspirational** — plausible/claimed but unconfirmed (or confirmed false). On a
  *demo* it can be shown as "what the site could say," but it must not read as
  established fact, and the user confirms it before the site goes public. Surface
  these to the user explicitly.

Never manufacture confidence — if the rating is 4.3, the site says 4.3 (or the
user upgrades it knowingly), not 5.0.

<a id="disclaimer"></a>
## The demo disclaimer
Any demo built before the business has confirmed it carries a quiet, honest
footer line:
> Independent demonstration site — not officially affiliated with or endorsed by
> [Business].

This keeps the spec-build truthful and protects everyone until the owner adopts
it. `site-forge` applies this on prospector-driven demos by default.

---

## Aggregators are STALE. Go to the live source for anything you will publish.

the truck client, 2026-07-31. Birdeye reported **4.9 from 34 reviews** with a full
business profile and hours. Google, live, said **4.8 from 51** and different
opening hours (10am, not 9am). Birdeye was 17 reviews behind and wrong on the
hours, and it presents with total confidence.

**Publish the number from the platform that owns it**, and say which platform in
the copy ("4.8 from 51 Google reviews"). Aggregators are useful for two things
only: finding that a business exists, and finding review TEXT that is no longer
easy to reach. Never for the rating, the count, the hours or the address.

Same class: the FB page's "Not yet rated (4 Reviews)" is not a contradiction of
Google's 51. Facebook and Google count separately and a shop can be strong on one
and near-empty on the other.

## Pulling the owner's own photos off Facebook at full resolution

Home: `social-harvest.md` §1 (the `document.hidden` override that makes the photos tab
render past ~10) and §2 (`read_network_requests`, strip `&ctp=` only, verify with PIL, drop
anything under the layout's width). The logged-out tab alone gives ~10 thumbnails at 206px,
useless for a build.

## The primary-source rule (standing default, Adam 2026-08-13)

Primary records beat aggregator copy, and this generalises past facts to **every** asset:
logo from the brand's own file, colour by sampling their artwork, voice from their own flyer
and posts and owner replies, ratings read live from the platform and dated, entity data from
the state corporate registry / the state licensing board / WHOIS / the county.

Anything reproduced from memory is plausible rather than correct, and plausible is what
ships. **Fetch it, then look at it**, and if the primary source is genuinely unavailable say
so and label the claim rather than substituting something that looks right.

<a id="recon"></a>
## Recon sources (moved from site-forge's layered-visuals.md, Oct 13 2026)

**RECON SOURCES: WHAT LIES, WHAT IS BROKEN, AND WHAT IS UNDERUSED (2026-08-12).**
- **A jina-proxied search engine geolocates to the PROXY.** `r.jina.ai` over a Bing query for lawn care in a nearby town, my state returned **Fort Wayne, Indiana** companies, confidently and with no error. Never take local-intent search results through jina. Use the real browser for anything geographic.
- **the state corporate registry's fictitious-name search is server-side broken** (every path returns "Sorry, an error occurred"). **Bizapedia mirrors the same ST DOS record** and is the working route to a DBA registration; it also **clears its own Cloudflare check on page load**, so there is no CAPTCHA for anyone to solve. That mirror is what produced the landscaping client's Assumed Name file number.
- **the state corporate registry's "Search By Street Address" is the underused tool.** When a trade publishes an address but no owner name, the address search names the entity, and the entity names the person. It solved an ownership question that entity-name search could not.
- **A directory's "reviews" may not be reviews.** Nextdoor's "What neighbors say" is other neighbours naming the business **in reply to requests for help**, not a rating system. Reporting it as review count would be wrong. Separately, "Be the first to Fave" and an empty Posts tab are real, quotable signals that a channel is untouched.
- **Confirm an owner's name from something they wrote themselves.** Ten customers naming "Danny" was strong; the proof was **the owner replying to a review from a personal account in his own name**.
