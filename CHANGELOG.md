# Changelog

All notable changes to this skill are documented here. The format follows
Keep a Changelog; versions are the `metadata.version` in SKILL.md.

## [1.23.0] - 2026-12-09 - single-source, accessibility, cross-platform & CI upgrades
- **Accessibility & template fixes (`assets/`):**
  - `eqplate`: changed equation-number chip text from `white` to `Ink` so all
    four approved palettes pass WCAG AA contrast, and automatically handles
    both `[<eqnum>][<options>]` and single `[<key=value>]` `tcolorbox` options.
  - Enabled safe `Fira Sans` auto-detection (`iftex` + `\IfFontExistsTF`),
    added `\hypersetup` PDF metadata, explicit `etoolbox`, clamped footline
    progress-bar width on pass 1, and refined `\HL` padding.
  - Updated `assets/plot-style/matplotlib_beamer.py` from the retired
    navy/gold/cream hexes to all four v1.8 white-background palettes
    (`royal`, `plum`, `forest`, `coral`) with colour+linestyle encoding and
    y-only grid; added `acadplot box` (`0.36\textheight`) to
    `assets/plot-style/pgfplots_style.tex` and replaced low-contrast `Accent`
    from the line cycle list.
  - Cleaned stale pre-v1.8 references in `SLIDE_PLAN.template.md` and
    `handout.tex`/`notes.tex` comments.
- **Single-source scaffolding & script reliability (`scripts/`):**
  - `init_deck.py`: writes `slides.tex` as the single source of truth wrapped
    by `main.tex`, `notes.tex`, and `handout.tex`, adds `--palette`,
    `--engine`, `--paper`, and `--skip-existing`, and scaffolds
    `figures/pgfplots_style.tex`.
  - `check_deck.py`: follows `\input`/`\include` from `main.tex` without
    double-counting wrappers, resolves figures in `sections/*.tex` from
    project root, strips `%` comments consistently, flags unedited template
    placeholders so raw scaffolds score `< 90`, detects Windows absolute
    paths, adds `--plan-only` and `--min-score`, and checks single-digit
    `S1` IDs and non-entry `@string`/`@comment` BibLaTeX blocks accurately.
  - `time_deck.py`: follows `slides.tex` + `\input{sections/*.tex}`, parses
    `[options]` frames and `\dividerframe`, strips comments, supports `--json`
    and UTF-8.
  - `build_deck.py`: reads `DECK_CONFIG.yaml` (`engine`, `bibliography.file`),
    runs `>=2` passes, runs `biber` (for `.bcf`) or `bibtex` (for `.aux`
    `\bibdata`) and checks their return codes, syncs standalone `main.tex` for
    `notes`/`handout`, renders `build/pages/` via `pdftoppm`, vendors external
    live-linked files into source zips, and resolves `.cmd`/`.bat` Windows tools
    cleanly.
  - `render_check.py`: adds `argparse`/`--help`, graceful missing-Poppler JSON
    errors, UTF-8 XML bbox parsing, Windows-safe image handle cleanup, and
    saved `build/pages/` PNGs alongside `build/contact-sheet.png`.
  - `qa_receipt.py` & `extract_figures.py`: added `--help`/`--strict`,
    POSIX relative paths, broader input hashing (excluding `USER_PROFILE.yaml`
    and output PDFs), separate `deliverables_sha256`, and `render_check` status.
  - `check_consistency.py`: fixed Windows backslash `EXEMPT` path matching
    and expanded scans to `clients/`, `assets/plot-style/`, and workflows.
- **Skill, references, client shims, and CI:**
  - Updated `SKILL.md` (moved `init_deck.py` to Step 0, `--plan-only` in
    Step 2, `render_check.py` to Step 9, expanded `allowed-tools` for
    `python`, `biber`, `bibtex`, Poppler), `references/01,03,04,06,08,10,11,12,18`,
    `clients/` shims (added `GEMINI.md`), `README.md`, and `CONTRIBUTING.md`.
  - Added `tests/` unit/integration suite, `.gitattributes`, `.github/workflows/ci.yml`
    (Ubuntu + Windows), and hardened `.github/workflows/release.yml`.

## [1.22.0] - 2026-12-07 - iteration-6 fixes
- Template itemize bullet: math \bullet replaces \textbullet (a TS1
  glyph that falls back to Type 3 bitmap in some TeX installs - found
  by the iteration-6 with-skill run and bisected there; render_check
  now guards the class). Same warning added for \S.
- BENCHMARK_REPORT: iteration-6 results recorded (10/10 vs 10/10
  assertions; cost records compared).

## [1.21.0] - 2026-12-07 - consistency test + harder benchmark
- NEW scripts/check_consistency.py: greps the corpus for superseded
  values and banned patterns (old density ranges, retired wrapper
  architecture, slop phrases outside the ban list, truncated-hash
  remnants, 'premium' claims) and verifies SKILL.md/CHANGELOG version
  agreement and reference linkage. Its first run caught 5 real items,
  including a density fix from v1.19 that had silently not applied and
  stale slides-body instructions in reference 12 - all fixed; test now
  passes clean.
- Benchmark iteration 6 prepared: the hard variant - a real paper
  (Camsari et al., PRX 7, 031014 (2017), arXiv:1610.00377) as the ONLY
  source, no curated pack; 10 assertions graded against the paper,
  including traceability of every number and a rendered-PDF clipping
  check. RUN_RECORD.template.md adds the cost column (wall time,
  tokens, tool calls) to every future run.

## [1.20.0] - 2026-12-07 - rendered-output gate
- NEW scripts/render_check.py: inspects the COMPILED PDF - fails on
  Type 3 fonts, flags text in the footline exclusion zone (probable
  silent clipping, quoting the offending words), reports per-page ink
  coverage (sparse-page review flags), and writes the contact sheet.
  Verified against the withdrawn Landauer example: it errors on its
  Type 3 font and flags the clipped pages 5 and 9 that check_deck.py
  had scored clean. Wired into Step 9 as a mandatory gate.
- qa_receipt.py now hashes the complete input tree with full-length
  SHA-256 (previously main.tex/main.pdf only, truncated to 16 hex).

## [1.19.0] - 2026-12-07 - repair release (hostile audit of v1.18)
An adversarial review found 12 defects, several critical; the audit's
central point stands: the package's scores had outrun its rendered
output. Fixed in this release:
- Scaffold variants actually build: init_deck now substitutes the title
  into main.tex and generates main-body.tex, which the notes/handout
  wrappers \input (previously they referenced a file that never existed).
- Template no longer teaches banned patterns: the demo stat slide
  ("Three numbers carry the whole story" + a "So what" box + three
  floating bigstats) is replaced by a drawn scale-ladder comparison.
- Accessibility violations in the template itself: title kicker moved
  from Accent (fails contrast) to Primary; question-box chip text from
  white-on-Accent to Ink-on-Accent.
- build_deck.py: -shell-escape is opt-in (--shell-escape), and source
  bundles exclude USER_PROFILE.yaml.
- time_deck.py: parses real frame titles (was reading preamble macros);
  extract_figures.py: dead code removed, stale-file sweep fixed, and its
  raster-only scope is now stated honestly.
- One density standard (65-85%) across SKILL.md and references; stale
  divider description corrected; "premium" claims removed - README now
  presents benchmark results as pilot evidence with stated limits.
- check_deck's number is relabelled a LINT score; delivery still
  requires rendered-page inspection.
NOT fixed here (needs sourced material, tracked openly): the Landauer
example deck's pages 6-7 (unsupported trend data, wrong bar geometry)
and its placeholder presenter metadata - the example is withdrawn from
examples/ until rebuilt from a real dataset (see examples/README.md).

## [1.18.0] - 2026-12-07
- Benchmark iteration-5 (Quantum Gravity, general audience): with-skill
  95 (10/10 assertions) vs without-skill 79 (9/10). Calibration itself
  was strong in both - the skill's edge was narrative architecture and
  design, again; with-skill lost accuracy points on unsourced "colour".
- eqplate robustness: the number-chip test now uses plain-TeX \ifx -
  the etoolbox form errored inside some frame contexts (iteration-5).
- references/03: pgfplots label-height budgeting (a long rotated ylabel
  can set picture height and overflow the frame silently).
- references/18: "plausible colour is still fabrication" - dates,
  mechanisms, and significance claims need index IDs like numbers do.

## [1.17.0] - 2026-12-07
Adoptions from a survey of public presentation skills (Noi1r/beamer-skill,
anthropics/skills pptx, siril9/presentation-skill, lingzhi227
slide-generation, JonasWeinert beamer-presentation) - systems only, no
styling imported:
- Modes table in SKILL.md (create / review / devils-advocate /
  paper-to-deck / revise) - review and hostile-question work are now
  first-class, separately triggered paths.
- `check_deck.py` reports a 0-100 quality score with bands and a >=90
  ship threshold in Step 9.
- `scripts/qa_receipt.py`: QA_RECEIPT.json binding score to artifact hashes.
- Semantic emphasis macros in the template (\pos, \con, \HL), mapped
  onto the active palette and contrast-audited per references/18.
- `examples/` gallery with full provenance (the Landauer deck: index,
  plan, source, PDF); README gains a "See it" pointer and an alias list.
- `clients/` shim pack (AGENTS.md, Copilot instructions, Cursor rule) -
  compact summaries; SKILL.md stays canonical.
- references/16: live-link mode for decks built beside the paper project.

## [1.16.0] - 2026-12-07
- New references/18 - failure modes beyond design: accessibility with
  measured palette contrast ratios (Accent is graphics-only; it fails
  WCAG AA as text on white), plot-honesty rules, claim-strength audit,
  notation/units audit, citation verification, figure licensing, and
  portability/metadata hygiene.
- QA becomes five passes: Pass 5 (integrity & access) added to
  references/08.
- `check_deck.py`: warns on absolute filesystem paths in sources and
  cross-checks \cite keys against the .bib in both directions.

## [1.15.0] - 2026-12-04
- Paper-to-deck pipeline (references/16) + `scripts/extract_figures.py`.
- Timing & rehearsal system (references/17) + `scripts/time_deck.py`;
  timing and low-resolution-figure warnings added to `check_deck.py`.
- Reusable TikZ components in references/05: scale ladder, timeline.

## [1.14.1] - 2026-12-04
- `check_deck.py` warns when a plot hard-codes coordinates while a data
  file exists in the project (benchmark iteration-4 finding).

## [1.14.0] - 2026-12-04
- Pattern C rewritten: comparisons are drawn as figures (log-scale bars,
  whiskers, fact strip); floating big-number pairs named a slop pattern.
- Benchmark iteration-4 (Quantum Gravity, new task): with-skill rubric
  98/96 vs without-skill 74/69; assertions 14/14 + 13/14 vs 12/14 + 12/14.

## [1.13.0] - 2026-12-04
- Mathematical areas: `eqplate` (graph-paper grid + numbered chip) and
  `theorembox` (textbook theorem style) in the template.

## [1.12.0] - 2026-12-04
- `factstrip` component: supporting numbers stay small in a tint band;
  display stats reserved for dedicated comparison figures.

## [1.11.0] - 2026-12-04
- Frame-fill techniques and an 85% height budget (references/06);
  beamer's silent clipping documented as a gotcha.

## [1.10.0] - 2026-12-04
- Six callout boxes given six distinct treatments (title band, rail on
  tint, alert band, plain rail, chip title, shadow card).

## [1.9.0] - 2026-12-04
- Anti-slop writing rules (references/02) + a mandatory slop pass in
  Step 9: measured numbers only as stats, noun-phrase labels, banned
  template phrases, read-aloud test.

## [1.8.0] - 2026-12-04
- Four switchable white-background palettes chosen by user review:
  royal (default), plum, forest, coral. Title and divider redesigned to
  the white system. Benchmark iteration-3: 13/13 assertions on both runs.

## [1.6.0] - 2026-12-04
- Layout pattern library + density rules (references/06), divider and
  stat-beat components, footline progress bar, contact-sheet QA.
  Benchmark iteration-2: 13/13 + 12/13 assertions (from 11/12 + 11/12).

## [1.5.0] - 2026-12-04
- Template fixes from rendered review (title accent rule, siunitx in
  frames, reference labels); evaluation restructured to the
  agentskills.io evaluating guide (assertions, grading.json, feedback).

## [1.4.0] - 2026-12-04
- Trigger-evaluation set (train/validation split) and runner script.

## [1.3.0] - 2026-12-04
- Best-practices audit against agentskills.io: leaner SKILL.md,
  when-to-load reference map, plan cross-validation in check_deck.py.

## [1.2.0] - 2026-12-04
- Multi-user principle: nothing personal baked in; per-user profiles
  (references/15) with a defined resolution order.

## [1.1.0] - 2026-12-04
- Field profiles, institution branding, per-field bibliography,
  deliverables system, exemplar analysis, code/media support.

## [1.0.0] - 2026-12-04
- Initial release: 10-step workflow, content indexing, slide planning,
  design system, plot/table/TikZ guidance, Beamer template, QA scripts,
  benchmark harness (p-bit seminar task).
