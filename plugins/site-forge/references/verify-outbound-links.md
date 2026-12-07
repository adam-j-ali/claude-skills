# Verifying outbound review / profile links

**A status code proves nothing here, and neither does the URL looking right.**

- Google Maps returns **200 for every URL**, including ones that render a blank map
  with no business on it. `/maps/place/<name>/@lat,lng,17z` **silently drops the
  business**: without a `data=` payload the name in the path is decoration.
- Yelp, BBB, Angi and HomeAdvisor return **403** to curl behind Cloudflare/DataDome
  while working perfectly in a browser, so a status check fails good links and
  passes broken ones in the same sweep.
- Facebook and Nextdoor both 301 display URLs to canonical ones. Ship the canonical
  form so the user does not eat a redirect.

**The only check that counts: open it in a real browser and assert the BUSINESS NAME
is on the page.**

## The canonical forms

| Target | Form | Notes |
|---|---|---|
| Google listing | `google.com/maps?cid=<decimal CID>` | CID is `int()` of the second hex in the `ftid`/`lrd` pair |
| Google reviews tab | Google's own canonical from `location.href`, plus `!9m1!1b1` | never hand-build the payload |
| **Google write-a-review** | `google.com/maps/place//data=!4m3!3m2!1s<hexA>:<hexB>!12e1` | `!12e1` is the write intent; hex pair from Google's own URL |
| Facebook page | `facebook.com/profile.php?id=<page id>` | the `/p/<slug-id>/` form is a display URL |
| Facebook reviews | same, plus `&sk=reviews` | deep link to the tab you promised |
| Nextdoor page | `nextdoor.com/page/<slug>` | `/pages/<slug>/` 301s to it |

## Rule

**A "leave a review" link goes to the actual review composer, not the general
listing.** The listing is an acceptable FALLBACK when a deep link cannot be built,
and only then. Verify by opening it and confirming the composer appears, not by
checking the URL parses.
