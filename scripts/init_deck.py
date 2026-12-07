#!/usr/bin/env python3
"""Scaffold a new academic Beamer deck project from this skill's assets.

Creates the project layout described in references/01-workflow-and-indexing.md:
main.tex (from the template), CONTENT_INDEX.md, SLIDE_PLAN.md, figures/,
sections/, data/, build/. Refuses to overwrite an existing non-empty target
unless --force is given. Prints a JSON summary to stdout.

Examples:
  python3 init_deck.py --title "My Talk" --audience expert --minutes 15 --out ./my-deck
  python3 init_deck.py --title "Colloquium" --audience general --out ./talk --force
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
ASSETS = SKILL_ROOT / "assets"


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--title", required=True, help="Presentation title (written into SLIDE_PLAN/CONTENT_INDEX)")
    p.add_argument("--audience", choices=["expert", "mixed", "general"], default="mixed",
                   help="Audience level (default: mixed)")
    p.add_argument("--minutes", type=int, default=15, help="Talk length in minutes (default: 15)")
    p.add_argument("--out", required=True, help="Output directory for the new deck project")
    p.add_argument("--force", action="store_true", help="Allow writing into a non-empty output directory")
    args = p.parse_args()

    out = Path(args.out).expanduser().resolve()
    if out.exists() and any(out.iterdir()) and not args.force:
        print(json.dumps({"ok": False, "error": f"{out} exists and is not empty; use --force to reuse it"}))
        return 2

    for sub in ("figures", "sections", "data", "build"):
        (out / sub).mkdir(parents=True, exist_ok=True)

    created: list[str] = []

    def place(src: Path, dst_name: str, replacements: dict[str, str] | None = None) -> None:
        dst = out / dst_name
        if replacements:
            text = src.read_text(encoding="utf-8")
            for k, v in replacements.items():
                text = text.replace(k, v)
            dst.write_text(text, encoding="utf-8")
        else:
            shutil.copyfile(src, dst)
        created.append(dst_name)

    # v1.19: substitute the title into the template; write main.tex
    # (self-contained) AND slides.tex (same content minus the
    # \documentclass line) so the notes/handout wrappers, which supply
    # their own \documentclass and \input{slides}, actually build.
    tmpl = (ASSETS / "beamer-template" / "main.tex").read_text(encoding="utf-8")
    import re as _re
    tmpl = _re.sub(r"\\title\[[^\]]*\]\{[^}]*\}", lambda m: "\\title[" + args.title[:40] + "]{" + args.title + "}", tmpl, count=1)
    (out / "main.tex").write_text(tmpl, encoding="utf-8")
    created.append("main.tex")
    slides = _re.sub(r"^\\documentclass\[[^\]]*\]\{beamer\}\s*$", lambda m: "% documentclass supplied by the wrapper (main/notes/handout)", tmpl, count=1, flags=_re.M)
    (out / "slides.tex").write_text(slides, encoding="utf-8")
    created.append("slides.tex")
    # Per-user profile snapshot for this project (references/15) — each user
    # fills their own; it is never shared across users.
    place(ASSETS / "USER_PROFILE.template.yaml", "USER_PROFILE.yaml")
    place(ASSETS / "DECK_CONFIG.template.yaml", "DECK_CONFIG.yaml",
          {"<Presentation Title>": args.title, "mixed            # expert | mixed | general": f"{args.audience}            # expert | mixed | general",
           "minutes: 15": f"minutes: {args.minutes}"})
    # Deliverable wrappers + branding scaffold (references/10, 12)
    for src_name, dst_name in [("deliverables/notes.tex", "notes.tex"),
                               ("deliverables/handout.tex", "handout.tex")]:
        place(ASSETS / src_name, dst_name)
    (out / "assets" / "branding").mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ASSETS / "branding" / "BRANDING.template.md", out / "assets" / "branding" / "BRANDING.md")
    created.append("assets/branding/BRANDING.md")
    reps = {"<Presentation Title>": args.title, "<expert | mixed | general>": args.audience,
            "<minutes>": str(args.minutes)}
    place(ASSETS / "CONTENT_INDEX.template.md", "CONTENT_INDEX.md", reps)
    place(ASSETS / "SLIDE_PLAN.template.md", "SLIDE_PLAN.md", {"<Presentation Title>": args.title})
    # Plot style helpers travel with the deck so figures match the theme.
    style_dst = out / "figures" / "matplotlib_beamer.py"
    shutil.copyfile(ASSETS / "plot-style" / "matplotlib_beamer.py", style_dst)
    created.append("figures/matplotlib_beamer.py")
    (out / "refs.bib").write_text("% BibLaTeX bibliography — add entries as sources are indexed.\n", encoding="utf-8")
    created.append("refs.bib")

    slide_budget = max(4, round(args.minutes * 0.9))
    print(json.dumps({
        "ok": True, "project": str(out), "created": sorted(created),
        "audience": args.audience, "minutes": args.minutes,
        "suggested_content_slides": slide_budget,
        "next_steps": [
            "Fill CONTENT_INDEX.md from the provided sources before writing slides.",
            "Draft SLIDE_PLAN.md v1, then iterate to v2/v3.",
            "Compile: xelatex -interaction=nonstopmode main.tex (twice), then run check_deck.py.",
        ],
    }, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
