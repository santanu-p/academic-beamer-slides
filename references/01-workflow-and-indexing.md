# 01 - Workflow, Indexing, and Versioning

## Pipeline

```
Triage -> Ingest -> CONTENT_INDEX.md -> SLIDE_PLAN v1 -> v2 -> v3
       -> Design system -> Figures -> Tables -> TikZ/boxes -> Write .tex
       -> Compile -> Visual inspection -> Revise -> Deliver (PDF + source)
```

Never start at ".tex". Decks fail at planning, not at LaTeX.

## CONTENT_INDEX.md - the provenance ledger

Create it in the project root from `assets/CONTENT_INDEX.template.md`.

### Source table columns

| Column | Meaning |
|---|---|
| ID | S01, S02... stable forever, cited in the slide plan and in .tex comments |
| Type | paper / thesis / dataset / figure / code / notes / web / lecture |
| Location | path or URL + page/section/figure numbers actually used |
| Key content | results, definitions, equations - in your words, with numbers |
| Reusable assets | Fig 3, Table 2, Eq. 7... with original caption noted |
| Coverage | how much of this source the deck uses (1 line / 1 slide / core) |
| Trust | primary / peer-reviewed / preprint / internal / unverified |
| Rights | own work / CC / permission / fair-use-in-talk, attribution line |

### Topic map (after the source table)

For each topic cluster:
- **What exists:** summary of indexed material
- **Depth:** thin (1 source) / adequate (2-3) / rich (core literature)
- **Gaps:** what is missing and whether you will (a) gather it, (b) state it
  as a limitation, or (c) cut the topic
- **Feeds slides:** slide numbers in the current plan

### Rules

1. If it is not indexed, it does not appear on a slide.
2. Numbers on slides must match the indexed source exactly - copy the value,
   unit, uncertainty, and conditions (e.g. temperature, sample, method).
3. When a source is dropped, keep its row, mark it `dropped: reason`. Do not
   renumber IDs.
4. Update the index in the same pass as any new literature search.

## Gathering supplementary material

Gather only to fill a named gap in the topic map:
- the foundational / most-cited paper for a claim,
- a standard definition, value, or phase diagram the field expects,
- a fair comparison / benchmark,
- a method schematic reference.

Prefer primary and peer-reviewed sources. Record preprints as preprints.
Stop gathering when every planned slide has >=1 indexed source and every
desired topic has >=1 slide. Note in the index what you searched and did NOT
use, so a later version does not repeat the search.

## SLIDE_PLAN.md and versioning

One row per slide: # | assertion title | one idea | type | source IDs |
seconds allocated.

- **v1 - Coverage:** everything desired is present, order is logical,
  appendix identified. Expect it to be too long.
- **v2 - Narrative + audience:** titles rewritten as assertions, order follows
  question -> evidence -> answer, equation density set for the audience,
  redundant slides merged, weak slides cut to appendix.
- **v3 - Design + density:** figure sizes/captions fixed, boxes/TikZ planned,
  no slide over its word/element budget, transitions written.

Keep a changelog at the top of SLIDE_PLAN.md: version, date, what changed and
why. A deck is ready to build when: coverage check passes, title sequence
alone tells the story, total time fits the slot at ~60-75 seconds per
content slide.

## File layout for a deck project

```
my-deck/
  CONTENT_INDEX.md
  SLIDE_PLAN.md
  DECK_CONFIG.yaml
  main.tex              (thin \documentclass wrapper -> \input{slides})
  notes.tex             (notes wrapper -> \input{slides})
  handout.tex           (handout wrapper -> \input{slides})
  slides.tex            (single source of truth for preamble + frames)
  sections/*.tex
  figures/              (vector PDFs first, PNG >=300 DPI fallback, matplotlib_beamer.py, pgfplots_style.tex)
  data/                 (CSV etc. used to re-plot figures)
  refs.bib
  build/                (compiled PDFs, pages/, contact-sheet.png, source zip)
```
