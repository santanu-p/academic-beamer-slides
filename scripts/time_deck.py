#!/usr/bin/env python3
"""Rehearsal timing check: sums the 'Time: Ns' markers in speaker notes
(plus 10s per \\dividerframe) across the active deck tree (slides.tex +
\\input sections) and compares them with the talk budget.

Usage:
  python scripts/time_deck.py <deck-dir> [--minutes 12] [--json]
Notes should carry markers like: \\note{Say: ... Time: 75s.}
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _deck_utils import (
    collect_document_segments,
    configure_utf8_stdio,
    extract_slides_in_order,
    parse_deck_config,
)


def main() -> int:
    configure_utf8_stdio()
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("project", help="Deck project directory or entry .tex file")
    p.add_argument("--minutes", type=float, default=None, help="Override configured talk budget (minutes)")
    p.add_argument("--json", action="store_true", help="Emit structured JSON report")
    args = p.parse_args()

    root = Path(args.project).expanduser().resolve()
    if not root.exists():
        print(json.dumps({"ok": False, "error": f"path not found: {root}"}))
        return 2

    project_root = root if root.is_dir() else root.parent
    minutes = args.minutes
    if minutes is None:
        cfg = parse_deck_config(project_root)
        if isinstance(cfg.get("minutes"), (int, float)):
            minutes = float(cfg["minutes"])

    segments = collect_document_segments(project_root, root if root.is_file() else None)
    if not segments:
        print(json.dumps({"ok": False, "error": f"no .tex files found in {root}"}))
        return 2

    slides = extract_slides_in_order("\n".join(seg for _, seg in segments))
    total = sum(s["seconds"] for s in slides)
    budget = minutes * 60 if minutes else None
    status = "unknown"
    if budget is not None:
        if total > budget * 1.05:
            status = "over"
        elif total < budget * 0.7:
            status = "under"
        else:
            status = "ok"

    if args.json:
        print(json.dumps({
            "ok": True,
            "slides": slides,
            "total_seconds": total,
            "total_minutes": round(total / 60, 2),
            "budget_seconds": budget,
            "status": status,
        }, indent=2))
        return 0

    print(f"{'slide':>5} {'time':>6}  title")
    for s in slides:
        secs = s["seconds"]
        flag = "  <-- over 90s, split or trim" if secs > 90 else ("  <-- no time marker" if secs == 0 else "")
        print(f"{s['slide']:>5} {secs:>5}s  {s['title'][:52]}{flag}")
    print(f"TOTAL {total}s = {total/60:.1f} min")
    if budget is not None:
        if status == "over":
            print(f"WARNING: over the {minutes:g}-minute budget ({budget:.0f}s) — cut content, not corners.")
        elif status == "under":
            print(f"NOTE: well under budget ({budget:.0f}s) — room to slow down or add the backup slide.")
        else:
            print(f"Within the {minutes:g}-minute budget ({budget:.0f}s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
