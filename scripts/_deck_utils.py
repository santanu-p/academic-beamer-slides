"""Shared LaTeX, config, subprocess, and path helpers for academic-beamer-slides."""
from __future__ import annotations

import re
import shutil
import subprocess
import sys
from pathlib import Path

WRAPPER_NAMES = {"notes.tex", "handout.tex"}
SKIP_DIRS = {"build", ".git", "__pycache__"}


def configure_utf8_stdio() -> None:
    """Use UTF-8 with replacement on stdout/stderr so non-ASCII titles survive Windows cp1252."""
    for stream_name in ("stdout", "stderr"):
        stream = getattr(sys, stream_name, None)
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


def run_tool(cmd: list[str], cwd: Path | None = None, timeout: int = 600) -> tuple[int, str, str]:
    """Run an external CLI tool cleanly across Windows (.cmd/.bat/.exe) and POSIX."""
    resolved = shutil.which(cmd[0]) or cmd[0]
    proc = subprocess.run(
        [resolved, *cmd[1:]],
        cwd=cwd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
    )
    return proc.returncode, proc.stdout or "", proc.stderr or ""


def is_escaped(text: str, idx: int) -> bool:
    """Return True if text[idx] is preceded by an odd number of backslashes."""
    bs = 0
    j = idx - 1
    while j >= 0 and text[j] == "\\":
        bs += 1
        j -= 1
    return (bs % 2) == 1


def strip_tex_comments(text: str) -> str:
    """Strip unescaped LaTeX % comments line-by-line while keeping \\% and \\\\ %."""
    out_lines: list[str] = []
    for line in text.splitlines():
        cut = None
        for i, ch in enumerate(line):
            if ch == "%" and not is_escaped(line, i):
                cut = i
                break
        out_lines.append(line if cut is None else line[:cut])
    return "\n".join(out_lines)


def split_document_body(text: str) -> str:
    """Return content after \\begin{document} (and before \\end{document}) if present."""
    if "\\begin{document}" in text:
        text = text.split("\\begin{document}", 1)[1]
    if "\\end{document}" in text:
        text = text.split("\\end{document}", 1)[0]
    return text


def extract_balanced_brace(text: str, open_idx: int) -> tuple[str, int]:
    """Extract substring inside balanced {...} starting at open_idx."""
    if open_idx >= len(text) or text[open_idx] != "{":
        return "", open_idx
    depth = 0
    for i in range(open_idx, len(text)):
        ch = text[i]
        if ch == "{" and not is_escaped(text, i):
            depth += 1
        elif ch == "}" and not is_escaped(text, i):
            depth -= 1
            if depth == 0:
                return text[open_idx + 1 : i], i + 1
    return text[open_idx + 1 :], len(text)


def extract_balanced_bracket(text: str, open_idx: int) -> tuple[str, int]:
    """Extract substring inside balanced [...] starting at open_idx."""
    if open_idx >= len(text) or text[open_idx] != "[":
        return "", open_idx
    depth = 0
    for i in range(open_idx, len(text)):
        ch = text[i]
        if ch == "[":
            depth += 1
        elif ch == "]":
            depth -= 1
            if depth == 0:
                return text[open_idx + 1 : i], i + 1
    return text[open_idx + 1 :], len(text)


def resolve_project_file(
    raw_target: str,
    bases: tuple[Path, ...],
    extensions: tuple[str, ...],
) -> Path | None:
    """Resolve raw_target against candidate base dirs, appending extensions safely (dot-safe)."""
    target = raw_target.strip()
    if not target:
        return None
    for base in bases:
        cand = base / target
        if cand.is_file():
            return cand.resolve()
        for ext in extensions:
            c_ext = Path(f"{cand}{ext}")
            if c_ext.is_file():
                return c_ext.resolve()
    return None


def collect_document_segments(root: Path, entry: Path | None = None) -> list[tuple[Path, str]]:
    """Walk active .tex body in presentation order, excluding preambles and wrapper duplication."""
    base_dir = root if root.is_dir() else root.parent
    start = entry if entry is not None else (root if root.is_file() else root / "main.tex")
    if start is None or not start.exists():
        all_tex = [
            p for p in (sorted(root.rglob("*.tex")) if root.is_dir() else [])
            if not any(part in SKIP_DIRS for part in p.relative_to(root).parts)
        ]
        filtered = [p for p in all_tex if p.name not in WRAPPER_NAMES]
        if any(p.name == "slides.tex" for p in filtered) and any(p.name == "main.tex" for p in filtered):
            filtered = [p for p in filtered if p.name != "main.tex"]
        out: list[tuple[Path, str]] = []
        for p in filtered:
            clean = strip_tex_comments(p.read_text(encoding="utf-8", errors="replace"))
            body = split_document_body(clean) if "\\begin{document}" in clean else clean
            out.append((p, body))
        return out

    segments: list[tuple[Path, str]] = []
    seen: set[Path] = set()

    def walk(tex_path: Path) -> None:
        resolved = tex_path.resolve()
        if resolved in seen or not resolved.is_file():
            return
        seen.add(resolved)
        raw = tex_path.read_text(encoding="utf-8", errors="replace")
        clean = strip_tex_comments(raw)
        body = split_document_body(clean) if "\\begin{document}" in clean else clean
        pos = 0
        for m in re.finditer(r"\\(?:input|include)\{([^}]+)\}", body):
            if m.start() > pos:
                segments.append((tex_path, body[pos:m.start()]))
            inc = resolve_project_file(m.group(1), (base_dir, tex_path.parent), (".tex",))
            if inc is not None:
                walk(inc)
            pos = m.end()
        segments.append((tex_path, body[pos:]))

    walk(start)
    return segments


def collect_project_tex_files(root: Path, entry: Path | None = None) -> list[Path]:
    """Collect active .tex files from main.tex/entry following \\input/\\include without duplicates."""
    ordered: list[Path] = []
    seen: set[Path] = set()
    for tex_path, _ in collect_document_segments(root, entry):
        resolved = tex_path.resolve()
        if resolved not in seen:
            seen.add(resolved)
            ordered.append(tex_path)
    return ordered


def extract_slides_in_order(body: str) -> list[dict]:
    """Parse \\begin{frame} and \\dividerframe items in order with titles and Time: markers."""
    events: list[tuple[int, str, int]] = []
    for m in re.finditer(r"\\begin\{frame\}", body):
        events.append((m.start(), "frame", m.end()))
    for m in re.finditer(r"\\dividerframe\{", body):
        events.append((m.start(), "divider", m.end()))
    events.sort(key=lambda x: x[0])

    slides: list[dict] = []
    for idx, (start, kind, end_pos) in enumerate(events):
        next_start = events[idx + 1][0] if idx + 1 < len(events) else len(body)
        chunk = body[start:next_start]
        if kind == "divider":
            _, p1 = extract_balanced_brace(body, end_pos - 1)
            while p1 < len(body) and body[p1].isspace():
                p1 += 1
            title = ""
            if p1 < len(body) and body[p1] == "{":
                title, _ = extract_balanced_brace(body, p1)
            tm = re.search(r"Time:\s*(\d+)\s*s", chunk)
            secs = int(tm.group(1)) if tm else 10
            slides.append({"slide": len(slides) + 1, "kind": "divider", "seconds": secs, "title": title.strip()})
        else:
            pos = end_pos
            while pos < len(body) and body[pos].isspace():
                pos += 1
            if pos < len(body) and body[pos] == "[":
                _, pos = extract_balanced_bracket(body, pos)
                while pos < len(body) and body[pos].isspace():
                    pos += 1
            title = ""
            if pos < len(body) and body[pos] == "{":
                title, _ = extract_balanced_brace(body, pos)
            else:
                ft = re.search(r"\\frametitle\{", chunk)
                if ft:
                    title, _ = extract_balanced_brace(chunk, ft.end() - 1)
            tm = re.search(r"Time:\s*(\d+)\s*s", chunk)
            secs = int(tm.group(1)) if tm else 0
            slides.append({"slide": len(slides) + 1, "kind": "frame", "seconds": secs, "title": title.strip()})
    return slides


def _strip_yaml_inline_comment(line: str) -> str:
    in_single = False
    in_double = False
    for i, ch in enumerate(line):
        if ch == "'" and not in_double:
            in_single = not in_single
        elif ch == '"' and not in_single and not is_escaped(line, i):
            in_double = not in_double
        elif ch == "#" and not in_single and not in_double and (i == 0 or line[i - 1].isspace()):
            return line[:i]
    return line


def parse_deck_config(project: Path) -> dict[str, object]:
    """Parse key settings from DECK_CONFIG.yaml using standard library only."""
    cfg_path = project / "DECK_CONFIG.yaml"
    result: dict[str, object] = {}
    if not cfg_path.is_file():
        return result
    text = cfg_path.read_text(encoding="utf-8", errors="replace")
    section = None
    for raw_line in text.splitlines():
        no_comment = _strip_yaml_inline_comment(raw_line)
        if not no_comment.strip():
            continue
        indent = len(no_comment) - len(no_comment.lstrip(" "))
        stripped = no_comment.strip()
        if ":" not in stripped:
            continue
        key, raw_val = stripped.split(":", 1)
        key = key.strip()
        raw_val_stripped = raw_val.strip()
        if indent == 0 and raw_val_stripped == "":
            section = key
            continue
        if indent == 0:
            section = None
        val = raw_val_stripped
        if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
            val = val[1:-1]
        target_key = f"{section}.{key}" if (indent > 0 and section) else key
        if target_key == "minutes":
            try:
                num = float(val)
                result[target_key] = int(num) if num.is_integer() else num
            except ValueError:
                pass
        elif val.lower() in ("true", "false"):
            result[target_key] = val.lower() == "true"
        else:
            result[target_key] = val
    return result
