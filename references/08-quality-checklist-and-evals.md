# 08 - Quality Checklist and Evaluation

Run all five passes before delivery. A pass is a separate read-through with
one job. Record failures in SLIDE_PLAN.md and fix before re-checking.

## Pass 1 - Rhetoric (the sceptical professor)
- [ ] Central question stated in one sentence, visibly answered at the end
- [ ] Every title is an assertion; titles alone tell the story
- [ ] One idea per slide; results worked out as the spine of the body
- [ ] Limitations / weaknesses stated before the audience finds them
- [ ] No claim without an indexed source (CONTENT_INDEX.md)

## Pass 2 - Visual (the designer)
- [ ] One named palette, semantic colours, accent <10% per slide
- [ ] Max 2 font families; nothing critical below footnotesize; ragged right
- [ ] Content fills 65-85% of each frame; safe margins respected; no element
      flush to an edge
- [ ] Every plot: one message, units, direct labels, deck palette, legible
      at 50% zoom
- [ ] Every table: booktabs only, <=4 main columns, one highlight, takeaway
- [ ] Boxes/TikZ use the defined vocabulary; TikZ science check passed (05)

## Pass 3 - Audience fit
- [ ] Equation density matches the audience matrix (02 / 07)
- [ ] Every term defined for THIS audience on first use
- [ ] Timing: rehearsed/estimated total fits the slot, questions time left
- [ ] Speaker notes on every slide: say / transition / timing / likely Q

## Pass 4 - LaTeX correctness (the compiler)
- [ ] Compiles clean with the stated engine; PDF page count as planned
- [ ] No overfull boxes that distort layout; check the .log, do not guess
- [ ] All figures resolve (no missing-file boxes), fonts embed, links work
- [ ] Rendered pages visually inspected, every slide, at full size
- [ ] `scripts/check_deck.py --min-score 90` passes cleanly
- [ ] `scripts/render_check.py` passes with zero Type 3 fonts and clean footline check
- [ ] `scripts/time_deck.py` matches talk budget; `scripts/qa_receipt.py --strict` written

## Pass 5 - Integrity & access (the hostile reviewer, references/18)
- [ ] Claim-strength audit: every title's verb matches its evidence type
      (correlation is not causation; simulation is not observation)
- [ ] Plot honesty: bars start at zero, error bars defined with n, log
      scales labelled, no dual axes implying relationships
- [ ] Notation audit: one symbol one meaning deck-wide; siunitx units;
      significant figures consistent between text, tables, and figures
- [ ] Citations verified against the index - nothing cited from memory;
      \cite keys and .bib agree both ways (checker enforces)
- [ ] Accessibility: no information-bearing text in Accent (it fails
      contrast on white); colour never the only channel; grayscale
      contact sheet still readable
- [ ] Portability: no absolute paths, all assets inside the project,
      PDF metadata set, bundle test-compiled from a clean copy

## Evaluating this skill (for skill maintainers)

Test cases live in the development repository's eval set (not shipped in this release). Method (per Agent Skills guidance):
run each prompt with-skill and without-skill in clean sessions, grade the
outputs against the assertions with concrete evidence, aggregate pass rate /
time / tokens into a benchmark, review outputs as a human, then iterate on
the skill - generalising fixes, keeping it lean, explaining the why.
Trigger tests: also verify the description fires for research-slide prompts
(including ones that never say "Beamer") and does NOT fire for corporate
pitch decks or generic PowerPoint requests.
