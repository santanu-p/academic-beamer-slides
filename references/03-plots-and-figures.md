# 03 - Plots and Figures (the most important slides)

Plots carry the research. A weak plot wastes the strongest evidence.
Treat every figure as a designed slide element, never as pasted decoration.

## Plan the figure before making it

For each figure, write in SLIDE_PLAN.md:
- **Message:** the ONE finding this figure proves (goes in the slide title).
- **Placement:** full-slide / right 55-60% column / left column / bottom band.
- **Size:** explicit, e.g. `width=0.62\textwidth` or height in cm. Data plots
  are usually the largest element on the slide. Thumbnails are forbidden for
  primary evidence.
- **Caption:** 1-2 lines under the figure: what is plotted, conditions, and
  how to read it (e.g. "Shaded band = 95% CI, n=24"). Captions are read -
  write them properly, with source ID if reproduced.
- **Spoken line:** the 1-2 sentences the presenter will say. If you cannot
  write them, the figure does not belong yet.
- **Label height counts (v1.18, iteration-5 build):** with pgfplots, a
  long rotated ylabel - not the axis - can set the whole picture's
  height and silently push the frame into overflow. Budget the labels:
  prefer `scale only axis` with explicit width/height for the AXIS, keep
  ylabels short or split them across lines, and verify the rendered
  page. When check_deck flags the axis width, check the render before
  waiving: with `scale only axis` the full figure (labels included) is
  wider than the axis option suggests.

## Realism rules - no AI slop

Forbidden: cartoon-style charts, default SVG icon-charts, 3D bars/pies,
rainbow/jet colourmaps, stock illustrations presented as data, smoothed or
invented curves, truncated axes without a visible break/mark, dual axes
without explicit justification in the caption.

Required for a research-grade look:
- **Vector first:** PDF from `pgfplots` (native, matches deck fonts) or
  matplotlib/seaborn saved as PDF with deck palette + fonts embedded.
- **Direct labelling** over legends where possible (label curves at the
  curve). If a legend exists: frameless, inside empty plot area, small.
- Axes: label + unit on both, sensible ticks (3-6), no chartjunk grid -
  light y-grid only if it aids reading, spines top/right off (matplotlib)
  or axis lines left/bottom (pgfplots).
- Data honesty: error bars / CI / scatter of raw points where the field
  expects them; state n; never hide variance behind a bare mean bar -
  prefer points + summary.
- Colour: deck palette only, colour-blind safe pairing (e.g. Okabe-Ito
  logic: blue/orange, teal/amber), and encode by line style/marker too.
- Typography in-figure: >= the slide's caption size when rendered at final
  size. Test at 50% zoom - if you squint, enlarge or simplify.
- Photo / microscopy / experimental images: >=300 DPI at placed size, tight
  crop, scale bar where relevant, no filters that change data appearance.

## Re-plotting workflow

1. Get the data (from the source, the user, or digitise only with permission
   and note it in the index as digitised, approximate).
2. Plot with the bundled helpers (copied into `figures/` by `init_deck.py`):
   `assets/plot-style/matplotlib_beamer.py` (`use_beamer_style(palette=...)`)
   or `assets/plot-style/pgfplots_style.tex` (use `acadplot box` when a
   `resultbox` takeaway follows on the same slide).
3. Export PDF, place, compile, inspect at full-slide size, iterate on label
   collisions and whitespace before touching anything else on the slide.

## Layout patterns that work

- **Hero figure:** title (assertion) / figure 75% of slide / takeaway box strip.
- **Figure + gloss:** figure right 58%, left column = 3 short bullets max +
  one Key Idea box. Never bullet-explain every curve.
- **Before/after or comparison:** two panels (a)/(b), shared axes/scales,
  one caption, difference highlighted in Accent.
- **Build-up:** same figure revealed in stages with overlays - only when the
  build teaches (baseline -> +treatment -> +fit). Keep axis constant.

## Figure QA

- [ ] One message, stated in the slide title
- [ ] Axes + units + n / uncertainty present where expected
- [ ] Palette + fonts match the deck, text legible at 50% zoom
- [ ] Caption says how to read it + source ID if reproduced
- [ ] No chartjunk, no 3D, no rainbow map, no screenshot artefacts
