"""Consistency, template, asset, and skill-contract tests (TDD RED->GREEN)."""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_check_consistency_passes_cross_platform() -> None:
    proc = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "check_consistency.py")],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    data = json.loads(proc.stdout)
    assert proc.returncode == 0, f"Consistency check failed: {data}"
    assert data["ok"] is True
    assert data["failures"] == []


def test_eqplate_uses_high_contrast_ink_and_optional_tcb_args() -> None:
    tex = (ROOT / "assets" / "beamer-template" / "main.tex").read_text(encoding="utf-8")
    eq_block = re.search(r"\\newtcolorbox\{eqplateinternal\}.*?(?=% ----------|% theorembox)", tex, re.S)
    assert eq_block is not None
    block = eq_block.group(0)
    assert "eqplate" in block
    assert "text=white" not in block, "eqplate chip must not set white text on Accent"
    assert "text=Ink" in block
    assert "NewDocumentEnvironment{eqplate}" in block or "eqnum" in block
    assert "\\IfFileExists{figures/pgfplots_style.tex}" in tex


def test_template_enables_fira_sans_safely_and_pdf_metadata() -> None:
    tex = (ROOT / "assets" / "beamer-template" / "main.tex").read_text(encoding="utf-8")
    assert "\\usepackage{iftex}" in tex
    assert "\\IfFontExistsTF{Fira Sans}" in tex
    assert "\\usepackage{etoolbox}" in tex
    assert "\\usepackage{hyperref}" not in tex, "Beamer loads hyperref internally; use \\hypersetup"
    assert "\\hypersetup{" in tex


def test_matplotlib_beamer_supports_v18_white_palettes() -> None:
    import matplotlib as mpl

    saved = mpl.rcParams.copy()
    sys.path.insert(0, str(ROOT / "assets" / "plot-style"))
    try:
        import importlib
        import matplotlib_beamer as mb

        importlib.reload(mb)
        assert hasattr(mb, "PALETTES"), "Must expose all four v1.8 palettes"
        for name in ("royal", "plum", "forest", "coral"):
            assert name in mb.PALETTES
            assert mb.PALETTES[name]["paper"] == "#FFFFFF"
        assert mb.PALETTES["royal"]["primary"] == "#1D4ED8"
        assert mb.PALETTES["royal"]["accent"] == "#F59E0B"
        mb.use_beamer_style(palette="forest")

        assert mpl.rcParams["axes.facecolor"] == "#FFFFFF"
        assert mpl.rcParams["axes.grid.axis"] == "y"
        assert mpl.rcParams["axes.edgecolor"] == "#181A1F"
        keys = set(mpl.rcParams["axes.prop_cycle"].keys)
        assert "color" in keys and ("linestyle" in keys or "marker" in keys)
    finally:
        mpl.rcParams.update(saved)
        sys.path.pop(0)


def test_pgfplots_style_prevents_overflow_and_low_contrast_accent() -> None:
    sty = (ROOT / "assets" / "plot-style" / "pgfplots_style.tex").read_text(encoding="utf-8")
    assert "acadplot box/.style" in sty or "acadplot-box/.style" in sty
    assert "0.36\\textheight" in sty or "0.38\\textheight" in sty
    assert "ymajorgrids=true" in sty
    # Accent yellow/amber should not be in the primary curve cycle list on white
    cycle_line = [ln for ln in sty.splitlines() if "cycle list" in ln]
    assert cycle_line and "Accent" not in cycle_line[0]


def test_deliverable_wrappers_and_templates_have_no_stale_references() -> None:
    handout = (ROOT / "assets" / "deliverables" / "handout.tex").read_text(encoding="utf-8")
    notes = (ROOT / "assets" / "deliverables" / "notes.tex").read_text(encoding="utf-8")
    plan_tmpl = (ROOT / "assets" / "SLIDE_PLAN.template.md").read_text(encoding="utf-8")
    assert "main-body.tex" not in handout
    assert "main-body.tex" not in notes
    assert "dark title" not in plan_tmpl.lower()


def test_skill_frontmatter_and_step_placement() -> None:
    skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
    fm = skill.split("---", 2)[1]
    assert "Bash(python:*)" in fm
    assert "Bash(biber:*)" in fm
    assert "Bash(pdftoppm:*)" in fm
    assert "0.38\\\\textheight" not in skill
    # init_deck.py should appear in Step 0, and render_check.py should appear in Step 9
    step0 = skill.split("### Step 0")[1].split("### Step 1")[0]
    step9 = skill.split("### Step 9")[1].split("## Improving")[0]
    assert "init_deck.py" in step0
    assert "render_check.py" in step9


def test_clients_and_references_updated() -> None:
    for name in ("AGENTS.md", "copilot-instructions.md", "cursor-rules.mdc", "GEMINI.md"):
        p = ROOT / "clients" / name
        assert p.exists(), f"Missing client shim {name}"
        txt = p.read_text(encoding="utf-8")
        assert "render_check.py" in txt
        assert "qa_receipt.py" in txt
        assert "build_deck.py" in txt

    ref06 = (ROOT / "references" / "06-design-system-colors-fonts.md").read_text(encoding="utf-8")
    ref08 = (ROOT / "references" / "08-quality-checklist-and-evals.md").read_text(encoding="utf-8")
    ref10 = (ROOT / "references" / "10-institution-branding.md").read_text(encoding="utf-8")
    assert "0.38\\\\textheight" not in ref06
    assert "render_check.py" in ref08
    assert "Top-5" not in ref10


def test_matplotlib_beamer_plots_and_bars_render_cleanly(tmp_path: Path) -> None:
    import matplotlib as mpl

    saved = mpl.rcParams.copy()
    sub = tmp_path / "figures"
    sub.mkdir()
    cfg = tmp_path / "DECK_CONFIG.yaml"
    cfg.write_text('palette: "plum"\n', encoding="utf-8")
    sys.path.insert(0, str(ROOT / "assets" / "plot-style"))
    old_cwd = Path.cwd()
    try:
        import importlib
        import os
        os.chdir(sub)
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        import matplotlib_beamer as mb

        importlib.reload(mb)
        assert mb.load_deck_palette() == "plum"
        pal = mb.use_beamer_style()
        assert pal["primary"] == "#6D28D9"

        fig, (ax1, ax2) = plt.subplots(1, 2)
        ax1.plot([1, 2, 3], [2, 4, 3], label="Series A")
        ax1.plot([1, 2, 3], [1, 3, 5], label="Series B")
        ax2.bar(["Ours", "Baseline"], [8.5, 43.0])
        out_pdf = tmp_path / "plot.pdf"
        fig.savefig(out_pdf)
        plt.close(fig)
        assert out_pdf.is_file() and out_pdf.stat().st_size > 0
    finally:
        import os
        os.chdir(old_cwd)
        mpl.rcParams.update(saved)
        sys.path.pop(0)


def test_ci_workflow_uses_linux_condition_for_poppler() -> None:
    ci = (ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
    rel = (ROOT / ".github" / "workflows" / "release.yml").read_text(encoding="utf-8")
    assert "runner.os == 'Ubuntu'" not in ci
    assert "runner.os == 'Linux'" in ci
    assert "pyyaml" in ci
    assert "pyyaml" in rel


def test_eqplate_handles_single_arg_keyval_options() -> None:
    tex = (ROOT / "assets" / "beamer-template" / "main.tex").read_text(encoding="utf-8")
    eq_block = re.search(r"\\NewDocumentEnvironment\{eqplate\}.*?\\end\{eqplateinternal\}", tex, re.S)
    assert eq_block is not None
    assert "\\in@{=}{#1}" in eq_block.group(0), "eqplate should route [width=...] options into eqplateinternal"
