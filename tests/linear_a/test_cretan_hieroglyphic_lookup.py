"""Tests for the shipped Cretan Hieroglyphic reference layer and lookup CLI."""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
import unicodedata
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


def _linear_b_values() -> dict[int, str | None]:
    """Each Linear B sign number with the value in its Unicode name; None where Unicode gives none."""
    values: dict[int, str | None] = {}
    for code in range(0x10000, 0x10100):
        m = re.fullmatch(r"LINEAR B (?:SYLLABLE|SYMBOL) B(\d+)(?: (\w+))?", unicodedata.name(chr(code), ""))
        if m:
            values[int(m[1])] = m[2].lower() if m[2] else None
    return values


def _correspondence_faults(rec: dict, lb_values: dict[int, str | None]) -> list[str]:
    """Where a record's code point or Linear B value is not that of the sign the record names."""
    faults = []
    if "linear_a_unicode" in rec:
        code, sign = rec["linear_a_unicode"], rec["linear_a_sign"]
        name = unicodedata.name(chr(int(code.removeprefix("U+"), 16)), "") if code else ""
        coded = re.match(r"LINEAR A SIGN AB?(\d+)", name)
        named = re.match(r"AB?(\d+)", sign or "")
        if (coded and int(coded[1])) != (named and int(named[1])):
            faults.append(f"{sign} has {code} {name}")
    if "linear_b_sign" in rec:
        value = rec["linear_b_value"]
        if rec["linear_b_sign"] is None:
            if value is not None:
                faults.append(f"no Linear B sign, value {value}")
        else:
            expected = lb_values[int(re.search(r"\d+", rec["linear_b_sign"])[0])]
            spelled = (value or "").translate(str.maketrans("₂₃", "23"))
            if expected and value != "?" and spelled != expected:
                faults.append(f"{rec['linear_b_sign']} has {value}, not {expected}")
    if rec.get("linear_a_sign") and "CH->Linear B" in rec["basis"]:
        faults.append("a Linear A sign on a Linear B basis")
    return faults


def test_correspondence_faults_on_a_crossed_record() -> None:
    good = {"linear_a_sign": "AB01", "linear_a_unicode": "U+10600", "linear_b_sign": "B 01", "linear_b_value": "da",
            "basis": "palaeographic CH->Linear A correspondence"}
    crossed = {**good, "linear_a_unicode": None, "linear_b_value": "so",
               "basis": "palaeographic CH->Linear B correspondence"}
    assert _correspondence_faults(good, _linear_b_values()) == []
    assert len(_correspondence_faults(crossed, _linear_b_values())) == 3


@pytest.mark.data
def test_correspondences_name_one_sign_throughout() -> None:
    doc = json.loads((CH_DIR / "cretan_hieroglyphic_ch_la_correspondences.json").read_text(encoding="utf-8"))
    lb_values = _linear_b_values()
    assert lb_values[8] == "a"
    faults = {r["id"]: f for r in doc["records"] if (f := _correspondence_faults(r, lb_values))}
    assert faults == {}


@pytest.mark.data
def test_signary_gseries_pua_and_picture_labels() -> None:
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
    assert "stamp seal" in (by_id["CH_044"].get("label") or "").lower()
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
