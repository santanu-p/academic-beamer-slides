"""Tests for init_deck.py and check_deck.py (TDD RED->GREEN)."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INIT = ROOT / "scripts" / "init_deck.py"
CHECK = ROOT / "scripts" / "check_deck.py"


def run_py(script: Path, *args: str, cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(script), *args],
        cwd=cwd or ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )


def test_init_deck_single_source_wrapper_and_options(tmp_path: Path) -> None:
    deck = tmp_path / "talk"
    proc = run_py(
        INIT,
        "--title", "Quantum Sampling at Room Temperature",
        "--audience", "expert",
        "--minutes", "12",
        "--palette", "forest",
        "--engine", "lualatex",
        "--paper", "letter",
        "--out", str(deck),
    )
    assert proc.returncode == 0, proc.stderr + proc.stdout
    data = json.loads(proc.stdout)
    assert data["ok"] is True
    assert 12 <= data["suggested_content_slides"] <= 16

    main_tex = (deck / "main.tex").read_text(encoding="utf-8")
    slides_tex = (deck / "slides.tex").read_text(encoding="utf-8")
    handout_tex = (deck / "handout.tex").read_text(encoding="utf-8")
    cfg = (deck / "DECK_CONFIG.yaml").read_text(encoding="utf-8")

    # Single source of truth: main.tex wraps slides.tex; slides.tex holds the deck body
    assert "\\documentclass" in main_tex
    assert "\\input{slides}" in main_tex
    assert "\\begin{frame}" not in main_tex
    assert "\\documentclass" not in slides_tex
    assert "\\def\\acadpalette{forest}" in slides_tex
    assert "letterpaper" in handout_tex
    assert "palette: forest" in cfg
    assert "engine: lualatex" in cfg
    assert "handout_paper: letter" in cfg
    assert (deck / "figures" / "pgfplots_style.tex").exists()


def test_init_deck_skip_existing_preserves_step0_to_2_artifacts(tmp_path: Path) -> None:
    deck = tmp_path / "talk"
    deck.mkdir()
    (deck / "CONTENT_INDEX.md").write_text("# Custom Index\n| S01 | paper | x | y | - | core | peer-reviewed | cite |\n", encoding="utf-8")
    (deck / "SLIDE_PLAN.md").write_text("# Custom Plan\n| 1 | Claim | one | text | S01 | 60 | - |\n", encoding="utf-8")
    (deck / "DECK_CONFIG.yaml").write_text("title: Keep Me\nminutes: 10\n", encoding="utf-8")

    proc = run_py(INIT, "--title", "Ignored Title", "--skip-existing", "--out", str(deck))
    assert proc.returncode == 0, proc.stderr + proc.stdout
    assert "Custom Index" in (deck / "CONTENT_INDEX.md").read_text(encoding="utf-8")
    assert "Custom Plan" in (deck / "SLIDE_PLAN.md").read_text(encoding="utf-8")
    assert "Keep Me" in (deck / "DECK_CONFIG.yaml").read_text(encoding="utf-8")
    assert (deck / "main.tex").exists()
    assert (deck / "slides.tex").exists()


def test_check_deck_plan_only_without_tex_files(tmp_path: Path) -> None:
    deck = tmp_path / "plan-only"
    deck.mkdir()
    (deck / "CONTENT_INDEX.md").write_text(
        "# Index\n| ID |\n|---|\n| S1 | paper | a | b | - | core | primary | cite |\n| S02 | data | a | b | - | core | primary | own |\n",
        encoding="utf-8",
    )
    (deck / "SLIDE_PLAN.md").write_text(
        "# Plan\n| 1 | Real claim | idea | text | S1, S99 | 60 | - |\n",
        encoding="utf-8",
    )
    (deck / "DECK_CONFIG.yaml").write_text("title: Plan Test\naudience: mixed\nminutes: 12\n", encoding="utf-8")

    proc = run_py(CHECK, str(deck), "--plan-only")
    assert proc.returncode == 1
    report = json.loads(proc.stdout)
    assert report["ok"] is False
    assert any("S99" in e for e in report["errors"])
    assert not any("no .tex files found" in e for e in report["errors"])
    # S1 single-digit ID should be recognized as valid
    assert not any("S1 " in e for e in report["errors"])


def test_check_deck_fresh_scaffold_not_double_counted_and_not_deliverable(tmp_path: Path) -> None:
    deck = tmp_path / "fresh"
    assert run_py(INIT, "--title", "Fresh Talk", "--minutes", "12", "--out", str(deck)).returncode == 0
    proc = run_py(CHECK, str(deck))
    report = json.loads(proc.stdout)
    # Template has 10 regular frames + 1 \dividerframe = 11 frames (must NOT be 22)
    assert report["frames"] == 11, f"Expected 11 frames, got {report['frames']}"
    # Unedited placeholder deck must NOT score >= 90 ("deliverable")
    assert report["score"] < 90, f"Unedited template scored {report['score']}: {report}"
    assert report["band"] != "deliverable"


def test_check_deck_split_sections_comments_windows_paths_and_single_file(tmp_path: Path) -> None:
    deck = tmp_path / "split"
    (deck / "sections").mkdir(parents=True)
    (deck / "figures").mkdir()
    (deck / "data").mkdir()
    (deck / "figures" / "result.pdf").write_bytes(b"%PDF-1.4\n")
    (deck / "data" / "measurements.csv").write_text("x,y\n1,2\n", encoding="utf-8")
    (deck / "CONTENT_INDEX.md").write_text("# Index\n| S01 | paper | p.1 | 5 mW | fig1 | core | primary | cite |\n", encoding="utf-8")
    (deck / "SLIDE_PLAN.md").write_text("# Plan\n| 1 | Claim title | one | plot | S01 | 60 | hero |\n", encoding="utf-8")
    (deck / "DECK_CONFIG.yaml").write_text("title: Split Deck\naudience: expert\nminutes: 10\n", encoding="utf-8")
    (deck / "refs.bib").write_text(
        "@string{prl = {Phys. Rev. Lett.}}\n"
        "@article{Smith2024,\n  author={Smith, A.},\n  title={Work},\n  journal=prl,\n  year={2024},\n}\n",
        encoding="utf-8",
    )
    (deck / "main.tex").write_text(
        "\\documentclass[aspectratio=169]{beamer}\n"
        "\\newcommand{\\dividerframe}[3]{\\begin{frame}[plain]\\end{frame}}\n"
        "\\begin{document}\n"
        "\\input{sections/intro}\n"
        "\\end{document}\n",
        encoding="utf-8",
    )
    (deck / "sections" / "intro.tex").write_text(
        "\\dividerframe{01}{Setup}{Teaser}\n"
        "\\begin{frame}{Doping raises $T_c$ by 18 K across trials}\n"
        "  \\includegraphics[height=0.5\\textheight,width=0.9\\textwidth]{figures/result.pdf}\n"
        "  \\cite{Smith2024}\n"
        "  % \\addplot coordinates {(0,1) (1,2)};\n"
        "  % \\includegraphics{C:\\Users\\alice\\secret.png}\n"
        "  % Time: 5000s\n"
        "  \\note{Say: key point. Time: 60s.}\n"
        "\\end{frame}\n"
        "\\begin{frame}{Windows path check}\n"
        "  \\includegraphics{C:\\\\Users\\\\bob\\\\leak.png}\n"
        "  \\note{Say: bad path. Time: 60s.}\n"
        "\\end{frame}\n",
        encoding="utf-8",
    )

    proc = run_py(CHECK, str(deck))
    report = json.loads(proc.stdout)
    # figures/result.pdf in sections/intro.tex must resolve against project root
    assert not any("figure not found: figures/result.pdf" in e for e in report["errors"]), report
    # Commented-out \addplot coordinates must NOT trigger warning
    assert not any("hard-coded coordinates" in w for w in report["warnings"]), report
    # @string in refs.bib must NOT trigger missing year warning
    assert not any("prl" in w and "year" in w for w in report["warnings"]), report
    # Windows absolute path C:\Users\bob\leak.png must trigger portability warning
    assert any("absolute" in w.lower() for w in report["warnings"]), report
    # Single-file mode must not crash or fail on figures/result.pdf
    single = run_py(CHECK, str(deck / "main.tex"))
    single_report = json.loads(single.stdout)
    assert single_report["frames"] == 3
    assert not any("figure not found: figures/result.pdf" in e for e in single_report["errors"])


def test_check_deck_min_score_flag(tmp_path: Path) -> None:
    deck = tmp_path / "minscore"
    assert run_py(INIT, "--title", "Talk", "--out", str(deck)).returncode == 0
    proc = run_py(CHECK, str(deck), "--min-score", "90")
    assert proc.returncode == 1


def test_init_deck_special_titles_and_hypersetup(tmp_path: Path) -> None:
    deck = tmp_path / "special"
    title = r"Results [2024]: $\alpha$-scaling & 100% yield in \textbf{Ni}"
    proc = run_py(INIT, "--title", title, "--out", str(deck))
    assert proc.returncode == 0, proc.stderr + proc.stdout
    slides = (deck / "slides.tex").read_text(encoding="utf-8")
    cfg = (deck / "DECK_CONFIG.yaml").read_text(encoding="utf-8")
    # Short title optional arg must not contain unescaped ] or broken $, %, &
    m = __import__("re").search(r"\\title\[([^\]]*)\]\{([^\n]*)\}", slides)
    assert m is not None
    short_tex, full_tex = m.group(1), m.group(2)
    assert short_tex.count("$") % 2 == 0
    assert r"\&" in short_tex and r"\%" in short_tex
    assert r"\&" in full_tex and r"\%" in full_tex
    assert not __import__("re").search(r"(?<!\\)[%&]", short_tex)
    assert not __import__("re").search(r"(?<!\\)[%&]", full_tex)
    hp = __import__("re").search(r"pdftitle=\{([^}]*)\}", slides)
    assert hp is not None and not __import__("re").search(r"(?<!\\)[%&]", hp.group(1))
    assert "pdftitle={Full Presentation Title}" not in slides
    # YAML must parse cleanly with PyYAML and retain raw unescaped title
    import yaml
    parsed = yaml.safe_load(cfg)
    assert parsed["title"] == title


def test_check_deck_acadplot_box_dot_filenames_and_deck_utils_edges(tmp_path: Path) -> None:
    sys.path.insert(0, str(ROOT / "scripts"))
    try:
        import _deck_utils as du
        assert du.strip_tex_comments(r"100\\% real comment").strip() == r"100\\"
        (tmp_path / "DECK_CONFIG.yaml").write_text('venue: ""\nminutes: 12.5\ndeliverables:\n  notes_pdf: true\n', encoding="utf-8")
        cfg = du.parse_deck_config(tmp_path)
        assert cfg["venue"] == ""
        assert cfg["minutes"] == 12.5
        assert cfg["deliverables.notes_pdf"] is True
    finally:
        sys.path.pop(0)

    deck = tmp_path / "dotfigs"
    (deck / "figures").mkdir(parents=True)
    (deck / "sections").mkdir()
    (deck / "figures" / "fig1.2.pdf").write_bytes(b"%PDF-1.4\n")
    (deck / "CONTENT_INDEX.md").write_text("# Index\n| S01 | paper | p.1 | 5 K | f | core | primary | cite |\n", encoding="utf-8")
    (deck / "SLIDE_PLAN.md").write_text("# Plan\n| 1 | Claim | idea | plot | S01 | 60 | hero |\n", encoding="utf-8")
    (deck / "DECK_CONFIG.yaml").write_text("title: Clean\naudience: expert\nminutes: 10\n", encoding="utf-8")
    (deck / "refs.bib").write_text(
        "@article{A2024,\n  author={A},\n  title={Year of the Tiger},\n  date={2024-05-01},\n}\n",
        encoding="utf-8",
    )
    (deck / "main.tex").write_text("\\documentclass{beamer}\n\\begin{document}\n\\input{sections/p1}\n\\end{document}\n", encoding="utf-8")
    (deck / "sections" / "p1.tex").write_text(
        "\\begin{frame}{Hero fit confirms 18 K shift}\n"
        "  \\begin{tikzpicture}\\begin{axis}[acadplot box]\\end{axis}\\end{tikzpicture}\n"
        "  \\begin{resultbox}[title=Result]Shift is 18 K.\\end{resultbox}\n"
        "  \\includegraphics{figures/fig1.2}\n"
        "  \\autocite{A2024}\\nocite{*}\n"
        "  \\note{Say: clean. Time: 60s.}\n"
        "\\end{frame}\n",
        encoding="utf-8",
    )
    proc = run_py(CHECK, str(deck), "--min-score", "90")
    report = json.loads(proc.stdout)
    assert proc.returncode == 0, report
    assert report["score"] == 100


def test_init_deck_refuses_non_empty_unless_force_and_check_deck_warnings(tmp_path: Path) -> None:
    from PIL import Image

    deck = tmp_path / "warnings_deck"
    deck.mkdir()
    (deck / "keep.txt").write_text("hi", encoding="utf-8")
    refuse = run_py(INIT, "--title", "Refuse", "--out", str(deck))
    assert refuse.returncode == 2
    forced = run_py(INIT, "--title", "Forced", "--force", "--out", str(deck))
    assert forced.returncode == 0

    (deck / "figures" / "tiny.png").parent.mkdir(parents=True, exist_ok=True)
    Image.new("RGB", (600, 400), "white").save(deck / "figures" / "tiny.png")
    (deck / "data" / "d.csv").write_text("x,y\n1,2\n", encoding="utf-8")
    (deck / "CONTENT_INDEX.md").write_text("# Index\n| S01 | paper | p1 | 5 K | fig | core | primary | cite |\n", encoding="utf-8")
    (deck / "SLIDE_PLAN.md").write_text("# Plan\n| 1 | Claim | idea | plot | S01 | 60 | hero |\n", encoding="utf-8")
    (deck / "DECK_CONFIG.yaml").write_text("title: W\naudience: expert\nminutes: 1\n", encoding="utf-8")
    (deck / "refs.bib").write_text("@article{Unused2024,\n  author={U},\n  title={U},\n  year={2024},\n}\n", encoding="utf-8")
    (deck / "slides.tex").write_text(
        "\\begin{document}\n"
        "\\begin{frame}{Results}\n"
        "  \\includegraphics[width=0.9\\textwidth]{figures/tiny.png}\n"
        "  \\begin{resultbox}[title=Result]May clip.\\end{resultbox}\n"
        "  \\begin{tabular}{|l|r|}\\hline A & B \\\\\\hline\\end{tabular}\n"
        "  \\begin{axis}[width=0.6\\textwidth]\\addplot coordinates {(0,1)(1,2)};\\end{axis}\n"
        "  {\\tiny too small} \\cite{Missing2025}\n"
        "  \\note{Time: 100s.}\n"
        "\\end{frame}\n"
        "\\end{document}\n",
        encoding="utf-8",
    )

    proc = run_py(CHECK, str(deck))
    assert proc.returncode == 1
    rep = json.loads(proc.stdout)
    assert any("vertical rule" in e for e in rep["errors"])
    warns = "\n".join(rep["warnings"])
    for needle in ("label, not an assertion", "low-resolution", "overflow guard", "hard-coded coordinates", "\\tiny", "Missing2025", "Unused2024", "over the 1-minute", "over 90s"):
        assert needle in warns, f"Missing expected warning '{needle}' in: {warns}"


def test_check_deck_excludes_preamble_inputs_and_enforces_textheight(tmp_path: Path) -> None:
    deck = tmp_path / "preamble_test"
    (deck / "figures").mkdir(parents=True)
    (deck / "figures" / "fig.pdf").write_bytes(b"%PDF-1.4\n")
    (deck / "CONTENT_INDEX.md").write_text("# Index\n| S01 | p | 1 | 5 K | f | core | primary | cite |\n", encoding="utf-8")
    (deck / "SLIDE_PLAN.md").write_text("# Plan\n| 1 | Claim | idea | plot | S01 | 60 | hero |\n", encoding="utf-8")
    (deck / "DECK_CONFIG.yaml").write_text("title: Clean\naudience: expert\nminutes: 10\nbibliography:\n  file: sources.bib\n", encoding="utf-8")
    (deck / "sources.bib").write_text("@article{S2024,\n  author={S},\n  title={NoYear},\n}\n", encoding="utf-8")
    (deck / "preamble.tex").write_text(
        "\\setbeamerfont{footline}{size=\\tiny}\n"
        "\\newcommand{\\myhelper}{\\begin{frame}{Macro}\\end{frame}}\n",
        encoding="utf-8",
    )
    (deck / "main.tex").write_text(
        "\\documentclass{beamer}\n"
        "\\input{preamble}\n"
        "\\newcommand{\\tinyurl}[1]{#1}\n"
        "\\begin{document}\n"
        "\\begin{frame}{Hero gain reaches 18 K}\n"
        "  \\includegraphics[height=0.36\\textwidth]{figures/fig.pdf}\n"
        "  \\begin{resultbox}[title=Result]May clip.\\end{resultbox}\n"
        "  \\tinyurl{https://example.org}\n"
        "  \\cite{S2024}\n"
        "  \\note{Time: 60s.}\n"
        "\\end{frame}\n"
        "\\end{document}\n",
        encoding="utf-8",
    )
    proc = run_py(CHECK, str(deck))
    rep = json.loads(proc.stdout)
    assert rep["frames"] == 1
    warns = "\n".join(rep["warnings"])
    assert "preamble.tex" not in warns
    assert "\\tiny used" not in warns
    assert "overflow guard" in warns
    assert "sources.bib" in warns or "no year/date" in warns

