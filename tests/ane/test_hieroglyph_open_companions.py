"""Tests for open-licensed Anatolian & Aegean companion datasets in data/ane/.

Verifies:
- data/ane/cms-chic-seals/ (339 DAI/CMS Heidelberg CHIC seals metadata pointers)
- data/ane/luwian-site-atlas/ (483 CC BY 4.0 sites, doi:10.5281/zenodo.17128262)
- data/ane/palac-anatolian-contact/ (10,230 CC BY 4.0 rows, doi:10.5281/zenodo.2602874)
- Exact MANIFEST.json SHA-256 pins, record counts, and anti-circularity policies
- tools/ane/query_anatolian_open.py CLI subcommands (stats, palac, luwian-sites, cms-seals)
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
ANE = REPO / "data" / "ane"
CLI = REPO / "tools" / "ane" / "query_anatolian_open.py"


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


@pytest.mark.data
@pytest.mark.parametrize(
    ("folder", "min_records"),
    [
        ("cms-chic-seals", 339),
        ("luwian-site-atlas", 483),
        ("palac-anatolian-contact", 10230),
    ],
)
def test_companion_manifests_and_hashes(folder: str, min_records: int) -> None:
    d = ANE / folder
    manifest = json.loads((d / "MANIFEST.json").read_text(encoding="utf-8"))
    assert manifest["policy"]["merge_into_linear_a"] is False
    assert manifest["policy"]["promotion_allowed"] is False

    for fname, meta in manifest["files"].items():
        fpath = d / fname
        assert fpath.exists(), f"Missing {fname}"
        assert _sha256(fpath) == meta["sha256"]
        assert fpath.stat().st_size == meta["bytes"]
        rows = [json.loads(l) for l in fpath.read_text(encoding="utf-8").splitlines() if l.strip()]
        assert len(rows) == meta["records"]
        assert len(rows) >= min_records


@pytest.mark.data
def test_cms_seals_pointer_only_policy() -> None:
    d = ANE / "cms-chic-seals"
    manifest = json.loads((d / "MANIFEST.json").read_text(encoding="utf-8"))
    assert manifest["policy"]["images_redistributed"] is False
    for ext in ("*.jpg", "*.jpeg", "*.png", "*.webp", "*.tif"):
        assert not list(d.glob(ext))


@pytest.mark.data
def test_cli_subcommands_palac_luwian_sites_cms_seals() -> None:
    for args, min_hits in [
        (["stats", "--json"], None),
        (["palac", "Hitt.", "--json"], 10),
        (["luwian-sites", "Karabel", "--json"], 1),
        (["cms-seals", "Malia", "--json"], 5),
    ]:
        res = subprocess.run(
            [sys.executable, str(CLI), *args],
            capture_output=True,
            text=True,
            check=True,
        )
        data = json.loads(res.stdout)
        if min_hits is None:
            assert data["palac_anatolian_contact"]["total_records"] == 10230
            assert data["luwian_site_atlas"]["total_sites"] == 483
            assert data["cms_chic_seals"]["total_seals"] == 339
        else:
            assert data["count"] >= min_hits, f"Expected >= {min_hits} hits for {args}"


def test_bulk_hittite_precision_guardrails(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from tools.core import contact_lexicon
    from tools.linear_a.analysis import luwian_detector

    sample = [
        {"id": "anat:luw:001", "language": "Luwian", "form_original": "tarhunt", "consonant_skeleton": "t-r-h-n-t", "match_keys": ["trhnt"], "meaning": "storm god"},
        {"id": "anat:hit:001", "language": "Hittite", "form_original": "watar", "consonant_skeleton": "w-t-r", "match_keys": ["wtr"], "meaning": "water"},
        {"id": "anat:curated:001", "language": "Hittite", "form_original": "kullupi", "consonant_skeleton": "k-l-p", "match_keys": ["klp"], "meaning": "pruning-knife"},
    ]
    lex_path = tmp_path / "anatolian_lexicon.jsonl"
    lex_path.write_text("\n".join(json.dumps(r) for r in sample) + "\n", encoding="utf-8")

    # contact_lexicon.load_all_contact_indexes excludes anat:hit:* by default
    idx_default = contact_lexicon.load_all_contact_indexes(tmp_path)["anatolian"]
    assert "trhnt" in idx_default and "klp" in idx_default and "wtr" not in idx_default
    idx_all = contact_lexicon.load_all_contact_indexes(tmp_path, include_bulk_hittite=True)["anatolian"]
    assert "wtr" in idx_all

    # luwian_detector.load_anatolian_lexicon excludes anat:hit:* by default
    monkeypatch.setattr(luwian_detector, "ANATOLIAN_LEXICON_PATH", lex_path)
    default_ids = {r["id"] for r in luwian_detector.load_anatolian_lexicon()}
    assert default_ids == {"anat:luw:001", "anat:curated:001"}
    all_ids = {r["id"] for r in luwian_detector.load_anatolian_lexicon(include_hittite=True)}
    assert all_ids == {"anat:luw:001", "anat:hit:001", "anat:curated:001"}
