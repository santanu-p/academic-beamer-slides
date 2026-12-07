# 16 - From a Paper to a Deck (paper-to-slides pipeline)

The most common real commission: "turn my paper into slides." The failure
mode is shrinking the paper - same structure, smaller font. A deck is a
different genre: one claim per slide, figures as the argument, text as
the caption.

## Pipeline
1. **Extract before writing.** Run `scripts/extract_figures.py paper.pdf
   <deck-dir>` - embedded figures land in `assets/paper-figures/` with a
   manifest. Flag low-resolution extractions; a figure that is soft at
   slide size must be re-plotted from the paper's data or replaced.
2. **Index the paper into CONTENT_INDEX.md** by section, with the one
   result per section that a listener must remember. If a section has no
   such result, it gets no slide.
3. **Map sections to slides asymmetrically:** abstract → opening
   question slide; introduction → 1 motivation slide (not 3); methods →
   1 diagram slide; results → one slide per main figure, in the paper's
   order; discussion → conclusions + limitations. A 10-page paper is
   usually 8-11 content slides, not 25.
4. **Reuse figures, rewrite everything else.** Figure internals (axes,
   legends) stay as published - redrawing invites errors. Captions,
   titles, and surrounding text are written fresh for the room: the
   paper's caption describes; the slide's title asserts.
5. **Credit on the slide.** Every reused figure carries a small
   "Figure: Author et al., Journal Year" line. Non-negotiable.

## Live-link mode (when the deck lives beside the paper project)
If the deck is built inside or next to the paper's own project, do not
copy what the paper already maintains: `\input` the paper's notation
file and include its generated table/figure files directly, so a paper
revision rebuilds the deck consistently. Two conditions: paths stay
relative (references/18 portability), and `build_deck.py` bundles must
vendor the linked files - a bundle that only compiles inside the paper
project is not a deliverable. If either condition fails, fall back to
extract-and-copy above.

## What never crosses over
- Dense multi-panel figures at full size (crop to the panel that carries
  the claim; the rest goes to the appendix).
- Full tables with >5 columns (rebuild shell-first per references/04
  with the 3-4 columns the talk actually uses).
- Proofs and derivations longer than 4 steps (state the result in a
  theorem box; the derivation is an appendix slide for questions).
- The paper's abstract, verbatim, on any slide. Ever.
