# Free media library: music, voices, sound effects, footage, images, AI, 3D (labelled for client work)

Checked source by source on Wed 23 Sep 2026: audio and 3D 12:10 PM to 1:10 PM EDT; footage,
images, AI generators and engines that afternoon. This is the answer to "what's the list", for
any project: a site, a video, a deck, a doc. The video engine is HyperFrames (Adam's call, Sep 23 2026):
`hyperframes-video.md`; `remotion-video.md` keeps the fallback, its 3D recipe and the record of the stack decision
(2026-09-23 section); the research record is `~/.claude/explanations/20260923_brag-hyperframes/`.

**Adam's rule (2026-09-23): usable unless the source explicitly says no.** A missing licence is
not a prohibition. Label what the source says, and only NO stops you.

| Label | Meaning |
|---|---|
| **FREE** | Use anywhere, client videos included. No credit needed |
| **CREDIT** | Use it; put the credit line in exactly as given |
| **COND** | Use it; one stated condition applies (in the row) |
| **NO** | The source explicitly prohibits commercial or client use |

"Checked": **P** = read on the source's own page, card or repo that day; **S** = secondary
(search or aggregator). Re-check an S row, and any row older than about six months, before
promising it to a paying client: licences move (FreePD closed; Riffusion was folded into Google).

**The working pools** (downloaded, measured, with labelled auditions): `~/money/video/pools/`,
21 voices, 14 music tracks and 28 sound effects that the video kit picks from with rotation
(`references/hyperframes-video.md`). This file is the wider catalogue they were chosen from.

## Quick picks

| Need | Pick | Label |
|---|---|---|
| Voiceover | edge-tts: the HyperFrames kit's rotated pool (`hyperframes-video.md`, "The pools"); `en-US-AndrewNeural` is the Remotion fallback's default | FREE |
| Voiceover with a clean licence | Kokoro-82M, runs here without PyTorch | FREE |
| Music bed | ende.app | FREE |
| Music with a known credit | Incompetech (Kevin MacLeod), Josh Woodward, Scott Buckley | CREDIT |
| Custom AI music | ElevenLabs Music (free plan) | CREDIT |
| Sound effects | Kenney packs, Pixabay, Sonniss GDC bundles | FREE |
| Stock footage | Pexels, Pixabay, Coverr | FREE |
| Stock photos | Unsplash, Pexels, Pixabay | FREE |
| Public-domain art and archive images | Cleveland Museum of Art; The Met and Getty (badged items only) | FREE |
| Icons | Phosphor (the house set) | FREE |
| Illustrations | unDraw, Open Peeps | FREE |
| Small animations | LottieFiles (files tagged free) | FREE |
| A&P teaching figures | OpenStax A&P 1st-edition figures on Commons, Servier Medical Art | CREDIT |
| AI still for a client | ChatGPT, Gemini or Ideogram (free); FLUX.1 schnell or Qwen-Image locally | FREE |
| AI clip for a client | Veo, or Wan 2.x locally; never a free Runway, Pika, Luma, Kling or Hailuo clip | FREE |
| 3D models, textures, lighting | Poly Haven, ambientCG, Kenney 3D, Quaternius | FREE |

---

## 1. Voices (text to speech)

### On this Mac now

| Item | Label | Notes | Checked |
|---|---|---|---|
| edge-tts 7.3.1 (conda base: `/opt/homebrew/Caskroom/miniconda/base/bin/edge-tts`), voices from the kit's pool (`en-US-AndrewNeural` is the Remotion fallback's default) | FREE | Unofficial client for Microsoft's online Read Aloud voices; no licence either way; could stop working if Microsoft changes the service. **7.2.8 got HTTP 403 on every request (Oct 13 2026); 7.3.1 works.** On a 403, update it first. Writes subtitle timing too | P (repo) |
| macOS `say` (System Voices) | **NO** | Apple's macOS licence: "personal, non-commercial use" only, and "No other use ... in a profit, non-profit, public sharing or commercial context". Drafts only, never a published video | P (macOS Monterey SLA) |

### Local models (run on your computer)

Only Kokoro is practical on this 2015 Mac today (ONNX build, `pip install kokoro-onnx soundfile`,
no PyTorch). The rest need PyTorch (not installed); the number in a name is the model's size.

| Model | Label | Licence / condition | Checked |
|---|---|---|---|
| Kokoro-82M (hexgrad, 2024) | FREE | Apache-2.0; 54 voices | P |
| Chatterbox (Resemble AI, 2025) | FREE | MIT | P |
| Dia-1.6B (Nari Labs, 2025) | FREE | Apache-2.0 | P |
| Orpheus 3B (Canopy Labs, 2025) | FREE | Apache-2.0 | P |
| MeloTTS (MyShell, 2024) | FREE | MIT | P |
| OpenVoice V2 (MyShell, 2024) | FREE | MIT | P |
| Bark (Suno, 2023) | FREE | MIT | P |
| Parler-TTS mini v1 (2024) | FREE | Apache-2.0 | P |
| CSM-1B (Sesame, 2025) | FREE | Apache-2.0 | P |
| Zonos v0.1 (Zyphra, 2025) | FREE | Apache-2.0 | P |
| Kitten TTS nano 0.2 (2025) | FREE | Apache-2.0 | P |
| NeuTTS Air (Neuphonic, 2025) | FREE | Apache-2.0 | P |
| CosyVoice2-0.5B (2025) | FREE | Apache-2.0 | P |
| VibeVoice-1.5B (Microsoft, 2025) | FREE | MIT. Microsoft's card adds "We do not recommend using VibeVoice in commercial or real-world applications ... research and development purposes only" (a recommendation, not a licence term) | P |
| Kyutai TTS 1.6B (2025) | CREDIT | CC-BY-4.0: credit Kyutai | P |
| Higgs Audio v2 3B (Boson AI, 2025) | COND | Free until your product has more than 100,000 annual active users | P |
| StyleTTS2 pre-trained models | COND | Tell listeners the voice is synthetic unless you have the speaker's permission; code MIT, inference needs a GPL component | P |
| Piper | COND | Engine now GPL-3.0 (MIT original archived); every voice has its own licence | P |
| IndexTTS-2 (bilibili, 2025) | COND | Commercial use needs bilibili's permission (indexspeech@bilibili.com) | P |
| XTTS-v2 (Coqui, 2023) | **NO** | Coqui Public Model License, non-commercial | P |
| F5-TTS (2024) | **NO** | CC-BY-NC-4.0 | P |
| Spark-TTS-0.5B (2025) | **NO** | CC-BY-NC-SA-4.0 | P |
| OpenAudio S1-mini / Fish Speech (2025) | **NO** | CC-BY-NC-SA-4.0 | P |

### Hosted

| Service | Label | Notes | Checked |
|---|---|---|---|
| ElevenLabs speech, Free plan (10,000 credits/month) | **NO** | Terms: free users "may only use the Services for non-commercial purposes" | P |
| ElevenLabs speech, Starter $6/month and up | FREE | Commercial use included. 1 credit = 1 character on Multilingual v2; a 20 s voiceover is ~300 characters, so Starter covers ~100 a month | P |
| HeyGen Starfish voices (HyperFrames sign-in) | FREE | 10 minutes a month free on a HeyGen web plan, then paid; HeyGen's terms not read | P (their code) |

---

## 2. Music

**The old default bed**, `~/money/video/assets/music.mp3` (2:17, reused across the early promos), had no
tags and no note of where it came from. It was deleted with the old Remotion workspace on 24 Sep 2026 (Adam's
cleanup of non-production videos). Don't reuse a copy of it anywhere: its source was never recorded.

### Human-made libraries

| Source | Label | Credit line or condition | Checked |
|---|---|---|---|
| **ende.app** (Sascha Ende; 2,416 tracks; some co-made with his AI "Marvin", labelled) | FREE | CC BY 4.0 with a no-credit waiver: his licence page's "Attribution Optional ... You do NOT have to credit me" overrides the plain CC BY line each song page shows. Optional credit: "Music by Sascha Ende at ende.app". Never register it with Content ID; never upload it unchanged as your own song. Full-quality files sit behind each page's Download button | P |
| brag's 5 bundled tracks ("Happy Beats & Business Moves", from ende.app) | FREE | Same as ende.app | P |
| **Pixabay Music** | FREE | Pixabay Content Licence; don't resell the audio on its own | P |
| **YouTube Audio Library** | FREE | Some tracks are tagged CC BY: use the credit its Copy button gives. YouTube Studio sign-in; "won't be claimed" | P |
| Musopen (public-domain classical recordings) | FREE | CC BY-SA recordings are COND (share-alike) | S |
| **Incompetech (Kevin MacLeod)** | CREDIT | `Title — Kevin MacLeod (incompetech.com) / Licensed under Creative Commons: By Attribution 4.0 / creativecommons.org/licenses/by/4.0/` (a paid licence drops the credit) | P |
| **Josh Woodward** (250+ songs) | CREDIT | `Music - "Title" by Josh Woodward. Free download: joshwoodward.com`. Don't register with Content ID | P |
| **Scott Buckley** | CREDIT | `"Title" by Scott Buckley – released under CC-BY 4.0. www.scottbuckley.com.au`. Where a credit can't be shown (e.g. ads), buy his sync licence | P |
| Silverman Sound (200+) | CREDIT | "silvermansound.com" | S |
| Audionautix (the owner Shaw) | CREDIT | CC BY credit | S |
| Purple Planet | CREDIT | "Purple Planet Music"; paid licence for wider client use | S |
| Free-Stock-Music.com | CREDIT | Ready-made credit line on each track page | S |
| Uppbeat (free tier, 3 downloads a month) | CREDIT | Unique credit code in the video description. Its tracks ARE registered with Content ID, so claims fire and must be cleared with their tool (5 a month free) | S |
| Mixkit Music | COND | Not for TV, radio, games or CDs; never register with Content ID | S |
| Free Music Archive, ccMixter, Chosic | Per track | Read each track's own licence; many are NC (NO); ccMixter sampling licences ban ads | P/S |
| **Bensound (free licence)** | **NO** | Explicitly excludes client work ("projects meant to be sold to several clients") | P |
| FreePD | Closed | Permanently shut down | P |

### AI music you run yourself

| Model | Label | Notes | Checked |
|---|---|---|---|
| ACE-Step v1 3.5B | FREE | Apache-2.0; needs PyTorch; heavy for this Mac | P |
| YuE 7B | FREE | Apache-2.0; too big for 8 GB in practice (expectation) | P |
| Magenta RealTime (Google) | CREDIT | CC-BY-4.0 | P |
| Stable Audio Open 1.0 / small | COND | Stability AI Community Licence: free under US$1M annual revenue, and you must register with Stability for commercial use; you own the outputs | P |
| DiffRhythm | COND | Apache-2.0, with Stable Audio community-licensed parts | P |
| Riffusion v1 (2022) | COND | CreativeML OpenRAIL-M use restrictions | P |
| MusicGen small / medium / large (Meta) | **NO** | CC-BY-NC-4.0. HyperFrames lists it as its local music fallback, so don't let a HyperFrames run pick it for a client | P |
| AudioLDM2-music | **NO** | CC-BY-NC-SA-4.0 | P |
| SongGeneration (Tencent) | Unknown | Gated; licence not readable | n/a |

### AI music, hosted

| Service | Label | Notes | Checked |
|---|---|---|---|
| **ElevenLabs Music, free plan** | CREDIT | "Created in collaboration with ElevenLabs", no less prominent than the surrounding text; not for film, TV, radio or games; no distribution to streaming services. (Its music terms, updated 2026-05-26, allow this even though the general terms make free *speech* non-commercial) | P |
| ElevenLabs Music, paid plans | FREE | Same exclusions until Enterprise; no credit needed | P |
| HeyGen music library (HyperFrames sign-in; 10,000+ tracks) | FREE | HeyGen's terms not read | P (their code) |
| Google Lyria API | Paid | $0.04 per 30-second clip, $0.08 per song; no free tier | P |
| Suno, free | **NO** | Free outputs are personal and non-commercial; Suno keeps ownership | P |
| Mubert, free | **NO** | Labelled non-commercial (its page also contradicts itself) | P |
| Udio, free | **NO** | Personal, non-commercial | S |
| Stable Audio (stableaudio.com), free | **NO** | Commercial starts on a paid plan | S |
| Google Flow Music (ex-Riffusion / Producer.ai), free | **NO** | Commercial comes with a paid Google AI plan | S |

---

## 3. Sound effects

### Already bundled in tools

| Where | What | Label | Checked |
|---|---|---|---|
| brag (`skills/brag/assets/sfx/`) | 260: impact 109, casino 51, ui 48, keyboard 32, interface 20. Subsets of Kenney's packs plus "Keyboard Soundpack #1" by unicae_games (OpenGameArt). Ships a per-file acoustic analysis (brightness, "high-frequency risk") | FREE (CC0) | P |
| HyperFrames (`skills/media-use/audio/assets/sfx/`) | 19 from Pixabay: chime, clicks, error, 3 glitches, 2 bass impacts, key press, notification, ping, pop, riser, sparkle, typing, 3 whooshes | FREE | P |
| Remotion `@remotion/sfx` (hosted at remotion.media) | 7 CC0 from Freesound: mouse-click, page-turn, shutter-modern, shutter-old, switch, whip, whoosh | FREE | P |
| Remotion `@remotion/sfx` | 25 meme clips taken from myinstants.com; Remotion: "not explicitly released under a free license, but it is probably fine to use" | FREE under the rule. Six are other companies' sounds (windows-xp-error, minecraft-hurt, spongebob-fail, snapchat-notification, price-is-right-fail, mac-quack): a claim risk on a client upload | P |
| HeyGen SFX library (HyperFrames sign-in) | Search-based | FREE (terms not read) | P (their code) |

### Libraries

| Library | Label | Notes | Checked |
|---|---|---|---|
| **Kenney** audio packs | FREE | CC0. Impact Sounds 130, Casino Audio 50, Interface Sounds 100, UI Audio 50, and more at kenney.nl/assets | P |
| **Pixabay** sound effects | FREE | Pixabay Content Licence; account to download | P |
| **Sonniss GDC Game Audio Bundles** | FREE | Royalty-free, unlimited projects, no credit; yearly bundles 2015-2024, many GB | P |
| 99Sounds | FREE | Royalty-free sample packs | P |
| Soundly (free tier, 3,000+) | FREE | Inside a project only; app required | S |
| YouTube Audio Library SFX | FREE | CREDIT only where a sound is tagged | P |
| Mixkit sound effects | FREE | Only clips tagged "Free"; clips tagged "Restricted" are NO | P |
| Freesound | Per sound | CC0 FREE, CC BY CREDIT, CC BY-NC NO; account to download; filter by licence | P |
| OpenGameArt | Per asset | CC0 FREE, CC BY CREDIT, CC BY-SA and GPL COND (share-alike) | P |
| SoundBible | Per sound | Public domain FREE, CC BY CREDIT, Sampling Plus NO | P |
| ZapSplat (free tier) | CREDIT | "ZapSplat" wherever reasonably possible; paid tier drops it | P |
| **BBC Sound Effects** | **NO** | "personal/educational projects, or licence them for use" | P |

---

## 4. Footage (video clips)

Free to download everywhere below; the licence decides where it can go. **Two risks no stock
licence covers:** recognisable people or private property without a release, and brands or logos
in shot. Those stay yours, whatever the badge says.

### Stock libraries

| Source | Label | Terms that matter | API | Checked |
|---|---|---|---|---|
| **Pexels** (video and photos) | FREE | Pexels License. Don't sell unaltered copies, imply that people or brands in shot endorse anything, put it in a logo or trademark, resell it on other stock sites, or show identifiable people "in a bad light" | Free, with a key | P |
| **Pixabay** (video and photos) | FREE | Pixabay Content License. No standalone resale of unaltered files; recognisable trademarks, logos and people can't be used commercially in connection with goods or services | Free key; 100 requests a minute, cache 24 h, no hotlinking, no "systematic mass downloads" | P |
| **Coverr** | FREE | No resale or redistribution, no competing service, no AI training | Yes | P |
| **Mixkit** video | FREE | Only clips tagged Free; "Restricted" clips are non-commercial (NO). No raw-file redistribution | None | S |
| **Dareful** (4K) | CREDIT | CC BY 4.0: "Video courtesy of Dareful" with a link to dareful.com. It used to be CC0, so old "no credit" advice is wrong | None | P |
| **Vecteezy** (free licence) | COND | Credit required, and the free licence stops at a $1,000 production budget; Pro drops both | None | P |
| **Videvo** (now part of Freepik) | Per clip | Attribution-licence clips need their credit; some legacy clips are CC BY 3.0; free and paid clips share one search | None | S |
| **Videezy** | Per clip | Free "Standard" clips are not blanket-commercial: each clip's licence popup gives its credit line and whether commercial use is allowed | None | P |
| Life of Vids (about 300 clips) | FREE | CC0 per aggregators; its own licence page wasn't confirmed | None | S |
| Mazwai | Closed | Redirects to Freepik | n/a | P |

### Public domain and archives

| Source | Label | Terms that matter | Checked |
|---|---|---|---|
| **National Archives (NARA)** | FREE | Federal works are public domain; donor-restricted film and sound need permission; NARA guarantees nothing, and identifiable people need their own clearance | P |
| **NASA** Image and Video Library | CREDIT | Acknowledge NASA as the source; never imply endorsement; the NASA insignia isn't public domain; astronaut likenesses are barred from ads and products | P |
| **ESA/Hubble, ESA/Webb** | CREDIT | CC BY 4.0: the credit unaltered and visible ("ESA/Hubble", "ESA/Webb"), burned into the video or clearly on screen; logos need written permission | P |
| **DVIDS** (US military) | COND | Public domain, but commercial use must carry "The appearance of U.S. Department of War (DoW) visual information does not imply or constitute DoW endorsement." and obscure insignia, tail numbers and unit names; identifiable service members need authorisation | P |
| **NOAA** | COND | Stills are public domain (credit "NOAA"); video is the stated exception because it often holds third-party footage, so check each one | P |
| **JAXA** | COND | Commercial use needs JAXA's approval first (apply through JAXA Digital Archives; its paid-usage procedure is suspended). Credit "(C)JAXA" | P |
| **Wikimedia Commons** | Per file | Only commercially usable licences are allowed on the site (CC0, CC BY, CC BY-SA, Free Art); CC BY needs its credit; BY-SA is share-alike (COND) | P |
| **Journal supplementary videos** (BMC, Frontiers, PLOS, Scientific Reports, Hindawi) | Per article | CC BY 4.0 when the article's own licence line says so; read it on the publisher's page (Clinical Ophthalmology/Dove is CC BY-NC: NO). Credit the authors, journal, year and DOI. Often upscaled or soft, sometimes with burned-in captions; PMC hides originals behind a proof-of-work page, so read resolution from the publisher's file | P |
| **Internet Archive** | Per item | The uploader sets the licence, often none; "at your own risk", no guarantees | P |
| **Prelinger Archives** (about 8,500 films, on archive.org) | Per film | Many public domain, some restricted: only films with a PD or CC mark are safe; Prelinger's own descriptions are separately copyrighted | P |
| **Library of Congress** | Per item | "You should determine for yourself whether or not an item is protected by copyright" | P |
| Pond5 Public Domain Project | FREE | Blocked automated checks; terms unconfirmed | S |
| Openverse | n/a | Images and audio only, no video | S |

**OpenMontage** (AGPL-3.0) ships search adapters for most of these (archive_org, coverr, dareful,
esa, jaxa, loc, mixkit, nara, nasa, noaa, pexels, pixabay_video, pond5_pd, unsplash, videvo,
wikimedia): a working reference for pulling clips by API. AGPL is share-alike (COND): read it and
copy the approach, rather than shipping its code inside a client project. Its footage notes, not
tested here: re-encode stock with `-g 30 -keyint_min 30 -sc_threshold 0` for clean seeking, and dim
footage with a scrim under any text.

---

## 5. Photos

**Teaching decks** follow Adam's looser rule (any licence, linked in the speaker notes:
`/office-docs` -> `references/teaching-decks.md`). The labels here are for client work and anything
published.

### Stock photo sites

| Source | Label | Terms that matter | Checked |
|---|---|---|---|
| **Unsplash** | FREE | Unsplash License: commercial use "without permission"; no selling images "without significant modification"; no compiling them "to replicate a similar or competing service" | P |
| **Pexels**, **Pixabay** | FREE | As in Footage | P |
| Burst (now Shopify's stock-photo library) | FREE | Shopify Stock Photo Licence; don't resell the photos as stand-alone files | P |
| Negative Space | FREE | CC0 | P |
| ISO Republic | FREE | CC0; no implied endorsement; trademarked products or unreleased people are your risk | P |
| StockSnap | FREE | CC0 | S |
| Kaboompics | FREE | Credit optional ("Photo by Kaboompics"); photos tagged "Editorial Use Only" are non-commercial (NO) | S |
| Gratisography | FREE | No redistribution on other stock sites | S |
| Picjumbo | FREE | No redistribution to other stock or photo-sharing sites | S |
| rawpixel public-domain collection | FREE | CC0; don't resell the files as they are, or print them on merchandise without adding "considerable artistic value" | S |
| Freepik (free plan) | CREDIT | "Designed by Freepik", linked to freepik.com: beside the image, in the footer, in the caption, or in the video credits. Premium drops it | S |
| Canva free photos | COND | Only inside a finished Canva design: never hand a client the raw photo on its own, and never sell one design to several clients | S |
| New Old Stock | COND | Personal use by default; commercial use needs the source institution's own statement | P |
| **Wikimedia Commons** | Per file | As in Footage | P |
| Openverse | Per item | A search engine for CC images and audio; the item's own licence is the licence | S |
| Flickr Commons | COND | "No known copyright restrictions" is not a warranty, and some member institutions forbid commercial use: check the institution's own statement | P |

**Pexels without a key (2026-10-21, a client site).** `https://r.jina.ai/https://www.pexels.com/search/<words-with-dashes>/`
(photos) or `.../search/videos/<words>/` returns the page with its `pexels.com/photo/<slug>-<id>/` links; a thumbnail is
`https://images.pexels.com/photos/<id>/pexels-photo-<id>.jpeg?auto=compress&cs=tinysrgb&w=480` (`w=2400` for a full copy),
and `r.jina.ai/https://www.pexels.com/photo/<id>/` gives "Title: Photo by <name> on Pexels" for the credit. Unsplash's
`napi` search and its site search through the reader returned nothing the same night. For real eye-surgery footage
(trabeculectomy, a scleral flap) at 720p or more under CC BY or public domain, a 50-minute search found none; the
nearest were XEN stent videos (BMC Ophthalmology 2024, CC BY, 1080p, bright and red) and DVIDS operating-room B-roll.

**A keyless route that worked when Unsplash didn't (2026-10-04, the agency site).** Unsplash's site search
(`unsplash.com/napi/search/photos`) returned nothing to a script. What worked: search
**Openverse's API** with a licence filter, then confirm each file on **Wikimedia Commons itself**
before using it:
```bash
curl -s "https://api.openverse.org/v1/images/?q=roofer&license=cc0,pdm&page_size=20&size=large"
# then, per candidate, read the licence from Commons and fetch a sized copy in one call:
curl -s "https://commons.wikimedia.org/w/api.php?action=query&titles=File:Roofing_004.jpg&prop=imageinfo&iiprop=url|extmetadata&iiurlwidth=1400&format=json"
#   extmetadata.LicenseShortName -> "CC0";  imageinfo.thumburl -> a 1400px JPEG
```
Send a descriptive User-Agent to upload.wikimedia.org. Openverse's own licence field is a
claim; Commons' `LicenseShortName` is the primary source. Four roofing photos for the agency site example
Google profile came this way, all CC0.

### Museums and archives (open access)

**Per item, never per museum.** Only the piece carrying the CC0 or open-access badge is free; the
rest of the same collection can be fully restricted.

| Source | Label | Terms that matter | API | Checked |
|---|---|---|---|---|
| **Cleveland Museum of Art** | FREE | CC0; everything served through its Open Access is clean | Free, no key | P |
| **The Met** | COND | Only images with the OA icon are CC0 | Free, no key | P |
| **Getty** Open Content | FREE | About 88,000 images marked CC0; don't imply Getty endorses you | None | S |
| Art Institute of Chicago | COND | Only images labelled "CC0 Public Domain Designation" | api.artic.edu, no key | S |
| National Gallery of Art (US) | COND | CC0 only where NGA has designated it | Open dataset on GitHub | S |
| Smithsonian Open Access | COND | Only CC0-badged items; the rest needs written permission for commercial use | api.data.gov key | S |
| Rijksmuseum | COND | Public-domain items are free; in-copyright items are CC BY 4.0 (credit "Rijksmuseum") | Free key | P |
| NYPL Digital Collections | COND | "No known U.S. copyright restrictions" (not a warranty, US only); some partner scans reserve commercial use | Free, registration | S |
| Europeana | Per item | An aggregator: read the rights badge under each object | Free key | P |
| Biodiversity Heritage Library | COND | Mostly pre-1925 public domain (FREE); a CC BY-NC-SA subset is NO for commercial use; some items are fully in copyright | Free key | P |

---

## 6. Illustrations, icons, animations, backgrounds

| Source | Label | Terms that matter | Checked |
|---|---|---|---|
| **unDraw** | FREE | No competing service, no bundling into packs, no scraping, and no AI training without written permission | P |
| Open Peeps, Humaaans | FREE | CC0 | S |
| ManyPixels gallery | FREE | No packs, no competing product | S |
| Blush | FREE | No resale; not printed on merchandise as the product itself | S |
| DrawKit (free packs) | FREE | No redistribution as stand-alone files; explicit AI-training ban | P |
| Storyset (Freepik) | COND | Credit as its download panel gives it; the free tier can't go into paid ads or marketing without a paid plan; Editorial-tagged art is non-commercial | P |
| IconScout (free items) | CREDIT | Its own pages contradict each other; treat the credit as required and use the text its download popup gives | S |
| **Phosphor** | FREE | MIT. The house icon set (CLAUDE.md): one family per project, never hand-drawn paths | P |
| Tabler, Heroicons, Hugeicons free set (6,000+) | FREE | MIT | P |
| Iconify | Per set | Most sets are MIT or Apache; some are CC BY 4.0 (credit) | P |
| simple-icons (brand logos) | COND | CC0 covers the drawing, not the trademark: follow the brand's own guidelines and never imply endorsement; a few icons carry their own licence | P |
| **LottieFiles** free animations | FREE | Lottie Simple License; only files tagged free (many results are Pro); a modified file you redistribute keeps the same licence | P |
| Hero Patterns | CREDIT | CC BY 4.0: credit Steve Schoger | P |
| Haikei (generated shapes, waves, blobs) | FREE | Outputs free for personal and professional use; no competing generator | P |

---

## 7. Science and medical images

**For Adam's class decks this section is the start, not the limit: every section of this file
is in play** (Adam, 2026-09-24), photos, footage and GIFs, animations and AI included.
**Any licence is fine for them, linked in the speaker notes** (his rule:
`/office-docs` -> `references/teaching-decks.md`). The labels matter once a deck or figure goes
public: a posted resource, a video, anything paid. PEIR and BioRender restrict even teaching use.
For a labelled diagram none of these has, search Google Images in Claude-in-Chrome (method, filters
and the downloads that come back as HTML: `/jina-image-search` -> `references/api-details.md`).

| Source | Label | Terms that matter | Checked |
|---|---|---|---|
| **OpenStax A&P, 1st edition** (the figures in Commons' "Histology from CNX Anatomy & Physiology Textbook") | CREDIT | CC BY 4.0: credit OpenStax, commercial use fine. The deck default | P (OpenStax's own catalogue) |
| **OpenStax A&P 2e** | COND | **CC BY-NC-SA 4.0**: non-commercial and share-alike, so class yes, client or paid work never. Credit "Access for free at" the book's URL, plus author, title and publisher; the OpenStax name, logo and covers aren't under the CC licence | P (OpenStax's own catalogue) |
| **Servier Medical Art** | CREDIT | CC BY 4.0: "Images provided by Servier Medical Art (https://smart.servier.com/), licensed under CC BY 4.0"; don't imply Servier endorses you | P |
| **Blausen Medical** (on Wikimedia) | CREDIT | CC BY 3.0, per file page: credit, link the licence, say if changed | P |
| **Gray's Anatomy**, 1918 plates | FREE | Public domain; later editions and redrawn versions are copyrighted | P |
| **CDC Public Health Image Library** | FREE | Public domain by default, credit requested; some images are marked "Copyright Protected" | P |
| Berkshire Community College Bioscience Image Library (Flickr) | FREE | CC0 per the college's own OER blog; the Flickr page itself didn't load | S |
| NIH BioArt Source (NIAID) | Per item | "Public Domain" entries need no credit; others carry their own licence. Credit format: "[Collection]. (date). [Title]. NIAID NIH BioArt Source. bioart.niaid.nih.gov/bioart/###" | P |
| NCI Visuals Online | Per item | Public-domain images: credit "The Web site of the National Cancer Institute (https://www.cancer.gov)"; "Copyright Protected" images need the holder's permission | P |
| National Library of Medicine collections | Per item | Mostly public domain; read each record's Rights field | P |
| Bioicons | Per icon | CC0, CC BY or MIT per icon; CC BY icons need the author's credit | P |
| SciDraw (scidraw.io) | CREDIT | CC BY 4.0: cite the drawing and its author, with the DOI where given. Not the unrelated sci-draw.com | S |
| Michigan Histology (histology.medicine.umich.edu) | COND | CC BY-NC-SA 4.0: teaching only, share-alike. The separate Pathology "Virtual Slide Box" is now Michigan Medicine staff only | P |
| Digital Histology (digitalhistology.org) | COND | CC BY-NC-SA 4.0; explicitly bans "books for sale, subscription websites, product promotions" | P |
| PEIR Digital Library (UAB) | COND | Non-profit educational use only, and never "a substantial component in the curriculum" without UAB's written OK. Credit "© Copyright UAB Department of Pathology. All rights reserved." | P |
| BioRender (free plan) | COND | Unpublished teaching slides are covered; anything published (journal, thesis, textbook chapter, commercial) needs its paid publication licence | P |
| **Histology Guide** (histologyguide.com) | **NO** | All rights reserved: personal use of the site only, no copying images out; ask the owner (contact on its licence page) | P |
| Blue Histology (UWA) | Unverified | Its hostnames didn't resolve; secondary sources say non-commercial | S |

---

## 8. AI images and video

The label is what the terms say about using the **output** commercially. Local models need
PyTorch and a real graphics chip, so none run on the 2015 Mac: they're new-Mac options. Adam's
site workflow already uses Gemini stills and Veo clips for its paid-AI slots (`site-prospector`
media policy); Google's terms allow commercial use of both.

### Images, open models you run yourself

| Model | Label | Terms | Checked |
|---|---|---|---|
| FLUX.1 [schnell] | FREE | Apache-2.0 | P |
| FLUX.2 [klein] 4B (15 Jan 2026) | FREE | Apache-2.0 | P |
| Qwen-Image | FREE | Apache-2.0 | P |
| HiDream-I1 | FREE | MIT | P |
| FLUX.1 [dev], FLUX.1 Kontext [dev] | COND | The model licence is non-commercial, yet "You may use Output for any purpose (including for commercial purposes)", except training a rival model. Running the model itself for client work is the grey area: use schnell, klein 4B, Qwen-Image or HiDream for that. FLUX.2 [dev] and [klein] 9B are non-commercial too (their output clause wasn't checked) | P |
| SDXL | COND | CreativeML OpenRAIL++-M: outputs yours and commercial, inside its use-restriction list | P |
| Stable Diffusion 3.5 | COND | Stability AI Community License: free under $1M annual revenue; outputs yours | P |

### Images, hosted free plans

| Service | Label | Terms | Checked |
|---|---|---|---|
| **ChatGPT** image generation | FREE | OpenAI: "You own the Output", on every plan; outputs may not be unique | P |
| **Google Gemini app, ImageFX, Whisk** | FREE | Google's terms (effective 30 Jul 2026): "Some of our services allow you to generate original content. Google won't claim ownership over that content." No commercial ban in them; the ImageFX and Flow policy pages didn't load | P |
| **Ideogram** | FREE | "We do not claim any ownership rights in your User Output, and we do not restrict your ability to use User Output for your own purposes (including for commercial purposes)". Free images are public in its gallery | P |
| Bing Image Creator, Microsoft Designer | FREE | Terms updated March 2026: Microsoft "does not claim ownership" of Creations, and the word "commercial" doesn't appear; third-party rights in what it makes are yours to check | P |
| Adobe Firefly | COND | Commercial use allowed for non-beta features, but no IP indemnity without a paid plan | P (Adobe's FAQ) |
| Canva Magic Media | COND | Commercial use on every plan, but only inside a larger design, never resold on its own | S |
| Leonardo | **NO** | Free-plan outputs belong to Leonardo: ownership "will vest in us upon creation" | P |
| Recraft | **NO** | Free-plan images are public and owned by Recraft | P |
| Krea | **NO** | Free plan excludes commercial use, client work, monetised content, marketing and resale | P |
| Midjourney | n/a | No free tier since 2023 | P |

### Video

| Tool (free plan unless it's a model) | Label | Terms | Checked |
|---|---|---|---|
| **Google Veo** (Gemini app, Flow) | FREE | The same Google terms as above; Flow's own policy page didn't load. In use (PERM Tracker films, 2026-09-24): 720p clips, no visible watermark, about 2 to 3.5 s of believable physics with interacting objects, then morphs and camera jumps; a time-lapse (seasons at one window) held for 7 s. Realistic output needs YouTube's "AI use" label (trap 22) | P |
| **Wan 2.x** (model) | FREE | Apache-2.0: "We claim no rights over your generated contents" | P |
| **Mochi 1** (Genmo, model) | FREE | Apache-2.0 | P |
| OpenAI Sora | COND | You own the output; no protected characters, brands or real people without consent; free output is capped (about 480p, 10 s) | S |
| Adobe Firefly video | COND | Commercial use on the free allotment; no IP indemnity without a paid plan | P |
| CogVideoX-5B (model) | COND | Free commercial use after registering, up to 1,000,000 monthly users | P |
| LTX-Video (Lightricks, model) | COND | Free under $10M annual revenue (figure from secondary sources; its licence file didn't load) | S |
| HunyuanVideo (Tencent, model) | COND | The licence excludes the EU, UK and South Korea, for the model and its output | S |
| Runway, Pika, Luma Dream Machine, Kling, Hailuo (MiniMax) | **NO** | Free plans are personal or non-commercial only, most watermarked; commercial rights start on paid plans | P (Pika S) |

---

## 9. 3D (for WebGL in the HyperFrames kit through `tools/chrome-gl.sh`, or `@remotion/three` in the fallback)

| Source | Label | Notes | Checked |
|---|---|---|---|
| **Poly Haven** (HDRI lighting, textures, models) | FREE | CC0 | P |
| **ambientCG** (PBR textures, HDRIs, models) | FREE | CC0 | P |
| **Kenney 3D** packs | FREE | CC0 | P |
| **Quaternius** (low-poly packs) | FREE | CC0 | S |
| Smithsonian Open Access 3D | FREE | Only the ~244 items tagged CC0 | P |
| three.js, React Three Fiber, drei, postprocessing, `@remotion/three`, `@remotion/gsap` | FREE | MIT (npm, 2026-09-23) | P |
| HyperFrames' 27 3D catalogue blocks | FREE | Apache-2.0 (three.js vendored under MIT). Its iPhone/MacBook block ships `iphone.glb` / `macbook.glb` with no source or licence note | P |
| Sketchfab (600,000+ free models) | Per model | CC0 FREE; CC BY / BY-SA CREDIT (auto credit text); CC BY-NC and "Editorial" NO | P |
| NASA 3D Resources | CREDIT | Credit NASA; never imply NASA endorses the product | P |
| Khronos glTF-Sample-Assets | Per model | Read each model's README | P |
| Mixamo (Adobe; characters and animations) | COND | Royalty-free inside the finished video; never redistribute the files | S |
| Poly Pizza (10,700+) | Per model | Uploader picks the licence | S |
| Spline (free tier) | COND | Free export is watermarked; terms not fully read | S |

**Any label:** a CC0 model of a real branded product (an iPhone, a car with its badge, a licensed
character) frees the file, not the brand.

---

## 10. Engines and libraries

| Item | Label | Notes |
|---|---|---|
| Remotion | FREE up to 3 people | The fallback engine since 2026-09-23. Above 3 people: $25 per seat a month, or $0.01 per render with a $100 monthly minimum; Enterprise from $500 a month |
| HyperFrames | FREE | Apache-2.0; **the video engine since 2026-09-23** (kit: `references/hyperframes-video.md`); HeyGen credits only for its hosted cloud render |
| brag | FREE | MIT |
| GSAP | FREE | "GSAP is now 100% free for all users" (its own licence, not an open-source one) |
| OpenMontage | COND | AGPL-3.0: share-alike on its code. Picks Remotion or HyperFrames per video; 17 stock-footage adapters |
| Editframe | COND | Source-available, not open source. Free for 3 or fewer employees (commercial included, outputs yours); $49 a month for 4 to 10; cloud $99 a month plus $0.02 to $0.07 per rendered minute. Telemetry "cannot be disabled"; no forking. Renders in the browser (WebCodecs), from a CLI, or in its cloud |
| framecn | COND | MIT components, but built on `@editframe/elements` and `@editframe/react`, so Editframe's licence applies |
| Motion Canvas, Revideo | FREE | MIT. Motion Canvas's last release was Dec 2024; Revideo (its fork, built for rendering through an API) Jul 2026 |
| Manim | FREE | MIT. Maths and explainer animation, Python |
| Theatre.js | FREE | Apache-2.0. A timeline editor for web animation; quiet since 2024 |
| lottie-web, dotLottie players | FREE | MIT. Play After Effects animations exported as JSON (pair with LottieFiles, section 6) |
| Rive runtime | FREE | MIT; the Rive editor is a paid app |
| Diffusion Studio core | COND | MPL-2.0 (share-alike per file) |
| etro | COND | GPL-3.0 (share-alike) |
| motion.so (Mosaic AI Labs), Hera (hera.video) | Paid, hosted | AI "motion designer" apps: prompt in, video out. motion.so sells credits at $5 per 200, and its docs put 200 credits at "roughly 1-2 videos"; Hera publishes no pricing. Closed, so Claude can't drive them |

---

## 11. Traps (each one cost something to learn)

1. **A free download is not always free for a client**: Bensound's free licence excludes client
   work; ElevenLabs free *speech* is non-commercial while its free *music* is not.
2. **Content ID runs both ways**: Uppbeat registers its tracks (a client's upload gets claimed);
   ende.app, Josh Woodward and Scott Buckley forbid *you* from registering theirs.
3. **Credits have exact wording and placement** (Incompetech, ElevenLabs Music, Scott Buckley,
   Josh Woodward); "music by X" can fail the licence.
4. **A licence tag can hide a restriction**: read the model card text (VibeVoice), and the
   product-specific terms over the general ones (ElevenLabs Music).
5. **The local AI music model tools reach for first (MusicGen) is non-commercial.**
6. **The built-in Mac voices are personal-use only** by Apple's licence.
7. **Remotion's sound pack is mostly meme clips**; its 7 CC0 sounds are the clean ones.
8. **Aggregators license per item** (Freesound, OpenGameArt, Sketchfab, Free Music Archive,
   ccMixter, Chosic): the item's own page is the licence.
9. **Sites vanish**: FreePD, on nearly every "best free music" list, is closed.
10. **No stock licence clears people or logos in shot.** Pexels, Pixabay, NASA and ESA each say so
    in their own words; a recognisable face or storefront is your risk, not the platform's.
11. **"No known copyright restrictions" is not a licence** (Flickr Commons, NYPL), and museums
    license per item, never per collection.
12. **Free sites mix in paid and attribution items**: Videvo and Mazwai now sit inside Freepik,
    Videezy is per clip, Kaboompics tags some photos editorial-only, many LottieFiles results are Pro.
13. **Canva's free media only lives inside a Canva design**, and Storyset's free tier can't go into
    paid ads.
14. **Licences change**: Dareful went from CC0 to CC BY 4.0; Burst became Shopify's library.
15. **A CC0 logo file doesn't free the brand** (simple-icons), exactly like a CC0 model of an iPhone.
16. **API terms are part of the licence**: Pixabay requires 24-hour caching and bans mass
    downloads; Coverr, unDraw and DrawKit ban AI training.
17. **OpenStax A&P 2e is CC BY-NC-SA**, unlike its 1st edition (CC BY) and OpenStax's reputation:
    class yes, client or paid work no.
18. **Some AI free tiers own what you make** (Leonardo, Recraft), and nearly every AI video free
    tier bans commercial use (Runway, Pika, Luma, Kling, Hailuo).
19. **FLUX.1 [dev] splits the rights**: the model is non-commercial, the images it makes aren't.
    For client work run schnell, klein 4B, Qwen-Image or HiDream and skip the question.
20. **Teaching has its own catches**: PEIR bars building a curriculum on its images, BioRender's
    free plan stops at unpublished slides, and share-alike follows any edited figure you post.
21. **Two pages of one site can disagree about the same licence.** ende.app's song pages say
    "the one condition is attribution"; its licence page waives it. The licence page is the
    operative one, so read it before labelling a whole library from one track page.
22. **Free to use is not free to post unlabelled.** YouTube requires the "AI use" setting when AI makes
    realistic footage: creators "must disclose GenAI content that ... Generates a realistic scene that
    didn't actually occur" (YouTube Help, "Disclosing use of GenAI content", read 2026-09-24). A FREE Veo
    clip of a person at a window still needs the label; a clearly stylised or animated one doesn't.
