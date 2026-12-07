#!/usr/bin/env python3
"""Corpus consistency test for academic-beamer-slides (v1.21).

The v1.18 hostile audit found the corpus contradicting itself: three
different density ranges, a stale divider description, banned phrases
living in the template. This test greps for superseded values and
banned patterns so they cannot creep back, and checks structural
invariants (version agreement, reference files present and linked).

Usage: python3 check_consistency.py [skill-root]
Exit 0 = consistent. Output: JSON {ok, failures:[...]}.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent

STALE = [
    # (pattern, where, why)
    (r"60-80%|60–80%", "corpus", "superseded density range; the single standard is 65-85%"),
    (r"full-bleed\s+Primary", "corpus", "stale pre-v1.8 divider description; dividers are white"),
    (r"carry the (whole )?story", "corpus", "banned slop phrase (references/02)"),
    (r"title=So what", "corpus", "banned box-theatre title (references/02)"),
    (r"Three numbers carry", "corpus", "banned template demo title (v1.19)"),
    (r"sha256_16", "scripts", "truncated receipt hashes were replaced by full SHA-256 (v1.20)"),
    (r"slides-body", "corpus", "retired wrapper architecture; wrappers input slides.tex (v1.19)"),
    (r"premium palette", "corpus", "'premium' claims removed in v1.19; the system is clean, not premium"),
]

def texts(scope):
    if scope == "scripts":
        return {p: p.read_text(errors="ignore") for p in (ROOT / "scripts").glob("*.py")
                if p.name != "check_consistency.py"}
    files = [ROOT / "SKILL.md", ROOT / "README.md"] + sorted((ROOT / "references").glob("*.md")) \
        + sorted((ROOT / "assets").rglob("*.tex")) + sorted((ROOT / "assets").rglob("*.md"))
    return {p: p.read_text(errors="ignore") for p in files if p.exists()}

# references/02 DEFINES the banned phrases — quoting them there is the
# ban itself, not a violation.
EXEMPT = {"references/02-audience-and-narrative.md": {"carry the (whole )?story", "title=So what"}}

def main():
    failures = []
    for pat, scope, why in STALE:
        for p, t in texts(scope).items():
            if pat in EXEMPT.get(str(p.relative_to(ROOT)), set()):
                continue
            for m in re.finditer(pat, t):
                line = t[:m.start()].count("\n") + 1
                failures.append(f"{p.relative_to(ROOT)}:{line}: stale pattern /{pat}/ — {why}")
    # Version agreement: SKILL.md frontmatter == newest CHANGELOG entry
    skill = (ROOT / "SKILL.md").read_text()
    mv = re.search(r'version:\s*"([\d.]+)"', skill)
    ch = (ROOT / "CHANGELOG.md").read_text()
    mc = re.search(r"## \[([\d.]+)\]", ch)
    if mv and mc and mv.group(1) != mc.group(1):
        failures.append(f"version mismatch: SKILL.md {mv.group(1)} vs CHANGELOG {mc.group(1)}")
    # References 01-18 exist and are named in SKILL.md
    for p in sorted((ROOT / "references").glob("*.md")):
        if p.name not in skill:
            failures.append(f"reference {p.name} is not mentioned in SKILL.md")
    print(json.dumps({"ok": not failures, "failures": failures}, indent=2))
    return 0 if not failures else 1

if __name__ == "__main__":
    sys.exit(main())
