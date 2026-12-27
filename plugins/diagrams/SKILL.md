---
name: diagrams
description: >
  Plan, draw and check a diagram, figure or schematic for any medium: a website or app page, a slide, a Word or PDF
  document, a poster, a README. Use whenever the user asks for a diagram, flowchart, process or step figure, timeline
  graphic, swimlane, sequence diagram, state machine or lifecycle, architecture or system diagram, data flow, org chart,
  decision tree, journey map, "a picture of how X works", "draw the steps", or wants an existing diagram fixed
  (overlapping lines, unreadable labels, cramped boxes, bad on a phone). Picks HTML or SVG, the right one of 45 diagram
  types, holds a 9-box budget and a 14px text floor, and runs the connector and contrast checkers. NOT for data charts
  (bars, lines, scatter): those are charts.
---

<references_contract>
Read `references/diagrams.md` in full before planning. It holds the catalogue, the budgets, the connector rules, the
accessibility rules and the checker commands. This file only puts the work in order.

`LICENSE-diagram-design.txt` is the MIT notice of the skill the catalogue and the geometry checker came from.
</references_contract>

<objective>
Make a diagram that answers one question at a glance and still reads on a phone: name what the reader must understand,
pick the type that fits, keep inside the budget, route the lines cleanly, and check it. Text is 14px or more at its
rendered size, the steps are also given as real text, and the figure uses the project's own look.
</objective>

<process>

<phase name="1_plan">
State the plan in one short message before drawing: the medium (section 1: HTML for a step or date figure on a site, SVG
for a dense graph or a fixed canvas), the pattern if behaviour matters (section 2), the type (section 3), and anything the
budget (section 4) forces out or splits into an overview and a detail. If a table says the same thing, propose the table.
</phase>

<phase name="2_draw">
Build it in the project's own components and tokens. For SVG, follow the six connector rules (section 5) and the
accessibility contract (section 6). Give the steps as real text too. Size for phones (section 7): scroll the figure in its
own box, or reflow it.
</phase>

<phase name="3_check">
Run `scripts/diagram-geometry.py` on the file or the served HTML, and `scripts/token-contrast.py` on every colour pair the
figure uses, light and dark. Then look at it rendered, at a phone width and a desk width, and in dark mode where the site
has one. A checker that reports nothing is a claim about the checker: if you changed how a figure is built, probe it with
a deliberately broken copy first.
</phase>

</process>

<success_criteria>
- [ ] Plan stated: medium, pattern (if any), type, cuts
- [ ] Within the budget, or split into an overview and a detail
- [ ] No visible text under 14px at its rendered size, at a phone width
- [ ] The steps exist as real text as well as in the picture
- [ ] WCAG 2.1 AA (section 6): text 4.5:1, meaningful lines and shapes 3:1, never colour alone, alt text or `<title>`/`<desc>` that says what it shows
- [ ] `diagram-geometry.py` and `token-contrast.py` clean (exit 0), and the figure seen rendered
</success_criteria>
