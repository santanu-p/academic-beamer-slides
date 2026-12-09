# 04 - Tables: Shell First, Content Second

Never start a table by typing data. A table is a designed object with a job.

## Step 1 - Design the outer layer (shell)

Write these decisions down (in SLIDE_PLAN.md or a .tex comment) BEFORE content:

1. **Purpose sentence:** "This table compares X across Y so the audience sees Z."
   If there is no Z, use a sentence or a plot instead.
2. **Shape:** rows = items compared, columns = measures. Transpose-test:
   the reading direction should follow the comparison the audience makes.
3. **Column budget:** <=4 columns in the main deck (5 absolute max). More ->
   split, simplify, or move to appendix. Row budget: <=8 in main deck.
4. **Column spec:** widths and alignment first - text left, numbers right or
   decimal-aligned (`siunitx` S column), headers short (1-3 words, units in
   the header, not repeated in cells).
5. **Rules & grouping:** `booktabs` only - `\toprule`, `\midrule`,
   `\bottomrule`, `\cmidrule` for grouped headers. NO vertical rules, NO
   full grid, NO coloured header bars copied from Excel.
6. **Highlight plan:** exactly ONE emphasis: the winning row, the key column,
   or the surprising cell - Accent text or a light BoxFill row. If everything
   is highlighted, nothing is.
7. **Typography:** `\small` max reduction (never `\tiny` for data), header in
   Primary colour or bold Ink, consistent decimal places per column.

Shell skeleton:

```latex
% Put S-column tables in a separate \input file or mark the frame [fragile]
% so Beamer's frame scanner does not choke on [table-format=...] brackets.
% Purpose: ... | Highlight: row 3 | Source: S04
\begin{tabular}{@{}l S[table-format=2.1] S[table-format=1.2] l@{}}
\toprule
{Method} & {Score (\%)} & {Time (s)} & {Note} \\
\midrule
% content goes here - only after the shell above is approved
\bottomrule
\end{tabular}
```

## Step 2 - Fill content

- Copy values from CONTENT_INDEX.md sources; check each against the source.
- Round deliberately: same decimals per column, units once (in header),
  missing data as `--` with a footnote, never blank-and-guess.
- Sort rows by the story (best first / chronological / grouped), not by the
  order in the source paper.
- Add a one-line takeaway under the table (caption or Takeaway box): the
  conclusion the audience should draw. A table without a takeaway is homework.

## Step 3 - Verify

- [ ] Totals / percentages actually add up; best/worst claims match the cells
- [ ] Shell decisions (purpose, highlight, source) written in a comment
- [ ] Readable from the back: no column squeezed, no wrapped header chaos
- [ ] Compiled view checked - booktabs spacing, highlight renders as planned

## When NOT to use a table

- Trend over time / relationship between variables -> plot.
- A single comparison of 2-3 numbers -> a sentence or big-number boxes.
- Process / hierarchy -> TikZ diagram.
- More than ~40 cells of primary evidence -> appendix table + a main-deck
  plot or summary table of the headline rows only.
