# Diagrams: which kind, how big, and the rules that keep them clean

Read before drawing any diagram, figure or schematic (a process, a timeline, an architecture, a
flow). Data charts are a different job: use the project's own chart components, or a plotting library.

Most of this came from the `diagram-design` skill (Cathryn Lavery, MIT,
github.com/cathrynlavery/diagram-design at 1a0b37ad): its type catalogue, routing table, budgets, connector
rules and geometry checker. The text floor and the phone rules on top are this skill's own.

## 1. Pick the medium first

| Kind of diagram | Use | Why |
|---|---|---|
| A step or process figure on a website | HTML and CSS | Real text at 14px+, reflows on a phone, the brand's own look, read in order by a screen reader |
| A timeline or window on a real date scale | HTML and CSS | Same scale across on a desk and down on a phone |
| A fixed-size figure: slide, PDF, social card, README image | SVG on a fixed canvas | The fixed canvas is the point; the connector rules and checker keep it clean |
| A dense graph (architecture, sequence, data model, dependencies) | SVG, with section 5's rules and `diagram-geometry.py` | HTML can draw a few hand-off lines; it can't route a dozen crossing connectors |
| Numbers over time or across categories | A chart, not a diagram (see the top of this file) | |

If a three-column table says the same thing, use the table.

## 2. Name what the reader must understand, then pick a pattern

When behaviour, state, enforcement or risk carries the meaning, choose ONE pattern; it sets what the
figure must contain and a tighter budget, and its nearest type sets the layout. A second pattern may
lend one element; past that, split into an overview and a detail.

| The reader must understand | Pattern | Must show | Budget | Nearest type |
|---|---|---|---|---|
| Many arrivals competing for limited capacity | Fan-in queue | Distinct sources, a queue with visible slots and a count, a labelled rate (`8/hour`), one bottleneck, admitted and deferred outcomes | 5 sources, 5 slots, 1 bottleneck, 2 outcomes | Data flow |
| The same questions, inputs, controls and outputs across stages | Stage framework | Ordered stages, one slot grid with stable labels, explicit empty slots, handoffs | 3-6 stages, 3-4 slot kinds, 20 cells, 2 lines a cell | Process |
| A loose conversation becoming a structured record | Input to artifact | A short source excerpt, the transformation, labelled fields, a provenance link, unknown fields shown | 4 exchanges, 6 fields, 3 provenance links | Data flow |
| Why two decisions differ and where they split | Paired traces | Rule-by-rule PASS / FAIL / SKIPPED / NOT REACHED, the first divergence | 2 traces, 3-6 rules, 12 status cells | Flowchart |
| Which routes cross a trust boundary and which are blocked | Paved road | Trust zones, permitted and forbidden paths, the privileged gate | 3 zones, 8 parts, 10 paths, 2 forbidden | Architecture |
| Which controls apply where they're enforced | Control catalog | Enforcement surfaces, the controls at each | 3-5 surfaces, 3-7 controls each, 24 in all | Layer stack |
| How defences cover each other's gaps and what risk remains | Compensating layers | One risk thread through every layer, the residual risk stated | 3-5 layers, 2 mitigations a layer | Layer stack |
| What a system is made of, each part citable | Traceable decomposition | Stable ids per block, parent links, one in/out pair per block at most | the tree's own caps, 9 nodes | Tree |
| One subject moving through phases, waits, retries and endings | Lifecycle map | 4-5 phases, wait and recovery states, terminal states | 9 states, 10 transitions | State machine |

A permit application is a lifecycle map: filing to decision, with waits (review), detours (a request for more
papers, an audit) and endings (approved, denied, withdrawn).

Anti-patterns that recur whatever the pattern: a "magic" sparkle between two boxes, capacity implied
only by box size, red alone meaning "bad", a typing or staged animation as the only readable copy, and
shrinking text to keep one canvas.

## 3. The 45 types, with each one's own limit

Every type also carries the universal budget in section 4.

| If you're showing | Type | Its own limit |
|---|---|---|
| Components and connections in one snapshot | Architecture | |
| Before and after topologies with a changes ledger | Architecture delta | 8 components, 10 relationships, 8 ledger entries |
| A legacy landscape by phase or department | IT current state | |
| Decision logic with branches | Flowchart | |
| Time-ordered messages between actors | Sequence | 5 lifelines, 1 fragment, 2 alt regions, nesting 1 |
| States, transitions and guards | State machine | |
| Entities, fields and relationships | ER / data model | 8 entities |
| Events placed in time | Timeline | |
| A cross-functional process with handoffs | Swimlane | 5 lanes |
| Two-axis positioning or priority | Quadrant | 12 items |
| Several entities scored on 3-5 criteria | Radar | 5 axes, 5 series, 1 focal |
| One series across cyclic categories | Polar | 8 categories, 1 series |
| A reinforcing cycle feeding a hub | Loop | |
| Hierarchy by containment or scope | Nested | 6 levels |
| Parent to children | Tree | depth 4 |
| Ownership, reporting and escalation | Org chart | depth 4, 12 nodes |
| Stacked levels of abstraction | Layer stack | 6 layers |
| An object's parts pulled apart on one axis | Exploded view | 5 parts, 5 levels, 1 focal |
| A floor or site seen from above at an angle | Axonometric plan | 8 tagged rooms, 40 boxes, 1 focal |
| Overlap between sets | Venn | 3 circles |
| A ranked hierarchy or conversion drop-off | Pyramid / funnel | 6 layers |
| Comparison across categories | Bar chart | 8 bars |
| A start total bridged to an end total | Waterfall | 8 bars with totals, 1 subtotal |
| Part of a whole, sizes being the story | Treemap | 8 cells |
| Values cross-tabulated, fill as value | Heatmap | |
| Trends, before-and-after (slope), distributions (ridgeline), rank moves (bump) | Line chart | 5 series |
| Tasks and phases on a calendar | Gantt | 12 tasks |
| Two variables' relationship; bubble and beeswarm variants | Scatter | 30 points |
| An end-to-end data stack on a cluster | High-level stack | |
| A multi-actor process with data handoffs | Process | |
| Storage tiers by quality and access | Medallion | |
| Who does what at each pipeline step | Data flow | |
| Sources to core to consumers | Integration map | |
| Permissions by role or component | Security matrix | |
| A quantity splitting and merging, width as amount | Sankey | 3 stages, 8 nodes, 12 flows |
| Causes of one effect, grouped (root cause) | Fishbone | 6 bones, 3 sub-causes each |
| A value chain against evolution | Wardley map | 9 components, 12 links, 2 movement arrows |
| Work in progress by state, with limits | Kanban | 5 columns, 12 cards, 4 a column |
| What a person does and feels across stages | User journey | 6 stages, 3 rows, 2 pain marks |
| What the customer sees against what the service hides | Service blueprint | 6 stages, 1 focal cell |
| Where software runs: zones, hosts, replicas, ports | Deployment | 3 zones, 6 nodes, 8 paths, 9 artifacts |
| What depends on what, with fan-in and cycles | Dependency graph | 9 nodes, 14 edges, 4 ranks, 1 cycle |
| Classes with operations and inheritance | UML class | 7 classes, 8 relationships, 5 members a box |
| A narrative backbone sliced into releases | Story map | 5 activities, 3 slices, 12 cards |
| Physical tables, types, keys and indexes | Database schema | 5 tables, 8 columns shown, 6 foreign keys |

If two types seem to fit, pick the one whose main axis carries the point.

## 4. The budget (per diagram)

| Limit | Value |
|---|---|
| Nodes | 9 |
| Arrows or transitions | 12 |
| Accented elements (the one colour that says "look here") | 2 |
| Callouts | 2 |
| Animation, if any | 8 steps, 12 marked items, 2 moving at once; the still frame must work alone |

Past any limit, split into an overview and a detail. **Our floor sits on top**: no visible text under
14px at its RENDERED size, so a cut that would shrink text is a cut that splits the figure instead. A
budget also costs clarity when labels are cut to one word, so cut nodes before you cut meaning.

Before drawing, run the remove test: can a node go, can two merge, can an arrow go because the layout
already says it, can a label go because colour or shape already says it?

## 5. Connector rules (SVG)

`diagram-geometry.py` checks rules 1, 3, 4 and 6 from the file; rules 2 and 5 are by eye.

1. **Right angles only.** Off-axis connectors are elbows with rounded bends (radius 8, 6 when tight); a
   straight line only when both ends share x or y. A connector leaves and enters each box at right angles
   to the edge, at least 8px from a corner. A segment running along a box's border hides behind its fill.
2. **A visible gap between label and line.** Every arrow label sits on an opaque mask 6 to 10px clear of
   its stroke, beside a vertical segment, never on the line.
3. **No stacked lines.** Parallel routes stay 12px apart for their whole length; a single crossing gets a
   small bridge (hop).
4. **Separate attach points.** N connectors on one edge of length L attach at `L * k / (N + 1)`, at least
   12px apart (8px on a box under 48px).
5. **No line behind a box it doesn't touch.** Reroute. Only when a cross-cutting box is genuinely
   unavoidable: dash the line, put the label at the visible end, no arrowhead on the passing box.
6. **No label under a later box.** Paint order is background, zones, arrows, labels, nodes, so a label
   mask that runs into a later node gets covered by its fill. A mask wholly inside a node is a badge and fine.

Draw arrows before boxes. Arrows are muted by default, the accent only on the headline path, dashed for
optional, return or async paths. One shape per meaning: two states that differ only in opacity will get
one caption even when they mean opposite things. A line and its
label share one coordinate. A gap in a series is a break, never a line through it.

## 6. Accessibility

For an SVG figure:

1. `<svg role="img" aria-labelledby="<slug>-title <slug>-desc">`.
2. `<title>` is the first child of `<svg>`, before `<defs>`.
3. Ids are prefixed per figure (`order-flow-title`), never a bare `title` or `desc`: two figures on one page
   would share an id and the second could be announced with the first's name.
4. `<title>` is the subject's short name, 60 characters or fewer.
5. `<desc>` says in one sentence what the figure shows: "An order moving from payment through packing to
   delivery, with the refund and backorder detours". Never narrate shapes ("five boxes in a row").
6. Decoration-only SVG (an icon beside a word) is `aria-hidden="true"`.

**Ours on top:** a screen reader hears only that one sentence, so the steps also appear as real text: an
ordered list beside or under the figure (it can be the phone layout), or the figure built in HTML in the
first place. In JSX, a `<title>` takes ONE child (`{`${label} `}` as one template literal, never
`{label}{" "}`, which threw React #418), and every SVG `<text>` and `<title>` carries a trailing space
inside it, or adjacent labels glue in the DOM text Google reads.

**WCAG 2.1 AA, as it applies to a figure in any medium:**
text 4.5:1 (3:1 at 18 pt or 14 pt bold); every line, arrow, connector and shape that carries meaning
3:1 against what's behind it (1.4.11); never colour alone, so a red and green pair also differs by
label, shape or pattern (1.4.1); labels as live text wherever the medium allows (1.4.5). On a slide or
in a Word or PDF file, the figure's alt text names it and says what it shows; a complex one gets the
longer description in the notes or the body text. Anything with motion pauses after five seconds and
never flashes.

## 7. Size and phones

SVG text scales with the viewBox: 13px in a 720-wide box drew at 5.5px in a 306px phone column. Two honest
answers, never a third:

- **Scroll it in its own box**: `min-width` equal to the viewBox width, inside a local `overflow-x: auto`
  wrapper (and inside any `overflow: hidden` ancestor, or it clips with no scrollbar). Release both under
  `@media print`.
- **Reflow it**: the phone gets the HTML or list form of the same content.

Measure what renders on screen: a label's real size is its font-size times the scale in `getScreenCTM()`, read at
each width.

Keep geometry on a 4px grid (origins, widths, gaps, padding); type sizes follow the type scale. Leave 40px
of margin inside the viewBox, plus room at the bottom for a legend strip. A legend is a strip under the
figure, never floating inside it. No vertical `writing-mode` text.

## 8. The checkers

```bash
# connectors and label masks, from the file (SVG or HTML; for a React page, the served HTML)
curl -s http://localhost:3000/some-page > /tmp/page.html
python3 "${CLAUDE_SKILL_DIR}/scripts/diagram-geometry.py" /tmp/page.html figure.svg

# colour tokens: every pair a figure uses, light and dark (dark inherits what it doesn't override)
S="${CLAUDE_SKILL_DIR}/scripts"
python3 "$S/token-contrast.py" --css src/app/globals.css \
  --check primary-text:background:text --check primary:background:non-text
python3 "$S/token-contrast.py" --pair '#1d8229' '#fafafa' --use text
```

`token-contrast.py` holds a colour used as both text and line to the text bar (4.5:1; non-text and large
text 3:1), flattens translucent colours over what they sit on before measuring, and fails on a value it
can't read (oklch, a missing `var()`) instead of passing it. Both exit 1 on any finding, and
both were tested with planted defects: a diagonal connector, a clipped label, a stacked pair and a corner port.
