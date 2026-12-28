"""Tests for the shipped Phaistos Disc corpus, sign map, and lookup CLI."""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
LINEAR_A = REPO / "data" / "linear-a"
CLI = REPO / "tools" / "linear_a" / "phaistos_disc_lookup.py"

FORBIDDEN_RE = re.compile(r"(?i)(?:claude|anthropic|opus\s*4|gemini|openai|/Users/tomdimino)")


def _run(*args: str, data: Path | None = None) -> subprocess.CompletedProcess[str]:
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
    if data is not None:
        env["KAPHTOR_DATA"] = str(data)
    return subprocess.run(
        [sys.executable, str(CLI), *args],
        cwd=REPO,
        env=env,
        capture_output=True,
        text=True,
        timeout=60,
    )


def test_missing_dataset_reports_exit_2(tmp_path: Path) -> None:
    done = _run("--stats", data=tmp_path)
    assert done.returncode == 2
    assert "phaistos_disc.json" in done.stderr


@pytest.mark.data
def test_shipped_files_sanitized_and_complete() -> None:
    for fname in ("phaistos_disc.json", "phaistos_disc_sign_map.json"):
        text = (LINEAR_A / fname).read_text(encoding="utf-8")
        m = FORBIDDEN_RE.search(text)
        assert m is None, f"Forbidden token {m.group(0)!r} found in {fname}"

    disc = json.loads((LINEAR_A / "phaistos_disc.json").read_text(encoding="utf-8"))
    assert len(disc["transcription"]["side_A"]) == 31
    assert len(disc["transcription"]["side_B"]) == 30
    assert disc["metadata"]["total_signs"] == 45
    assert disc["metadata"]["total_occurrences"] == 241
    # The Disc carries no readings: a group is its signs and its stroke
    keys = {k for side in ("side_A", "side_B") for group in disc["transcription"][side] for k in group}
    assert keys == {"group", "signs", "sign_count", "has_oblique_stroke", "stroke_on_sign", "has_unknown_sign",
                    "unknown_note"}
    assert "translation_attempt" not in disc["metadata"]

    # A sign takes a value only from a Linear A sign, and both files give the same one
    sign_map = json.loads((LINEAR_A / "phaistos_disc_sign_map.json").read_text(encoding="utf-8"))
    bridge = {b["pd_sign"]: b for b in sign_map["sign_bridge"]}
    for number, record in bridge.items():
        correspondence = disc["signs"][f"{number:02d}"]["la_correspondence"]
        assert correspondence["la_value"] == record["la_phonetic_value"], number
        if correspondence["la_value"] != "unassigned":
            assert correspondence["la_sign"] and record["la_correspondent"], number


@pytest.mark.data
def test_cli_live_queries() -> None:
    stats = _run("--stats")
    assert stats.returncode == 0, stats.stderr
    assert "61 (A:31, B:30)" in stats.stdout and "242" in stats.stdout

    freq = _run("--frequency", "--json")
    assert freq.returncode == 0, freq.stderr
    freq_rows = json.loads(freq.stdout)
    non_damaged = [r for r in freq_rows if r["sign"] > 0]
    assert len(non_damaged) == 45
    assert sum(r["count"] for r in non_damaged) == 241

    sign = _run("--sign", "2")
    assert sign.returncode == 0, sign.stderr
    assert "PLUMED HEAD" in sign.stdout.upper()

    group = _run("--group", "A1")
    assert group.returncode == 0, group.stderr
    assert "A1" in group.stdout

    neighbours = _run("--neighbours", "12")
    assert neighbours.returncode == 0, neighbours.stderr
    assert "SHIELD" in neighbours.stdout.upper() or "12" in neighbours.stdout
