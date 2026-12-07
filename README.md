# Academic Beamer Slides

[![GitHub stars](https://img.shields.io/github/stars/santanu-p/academic-beamer-slides?style=flat-square&logo=github)](https://github.com/santanu-p/academic-beamer-slides/stargazers)
[![GitHub forks](https://img.shields.io/github/forks/santanu-p/academic-beamer-slides?style=flat-square&logo=github)](https://github.com/santanu-p/academic-beamer-slides/fork)
[![GitHub watchers](https://img.shields.io/github/watchers/santanu-p/academic-beamer-slides?style=flat-square&logo=github)](https://github.com/santanu-p/academic-beamer-slides/watchers)
[![GitHub issues](https://img.shields.io/github/issues/santanu-p/academic-beamer-slides?style=flat-square&logo=github)](https://github.com/santanu-p/academic-beamer-slides/issues)
[![License](https://img.shields.io/github/license/santanu-p/academic-beamer-slides?style=flat-square)](LICENSE)
[![Last commit](https://img.shields.io/github/last-commit/santanu-p/academic-beamer-slides?style=flat-square&logo=git)](https://github.com/santanu-p/academic-beamer-slides/commits/main)
[![Contributors](https://img.shields.io/github/contributors/santanu-p/academic-beamer-slides?style=flat-square)](https://github.com/santanu-p/academic-beamer-slides/graphs/contributors)
[![Languages](https://img.shields.io/github/languages/count/santanu-p/academic-beamer-slides?style=flat-square)](https://github.com/santanu-p/academic-beamer-slides)
[![Top language](https://img.shields.io/github/languages/top/santanu-p/academic-beamer-slides?style=flat-square)](https://github.com/santanu-p/academic-beamer-slides)
[![Repository size](https://img.shields.io/github/repo-size/santanu-p/academic-beamer-slides?style=flat-square)](https://github.com/santanu-p/academic-beamer-slides)
[![Skill version](https://img.shields.io/badge/skill_version-1.22.0-blue?style=flat-square)](CHANGELOG.md)
[![Agent Skills](https://img.shields.io/badge/Agent_Skills-compatible-6f42c1?style=flat-square)](https://agentskills.io/specification)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)](#requirements)
[![LaTeX](https://img.shields.io/badge/LaTeX-Beamer-008080?style=flat-square)](#requirements)
[![skills.sh](https://skills.sh/b/santanu-p/academic-beamer-slides)](https://skills.sh/santanu-p/academic-beamer-slides)

**An Agent Skill that teaches AI coding agents to make genuinely good academic presentations - LaTeX Beamer decks with real structure, honest numbers, and a design system instead of a stock theme.**

Works with Claude Code, Codex, Gemini CLI, Copilot/VS Code, and any other client that supports the Agent Skills specification.

---

## Why this exists

Ask an AI agent for seminar slides and you typically get the Madrid theme, topic-label titles ("Introduction", "Results"), bullet walls, a plot pasted at whatever size came out, and - worst of all - numbers that almost match the paper. This skill is the corrective: a complete working method for academic decks, distilled from presentation pedagogy (the Northwestern CLIMB scientific-talk series), typesetting practice, and hard lessons from benchmarking agent output against human review.

It is deliberately **not** a corporate deck skill. It is for conference talks, seminars, thesis defences, journal clubs, lectures, and lab meetings - audiences of professors, researchers, and students.

## What the agent gets

- **A 10-step workflow** - intake, source indexing, slide planning with validation, design, plots, tables, equations, build, a four-pass QA loop, and delivery. Nothing is improvised.
- **Content discipline** - a `CONTENT_INDEX.md` tracks every source and figure; a `SLIDE_PLAN.md` maps every claim to a source ID before any LaTeX is written; the checker cross-validates the two.
- **A design system** - four switchable white-background palettes (royal default, plum, forest, coral), six callout boxes with six *distinct* treatments (title band, rail, alert band, chip, shadow card), graph-paper **equation plates** and textbook **theorem boxes**, fact strips, section dividers, and layout patterns with a density band (content fills 65-85% of every frame - no floating text, no clipping).
- **Anti-slop writing rules** - measured numbers only as statistics, noun-phrase labels, banned template phrases, assertion titles, and a read-aloud pass. Decks must not merely be correct; they must not *read* as generated.
- **Scientific-integrity guardrails** - plots read the actual data file (the checker warns on hard-coded coordinates), accounting boundaries are stated before comparisons, limitations get their own slide, and every number on a slide traces to the index.
- **A fifth QA pass for what agents miss** - measured accessibility (palette contrast ratios; Accent is graphics-only because it fails as text), plot-honesty rules, a claim-strength audit (verbs must match evidence), notation/units consistency, citation verification (the checker cross-checks `\cite` against the .bib both ways), and portability hygiene (no absolute paths, embedded fonts, clean-copy test compile before sharing).
- **Per-user everything** - field profiles (7 fields), institution branding, bibliography style per field, deliverables (PDF, source, speaker-notes PDF, handout), exemplar-deck analysis, code/media support. Nothing personal is baked into the package.
- **Paper-to-deck pipeline** - turn a manuscript PDF into a talk: figure extraction with a manifest, section-to-slide mapping, and rules for what never crosses over.
- **Rehearsal tooling** - per-slide time markers in speaker notes, a timing checker, and the question-appendix pattern for defences.

## Does it actually help? (measured, not asserted)

The maintainers run a benchmark harness (kept in the development repository, not this release): identical task briefs and source packs, run with and without the skill, graded against a 100-point rubric (Accuracy 35 / Structure 30 / Visual 35) plus objective assertions, from the rendered PDFs.

| Configuration | Assertions | Rubric |
|---|---|---|
| With skill (2 runs) | 14/14, 13/14 | **98, 96** |
| Without skill (2 runs) | 12/14, 12/14 | 74, 69 |

**Read these as pilot results, not proof:** n=2 runs per configuration, one model family, graders from the same model family, and a rubric that partly rewards the skill's own process artefacts. The supported conclusion is narrow - *on a few synthetic tasks, the skill improves process consistency, structure, and design-system use; it does not measurably improve factual accuracy* (both configurations sit at the accuracy ceiling, because modern models copy source numbers well). A hostile audit of v1.18 (kept in the changelog) found real defects the benchmark scores had missed - clipped slides and a wrong chart in an example deck - which is why this [README](README.md) no longer calls the design "premium": it is a clean, consistent system, and the gap between its scores and its rendered output is documented in the [CHANGELOG](CHANGELOG.md) rather than hidden.

## See it first

Build the five-minute demo: scaffold a deck with `scripts/init_deck.py`, compile it, and run `scripts/render_check.py` on the PDF - the template's demo slides show the design system (four white-background palettes, the six box treatments, the equation plate, a comparison drawn as a figure) better than any screenshot.

Also known as: seminar slides, conference talk deck, thesis defence slides, journal club presentation, lecture slides, lab meeting deck, Beamer help, LaTeX slides, research presentation maker.

## Install

This is a standard Agent Skills package: a folder containing `SKILL.md`. Copy or clone the folder into your agent's skills directory, keeping the folder name `academic-beamer-slides`:

```bash
# Claude Code (personal)
git clone https://github.com/santanu-p/academic-beamer-slides.git ~/.claude/skills/academic-beamer-slides

# Claude Code (per-project)
git clone https://github.com/santanu-p/academic-beamer-slides.git .claude/skills/academic-beamer-slides
```

Other Agent Skills clients (Codex, Gemini CLI, Copilot/VS Code, …) load skills from their own skills directories - place the folder there, unchanged; the format is client-agnostic per the specification. Or download the release zip and unzip it into the skills directory. Where the skills CLI is available, one-line installs work too:

```bash
npx skills add santanu-p/academic-beamer-slides
```

Not on an Agent Skills client? `clients/` ships compact shims of the same method for AGENTS.md-based agents, GitHub Copilot, and Cursor.

Then just ask for a talk: *"Make slides for my seminar on X from this paper"* - the skill triggers on academic-presentation intent, no command needed.

## Requirements

- A LaTeX toolchain with Beamer: TeX Live recommended (`texlive-latex-recommended`, `texlive-latex-extra`, `texlive-pictures`, `texlive-science`, `texlive-fonts-recommended`, `lmodern` on Debian/Ubuntu).
- Python 3.10+ for the bundled scripts; Pillow (`pip install pillow`) for figure/resolution checks; `poppler-utils` (`pdfimages`, `pdftoppm`) for the paper-to-deck pipeline and render QA.
- Fonts: the template uses Fira Sans when available and falls back gracefully; no font is mandatory.

## Quick start (without an agent)

```bash
# scaffold a deck project
python3 scripts/init_deck.py --title "My Talk" --audience expert \
    --minutes 12 --out ./my-talk

# static QA on a deck project
python3 scripts/check_deck.py ./my-talk

# rehearsal timing from the notes' Time markers
python3 scripts/time_deck.py ./my-talk

# pull figures out of a paper PDF for a deck
python3 scripts/extract_figures.py paper.pdf ./my-talk

# compile all deliverable variants + a clean source bundle
python3 scripts/build_deck.py ./my-talk
```

## Repository layout

```
SKILL.md                     core workflow (read this first)
references/01..08            workflow, audience & narrative, plots, tables,
                             TikZ & boxes, design system, equations, QA
references/09..18            field profiles, branding, bibliography,
                             deliverables, exemplar analysis, code & media,
                             multi-user profiles, paper-to-deck, timing,
                             failure modes & accessibility
assets/beamer-template/      ready-to-compile Beamer template (4 palettes)
assets/*.template.*          CONTENT_INDEX / SLIDE_PLAN / DECK_CONFIG /
                             USER_PROFILE / EXEMPLAR_ANALYSIS templates
scripts/                     init_deck, check_deck, render_check,
                             build_deck, time_deck, extract_figures,
                             qa_receipt, check_consistency
```

## Contributing

Eval-first: most features here exist because a benchmark or a human review found a defect. See [CONTRIBUTING.md](CONTRIBUTING.md) for the loop - reproduce from a rendered page, fix at the right layer, add an eval, verify by rendering.

## License

[MIT](LICENSE). The benchmark source packs and sample decks are synthetic and may be reused freely under the same license.
