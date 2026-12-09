# Academic Beamer Slides - compact shim

Build academic LaTeX Beamer decks (seminars, defences, journal clubs,
lectures) with this method. Full skill: see `SKILL.md` in the
`academic-beamer-slides` package; load `references/01-18` on demand.

## Non-negotiables
- Scaffold early with `scripts/init_deck.py` (single source in `slides.tex`
  plus `sections/*.tex`; `main.tex`, `notes.tex`, `handout.tex` wrap `slides`).
- Index sources first (`CONTENT_INDEX.md`), plan slides against source IDs
  (`SLIDE_PLAN.md`), validate via `scripts/check_deck.py --plan-only`, then
  write LaTeX. Every number traces to the index.
- Assertion titles (claims, not topic labels). One idea per slide.
- White-background palettes only: `royal` (default), `plum`, `forest`, `coral`.
  Accent colours are graphics-only, never text (contrast, `references/18`).
- Figures carry the argument: plots read the actual data file, never
  hard-coded coordinates; use `figures/matplotlib_beamer.py` or
  `figures/pgfplots_style.tex` (`acadplot box` when paired with `resultbox`).
- Equations get `eqplate` / `theorembox`, not generic cards.
- Content fills 65-85% of each frame; Beamer clips overflow SILENTLY -
  verify on rendered pages (`build/pages/` + `build/contact-sheet.png`).
- Anti-slop writing: measured numbers only as stats, noun-phrase labels,
  no template phrases ("carry the story", "the honest accounting"),
  takeaways must contain a number, a named comparison, or a decision.
- Honest limitations slide in every research deck; claim verbs match
  evidence strength (correlation is not causation).
- Speaker notes on every content slide, each ending with `Time: Ns`;
  verify talk budget with `scripts/time_deck.py`.
- QA before delivery (`references/08`, `references/12`): run
  `scripts/check_deck.py --min-score 90`, `scripts/time_deck.py`,
  `scripts/build_deck.py --variants pdf,notes,handout`,
  `scripts/render_check.py` (zero Type 3 fonts, clean footline check),
  inspect every rendered page, and write `QA_RECEIPT.json` via
  `scripts/qa_receipt.py --strict`.

## Workflow (summary)
Triage + `init_deck.py` -> index -> plan + `check_deck.py --plan-only` ->
design (palette, layout patterns) -> build (`slides.tex` + `sections/*.tex`)
-> `check_deck.py --min-score 90` + `time_deck.py` + `build_deck.py` +
`render_check.py` -> five QA passes (`references/08`) -> `qa_receipt.py --strict`
-> deliver `main.pdf` + source zip (+ `notes.pdf` / `handout.pdf` per config).
