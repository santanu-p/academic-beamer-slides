#!/usr/bin/env python3
"""Build the deliverable variants of an academic Beamer deck project.

Reads DECK_CONFIG.yaml (for engine, bibliography.file, and configured deliverables
unless overridden on CLI), compiles main.tex (and notes.tex / handout.tex wrappers),
runs >=2 passes (or engine -> biber -> engine -> engine when .bcf + refs.bib exist),
renders QA page images into build/pages/ if pdftoppm exists, and creates a clean
source bundle zip (excluding USER_PROFILE.yaml and vendoring external live-linked files).

Exit codes: 0 = every requested variant ok (or source-only), 1 = a variant
failed, 2 = bad input / invalid config.

Examples:
  python scripts/build_deck.py ./my-deck
  python scripts/build_deck.py ./my-deck --variants pdf,notes,handout --engine lualatex
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import zipfile
from contextlib import contextmanager
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _deck_utils import (
    SKIP_DIRS,
    configure_utf8_stdio,
    is_escaped,
    parse_deck_config,
    resolve_project_file,
    run_tool,
    strip_tex_comments,
)

ALLOWED_ENGINES = {"xelatex", "lualatex", "pdflatex"}
VARIANT_FILES = {"pdf": "main.tex", "notes": "notes.tex", "handout": "handout.tex"}
SOURCE_SUFFIXES = {".tex", ".bib", ".md", ".yaml", ".yml", ".sty", ".cls", ".bst", ".bbx", ".cbx", ".py", ".json"}
SOURCE_DIRS = {"figures", "sections", "data", "assets"}
SKIP_NAMES = {"USER_PROFILE.yaml", "QA_RECEIPT.json", ".DS_Store"}
JUNK_SUFFIXES = {".pyc", ".aux", ".log", ".out", ".nav", ".snm", ".toc", ".vrb", ".bbl", ".blg", ".bcf"}


def _parse_log_diagnostics(log_text: str) -> dict[str, int]:
    return {
        "box_warnings": log_text.count("Overfull") + log_text.count("Underfull"),
        "undefined_warnings": len(re.findall(r"There were undefined references|Citation .* undefined", log_text)),
        "missing_chars": log_text.count("Missing character:"),
        "latex_errors": len(re.findall(r"^! |^Fatal error|^(?!.*^! ).*Undefined control sequence", log_text, flags=re.M)),
    }


def _read_log_or_stdout(project: Path, stem: str, fallback_log: str) -> str:
    log_path = project / f"{stem}.log"
    if log_path.is_file():
        return log_path.read_text(encoding="utf-8", errors="replace")
    return fallback_log


def _is_standalone_main(main_txt: str) -> bool:
    clean = strip_tex_comments(main_txt)
    return not re.search(r"\\input\{slides(?:\.tex)?\}", clean)


def _strip_documentclass(main_txt: str) -> str:
    return re.sub(
        r"^[ \t]*\\documentclass(?:\[[^\]]*\])?\{[^}]+\}(?:[ \t]*%.*)?\s*$",
        "% synced from standalone main.tex by build_deck.py",
        main_txt,
        count=1,
        flags=re.M,
    )


@contextmanager
def _synced_slides_if_standalone(project: Path, tex_name: str):
    """If compiling notes/handout on a standalone main.tex, temporarily sync slides.tex."""
    if tex_name not in {"notes.tex", "handout.tex"}:
        yield
        return
    main_path = project / "main.tex"
    slides_path = project / "slides.tex"
    main_txt = main_path.read_text(encoding="utf-8", errors="replace")
    if not _is_standalone_main(main_txt):
        yield
        return
    had_slides = slides_path.exists()
    prev_slides = slides_path.read_bytes() if had_slides else None
    slides_path.write_text(_strip_documentclass(main_txt), encoding="utf-8")
    try:
        yield
    finally:
        if had_slides and prev_slides is not None:
            slides_path.write_bytes(prev_slides)
        elif not had_slides and slides_path.exists():
            slides_path.unlink()


def compile_variant(
    project: Path,
    tex_name: str,
    engine: str,
    bib_has_entries: bool,
    shell_escape: bool = False,
) -> dict:
    stem = Path(tex_name).stem
    cmd = [engine, "-interaction=nonstopmode"] + (["-shell-escape"] if shell_escape else []) + [tex_name]
    bib_ok = True
    bib_tool_used = None
    bib_err_note = None

    bcf_path = project / f"{stem}.bcf"
    if bcf_path.is_file():
        bcf_path.unlink()

    with _synced_slides_if_standalone(project, tex_name):
        code, out1, err1 = run_tool(cmd, project)
        log = out1 + err1
        if code == 0:
            bcf_exists = bcf_path.is_file()
            aux_path = project / f"{stem}.aux"
            aux_has_bibdata = (
                aux_path.is_file()
                and "\\bibdata{" in aux_path.read_text(encoding="utf-8", errors="replace")
            )
            bib_tool = None
            if bib_has_entries and bcf_exists:
                bib_tool = "biber"
            elif bib_has_entries and aux_has_bibdata:
                bib_tool = "bibtex"

            if bib_tool and not shutil.which(bib_tool):
                bib_ok = False
                bib_tool_used = bib_tool
                code = 1
                bib_err_note = f"{bib_tool} required by bibliography metadata but not found on PATH"
            elif bib_tool:
                bib_tool_used = bib_tool
                bib_code, bout, berr = run_tool([bib_tool, stem], project)
                bib_ok = bib_code == 0
                log += "\n" + bout + berr
                if bib_ok:
                    code, out2, err2 = run_tool(cmd, project)
                    log += "\n" + out2 + err2
                    if code == 0:
                        code, out3, err3 = run_tool(cmd, project)
                        log += "\n" + out3 + err3
                else:
                    code = bib_code
                    bib_err_note = (bout + berr).strip() or f"{bib_tool} exited with {bib_code}"
            else:
                code, out2, err2 = run_tool(cmd, project)
                log += "\n" + out2 + err2

    pdf = project / f"{stem}.pdf"
    pages = None
    if pdf.exists() and shutil.which("pdfinfo"):
        _, info, _ = run_tool(["pdfinfo", str(pdf)], project)
        for line in info.splitlines():
            if line.startswith("Pages:"):
                try:
                    pages = int(line.split(":", 1)[1].strip())
                except ValueError:
                    pass

    diag = _parse_log_diagnostics(_read_log_or_stdout(project, stem, log))
    if bib_err_note and bib_tool_used:
        diag["latex_errors"] += 1
        diag[f"{bib_tool_used}_error"] = bib_err_note
    return {
        "variant_file": tex_name,
        "ok": code == 0 and bib_ok and pdf.exists(),
        "pdf": str(pdf) if pdf.exists() else None,
        "pages": pages,
        **diag,
    }


def _render_qa_pages(project: Path, pdf_path: Path) -> str | None:
    if not pdf_path.is_file() or not shutil.which("pdftoppm"):
        return None
    pages_dir = project / "build" / "pages"
    pages_dir.mkdir(parents=True, exist_ok=True)
    for stale in pages_dir.glob("page-*.png"):
        stale.unlink()
    code, _, _ = run_tool(["pdftoppm", "-png", "-r", "110", str(pdf_path), str(pages_dir / "page")], project)
    if code == 0 and any(pages_dir.glob("page-*.png")):
        return str(pages_dir)
    return None


def _vendor_external_links(
    project: Path,
    rel_posix: str,
    tex_text: str,
    vendored: dict[str, bytes],
    vendored_paths: dict[Path, str] | None = None,
) -> str:
    """Copy external relative paths into _external/ inside the zip, skipping % comments."""
    pat = re.compile(r"(\\(?:includegraphics|input|include|addbibresource)(?:\s*\[[^\]]*\])?\{)([^}]+)(\})")
    proj_resolved = project.resolve()
    src_dir = (project / rel_posix).parent
    if vendored_paths is None:
        vendored_paths = {}

    def rewrite_code_part(code_part: str) -> str:
        def repl(m: re.Match[str]) -> str:
            prefix, raw_target, suffix = m.group(1), m.group(2).strip(), m.group(3)
            if raw_target.startswith("/") or re.match(r"^[A-Za-z]:[/\\]", raw_target):
                return m.group(0)
            resolved = resolve_project_file(
                raw_target,
                (project, src_dir),
                (".tex", ".pdf", ".png", ".jpg", ".jpeg", ".bib"),
            )
            if resolved is None:
                return m.group(0)
            try:
                resolved.relative_to(proj_resolved)
                return m.group(0)
            except ValueError:
                if resolved in vendored_paths:
                    return f"{prefix}{vendored_paths[resolved]}{suffix}"
                ext_name = f"_external/{resolved.name}"
                payload = resolved.read_bytes()
                if ext_name in vendored and vendored[ext_name] != payload:
                    stem, suf = resolved.stem, resolved.suffix
                    i = 2
                    while f"_external/{stem}-{i}{suf}" in vendored:
                        i += 1
                    ext_name = f"_external/{stem}-{i}{suf}"
                vendored[ext_name] = payload
                vendored_paths[resolved] = ext_name
                return f"{prefix}{ext_name}{suffix}"
        return pat.sub(repl, code_part)

    out_lines: list[str] = []
    for line in tex_text.splitlines(keepends=True):
        nl = "\r\n" if line.endswith("\r\n") else ("\n" if line.endswith("\n") else "")
        body_line = line[:-len(nl)] if nl else line
        # Split on first unescaped %
        cut = next((i for i, ch in enumerate(body_line) if ch == "%" and not is_escaped(body_line, i)), None)
        if cut is None:
            out_lines.append(rewrite_code_part(body_line) + nl)
        else:
            out_lines.append(rewrite_code_part(body_line[:cut]) + body_line[cut:] + nl)
    return "".join(out_lines)


def source_bundle(project: Path) -> Path:
    out = project / "build" / f"{project.name}-source.zip"
    out.parent.mkdir(parents=True, exist_ok=True)
    vendored: dict[str, bytes] = {}
    vendored_paths: dict[Path, str] = {}
    main_txt = (project / "main.tex").read_text(encoding="utf-8", errors="replace")
    standalone = _is_standalone_main(main_txt)

    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(project.rglob("*")):
            rel = p.relative_to(project)
            if not p.is_file():
                continue
            if any(part in SKIP_DIRS for part in rel.parts):
                continue
            if p.name in SKIP_NAMES or p.suffix.lower() in JUNK_SUFFIXES:
                continue
            if standalone and rel.as_posix() == "slides.tex":
                continue
            if p.suffix.lower() in SOURCE_SUFFIXES or (rel.parts and rel.parts[0] in SOURCE_DIRS):
                arcname = rel.as_posix()
                if p.suffix.lower() == ".tex":
                    txt = p.read_text(encoding="utf-8", errors="replace")
                    rewritten = _vendor_external_links(project, arcname, txt, vendored, vendored_paths)
                    z.writestr(arcname, rewritten.encode("utf-8"))
                else:
                    z.write(p, arcname)
        if standalone and ((project / "notes.tex").is_file() or (project / "handout.tex").is_file()):
            synced = _vendor_external_links(project, "slides.tex", _strip_documentclass(main_txt), vendored, vendored_paths)
            z.writestr("slides.tex", synced.encode("utf-8"))
        for arcname, payload in sorted(vendored.items()):
            z.writestr(arcname, payload)
    return out


def _default_variants_from_config(cfg: dict[str, object]) -> list[str]:
    variants = ["pdf"]
    if cfg.get("deliverables.notes_pdf") is True:
        variants.append("notes")
    if cfg.get("deliverables.handout_pdf") is True:
        variants.append("handout")
    return variants


def _has_bib_entries(project: Path) -> bool:
    for bib in project.rglob("*.bib"):
        if any(part in SKIP_DIRS for part in bib.relative_to(project).parts):
            continue
        clean_bib = strip_tex_comments(bib.read_text(encoding="utf-8", errors="replace"))
        if re.search(r"@(?!comment\b|string\b|preamble\b)\w+\s*\{", clean_bib, re.IGNORECASE):
            return True
    return False


def main() -> int:
    configure_utf8_stdio()
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("project", help="Deck project directory")
    p.add_argument("--variants", default=None,
                   help="Comma list: pdf,notes,handout (defaults to DECK_CONFIG.yaml deliverables or pdf)")
    p.add_argument("--engine", default=None, help="LaTeX engine: xelatex | lualatex | pdflatex")
    p.add_argument("--shell-escape", action="store_true", help="Enable -shell-escape (only for decks you trust)")
    args = p.parse_args()

    project = Path(args.project).expanduser().resolve()
    if not project.is_dir() or not (project / "main.tex").exists():
        print(json.dumps({"ok": False, "error": f"no main.tex in {project}"}))
        return 2

    cfg = parse_deck_config(project)
    engine = args.engine or str(cfg.get("engine") or "xelatex")
    if engine not in ALLOWED_ENGINES:
        print(json.dumps({
            "ok": False,
            "error": f"unsupported LaTeX engine '{engine}'; allowed: {sorted(ALLOWED_ENGINES)}",
        }))
        return 2

    bib_name = str(cfg.get("bibliography.file") or "refs.bib")

    if args.variants is not None:
        variants = [v.strip() for v in args.variants.split(",") if v.strip()]
    else:
        variants = _default_variants_from_config(cfg)

    unknown = [v for v in variants if v not in VARIANT_FILES]
    if unknown:
        print(json.dumps({"ok": False, "error": f"unknown variants: {unknown}"}))
        return 2

    bundle = source_bundle(project)
    report: dict = {
        "project": str(project),
        "engine": engine,
        "source_bundle": str(bundle),
        "qa_pages_dir": None,
        "variants": {},
    }

    if not shutil.which(engine):
        report.update({
            "ok": True,
            "toolchain_missing": True,
            "note": f"'{engine}' not installed — source bundle only, no PDF fabricated.",
        })
        print(f"WARN: {engine} not found; produced source bundle only.", file=sys.stderr)
        print(json.dumps(report, indent=2))
        return 0

    bib_has_entries = _has_bib_entries(project)

    all_ok = True
    for v in variants:
        tex_name = VARIANT_FILES[v]
        if not (project / tex_name).exists():
            report["variants"][v] = {"ok": False, "error": f"{tex_name} not in project (see references/12 wrappers)"}
            all_ok = False
            continue
        result = compile_variant(project, tex_name, engine, bib_has_entries, args.shell_escape)
        report["variants"][v] = result
        all_ok = all_ok and result["ok"]

    main_pdf = project / "main.pdf"
    if main_pdf.is_file() and report["variants"].get("pdf", {}).get("ok", True):
        report["qa_pages_dir"] = _render_qa_pages(project, main_pdf)

    report["ok"] = all_ok
    print(json.dumps(report, indent=2))
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
