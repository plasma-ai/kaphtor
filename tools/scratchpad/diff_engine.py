"""Diff and path-metadata helpers for tools.scratchpad.

Pure Python stdlib: computes both line-level unified diffs and Unicode-aware
word-level inline diffs (suited for single-line JSON/prose edits as well as
multi-line code changes).

Attribution: di Mino
"""

from __future__ import annotations

import difflib
import re
from pathlib import Path

# Tokenize into whitespace runs, Unicode word runs (including combining diacritics),
# or single punctuation characters so Greek/Hebrew/Semitic diacritics diff cleanly.
_TOKEN_RE = re.compile(r"\s+|[\w\u0300-\u036f\u0591-\u05c7]+|[^\s\w]", re.UNICODE)


def tokenize(text: str) -> list[str]:
    return _TOKEN_RE.findall(text)


def infer_project(path_str: str) -> tuple[str, str]:
    """Return (project_label, short_relative_path) for an absolute file path."""
    if not path_str:
        return ("scratchpad", "")
    p = Path(path_str)
    parts = p.parts
    for marker in ("01-Repos", "repos", "skills", "Desktop", "Programming", "Projects"):
        if marker in parts:
            idx = parts.index(marker)
            if idx + 1 < len(parts):
                proj = parts[idx + 1]
                rel = "/".join(parts[idx + 2 :]) or p.name
                return (proj, rel)
    home = Path.home()
    try:
        rel_home = p.relative_to(home)
        if len(rel_home.parts) >= 2:
            return (rel_home.parts[0], "/".join(rel_home.parts[1:]))
        return ("~", str(rel_home))
    except ValueError:
        return (p.parent.name or "file", p.name)


def word_diff_segments(before: str, after: str) -> list[dict[str, str]]:
    """Compute inline word-level diff segments: [{op: 'eq'|'add'|'del', text: str}]."""
    a = tokenize(before)
    b = tokenize(after)
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    segs: list[dict[str, str]] = []

    def push(op: str, text: str) -> None:
        if not text:
            return
        if segs and segs[-1]["op"] == op:
            segs[-1]["text"] += text
        else:
            segs.append({"op": op, "text": text})

    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            push("eq", "".join(a[i1:i2]))
        elif tag == "delete":
            push("del", "".join(a[i1:i2]))
        elif tag == "insert":
            push("add", "".join(b[j1:j2]))
        elif tag == "replace":
            push("del", "".join(a[i1:i2]))
            push("add", "".join(b[j1:j2]))
    return segs


def unified_diff_lines(
    before: str,
    after: str,
    path: str = "",
    context: int = 3,
) -> tuple[list[dict[str, str]], int, int]:
    """Compute unified diff rows plus (lines_added, lines_removed)."""
    before_lines = before.splitlines()
    after_lines = after.splitlines()
    raw = list(
        difflib.unified_diff(
            before_lines,
            after_lines,
            fromfile=f"a/{Path(path).name}" if path else "before",
            tofile=f"b/{Path(path).name}" if path else "after",
            n=context,
            lineterm="",
        )
    )
    rows: list[dict[str, str]] = []
    added = 0
    removed = 0
    for line in raw:
        if line.startswith(("---", "+++")):
            continue
        if line.startswith("@@"):
            rows.append({"op": "hunk", "text": line})
        elif line.startswith("+"):
            added += 1
            rows.append({"op": "add", "text": line[1:]})
        elif line.startswith("-"):
            removed += 1
            rows.append({"op": "del", "text": line[1:]})
        elif line.startswith(" "):
            rows.append({"op": "ctx", "text": line[1:]})
        else:
            rows.append({"op": "ctx", "text": line})
    return rows, added, removed


def build_diff_payload(
    *,
    kind: str,
    path: str = "",
    before: str = "",
    after: str = "",
    title: str = "",
    summary: str = "",
    timestamp: str = "",
    source: str = "agent",
    event_id: str = "",
    session_id: str = "",
    author: str = "",
    author_role: str = "",
    model: str = "",
) -> dict:
    """Build a normalized diff/note event dict ready for SSE and JSONL storage."""
    project, rel_path = infer_project(path) if path else ("scratchpad", "")
    max_inline_chars = 24_000
    truncated = False
    after_display = after
    before_display = before
    if len(after_display) > max_inline_chars:
        after_display = after_display[:max_inline_chars] + "\n... [truncated for display]"
        truncated = True
    if len(before_display) > max_inline_chars:
        before_display = before_display[:max_inline_chars] + "\n... [truncated for display]"
        truncated = True

    if kind == "note":
        unified_rows: list[dict[str, str]] = []
        word_segs: list[dict[str, str]] = []
        lines_added = len(after.splitlines()) if after else 0
        lines_removed = 0
        words_added = len(after.split()) if after else 0
        words_removed = 0
        default_view = "note"
    elif kind in ("write", "append") and not before:
        lines = after_display.splitlines()
        unified_rows = [{"op": "add", "text": ln} for ln in lines[:400]]
        if len(lines) > 400:
            unified_rows.append({"op": "hunk", "text": f"... +{len(lines) - 400} more lines"})
            truncated = True
        word_segs = [{"op": "add", "text": after_display}]
        lines_added = len(after.splitlines())
        lines_removed = 0
        words_added = len(after.split())
        words_removed = 0
        default_view = "unified"
    else:
        unified_rows, lines_added, lines_removed = unified_diff_lines(before_display, after_display, path)
        word_segs = word_diff_segments(before_display, after_display)
        words_added = sum(len(s["text"].split()) for s in word_segs if s["op"] == "add")
        words_removed = sum(len(s["text"].split()) for s in word_segs if s["op"] == "del")
        max_lines = max(len(before.splitlines()), len(after.splitlines()))
        default_view = "word" if max_lines <= 6 else "unified"

    return {
        "id": event_id,
        "kind": kind,
        "source": source,
        "session_id": session_id,
        "author": author,
        "author_role": author_role,
        "model": model,
        "timestamp": timestamp,
        "project": project,
        "path": path,
        "rel_path": rel_path,
        "title": title or (Path(path).name if path else "Note"),
        "summary": summary,
        "default_view": default_view,
        "truncated": truncated,
        "stats": {
            "lines_added": lines_added,
            "lines_removed": lines_removed,
            "words_added": words_added,
            "words_removed": words_removed,
        },
        "word_diff": word_segs,
        "unified_diff": unified_rows,
        "note_body": after if kind == "note" else "",
    }
