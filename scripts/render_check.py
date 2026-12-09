#!/usr/bin/env python3
"""Rendered-PDF gate for academic-beamer-slides (v1.23).

check_deck.py lints the .tex source; this script inspects the COMPILED
PDF — the only place beamer's silent clipping is visible:

  1. Type 3 fonts anywhere in the PDF (pdffonts) -> ERROR.
  2. Text in the footline exclusion zone: words whose bounding box
     reaches the bottom band of the page -> WARNING per page, with offending words.
  3. Ink coverage per page: pages under ~5% ink are flagged for human review.
  4. Saves full-page PNGs into build/pages/ (unless --no-save-pages) and
     writes build/contact-sheet.png for the visual pass in references/08.

Usage:
  python scripts/render_check.py <project-dir | file.pdf> [--dpi 110] [--no-save-pages]
Output: JSON {ok, errors, warnings, pages:[{page, ink_pct}], pages_dir, contact_sheet}
Exit code 0 when no errors, 1 otherwise. Requires poppler-utils + Pillow.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _deck_utils import configure_utf8_stdio, run_tool


def _strip_ns(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _extract_footline_zone_words(bbox_xml: str) -> dict[int, list[str]]:
    zone_words: dict[int, list[str]] = {}
    if not bbox_xml.strip():
        return zone_words
    try:
        root = ET.fromstring(bbox_xml)
    except ET.ParseError:
        return zone_words
    cur = 0
    for elem in root.iter():
        tag = _strip_ns(elem.tag)
        if tag == "page":
            cur += 1
            zone_words[cur] = []
            page_h_str = elem.attrib.get("height")
            if not page_h_str:
                continue
            try:
                page_h = float(page_h_str)
            except ValueError:
                continue
            for sub in elem.iter():
                if _strip_ns(sub.tag) == "word":
                    try:
                        y_min = float(sub.attrib["yMin"])
                        y_max = float(sub.attrib["yMax"])
                    except (KeyError, ValueError):
                        continue
                    size = y_max - y_min
                    word = (sub.text or "").strip()
                    # Footline sits in bottom ~18pt at <=9pt; >9.5pt in bottom 24pt flags body collision
                    if word and y_max > page_h - 24 and size > 9.5:
                        zone_words[cur].append(word)
    return zone_words


def main() -> int:
    configure_utf8_stdio()
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("target", help="Deck project directory or compiled PDF file")
    p.add_argument("--dpi", type=int, default=110, help="Render DPI for QA images (default: 110)")
    p.add_argument("--no-save-pages", action="store_true", help="Do not persist individual PNGs in build/pages/")
    p.add_argument("--json-only", action="store_true", help="Suppress stderr diagnostics")
    args = p.parse_args()

    target = Path(args.target).expanduser()
    pdf = target if target.suffix.lower() == ".pdf" else target / "main.pdf"
    if not pdf.is_file():
        print(json.dumps({"ok": False, "errors": [f"PDF not found: {pdf}"], "warnings": []}))
        return 1

    missing_tools = [tool for tool in ("pdffonts", "pdftotext", "pdftoppm") if not shutil.which(tool)]
    if missing_tools:
        print(json.dumps({
            "ok": False,
            "toolchain_missing": True,
            "errors": [f"missing Poppler tool(s): {', '.join(missing_tools)} (install poppler-utils)"],
            "warnings": [],
        }))
        return 1

    try:
        from PIL import Image
    except ImportError:
        print(json.dumps({
            "ok": False,
            "errors": ["Pillow (PIL) is not installed in this Python environment"],
            "warnings": [],
        }))
        return 1

    errors: list[str] = []
    warnings: list[str] = []
    pages: list[dict] = []

    # 1. Type 3 fonts
    code_f, fonts_out, fonts_err = run_tool(["pdffonts", str(pdf)])
    if code_f != 0:
        errors.append(f"pdffonts failed: {fonts_err.strip() or 'non-zero exit'}")
    else:
        for line in fonts_out.splitlines()[2:]:
            if re.search(r"\bType 3\b", line):
                errors.append(f"Type 3 font present: {line.split()[0]} (references/18: do not ship)")

    # 2. Footline-zone text via pdftotext -bbox
    code_t, bbox_out, bbox_err = run_tool(["pdftotext", "-bbox", str(pdf), "-"])
    if code_t != 0:
        warnings.append(f"pdftotext -bbox failed: {bbox_err.strip() or 'non-zero exit'}")
    else:
        for pg, words in _extract_footline_zone_words(bbox_out).items():
            if words:
                warnings.append(
                    f"page {pg}: text in footline zone at text size "
                    f"({' '.join(words[:8])}...) — probable clipping; inspect the render"
                )

    # 3. Ink coverage + saved pages + contact sheet
    base_dir = target if target.is_dir() else target.parent
    out_dir = base_dir if base_dir.name == "build" else base_dir / "build"
    out_dir.mkdir(parents=True, exist_ok=True)
    pages_dir = out_dir / "pages"
    sheet_name = "contact-sheet.png" if pdf.name == "main.pdf" else f"{pdf.stem}-contact-sheet.png"
    sheet_path: Path | None = None
    saved_pages_dir: Path | None = None

    with tempfile.TemporaryDirectory() as td:
        code_p, _, ppm_err = run_tool(["pdftoppm", "-png", "-r", str(args.dpi), str(pdf), str(Path(td) / "p")])
        png_files = sorted(Path(td).glob("p-*.png"))
        if code_p != 0 or not png_files:
            errors.append(f"pdftoppm failed to render {pdf.name}: {ppm_err.strip() or 'no pages rendered'}")
        else:
            thumbs: list[Image.Image] = []
            if not args.no_save_pages:
                pages_dir.mkdir(parents=True, exist_ok=True)
                prefix = "page" if pdf.name == "main.pdf" else pdf.stem
                for stale in pages_dir.glob(f"{prefix}-*.png"):
                    stale.unlink()
                saved_pages_dir = pages_dir

            for i, f in enumerate(png_files, 1):
                if saved_pages_dir is not None:
                    prefix = "page" if pdf.name == "main.pdf" else pdf.stem
                    shutil.copy2(f, saved_pages_dir / f"{prefix}-{i:02d}.png")
                with Image.open(f) as im:
                    rgb = im.convert("RGB")
                    # Downscale for fast ink calculation & compact contact sheet
                    small = rgb.resize((max(1, rgb.width // 2), max(1, rgb.height // 2)))
                    gray = small.convert("L")
                    data = list(gray.get_flattened_data()) if hasattr(gray, "get_flattened_data") else list(gray.getdata())
                    ink = sum(1 for val in data if val < 200)
                    pct = round(100 * ink / len(data), 1) if data else 0.0
                    pages.append({"page": i, "ink_pct": pct})
                    if pct < 5.0:
                        warnings.append(
                            f"page {i}: only {pct}% ink — sparse page; review "
                            "(dividers/title pages may be legitimate)"
                        )
                    thumbs.append(small)

            if thumbs:
                tw, th = thumbs[0].size
                cols = 3
                rows = (len(thumbs) + cols - 1) // cols
                sheet = Image.new("RGB", (tw * cols, th * rows), "white")
                for idx, thm in enumerate(thumbs):
                    sheet.paste(thm, ((idx % cols) * tw, (idx // cols) * th))
                sheet_path = out_dir / sheet_name
                sheet.save(sheet_path)

    if not args.json_only:
        for e in errors:
            print(f"ERROR: {e}", file=sys.stderr)
        for w in warnings:
            print(f"WARN:  {w}", file=sys.stderr)

    print(json.dumps({
        "ok": not errors,
        "errors": errors,
        "warnings": warnings,
        "pages": pages,
        "pages_dir": str(saved_pages_dir) if saved_pages_dir else None,
        "contact_sheet": str(sheet_path) if sheet_path else None,
    }, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
