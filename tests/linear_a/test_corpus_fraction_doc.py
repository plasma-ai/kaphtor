"""The fraction-sign table in data/linear-a/corpus.md has the counts of corpus.json."""
from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
CORPUS = ROOT / "data/linear-a/corpus.json"
FRACTIONS = range(0x10740, 0x10756)  # A 701-732
OTHER_SIGNS = range(0x10760, 0x10768)  # A 800-807, which are no fractions
ROW = re.compile(r"^\| `(\w+)` \| (\d+) \| (\d+) \| (\d+) in (\d+) records \|$", re.MULTILINE)


def _text(value: object) -> str:
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        return " ".join(_text(v) for v in value)
    if isinstance(value, dict):
        return " ".join(_text(v) for v in value.values())
    return ""


def _counts(records: list[dict], field: str) -> tuple[int, int, int, int]:
    fractions = others = holding = 0
    for record in records:
        points = [ord(c) for c in _text(record.get(field))]
        f = sum(p in FRACTIONS for p in points)
        o = sum(p in OTHER_SIGNS for p in points)
        fractions, others, holding = fractions + f, others + o, holding + bool(f or o)
    return fractions, others, fractions + others, holding


def test_counts_keep_the_two_sets_apart():
    records = [{"words": ["\U00010740\U00010760", "KU-RO"]}, {"words": ["\U00010755"]}, {"words": ["\U00010756"]}, {}]
    assert _counts(records, "words") == (2, 1, 3, 2)


def test_documented_fraction_counts_match_the_corpus():
    with CORPUS.open("rb") as f:
        if f.read(8) == b"version ":
            pytest.skip("corpus.json is a Git LFS pointer")
    data = json.loads(CORPUS.read_text(encoding="utf-8"))
    records = list(data.values()) if isinstance(data, dict) else data
    doc = (ROOT / "data/linear-a/corpus.md").read_text(encoding="utf-8")
    rows = {m[1]: tuple(int(n) for n in m.groups()[1:]) for m in ROW.finditer(doc)}
    assert set(rows) == {"transcription", "parsedInscription", "words", "transliteratedWords"}
    assert rows == {field: _counts(records, field) for field in rows}
