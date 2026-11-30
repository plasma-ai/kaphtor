"""Tests for open-licensed Hittite/Anatolian datasets ported to kaphtor.

Verifies:
- data/ane/hittite-open-lexicon/ (CC BY 4.0 TLHdig 0.4 lemmas + Public Domain Sturtevant 1936)
- data/share-alike/hittite-divine-names/ (CC BY-SA 4.0 Cammarosano HDN 0.2)
- Exact MANIFEST.json SHA-256 pins, record counts, and anti-circularity policies
- Strict T5 copyright firewall (zero CHD, Puhvel HED, Kloekhorst EDHIL, Weeks 1985, Hoffner 1967 text)
- tools/ane/query_anatolian_open.py CLI subcommands (stats, tlhdig, sturtevant, hdn)
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
ANE_LEX = REPO / "data" / "ane" / "hittite-open-lexicon"
SA_HDN = REPO / "data" / "share-alike" / "hittite-divine-names"
CLI = REPO / "tools" / "ane" / "query_anatolian_open.py"


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


@pytest.mark.data
def test_hittite_open_lexicon_manifest_and_hashes() -> None:
    manifest = json.loads((ANE_LEX / "MANIFEST.json").read_text(encoding="utf-8"))
    assert manifest["policy"]["merge_into_linear_a"] is False
    assert manifest["policy"]["promotion_allowed"] is False
    assert "CC BY 4.0" in manifest["license"]
    assert "Public Domain" in manifest["license"]

    for fname, meta in manifest["files"].items():
        fpath = ANE_LEX / fname
        assert fpath.exists(), f"Missing {fname}"
        assert _sha256(fpath) == meta["sha256"]
        assert fpath.stat().st_size == meta["bytes"]
        rows = [json.loads(l) for l in fpath.read_text(encoding="utf-8").splitlines() if l.strip()]
        assert len(rows) == meta["records"]

    assert manifest["summary"]["tlhdig_lemmas"]["total_lemmas"] >= 8000
    assert manifest["summary"]["sturtevant_1936"]["total_entries"] >= 1500


@pytest.mark.data
def test_hittite_divine_names_manifest_and_hashes() -> None:
    manifest = json.loads((SA_HDN / "MANIFEST.json").read_text(encoding="utf-8"))
    assert manifest["license"] == "CC BY-SA 4.0"
    assert manifest["policy"]["merge_into_linear_a"] is False
    assert manifest["policy"]["promotion_allowed"] is False

    for fname, meta in manifest["files"].items():
        fpath = SA_HDN / fname
        assert fpath.exists(), f"Missing {fname}"
        assert _sha256(fpath) == meta["sha256"]
        assert fpath.stat().st_size == meta["bytes"]
        rows = [json.loads(l) for l in fpath.read_text(encoding="utf-8").splitlines() if l.strip()]
        assert len(rows) == meta["records"]

    assert manifest["summary"]["general_list_entries"] == 1176
    assert manifest["summary"]["attestation_rows"] == 4382


@pytest.mark.data
def test_t5_no_copyrighted_dictionary_sources_in_ported_files() -> None:
    forbidden = ("CHD P", "CHD Š", "CHD L–N", "Puhvel HED", "Kloekhorst EDHIL", "Weeks 1985", "Hoffner 1967")
    for folder in (ANE_LEX, SA_HDN):
        for p in folder.glob("*.jsonl"):
            txt = p.read_text(encoding="utf-8")
            for term in forbidden:
                assert term not in txt, f"Forbidden copyrighted source '{term}' found in {p.name}"


@pytest.mark.data
def test_cli_subcommands_tlhdig_sturtevant_hdn() -> None:
    for args, min_hits in [
        (["stats", "--json"], None),
        (["tlhdig", "watar", "--json"], 1),
        (["sturtevant", "pahhur", "--json"], 1),
        (["hdn", "Tarhunt", "--json"], 1),
        (["hdn", "--attestations", "ambaššiyaš", "--json"], 1),
    ]:
        res = subprocess.run(
            [sys.executable, str(CLI), *args],
            capture_output=True,
            text=True,
            check=True,
        )
        data = json.loads(res.stdout)
        if min_hits is None:
            assert "tlhdig_lemmas" in data
            assert "sturtevant_1936" in data
            assert "hittite_divine_names" in data
        else:
            assert data["count"] >= min_hits, f"Expected >= {min_hits} hits for {args}"
