#!/usr/bin/env python3
"""Corpus consistency test for academic-beamer-slides (v1.23).

Greps the corpus (including SKILL.md, README.md, references/, assets/, clients/,
and .github/workflows/) for superseded values and banned patterns so they cannot
creep back, and checks structural invariants (version agreement, reference
files present and linked).

Usage: python scripts/check_consistency.py [skill-root]
Exit 0 = consistent. Output: JSON {ok, failures:[...]}.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent

STALE = [
    # (pattern, scope, why)
    (r"60-80%|60–80%", "corpus", "superseded density range; the single standard is 65-85%"),
    (r"full-bleed\s+Primary", "corpus", "stale pre-v1.8 divider description; dividers are white"),
    (r"carry the (whole )?story", "corpus", "banned slop phrase (references/02)"),
    (r"title=So what", "corpus", "banned box-theatre title (references/02)"),
    (r"Three numbers carry", "corpus", "banned template demo title (v1.19)"),
    (r"sha256_16", "scripts", "truncated receipt hashes were replaced by full SHA-256 (v1.20)"),
    (r"slides-body", "corpus", "retired wrapper architecture; wrappers input slides.tex (v1.19)"),
    (r"premium palette", "corpus", "'premium' claims removed in v1.19; the system is clean, not premium"),
    (r"#0F2A44|#FAF7F0", "corpus", "retired pre-v1.8 navy/cream palette hexes"),
    (r"main-body\.tex", "corpus", "retired wrapper target; wrappers input slides.tex"),
    (r"dark title", "corpus", "stale pre-v1.8 dark title description"),
    (r"Top-5", "corpus", "stale palette count; there are 4 approved palettes"),
]

# Files that intentionally quote a banned pattern when documenting the ban.
EXEMPT = {
    "references/02-audience-and-narrative.md": {"carry the (whole )?story", "title=So what"},
    "clients/AGENTS.md": {"carry the (whole )?story"},
    "clients/copilot-instructions.md": {"carry the (whole )?story"},
    "clients/cursor-rules.mdc": {"carry the (whole )?story"},
    "clients/GEMINI.md": {"carry the (whole )?story"},
}


def texts(scope: str) -> dict[Path, str]:
    if scope == "scripts":
        files = [p for p in sorted((ROOT / "scripts").glob("*.py")) if p.name != "check_consistency.py"]
        return {p: p.read_text(encoding="utf-8", errors="replace") for p in files}
    files = (
        [ROOT / "SKILL.md", ROOT / "README.md"]
        + sorted((ROOT / "references").glob("*.md"))
        + sorted((ROOT / "assets").rglob("*.tex"))
        + sorted((ROOT / "assets").rglob("*.md"))
        + sorted((ROOT / "assets").rglob("*.py"))
        + sorted((ROOT / "clients").glob("*"))
        + sorted((ROOT / ".github" / "workflows").glob("*.yml"))
    )
    return {p: p.read_text(encoding="utf-8", errors="replace") for p in files if p.is_file()}


def main() -> int:
    failures: list[str] = []
    for pat, scope, why in STALE:
        for p, t in texts(scope).items():
            rel_posix = p.relative_to(ROOT).as_posix()
            if pat in EXEMPT.get(rel_posix, set()):
                continue
            for m in re.finditer(pat, t, flags=re.IGNORECASE if pat == "dark title" else 0):
                line = t[: m.start()].count("\n") + 1
                failures.append(f"{rel_posix}:{line}: stale pattern /{pat}/ — {why}")

    skill = (ROOT / "SKILL.md").read_text(encoding="utf-8", errors="replace")
    mv = re.search(r'version:\s*"([\d.]+)"', skill)
    ch = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8", errors="replace")
    mc = re.search(r"## \[([\d.]+)\]", ch)
    if mv and mc and mv.group(1) != mc.group(1):
        failures.append(f"version mismatch: SKILL.md {mv.group(1)} vs CHANGELOG {mc.group(1)}")

    for p in sorted((ROOT / "references").glob("*.md")):
        if p.name not in skill:
            failures.append(f"reference {p.name} is not mentioned in SKILL.md")

    print(json.dumps({"ok": not failures, "failures": failures}, indent=2))
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main())
