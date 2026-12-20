"""Tests for the shipped Cretan Hieroglyphic reference layer and lookup CLI."""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
CH_DIR = REPO / "data" / "linear-a" / "cretan-hieroglyphic"
CLI = REPO / "tools" / "linear_a" / "cretan_hieroglyphic_lookup.py"

FORBIDDEN_RE = re.compile(r"(?i)(?:claude|anthropic|opus\s*4|gemini|openai|/Users/tomdimino)")


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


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
    done = _run("--list", data=tmp_path)
    assert done.returncode == 2
    assert "cretan_hieroglyphic_signs.json" in done.stderr


@pytest.mark.data
def test_manifest_hashes_policy_and_sanitization() -> None:
    manifest = json.loads((CH_DIR / "MANIFEST.json").read_text(encoding="utf-8"))
    assert manifest["policy"]["merge_into_linear_a"] is False
    assert manifest["policy"]["promotion_allowed"] is False
    assert manifest["policy"]["font_binary_redistributed"] is False
    assert not list(CH_DIR.glob("*.ttf"))

    for fname, meta in manifest["files"].items():
        fpath = CH_DIR / fname
        assert fpath.exists(), f"Missing {fname}"
        assert _sha256(fpath) == meta["sha256"]
        assert fpath.stat().st_size == meta["bytes"]
        text = fpath.read_text(encoding="utf-8")
        m = FORBIDDEN_RE.search(text)
        assert m is None, f"Forbidden token {m.group(0)!r} found in {fname}"


@pytest.mark.data
def test_signary_gseries_pua_and_chic_p17_labels() -> None:
    signs_doc = json.loads((CH_DIR / "cretan_hieroglyphic_signs.json").read_text(encoding="utf-8"))
    records = signs_doc["records"]
    assert len(records) == 129
    assert all(isinstance(r.get("douros_pua"), str) and r["douros_pua"].startswith("U+F2") for r in records)
    assert all("tile_path" not in r for r in records)

    by_id = {r["id"].upper(): r for r in records}
    assert by_id["CH_004"]["douros_pua"] == "U+F20E4"
    assert "human figure" in (by_id["CH_004"].get("label") or "").lower()
    assert by_id["CH_035"]["douros_pua"] == "U+F211A"
    assert "spiral" in (by_id["CH_035"].get("label") or "").lower()
    assert by_id["CH_042"]["douros_pua"] == "U+F2126"
    assert "double-axe" in (by_id["CH_042"].get("label") or "").lower()
    assert by_id["CH_044"]["douros_pua"] == "U+F212A"
    assert "trowel" in (by_id["CH_044"].get("label") or "").lower()
    assert by_id["CH_045"]["douros_pua"] == "U+F212C"
    assert "blade" in (by_id["CH_045"].get("label") or "").lower()

    font_map = json.loads((CH_DIR / "cretan_hieroglyphic_font_map.json").read_text(encoding="utf-8"))
    assert len(font_map["entries"]) == 148
    assert "font_path" not in font_map


@pytest.mark.data
def test_cli_live_queries() -> None:
    listed = _run("--list")
    assert listed.returncode == 0, listed.stderr
    assert len(listed.stdout.strip().splitlines()) == 129

    one = _run("CH_042")
    assert one.returncode == 0, one.stderr
    sign = json.loads(one.stdout)
    assert sign["id"].upper() == "CH_042"
    assert sign["douros_pua"] == "U+F2126"

    pd = _run("--target-system", "Phaistos Disc")
    assert pd.returncode == 0, pd.stderr
    pd_rows = json.loads(pd.stdout)
    assert len(pd_rows) >= 10

    audit = _run("--completion-audit")
    assert audit.returncode == 0, audit.stderr
    summary = json.loads(audit.stdout)
    assert summary["sign_records_total"] == 129
    assert summary["inscription_rows"] == 397
    assert summary["missing_required_by_sign"] == {}

    models = _run("--3d", "all")
    assert models.returncode == 0, models.stderr
    assert json.loads(models.stdout)["model_count"] == 31

    missing = _run("--missing-sounds", "missing")
    assert missing.returncode == 0, missing.stderr
    ms_doc = json.loads(missing.stdout)
    assert ms_doc["summary"]["total_linear_a_distinct_values"] == 52
    # 10 Linear A values have no active CH sign; ro is the most frequent missing value after 010 moved from ro to wi and 094 took e.
    assert ms_doc["count"] == 10
    assert ms_doc["count"] == ms_doc["summary"]["missing_completely_values"]
    assert ms_doc["values"][0]["sound_value"] == "ro"
