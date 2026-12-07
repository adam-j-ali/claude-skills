# World kit: build the page out of the client's own world

Codified 2026-09-23 from the seafood build build, the first site Adam called
"actually amazing". Read at Phase 2, before the design brief. This file is the METHOD.
`signature-pieces.md` holds the seafood pieces as worked recipes; `motion-vocabulary.md`
holds the motion system. **Copying the seafood build's ropes, buoys and trap tags onto a lawn crew
is the exact failure this file exists to prevent.** Reuse the mechanisms, never the objects.

## Contents
1. The rule
2. The dig: where the objects come from
3. Roles to objects (examples, not assignments)
4. Drawing rules: things look like things
5. Visual-heavy by default
6. Built-in quotes
7. Pacing: full, exciting, never overwhelming
8. Interaction that answers a real question
9. Anti-template guardrails
10. What Adam called out, and what it means

---

## 1. The rule

Every device on the page that is not content (labels, scroll progress, section markers,
dividers, diagrams, counters, map markers, chat bubbles, loaders, the logo's placement)
is drawn as a **real object from the client's world**, recognizable at a glance, and it
**does a job**: it carries information, navigates, or responds to the visitor.

Two tests, both must pass:
- **Name test.** Say what real object the shape depicts. "A trap tag with a punched hole."
  "Rope with buoys." "A text message bubble." If the answer is "a rounded rectangle" or
  "a gradient blob", it is decoration. Cut it, or make it one of their objects.
- **Job test.** Say what it tells or does. The buoys are the section nav. The boat on the
  season rope is today's date. The claw shapes are drawn to weight. If it does nothing,
  it is decoration.

The fleet kit before this (service cards, stat bands, CTA bands, photo headers, a fade-up
on every section, a smooth-scroll library) passes neither test on its own. It is not
wrong, it is generic, and generic is what Adam could not put into words until he saw the
alternative: *"things actually look like things and not random shapes."*

## 2. The dig: where the objects come from

Walk these during Phase 1 research and write the inventory into the design brief (aim for
8 to 12 objects). Each line names where the seafood build's came from, as a worked example.

| Source | Ask | the seafood build |
|---|---|---|
| Logo and signage | letterforms, ornaments, silhouette | stencil lettering, compass stars, a ROUND badge |
| Gear | what they touch every working day | traps, trap tags, rope, buoys, the hose basket, the pot, a hammer and board |
| Place | what is in frame in their own photos | water, the dock, the bridge, the tide, a gravel lot, the resident heron |
| Process | the steps the product goes through | trap goes in, claw comes aboard, cooked, on ice, your table |
| Customer moment | how people buy and use it | a text message with name, order and day; a pound a person; cracking at home |
| Calendar | seasons, hours, deliveries, closures | season opens Oct 15; clams in on Fridays; cold fronts pause the boat |
| Numbers | the trade's own measures | claws per pound by grade; ounces per claw |
| Words | captions, video audio, review replies | "off the hill and into the water"; "a little household hammer"; "keep on moving forward" |

**Primary sources only.** The objects and words come from their photos, reels, captions,
posts and replies, not from what a seafood market "usually" has. The how-to video's audio
was transcribed to get Karri's actual method (`field-lessons.md`, the transcription entry).

## 3. Roles to objects (examples, not assignments)

A page needs the same ROLES every time. The OBJECT that fills each role is derived fresh.
The other columns are illustrations of the translation, written so the next build does
not reach for the seafood build's answers. Derive from the dig; never pick from this table.

| Role | the seafood build (seafood fishery) | Lawn crew (illustration) | Roofer (illustration) | Junk hauler (illustration) |
|---|---|---|---|---|
| Scroll progress + section nav | rope with buoys at each section | a mowing stripe that fills, stakes at sections | shingle courses laid as you scroll | the truck's route line with stops |
| Labels and eyebrows | trap tags with a punched hole | nursery plant tags | bundle wrapper labels | load tickets |
| Section seams | waterline, rope sag, dock planks, chart contour | turf edge, paver line | roof pitch, drip edge | tailgate edge |
| A diagram drawn to real measure | a pound of claws as N shapes sized by weight | yard size to mowing time | roof squares to bundles | cubic yards per truckload, drawn |
| A live, date-aware piece | season rope with the boat at today | growth by month, next service day | hurricane season window | pickup days this week |
| Order interaction | calculator that fills a text message | yard picker that fills a quote text | photo-first estimate request | "what's going" list that fills a text |
| Map | real county lines, drive times from 16 towns | service area, response time | area, permits office distance | dump site distances |
| Loading curtain | their badge and wordmark | their truck decal | their shield | their door magnet |

## 4. Drawing rules: things look like things

- **Build recognizable silhouettes from primitives or real data.** The claw is a capsule
  with a cream knuckle end and a black tip, clipped from ellipses. The map is real Census
  geometry. The bubble is a rounded rect with one flattened corner, like every messaging app.
  Freehand organic paths are still banned: they never survive being approximated.
- **If it implies a measure, it is drawn to that measure.** Claw AREA is proportional to
  weight, so a pound always covers the same area. A map is projected, never sketched. A
  timeline says whether it is a scale or a sequence (the seafood build's season line is a sequence of
  equal steps with the boat interpolated by date, and it says so by labelling every date).
- **Icons stay Phosphor. Brand logos come from the brand's own files**, in their real
  colors, rendered large and looked at before they ship (CLAUDE.md, primary-source rule).
- **The client's logo is used loose, never boxed.** Circle-mask a round badge, tilt it a few
  degrees, let it overlap a photo edge, give it a neutral drop shadow. A round mark in a
  square tile is the "boring and geometric" Adam called out. A square mark stays square.
- **Real colors, measured.** Objects take their real colors (rope tan, buoy coral and white,
  ice) only where the pair clears contrast on the surface it lands on. One accent, used as a
  fill. Text color is read from the surface, never guessed (`components.md`).
- **3D is for an object that is round or deep AND whose real details are sourced.** the seafood build's
  trap buoy became a lit WebGL object because its colours are painted on their boat beside the
  trap numbers; no photo showed a trap clearly, so there is no 3D trap. A depicted object takes
  its MEASURED colour (the buoy's crimson, #DC566E, sampled from two photos), while an icon of
  the same thing keeps the palette coral. Say plainly which parts are generic (the float's shape).
- **Everything interactive responds three times:** on hover (the tag swings once), on press
  (1px down), and with a result somewhere else (the tray redraws, the text message updates,
  the route draws). A control that only changes its own color feels dead.

## 5. Visual-heavy by default

Adam: *"always be visual heavy like pics and vids."* Measured on the seafood build: **44 images and
5 clips on one page**, and the most text-led section (the story) still carried a pinned
photo that changes with every entry.

- Every band carries a photograph, a clip, or a drawn object from the kit. A band of only
  text is a defect (`page-composition.md`).
- **Their own footage first.** Reels become short muted loops (5 to 6 s, 480 to 720 px
  wide, H.264 CRF 30 to 31, no audio track) that play only while on screen, over a real
  poster image so reduced motion and slow networks still get a picture.
- **Captions say what and when.** "Claws in the trays at the market, from our October 2025
  video." A dated caption is a fact; an undated one is decoration.
- Give each photo one job. The same frame may appear twice on a long page (band and story),
  never twice in view.

## 6. Built-in quotes

Quotes live **inside** the section they prove, not only in a reviews block:
- the owner's caption in the step it describes ("off the hill and into the water");
- her words under each cracking photo, transcribed from her own video;
- the storm quote in the timeline, attributed to the outlet and month;
- an owner reply excerpt under a customer review;
- a cooking tip on the product counter, from her answer to a Google review.

Verbatim, attributed, dated. An excerpt ends with an ellipsis and is asserted to be a
prefix of the real text at build time. Smart quotes are applied to OUR copy only; review
text is inserted after that pass and asserted byte-identical to the source.

## 7. Pacing: full, exciting, never overwhelming

Adam: *"all exciting to look at and full and not overwhelming, keeps me going."*
- **Every section has a different structure.** the seafood build ran: split hero with an arched clip;
  a rope timeline; a picker, a diagram and a dark calculator; a pinned sideways strip; tabs
  over price tags; a full-bleed drifting photo band; stats and a looping review rail; a text
  column beside a pinned photo; a film; map, tides and a photo; a form beside a live text
  bubble; an FAQ. No two neighbours share a skeleton.
- **One memorable moment per section**, one orchestrated entrance per page
  (`motion-vocabulary.md`). Nothing loops for attention.
- **Dark and light bands alternate**, each seam shaped by the world (water, rope sag, dock
  planks, chart contour). Never dark to dark (`page-composition.md`).
- **Depth sits behind interaction**: tabs, details, pickers, a calculator. The page reads
  short and still answers everything.
- **Copy is short, first person, and dated where it can go stale.** Prices carry the post
  date; last season's prices say "last season's".

## 8. Interaction that answers a real question

Every interactive piece on the seafood build answers something a customer actually asks:

| Question | Piece |
|---|---|
| Is it open right now? | status line computed in the business's time zone, today's row marked |
| When is the season, and how long until it opens? | season rope, boat at today, countdown |
| How big is a jumbo, and how many do I need? | grade picker, weight-true tray, people and serving calculator |
| How do I order? | the calculator and the form both fill their exact text-message format |
| How far is it from me? | map with real drive times from 16 towns and a drawn route |
| Will the road flood? | live tide predictions with the next high and low |

Find the equivalent questions in the dig (reviews and owner replies are where customers
ask them), and build the piece that answers each one with real data. A calculator that
invents numbers, or a map with a sketched outline, fails the truth discipline.

## 9. Anti-template guardrails

- **Write the device inventory before any markup.** If more than two of its objects match
  the previous build's, redo the dig: you are copying.
- **Reuse mechanisms, not skins.** The pin, the three-set loop, the observer-driven
  crossfade, the packer and the gates are mechanisms. The rope, tags and buoys are skins.
- **Different pieces per client, same bar.** The craft floor applies to every new device:
  4.5:1 text, 44px targets, keyboard operable, reduced motion honoured, no hover-only info.
- **Fill in the blanks the client did not mention.** Adam listed what he noticed, not
  everything that made it work. The unlisted parts (dated captions, surface-read colors,
  answer-first copy, the gates) are part of the standard, not optional extras.

## 10. What Adam called out, and what it means

From his messages on 2026-09-23, in his words where possible:

| He said | The underlying rule |
|---|---|
| "things actually look like things and not random shapes" | sections 1 and 4 |
| "the text bubbles, the wiggles" | the SMS preview bubble; tags that swing once on hover |
| "love the logo... cute and not all square and boring and geometric" | the logo used loose (section 4) |
| "love the theme like ropes and stuff" | a world kit, consistently applied |
| "the timeline nav thing on the side goes away for sideways scroll" | the rail steps aside over full-bleed bands |
| "love sideways scroll" | the pinned horizontal story strip |
| "the section that scrolls while pic stays and changes" | the sticky photo frame story |
| "the build in quotes" | section 6 |
| "the promo video not just being text but having vids that play and pics" | scene variety: the kit's formats menu (`hyperframes-video.md`); the seafood build promo itself was built in Remotion (`remotion-video.md`, "Promo from the business's own footage") |
| "the way it auto fills txts" | order pieces that write the client's own message format |
| "the animations, the layout, the tracking, the consistency" | `motion-vocabulary.md`, the rail, the token system |
| "exciting... full and not overwhelming" | section 7 |

Reference implementation: `~/money/seafood-demo/` (`src/template.html`,
`src/styles.css`, `src/app.js`, `build/*.py`) and the single file
`~/site/seafood-demo.html`.
