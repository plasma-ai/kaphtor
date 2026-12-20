"""Tests for the shipped ORACC Hurro-Urartian glossary (data/share-alike/oracc-hurro-urartian/)."""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
DATA_DIR = REPO / "data" / "share-alike" / "oracc-hurro-urartian"
DATA = DATA_DIR / "hurro_urartian_oracc_glossary.jsonl"
MANIFEST = DATA_DIR / "MANIFEST.json"
CLI = REPO / "tools" / "ane" / "query_hurro_urartian_glossary.py"

FORBIDDEN_RE = re.compile(
    r"/Users/|/home/|sasson|monti|oip\s*57|urkesh\.org|richter|laroche|glh|bgh",
    re.IGNORECASE,
)


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _run_q(*args: str) -> dict:
    r = subprocess.run(
        [sys.executable, "-I", str(CLI), *args, "--json"],
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(r.stdout)


@pytest.mark.data
def test_manifest_hashes_counts_and_policy() -> None:
    assert DATA.exists() and MANIFEST.exists()
    m = json.loads(MANIFEST.read_text(encoding="utf-8"))
    assert m["schema_version"] == 1
    assert m["corpus_id"] == "oracc-hurro-urartian"
    assert m["license"] == "CC BY-SA 3.0"
    assert m["policy"]["merge_into_linear_a"] is False
    assert m["policy"]["promotion_allowed"] is False

    meta = m["files"]["hurro_urartian_oracc_glossary.jsonl"]
    assert _sha256(DATA) == meta["sha256"]
    assert DATA.stat().st_size == meta["bytes"]

    rows = [json.loads(line) for line in DATA.read_text(encoding="utf-8").splitlines() if line.strip()]
    assert len(rows) == meta["records"] == m["summary"]["total_rows"] == 1029
    assert m["summary"]["unique_xhu_by_oracc_id"] == 154
    assert m["summary"]["by_lang"] == {"xhu": 275, "xur": 602, "xur-944": 5, "xur-946": 147}
    assert set(m["summary"]["by_project"]) == {"dcclt", "dcclt/signlists", "ecut", "aemw/amarna", "aemw/ugarit"}


@pytest.mark.data
def test_t5_copyright_and_path_firewall() -> None:
    raw = DATA.read_text(encoding="utf-8") + "\n" + MANIFEST.read_text(encoding="utf-8")
    assert not FORBIDDEN_RE.search(raw)


@pytest.mark.data
def test_cli_hurrian_urartian_nfkd_norms_and_dedup() -> None:
    d_xhu = _run_q("--lang", "xhu", "--gloss", "king")
    assert d_xhu["total_hits"] >= 1
    assert any(row["cf"] == "everni" for row in d_xhu["results"])
    assert not d_xhu["provenance"]["file"].startswith("/")

    d_xur = _run_q("--lang", "xur", "ebani")
    assert d_xur["results"][0]["match_basis"] == 0
    assert d_xur["results"][0]["project"] == "ecut"

    # NFKD folding: ASCII digit e2 matches subscript E₂
    d_e2 = _run_q("--lang", "xur", "e2")
    assert d_e2["total_hits"] >= 15
    assert any(row["cf"] == "E₂" for row in d_e2["results"])

    # norms searchable (awari=fe -> awari)
    d_norm = _run_q("awari=fe")
    assert any(row["cf"] == "awari" and row["match_basis"] == 0 for row in d_norm["results"])

    # Folded gloss search (Haldi reaches Ḫaldi)
    d_haldi = _run_q("--gloss", "Haldi")
    assert any("Ḫaldi" in row["gw"] or any("Ḫaldi" in s["mng"] for s in row["senses"]) for row in d_haldi["results"])

    # Default deduplication suppresses dcclt/signlists mirror of dcclt:xhu unless --all-projects is passed
    d_dedup = _run_q("--lang", "xhu", "everni")
    assert not any(row["project"] == "dcclt/signlists" for row in d_dedup["results"])
    d_all = _run_q("--lang", "xhu", "everni", "--all-projects")
    assert any(row["project"] == "dcclt/signlists" for row in d_all["results"])

    # --stats prints valid manifest JSON
    stats = subprocess.run([sys.executable, "-I", str(CLI), "--stats"], capture_output=True, text=True, check=True)
    assert json.loads(stats.stdout)["corpus_id"] == "oracc-hurro-urartian"

    # Whitespace-only query is rejected
    bad = subprocess.run([sys.executable, "-I", str(CLI), "   "], capture_output=True, text=True)
    assert bad.returncode != 0
