#!/usr/bin/env python3
"""Extract embedded figures from a paper PDF into a deck's assets/ folder
with a manifest. Usage:
  python3 extract_figures.py <paper.pdf> <deck-dir>
Requires poppler-utils (pdfimages). Raster extractions below ~150 DPI at
print size are flagged in the manifest — prefer re-plotting the data or
requesting vector originals (references/16).
"""
import subprocess, sys
from pathlib import Path

def main():
    paper, deck = Path(sys.argv[1]), Path(sys.argv[2])
    out = deck / "assets" / "paper-figures"
    out.mkdir(parents=True, exist_ok=True)
    # v1.19: clear stale extractions so a re-run cannot sweep old figures
    # into the new manifest. NOTE: pdfimages extracts embedded RASTER
    # images only — vector figures (the normal form of academic plots)
    # are not embedded images; for those, re-plot from data or render the
    # page region at high DPI (pdftoppm -r 300 -x -y -W -H).
    for stale in out.glob("fig-*.png"):
        stale.unlink()
    subprocess.run(["pdfimages", "-png", str(paper), str(out / "fig")], check=True)
    files = sorted(out.glob("fig-*.png"))
    lines = [f"# Figures extracted from {paper.name}", "",
             "| File | Size (px) | Note |", "|---|---|---|"]
    from PIL import Image
    for f in files:
        try:
            w, h = Image.open(f).size
            note = "check resolution before hero use" if w < 1200 else "ok"
            lines.append(f"| {f.name} | {w}x{h} | {note} |")
        except Exception:
            lines.append(f"| {f.name} | ? | unreadable |")
    (out / "MANIFEST.md").write_text("\n".join(lines) + "\n")
    print(f"{len(files)} figure(s) extracted to {out} (see MANIFEST.md)")
    print("Reminder: an extracted figure is a starting point — re-caption it,")
    print("check its axis labels at slide size, and credit the paper on the slide.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
