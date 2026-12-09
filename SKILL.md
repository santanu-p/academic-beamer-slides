---
name: academic-beamer-slides
description: Use this skill when a user wants slides or a talk for research or academic work - a conference or seminar presentation, thesis/dissertation defence, journal club, lecture or teaching session, lab/group meeting, grant or progress review, or presenting a paper, findings, or data to professors, researchers, students, or a general audience - even if they never say "Beamer" or "LaTeX", or just say "slides", "deck", "talk", or "presentation" about their research. Also use it to improve, redesign, or extend an existing academic deck. Do not use it for corporate/sales pitch decks, marketing or awareness presentations, school projects, social slideshows, academic posters, or writing papers/documents in LaTeX.
license: MIT
compatibility: Requires a LaTeX toolchain (pdflatex/xelatex/lualatex, ideally TeX Live) and Python 3.10+ for bundled scripts. Works in Claude Code, Codex, Copilot/VS Code, Gemini CLI, Antigravity, and other Agent Skills clients.
metadata:
  version: "1.23.0"
  domain: academic-presentation
  output: latex-beamer
allowed-tools: Bash(pdflatex:*) Bash(xelatex:*) Bash(lualatex:*) Bash(biber:*) Bash(bibtex:*) Bash(pdftoppm:*) Bash(pdffonts:*) Bash(pdftotext:*) Bash(pdfimages:*) Bash(pdfinfo:*) Bash(python:*) Bash(python3:*) Read Write Edit
---

# Academic Beamer Slides

Create academic decks that look designed, read clearly from the back row, and
survive a professor's questions. Academic decks are NOT corporate decks:
evidence, derivations, and precise figures carry the argument; decoration
never does.

## Non-negotiables

1. **One idea per slide.** If a slide has two ideas, split it.
2. **Titles are assertions, not labels.** Bad: "Results" Good: "Doping raises $T_c$ by 18 K - but only in the underdoped regime". Reading only the titles in sequence must tell the whole story.
3. **Visual first impression wins.** 16:9, a named palette, consistent
   fonts, generous white space (content fills 65-85% of the frame). Never use a stock Beamer theme unmodified.
4. **No AI-slop visuals.** No cartoon/SVG-looking plots, no 3D charts, no
   chartjunk, no lorem ipsum, no invented data, numbers, or citations.
5. **Zero unresolved compile errors.** Check the log. Fix overfull boxes that
   push content into margins; do not ship a deck you have not compiled/rendered
   and visually inspected.
6. **Every claim traces to a source** recorded in `CONTENT_INDEX.md`.

## Modes - route the request first (v1.17)

| The user wants… | Mode | What happens |
|---|---|---|
| A new deck | **create** | The 10-step workflow below |
| Feedback on an existing deck, no edits | **review** | Read-only: run the five QA passes (references/08) on the rendered PDF, report findings + `check_deck.py` score; change nothing |
| "Attack my talk" / defence prep | **devils-advocate** | Hostile-question pass: generate the hardest questions per slide and build/refresh the question appendix (references/17) |
| A paper turned into slides | **paper-to-deck** | references/16 pipeline, then create |
| Small fixes to a deck this skill built | **revise** | Edit `slides.tex` / `sections/*.tex`, recompile with `build_deck.py`, re-run `check_deck.py` + `render_check.py` on changed pages |

## Workflow - follow in order, do not skip to writing .tex

### Step 0 - Triage (ask only what is missing, in one batch)

**Multi-user first (`references/15-multi-user-profiles.md`):** this skill
serves many different users. Nothing personal is baked in - field,
institution/branding, bibliography style, deliverables, exemplar taste, and
code/media needs ALL depend on the individual user. At first use, run the
profile intake and save `USER_PROFILE.yaml` (from
`assets/USER_PROFILE.template.yaml`) in THAT user's profile folder; on later
decks load their profile and confirm only changes. Never reuse another
user's profile, logo, or exemplar. Resolution order: this deck's explicit
instructions > `DECK_CONFIG.yaml` > user profile > field defaults > skill
defaults.

Scaffold the deck directory right at triage (use `python` on Windows if `python3` resolves to the Store stub; add `--skip-existing` if planning files already exist):

```bash
python scripts/init_deck.py --title "<Title>" --audience expert --minutes 15 --palette royal --out ./my-deck
```

Collect / infer, and record ALL of it in `DECK_CONFIG.yaml` (from
`assets/DECK_CONFIG.template.yaml`) - the config is obeyed for the whole
project: (a) topic + central question, (b) audience level - see
`references/02-audience-and-narrative.md`, (c) talk length / slide budget,
(d) **field profile** (`references/09-field-profiles.md`), (e) **institution
branding** - logo, official colours, mandated template (`references/10`),
(f) **bibliography style** (`references/11`), (g) **deliverables** - PDF,
source, speaker-notes PDF, handout (`references/12`), (h) an **exemplar deck**
the user admires, if any (`references/13`), (i) **code slides / animation /
video** needs (`references/14`), (j) source documents provided,
(k) must-include / must-exclude content, (l) deadline.

Ask for branding files, the exemplar, and code/media needs ONCE, in this
batch. If the user gave documents, proceed. If they gave only a topic, say
what sources you will gather and proceed - do not stall. Defaults when
unanswered: no mandated template, numeric BibLaTeX, PDF + source + notes,
no exemplar, no code.

Default if unspecified: 12-15 min talk, 12-16 content slides + title +
references + appendix, expert-mixed audience, 16:9, XeLaTeX, English.

### Step 1 - Ingest sources and build the index

Read ALL provided material first (papers, thesis chapters, data, figures,
notes, code). Then gather supplementary material only where it is relevant:
foundational papers, definitions, comparison data, standard diagrams of the
method. Never pad with tangential literature.

**If the main source is a paper PDF** ("turn my paper into slides"), load
`references/16-paper-to-deck.md` and run
`scripts/extract_figures.py paper.pdf <deck-dir>` before indexing - the
pipeline there governs figure reuse, section-to-slide mapping, and what
never crosses over from paper to deck.

Create `CONTENT_INDEX.md` from `assets/CONTENT_INDEX.template.md`:

- One row per source: id, type, location, pages/sections used, key results,
  figures/tables/equations worth reusing, licence/attribution, trust level.
- One section per topic cluster: what is covered, how much material exists
  (thin / adequate / rich), gaps, and which slide(s) it will feed.
- Update the index every time a source is added or dropped. It is the single
  source of truth for provenance - if it is not in the index, it does not go
  on a slide.

### Step 2 - Slide plan v1, then iterate v2, v3...

Write `SLIDE_PLAN.md` from `assets/SLIDE_PLAN.template.md` before any LaTeX:

- For each slide: number, assertion title, one idea, content type
  (text/equation/plot/table/TikZ/photo), source ids from the index, time.
- **Plan-validate-execute:** before building, validate the plan against the
  index (the source of truth): run `python scripts/check_deck.py ./my-deck --plan-only`
  - it cross-checks every source ID cited in SLIDE_PLAN.md against
  CONTENT_INDEX.md and flags unknown IDs. Fix the plan and re-validate
  until it passes; only then write LaTeX. List uncovered topics explicitly.
- Version it: v1 = full coverage draft, v2 = narrative tightening + audience
  calibration, v3 = design/density polish. Keep a short changelog per version.
  Stop iterating when coverage is complete, no slide carries two ideas, and
  the title sequence reads as a coherent argument - then tell the user which
  version you are building and what changed since v1.

Get user approval of the plan if they are in the loop and the talk is >10
slides. For a direct "just build it" request, build from the latest plan.

### Step 3 - Calibrate for audience

Load `references/02-audience-and-narrative.md` and
`references/07-equations-and-theory.md`.

- **Professors / researchers / specialists:** equations are welcome, with a
  one-line plain-language gloss under each key derivation; include methods
  detail, error bars, assumptions, limitations, and backup/appendix slides
  for derivations and robustness checks.
- **Mixed academic (department seminar, journal club):** core equations only,
  intuition first, derivation in appendix.
- **General / interdisciplinary / outreach:** no derivations, at most one
  iconic equation shown as an image of an idea; replace formalism with
  analogy, scale, story, and striking visuals; define every term; end with
  why the field matters and how to enter it.

Structure (from the classic 10-15 min scientific talk format):
Introduction = funnel + mystery box (broad field -> gap -> your precise
question, made unmissable) in ~20% of slides. Body = design/methods ->
data/results (worked out FIRST when planning) -> interpretation.
Close = conclusions that answer the opening question, takeaways, outlook,
acknowledgements, references.

### Step 4 - Choose the design system BEFORE writing content slides

Load `references/06-design-system-colors-fonts.md` when you reach this step.
Act as a designer here. Defaults (deviate only for branding/exemplar/field
reasons, and record why in the config):

- **Palette: one of the four approved WHITE-background palettes**
  (reference 06): `royal` (default), `plum`, `forest`, or `coral` - set
  `\acadpalette` in the template and record the choice in DECK_CONFIG.
  Derive from the institution's colours when branding applies. Define
  semantically - `Primary, Accent, Alert, Muted, Ink, Paper, BoxFill` -
  never hard-code raw colours slide-by-slide. (The pre-v1.8 muted
  palettes were retired after human review judged them flat.)
- **Font: Fira Sans** (fallback: the template's sans). Max 2 families.
  Never shrink text to fit - split or redesign the slide.
- Start from `assets/beamer-template/main.tex` (16:9, custom frametitle +
  footline, no navigation symbols).
- **Density and rhythm (v1.6, reference 06 pattern library):** content
  slides fill 65-85% of the frame; hero figures are >=0.9\textwidth wide;
  a visual beat (divider, stat slide, hero figure, diagram) lands at least
  every 4 content slides. "Clean but sparse" failed human review in
  benchmark iteration-1 - design to the density targets, then verify in Step 9
  with `scripts/render_check.py` and a rendered contact sheet. A clean lint
  score from `check_deck.py` never substitutes for inspecting the render -
  v1.18's example scored 96 with three clipped pages.

### Step 5 - Build figures (plots) as first-class citizens

Load `references/03-plots-and-figures.md` BEFORE making any plot - placement,
size, caption, and spoken line are decided per figure there. Core rule:
re-plot data in the deck style as vector PDF; never paste screenshots or
default-styled charts.

### Step 6 - Tables: shell first, content second

Load `references/04-tables.md` when a slide needs a table. Core rule: the
shell (purpose, columns, widths, booktabs rules, one highlight) is designed
and written down before any cell content exists.

### Step 7 - Callout boxes and TikZ on most content slides

Load `references/05-tikz-and-callout-boxes.md` when adding boxes or diagrams.
Core rules: boxes vary by function (Key Idea / Definition / Equation /
Result / Warning / Question), max 2 per slide; every TikZ arrow must have a
meaning and the diagram must pass the science/logic check in that file.

### Step 8 - Write the deck

- Edit `slides.tex` (scaffolded by `init_deck.py` in Step 0); keep
  `main.tex`, `notes.tex`, and `handout.tex` as thin wrappers that
  `\input{slides}` so all deliverables stay in sync, and split long decks
  into `sections/*.tex` via `\input`.
- Use `figures/matplotlib_beamer.py` (`use_beamer_style()`) and
  `figures/pgfplots_style.tex` (`acadplot` / `acadplot box`) so plots
  automatically follow the configured palette and height budget.
- Assertion titles, ragged-right, short phrases over sentences, speaker
  notes with `\note{}` for every slide (what to say, transition, timing,
  likely question) unless the user opted out.
- Citations on the slide where the claim appears (short form) + full
  references slide; uncomment BibLaTeX in `slides.tex` when `refs.bib` has entries.
- Backup slides after `\appendix` - derivations, extra plots, robustness,
  definitions the audience may challenge you on.

### Step 9 - Compile, inspect, revise

```bash
python scripts/check_deck.py ./my-deck --min-score 90   # static checks + plan cross-check
python scripts/time_deck.py ./my-deck                   # rehearsal timing budget
python scripts/build_deck.py ./my-deck --variants pdf,notes,handout
# build_deck.py reads DECK_CONFIG.yaml, runs 2+ passes (and biber when needed),
# renders QA pages to build/pages/, and zips a clean source bundle.
python scripts/render_check.py ./my-deck                # Type 3 gate, footline collisions, ink %, contact sheet
```

**Validation loop - repeat until clean, do not ship on a failed pass:**
1. Run `check_deck.py --min-score 90`, `time_deck.py`, `build_deck.py`, and `render_check.py`.
2. Inspect every rendered slide in `build/pages/` and `build/contact-sheet.png`:
   overflow, alignment, plot legibility at 50% zoom, box text fitting, TikZ
   arrows, contrast. Any content page that looks mostly empty (<60% filled)
   gets reworked per reference 06 - enlarge the figure, add a stat beat, or
   rebalance the layout.
3. Run the five passes in `references/08-quality-checklist-and-evals.md`.
4. **Slop pass (v1.9):** read every slide's text aloud and apply the
   anti-slop rules in `references/02` - stat labels are noun phrases,
   stats are measured numbers only (never targets/conditions), no banned
   template phrases, every takeaway carries a number/comparison/decision,
   title syntax varies. A deck can pass every structural check and still
   read as generated; this pass is what catches it.
5. Any failure -> fix -> go to 1. Bump the plan version if structure changed.
6. **Ship threshold (v1.17+):** `check_deck.py` reports a 0-100 lint score
   (100 minus 15 per error, 4 per warning). Deliver only at >= 90 AND a clean
   `render_check.py` pass. For delivered decks, run
   `python scripts/qa_receipt.py ./my-deck --strict` to write `QA_RECEIPT.json`
   binding the score, render status, and full SHA-256 hashes of inputs and deliverables.

Report: page count, compile status, warnings remaining (or explicitly
waived), and where the PDF + .tex are.

## Improving this skill

When a user corrects a deck you made with this skill, that correction is
skill feedback: add concrete, reusable corrections to the Gotchas section
above (not one-off content), and add a case to the project's eval set when the
failure could recur. Follow the eval loop in reference 08.

## Gotchas - highest-value corrections

- Default Beamer themes (Madrid, CambridgeUS...) instantly signal "unfinished".
  Always customise colours, frametitle, and footline at minimum.
- An equation without a gloss is decoration for a mixed audience; a talk with
  no equation where one is load-bearing loses credibility with experts.
- Pasted journal figures usually clash in font, colour, and resolution -
  re-plot or frame them explicitly as "reproduced from [id]".
- `\pause` / overlays: use sparingly for genuine build-up of a plot or
  derivation; never to hide an overcrowded slide.
- Dense reference lists on one slide are unreadable - split or use two columns
  at `\footnotesize`, and never read them aloud.
- Colour alone must never carry meaning (colour-blind safety): pair colour
  with label, marker, or line style.
- If data, a result, or a citation is not in `CONTENT_INDEX.md`, it is
  invented - remove it or go source it and index it first.
- A plot must read its data file (pgfplots `table`), never hard-code the
  coordinates: benchmark iteration-4's plum run typed its hero-plot points
  by hand instead of reading `data.csv` - the values happened to be right,
  but hand-typed numbers can drift from the file with no error. `check_deck.py`
  (v1.14.1) warns on this.
- Applying the previous user's institution logo, colours, bibliography
  style, or admired-deck style to a new user's deck is cross-user
  contamination (references/15) - treat it as a defect, not a shortcut.
- Fixed-position decorations (overlay rules, logos at absolute coordinates)
  break silently on multi-line titles and long names - the benchmark's
  title slide had an accent rule striking through the title text. Place
  decorations in the text flow, and always inspect the RENDERED title slide.
- Clean is not the same as designed: a deck of sparse white slides with small
  figures reads as "tidy default", not designed. If content fills <60% of
  most slides, enlarge figures, add a divider rhythm, or rebalance layouts
  before calling the design done.
- Structural quality is not writing quality: iteration-3 decks passed all
  13 assertions and still read as AI slop - sentence-fragment stat labels,
  a target (KL < 0.02) typeset as if it were a measured result, "So what"
  boxes on every slide. The microcopy rules in references/02 (anti-slop
  section) are part of the build, not an optional polish.
- Empty space is also a slop tell: content that ends at half the frame
  height reads as generated filler-free padding. Fill with real elements
  (stat rows, the caveat's own table, symbols + predictions columns) per
  reference 06's fill techniques - and respect the height budget: if the
  stack exceeds ~85% of the text height, move an element to another
  slide. Beamer clips overflow silently; only the render proves fit.
- Density gains can overshoot into overflow (benchmark iteration-2, run 2:
  two box-heavy slides clipped into the footline). On any slide that carries
  a plot AND a takeaway box, budget first: axis height <= 0.38\textheight (`acadplot box`),
  takeaway box <= 2 lines, and check the rendered page for footline
  collision. If the box does not fit, shorten the box - never shrink the
  figure below the hero minimum and never let text touch the footline.

## Reference map - load each file ONLY when its trigger occurs

| Load | When |
|---|---|
| `references/01-workflow-and-indexing.md` | Starting a project, or adding/gathering sources mid-project |
| `references/02-audience-and-narrative.md` | Step 3, structuring any talk (timing/structure tables) |
| `references/03-plots-and-figures.md` | Before creating or placing ANY plot/figure |
| `references/04-tables.md` | A slide needs a table |
| `references/05-tikz-and-callout-boxes.md` | Adding callout boxes or any TikZ diagram |
| `references/06-design-system-colors-fonts.md` | Step 4, or when palette/font questions arise |
| `references/07-equations-and-theory.md` | Step 3, and when writing equation slides |
| `references/08-quality-checklist-and-evals.md` | Step 9 validation loop; maintaining this skill |
| `references/09-field-profiles.md` | Step 0 - always, to set the field profile |
| `references/10-institution-branding.md` | The user/profile names an institution, logo, or mandated template |
| `references/11-bibliography-and-citations.md` | Setting up citations, or writing the references slide |
| `references/12-deliverables-and-handout.md` | Step 9 - before building/delivering variants |
| `references/13-exemplar-analysis.md` | The user supplies or names an admired deck |
| `references/14-code-and-media.md` | Any code, pseudocode, animation, video, or live demo |
| `references/15-multi-user-profiles.md` | Step 0 - always for a new user; whenever the user/institution changes |
| `references/16-paper-to-deck.md` | The source is a paper/manuscript PDF - "turn my paper into slides" |
| `references/17-timing-and-rehearsal.md` | Setting note time markers, rehearsing, or building the question appendix |
| `references/18-failure-modes-and-accessibility.md` | Step 9 Pass 5 - accessibility, plot honesty, claim strength, notation, citation and portability audits |
