#!/usr/bin/env python3
"""Build the deliverable variants of an academic Beamer deck project.

Reads the project's main.tex (and notes.tex / handout.tex wrappers when the
variant is requested), compiles with the configured engine (default xelatex,
override with --engine), runs biber when a non-trivial refs.bib is present,
renders QA page images if pdftoppm exists, and always creates a clean source
bundle zip. Diagnostics go to stderr; a JSON report goes to stdout.

If no LaTeX toolchain is installed it reports that plainly (toolchain_missing)
and still produces the source bundle — it never fabricates a PDF.

Exit codes: 0 = every requested variant ok (or source-only), 1 = a variant
failed, 2 = bad input.

Examples:
  python3 build_deck.py ./my-deck
  python3 build_deck.py ./my-deck --variants pdf,notes,handout --engine lualatex
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

VARIANT_FILES = {"pdf": "main.tex", "notes": "notes.tex", "handout": "handout.tex"}
SOURCE_SUFFIXES = {".tex", ".bib", ".md", ".yaml", ".yml", ".sty", ".py"}
SOURCE_DIRS = {"figures", "sections", "data", "assets"}


def run(cmd: list[str], cwd: Path) -> tuple[int, str]:
    proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=600)
    return proc.returncode, (proc.stdout or "") + (proc.stderr or "")


def compile_variant(project: Path, tex_name: str, engine: str, use_biber: bool,
                    shell_escape: bool = False) -> dict:
    # v1.19: shell escape is OFF unless explicitly requested — decks from
    # untrusted sources must not execute arbitrary commands at build time.
    stem = Path(tex_name).stem
    cmd = [engine, "-interaction=nonstopmode"] + (["-shell-escape"] if shell_escape else []) + [tex_name]
    code, log = run(cmd, project)
    if use_biber and code == 0:
        run(["biber", stem], project)
        run(cmd, project)
        code, log = run(cmd, project)
    pdf = project / f"{stem}.pdf"
    pages = None
    if pdf.exists() and shutil.which("pdfinfo"):
        _, info = run(["pdfinfo", str(pdf)], project)
        for line in info.splitlines():
            if line.startswith("Pages:"):
                pages = int(line.split(":", 1)[1].strip())
    warnings = log.count("Overfull") + log.count("Underfull")
    return {"variant_file": tex_name, "ok": code == 0 and pdf.exists(),
            "pdf": str(pdf) if pdf.exists() else None, "pages": pages,
            "box_warnings": warnings}


def source_bundle(project: Path) -> Path:
    out = project / "build" / f"{project.name}-source.zip"
    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(project.rglob("*")):
            rel = p.relative_to(project)
            if not p.is_file() or rel.parts[0] == "build":
                continue
            # v1.19: never bundle per-user profile data (references/15).
            if p.name == "USER_PROFILE.yaml":
                continue
            if p.suffix in SOURCE_SUFFIXES or (rel.parts and rel.parts[0] in SOURCE_DIRS):
                z.write(p, rel)
    return out


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("project", help="Deck project directory")
    p.add_argument("--variants", default="pdf", help="Comma list: pdf,notes,handout (default: pdf)")
    p.add_argument("--engine", default="xelatex", help="LaTeX engine (default: xelatex)")
    p.add_argument("--shell-escape", action="store_true", help="Enable -shell-escape (only for decks you trust)")
    args = p.parse_args()

    project = Path(args.project).expanduser().resolve()
    if not project.is_dir() or not (project / "main.tex").exists():
        print(json.dumps({"ok": False, "error": f"no main.tex in {project}"}))
        return 2

    variants = [v.strip() for v in args.variants.split(",") if v.strip()]
    unknown = [v for v in variants if v not in VARIANT_FILES]
    if unknown:
        print(json.dumps({"ok": False, "error": f"unknown variants: {unknown}"}))
        return 2

    bundle = source_bundle(project)
    report: dict = {"project": str(project), "source_bundle": str(bundle), "variants": {}}

    if not shutil.which(args.engine):
        report.update({"ok": True, "toolchain_missing": True,
                       "note": f"'{args.engine}' not installed — source bundle only, no PDF fabricated."})
        print(f"WARN: {args.engine} not found; produced source bundle only.", file=sys.stderr)
        print(json.dumps(report, indent=2))
        return 0

    bib = project / "refs.bib"
    use_biber = bib.exists() and len(bib.read_text(errors="replace").strip()) > 80 and shutil.which("biber") is not None
    all_ok = True
    for v in variants:
        tex_name = VARIANT_FILES[v]
        if not (project / tex_name).exists():
            report["variants"][v] = {"ok": False, "error": f"{tex_name} not in project (see references/12 wrappers)"}
            all_ok = False
            continue
        result = compile_variant(project, tex_name, args.engine, use_biber, args.shell_escape)
        report["variants"][v] = result
        all_ok = all_ok and result["ok"]
    report["ok"] = all_ok
    print(json.dumps(report, indent=2))
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
