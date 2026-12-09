# 06 - Design System: Colour, Fonts, Theme

Think like a designer in this step. The first visual impression is formed
before a word is read - clean, calm, and consistent beats colourful and
clever. One palette, one hierarchy, whole deck.

## Rules

- 2-3 dominant colours per slide, 1 accent used sparingly (<10% of area).
- Contrast: body text vs background must be high contrast (aim WCAG AA for
  text, 4.5:1). Test Alert/Accent on Paper - pretty is not enough.
- Semantic roles, always: Primary = structure/titles, Accent = the one thing
  to notice, Alert = caveats/negative, Muted = secondary/annotations,
  Ink = body text, Paper = background, BoxFill = box/panel fill.
- Colour-blind safety: never encode meaning by colour alone; pair with
  label, marker shape, or line style. Avoid red/green as the only contrast.
- White throughout (v1.8): title and divider slides use the same white
  system - colour bands and big coloured numerals carry the rhythm
  instead of dark full-bleed pages. Full dark decks only by explicit
  user choice for image-heavy outreach talks in dark rooms.

## The four approved palettes - all on WHITE (v1.8, user-approved)

These four were chosen by rendered comparison on 2026-12-04, after earlier
muted palettes (the retired "Ivy Seminar" navy/gold/cream family) were
judged flat and "not visual" in human review. **All four use a white
background (Paper FFFFFF)**; colour is carried by titles, rules, numbers,
page-edge bands, and boxes. Pick ONE per deck, record it in
DECK_CONFIG.yaml (`palette:`), and set `\acadpalette` in the template to
the same key. Shared neutrals for all four: Alert C81E1E · Muted 6E7280 ·
Ink 181A1F · Paper FFFFFF · BoxFill = Primary at 6% tint.

### royal - "Royal Amber" (default)
Royal blue + amber. Classic, confident, high-energy.
Primary 1D4ED8 · Accent F59E0B

### plum - "Violet Mustard"
Deep violet + mustard gold. Academic but vivid.
Primary 6D28D9 · Accent EAB308

### forest - "Forest Ember"
Forest green + vivid orange - complementary opposites, both pop on white.
Primary 166534 · Accent EA580C

### coral - "Teal Coral"
Teal + coral. Fresh, light, modern-scientific.
Primary 0E7C7B · Accent FF5A5F

How to choose when the user has no preference: default to **royal**;
**forest** for life-science/field-heavy decks, **plum** for
theory/humanities-leaning decks, **coral** for outreach-leaning decks -
and say which you picked and why in the delivery note. Institution
colours override this list: sample the brand colour as Primary, complete
by analogy to the closest set above, and note the deviation in the config.

Title and divider slides follow the same white system (Primary top band +
Accent bottom band on the title; huge Primary number + Accent rule on
dividers) - the pre-v1.8 dark full-bleed title/divider style is retired.

## Fonts

- Engine: XeLaTeX/LuaLaTeX for system fonts. Fall back to pdfLaTeX + lmodern/
  Fira only when the toolchain requires it - say so in the delivery note.
- Body / titles: ONE sans family with real weights - Fira Sans (designed for
  legibility, excellent in Beamer), Inter, Source Sans 3, or Lato.
  Titles SemiBold/Bold, body Regular, emphasis SemiBold - not colour alone.
- Math: match the sans mood where possible (e.g. Fira Math / `newtxsf`),
  otherwise default Computer Modern math is acceptable and expected by
  physicists/mathematicians. Never fake-bold equations.
- Serif accent option: a serif (Source Serif / Libertinus) ONLY for the
  title slide title or pull-quotes in humanities decks. Max 2 families total.
- Sizes (16:9, 11pt class): frametitle ~24-28pt, body 11-14pt effective,
  captions/footnotes >= 9pt effective. If text must shrink below that to fit,
  the slide is redesigned or split - the font never pays for overcrowding.

## Theme mechanics (template implements these)

- `aspectratio=169`, `\beamertemplatenavigationsymbolsempty`
- Custom frametitle: Primary, left-aligned, with a thin Accent rule
- Custom footline: short title left, author centre/left, `n / total` right,
  Muted, small - on content slides only
- Title slide: white, Primary top band + Accent bottom band, kicker in
  Accent, title in Primary, author/affiliation/date below
- Section dividers: white, section number huge in Primary, Accent rule,
  one-line teaser in Muted, no body text
- Blocks redefined to the callout-box system (reference 05), itemize bullets
  as small Primary markers, generous `\itemsep`

## Layout pattern library & density targets (v1.6)

Benchmark iteration-1's human review verdict was "clean, but sparse - tidy
default, not designed". The fix is not more decoration; it is disciplined
density and rhythm. Rules:

**Density targets (content area of the frame):**
- Content slides: fill **65-85%** of the frame. Below 60% the slide reads as
  unfinished; above 90% it reads as crowded. If a slide is under-filled,
  enlarge the figure, add the stat strip, or merge with its neighbour -
  never add filler text.
- Hero figure slides: the figure occupies **>=55% of frame area**,
  >=0.9\textwidth wide; caption + takeaway box fill most of the rest.
- Text slides: max ~6 short lines of body text; if the idea needs more,
  it is two slides or a slide + appendix.

**Visual rhythm:** a visual beat at least every 4 content slides. Beats are:
section dividers (`\dividerframe`), stat slides (`\bigstat` rows), hero
figures, full-bleed images, or a diagram slide. Two text-heavy slides in a
row is a design smell; three is a defect.

**Patterns (16:9 frame, ~12.8 x 7.2 cm text area at default margins):**
- **A. Hero figure:** assertion title, figure 0.92\textwidth wide centred,
  one-line caption under it, takeaway/result box at the bottom.
- **B. Figure + rail:** figure 0.62\textwidth left; right rail 0.33\textwidth
  holds the reading guide ("what to look at") + key number as a `\bigstat`.
- **C. Comparison figure (revised v1.14):** when the point is a comparison,
  draw it - bars on the correct scale (log when the ratio is large), error
  whiskers, value labels at the bar ends, one shared axis, and a fact
  strip underneath carrying the context numbers. **Bare `\bigstat`
  numbers floating on white are a slop pattern** (user review): huge
  numerals with labels under them read as a marketing template, not
  science. `\bigstat` survives only for a single count or ratio that
  cannot be charted, anchored by a fact strip - never two floating
  numbers in a row.
- **D. Divider:** `\dividerframe{01}{Section}{one-line teaser}` - white
  background (v1.8 system): huge Primary number, Ink title, Accent rule,
  Muted teaser. One per section, never two in a row.
- **E. Split compare:** two columns with a thin Accent vertical rule between;
  each side gets a mini-heading in Primary. For before/after, ours/theirs.
- **F. Equation spotlight:** `eqplate` (or `eqbox`) centred at ~0.8\textwidth, gloss inside,
  implications as 2-3 bullets below - and nothing else on the slide.

**Progress:** the template footline carries an Accent progress bar whose
width tracks frame position - keep it; audiences orient by it.

**Verify density on renders, not source:** build a contact sheet
(`pdftoppm -png -r 40 deck.pdf p` and view the grid, or measure non-white
pixel share per page). Any content page that is mostly empty gets reworked
before delivery.

**Filling the frame - legitimate techniques (v1.11):** empty bottom halves
read as AI-generated padding-free filler. Fill with REAL content elements,
never with whitespace or decorative filler:
- Under a method/result box pair: a FACT STRIP (template `\factstrip` +
  `\factitem`) - counts, durations, sample sizes in a pale tint band at
  \large size. Supporting numbers stay SMALL: a row of huge display
  numbers with paragraph labels under ordinary content looks inflated.
  Display-size stats (\bigstat) are for stat-beat slides only, 1-2
  numbers, nothing else competing.
- Under a caveat box: the small table the caveat is about (the actual
  device-level vs system-level numbers, not a restatement).
- Under an equation card: two columns - symbols rail (definitionbox) +
  "what it predicts" bullets.
- Under a stat pair: one rail box pairing the headline with its context
  (e.g. the accuracy numbers behind a speed claim).
**Height budget:** stacked elements must total ≤85% of the text height.
On the contact sheet, content should END between 65% and 90% of the frame
height. If a stack overflows, move the last element to another slide -
never shrink type, never let a box ride the footline, and do not trust
the absence of overfull warnings: beamer clips silently. The rendered
page is the only proof.

**Overflow guard (v1.7):** density targets and overflow are two sides of one
budget. On a slide with a plot + takeaway box, set the axis height first
(<= 0.38\textheight when a takeaway box follows; `acadplot box` in pgfplots_style.tex) and keep the takeaway to
<= 2 lines. Then look at the rendered page: any box text touching or
crossing the footline is a failed slide, however good the layout looked in
source. Shorten the box, never shrink the figure below its minimum.

## Full HD / immersive quality

Beamer PDF is vector - "Full HD" here means: 16:9 canvas, images >=300 DPI
at placed size (1920px wide for a full-slide image), no pixelated logos,
consistent margins (safe zone ~1.2-1.5 cm - nothing flush to edges), and a
final visual pass on rendered pages at full size.
