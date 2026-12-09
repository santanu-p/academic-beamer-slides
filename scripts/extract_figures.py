#!/usr/bin/env python3
"""Extract embedded raster figures from a paper PDF into a deck's assets/
folder with a manifest.

NOTE: pdfimages extracts embedded RASTER images only — vector figures (the
normal form of academic plots) are not embedded raster images; for those,
re-plot from data or render the page region at high DPI (pdftoppm -r 300).

Usage:
  python scripts/extract_figures.py <paper.pdf> <deck-dir> [--threshold 1400] [--json]
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _deck_utils import configure_utf8_stdio, run_tool


def main() -> int:
    configure_utf8_stdio()
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("paper", help="Source paper PDF")
    p.add_argument("deck", help="Deck project directory")
    p.add_argument("--threshold", type=int, default=1400,
                   help="Minimum pixel width for hero use (default: 1400)")
    p.add_argument("--json", action="store_true", help="Emit JSON manifest summary to stdout")
    args = p.parse_args()

    paper = Path(args.paper).expanduser().resolve()
    deck = Path(args.deck).expanduser().resolve()
    if not paper.is_file():
        print(json.dumps({"ok": False, "error": f"paper PDF not found: {paper}"}))
        return 2

    if not shutil.which("pdfimages"):
        print(json.dumps({"ok": False, "error": "pdfimages not found on PATH (install poppler-utils)"}))
        return 1

    out = deck / "assets" / "paper-figures"
    out.mkdir(parents=True, exist_ok=True)
    for stale in out.glob("fig-*.png"):
        stale.unlink()

    code, _, err = run_tool(["pdfimages", "-png", str(paper), str(out / "fig")])
    if code != 0:
        print(json.dumps({"ok": False, "error": f"pdfimages failed: {err.strip()}"}))
        return 1

    files = sorted(out.glob("fig-*.png"))
    lines = [
        f"# Figures extracted from {paper.name}",
        "",
        "| File | Size (px) | Note |",
        "|---|---|---|",
    ]
    extracted: list[dict] = []
    try:
        from PIL import Image
    except ImportError:
        Image = None  # type: ignore[assignment]

    for f in files:
        if Image is None:
            lines.append(f"| {f.name} | ? | Pillow missing |")
            extracted.append({"file": f.name, "width": None, "height": None, "note": "Pillow missing"})
            continue
        try:
            with Image.open(f) as im:
                w, h = im.size
            note = "check resolution before hero use" if w < args.threshold else "ok"
            lines.append(f"| {f.name} | {w}x{h} | {note} |")
            extracted.append({"file": f.name, "width": w, "height": h, "note": note})
        except Exception:
            lines.append(f"| {f.name} | ? | unreadable |")
            extracted.append({"file": f.name, "width": None, "height": None, "note": "unreadable"})

    manifest = out / "MANIFEST.md"
    manifest.write_text("\n".join(lines) + "\n", encoding="utf-8")

    if args.json:
        print(json.dumps({"ok": True, "count": len(files), "output_dir": str(out), "manifest": str(manifest), "figures": extracted}, indent=2))
    else:
        print(f"{len(files)} figure(s) extracted to {out} (see MANIFEST.md)")
        print("Reminder: an extracted figure is a starting point — re-caption it,")
        print("check its axis labels at slide size, and credit the paper on the slide.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
