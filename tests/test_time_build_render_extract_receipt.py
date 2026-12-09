"""Tests for time_deck.py, build_deck.py, render_check.py, qa_receipt.py, extract_figures.py."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"


def run_py(script: Path, *args: str, env: dict[str, str] | None = None, cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    merged_env = os.environ.copy()
    if env:
        merged_env.update(env)
    return subprocess.run(
        [sys.executable, str(script), *args],
        cwd=cwd or ROOT,
        env=merged_env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )


def _posix_shim_text(py_exe: str, script: Path) -> str:
    return f'#!/bin/sh\nexec "{py_exe}" "{script}" "$@"\n'


def make_cli_shim(bin_dir: Path, name: str, py_body: str) -> None:
    """Create a cross-platform CLI executable shim in bin_dir."""
    script = bin_dir / f"{name}_shim.py"
    script.write_text(py_body, encoding="utf-8")
    if sys.platform == "win32":
        bat = bin_dir / f"{name}.cmd"
        bat.write_text(f'@echo off\r\n"{sys.executable}" "{script}" %*\r\n', encoding="utf-8")
    else:
        sh = bin_dir / name
        sh.write_text(_posix_shim_text(sys.executable, script), encoding="utf-8", newline="\n")
        sh.chmod(0o755)


def test_time_deck_follows_slides_and_sections_with_utf8_and_json(tmp_path: Path) -> None:
    deck = tmp_path / "timed"
    (deck / "sections").mkdir(parents=True)
    (deck / "DECK_CONFIG.yaml").write_text("minutes: 5\n", encoding="utf-8")
    (deck / "main.tex").write_text("\\documentclass{beamer}\n\\input{slides}\n", encoding="utf-8")
    (deck / "slides.tex").write_text(
        "\\newcommand{\\dividerframe}[3]{\\begin{frame}[plain]\\end{frame}}\n"
        "\\begin{document}\n"
        "\\begin{frame}[fragile]{Code — update step}\n  \\note{Time: 70s.}\n\\end{frame}\n"
        "\\input{sections/results}\n"
        "\\end{document}\n",
        encoding="utf-8",
    )
    (deck / "sections" / "results.tex").write_text(
        "\\dividerframe{01}{Results}{What changed}\n"
        "\\begin{frame}{Throughput rose 3x}\n  \\note{Time: 80s.}\n\\end{frame}\n"
        "% \\begin{frame}{Commented}\n% \\note{Time: 999s.}\n% \\end{frame}\n",
        encoding="utf-8",
    )

    proc = run_py(SCRIPTS / "time_deck.py", str(deck), "--json")
    assert proc.returncode == 0, proc.stderr + proc.stdout
    data = json.loads(proc.stdout)
    assert data["total_seconds"] == 160  # 70 + 10 (divider) + 80; commented 999s excluded
    assert len(data["slides"]) == 3
    assert "Code — update step" in data["slides"][0]["title"]


def test_build_deck_reads_config_runs_two_passes_vendors_links_and_renders_pages(tmp_path: Path) -> None:
    shared = tmp_path / "paper" / "figs"
    shared.mkdir(parents=True)
    (shared / "ext.pdf").write_bytes(b"%PDF-1.4\n%external\n")

    deck = tmp_path / "deck"
    (deck / "figures" / "__pycache__").mkdir(parents=True)
    (deck / "figures" / "__pycache__" / "junk.pyc").write_bytes(b"pyc")
    (deck / "figures" / "local.pdf").write_bytes(b"%PDF-1.4\n%local\n")
    (deck / "custom.cls").write_text("% mandated class\n", encoding="utf-8")
    (deck / "USER_PROFILE.yaml").write_text("user:\n  slug: private\n", encoding="utf-8")
    (deck / "DECK_CONFIG.yaml").write_text("engine: lualatex\n", encoding="utf-8")
    (deck / "refs.bib").write_text("% short\n", encoding="utf-8")
    # Standalone main.tex (no slides.tex) with external relative figure
    (deck / "main.tex").write_text(
        "\\documentclass{beamer}\n"
        "\\begin{document}\n"
        "\\begin{frame}{External link}\n"
        "  \\includegraphics{../paper/figs/ext.pdf}\n"
        "\\end{frame}\n"
        "\\end{document}\n",
        encoding="utf-8",
    )
    (deck / "notes.tex").write_text("\\documentclass{beamer}\n\\input{slides}\n", encoding="utf-8")

    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    calls_log = tmp_path / "calls.txt"
    make_cli_shim(
        bin_dir,
        "lualatex",
        f"""import sys
from pathlib import Path
Path({str(calls_log)!r}).open("a", encoding="utf-8").write("lualatex:" + " ".join(sys.argv[1:]) + "\\n")
tex = Path(sys.argv[-1])
Path(tex.stem + ".pdf").write_bytes(b"%PDF-1.4\\n%dummy\\n")
Path(tex.stem + ".log").write_text("Output written on " + tex.stem + ".pdf (2 pages).\\n", encoding="utf-8")
print("Output written")
""",
    )
    make_cli_shim(
        bin_dir,
        "pdftoppm",
        f"""import sys
from pathlib import Path
from PIL import Image
Path({str(calls_log)!r}).open("a", encoding="utf-8").write("pdftoppm:" + " ".join(sys.argv[1:]) + "\\n")
prefix = Path(sys.argv[-1])
prefix.parent.mkdir(parents=True, exist_ok=True)
Image.new("RGB", (160, 90), "white").save(str(prefix) + "-1.png")
""",
    )
    make_cli_shim(
        bin_dir,
        "pdfinfo",
        "print('Pages:          2')\n",
    )

    proc = run_py(
        SCRIPTS / "build_deck.py",
        str(deck),
        "--variants", "pdf,notes",
        env={"PATH": str(bin_dir) + os.pathsep + os.environ.get("PATH", "")},
    )
    assert proc.returncode == 0, proc.stderr + proc.stdout
    report = json.loads(proc.stdout)
    assert report["engine"] == "lualatex"
    assert report["variants"]["pdf"]["ok"] is True
    assert report["variants"]["notes"]["ok"] is True

    calls = calls_log.read_text(encoding="utf-8").splitlines()
    lualatex_calls = [c for c in calls if c.startswith("lualatex:")]
    # Two passes per variant (4 total) even without biber!
    assert len(lualatex_calls) == 4, calls
    # QA page images rendered into build/pages/
    assert any((deck / "build" / "pages").glob("*.png"))

    # Source bundle includes custom.cls, excludes USER_PROFILE.yaml & __pycache__, vendors ../paper/figs/ext.pdf
    bundle = Path(report["source_bundle"])
    with zipfile.ZipFile(bundle) as z:
        names = set(z.namelist())
        assert "custom.cls" in names
        assert "USER_PROFILE.yaml" not in names
        assert not any("__pycache__" in n for n in names)
        assert any("ext.pdf" in n for n in names)
        bundled_main = z.read("main.tex").decode("utf-8")
        assert "../paper/figs/ext.pdf" not in bundled_main


def test_render_check_help_missing_poppler_and_checks(tmp_path: Path) -> None:
    # --help must exit 0 cleanly
    help_proc = run_py(SCRIPTS / "render_check.py", "--help")
    assert help_proc.returncode == 0, help_proc.stderr + help_proc.stdout
    assert "usage" in help_proc.stdout.lower()

    # Missing Poppler must return JSON error, not traceback
    deck = tmp_path / "rc"
    deck.mkdir()
    (deck / "main.pdf").write_bytes(b"%PDF-1.4\n")
    no_poppler = run_py(SCRIPTS / "render_check.py", str(deck), env={"PATH": str(tmp_path)})
    assert no_poppler.returncode == 1
    assert "Traceback" not in no_poppler.stderr
    err_data = json.loads(no_poppler.stdout)
    assert err_data["ok"] is False

    # Full run with Poppler shims: detects Type 3 font, footline collision, sparse ink, writes contact sheet + pages
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    make_cli_shim(
        bin_dir,
        "pdffonts",
        """print("name                                 type              encoding         emb sub uni object ID")
print("------------------------------------ ----------------- ---------------- --- --- --- ---------")
print("BadBitmap                            Type 3            Custom           yes no  no       5  0")
""",
    )
    make_cli_shim(
        bin_dir,
        "pdftotext",
        """import sys
sys.stdout.buffer.write('''<?xml version="1.0" encoding="UTF-8"?>
<doc><page width="453.54" height="255.12">
  <word xMin="50.0" yMin="232.0" xMax="120.0" yMax="243.0">Overflowing—word</word>
</page></doc>'''.encode("utf-8"))
""",
    )
    make_cli_shim(
        bin_dir,
        "pdftoppm",
        """import sys
from pathlib import Path
from PIL import Image
prefix = Path(sys.argv[-1])
prefix.parent.mkdir(parents=True, exist_ok=True)
Image.new("RGB", (320, 180), "white").save(str(prefix) + "-1.png")
""",
    )

    proc = run_py(
        SCRIPTS / "render_check.py",
        str(deck),
        env={"PATH": str(bin_dir) + os.pathsep + os.environ.get("PATH", "")},
    )
    assert proc.returncode == 1  # Type 3 font error
    data = json.loads(proc.stdout)
    assert data["ok"] is False
    assert any("Type 3" in e for e in data["errors"])
    assert any("Overflowing—word" in w for w in data["warnings"])
    assert any("sparse" in w.lower() for w in data["warnings"])
    assert Path(data["contact_sheet"]).exists()


def test_qa_receipt_and_extract_figures_contracts(tmp_path: Path) -> None:
    deck = tmp_path / "receipt"
    assert run_py(SCRIPTS / "init_deck.py", "--title", "Talk", "--out", str(deck)).returncode == 0
    (deck / "main.pdf").write_bytes(b"%PDF-1.4\n%main\n")
    (deck / "notes.pdf").write_bytes(b"%PDF-1.4\n%notes\n")

    # --strict should fail because unedited template scores < 90
    strict_proc = run_py(SCRIPTS / "qa_receipt.py", str(deck), "--strict")
    assert strict_proc.returncode == 1

    proc = run_py(SCRIPTS / "qa_receipt.py", str(deck))
    assert proc.returncode == 0
    receipt = json.loads((deck / "QA_RECEIPT.json").read_text(encoding="utf-8"))
    inputs = receipt["inputs_sha256"]
    # Must use POSIX paths and include .md/.py while excluding USER_PROFILE.yaml & output PDFs
    assert "CONTENT_INDEX.md" in inputs
    assert "SLIDE_PLAN.md" in inputs
    assert "figures/matplotlib_beamer.py" in inputs
    assert "USER_PROFILE.yaml" not in inputs
    assert "notes.pdf" not in inputs
    assert receipt["deliverables_sha256"]["main.pdf"] is not None
    assert receipt["deliverables_sha256"]["notes.pdf"] is not None

    # extract_figures --help & missing pdfimages handling
    ef_help = run_py(SCRIPTS / "extract_figures.py", "--help")
    assert ef_help.returncode == 0
    pdf = tmp_path / "paper.pdf"
    pdf.write_bytes(b"%PDF-1.4\n")
    ef_missing = run_py(SCRIPTS / "extract_figures.py", str(pdf), str(deck), env={"PATH": str(tmp_path)})
    assert ef_missing.returncode != 0
    assert "Traceback" not in ef_missing.stderr


def test_build_deck_biber_pass_and_failure(tmp_path: Path) -> None:
    deck = tmp_path / "bibdeck"
    deck.mkdir()
    (deck / "main.tex").write_text("\\documentclass{beamer}\\begin{document}\\begin{frame}{A}\\end{frame}\\end{document}\n", encoding="utf-8")
    (deck / "refs.bib").write_text("@article{K2024,\n  author={K.},\n  title={T},\n  journal={J},\n  year={2024},\n}\n", encoding="utf-8")

    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    log_file = tmp_path / "bib_calls.txt"
    make_cli_shim(
        bin_dir,
        "xelatex",
        f"""import sys
from pathlib import Path
Path({str(log_file)!r}).open("a", encoding="utf-8").write("xelatex\\n")
tex = Path(sys.argv[-1])
Path(tex.stem + ".pdf").write_bytes(b"%PDF-1.4\\n")
Path(tex.stem + ".bcf").write_text("<bcf/>\\n", encoding="utf-8")
Path(tex.stem + ".log").write_text("Output written\\n", encoding="utf-8")
""",
    )
    make_cli_shim(
        bin_dir,
        "biber",
        f"""import sys
from pathlib import Path
Path({str(log_file)!r}).open("a", encoding="utf-8").write("biber\\n")
""",
    )

    proc = run_py(SCRIPTS / "build_deck.py", str(deck), env={"PATH": str(bin_dir) + os.pathsep + os.environ.get("PATH", "")})
    assert proc.returncode == 0, proc.stderr + proc.stdout
    calls = log_file.read_text(encoding="utf-8").splitlines()
    assert calls == ["xelatex", "biber", "xelatex", "xelatex"]

    # Now make biber fail and ensure build_deck reports failure
    make_cli_shim(bin_dir, "biber", "import sys\nsys.exit(2)\n")
    fail_proc = run_py(SCRIPTS / "build_deck.py", str(deck), env={"PATH": str(bin_dir) + os.pathsep + os.environ.get("PATH", "")})
    assert fail_proc.returncode == 1
    assert json.loads(fail_proc.stdout)["ok"] is False


def test_extract_figures_writes_manifest_and_json(tmp_path: Path) -> None:
    deck = tmp_path / "efdeck"
    deck.mkdir()
    pdf = tmp_path / "paper.pdf"
    pdf.write_bytes(b"%PDF-1.4\n")
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    make_cli_shim(
        bin_dir,
        "pdfimages",
        """import sys
from pathlib import Path
from PIL import Image
prefix = Path(sys.argv[-1])
Image.new("RGB", (800, 600), "white").save(str(prefix) + "-000.png")
Image.new("RGB", (1600, 900), "white").save(str(prefix) + "-001.png")
""",
    )
    proc = run_py(
        SCRIPTS / "extract_figures.py",
        str(pdf),
        str(deck),
        "--json",
        env={"PATH": str(bin_dir) + os.pathsep + os.environ.get("PATH", "")},
    )
    assert proc.returncode == 0, proc.stderr + proc.stdout
    data = json.loads(proc.stdout)
    assert data["count"] == 2
    assert data["figures"][0]["note"] == "check resolution before hero use"
    assert data["figures"][1]["note"] == "ok"
    assert (deck / "assets" / "paper-figures" / "MANIFEST.md").is_file()


def test_build_deck_sections_vendoring_engine_allowlist_and_bcf_gate(tmp_path: Path) -> None:
    shared = tmp_path / "paper" / "figs"
    shared.mkdir(parents=True)
    (shared / "real_ext.pdf").write_bytes(b"%PDF-1.4\n%real\n")
    (shared / "commented_ext.pdf").write_bytes(b"%PDF-1.4\n%secret\n")

    deck = tmp_path / "secdeck"
    (deck / "sections").mkdir(parents=True)
    # Untrusted engine in config must be rejected
    (deck / "DECK_CONFIG.yaml").write_text("engine: python\ndeliverables:\n  notes_pdf: true\n", encoding="utf-8")
    (deck / "main.tex").write_text("\\documentclass{beamer}\n\\begin{document}\\input{sections/s1}\\end{document}\n", encoding="utf-8")
    (deck / "sections" / "s1.tex").write_text(
        "\\begin{frame}{Section link}\n"
        "  \\includegraphics{../paper/figs/real_ext.pdf}\n"
        "  % \\includegraphics{../paper/figs/commented_ext.pdf}\n"
        "\\end{frame}\n",
        encoding="utf-8",
    )
    bad_eng = run_py(SCRIPTS / "build_deck.py", str(deck))
    assert bad_eng.returncode == 2

    # Valid engine + refs.bib present WITHOUT biblatex active (no .bcf generated): must NOT fail invoking biber!
    (deck / "DECK_CONFIG.yaml").write_text("engine: xelatex\ndeliverables:\n  notes_pdf: true\n  handout_pdf: false\n", encoding="utf-8")
    (deck / "refs.bib").write_text("@article{K2024,\n  author={K},\n  title={T},\n  year={2024},\n}\n", encoding="utf-8")
    (deck / "notes.tex").write_text("\\documentclass{beamer}\n\\input{slides}\n", encoding="utf-8")

    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    make_cli_shim(
        bin_dir,
        "xelatex",
        """import sys
from pathlib import Path
tex = Path(sys.argv[-1])
Path(tex.stem + ".pdf").write_bytes(b"%PDF-1.4\\n")
Path(tex.stem + ".log").write_text("Output written\\n", encoding="utf-8")
""",
    )
    make_cli_shim(bin_dir, "biber", "import sys\nsys.exit(2)\n")

    proc = run_py(
        SCRIPTS / "build_deck.py",
        str(deck),
        env={"PATH": str(bin_dir) + os.pathsep + os.environ.get("PATH", "")},
    )
    assert proc.returncode == 0, proc.stderr + proc.stdout
    report = json.loads(proc.stdout)
    # Configured deliverables.notes_pdf: true should build notes automatically
    assert "pdf" in report["variants"] and "notes" in report["variants"]

    with zipfile.ZipFile(report["source_bundle"]) as z:
        names = set(z.namelist())
        assert "_external/real_ext.pdf" in names
        assert "_external/commented_ext.pdf" not in names
        sec = z.read("sections/s1.tex").decode("utf-8")
        # Root-relative path for LaTeX compiling from bundle root
        assert "{_external/real_ext.pdf}" in sec
        assert "../_external" not in sec
        assert "slides.tex" in names


def test_build_deck_toolchain_missing_bad_variants_and_compile_error(tmp_path: Path) -> None:
    deck = tmp_path / "errdeck"
    deck.mkdir()
    (deck / "main.tex").write_text("\\documentclass{beamer}\\begin{document}\\end{document}\n", encoding="utf-8")

    bad_var = run_py(SCRIPTS / "build_deck.py", str(deck), "--variants", "bogus")
    assert bad_var.returncode == 2

    missing = run_py(SCRIPTS / "build_deck.py", str(deck), "--engine", "lualatex", env={"PATH": str(tmp_path)})
    assert missing.returncode == 0
    mdata = json.loads(missing.stdout)
    assert mdata["toolchain_missing"] is True
    assert Path(mdata["source_bundle"]).is_file()

    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    make_cli_shim(
        bin_dir,
        "xelatex",
        """import sys
from pathlib import Path
Path("main.log").write_text("! Undefined control sequence.\\nl.5 \\\\badcmd\\n", encoding="utf-8")
sys.exit(1)
""",
    )
    fail = run_py(SCRIPTS / "build_deck.py", str(deck), "--engine", "xelatex", env={"PATH": str(bin_dir) + os.pathsep + os.environ.get("PATH", "")})
    assert fail.returncode == 1
    fdata = json.loads(fail.stdout)
    assert fdata["ok"] is False
    assert fdata["variants"]["pdf"]["latex_errors"] >= 1


def test_render_check_clean_non_main_and_qa_receipt_strict(tmp_path: Path) -> None:
    deck = tmp_path / "cleanrc"
    (deck / "sections").mkdir(parents=True)
    (deck / "CONTENT_INDEX.md").write_text("# Index\n| S01 | paper | p1 | 5 K | f | core | primary | cite |\n", encoding="utf-8")
    (deck / "SLIDE_PLAN.md").write_text("# Plan\n| 1 | Claim | idea | text | S01 | 60 | - |\n", encoding="utf-8")
    (deck / "DECK_CONFIG.yaml").write_text("title: Clean\naudience: expert\nminutes: 5\n", encoding="utf-8")
    (deck / "main.tex").write_text("\\documentclass{beamer}\\begin{document}\\begin{frame}{Valid assertion}\\note{Time: 60s.}\\end{frame}\\end{document}\n", encoding="utf-8")
    (deck / "main.pdf").write_bytes(b"%PDF-1.4\n")
    (deck / "notes.pdf").write_bytes(b"%PDF-1.4\n")

    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    make_cli_shim(bin_dir, "pdffonts", "print('name type\\n--- ---\\nFiraSans Type 1C yes\\n')\n")
    make_cli_shim(
        bin_dir,
        "pdftotext",
        "import sys\nsys.stdout.buffer.write(b'<doc><page width=\"453.54\" height=\"255.12\"><word xMin=\"10\" yMin=\"236\" xMax=\"50\" yMax=\"244\">Footer</word></page></doc>')\n",
    )
    make_cli_shim(
        bin_dir,
        "pdftoppm",
        """import sys
from pathlib import Path
from PIL import Image, ImageDraw
prefix = Path(sys.argv[-1])
prefix.parent.mkdir(parents=True, exist_ok=True)
im = Image.new("RGB", (320, 180), "white")
ImageDraw.Draw(im).rectangle([20, 20, 300, 140], fill="black")
im.save(str(prefix) + "-1.png")
""",
    )
    env = {"PATH": str(bin_dir) + os.pathsep + os.environ.get("PATH", "")}

    # --no-save-pages on notes.pdf produces notes-contact-sheet.png and leaves pages_dir None
    rc_notes = run_py(SCRIPTS / "render_check.py", str(deck / "notes.pdf"), "--no-save-pages", env=env)
    assert rc_notes.returncode == 0, rc_notes.stderr + rc_notes.stdout
    ndata = json.loads(rc_notes.stdout)
    assert ndata["ok"] is True
    assert ndata["warnings"] == []
    assert ndata["pages_dir"] is None
    assert Path(ndata["contact_sheet"]).name == "notes-contact-sheet.png"

    # qa_receipt --strict passes on clean deck + clean render_check
    strict_ok = run_py(SCRIPTS / "qa_receipt.py", str(deck), "--strict", env=env)
    assert strict_ok.returncode == 0, strict_ok.stderr + strict_ok.stdout
    receipt = json.loads((deck / "QA_RECEIPT.json").read_text(encoding="utf-8"))
    assert receipt["render_ok"] is True

    # Now make pdffonts report Type 3 and verify qa_receipt --strict fails
    make_cli_shim(bin_dir, "pdffonts", "print('name type\\n--- ---\\nBad Type 3 no\\n')\n")
    strict_fail = run_py(SCRIPTS / "qa_receipt.py", str(deck), "--strict", env=env)
    assert strict_fail.returncode == 1
    assert json.loads((deck / "QA_RECEIPT.json").read_text(encoding="utf-8"))["render_ok"] is False


def test_build_deck_bibtex_pass_and_failure(tmp_path: Path) -> None:
    deck = tmp_path / "bibtexdeck"
    deck.mkdir()
    (deck / "main.tex").write_text(
        "\\documentclass{beamer}\\begin{document}\\begin{frame}{A}\\cite{K2024}\\end{frame}\\bibliography{refs}\\end{document}\n",
        encoding="utf-8",
    )
    (deck / "refs.bib").write_text("@article{K2024,\n  author={K.},\n  title={T},\n  journal={J},\n  year={2024},\n}\n", encoding="utf-8")

    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    log_file = tmp_path / "bibtex_calls.txt"
    make_cli_shim(
        bin_dir,
        "xelatex",
        f"""import sys
from pathlib import Path
Path({str(log_file)!r}).open("a", encoding="utf-8").write("xelatex\\n")
tex = Path(sys.argv[-1])
Path(tex.stem + ".pdf").write_bytes(b"%PDF-1.4\\n")
Path(tex.stem + ".aux").write_text("\\\\citation{{K2024}}\\n\\\\bibdata{{refs}}\\n", encoding="utf-8")
Path(tex.stem + ".log").write_text("Output written\\n", encoding="utf-8")
""",
    )
    make_cli_shim(
        bin_dir,
        "bibtex",
        f"""import sys
from pathlib import Path
Path({str(log_file)!r}).open("a", encoding="utf-8").write("bibtex\\n")
""",
    )

    proc = run_py(SCRIPTS / "build_deck.py", str(deck), env={"PATH": str(bin_dir) + os.pathsep + os.environ.get("PATH", "")})
    assert proc.returncode == 0, proc.stderr + proc.stdout
    calls = log_file.read_text(encoding="utf-8").splitlines()
    assert calls == ["xelatex", "bibtex", "xelatex", "xelatex"]

    # Now make bibtex fail and ensure build_deck reports failure
    make_cli_shim(bin_dir, "bibtex", "import sys\nsys.exit(2)\n")
    fail_proc = run_py(SCRIPTS / "build_deck.py", str(deck), env={"PATH": str(bin_dir) + os.pathsep + os.environ.get("PATH", "")})
    assert fail_proc.returncode == 1
    assert json.loads(fail_proc.stdout)["ok"] is False


def test_time_deck_cp1252_mid_input_order_and_build_edge_cases(tmp_path: Path) -> None:
    deck = tmp_path / "edge_deck"
    (deck / "sections").mkdir(parents=True)
    (deck / "figures").mkdir()
    (deck / "figures" / "main.pdf").write_bytes(b"%PDF-1.4\n%nested\n")
    (deck / "preamble.tex").write_text("\\newcommand{\\helper}{\\begin{frame}{Macro}\\end{frame}}\n", encoding="utf-8")
    (deck / "main.tex").write_text(
        "\\documentclass[aspectratio=169]{univbeamer}\n"
        "\\input{preamble}\n"
        "\\begin{document}\n"
        "\\begin{frame}{Opening — α test}\n\\note{Time: 30s.}\n\\end{frame}\n"
        "\\input{sections/middle}\n"
        "\\begin{frame}{Closing gain}\n\\note{Time: 30s.}\n\\end{frame}\n"
        "\\end{document}\n",
        encoding="utf-8",
    )
    (deck / "sections" / "middle.tex").write_text("\\begin{frame}{Middle beat}\n\\note{Time: 60s.}\n\\end{frame}\n", encoding="utf-8")
    (deck / "notes.tex").write_text("\\PassOptionsToClass{notes}{beamer}\n\\input{slides}\n", encoding="utf-8")
    (deck / "DECK_CONFIG.yaml").write_text("title: Edge\nminutes: 2\n", encoding="utf-8")
    (deck / "sources.bib").write_text("@article{K2024,\n  author={K.},\n  title={T},\n  year={2024},\n}\n", encoding="utf-8")

    # 1. time_deck preserves mid-document \input order and ignores preamble macros
    td_json = run_py(SCRIPTS / "time_deck.py", str(deck), "--json")
    assert td_json.returncode == 0, td_json.stderr
    titles = [s["title"] for s in json.loads(td_json.stdout)["slides"]]
    assert titles == ["Opening — α test", "Middle beat", "Closing gain"]

    # 2. time_deck human table survives Windows cp1252 console encoding without UnicodeEncodeError
    td_human = run_py(SCRIPTS / "time_deck.py", str(deck), env={"PYTHONIOENCODING": "cp1252"})
    assert td_human.returncode == 0, td_human.stderr

    # 3. _strip_documentclass strips custom non-beamer classes when syncing standalone main.tex
    sys.path.insert(0, str(SCRIPTS))
    try:
        import build_deck as bd
        stripped = bd._strip_documentclass("\\documentclass[aspectratio=169]{univbeamer}\n\\begin{document}\n")
        assert "\\documentclass" not in stripped
    finally:
        sys.path.pop(0)

    # 4. Stale .bcf must not hijack a natbib/bibtex build, and missing biber with live .bcf must fail
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    calls_log = tmp_path / "calls.txt"
    (deck / "main.bcf").write_text("<stale/>\n", encoding="utf-8")
    make_cli_shim(
        bin_dir,
        "xelatex",
        f"""import sys
from pathlib import Path
Path({str(calls_log)!r}).open("a", encoding="utf-8").write("xelatex\\n")
tex = Path(sys.argv[-1])
Path(tex.stem + ".pdf").write_bytes(b"%PDF-1.4\\n")
Path(tex.stem + ".aux").write_text("\\\\citation{{K2024}}\\n\\\\bibdata{{sources}}\\n", encoding="utf-8")
Path(tex.stem + ".log").write_text("Output written\\n", encoding="utf-8")
""",
    )
    make_cli_shim(
        bin_dir,
        "bibtex",
        f"""import sys
from pathlib import Path
Path({str(calls_log)!r}).open("a", encoding="utf-8").write("bibtex\\n")
""",
    )
    ok_bib = run_py(SCRIPTS / "build_deck.py", str(deck), env={"PATH": str(bin_dir)})
    assert ok_bib.returncode == 0, ok_bib.stderr + ok_bib.stdout
    assert calls_log.read_text(encoding="utf-8").splitlines() == ["xelatex", "bibtex", "xelatex", "xelatex"]

    # Missing biber when Pass 1 creates a live .bcf must fail loudly
    make_cli_shim(
        bin_dir,
        "xelatex",
        """import sys
from pathlib import Path
tex = Path(sys.argv[-1])
Path(tex.stem + ".pdf").write_bytes(b"%PDF-1.4\\n")
Path(tex.stem + ".bcf").write_text("<live/>\\n", encoding="utf-8")
Path(tex.stem + ".log").write_text("Output written\\n", encoding="utf-8")
""",
    )
    missing_biber = run_py(SCRIPTS / "build_deck.py", str(deck), env={"PATH": str(bin_dir)})
    assert missing_biber.returncode == 1
    assert json.loads(missing_biber.stdout)["ok"] is False

    # 5. qa_receipt hashes figures/main.pdf even though root main.pdf is excluded
    rec = run_py(SCRIPTS / "qa_receipt.py", str(deck), "--skip-render-check")
    assert rec.returncode == 0, rec.stderr + rec.stdout
    receipt = json.loads((deck / "QA_RECEIPT.json").read_text(encoding="utf-8"))
    assert "figures/main.pdf" in receipt["inputs_sha256"]
    assert "main.pdf" not in receipt["inputs_sha256"]

    # 6. POSIX CLI shims must use #!/bin/sh rather than /usr/bin/env sh so isolated PATH tests execute cleanly
    shim_text = _posix_shim_text("/usr/bin/python3", Path("/tmp/fake_shim.py"))
    assert shim_text.startswith("#!/bin/sh\n")
    assert "#!/usr/bin/env" not in shim_text
    if sys.platform != "win32":
        assert (bin_dir / "xelatex").read_text(encoding="utf-8").startswith("#!/bin/sh\n")
