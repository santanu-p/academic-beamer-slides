#!/usr/bin/env python3
"""Write QA_RECEIPT.json binding the QA verdict to exact source and deliverable hashes.

Runs check_deck.py (and render_check.py when main.pdf and Poppler are available)
so an approved deck cannot silently drift from what was verified.

Usage:
  python scripts/qa_receipt.py <deck-dir> [--strict] [--skip-render-check]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _deck_utils import SKIP_DIRS, configure_utf8_stdio

INPUT_SUFFIXES = {
    ".tex", ".bib", ".md", ".yaml", ".yml", ".sty", ".cls", ".bst", ".bbx", ".cbx",
    ".py", ".csv", ".tsv", ".dat", ".json", ".pdf", ".png", ".jpg", ".jpeg", ".svg",
}
DELIVERABLE_PDFS = {"main.pdf", "notes.pdf", "handout.pdf"}
EXCLUDED_INPUTS = {"USER_PROFILE.yaml", "QA_RECEIPT.json"} | DELIVERABLE_PDFS


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main() -> int:
    configure_utf8_stdio()
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("project", help="Deck project directory")
    p.add_argument("--strict", action="store_true",
                   help="Exit non-zero if check_deck errors > 0, lint_score < 90, or render_check errors")
    p.add_argument("--skip-render-check", action="store_true", help="Do not invoke render_check.py")
    args = p.parse_args()

    root = Path(args.project).expanduser().resolve()
    if not root.is_dir():
        print(json.dumps({"ok": False, "error": f"project directory not found: {root}"}))
        return 2

    chk_proc = subprocess.run(
        [sys.executable, str(Path(__file__).with_name("check_deck.py")), str(root), "--json-only"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    try:
        chk = json.loads(chk_proc.stdout) if chk_proc.stdout.strip() else {}
    except json.JSONDecodeError:
        chk = {}

    render_ok: bool | None = None
    render_errors: list[str] = []
    main_pdf = root / "main.pdf"
    if main_pdf.is_file() and not args.skip_render_check:
        rc_proc = subprocess.run(
            [sys.executable, str(Path(__file__).with_name("render_check.py")), str(root), "--no-save-pages", "--json-only"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        try:
            rc = json.loads(rc_proc.stdout) if rc_proc.stdout.strip() else {}
            if not rc.get("toolchain_missing"):
                render_ok = bool(rc.get("ok"))
                render_errors = list(rc.get("errors", []))
        except json.JSONDecodeError:
            pass

    inputs: dict[str, str] = {}
    for f in sorted(root.rglob("*")):
        if not f.is_file():
            continue
        rel = f.relative_to(root)
        if any(part in SKIP_DIRS for part in rel.parts):
            continue
        if rel.as_posix() in EXCLUDED_INPUTS or f.name in {"USER_PROFILE.yaml", "QA_RECEIPT.json"}:
            continue
        if f.suffix.lower() in INPUT_SUFFIXES:
            inputs[rel.as_posix()] = sha(f)

    deliverables: dict[str, str | None] = {}
    for pdf_name in sorted(DELIVERABLE_PDFS):
        pdf_path = root / pdf_name
        deliverables[pdf_name] = sha(pdf_path) if pdf_path.is_file() else None
    bundle_path = root / "build" / f"{root.name}-source.zip"
    deliverables[f"build/{root.name}-source.zip"] = sha(bundle_path) if bundle_path.is_file() else None

    lint_score = chk.get("score")
    err_count = len(chk.get("errors", []))
    warn_count = len(chk.get("warnings", []))

    receipt = {
        "date": str(date.today()),
        "lint_score": lint_score,
        "warnings": warn_count,
        "errors": err_count,
        "render_ok": render_ok,
        "render_errors": render_errors,
        "inputs_sha256": inputs,
        "deliverables_sha256": deliverables,
        "main_pdf_sha256": deliverables.get("main.pdf"),
    }
    (root / "QA_RECEIPT.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2))

    if args.strict:
        if err_count > 0 or lint_score is None or lint_score < 90 or render_ok is False:
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
