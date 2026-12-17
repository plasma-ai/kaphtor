"""Tests for the firewalled Linear B onomasticon control layer, CLI, SQL view, and validator.

Unit tests point KAPHTOR_DATA at inline tmp_path fixtures and never touch shipped data/.
Data tests read data/share-alike/linear-b/ strictly read-only.
"""

from __future__ import annotations

import copy
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
LB_QUERY = ROOT / "tools" / "linear_a" / "linear_b_query.py"
LQ = ROOT / "tools" / "linear_a" / "lq.py"
VALIDATOR = ROOT / "tools" / "linear_a" / "validation" / "check_linear_b_onomasticon.py"

sys.path.insert(0, str(ROOT))
from tools.linear_a.validation import check_linear_b_onomasticon as chk


def _make_entry(
    token: str,
    *,
    intact: bool = True,
    suppressed: bool = False,
    name_type: list[str] | None = None,
    sites: list[str] | None = None,
    site_counts: dict[str, int] | None = None,
    tablet_series: list[str] | None = None,
    slices: list[str] | None = None,
    morph_tags: list[str] | None = None,
    scribal_hands: list[str] | None = None,
    greek_certainty: str = "none",
    language_affiliation: str = "unknown",
    affiliation_evidence: str = "unadjudicated",
    confidence_tier: str = "UNANALYZED",
    la_counterpart: dict | None = None,
    dmic_block: dict | None = None,
    nakassis_block: dict | None = None,
    provenance: str = "auto_seeded",
) -> dict:
    nts = name_type or ["MN"]
    ncs = sorted({chk.NAME_TYPE_TO_CATEGORY[t] for t in nts})
    gender = (
        "mixed"
        if ("MN" in nts and "WN" in nts)
        else "male"
        if "MN" in nts
        else "female"
        if "WN" in nts
        else "unspecified"
        if "PN" in nts
        else None
    )
    sc = site_counts if site_counts is not None else {s: 1 for s in (sites or ["KN"])}
    return {
        "token": token,
        "normalized": token.replace("-", "").replace("]", "").replace("[", ""),
        "consonantal_skeleton": "k-r",
        "lb_key": "" if not intact else "kr",
        "unicode": "",
        "intact": intact,
        "suppressed_in_dmic_supl_2020": suppressed,
        "name_type": nts,
        "name_categories": ncs,
        "gender": gender,
        "sites": sites or list(sc.keys()),
        "site_counts": sc,
        "tablet_series": tablet_series or ["Da"],
        "administrative_domains": ["livestock_pastoral"],
        "prosopographical_slices": slices or [],
        "morphological_tags": morph_tags or [],
        "scribal_hands": scribal_hands or [],
        "attestations": ["KN Da 1078.B"],
        "frequency": sum(sc.values()),
        "source_verified_count": sum(sc.values()),
        "undeciphered_signs": [p for p in token.split("-") if p.startswith("*")],
        "greek_certainty": greek_certainty,
        "greek_candidates": [],
        "language_affiliation": language_affiliation,
        "affiliation_evidence": affiliation_evidence,
        "confidence_tier": confidence_tier,
        "la_counterpart": la_counterpart,
        "etymology": {
            "primary_proposal": None,
            "root": None,
            "meaning": None,
            "rivals": [],
            "notes": "",
        },
        "authority_citations": {
            "dmic": dmic_block,
            "dmic_supl_2020": None,
            "killen_2024": {"page": 950},
            "nakassis_2013": nakassis_block,
            "vc1956": None,
            "linearb_xyz": None,
            "literature": [],
        },
        "provenance": provenance,
    }


def _build_fixture_payload() -> tuple[dict, dict, list[dict]]:
    entries = [
        _make_entry(
            "]a-ka",
            intact=False,
            name_type=["MN"],
            sites=["KN"],
            site_counts={"KN": 1},
            tablet_series=["Da"],
        ),
        _make_entry(
            "a-ka",
            intact=True,
            name_type=["TN"],
            sites=["KN"],
            site_counts={"KN": 2},
            tablet_series=["Da"],
            language_affiliation="aegean",
            affiliation_evidence="override_curated",
            confidence_tier="PROBABLE",
            provenance="override_curated",
        ),
        _make_entry(
            "da-i-pi-ta",
            intact=True,
            name_type=["MN"],
            sites=["KN"],
            site_counts={"KN": 3},
            tablet_series=["Da"],
            slices=["kn_da_dg"],
            scribal_hands=["H117"],
            la_counterpart={
                "match_type": "exact",
                "la_token": "DA-I-PI-TA",
                "la_onomasticon_ref": "DA-I-PI-TA",
                "la_lexicon_ref": None,
                "la_type": "personal_name",
                "la_affiliation": "semitic",
                "la_sites": ["Zakros"],
            },
            dmic_block={"lemma": "da-i-pi-ta", "volume": 1, "page": 150, "footnote_family_tags": ["aegean"]},
        ),
        _make_entry(
            "e-te-wo-ke-re-we-i-jo",
            intact=True,
            name_type=["patronymic"],
            sites=["PY"],
            site_counts={"PY": 4},
            tablet_series=["An"],
            slices=["py_an"],
            morph_tags=["graeco_anatolian_interchange"],
            greek_certainty="unhedged",
            language_affiliation="mycenaean_greek",
            affiliation_evidence="dmic_unhedged_greek",
            confidence_tier="PROBABLE",
            nakassis_block={
                "entry_number": 42,
                "headword": "e-te-wo-ke-re-we-i-jo",
                "page": 240,
                "greek_rendering": "Etewoklewehios",
                "certainty_grade": "probable",
                "distinct_individuals": {"min": 1, "max": 1, "probable": 1},
                "roles": ["military_oka"],
                "places": ["ro-o-wa"],
                "provinces": ["HP"],
            },
        ),
        _make_entry(
            "ka-ra-u-ko",
            intact=True,
            name_type=["MN"],
            sites=["KN"],
            site_counts={"KN": 2},
            tablet_series=["Db"],
            slices=["kn_da_dg"],
            greek_certainty="unhedged",
            language_affiliation="mycenaean_greek",
            affiliation_evidence="dmic_unhedged_greek",
            confidence_tier="PROBABLE",
        ),
        _make_entry(
            "pa-de",
            intact=True,
            name_type=["DN"],
            sites=["KN"],
            site_counts={"KN": 5},
            tablet_series=["Fp(1)"],
            la_counterpart={
                "match_type": "exact_lexicon",
                "la_token": "PA-DE",
                "la_onomasticon_ref": None,
                "la_lexicon_ref": "PA-DE",
                "la_type": "theonym",
                "la_affiliation": "semitic",
                "la_sites": ["Knossos"],
            },
        ),
        _make_entry(
            "ra-wa-ni",
            intact=True,
            suppressed=True,
            name_type=["MN"],
            sites=["KN"],
            site_counts={"KN": 1},
            tablet_series=["Da"],
            la_counterpart={
                "match_type": "exact",
                "la_token": "RA-WA-NI",
                "la_onomasticon_ref": "RA-WA-NI",
                "la_lexicon_ref": None,
                "la_type": "personal_name",
                "la_affiliation": "unknown",
                "la_sites": ["Haghia Triada"],
            },
        ),
        _make_entry(
            "we-we-si-jo",
            intact=True,
            name_type=["MN"],
            sites=["KN"],
            site_counts={"KN": 2},
            tablet_series=["Da"],
            slices=["kn_da_dg", "kn_collectors"],
        ),
        _make_entry(
            "wo-no-wa-ti-si",
            intact=True,
            name_type=["WN"],
            sites=["KN"],
            site_counts={"KN": 1},
            tablet_series=["Ap"],
            slices=["kn_ap"],
            dmic_block={"lemma": "wo-no-wa-ti-si", "volume": 2, "page": 445, "footnote_family_tags": ["anatolian"]},
        ),
    ]
    entries.sort(key=lambda e: e["token"])
    payload = {
        "schema_version": "1.0",
        "description": "Synthetic unit-test Linear B onomasticon.",
        "authors": "di Mino",
        "policy": {"merge_into_linear_a": False},
        "sources": {"dmic": "DMic I-II"},
        "name_types": sorted(chk.VALID_NAME_TYPES),
        "name_categories": sorted(chk.VALID_NAME_CATEGORIES),
        "genders": ["male", "female", "mixed", "unspecified"],
        "language_affiliations": sorted(chk.VALID_LANGUAGE_AFFILIATIONS),
        "greek_certainty_levels": sorted(chk.VALID_GREEK_CERTAINTY),
        "stats": chk.recompute_stats(entries),
        "entries": entries,
    }
    overrides = {
        "schema_version": "1.0",
        "authors": "di Mino",
        "overrides": {
            "a-ka": {
                "language_affiliation": "aegean",
                "confidence_tier": "PROBABLE",
                "name_type": ["TN"],
                "affiliation_evidence": "override_curated",
                "provenance": "override_curated",
            }
        },
    }
    tokens = [
        {"document_id": "KN Da 1078", "token_normalized": "a-ka", "source_status": "DAMOS_VERIFIED_EXACT"},
        {"document_id": "KN Da 1078", "token_normalized": "da-i-pi-ta", "source_status": "DAMOS_VERIFIED_EXACT"},
        {"document_id": "KN Da 1078", "token_normalized": "we-we-si-jo", "source_status": "DAMOS_VERIFIED_EXACT"},
        {"document_id": "KN Db 1105", "token_normalized": "pa-i-to", "source_status": "DAMOS_VERIFIED_EXACT"},
        {"document_id": "KN Db 1105", "token_normalized": "ka-ra-u-ko", "source_status": "DAMOS_VERIFIED_EXACT"},
    ]
    return payload, overrides, tokens


def _run_cmd(script: Path, *args: str, data: Path | None = None) -> subprocess.CompletedProcess:
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
    env.pop("KAPHTOR_DATA", None)
    if data is not None:
        env["KAPHTOR_DATA"] = str(data)
    return subprocess.run(
        [sys.executable, str(script), *args],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        timeout=120,
    )


@pytest.fixture
def lb_data(tmp_path: Path) -> Path:
    payload, overrides, tokens = _build_fixture_payload()
    lb_dir = tmp_path / "share-alike" / "linear-b"
    lb_dir.mkdir(parents=True)
    (lb_dir / "linear_b_onomasticon.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (lb_dir / "linear_b_onomasticon_overrides.json").write_text(
        json.dumps(overrides, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (lb_dir / "linear_b_tokens.jsonl").write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in tokens) + "\n", encoding="utf-8"
    )
    la_dir = tmp_path / "linear-a"
    la_dir.mkdir(parents=True)
    (la_dir / "onomasticon.json").write_text(
        json.dumps(
            {
                "entries": [
                    {
                        "token": "DA-I-PI-TA",
                        "type": "personal_name",
                        "affiliation": "semitic",
                        "reading": "Daipita",
                        "meaning": "test gloss",
                    },
                    {
                        "token": "RA-WA-NI",
                        "type": "personal_name",
                        "affiliation": "unknown",
                        "reading": None,
                        "meaning": None,
                    },
                ]
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    (la_dir / "lexicon.json").write_text(
        json.dumps(
            {
                "entries": [
                    {
                        "word": "PA-DE",
                        "reading": "Pade",
                        "meaning": "theonym",
                        "language_layer": "semitic",
                        "confidence": "PROBABLE",
                    }
                ]
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    return tmp_path


@pytest.mark.unit
def test_onomasticon_filters_and_stats(lb_data: Path):
    done = _run_cmd(LB_QUERY, "onomasticon", "--category", "deity", "--intact-only", "--json", data=lb_data)
    assert done.returncode == 0, done.stderr
    assert [e["token"] for e in json.loads(done.stdout)] == ["pa-de"]

    done = _run_cmd(LB_QUERY, "onomasticon", "--gender", "female", "--dmic-tag", "anatolian", "--json", data=lb_data)
    assert done.returncode == 0, done.stderr
    assert [e["token"] for e in json.loads(done.stdout)] == ["wo-no-wa-ti-si"]

    done = _run_cmd(
        LB_QUERY, "onomasticon", "--site", "PY", "--role", "military_oka",
        "--morph-tag", "graeco_anatolian_interchange", "--json", data=lb_data,
    )
    assert done.returncode == 0, done.stderr
    assert [e["token"] for e in json.loads(done.stdout)] == ["e-te-wo-ke-re-we-i-jo"]

    done = _run_cmd(
        LB_QUERY, "onomasticon", "--series", "Da-Dg", "--intact-only", "--exclude-suppressed", "--stats", "--json",
        data=lb_data,
    )
    assert done.returncode == 0, done.stderr
    stats = json.loads(done.stdout)
    assert stats["total"] == 4
    assert stats["by_name_category"]["personal_name"] == 3
    assert stats["by_name_category"]["place_name"] == 1

    bad = _run_cmd(LB_QUERY, "onomasticon", "--category", "not_a_real_category", data=lb_data)
    assert bad.returncode != 0


@pytest.mark.unit
def test_onomasticon_analyze_prefers_intact_and_emits_override(lb_data: Path):
    done = _run_cmd(LB_QUERY, "onomasticon-analyze", "a-ka", "--json", data=lb_data)
    assert done.returncode == 0, done.stderr
    res = json.loads(done.stdout)
    assert res["token"] == "a-ka"
    assert res["metadata"]["intact"] is True

    stub = _run_cmd(LB_QUERY, "onomasticon-analyze", "da-i-pi-ta", "--emit-override", "--json", data=lb_data)
    assert stub.returncode == 0, stub.stderr
    parsed = json.loads(stub.stdout)["override_stub"]
    assert "da-i-pi-ta" in parsed
    assert parsed["da-i-pi-ta"]["name_type"] == ["MN"]
    assert "etymology" in parsed["da-i-pi-ta"]


@pytest.mark.unit
def test_onomasticon_firth_and_kn_regions_collectors_guard(lb_data: Path):
    done = _run_cmd(LB_QUERY, "onomasticon-firth", "--site", "KN", "--json", data=lb_data)
    assert done.returncode == 0, done.stderr
    res = json.loads(done.stdout)
    assert res["n_names"] > 0
    assert 0.0 <= res["method_a"]["greek_pct"] <= 100.0
    assert 0.0 <= res["method_b"]["greek_pct"] <= 100.0
    assert abs(
        res["method_c"]["greek_pct"] + res["method_c"]["ht_la_pct"] + res["method_c"]["non_ht_la_pct"] - 100.0
    ) < 0.2

    reg_default = _run_cmd(LB_QUERY, "onomasticon-firth", "--kn-regions", "--json", data=lb_data)
    assert reg_default.returncode == 0, reg_default.stderr
    reg_d = json.loads(reg_default.stdout)
    assert reg_d["groups"]["group_iii"]["n_names"] == 1  # da-i-pi-ta only; a-ka & we-we-si-jo excluded
    assert reg_d["groups"]["group_i"]["n_names"] == 1    # ka-ra-u-ko

    reg_incl = _run_cmd(
        LB_QUERY, "onomasticon-firth", "--kn-regions", "--include-collectors", "--json", data=lb_data
    )
    assert reg_incl.returncode == 0, reg_incl.stderr
    reg_i = json.loads(reg_incl.stdout)
    assert reg_i["groups"]["group_iii"]["n_names"] == 2  # da-i-pi-ta + we-we-si-jo


@pytest.mark.unit
def test_kn_regions_read_only_the_shipped_tokens(lb_data: Path):
    """A Linear B occurrence file among the Linear A data, which kaphtor does not ship, changes nothing."""
    before = _run_cmd(LB_QUERY, "onomasticon-firth", "--kn-regions", "--json", data=lb_data)
    assert before.returncode == 0, before.stderr
    (lb_data / "linear-a" / "linear_b_token_occurrences.jsonl").write_text("", encoding="utf-8")
    after = _run_cmd(LB_QUERY, "onomasticon-firth", "--kn-regions", "--json", data=lb_data)
    assert after.returncode == 0, after.stderr
    assert json.loads(after.stdout) == json.loads(before.stdout)


@pytest.mark.unit
def test_missing_onomasticon_exits_two(tmp_path: Path):
    done = _run_cmd(LB_QUERY, "onomasticon", "--stats", data=tmp_path)
    assert done.returncode == 2
    assert "linear_b_onomasticon.json is not in this checkout" in done.stderr


@pytest.mark.unit
def test_lq_lb_overlap_and_sql_view(lb_data: Path):
    pytest.importorskip("duckdb")
    done = _run_cmd(LQ, "lb-overlap", "--json", data=lb_data)
    assert done.returncode == 0, done.stderr
    rows = json.loads(done.stdout)
    assert [r["lb_token"] for r in rows] == ["da-i-pi-ta", "pa-de"]  # suppressed ra-wa-ni excluded by default

    incl = _run_cmd(LQ, "lb-overlap", "--include-suppressed", "--json", data=lb_data)
    assert incl.returncode == 0, incl.stderr
    assert [r["lb_token"] for r in json.loads(incl.stdout)] == ["da-i-pi-ta", "ra-wa-ni", "pa-de"]

    sql = _run_cmd(
        LQ, "--json", "sql",
        "SELECT count(*) AS n FROM linear_b_onomasticon WHERE intact AND NOT suppressed_in_dmic_supl_2020",
        data=lb_data,
    )
    assert sql.returncode == 0, sql.stderr
    assert json.loads(sql.stdout) == [{"n": 7}]


@pytest.mark.unit
def test_validator_catches_leaks_and_drift():
    payload, overrides, _ = _build_fixture_payload()
    la_on = {"DA-I-PI-TA", "RA-WA-NI"}
    la_lex = {"PA-DE"}

    ok_checks = chk.check_payload(payload, overrides, la_on, la_lex, strict_corpus_thresholds=False)
    assert all(ok for _, ok, _ in ok_checks), [c for c in ok_checks if not c[1]]

    def _check_map(p: dict, ov: dict) -> dict[str, bool]:
        return {n: ok for n, ok, _ in chk.check_payload(p, ov, la_on, la_lex, strict_corpus_thresholds=False)}

    # 1. Closed-source prose leak
    bad_prose = copy.deepcopy(payload)
    bad_prose["entries"][1]["authority_citations"]["killen_2024"]["gloss"] = "forged verbatim prose"
    assert _check_map(bad_prose, overrides)["no_closed_source_prose_leaks"] is False

    # 2. Banned non-name appellative leak
    bad_app = copy.deepcopy(payload)
    bad_app["entries"].append(_make_entry(min(chk.BANNED_NON_NAME_LEAKS)))
    res = _check_map(bad_app, overrides)
    assert res["no_banned_non_name_or_ocr_leaks"] is False
    assert res["stats_parity"] is False

    # 3. Linear A -> Linear B firewall leak
    bad_fw = copy.deepcopy(payload)
    bad_fw["entries"][2]["language_affiliation"] = "semitic"
    bad_fw["entries"][2]["affiliation_evidence"] = "la_counterpart_auto_copied"
    assert _check_map(bad_fw, overrides)["firewall_auto_seeded_no_la_leak"] is False

    # 4. Duplicate tokens
    bad_dup = copy.deepcopy(payload)
    bad_dup["entries"].append(copy.deepcopy(bad_dup["entries"][1]))
    assert _check_map(bad_dup, overrides)["unique_token_keys"] is False

    # 5. Override drift
    bad_ov = copy.deepcopy(overrides)
    bad_ov["overrides"]["a-ka"]["confidence_tier"] = "CONFIRMED"
    assert _check_map(payload, bad_ov)["override_preservation_full"] is False

    # 6. Invalid compared_forms status / mismatch
    bad_cf = copy.deepcopy(payload)
    bad_cf["entries"][1]["compared_forms"] = [
        {
            "form": "foo",
            "language": "Greek",
            "source": "DMic I 1",
            "attribution": "Test",
            "status": "invalid_status",
            "note": "Test note.",
        }
    ]
    assert _check_map(bad_cf, overrides)["compared_forms"] is False

    # 7. compared_forms of the wrong type fails the check without stopping the validator
    bad_type = copy.deepcopy(payload)
    bad_type["entries"][1]["compared_forms"] = "foo"
    assert _check_map(bad_type, overrides)["compared_forms"] is False

    # 8. An entry missing a required key, or not an object, fails the check without stopping the validator
    for missing in ("token", "intact", "name_type"):
        bad_keys = copy.deepcopy(payload)
        del bad_keys["entries"][1][missing]
        res = _check_map(bad_keys, overrides)
        assert res["required_entry_keys"] is False, missing
        assert res["stats_parity"] is False, missing
    bad_obj = copy.deepcopy(payload)
    bad_obj["entries"].append("a-ka")
    assert _check_map(bad_obj, overrides)["required_entry_keys"] is False

    # 7. compared_forms of the wrong type fails the check without stopping the validator
    bad_type = copy.deepcopy(payload)
    bad_type["entries"][1]["compared_forms"] = "foo"
    assert _check_map(bad_type, overrides)["compared_forms"] is False


@pytest.mark.unit
def test_manifest_counts_must_match_the_data():
    payload, overrides, _ = _build_fixture_payload()
    counts = chk.manifest_counts(payload, overrides)
    assert counts["total_entries"] == len(payload["entries"])
    assert counts["curated_overrides"] == len(overrides["overrides"])
    assert counts["affiliation_overrides"] == sum("language_affiliation" in v for v in overrides["overrides"].values())
    assert [ok for _, ok, _ in chk.check_manifest_counts(counts, payload, overrides)] == [True]

    off = dict(counts, affiliation_overrides=counts["affiliation_overrides"] + 1)
    (_, ok, detail), = chk.check_manifest_counts(off, payload, overrides)
    assert ok is False and "affiliation_overrides" in detail

    short = {k: v for k, v in counts.items() if k != "total_entries"}
    assert [ok for _, ok, _ in chk.check_manifest_counts(short, payload, overrides)] == [False]


@pytest.mark.data
def test_shipped_onomasticon_passes_validator_and_manifest_pins():
    done = _run_cmd(VALIDATOR)
    assert done.returncode == 0, done.stdout + "\n" + done.stderr
    assert "0 failed" in done.stdout


@pytest.mark.data
def test_shipped_cli_and_sql_smoke():
    pytest.importorskip("duckdb")
    done = _run_cmd(LB_QUERY, "onomasticon", "--category", "theonym", "--intact-only", "--stats", "--json")
    assert done.returncode == 0, done.stderr
    # 68 intact theonyms after reclassifying po-ti-ni-ja-we / po-ti-ni-ja-we-jo-jo -> uncertain_name (-2),
    # adding DN to pa-ze (+1), and retiring unattested misspelling i-qe-a (for i-qe-ja, -1)
    assert json.loads(done.stdout)["total"] == 68

    an = _run_cmd(LB_QUERY, "onomasticon-analyze", "e-te-wo-ke-re-we-i-jo", "--json")
    assert an.returncode == 0, an.stderr
    assert json.loads(an.stdout)["token"] == "e-te-wo-ke-re-we-i-jo"

    firth = _run_cmd(LB_QUERY, "onomasticon-firth", "--kn-regions", "--json")
    assert firth.returncode == 0, firth.stderr
    reg = json.loads(firth.stdout)["groups"]
    assert reg["group_ii"]["free_vowel_pct"] > reg["group_i"]["free_vowel_pct"]

    ov = _run_cmd(LQ, "lb-overlap", "--site", "KN", "--json")
    assert ov.returncode == 0, ov.stderr
    rows = json.loads(ov.stdout)
    assert len(rows) >= 20
    assert "ra-wa-ni" not in {r["lb_token"] for r in rows}

    cf = _run_cmd(LB_QUERY, "onomasticon", "--compared-form", "A-KI-RU-UM", "--json")
    assert cf.returncode == 0, cf.stderr
    cf_rows = json.loads(cf.stdout)
    assert any(r["token"] == "a-qi-ru" for r in cf_rows)
