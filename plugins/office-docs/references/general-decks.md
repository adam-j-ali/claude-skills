# General decks: from a document, from a template, restyled, with motion or narration

Most of the method is taken from ppt-master (github.com/hugohe3/ppt-master, MIT). Six scripts adapt its code and say so in their headers; the licence
is `scripts/LICENSE-ppt-master.txt`. Its core, an SVG-to-PowerPoint compiler of about 57,000 lines,
wasn't taken: python-pptx already writes native, editable objects here.

## Route

| Task | Do this | Script |
|---|---|---|
| A deck from a document or brief | Plan (section 1), then build with python-pptx (section 2) | `markitdown` to read the source |
| Fill a template | Inventory, page plan, fill (section 3) | `pptx-template-fill.py` |
| Change colours or fonts only | Report, then apply (section 4) | `pptx-restyle.py` |
| Same words, better layout | Rebuild, then prove nothing was lost (section 4) | `pptx-text-ledger.py` |
| Transitions, builds, Morph, a kiosk loop | Only when asked (section 5) | `pptx-motion.py` |
| Narration and auto-advance | Notes, audio, embed (section 6) | `notes-to-audio.py`, `pptx-motion.py audio` |

Every script writes a NEW file and refuses to overwrite its input.

## 1. Plan before building

**Read the source.** `python -m markitdown file.docx` (also .pdf, .pptx, .xlsx) gives Markdown. It
puts a Word table's header row into the body under an empty header, so read tables as data, not as
labelled columns. For a long source, read its headings first and then only the sections the deck uses.

**Answer six questions first** (ppt-master's communication contract):

| Question | Why it matters |
|---|---|
| Who is the audience, and what do they already know? | Sets vocabulary and how much to explain |
| What must the deck do? | Each purpose adds slides the outline must have (below) |
| What should change for them afterwards? | The test the last slide must pass |
| What one message must land if little else does? | The cover hook and the closing slide |
| Presented live, read alone, or recorded? | Sets density, notes and motion |
| What happens to the file afterwards (review, archive, reuse)? | Decides whether detail lives on slides or in notes |

| Purpose | The outline must include |
|---|---|
| Inform | The facts, and why each matters |
| Explain | The mechanism or cause, traceable step by step |
| Persuade | The claim, the evidence, and the real objections |
| Decide | The ask, the options, the criteria, the trade-offs, the cost of waiting |
| Teach | Prerequisites, a sequence, a worked example, a check |
| Report | Baseline, progress, variance, risk, owners |
| Hand off | Context, decisions, status, owners, open items |

**Pick a reading mode.** The same source makes different decks: slide count, density, notes and font
size all change together.

| Mode | Slides carry | Starting body size (13.33 x 7.5 in slide) | Notes carry |
|---|---|---|---|
| Read alone (sent, reviewed, archived) | Full sentences, tables, needed detail; fewer, fuller slides | 15 pt | Context only |
| Balanced (most business decks) | One claim plus its evidence | 18 pt | Interpretation and transitions |
| Presented (room, screen, recorded) | One claim, a big visual or number; more, sparser slides | 24 pt | The explanation the slide leaves out |

(ppt-master's 20 / 24 / 32 px on its 1280 px canvas, where 1 px equals 0.75 pt.)

**Write the roster: one message per slide.** Tag each slide *anchor* (cover, section, ending),
*dense* (the normal case) or *breathing* (a deliberate pause that stands on its own). Then read the
neighbours: a long run of same-density, same-layout slides needs a reason; each section should move
from framework to evidence to judgment.
- The cover gets one concrete hook from the source's strongest number, claim or moment.
- The closing slide states the takeaway or the ask. Never a bare "Thank you" or a repeat of the cover,
  and no invented closing slide when the source doesn't close.
- Reshape the structure freely and keep the facts fixed: no number or claim the source doesn't
  contain. Label any illustrative figure as illustrative.

**Choose each object by what the information is:**

| The content is | Build it as |
|---|---|
| Values that set a mark's length, height, position or angle | A native chart (dates that set a bar's position make a Gantt chart) |
| Facts addressed by a row header and a column header | A native table |
| Order, grouping, cause, parts of a whole | Shapes and connectors |
| A real subject, place, product or scene | A photo |
| Genuinely parallel or ordered items | Bullets; otherwise prose |

Show the roster (one line per slide) before building when the source is long or the brief is open.
Ask one plain question per open item.

## 2. Build native and editable

- **python-pptx, one build script per deck, each slide written by hand in it.** No loop that stamps one
  layout over every message: ppt-master forbids generated pages for the same reason, it removes the
  cross-slide judgment that makes a deck read as designed. Vary layouts by the roster's rhythm.
- **Everything stays editable.** Text in text boxes, charts through `CategoryChartData`, tables
  through `add_table`, diagrams from shapes and connectors. Three traps break a
  chart in PowerPoint: never set a pie or doughnut label position, set every chart's font size, and turn off the
  title on a single series.
  A picture of a chart, or a whole slide rendered as an image, can't
  be edited; use that only when the user asks for picture slides.
- **A diagram on a slide** follows the `diagrams` skill where it's installed: pick the type
  for the question, keep to 9 boxes, 12 arrows and 2 accents (split into an overview and a detail
  past that), right-angle connectors with their own attach points, labels clear of every line.
- **Charts tell one thing.** Marks come from the data on one scale; bars start at zero; label values
  directly when they fit instead of a legend; keep the accent colour for the point that matters.
- **Name every shape you'll touch again** (`shape.name = "Visits chart"`). Builds, Morph pairs and
  template fills find shapes by name.
- **Fonts.** Stay on faces Office ships everywhere (Arial, Calibri, Cambria, Georgia, Segoe UI,
  Times New Roman, Verdana). `pptx-restyle.py report` lists any other face in use. Measure text in the
  font the deck actually uses (`pptx-geometry.md`).

## 3. Fill a template

```bash
pptx-template-fill.py template.pptx --inventory          # every slide's shapes, names, placeholders, text
pptx-template-fill.py template.pptx plan.json --dry-run  # resolve every key, write nothing
pptx-template-fill.py template.pptx plan.json -o filled.pptx
```

The plan lists the output slides in order; each names its template slide (`"from"`). A template
slide may be used twice (the copy gets its own charts and notes page), moved, or left out.

```json
{"slides": [
  {"from": 1, "text": {"ph:title": "Library visits rose every month", "ph:subTitle": "Spring term"}},
  {"from": 2, "text": {"ph:title": "What drove it",
                       "ph:body": ["Study rooms were full", {"text": "Rooms 2.14 and 3.02 first", "level": 1}]},
   "notes": "The study rooms drove most of the rise."},
  {"from": 2, "text": {"ph:title": "What we ask", "ph:body": ["Open two more rooms before autumn"]}},
  {"from": 3, "table": {"Facts table": [["Room", "Visits"], ["2.14", "640"]]},
   "image": {"Hero picture": "photos/rooms.jpg"}, "drop": ["Logo strip"]}
]}
```

- **Read the template as a slide library.** A layout encodes a shape of argument (hero
  statement, claim plus detail, comparison, sequence, metric row, dense explanation). Match each
  message to the slide that already has its shape; drop content or a slide before forcing a fit.
- **Size the new text to the slot itself.** The script warns when new text is much longer than
  the slot's own. Fix in this order: rewrite shorter, split across another slide, choose a bigger
  layout. Shrinking type comes last and never deck-wide.
- **Drop an unused slot whole** (`"drop"` the shape or its group); an emptied shape still shows "Click
  to add text" while editing. Leftover template text (lorem ipsum, "Your name here", "Click to add")
  makes the script refuse to write.
- **A copy inherits its template slide's notes.** The script warns; give each slide its own `"notes"`
  or `"notes": ""`.
- **The receipt is read from the written file.** "Untouched" means byte-identical to the template.
  A job that only adds notes, narration or transitions should leave every slide's visible content alone.
- **Pictures are cropped in pixels to fit the frame.** A PowerPoint crop is avoided (`pptx-geometry.md`:
  a crop makes PDF overlap checks report the uncropped box).
- **What it won't do.** Edit chart data (after filling, use python-pptx `chart.replace_data` only when
  the categories and series match, else rebuild the chart); create layouts or masters; keep sections or
  custom shows after the order changes (it removes them and says so); drop a slide another slide
  links to (it refuses).

## 4. Restyle: two different jobs

Ask which one the user means when it isn't clear.

**Colours and fonts, layout unchanged.**

```bash
pptx-restyle.py report deck.pptx
pptx-restyle.py apply deck.pptx -o restyled.pptx --theme-color accent1=1F6FEB \
    --major-font Georgia --minor-font Calibri --map-color 4472C4=0B5394 --map-font "Comic Sans MS=Calibri"
```

- A colour or font set directly on a shape overrides the theme, so changing a theme slot leaves it
  alone. `report` lists the literal ones; `--map-color` and `--map-font` change them.
- A map that matches nothing fails the run, because a typo in a map is the classic silent no-op.
- The script checks every slide's text is identical before and after.

**Same words, better layout** (ppt-master's "beautify"). Rebuild the deck with python-pptx, content
frozen: every string verbatim, the same words emphasised, one new slide per old slide in the same
order, no page chrome the source lacked, charts and tables rebuilt from their own data. Take the body
size from `report`'s most common run size; the master's level-1 default usually reads too large. Then:

```bash
pptx-text-ledger.py old.pptx new.pptx --no-additions     # exit 1 on any missing or added text
```

If the user wants slides merged, split or reordered, that's a new deck built from the old one (section 1),
read with `markitdown`.

## 5. Motion, only when asked

Default: static slides, no transitions, no builds. A build firing on every slide is a tell of a
generated deck.

| Between these slides | Use |
|---|---|
| An ordinary continuation | `fade` (0.4 s), or nothing |
| A directional step, timeline or layer | `push`, `wipe`, `cover` or `uncover` with a direction (`--dir l`) |
| The same object moves, grows or changes | `morph`, with the object paired (below) |
| A section opening or key reveal | `split`, `reveal` or `shape`, used sparingly |

```bash
pptx-motion.py transition deck.pptx -o out.pptx --effect fade [--slides 2-5] [--duration 0.4]
pptx-motion.py build out.pptx -o out2.pptx --slide 3 --shapes "Chart,Takeaway" --effect fade --start on-click
pptx-motion.py morph out2.pptx -o out3.pptx --pair "4:Hero=5:Hero" --key hero
pptx-motion.py kiosk out3.pptx -o out4.pptx              # loops and ignores clicks; every slide needs a timer
pptx-motion.py show out4.pptx                            # read back what each slide does
```

- **Builds reveal whole shapes in reading order**: on click for a live talk, after-previous for a
  narrated or kiosk deck. For paragraph-by-paragraph builds, use PowerPoint's own Animation pane.
- **Morph is two static slides.** Author both states with the same object, then pair them: the script
  gives both shapes the key's name behind a double exclamation mark, Microsoft's convention for forcing
  the match, and sets Morph on the second.
- **Newer effects carry a fallback.** Effects PowerPoint added after 2007 (vortex, curtains, morph)
  are written with a fade for older readers, as PowerPoint writes them.
- **Timers and kiosks meet WCAG 2.1 AA too.** Slides that advance on a timer give
  readers a time limit (2.2.1): keep clicks on, or use kiosk only for a display nobody has to read in
  time. No effect flashes more than three times a second (2.3.1).

## 6. Speaker notes and narration

**Notes are what will be said, word for word.**
- 2 to 5 natural sentences on a content slide, 1 or 2 on a cover or section slide; write a transition
  as a full sentence.
- No labels, brackets, durations or bullet marks: a voice reads them aloud.
- Write numbers and symbols the way they should sound ("forty three percent", "twelve hundred").
- Cover every claim on the slide, in reading order, and add nothing the slide or source can't support.

```bash
notes-to-audio.py deck.pptx --check                                # words per slide; flags empty notes and labels
notes-to-audio.py deck.pptx --out audio --voice en-US-AndrewNeural # online, MP3 plus SRT subtitles
notes-to-audio.py deck.pptx --out audio --engine say --voice Samantha   # offline Mac voice, M4A, no subtitles
pptx-motion.py audio deck.pptx -o narrated.pptx --audio-dir audio
```

- **An HTTP 403 from edge-tts** usually means the installed version is older than the service accepts. Updating it is
  an install, so ask first. `--engine say` is the offline fallback on a Mac.
- **Timing.** Each clip starts `max(0, 0.8 s - transition length)` into its slide and the slide
  advances after start + clip + 0.5 s (`--start-floor`, `--padding`). Clicks still advance unless
  `--no-click`. Re-running replaces the earlier narration.
- **An auto-advancing slide can't wait for a click**, so `audio` refuses slides with on-click builds;
  rebuild them with `--start after-previous`.
- **Narration needs a text equivalent** (WCAG 1.2.1, 1.2.2): the notes are the transcript, so keep
  them word for word; an exported video carries the SRT from edge-tts as captions. The `say` route
  makes no subtitles, so build an SRT from the notes and clip lengths before handing a video over.
- **Video.** PowerPoint: File > Export > Create a Video, "Use Recorded Timings and Narrations".
  Not tested by this skill. ppt-master reports that Mac PowerPoint's movie export drops animation effects
  (citing Microsoft) and that the MP4 may leave out transition sounds.

## 7. Verify

- `pptx-validate.py`: package problems, slide child order, duplicate shape
  ids, animation or audio cues aimed at missing shapes, and undeclared compatibility prefixes. Each
  check was tested with a planted defect.
- `pptx-motion.py show`, then `pptx-text-ledger.py` when content had to stay the same.
- `pptx-render-check.py` for overflow, or a PDF exported
  from PowerPoint itself.
- Look at every slide at full size.
- `a11y-check.py deck.pptx --pdf <PowerPoint's own PDF>`: WCAG 2.1 AA (titles, alt text, reading
  order, captions, links, language, contrast). It can't judge whether alt text is right, so read that yourself.
- Playback in PowerPoint itself can't be tested from a script. Say so when handing a motion or narration deck over.
