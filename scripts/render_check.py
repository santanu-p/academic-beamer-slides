#!/usr/bin/env python3
"""Rendered-PDF gate for academic-beamer-slides (v1.20).

check_deck.py lints the .tex source; this script inspects the COMPILED
PDF — the only place beamer's silent clipping is visible. It catches the
defect class that let a clipped, Type-3-font flagship ship at "96/100":

  1. Type 3 fonts anywhere in the PDF (pdffonts) -> ERROR.
  2. Text in the footline exclusion zone: words whose bounding box
     reaches the bottom band of the page at >9pt are almost certainly
     content colliding with the footline (the footline itself is set at
     ~8pt) -> WARNING per page, with the offending words quoted.
  3. Ink coverage per page (rendered at 50 DPI): pages under ~5% ink
     are flagged for human review (sparse/AI-slop risk); dividers and
     title pages are legitimately sparse, so this is a review flag,
     never an error.
  4. Writes a contact sheet (build/contact-sheet.png) for the visual
     pass in references/08.

Usage:
  python3 render_check.py <project-dir | file.pdf>
Output: JSON {ok, errors, warnings, pages:[{page, ink_pct, zone_words}], contact_sheet}
Exit code 0 when no errors, 1 otherwise. Requires poppler-utils + PIL.
"""
import json, re, subprocess, sys, tempfile
from pathlib import Path

def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True).stdout

def main():
    target = Path(sys.argv[1])
    pdf = target if target.suffix == ".pdf" else target / "main.pdf"
    if not pdf.exists():
        print(json.dumps({"ok": False, "errors": [f"PDF not found: {pdf}"]})); return 1
    errors, warnings, pages = [], [], []

    # 1. Type 3 fonts
    fonts = run(["pdffonts", str(pdf)])
    for line in fonts.splitlines()[2:]:
        if "Type 3" in line:
            errors.append(f"Type 3 font present: {line.split()[0]} (references/18: do not ship)")

    # 2. Footline-zone text via pdftotext -bbox
    bbox = run(["pdftotext", "-bbox", str(pdf), "-"])
    page_h = None
    cur = 0
    zone_words = {}
    for m in re.finditer(r'<page[^>]*height="([\d.]+)"|<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">([^<]*)</word>', bbox):
        if m.group(1):
            page_h = float(m.group(1)); cur += 1; zone_words[cur] = []
        elif page_h:
            y_min, y_max, word = float(m.group(3)), float(m.group(5)), m.group(6)
            size = y_max - y_min
            if y_max > page_h - 26 and size > 9:  # bottom band, larger than footline type
                zone_words[cur].append(word)
    for pg, words in zone_words.items():
        if words:
            warnings.append(f"page {pg}: text in footline zone at text size "
                            f"({' '.join(words[:8])}...) — probable clipping; inspect the render")

    # 3. Ink coverage + contact sheet
    with tempfile.TemporaryDirectory() as td:
        subprocess.run(["pdftoppm", "-png", "-r", "50", str(pdf), str(Path(td) / "p")],
                       capture_output=True)
        from PIL import Image
        imgs = [Image.open(f) for f in sorted(Path(td).glob("p-*.png"))]
        for i, im in enumerate(imgs, 1):
            g = im.convert("L")
            px = g.load(); w, h = g.size
            ink = sum(1 for y in range(h) for x in range(w) if px[x, y] < 200)
            pct = round(100 * ink / (w * h), 1)
            pages.append({"page": i, "ink_pct": pct})
            if pct < 5.0:
                warnings.append(f"page {i}: only {pct}% ink — sparse page; review "
                                f"(dividers/title pages may be legitimate)")
        if imgs:
            w, h = imgs[0].size; cols = 3; rows = (len(imgs) + cols - 1) // cols
            sheet = Image.new("RGB", (w * cols, h * rows), "white")
            for i, im in enumerate(imgs):
                sheet.paste(im, ((i % cols) * w, (i // cols) * h))
            out_dir = (target if target.is_dir() else target.parent) / "build"
            out_dir.mkdir(exist_ok=True)
            sheet_path = out_dir / "contact-sheet.png"
            sheet.save(sheet_path)
        else:
            sheet_path = None

    print(json.dumps({"ok": not errors, "errors": errors, "warnings": warnings,
                      "pages": pages,
                      "contact_sheet": str(sheet_path) if sheet_path else None}, indent=2))
    return 0 if not errors else 1

if __name__ == "__main__":
    sys.exit(main())
