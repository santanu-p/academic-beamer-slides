#!/usr/bin/env python3
"""Static checks for an academic Beamer deck project (no LaTeX compile needed).

Checks a project directory (or a single main.tex) for the failures this skill
sees most: missing index/plan, TODO/placeholder text, label-style slide titles,
missing figure files, vertical rules in tables, default Beamer themes,
tiny font commands on data, and PNG figures that may be low resolution.
Diagnostics go to stderr; the JSON report goes to stdout.

Exit codes: 0 = no errors, 1 = errors found, 2 = bad input.

Examples:
  python3 check_deck.py ./my-deck
  python3 check_deck.py ./my-deck/main.tex --json-only
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

LABEL_TITLES = {"introduction", "results", "methods", "methodology", "conclusion",
                "conclusions", "background", "overview", "summary", "discussion", "outline"}
DEFAULT_THEMES = ["CambridgeUS", "Madrid", "Warsaw", "Berlin", "Boadilla", "AnnArbor"]


def check_project(root: Path) -> dict:
    tex_files = [root] if root.is_file() else sorted(root.rglob("*.tex"))
    errors: list[str] = []
    warnings: list[str] = []
    if not tex_files:
        return {"ok": False, "errors": ["no .tex files found"], "warnings": [], "frames": 0}

    frames = 0
    for tex in tex_files:
        raw = tex.read_text(encoding="utf-8", errors="replace")
        # Strip LaTeX comments (unescaped %) so commented examples are not flagged.
        text = "\n".join(re.sub(r"(?<!\\)%.*$", "", line) for line in raw.splitlines())
        frames += len(re.findall(r"\\begin\{frame\}", text))
        for pat, msg in [
            (r"TODO|Lorem ipsum|XXX", "placeholder/TODO text remains"),
            (r"\\usetheme\{(" + "|".join(DEFAULT_THEMES) + r")\}", "default Beamer theme used unmodified"),
            (r"\\begin\{tabular\}\{[^}]*\|", "vertical rule in tabular — use booktabs, no '|'"),
        ]:
            if re.search(pat, text):
                (warnings if "TODO" in msg else errors).append(f"{tex.name}: {msg}")
        for m in re.finditer(r"\\begin\{frame\}(?:\[[^\]]*\])?\{([^}]*)\}", text):
            title = re.sub(r"\\[a-zA-Z]+|[{}$]", " ", m.group(1)).strip().lower()
            if title in LABEL_TITLES:
                warnings.append(f"{tex.name}: slide title '{m.group(1)}' is a label, not an assertion")
        for m in re.finditer(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", text):
            target = (tex.parent / m.group(1))
            if not any(target.with_suffix(ext).exists() for ext in ("", ".pdf", ".png", ".jpg", ".jpeg")) \
               and not target.exists():
                errors.append(f"{tex.name}: figure not found: {m.group(1)}")
            if m.group(1).lower().endswith((".jpg", ".jpeg")):
                warnings.append(f"{tex.name}: raster JPG figure {m.group(1)} — prefer vector PDF / 300 DPI PNG")
        if "\\tiny" in text:
            warnings.append(f"{tex.name}: \\tiny used — data text must stay >= \\footnotesize")

    if root.is_dir():
        for needed in ("CONTENT_INDEX.md", "SLIDE_PLAN.md", "DECK_CONFIG.yaml"):
            if not (root / needed).exists():
                warnings.append(f"missing {needed} — build the index/plan before the deck (references/01)")
    if root.is_dir():
        # Plan-validate-execute: SLIDE_PLAN source IDs must exist in CONTENT_INDEX.
        idx, plan = root / "CONTENT_INDEX.md", root / "SLIDE_PLAN.md"
        if idx.exists() and plan.exists():
            index_ids = set(re.findall(r"\bS\d{2,}\b", idx.read_text(encoding="utf-8", errors="replace")))
            plan_ids = set(re.findall(r"\bS\d{2,}\b", plan.read_text(encoding="utf-8", errors="replace")))
            for unknown in sorted(plan_ids - index_ids):
                errors.append(f"SLIDE_PLAN.md cites source {unknown} which is not in CONTENT_INDEX.md — index it or fix the plan")
        bib = root / "refs.bib"
        if bib.exists():
            entries = re.findall(r"@\w+\{[^@]*", bib.read_text(encoding="utf-8", errors="replace"))
            for e in entries:
                key = re.match(r"@\w+\{([^,]+),", e)
                if "year" not in e.lower() and key:
                    warnings.append(f"refs.bib: entry {key.group(1)} has no year field (references/11)")
    # v1.6 visual-rhythm checks (warnings only)
    all_tex = "\n".join(p.read_text(errors="ignore") for p in tex_files)
    if frames > 10 and "dividerframe" not in all_tex and "\\section" not in all_tex:
        warnings.append("no section dividers in a >10-frame deck — add visual beats (\\dividerframe, references/06)")
    for m in re.finditer(r"\\begin\{axis\}\[width=([0-9.]+)\\textwidth", all_tex):
        if float(m.group(1)) < 0.8:
            warnings.append(f"pgfplots axis width {m.group(1)}\\textwidth < 0.8 — hero figures should be >=0.9\\textwidth (references/06)")
    # v1.7 overflow guard: plot + takeaway box in one frame is the combination
    # that overflowed in benchmark iteration-2 — flag it for a rendered check.
    for frame in re.split(r"\\begin\{frame\}", all_tex):
        if "resultbox" in frame and ("\\begin{axis}" in frame or "includegraphics" in frame):
            title = re.search(r"\{([^}]{5,60})\}", frame)
            warnings.append(
                f"plot + takeaway box in one frame ({title.group(1) if title else 'untitled'}) — "
                "verify on the rendered page that the box does not touch the footline (references/06, overflow guard)")
    # v1.14.1: hard-coded plot coordinates while a data file sits in the
    # project — the iteration-4 plum run hard-coded its hero-plot points
    # instead of reading data.csv. Values were correct that time, but
    # numbers typed by hand can drift from the file without any error.
    if root.is_dir():
        csvs = sorted(str(p.relative_to(root)) for p in root.rglob("*.csv"))
        if csvs and re.search(r"\\addplot\b[^;]*?coordinates\s*\{", all_tex) \
           and not re.search(r"\\addplot\b[^;]*?table", all_tex):
            warnings.append(
                f"plot uses hard-coded coordinates while {csvs[0]} exists — "
                "read the data file with pgfplots table so the plot cannot drift from the source (references/07)")
    # v1.15: rehearsal timing — sum the notes' Time markers and compare
    # with the configured talk length (references/17).
    times = [int(x) for x in re.findall(r"Time:\s*(\d+)\s*s", all_tex)]
    cfg = root / "DECK_CONFIG.yaml"
    if times and cfg.exists():
        m = re.search(r"minutes:\s*(\d+)", cfg.read_text(errors="ignore"))
        if m and sum(times) > int(m.group(1)) * 60 * 1.05:
            warnings.append(
                f"notes time markers total {sum(times)}s, over the {m.group(1)}-minute "
                "budget — cut a slide rather than talk faster (references/17)")
    if any(t > 90 for t in times):
        warnings.append("a slide is budgeted over 90s in its note — split it (references/17)")
    # v1.15: low-resolution raster figures placed large will render soft.
    for m in re.finditer(r"\\includegraphics(?:\[width=([0-9.]+)\\textwidth\])?\{([^}]+\.(?:png|jpg|jpeg))\}", all_tex):
        frac = float(m.group(1)) if m.group(1) else 0.5
        img = root / m.group(2)
        if frac >= 0.5 and img.exists():
            try:
                from PIL import Image
                if Image.open(img).size[0] < 1400:
                    warnings.append(
                        f"figure {m.group(2)} is low-resolution for a {frac:.1f}\\textwidth placement — "
                        "re-plot as vector or use a higher-resolution original (references/03)")
            except Exception:
                pass
    # v1.16 (references/18): portability + citation integrity.
    if re.search(r"\\includegraphics[^{]*\{/(?:home|Users|tmp)/", all_tex) or \
       re.search(r"\\(?:input|include)\{/(?:home|Users)/", all_tex):
        warnings.append(
            "absolute filesystem path in the source — it breaks for recipients and "
            "leaks your directory layout; keep assets inside the project (references/18)")
    bib_keys = set()
    for bib in root.rglob("*.bib"):
        bib_keys |= set(re.findall(r"@\w+\{([^,]+),", bib.read_text(errors="ignore")))
    cited = set()
    for m in re.finditer(r"\\cite\w*\*?(?:\[[^\]]*\]){0,2}\{([^}]+)\}", all_tex):
        cited |= {k.strip() for k in m.group(1).split(",")}
    if bib_keys or cited:
        missing = cited - bib_keys
        if missing:
            warnings.append(f"cited keys missing from the .bib: {', '.join(sorted(missing))} (references/18)")
        uncited = bib_keys - cited
        if uncited and len(uncited) <= 12:
            warnings.append(f"bib entries never cited on any slide: {', '.join(sorted(uncited))} (references/18)")
    # v1.17/v1.19: LINT score — a summary of THIS static check only
    # (100 minus 15 per error, 4 per warning). It says nothing about the
    # rendered deck: a v1.18 example scored 96 while three of its pages
    # were clipped. Bands describe the lint result, not deliverability;
    # delivery requires the rendered-page inspection in references/08.
    score = max(0, 100 - 15 * len(set(errors)) - 4 * len(set(warnings)))
    band = "deliverable" if score >= 90 else ("fix-first" if score >= 75 else "rework")
    return {"ok": not errors, "errors": sorted(set(errors)), "warnings": sorted(set(warnings)),
            "frames": frames, "score": score, "band": band}


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("path", help="Deck project directory or a main.tex file")
    p.add_argument("--json-only", action="store_true", help="Suppress stderr diagnostics")
    args = p.parse_args()
    root = Path(args.path).expanduser()
    if not root.exists():
        print(json.dumps({"ok": False, "error": f"path not found: {root}"}))
        return 2
    report = check_project(root)
    report["path"] = str(root)
    if not args.json_only:
        for e in report["errors"]:
            print(f"ERROR: {e}", file=sys.stderr)
        for w in report["warnings"]:
            print(f"WARN:  {w}", file=sys.stderr)
    print(json.dumps(report, indent=2))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
