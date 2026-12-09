# 18 - Failure Modes Beyond Design: Accessibility, Honesty, Portability

References 01-17 cover workflow, design, and writing. This one covers the
failures that survive all of that - the ones agents (and humans) miss
because nothing looks wrong on the build machine.

## 1. Accessibility is a correctness property
- **Contrast (measured, this skill's palettes on white):** Primary
  colours pass WCAG AA for text (royal 6.70:1, plum 7.10:1, forest
  7.13:1, coral 5.01:1); Ink 17.41:1; Muted 4.79:1; Alert 5.74:1.
  **Every Accent fails as text** (amber 2.15:1, mustard 1.92:1, orange
  3.56:1, coral-red 3.05:1). Rule: Accent is for rules, bars, bands and
  chips - decoration and large graphics. Any words the audience must
  read are set in Primary, Ink, or Muted. Never body text in Accent.
- **Colour-vision deficiency:** ~8% of men cannot distinguish red/green
  encodings. Never let hue be the only channel: pair colour with line
  style, markers, or direct labels. Check the deck's key figure with a
  colour-blindness simulator (or the grayscale test below) before delivery.
- **Legibility at distance:** body text >= 11pt at 16:9 is the floor, not
  a target; axis labels and table text >= \footnotesize. If it cannot be
  read from the back row, it is a handout, not a slide.
- **Grayscale survival:** talks get printed, screenshotted, and shown on
  bad projectors. Render the contact sheet in grayscale
  (`pdftoppm -gray`) once: if two series become indistinguishable, fix
  the figure, not the projector.

## 2. Plot honesty (the ways a correct plot still lies)
- Truncated y-axes on bar charts exaggerate differences - bars start at
  zero, or the chart becomes a dot/line plot with the range stated.
- Every error bar states what it is (SD, SEM, or CI) and the n, on the
  slide or in its note. An unlabelled error bar is a decoration.
- Log scales are labelled "log scale" on the axis - always.
- Dual y-axes imply a relationship the data may not support; use two
  stacked panels instead.
- Axis ranges are chosen before looking at which range flatters the
  result; if a range is cropped for a reason, the reason is on the slide.

## 3. Claim strength must match evidence strength
Audit every assertion title against the evidence type:
- Correlation shown -> "is associated with", never "drives/proves".
- One experiment -> "in this system", never a universal claim.
- Simulation -> "the model predicts", never "we observe".
- Order-of-magnitude comparison -> "roughly", "~", "of order" in the
  sentence itself, not buried in a footnote.
Overclaiming is the fastest way to lose an expert room, and agents drift
toward strong verbs by default. This audit is part of the slop pass.

**Plausible colour is still fabrication (v1.18, iteration-5 finding).**
The general-audience run lost accuracy points not on pack facts but on
small enrichments the pack never contained: a start date for an
experiment ("since 2015"), a unification gloss ("gravity becomes as
strong as the other forces"), merger rhetoric on the closing slide.
Each sounded right; none was sourced. Rule: if a sentence adds a date,
a mechanism, or a significance claim, it needs an index ID exactly like
a number does. Vividness is not a source.

## 4. Notation and units audit (one pass, whole deck)
- One symbol, one meaning, deck-wide. List every symbol on first use
  (the symbols rail) and grep the source before delivery: if `I` is
  current on slide 4 and intensity on slide 9, one of them changes.
- Units in siunitx form everywhere (`\unit`, `\qty`, `\num`, `\numrange` in v3, or `\si` in v2); no hand-typed
  "uJ", no space-free "300K". Decimal separators follow the deck's
  language setting, consistently.
- Significant figures match the measurement: a value quoted as
  3.1 +/- 0.4 never reappears as 3.1000 in a table.
- Equation numbers only on equations the talk refers back to ("by (2)");
  unnumbered display math needs no chip.

## 5. Citations: verify, don't recall
- Every reference in the deck traces to a CONTENT_INDEX entry the agent
  actually read or the user supplied. A citation reconstructed from
  memory - plausible authors, almost-right year - is a fabrication risk
  agents are specifically prone to. If it is not in the index, it is not
  on a slide.
- Reference lists contain only works cited on slides (plus an appendix
  "further reading" if the user asked). `check_deck.py` cross-checks
  \cite keys against the .bib both ways.
- Reused figures carry their licence reality: your own paper's figures
  are usually fine with credit; another group's figure from a journal
  may need permission for public posting of the deck. Credit line on the
  slide either way (references/16).

## 6. Portability and metadata hygiene (sharing is part of delivery)
- No absolute paths in the source (`/home/...`, `C:\...`) - they break
  for the recipient and leak your filesystem layout. check_deck warns.
- All \includegraphics targets exist inside the project folder; the
  source bundle (build_deck.py) is built from a clean copy, not zipped
  from the working directory with its aux files and drafts.
- PDF metadata is set deliberately (hyperref pdftitle/pdfauthor) - the
  recipient's reference manager reads it. Remove draft comments and
  TODOs from the source before bundling; assume the .tex will be read.
- Fonts must embed (pdffonts: every font "emb yes"). A deck that renders
  differently on the venue's machine fails at the worst moment; deliver
  the PDF, and treat the source as the editable archive. Also check the
  font TYPE: a Type 3 font in the pdffonts list (seen with Fira Sans
  under pdflatex when its TS1 encoding is missing) is a bitmap fallback -
  it prints fuzzy and scales badly. If one appears, switch engine
  (xelatex/lualatex with the OTF font) or font family; do not ship it.
- Test-compile the bundled source once in a clean directory before
  calling the release done. If it only builds in your working tree, it
  does not build.
