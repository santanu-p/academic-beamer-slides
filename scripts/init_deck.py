#!/usr/bin/env python3
"""Scaffold a new academic Beamer deck project from this skill's assets.

Creates a single-source-of-truth project layout:
- slides.tex (deck preamble + frames, minus \\documentclass)
- main.tex, notes.tex, handout.tex (thin wrappers that \\input{slides})
- CONTENT_INDEX.md, SLIDE_PLAN.md, DECK_CONFIG.yaml, USER_PROFILE.yaml, refs.bib
- figures/ (with matplotlib_beamer.py & pgfplots_style.tex), sections/, data/, build/

Refuses to overwrite an existing non-empty target unless --force or
--skip-existing is given. Prints a JSON summary to stdout.

Examples:
  python scripts/init_deck.py --title "My Talk" --audience expert --minutes 15 --out ./my-deck
  python scripts/init_deck.py --title "Colloquium" --palette forest --paper letter --out ./talk
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _deck_utils import configure_utf8_stdio, is_escaped

SKILL_ROOT = Path(__file__).resolve().parent.parent
ASSETS = SKILL_ROOT / "assets"


def _safe_short_title(title: str, limit: int = 40) -> str:
    # Brackets inside \title[...] break Beamer's optional-argument scanner
    clean = title.replace("[", "(").replace("]", ")")
    if len(clean) <= limit:
        return clean
    tokens = clean.split()
    acc = ""
    best = ""
    for tok in tokens:
        cand = f"{acc} {tok}".strip()
        if len(cand) > limit and best:
            break
        acc = cand
        if acc.count("$") % 2 == 0 and acc.count("{") == acc.count("}"):
            best = acc
    if best:
        return best
    # Fallback: strip math/braces if truncated mid-expression
    plain = re.sub(r"[$\\{}]", "", clean[:limit]).strip()
    return plain or clean[:limit]


def _suggested_slides(minutes: int) -> int:
    if minutes <= 6:
        return max(4, minutes)
    if minutes <= 16:
        return max(12, min(16, minutes))
    if minutes <= 32:
        return max(18, round(minutes * 0.92))
    return max(25, round(minutes * 0.85))


def _yaml_double_quoted(val: str) -> str:
    escaped = val.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def _escape_tex_heading_chars(text: str) -> str:
    """Escape unescaped TeX specials (%, &, #) in titles while preserving TeX math/macros."""
    out: list[str] = []
    for i, ch in enumerate(text):
        if ch in {"%", "&", "#"} and not is_escaped(text, i):
            out.append("\\" + ch)
        else:
            out.append(ch)
    return "".join(out)


def main() -> int:
    configure_utf8_stdio()
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--title", required=True, help="Presentation title")
    p.add_argument("--audience", choices=["expert", "mixed", "general"], default="mixed",
                   help="Audience level (default: mixed)")
    p.add_argument("--minutes", type=int, default=15, help="Talk length in minutes (default: 15)")
    p.add_argument("--palette", choices=["royal", "plum", "forest", "coral"], default="royal",
                   help="Approved white-background palette (default: royal)")
    p.add_argument("--engine", choices=["xelatex", "lualatex", "pdflatex"], default="xelatex",
                   help="LaTeX engine (default: xelatex)")
    p.add_argument("--paper", choices=["a4", "letter"], default="a4",
                   help="Handout paper size (default: a4)")
    p.add_argument("--out", required=True, help="Output directory for the new deck project")
    p.add_argument("--force", action="store_true", help="Overwrite existing files in a non-empty directory")
    p.add_argument("--skip-existing", action="store_true",
                   help="Allow non-empty directory and preserve any existing files (e.g. Step 0-2 plans)")
    args = p.parse_args()

    out = Path(args.out).expanduser().resolve()
    if out.exists() and any(out.iterdir()) and not args.force and not args.skip_existing:
        print(json.dumps({
            "ok": False,
            "error": f"{out} exists and is not empty; use --skip-existing to preserve existing plans or --force to overwrite",
        }))
        return 2

    for sub in ("figures", "sections", "data", "build", "assets/branding"):
        (out / sub).mkdir(parents=True, exist_ok=True)

    created: list[str] = []
    skipped: list[str] = []

    def write_text_file(dst_rel: str, content: str) -> None:
        dst = out / dst_rel
        if args.skip_existing and dst.exists():
            skipped.append(dst_rel)
            return
        dst.write_text(content, encoding="utf-8")
        created.append(dst_rel)

    def place(src: Path, dst_rel: str, replacements: dict[str, str] | None = None) -> None:
        text = src.read_text(encoding="utf-8")
        if replacements:
            for k, v in replacements.items():
                text = text.replace(k, v)
        write_text_file(dst_rel, text)

    tmpl = (ASSETS / "beamer-template" / "main.tex").read_text(encoding="utf-8")
    short_title = _escape_tex_heading_chars(_safe_short_title(args.title))
    full_title = _escape_tex_heading_chars(args.title)
    tmpl = re.sub(
        r"\\title\[[^\]]*\]\{[^}]*\}",
        lambda _m: f"\\title[{short_title}]{{{full_title}}}",
        tmpl,
        count=1,
    )
    tmpl = re.sub(
        r"pdftitle=\{[^}]*\}",
        lambda _m: f"pdftitle={{{short_title}}}",
        tmpl,
        count=1,
    )
    tmpl = re.sub(
        r"\\def\\acadpalette\{[a-z]+\}",
        lambda _m: f"\\def\\acadpalette{{{args.palette}}}",
        tmpl,
        count=1,
    )
    slides = re.sub(
        r"^\\documentclass\[[^\]]*\]\{beamer\}\s*$",
        "% documentclass supplied by wrapper (main.tex / notes.tex / handout.tex)",
        tmpl,
        count=1,
        flags=re.M,
    )
    write_text_file("slides.tex", slides)
    write_text_file(
        "main.tex",
        "% main.tex — presentation PDF wrapper. Edit slides in slides.tex (and sections/*.tex).\n"
        "\\documentclass[aspectratio=169,11pt]{beamer}\n"
        "\\input{slides}\n",
    )

    notes_txt = (ASSETS / "deliverables" / "notes.tex").read_text(encoding="utf-8")
    write_text_file("notes.tex", notes_txt)

    handout_txt = (ASSETS / "deliverables" / "handout.tex").read_text(encoding="utf-8")
    if args.paper == "letter":
        handout_txt = handout_txt.replace("a4paper", "letterpaper")
    write_text_file("handout.tex", handout_txt)

    cfg_txt = (ASSETS / "DECK_CONFIG.template.yaml").read_text(encoding="utf-8")
    yaml_title = _yaml_double_quoted(args.title)
    cfg_txt = re.sub(r'^title:.*$', lambda _m: f"title: {yaml_title}", cfg_txt, count=1, flags=re.M)
    cfg_txt = re.sub(r'^audience:.*$', f"audience: {args.audience}            # expert | mixed | general", cfg_txt, count=1, flags=re.M)
    cfg_txt = re.sub(r'^minutes:.*$', f"minutes: {args.minutes}", cfg_txt, count=1, flags=re.M)
    cfg_txt = re.sub(r'^palette:.*$', f"palette: {args.palette}                     # royal | plum | forest | coral | institution", cfg_txt, count=1, flags=re.M)
    cfg_txt = re.sub(r'^engine:.*$', f"engine: {args.engine}                    # xelatex | lualatex | pdflatex", cfg_txt, count=1, flags=re.M)
    cfg_txt = re.sub(r'^handout_paper:.*$', f"handout_paper: {args.paper}                  # a4 | letter (US institutions)", cfg_txt, count=1, flags=re.M)
    write_text_file("DECK_CONFIG.yaml", cfg_txt)

    place(ASSETS / "USER_PROFILE.template.yaml", "USER_PROFILE.yaml")
    place(ASSETS / "branding" / "BRANDING.template.md", "assets/branding/BRANDING.md")
    reps = {
        "<Presentation Title>": args.title,
        "<expert | mixed | general>": args.audience,
        "<minutes>": str(args.minutes),
    }
    place(ASSETS / "CONTENT_INDEX.template.md", "CONTENT_INDEX.md", reps)
    place(ASSETS / "SLIDE_PLAN.template.md", "SLIDE_PLAN.md", {"<Presentation Title>": args.title})
    place(ASSETS / "plot-style" / "matplotlib_beamer.py", "figures/matplotlib_beamer.py")
    place(ASSETS / "plot-style" / "pgfplots_style.tex", "figures/pgfplots_style.tex")
    write_text_file("refs.bib", "% BibLaTeX bibliography — add entries as sources are indexed.\n")

    slide_budget = _suggested_slides(args.minutes)
    print(json.dumps({
        "ok": True,
        "project": str(out),
        "created": sorted(created),
        "skipped": sorted(skipped),
        "audience": args.audience,
        "minutes": args.minutes,
        "palette": args.palette,
        "engine": args.engine,
        "paper": args.paper,
        "suggested_content_slides": slide_budget,
        "next_steps": [
            "Fill CONTENT_INDEX.md and DECK_CONFIG.yaml from provided sources.",
            "Draft SLIDE_PLAN.md v1..v3 and validate: python scripts/check_deck.py <out> --plan-only",
            "Edit slides in slides.tex (and sections/*.tex), then run check_deck.py, build_deck.py, and render_check.py.",
        ],
    }, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
