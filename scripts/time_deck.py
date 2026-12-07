#!/usr/bin/env python3
"""Rehearsal timing check: sums the 'Time: Ns' markers in speaker notes
and compares them with the talk budget. Usage:
  python3 time_deck.py <deck-dir> [--minutes 12]
Notes should carry markers like: \note{Say: ... Time: 75s.}
"""
import re, sys
from pathlib import Path

def main():
    root = Path(sys.argv[1])
    minutes = None
    if "--minutes" in sys.argv:
        minutes = float(sys.argv[sys.argv.index("--minutes") + 1])
    cfg = root / "DECK_CONFIG.yaml"
    if minutes is None and cfg.exists():
        m = re.search(r"minutes:\s*(\d+)", cfg.read_text())
        if m: minutes = float(m.group(1))
    tex = (root / "main.tex").read_text()
    # v1.19: also read main-body.tex (split decks) and skip the preamble —
    # the old version parsed preamble macro definitions as slides and
    # reported nonsense titles ("2.2cm", "keybox").
    body = root / "main-body.tex"
    if body.exists():
        tex += "\n" + body.read_text()
    if "\\begin{document}" in tex:
        tex = tex.split("\\begin{document}", 1)[1]
    frames = re.split(r"\\begin\{frame\}", tex)[1:]
    rows, total = [], 0
    for i, f in enumerate(frames, 1):
        t = re.search(r"\\frametitle\{([^}]*)\}|^\{([^}]*)\}", f.strip())
        title = ""
        if t: title = (t.group(1) or t.group(2) or "").strip()
        tm = re.search(r"Time:\s*(\d+)\s*s", f)
        secs = int(tm.group(1)) if tm else 0
        total += secs
        rows.append((i, secs, title))
    print(f"{'slide':>5} {'time':>6}  title")
    for i, secs, title in rows:
        flag = "  <-- over 90s, split or trim" if secs > 90 else ("  <-- no time marker" if secs == 0 else "")
        print(f"{i:>5} {secs:>5}s  {title[:52]}{flag}")
    print(f"TOTAL {total}s = {total/60:.1f} min")
    if minutes:
        budget = minutes * 60
        if total > budget * 1.05:
            print(f"WARNING: over the {minutes:.0f}-minute budget ({budget:.0f}s) — cut content, not corners.")
        elif total < budget * 0.7:
            print(f"NOTE: well under budget ({budget:.0f}s) — room to slow down or add the backup slide.")
        else:
            print(f"Within the {minutes:.0f}-minute budget ({budget:.0f}s).")
    return 0

if __name__ == "__main__":
    sys.exit(main())
