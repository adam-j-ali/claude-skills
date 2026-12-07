# Domains & email: putting a client on their own domain

Everything below is verified from the registrars' and providers' OWN pages, on
**2026-08-19**, during the first real run (`junkremoval-demo.example` for
the junk-removal client). Start to finish took about 25 minutes.

`deploy.md` covers getting a build onto Netlify. This file covers the layer above it:
buying the name, pointing DNS, getting HTTPS, and giving the client an address on their
own domain. **Read this before buying anything or touching a DNS panel.**

---

## 1. Which registrar

| | .com yr 1 | renewal | WHOIS privacy | free email forwarding |
|---|---|---|---|---|
| **Porkbun** ← default | **$11.08** | **$11.08 flat** | free | **yes, 20 addresses** |
| Spaceship | $8.88 | $9.98 | free | none found on their own pages |
| Cloudflare | ~$10 at cost | ~$10 | free | see the lock-in below |
| Squarespace | $14 | $20 | free | yes, 100 addresses |
| GoDaddy | cheap | steep | historically upsold | — |

**Default to Porkbun**, and the deciding feature is NOT price:

1. **Free forwarding, 20 addresses.** `info@theirdomain` -> their existing inbox costs
   nothing and needs **no decision from the client**, so the address exists on day one
   and the mailbox question can wait. Spaceship is $2.20/yr cheaper and has no free tier
   at all, which costs more the moment you want an address.
2. **Subaccounts** are the fleet handover structure. See §6.
3. **Flat pricing.** No first-year promo, no renewal cliff. The renewal price is the
   number that matters and most registrars hide it.

**Cloudflare Registrar is disqualified for client work**, from their own docs:
> "All domains acquired via Cloudflare Registrar use Cloudflare nameservers... You will
> not be able to change to another DNS provider's nameservers while using Cloudflare
> Registrar."

**Register on the persona account** (`<persona>` / `<owner>@gmail.com`). The
registrant contact is a real legal identity and must be accurate (falsifying it can get
the domain suspended) — WHOIS privacy is what keeps it off the public record.
**Verify the privacy actually works rather than assuming**, by querying:
```bash
w=$(whois <domain>)
for s in "<real name>" "<street>" "<city>" "<phone>" "<persona gmail>"; do
  echo "$s: $(echo "$w" | grep -ci "$s")"     # every one must be 0
done
```

**Decline the upsells at checkout**: hosting, website builder, and the "Brand Starter
Pack" style .com+.net bundle. A defensive second TLD is only worth it when someone is
actually circling the name.

---

## 2. Keep DNS AT THE REGISTRAR, not at Netlify

Not for routing. Two reasons that actually matter:

1. **Domain + DNS + email in one account is ONE handover.** Nameservers pointed at
   Netlify means a handover is three migrations.
2. **It decouples the client's email from their website host.** If DNS lives at Netlify
   and that site comes down, or the account lapses, **their email dies with their
   website.** That is the real argument. Routing is a rounding error.

---

## 3. The apex problem, and why ALIAS makes it disappear

**Build it up if explaining to a non-engineer:** DNS is the phone book. The **apex** is
the bare name (`example.com`); anything with a prefix (`www.`, `mail.`) is a
**subdomain**. An **A record** points a name at one fixed IP. A **CNAME** points a name
at another *name*, which is better for a CDN because it can hand each visitor the
nearest edge.

**The spec forbids a CNAME at the apex**, because the apex must also carry MX and TXT
records and a CNAME cannot coexist with other records on the same name. So the apex needs
either a fixed **A record** (works, loses nearest-edge routing) or an
**ALIAS / ANAME / flattened CNAME**, a provider-specific record that behaves like a CNAME
and is legal at the apex.

That is the whole reason Netlify's docs say *"we recommend using a subdomain for your
primary domain when using external DNS."* **That advice is moot when the registrar
supports ALIAS — and Porkbun does.** So use the bare domain as primary:

| Type | Host | Value |
|---|---|---|
| **ALIAS** | *(blank = root)* | `apex-loadbalancer.netlify.com` |
| **CNAME** | `www` | `<site>.netlify.app` |

**Delete Porkbun's default wildcard `*` CNAME** (it points at their parking page, so every
stray subdomain serves it). Their other defaults — the fwd1/fwd2 MX records and the
porkbun SPF — are the email-forwarding plumbing; leave them.

**Verify by resolution, not by the UI.** The apex must return the SAME ips that
`apex-loadbalancer.netlify.com` returns:
```bash
dig +short <domain> A @1.1.1.1                       # 75.2.60.5 + 99.83.231.61
dig +short apex-loadbalancer.netlify.com A @1.1.1.1  # must match
dig +short www.<domain> CNAME @1.1.1.1
```

Netlify side, one call for both:
```bash
netlify api updateSite --data '{"site_id":"<id>","body":{
  "custom_domain":"<domain>","domain_aliases":["www.<domain>"]}}'
netlify api provisionSiteTLSCertificate --data '{"site_id":"<id>"}'
```
Porkbun's DNS runs on Cloudflare, so propagation was **seconds**; the Let's Encrypt cert
took about **two minutes**. Netlify's own docs still say to allow up to 24 hours.

---

## 4. ORDER OF OPERATIONS — this is the one that bites

> **Buy → add the custom domain in Netlify → write the DNS records → WAIT until HTTPS
> actually serves → and only THEN flip the `SITE`/`HOST` constant and rebuild.**

Flipping the host constant first points every canonical, every `og:image`, the sitemap and
`robots.txt` at a host that does not resolve yet — **and every SEO gate still passes,
because they check self-consistency, not resolution.** Same defect as the site whose
`SITE` named a domain that had never existed.

Verify HTTPS before the flip:
```bash
curl -s -o /dev/null -w '%{http_code}\n' https://<domain>/          # want 200
curl -s -o /dev/null -w '%{http_code} %{redirect_url}\n' https://www.<domain>/   # 301 -> apex
curl -s -o /dev/null -w '%{http_code} %{redirect_url}\n' http://<domain>/        # 301 -> https
echo | openssl s_client -servername <domain> -connect <domain>:443 2>/dev/null \
  | openssl x509 -noout -issuer -subject -dates
```
After the flip and deploy, prove it landed:
```bash
python3 <skill>/scripts/verify-og.py <domain>     # all pages, absolute urls, self-referential og:url
grep -rl '<old-host>' dist/*.html | wc -l         # must be 0
```
The old `*.netlify.app` keeps resolving and is **not** redirected, so both hosts serve the
site until Google consolidates on the canonicals. That is expected, not a defect.

---

## 5. EVERY NEW DOMAIN SHIPS WITH NO DMARC. ADD IT AS A BUILD STEP.

The new domain had SPF (the registrar's, for forwarding) and **no DMARC and no DKIM at any
common selector**. Since **November 2025 Gmail rejects non-compliant mail**, and the
documented floor is a published record at `p=none`.

| Type | Host | Value |
|---|---|---|
| TXT | `_dmarc` | `v=DMARC1; p=none; rua=mailto:dmarc@<domain>; fo=1` |

**Point `rua` at an address ON THE DOMAIN, never at the persona gmail.** A DMARC record is
public DNS: putting `<owner>@gmail.com` in it publishes that address to anyone who
queries. Forward `dmarc@` to the persona instead.

Start at `p=none`, which breaks nothing and satisfies the requirement. Only tighten to
quarantine/reject once you know every sender that legitimately uses the domain.
```bash
dig +short _dmarc.<domain> TXT @1.1.1.1     # must not be empty
```

---

## 6. Handover: what it looks like, and the thing to say out loud

Because domain + DNS + email live in one registrar account, handing over the client's whole
online identity is one action.

**Porkbun subaccounts** are built for this. Their guide, verbatim: *"You can push any domain
you have in your parent account into the subaccount, so whoever has access to the subaccount
can manage the domain while you retain ownership and control over transfers."* A subaccount
can carry its own card, so the client can eventually pay their own renewal.

- **Soft:** grant the client direct login to their subaccount. Reversible, two minutes.
- **Full:** push the domain to their own account. Free, instant, and **not blocked by the
  60-day lock** — that lock is registrar-to-registrar, not account-to-account.
- **They leave:** they request an auth code and transfer anywhere, 5-7 days.
- **The site** is static HTML and portable; transfer the Netlify site between teams or just
  hand over `dist/`.

> ### ⚠️ TELL THE CLIENT WHO OWNS THE DOMAIN, UP FRONT
> If we buy it, we are the registrant of their business identity. Said plainly at the start
> it is a non-issue. Discovered during a breakup it is a fight, and it is not worth it —
> **their reviews and their Google profile are the real asset and those are already theirs.**
> Turn auto-renew ON and confirm it; a client domain lapsing is how a squatter gets it, which
> is the exact problem several of these clients hired us to fix.

---

## 7. Email: forwarding is receive-only, and say so

**Set up free forwarding on day one** (`info@` -> their existing inbox). Inbound is then
completely solved and the client had to decide nothing.

**But forwarding only runs one way.** Squarespace's own doc: *"Replies you send won't be
sent from a custom email address."* Porkbun's comparison table says **"Receive Only."** So
the moment they reply, the customer sees their old yahoo/gmail. Say this before they find
out.

**Forwarding stores nothing, so there is no migration later** — switching to a real mailbox
is a DNS change (swap MX, add SPF/DKIM), not an export. Old mail stays where it already was.
Do the MX swap late evening: there is a window of minutes to a couple of hours where a
message may land in either place. Nothing is lost.

### Mailbox options, cheapest first

| | Cost/yr | Sends as the domain | Works in their existing Mail app | Storage |
|---|---|---|---|---|
| Registrar forwarding | **$0** | No, receive only | n/a | n/a |
| **Zoho Forever Free** | **$0** | **Yes** | **No** — Zoho's own app only | 5 GB × 5 users |
| **Spacemail Pro** | **$9.44** ($18.88/2yr) | Yes | Yes | 5 GB |
| Zoho Mail Lite | $12 | Yes | Yes | 5 GB |
| **Porkbun Email** | **$36** | Yes | No native app, IMAP only | 10 GB |
| Google Workspace Starter | **$84** | Yes | Yes | 30 GB |

- **Zoho free** is the best free option: one domain, 5 users, sends as the domain. Their
  own pricing page: *"IMAP/POP/Active Sync not included"* on the free tier only — the paid
  tiers all list Active Sync as available.
- **Spacemail Pro is the best paid value**: 10 aliases, calendar, 2FA, catch-all, native
  iOS/Android apps, IMAP/SMTP/POP3, 30-day trial. **It works on a third-party domain** —
  Spaceship has a dedicated "Required DNS Records for Setting Up Spacemail on a Third-Party
  Domain" guide: a TXT ownership record plus MX `mx1`/`mx2.spacemail.com` at priority 0,
  then SPF and DKIM.
- **Porkbun Email is poor value: $36/yr, 3.8x Spacemail, for fewer features.** Its only
  edge is 10 GB vs 5 GB, which is meaningless for a trade — 5 GB is years of customer mail.
  At 20 clients that is **$720/yr against $189/yr**. Same-account convenience is not worth
  $531 a year. **Porkbun ships a free 15-day Email trial with every new domain; let it
  lapse** unless the client actually wants it, and note the expiry date.
- **Google Workspace at $84** buys Drive/Docs/Meet and a familiar Gmail interface. Not worth
  7-9x for a one-van trade unless they ask for it by name.

### ⛔ Never set the domain up as a "send-as" inside Yahoo or Gmail
It sends through **their** servers while claiming a From address on our domain, so neither
SPF nor DKIM aligns, DMARC needs one of them to, and the mail is at real risk of spam
foldering. If they want to send as the domain, they use a real mailbox.

### Keep it in proportion
For a trade, leads arrive **by phone and through the website form**, and the form
notification is a Netlify hook straight to their inbox — **it never touches `info@`.** The
mailbox is about looking right on outbound replies and invoices. Nice to have, not
load-bearing. Do not let it hold up a launch.

---

## 8. USE THE PORKBUN API, NOT THE PANEL (set up 2026-08-19)

**API access is ON for the `<persona>` account with "Opt In All Domains" enabled**, so it
covers every domain already there and every client domain registered in future. Key title
`fleet-dns`. Credentials: **`~/.config/porkbun/creds.json`, chmod 600, dir chmod 700, and
deliberately OUTSIDE `~/money` because that tree gets published.** Driving the web panel instead cost real time on the first client: the session expired
mid-task, on top of the traps in section 9.

Helper: **`scripts/porkbun-dns.py`**
```bash
porkbun-dns.py list   <domain>
porkbun-dns.py add    <domain> ALIAS @      apex-loadbalancer.netlify.com
porkbun-dns.py add    <domain> CNAME www    <site>.netlify.app
porkbun-dns.py add    <domain> TXT   _dmarc "v=DMARC1; p=none; rua=mailto:dmarc@<domain>; fo=1"
porkbun-dns.py delete <domain> <record-id>
```
Two gotchas found creating the key: **an API key title is capped at 15 characters** (the
error only appears after you submit), and **the secret key is displayed exactly once** — it
is unrecoverable after the page refreshes, so store it before navigating away.

## 9. If you must drive the panel anyway: four things that cost time

1. **Registrar KB slugs are unguessable.** Four invented Porkbun URLs returned the wrong
   article (one about Wix, one about Squarespace) and one 404'd. **Search the KB, never
   construct the path.** Same for Spaceship: `/email/`, `/spacemail/` and
   `/email/spacemail` are all 404; the real path is `/business-email/`.
2. **A delete click reports a CDP timeout and still succeeds.** Re-read the record count
   before retrying or you delete twice. Same class as the known navigate-kills-the-context
   trap.
3. **A native `<select>` ignores arrow keys over CDP but honours typed letters** — click it,
   then type `cn` for CNAME, `tx` for TXT.
4. **WebFetch gets 403'd by Namecheap, Spaceship and Yahoo help.** Use `r.jina.ai` keyless,
   and when that returns only nav chrome, use the real browser.

---

## CHECK AVAILABILITY AT THE REGISTRY, WITH A CONTROL (2026-09-23)

A registrar's search page is a sales page. The registry answers directly and needs no key:
`https://rdap.verisign.com/com/v1/domain/<name>.com` (`/net/` for .net) returns **200 with the
registration record when the name is taken and 404 when it is free**. A 404 can also mean a
malformed request, so run known-taken names through the same loop first: on the seafood build,
google.com, example-business.com and netlify.com returned 200 while example-business.com, the plural,
`...example-business.com` and the .net all returned 404, which made those 404s a real answer. Say the time you
checked, because a free name is only free until someone buys it. Other TLDs: the bootstrap
redirector `https://rdap.org/domain/<name>` sends .com to Verisign correctly, but for .io it
returned 404 for github.io, which is taken, so it cannot answer there: **run a taken control on
every TLD before trusting a 404**. **Checking is not buying**: the buy waits for the client's go.

## ASK THE CLIENT BEFORE YOU BUY THE NAME (learned the expensive way, 2026-09-05)

`example-business.com` was sitting at the Porkbun Pay Now screen. The client killed it:
*"there is another shop on [the main road] that sells vehicles and they're called [that
name]"*. Verified in minutes: **a business a few miles away, with hundreds of reviews, owned
the bare .com**, and the state's business registry showed it as a separate active LLC from his own. The domain
would have been their name plus a state code.

**A SERP sweep does not find this.** I had already read fourteen competitor domains in that
market. A local owner knows businesses minutes from his shop that no index surfaces.

**Send the shortlist and ask.** Then check the replacement the same way and say what you
found: `example-business.com` has a same-named company 200 miles away
with no local search overlap, which is a different class of problem and worth stating rather
than hiding.

**On the "exact match is better" argument**, which the client and Adam both raised: measured
in this market, ranking domains were **fourteen brand names and zero exact-match keyword
domains**. But be precise about what transfers - permtracker.app looks like an EMD only
because the product was NAMED after the search term, so its brand and keyword are the same
string and it never had to choose. A shop whose brand is "the truck client" and whose
query is "lift kits the metro" does have to choose, and picking the keyword abandons the name
its Google profile and reviews carry.

## PORKBUN EMAIL FORWARDING HAS NO API

`email/retrieve`, `email/addForward` and `email/forwarding/retrieve` all return **404**, on
a new domain AND on an established one, so it is not a permissions problem. Forwarding must
be set in the panel at `porkbun.com/account/emailhosting/<domain>`. The DNS-via-API rule
still holds; this is the documented exception.

**Do NOT click "Setup Now"** on that page - it provisions the paid hosting trial, not
forwarding. The free forwarding form is the right-hand "Porkbun Email Forwarding" column.

Set two: `info@` to the client, and **`dmarc@` to the persona inbox** - the DMARC record is
public DNS, so the rua address must live on the domain, never be the persona gmail itself.

## GOOGLE SEARCH CONSOLE, END TO END

**Check which Google account Chrome is signed into BEFORE adding a client property.** The
default profile here is the personal account; client properties belong on the persona, which
appears as `/u/3/` in GSC URLs. The account aria-label names the identity - read it.

Add as a **Domain property** (covers every subdomain and both protocols), take the TXT
token, and write it with the **Porkbun API**. The apex usually already carries an SPF TXT:
**ADD alongside, never replace**, and assert both are present afterwards. Verification
succeeded ~15 seconds after the record was written.

**A Domain property needs the FULL sitemap URL.** `sitemap.xml` returns "Invalid sitemap
address"; only a URL-prefix property prefills the origin.

**"Couldn't fetch" right after submitting is a lagging status, not a failure.** Confirm by
inspecting any URL: if it reports *Discovery -> Sitemaps -> your sitemap*, it was read.
Check that before resubmitting anything.

## 10. GOING LIVE ON A REAL DOMAIN: THREE STEPS THAT ARE NOT OPTIONAL

Learned 2026-09-05, the hard way, when a paying client's site was flagged by
Google Safe Browsing as **"Deceptive pages"** the day after launch.

### 10a. Strip the demo framing BEFORE the domain resolves

A demo built for a business carries a disclaimer saying it is *"an unofficial
demonstration"* that *"isn't affiliated with, endorsed by, or operated by the
business"*. That is true while it is a demo. **It becomes false the moment the
owner pays, and it is the single most dangerous sentence on the site**: it
declares the page an unofficial stand-in for a named real business, next to
that business's real name, address and phone number.

That wording was almost certainly what got example-business.com classified as
deceptive. **Removing it is a launch step, not a tidy-up.** Before pointing a
real domain at a build:

```bash
grep -riE 'demo|demonstration|unofficial|not affiliated|isn.t affiliated|placeholder' dist/
```

Rename a leftover `class="demo"` too. It is invisible to a visitor and it is
one more thing in the markup that reads as "not the real site".

### 10b. Retire the `.netlify.app` subdomain

Setting a custom domain as primary does **not** stop Netlify serving the
subdomain. Both answer 200 with identical content, which is duplicate content
and a second host to keep clean. Measured across the fleet: every site with a
custom domain had this.

```
https://<name>.netlify.app/*  https://<domain>/:splat  301!
http://<name>.netlify.app/*   https://<domain>/:splat  301!
```

**Deploy previews are unaffected** (`<deploy-id>--<name>.netlify.app` is a
different host). Verify that after deploying rather than assuming it.

Measured Oct 25 2026 (a client site): Netlify upgrades `http://<name>.netlify.app` to https itself, before the site's rules,
so the `http://` line never fires and http takes two hops (http to https, then to the domain). Harmless; the `https://`
line is the one that matters.

**On a generated site, put these in the generator.** On the junk-removal client the rules were
added by hand, shipped, verified live, and were gone an hour later because
`build/site.py` rewrites `_redirects` from scratch every run.

### 10c. Open every outbound profile link in a browser

`instagram.com/client_handle` was in the footer of every page **and in
the JSON-LD `sameAs`**, and the profile does not exist. A status check cannot
catch it: **Instagram answers 200 for every handle, including invented ones.**
Open each one and assert the business NAME is on the page. A wrong `sameAs` is
worse than a wrong footer link, because it asserts to Google that the business
owns a profile that isn't there.

**Ask the client for the handle rather than deriving it from the brand.** The
real one here was the business name plus `llc`, which no guess would produce.

### 10d. If it does get flagged

1. **Search Console -> Security issues** is authoritative and names the type.
2. **transparencyreport.google.com/safe-browsing/search?url=<domain>** is the
   only keyless check, is JS-rendered, and bot-walls a server-side fetch, so it
   needs a real browser.
3. **Compare the `.netlify.app` twin.** Identical content, different verdict
   means the classification is on the domain, not the markup.

**A clean `curl` proves nothing.** Safe Browsing fires client-side, before the
request. And a listing is not necessarily host-wide: Google's own page says
*"Unsafe content might only appear on some pages of a website."*

**After filing a review, freeze the content.** The Repeat Offenders policy
penalizes flipping between compliant and non-compliant states and can block
further review requests for 30 days.

---

## 11. ONE SITTING, PURCHASE TO HTTPS: agency.example (2026-10-04 to 10-05)

The whole run took about twenty minutes of wall clock, most of it waiting on Adam's login.

**Buying through Porkbun's API is blocked until the account is set up for it.** `POST
/domain/create/<domain>` with `dryRun:true` (always rehearse) answered `VERIFICATION_REQUIRED`: the
account's phone and email must be verified, and an API purchase spends **prepaid account credit,
never the saved card** (balance was $0; `/account/topup` charges the card, which is Adam's call).
Single API registrations are capped at $100. `domain/checkDomain` gives the price and renewal
(`11.08`, no first-year promo). What worked instead: **I put the domain in the cart on porkbun.com
(search, add, checkout page with WHOIS privacy and no add-ons), Adam logged in and paid**, and I
confirmed it at the registry (Verisign RDAP 200 with the registration date), on the account
(`domain/listAll` through the persona API key: autoRenew 1, whoisPrivacy 1) and in public WHOIS
(no name, address or Gmail).

**`listAll` reported `apiAccess: 0` for the new domain while the panel said "API ACCESS: Globally
On", and the DNS API worked.** Read the panel, or just try `porkbun-dns.py list`, before toggling
anything.

**Order that worked, matching section 4:** add the custom domain in Netlify
(`custom_domain` + `domain_aliases`), delete Porkbun's parking `ALIAS @ -> uixie.porkbun.com` and
wildcard `CNAME *`, add `ALIAS @ -> apex-loadbalancer.netlify.com`, `CNAME www -> <site>.netlify.app`
and the `_dmarc` TXT, keep the MX fwd1/fwd2 and SPF. **HTTPS served on the first check**, a minute
later: Let's Encrypt, 90 days, renewed by Netlify. `provisionSiteTLSCertificate` answered 422
because it was already issuing; that is not a failure. Then flip `HOST`, rebuild, add the
`.netlify.app` 301! in the generator, deploy once, and run `dist-vs-live.py <domain> dist` plus
`verify-og.py <domain>`.

**Plain `dig` timed out in this sandbox** (`;; connection timed out; no servers could be reached`,
UDP blocked). DNS over HTTPS through curl answered at once:
```bash
curl -s -H "accept: application/dns-json" "https://cloudflare-dns.com/dns-query?name=agency.example&type=A"
```
Compare the apex's answer with `apex-loadbalancer.netlify.com`'s, as section 3 says.

**Email forwarding was set in the panel** (no API, section above): `hello@` and `dmarc@` to the
persona inbox, typed into the right-hand "Porkbun Email Forwarding" form, never "Setup Now". The
pending free-trial hosting box on that page is left alone; it expires on its own.

**The persona Gmail receives; it must not reply.** Forwarding is receive-only (section 7), and the
persona inbox is meant to stay private, so replying to a lead from it publishes it. To answer from
`hello@<domain>`, set up a free Zoho Mail box for the domain (as permtracker's press address was),
never a Gmail "send as" (section 7).

## 12. MOVING A CLIENT'S EXISTING DOMAIN OFF A SITE BUILDER (a client site, Oct 25 2026)

client.example was registered at GoDaddy, its DNS ran on Wix (where the old site lived), and its email was GoDaddy's.
Four separate jobs, often in three places; read each before touching anything:

| Job | How to read it | a client site before |
|---|---|---|
| Registration (who renews it) | `whois <domain>` Registrar | GoDaddy, to Oct 2028 |
| DNS (where records are edited) | `dig +short NS <domain>` | Wix (ns10/ns11.wixdns.net) |
| The website | `dig +short A <domain>`, `CNAME www` | Wix |
| Email | `dig +short MX <domain>` | GoDaddy (secureserver.net) |

**Two ways to point it at Netlify.** Keep the builder's DNS and edit two records (fast, email untouched, but the site
and email then depend on a builder account nobody uses, and cancelling it can break both: inference), or move DNS to
the registrar (one account owns everything; costs a full zone copy). Adam chose the registrar ("not gunna use wix").

**Moving the DNS, in one sitting:**
1. Inventory every record first: `scripts/dns-inventory.py <domain> > old-zone.txt`. A zone can't be exported from
   outside; the script asks for the apex and every name mail setups use. a client site had nine that mattered: A and www,
   two MX, five mail CNAMEs (mail, email, smtp, imap, pop), and no SPF, DMARC or DKIM.
2. Switch the name servers at the registrar (GoDaddy: Domain Portfolio, the domain, DNS, Nameservers, "GoDaddy
   Nameservers (recommended)"). The .com registry showed ns49/ns50.domaincontrol.com within a minute.
3. **Enter the email records first.** GoDaddy's fresh zone had parking A records (3.33.130.190, 15.197.148.33), www
   pointing at @, and **no MX**: mail to the domain was failing from the moment the name servers moved.
4. Check every record on the NEW name server directly, before anything else moves:
   `dns-inventory.py <domain> --ns ns49.domaincontrol.com --expect want.txt`. It caught three typos typed into GoDaddy
   (`securesever`, `secureservver`, `securesserver`), each of which would have broken email silently.
5. Then the website records (A @ 75.2.60.5, CNAME www to `<name>.netlify.app`). Make `www` primary when the old site used
   it (the address search engines know) and because Netlify's own docs recommend it (the apex goes through its load
   balancer).

**The certificate:** Netlify issued it about five minutes after the records answered; `netlify api
provisionSiteTLSCertificate` returns 422 until Netlify sees the DNS. Meanwhile this Mac's resolver still held GoDaddy's
parking IP for www, so `curl` failed with TLS "unrecognized name" from the parking server: test with
`curl --resolve <host>:443:<ip from dig @1.1.1.1>` before calling the certificate broken. Deploy the live build only
once both addresses serve the certificate (the forced `.netlify.app` redirect would otherwise send working visitors to
a certificate warning).

**Guiding someone live on their own laptop:** one step, how we'll check it, then the next step first; run the checks in
the background. Nothing tied to your business accounts (Search Console, the Google account the sites use) goes on
someone else's device: do those from your own computer.

**After the launch, the search engines (Oct 26 2026):** the domain's Search Console still shows the old site's
history, so submit the new sitemap and request indexing for the main pages, the home page included even when it says
"on Google". Then Bing Webmaster Tools: import from Search Console, submit the sitemap by hand, and send every page
through URL Submission. Field lesson 466 and `local-seo-and-ai-search.md`, "The free measurement stack".

### Who hosts it: the options Adam weighed (Oct 25 2026, read live on netlify.com)

- **Adam's Netlify (Pro, credit-based, about 3,000 credits a month shared by 43 sites):** live tonight, he deploys any
  time; but he's Netlify's customer of record (its terms make the user indemnify Netlify for "your Content"), the
  company's form messages sit in his account, and it rides on his billing.
- **The client's own free Netlify:** 300 credits a month (a production deploy 15, 20 per GB, 2 per 10,000 requests,
  form submissions free); "Limited to 1 free member"; when credits run out "all of your web projects ... are paused"
  ("Site not available") until the next cycle. A 1.2 MB home visit (3D and pictures) and a 7.5 MB film play make that
  a few thousand visits a month. Transfer (Project configuration, General, Transfer project) needs one person who is
  Owner on the source team and Owner or Developer on the target: add the client's user as a temporary Owner on Adam's
  Pro team (unlimited members), transfer while signed in as them, then remove them. Afterwards Adam deploys signed in as
  their account.
- **Another host (Cloudflare Pages)** would mean rebuilding the Netlify forms.
Chosen: live on Adam's Netlify now, moved to the client's free account later; DNS doesn't change either way.

