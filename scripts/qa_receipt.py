#!/usr/bin/env python3
"""Write QA_RECEIPT.json binding the QA verdict to the exact artifacts:
hashes of main.tex and main.pdf plus the check_deck score, so an
"approved" deck can never silently drift from what was approved
(idea adopted from siril9/presentation-skill's review receipts).
Usage: python3 qa_receipt.py <deck-dir>
"""
import hashlib, json, subprocess, sys
from datetime import date
from pathlib import Path

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    root = Path(sys.argv[1])
    tex, pdf = root / "main.tex", root / "main.pdf"
    out = subprocess.run([sys.executable, str(Path(__file__).with_name("check_deck.py")), str(root)],
                         capture_output=True, text=True)
    try:
        chk = json.loads(out.stdout) if out.stdout.strip() else {}
    except json.JSONDecodeError:
        chk = {}
    # v1.20: bind the WHOLE input tree, full-length hashes — the old
    # receipt hashed only main.tex/main.pdf (truncated), so a changed
    # figure, section or .bib file evaded it.
    inputs = {}
    for f in sorted(root.rglob("*")):
        if f.is_file() and "build" not in f.parts and f.suffix in (
                ".tex", ".bib", ".pdf", ".png", ".csv", ".yaml", ".sty"):
            if f != pdf and f.name != "QA_RECEIPT.json":
                inputs[str(f.relative_to(root))] = sha(f)
    receipt = {"date": str(date.today()), "lint_score": chk.get("score"),
               "warnings": len(chk.get("warnings", [])), "errors": len(chk.get("errors", [])),
               "inputs_sha256": inputs,
               "main_pdf_sha256": sha(pdf) if pdf.exists() else None}
    (root / "QA_RECEIPT.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(receipt))
    return 0

if __name__ == "__main__":
    sys.exit(main())
