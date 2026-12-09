# Academic Beamer Slides

[![Agent Skills](https://img.shields.io/badge/Agent_Skills-compatible-6f42c1?style=flat-square)](https://agentskills.io/specification)
[![LaTeX](https://img.shields.io/badge/LaTeX-Beamer-008080?style=flat-square)](#requirements)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)](#requirements)
[![Latest release](https://img.shields.io/github/v/release/santanu-p/academic-beamer-slides?style=flat-square)](https://github.com/santanu-p/academic-beamer-slides/releases)
[![License](https://img.shields.io/github/license/santanu-p/academic-beamer-slides?style=flat-square)](LICENSE)
[![GitHub stars](https://img.shields.io/github/stars/santanu-p/academic-beamer-slides?style=flat-square&logo=github)](https://github.com/santanu-p/academic-beamer-slides/stargazers)
[![skills.sh](https://skills.sh/b/santanu-p/academic-beamer-slides)](https://skills.sh/santanu-p/academic-beamer-slides)

**Create research presentations that communicate science clearly, preserve the evidence, and look like academic talks rather than generic AI-generated slides.**

Academic Beamer Slides is an open-source [Agent Skill](https://agentskills.io/specification) for creating LaTeX Beamer presentations. It gives AI coding agents a structured workflow, a reusable visual design system, and scientific-integrity checks, from reading a source paper to delivering a compiled deck.

Designed for researchers, PhD students, faculty, and educators preparing **conference talks, research seminars, thesis defences, journal clubs, lectures, and lab meetings**.

[Installation](#installation) · [Usage](#usage) · [Features](#features) · [Quick start](#quick-start-without-an-agent) · [Benchmark](#benchmark-results) · [Changelog](CHANGELOG.md)

## Installation

The skill is distributed as a folder containing [`SKILL.md`](SKILL.md), supporting references, templates, and scripts. It is designed for Claude Code, Codex, Gemini CLI, Antigravity, and other Agent Skills-compatible clients. Client-specific shims are also provided for GitHub Copilot, Cursor, `AGENTS.md`, and `GEMINI.md` workflows.

### Quick install

With Node.js and `npx` available, run:

```bash
npx skills add santanu-p/academic-beamer-slides
```

Select your preferred agent when prompted. For the installation options below, project-scoped commands should be run from your project root; global commands can be run from anywhere.

### Choose your agent and installation scope

| Agent | Project-only | Global |
| --- | --- | --- |
| Claude Code | `npx skills add santanu-p/academic-beamer-slides --agent claude-code` | `npx skills add santanu-p/academic-beamer-slides --agent claude-code --global` |
| Codex | `npx skills add santanu-p/academic-beamer-slides --agent codex` | `npx skills add santanu-p/academic-beamer-slides --agent codex --global` |
| Gemini CLI / Antigravity | `.agents/skills/academic-beamer-slides/` | `~/.gemini/config/skills/` or `~/.agents/skills/` |
| All supported agents | `npx skills add santanu-p/academic-beamer-slides --all` | `npx skills add santanu-p/academic-beamer-slides --all --global` |

A project-only installation is available within one repository; a global installation can be used across projects. The [skills CLI](https://github.com/vercel-labs/skills) normally uses symlinks. Add `--copy` if you prefer independent copies or symlinks are unavailable. Use `--agent` to select a particular supported client rather than installing everywhere.

### Manual installation from a release

1. Open [GitHub Releases](https://github.com/santanu-p/academic-beamer-slides/releases) and download **`academic-beamer-slides-vX.Y.Z.zip`** (or **Source code (zip)**) for your chosen published version. If no release is available yet, use the repository's **Code → Download ZIP** option instead.
2. Extract the archive and rename the extracted directory to `academic-beamer-slides`.
3. Move the entire directory to the appropriate skills location:

   | Agent | Project-only | Global |
   | --- | --- | --- |
   | Claude Code | `.claude/skills/academic-beamer-slides/` | `~/.claude/skills/academic-beamer-slides/` |
   | Codex / Gemini CLI / Antigravity | `.agents/skills/academic-beamer-slides/` | `~/.agents/skills/academic-beamer-slides/` |

4. Confirm that `SKILL.md` is directly inside `academic-beamer-slides/`, alongside its supporting files. Reload your agent if it does not discover the skill.

For other clients, use their documented skills directory or follow the relevant instructions in [`clients/`](clients/). Keep the complete package rather than copying `SKILL.md` alone.

### Update the skill

For installations managed by the skills CLI, check for updates and update the appropriate scope:

```bash
# Check installed skills for available updates
npx skills check

# Update this skill in the current project
npx skills update academic-beamer-slides --project

# Or update the global installation
npx skills update academic-beamer-slides --global
```

For manually installed copies, download the desired release and replace the package, preserving any local customisations separately.

## Usage

Once installed, ask your agent for an academic presentation. Automatic discovery depends on the client; if the skill is not selected automatically, explicitly ask the agent to use `academic-beamer-slides`.

For example:

> Use academic-beamer-slides to create a 15-minute research seminar from the attached paper. The audience is physics graduate students. Use the paper's actual figures and data, explain the central equations, include limitations and references, and deliver a compiled Beamer PDF with editable LaTeX source and speaker notes.

Other example requests:

- Turn this manuscript into a 12-minute conference talk, with one main claim per slide.
- Create a journal club presentation explaining the methods, results, and limitations of this paper.
- Prepare a thesis defence deck with speaker notes, rehearsal timings, and backup slides for questions.
- Build a graduate-level lecture with clearly typeset equations, explanatory diagrams, and worked examples.

For best results, provide source papers or notes, available figures and data, the intended audience, talk duration, and any institutional branding or bibliography requirements.

## Why this skill exists

Unstructured requests for academic slides can produce generic themes, topic-label titles, dense bullet lists, poorly sized figures, and numerical claims that are difficult to trace. Academic presentations need a different approach: an evidence-led narrative, readable mathematics, accurate visuals, and slides built around the audience's understanding.

This skill draws on scientific-presentation pedagogy, including Northwestern's CLIMB scientific-talk series, LaTeX typesetting practice, and lessons from evaluating agent-generated decks. It is deliberately focused on academic communication rather than corporate presentations.

## Features

| Capability | What the skill provides |
| --- | --- |
| Research-grounded content | Source and figure indexing in `CONTENT_INDEX.md`, claim-to-source mapping in `SLIDE_PLAN.md`, and consistency checks before writing slides. |
| Academic storytelling | Assertion-style titles, audience-aware structure, concise labels, and a read-aloud review. |
| Beamer design system | Four white-background palettes, six distinct callout styles, equation plates, theorem boxes, fact strips, section dividers, and layout patterns. |
| Scientific integrity | Data-backed plots, traceable numbers, explicit comparison boundaries, evidence-appropriate claims, and dedicated limitations coverage. |
| Mathematics and figures | Structured equations, notation and unit consistency, tables, TikZ diagrams, and figure extraction from source PDFs. |
| Quality assurance | Static checks, rendered-slide inspection, accessibility checks, citation cross-checks, and portability review. |
| Personalisation | Seven field profiles, institution branding, bibliography preferences, exemplar-deck analysis, and code/media support. |
| Rehearsal | Speaker-note time markers, timing checks, and appendix patterns for thesis defences. |
| Deliverables | Compiled PDF, editable source, speaker-notes PDF, handout, and a clean source bundle. |

These are workflow requirements and tools, not guarantees that every agent run will meet them. Review the final slides before presenting.

### A design system built for academic talks

The template includes four switchable palettes on a white background:

| Royal (default) | Plum | Forest | Coral |
| --- | --- | --- | --- |
| Royal blue | Purple | Green | Coral |

The visual system also includes six callout treatments, graph-paper equation plates, textbook-style theorem boxes, and layouts targeting 65–85% content occupancy. Accessibility guidance includes measured contrast ratios and restricting the low-contrast Accent colour to graphics rather than text.

To see the actual styles, build the bundled template using the [quick-start instructions](#quick-start-without-an-agent). Its demo frames illustrate the palettes, box treatments, equation plates, and visual comparisons.

## How it works

The core [`SKILL.md`](SKILL.md) defines a ten-step workflow. At a high level, the agent moves through:

```mermaid
flowchart TD
    A[Source papers, data and talk brief] --> B[Index sources and figures]
    B --> C[Plan slides and map claims to evidence]
    C --> D[Design and write the Beamer deck]
    D --> E[Build and render PDF]
    E --> F[Review content, layout and integrity]
    F --> G{Issues found?}
    G -->|Yes| D
    G -->|No| H[Deliver deck, source and requested variants]
```

The QA guidance includes review of plot honesty, claim strength, notation, units, citation consistency, font embedding, and compilation from a clean source copy. Automated checks support this process but do not replace reviewing the rendered slides or checking scientific conclusions against the source material.

## Requirements

| Requirement | Purpose |
| --- | --- |
| LaTeX with Beamer (TeX Live recommended) | Compile the presentation and its variants. |
| Python 3.10+ | Run the bundled tools. |
| Pillow | Figure and resolution checks. |
| Poppler utilities | PDF figure extraction and rendered-slide QA (`pdfimages`, `pdftoppm`). |
| Node.js / npm | Install through `npx skills` (not required for manual installation). |

The template uses Fira Sans when available and provides a fallback; Fira Sans is optional.

### Debian / Ubuntu

```bash
sudo apt update
sudo apt install texlive-xetex texlive-latex-recommended texlive-latex-extra \
    texlive-bibtex-extra biber texlive-pictures texlive-science \
    texlive-fonts-recommended lmodern poppler-utils python3 python3-venv

python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install Pillow
```

On macOS or Windows, install a TeX distribution, Python, Pillow, and Poppler using the appropriate installer or package manager. Make sure their command-line executables are available to your agent. (On Windows, invoke `python` rather than `python3` if `python3` opens the Microsoft Store alias.)

## Quick start (without an agent)

The bundled scripts can also be used independently. Clone the repository, install the requirements above, and run the following commands from the repository root:

```bash
git clone https://github.com/santanu-p/academic-beamer-slides.git
cd academic-beamer-slides
```

```bash
# 1. Scaffold a deck project (single source in slides.tex + wrapper main/notes/handout.tex)
python scripts/init_deck.py --title "My Talk" --audience expert \
    --minutes 12 --palette royal --out ./my-talk

# 2. Validate SLIDE_PLAN.md against CONTENT_INDEX.md before writing LaTeX
python scripts/check_deck.py ./my-talk --plan-only

# 3. Edit slides.tex / sections/*.tex, then run static QA
python scripts/check_deck.py ./my-talk --min-score 90

# 4. Compile deliverable variants, QA page images, and clean source bundle
python scripts/build_deck.py ./my-talk --variants pdf,notes,handout

# 5. Run rendered-PDF gate (Type 3 check, footline collision, ink coverage, contact sheet)
python scripts/render_check.py ./my-talk

# 6. Review rehearsal timings and bind QA receipt
python scripts/time_deck.py ./my-talk
python scripts/qa_receipt.py ./my-talk --strict
```

For a paper-based talk, use the figure extraction tool after scaffolding, with the path to your source PDF:

```bash
python scripts/extract_figures.py paper.pdf ./my-talk
```

See `render_check.py` command-line options for customizing DPI or saving pages:

```bash
python scripts/render_check.py --help
```

Use the checker output to guide revisions, rebuild, and inspect the resulting slides again.

## Benchmark results

The development benchmark compares agent runs with and without the skill on identical synthetic briefs and source packs. Rendered PDFs are evaluated against objective assertions and a 100-point rubric: Accuracy (35), Structure (30), and Visual (35).

| Configuration | Objective assertions (two runs) | Rubric scores / 100 | Mean score / 100 |
| --- | --- | --- | ---: |
| With skill | 14/14, 13/14 | 98, 96 | **97.0** |
| Without skill | 12/14, 12/14 | 74, 69 | 71.5 |

The observed difference in mean rubric score is 25.5 points. This is a descriptive result from the pilot, not an estimate of general performance.

**Limitations:** There were only two runs per configuration, one model family, graders from that same family, and a rubric partly aligned with the skill's process artefacts. The benchmark harness is kept in the development repository and is not included in this distribution. The pilot suggests improvements in process consistency, structure, and design-system use; it did not detect an improvement in factual accuracy, with both configurations reaching the accuracy ceiling.

An independent critical review is not implied: the documented audit of v1.18 identified clipped slides and an incorrect chart that the benchmark had missed. See [`CHANGELOG.md`](CHANGELOG.md) for the findings and subsequent changes. Human review of generated slides remains essential.

## Repository layout

```text
academic-beamer-slides/
├── SKILL.md                  # Core workflow and agent instructions
├── references/               # Detailed guidance (01–18)
├── assets/
│   ├── beamer-template/      # Beamer template and four palettes
│   └── *.template.*          # Content, planning and profile templates
├── scripts/                  # Scaffolding, extraction, builds and QA
├── clients/                  # Client-specific integration shims
├── tests/                    # Automated script, template and consistency suite
├── .github/workflows/        # CI checks and automated versioned releases
├── CHANGELOG.md              # Version history and audit findings
├── CONTRIBUTING.md           # Contribution and evaluation workflow
└── LICENSE                   # MIT license
```

Reference topics include audience and narrative, plots, tables, TikZ, design, equations, QA, field profiles, branding, bibliography, deliverables, exemplar analysis, code and media, multi-user profiles, paper-to-deck conversion, timing, failure modes, and accessibility. The `scripts/` directory includes `init_deck`, `check_deck`, `render_check`, `build_deck`, `time_deck`, `extract_figures`, `qa_receipt`, and `check_consistency`.

## Troubleshooting

| Issue | What to check |
| --- | --- |
| The agent does not discover the skill | Check the installation scope, folder name, and location of `SKILL.md`. Reload the client and explicitly request the skill. |
| LaTeX compilation fails | Inspect the build log and check that the required TeX packages and executable are installed. |
| Figure extraction or rendering fails | Verify that Poppler utilities are installed and available on your PATH. |
| Python reports a missing Pillow module | Install Pillow in the same Python environment used to run the scripts. |
| Slides are clipped or a figure is misleading | Inspect the rendered PDF and original source, correct the layout or content, and repeat QA. |

## Contributing

Contributions are welcome, especially reproducible reports of scientific, layout, accessibility, and portability defects. The project follows an evaluation-first approach: reproduce the problem from a rendered slide, fix it at the appropriate layer, add an evaluation where possible, and verify the rendered result.

See [`CONTRIBUTING.md`](CONTRIBUTING.md) for details. Report bugs or propose improvements through [GitHub Issues](https://github.com/santanu-p/academic-beamer-slides/issues). When reporting a problem, include the skill version, agent, relevant logs or slide excerpts, and expected behaviour; share source material only if you have permission to do so.

## License

Distributed under the [MIT License](LICENSE). The project's synthetic benchmark source packs and sample decks may be reused under the same license. Third-party papers, figures, logos, and other materials used in generated decks remain subject to their respective licences.

If the skill helps with your research or teaching, consider [starring the repository](https://github.com/santanu-p/academic-beamer-slides/stargazers).
