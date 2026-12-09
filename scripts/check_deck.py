#!/usr/bin/env python3
"""Static checks for an academic Beamer deck project (no LaTeX compile needed).

Checks a project directory (or a single main.tex) for the failures this skill
sees most: missing or placeholder index/plan, TODO/template placeholder text,
label-style slide titles, missing figure files, vertical rules in tables,
default Beamer themes, tiny font commands on data, low-res PNG figures,
absolute filesystem paths, citation mismatches, and rehearsal timing budget.

Diagnostics go to stderr; the JSON report goes to stdout.
Exit codes: 0 = pass (and >= --min-score if set), 1 = errors or below --min-score, 2 = bad input.

Examples:
  python scripts/check_deck.py ./my-deck
  python scripts/check_deck.py ./my-deck --plan-only
  python scripts/check_deck.py ./my-deck --min-score 90 --json-only
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _deck_utils import (
    SKIP_DIRS,
    collect_document_segments,
    configure_utf8_stdio,
    extract_balanced_brace,
    extract_slides_in_order,
    parse_deck_config,
    resolve_project_file,
    strip_tex_comments,
)

LABEL_TITLES = {
    "introduction", "results", "methods", "methodology", "conclusion",
    "conclusions", "background", "overview", "summary", "discussion", "outline",
}
DEFAULT_THEMES = ["CambridgeUS", "Madrid", "Warsaw", "Berlin", "Boadilla", "AnnArbor"]
TEMPLATE_PLACEHOLDERS = [
    (r"\(replace with the real governing equation\)|Replace with a re-plotted vector figure",
     "template figure/equation placeholder remains"),
    (r"Title of the foundational paper|One precise sentence the rest of the talk answers|Context in one line, with a real number",
     "unedited template sample slide text remains"),
    (r"\[S\d+\]", "planning source ID [Snn] left in slide text — replace with real citation (references/11)"),
]
PLAN_PLACEHOLDER_PAT = re.compile(
    r"<(?:result, value[^>]*|what was measured[^>]*|missing data[^>]*|assertion|one idea|name \+ hexes|\.\.\.)>",
    re.IGNORECASE,
)


def _has_budgeted_plot_height(frame_text: str) -> bool:
    if "acadplot box" in frame_text or "acadplot-box" in frame_text:
        return True
    for m in re.finditer(r"height\s*=\s*([0-9.]+)\\textheight", frame_text):
        try:
            if float(m.group(1)) <= 0.38:
                return True
        except ValueError:
            pass
    return False


def _is_absolute_path(target: str) -> bool:
    return bool(re.match(r"^(?:/|[A-Za-z]:[/\\])", target))


def _check_plan_and_index(project_root: Path, errors: list[str], warnings: list[str]) -> None:
    for needed in ("CONTENT_INDEX.md", "SLIDE_PLAN.md", "DECK_CONFIG.yaml"):
        p = project_root / needed
        if not p.is_file():
            warnings.append(f"missing {needed} — build the index/plan before the deck (references/01)")
        else:
            content = p.read_text(encoding="utf-8", errors="replace")
            if needed in ("CONTENT_INDEX.md", "SLIDE_PLAN.md") and PLAN_PLACEHOLDER_PAT.search(content):
                warnings.append(f"{needed}: unedited template placeholder tags (<...>) remain")

    idx, plan = project_root / "CONTENT_INDEX.md", project_root / "SLIDE_PLAN.md"
    if idx.is_file() and plan.is_file():
        index_ids = set(re.findall(r"\bS\d+\b", idx.read_text(encoding="utf-8", errors="replace")))
        plan_ids = set(re.findall(r"\bS\d+\b", plan.read_text(encoding="utf-8", errors="replace")))
        for unknown in sorted(plan_ids - index_ids):
            errors.append(
                f"SLIDE_PLAN.md cites source {unknown} which is not in CONTENT_INDEX.md — index it or fix the plan"
            )

    for bib in sorted(project_root.rglob("*.bib")):
        if any(part in SKIP_DIRS for part in bib.relative_to(project_root).parts):
            continue
        bib_raw = strip_tex_comments(bib.read_text(encoding="utf-8", errors="replace"))
        bib_rel = bib.relative_to(project_root).as_posix()
        for m in re.finditer(r"@(\w+)\s*\{([^,]+),", bib_raw):
            etype, key = m.group(1).lower(), m.group(2).strip()
            if etype in {"comment", "string", "preamble"}:
                continue
            body_block, _ = extract_balanced_brace(bib_raw, bib_raw.find("{", m.start()))
            if not re.search(r"(?:^|,|\s)(?:year|date)\s*=", body_block, re.IGNORECASE):
                warnings.append(f"{bib_rel}: entry {key} has no year/date field (references/11)")


def check_project(root: Path, plan_only: bool = False) -> dict:
    errors: list[str] = []
    warnings: list[str] = []
    project_root = root if root.is_dir() else root.parent

    if project_root.is_dir():
        _check_plan_and_index(project_root, errors, warnings)

    if plan_only:
        score = max(0, 100 - 15 * len(set(errors)) - 4 * len(set(warnings)))
        band = "deliverable" if score >= 90 else ("fix-first" if score >= 75 else "rework")
        return {
            "ok": not errors,
            "plan_only": True,
            "errors": sorted(set(errors)),
            "warnings": sorted(set(warnings)),
            "frames": 0,
            "score": score,
            "band": band,
        }

    segments = collect_document_segments(project_root, root if root.is_file() else None)
    if not segments:
        return {"ok": False, "errors": ["no .tex files found"], "warnings": sorted(set(warnings)), "frames": 0, "score": 0, "band": "rework"}

    tex_files: list[Path] = []
    body_by_path: dict[Path, list[str]] = {}
    for tex, seg in segments:
        res = tex.resolve()
        if res not in body_by_path:
            tex_files.append(tex)
            body_by_path[res] = []
        body_by_path[res].append(seg)

    frames = 0
    all_clean_chunks: list[str] = []

    for tex in tex_files:
        raw = tex.read_text(encoding="utf-8", errors="replace")
        clean = strip_tex_comments(raw)
        all_clean_chunks.append(clean)
        body = "\n".join(body_by_path[tex.resolve()])

        frames += len(re.findall(r"\\begin\{frame\}", body))
        frames += len(re.findall(r"\\dividerframe\{", body))

        for pat, msg in [
            (r"\b(?:TODO|XXX)\b|Lorem ipsum", "placeholder/TODO text remains"),
            (r"\\usetheme\{(" + "|".join(DEFAULT_THEMES) + r")\}", "default Beamer theme used unmodified"),
        ]:
            if re.search(pat, clean):
                (warnings if "placeholder" in msg else errors).append(f"{tex.name}: {msg}")
        if re.search(r"\\begin\{tabular\}\{[^}]*\|", body):
            errors.append(f"{tex.name}: vertical rule in tabular — use booktabs, no '|'")

        if "pdftitle={Full Presentation Title}" in clean or "pdfauthor={First Author}" in clean:
            warnings.append(f"{tex.name}: template PDF metadata placeholder in \\hypersetup remains")

        for pat, msg in TEMPLATE_PLACEHOLDERS:
            if re.search(pat, body):
                warnings.append(f"{tex.name}: {msg}")

        for slide in extract_slides_in_order(body):
            raw_title = slide["title"]
            norm_title = re.sub(r"\\[a-zA-Z]+|[{}$]", " ", raw_title).strip().lower()
            if norm_title in LABEL_TITLES:
                warnings.append(f"{tex.name}: slide title '{raw_title}' is a label, not an assertion")

        for m in re.finditer(r"\\includegraphics\s*(?:\[([^\]]*)\])?\{([^}]+)\}", body):
            opts = m.group(1) or ""
            fig_arg = m.group(2).strip()
            if _is_absolute_path(fig_arg):
                warnings.append(
                    "absolute filesystem path in the source — it breaks for recipients and "
                    "leaks your directory layout; keep assets inside the project (references/18)"
                )
                continue
            resolved = resolve_project_file(
                fig_arg,
                (project_root, tex.parent),
                (".pdf", ".png", ".jpg", ".jpeg", ".eps", ".svg"),
            )
            if resolved is None:
                errors.append(f"{tex.name}: figure not found: {fig_arg}")
                continue
            if resolved.suffix.lower() in (".jpg", ".jpeg"):
                warnings.append(f"{tex.name}: raster JPG figure {fig_arg} — prefer vector PDF / 300 DPI PNG")
            if resolved.suffix.lower() in (".png", ".jpg", ".jpeg"):
                wm = re.search(r"width=([0-9.]+)\\textwidth", opts)
                frac = float(wm.group(1)) if wm else 0.5
                if frac >= 0.5:
                    try:
                        from PIL import Image
                        with Image.open(resolved) as im:
                            if im.size[0] < 1400:
                                warnings.append(
                                    f"figure {fig_arg} is low-resolution for a {frac:.1f}\\textwidth placement — "
                                    "re-plot as vector or use a higher-resolution original (references/03)"
                                )
                    except Exception:
                        pass

        for m in re.finditer(r"\\(?:input|include|addbibresource)\{([^}]+)\}", clean):
            arg = m.group(1).strip()
            if _is_absolute_path(arg):
                warnings.append(
                    "absolute filesystem path in the source — it breaks for recipients and "
                    "leaks your directory layout; keep assets inside the project (references/18)"
                )

        if re.search(r"\\tiny(?![a-zA-Z])", body):
            warnings.append(f"{tex.name}: \\tiny used — data text must stay >= \\footnotesize")

    all_body = "\n".join(seg for _, seg in segments)
    all_clean = "\n".join(all_clean_chunks)

    if frames > 10 and "\\dividerframe" not in all_body and "\\section" not in all_body:
        warnings.append("no section dividers in a >10-frame deck — add visual beats (\\dividerframe, references/06)")

    for m in re.finditer(r"\\begin\{axis\}\s*\[([^\]]*)\]", all_body):
        opts = m.group(1)
        wm = re.search(r"width=([0-9.]+)\\textwidth", opts)
        if wm and float(wm.group(1)) < 0.8:
            warnings.append(
                f"pgfplots axis width {wm.group(1)}\\textwidth < 0.8 — hero figures should be >=0.9\\textwidth (references/06)"
            )

    for frame in re.split(r"\\begin\{frame\}", all_body)[1:]:
        if "resultbox" in frame and ("\\begin{axis}" in frame or "\\includegraphics" in frame):
            if _has_budgeted_plot_height(frame):
                continue
            title_m = re.search(r"(?:\[[^\]]*\])?\{", frame)
            title = ""
            if title_m:
                title, _ = extract_balanced_brace(frame, title_m.end() - 1)
            warnings.append(
                f"plot + takeaway box in one frame ({title or 'untitled'}) — "
                "verify on the rendered page that the box does not touch the footline (references/06, overflow guard)"
            )

    csvs = sorted(
        str(p.relative_to(project_root))
        for p in project_root.rglob("*.csv")
        if not any(part in SKIP_DIRS for part in p.relative_to(project_root).parts)
    )
    for frame in re.split(r"\\begin\{frame\}", all_body)[1:]:
        if csvs and re.search(r"\\addplot\b[^;]*?coordinates\s*\{", frame) and not re.search(r"\\addplot\b[^;]*?table", frame):
            warnings.append(
                f"plot uses hard-coded coordinates while {csvs[0]} exists — "
                "read the data file with pgfplots table so the plot cannot drift from the source (references/07)"
            )
            break

    slides_timed = extract_slides_in_order(all_body)
    times = [s["seconds"] for s in slides_timed if s["seconds"] > 0]
    cfg = parse_deck_config(project_root)
    minutes = cfg.get("minutes")
    if times and isinstance(minutes, (int, float)):
        if sum(times) > float(minutes) * 60 * 1.05:
            warnings.append(
                f"notes time markers total {sum(times)}s, over the {minutes}-minute "
                "budget — cut a slide rather than talk faster (references/17)"
            )
    if any(t > 90 for t in times):
        warnings.append("a slide is budgeted over 90s in its note — split it (references/17)")

    bib_keys: set[str] = set()
    for bib in project_root.rglob("*.bib"):
        if any(part in SKIP_DIRS for part in bib.relative_to(project_root).parts):
            continue
        bib_raw = bib.read_text(encoding="utf-8", errors="replace")
        for m in re.finditer(r"@(\w+)\s*\{([^,]+),", bib_raw):
            if m.group(1).lower() not in {"comment", "string", "preamble"}:
                bib_keys.add(m.group(2).strip())

    cited: set[str] = set()
    for m in re.finditer(r"\\(?:cite\w*|parencite|textcite|autocite|footcite|fullcite|smartcite|supercite|nocite)\*?(?:\[[^\]]*\]){0,2}\{([^}]+)\}", all_clean):
        cited |= {k.strip() for k in m.group(1).split(",") if k.strip() and k.strip() != "*"}

    if bib_keys or cited:
        missing = cited - bib_keys
        if missing:
            warnings.append(f"cited keys missing from the .bib: {', '.join(sorted(missing))} (references/18)")
        uncited = bib_keys - cited
        if uncited and len(uncited) <= 12:
            warnings.append(f"bib entries never cited on any slide: {', '.join(sorted(uncited))} (references/18)")

    score = max(0, 100 - 15 * len(set(errors)) - 4 * len(set(warnings)))
    band = "deliverable" if score >= 90 else ("fix-first" if score >= 75 else "rework")
    return {
        "ok": not errors,
        "errors": sorted(set(errors)),
        "warnings": sorted(set(warnings)),
        "frames": frames,
        "score": score,
        "band": band,
    }


def main() -> int:
    configure_utf8_stdio()
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("path", help="Deck project directory or a main.tex file")
    p.add_argument("--plan-only", action="store_true",
                   help="Validate CONTENT_INDEX.md and SLIDE_PLAN.md without requiring .tex files")
    p.add_argument("--min-score", type=int, default=None,
                   help="Exit non-zero if lint score is below this threshold (e.g. 90)")
    p.add_argument("--json-only", action="store_true", help="Suppress stderr diagnostics")
    args = p.parse_args()

    root = Path(args.path).expanduser()
    if not root.exists():
        print(json.dumps({"ok": False, "error": f"path not found: {root}"}))
        return 2

    report = check_project(root, plan_only=args.plan_only)
    report["path"] = str(root)
    if not args.json_only:
        for e in report["errors"]:
            print(f"ERROR: {e}", file=sys.stderr)
        for w in report["warnings"]:
            print(f"WARN:  {w}", file=sys.stderr)
    print(json.dumps(report, indent=2))
    if not report["ok"]:
        return 1
    if args.min_score is not None and report["score"] < args.min_score:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
