"""Tests for Cretan Hieroglyphic lookup support/seal/3D-audit CLI flags,
ch_seal_sna.py, and ch_allograph_vector_test.py.

Unit tests verify exact mathematical primitives (Fisher exact, Pearson r,
greedy modularity on synthetic cliques, Hong 2013 DFT vs. O(n^2) DP exact
Poisson-binomial agreement) plus inline tmp_path fixtures with and without
cretan_hieroglyphic_objects.json. Data-marked tests verify shipped
data/linear-a/cretan-hieroglyphic/ behavior read-only.

Attribution: di Mino
"""
from __future__ import annotations

import json
import math
import os
import subprocess
import sys
from pathlib import Path

import pytest

from tools.linear_a import ch_allograph_vector_test as avt
from tools.linear_a import ch_seal_sna as sna
from tools.linear_a import cretan_hieroglyphic_lookup as chl

REPO = Path(__file__).resolve().parents[2]
TOOLS_DIR = REPO / "tools" / "linear_a"
CH_DIR = REPO / "data" / "linear-a" / "cretan-hieroglyphic"


def _run_cli(script_name: str, *args: str, code: int = 0, data_dir: Path | None = None) -> subprocess.CompletedProcess:
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
    if data_dir is not None:
        env["KAPHTOR_DATA"] = str(data_dir)
    res = subprocess.run(
        [sys.executable, "-B", str(TOOLS_DIR / script_name), *args],
        cwd=REPO,
        env=env,
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert res.returncode == code, f"{script_name} failed ({res.returncode}): {res.stderr}"
    return res


# ---------------------------------------------------------------------------
# Unit tests (inline fixtures & exact math, fresh-clone safe)
# ---------------------------------------------------------------------------


@pytest.mark.unit
def test_sna_exact_math_primitives() -> None:
    # Exact Fisher 2x2: [[4,0],[0,4]] -> P(X=4) = 1 / C(8,4) = 1/70
    f = sna.fisher_exact_2x2(4, 0, 0, 4)
    assert math.isclose(f["p_greater"], 1.0 / 70.0, rel_tol=1e-5)
    assert math.isclose(f["p_two_sided"], 2.0 / 70.0, rel_tol=1e-5)

    # Pearson r on exact linear data
    pr = sna.pearson_r_and_p([1.0, 2.0, 3.0, 4.0, 5.0], [2.0, 4.0, 6.0, 8.0, 10.0])
    assert pr["r"] == 1.0
    assert pr["p_two_sided"] == 0.0

    # Greedy modularity on two disconnected 3-cliques -> 2 communities, Q = 0.5
    nodes = ["a1", "a2", "a3", "b1", "b2", "b3"]
    adj = {u: {} for u in nodes}
    for clique in (["a1", "a2", "a3"], ["b1", "b2", "b3"]):
        for u in clique:
            for v in clique:
                if u != v:
                    adj[u][v] = 1.0
    comms, q = sna.greedy_modularity_communities(nodes, adj)
    assert len(comms) == 2
    assert math.isclose(q, 0.5, abs_tol=1e-3)


@pytest.mark.unit
def test_poisson_binomial_dft_matches_dp_and_binomial() -> None:
    # Heterogeneous probabilities: Hong (2013) DFT must match exact O(n^2) DP to <1e-12
    probs = [0.05, 0.12, 0.25, 0.4, 0.73, 0.91]
    dp = avt.poisson_binomial_pmf_dp(probs)
    dft = avt.poisson_binomial_pmf_dft(probs)
    assert len(dp) == len(dft) == len(probs) + 1
    assert math.isclose(sum(dp), 1.0, abs_tol=1e-12)
    assert math.isclose(sum(dft), 1.0, abs_tol=1e-12)
    for a, b in zip(dp, dft):
        assert abs(a - b) < 1e-12

    # Homogeneous p reduces to exact Binomial(n=5, p=0.2)
    p = 0.2
    n = 5
    homo = avt.poisson_binomial_pmf_dft([p] * n)
    for k in range(n + 1):
        expected = math.comb(n, k) * (p**k) * ((1.0 - p) ** (n - k))
        assert abs(homo[k] - expected) < 1e-12


@pytest.mark.unit
def test_lookup_support_seal_filter_and_absent_objects_fallback(tmp_path: Path, monkeypatch, capsys) -> None:
    """Inline fixture verifies --support, --seal-filter, --3d-audit, and graceful fallback when objects.json is absent."""
    (tmp_path / "cretan_hieroglyphic_signs.json").write_text(
        json.dumps({"records": [{"id": "CH_042", "label": "Double-axe"}]}),
        encoding="utf-8",
    )
    (tmp_path / "cretan_hieroglyphic_inscriptions.json").write_text(
        json.dumps(
            {
                "status": "UNIT_FIXTURE",
                "records": [
                    {
                        "id": "CHIC_058",
                        "object_type": "Barre à 4 faces (Hh)",
                        "material": "argile",
                        "site": "Knossos",
                        "sign_sequences": [{"sequence": "042-019-095"}],
                    },
                    {
                        "id": "CHIC_206",
                        "object_type": "Sceau (S)",
                        "material": "ivoire",
                        "site": "Archanes",
                        "sign_sequences": [{"sequence": "042-019 | 019-095-052"}],
                    },
                    {
                        "id": "CHIC_253",
                        "object_type": "Prisme à 3 faces (S)",
                        "material": "jaspe vert",
                        "site": "Malia",
                        "cms_ref": "CMS II, 2, 256",
                        "sign_sequences": [
                            {"sequence": "044-049"},
                            {"sequence": "038-010-031"},
                            {"sequence": "036-092-031"},
                        ],
                    },
                ],
            }
        ),
        encoding="utf-8",
    )
    (tmp_path / "inscribe_3d_models.json").write_text(
        json.dumps(
            {
                "license": "CC BY 4.0",
                "model_count": 1,
                "models": [
                    {
                        "model_id": "KN_Hh_058",
                        "chic_record_matches": ["CHIC_058"],
                        "cms_ref": None,
                    }
                ],
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(chl, "BASE", tmp_path)

    # Absent cretan_hieroglyphic_objects.json -> clean fallback
    assert chl.main(["--support", "list"]) == 0
    sup_list = json.loads(capsys.readouterr().out)
    assert sup_list["object_metadata_source"].startswith("fallback:")
    assert sup_list["total_inscriptions"] == 3
    assert sup_list["support_class_counts"]["bar_hh"] == 1
    assert sup_list["support_class_counts"]["seal_counting_archanes"] == 1
    assert sup_list["support_class_counts"]["seal_writing_prism"] == 1

    assert chl.main(["--seal-filter", "per_contare"]) == 0
    counting = json.loads(capsys.readouterr().out)
    assert counting["count"] == 1
    assert counting["records"][0]["id"] == "CHIC_206"

    assert chl.main(["--seal-filter", "hdg"]) == 0
    hdg = json.loads(capsys.readouterr().out)
    assert hdg["count"] == 1
    assert hdg["records"][0]["id"] == "CHIC_253"

    assert chl.main(["--3d-audit"]) == 0
    audit = json.loads(capsys.readouterr().out)
    assert audit["count"] == 1
    assert audit["records"][0]["id"] == "CHIC_058"
    assert audit["records"][0]["three_d_audit"]["has_inscribe_3d_model"] is True

    # Now add cretan_hieroglyphic_objects.json with readability & semiotic metadata
    (tmp_path / "cretan_hieroglyphic_objects.json").write_text(
        json.dumps(
            {
                "status": "POPULATED",
                "records": [
                    {
                        "id": "CHIC_253",
                        "support_class": "seal_writing_prism",
                        "anastasiadou_2025_seal_group": "HDG",
                        "santamaria_2025": {"in_sna_sample": True, "readability_1_to_5": 5},
                        "civitillo_2023_semiotic": {
                            "seal_function": "per_scrivere",
                            "all_formula_prism": True,
                            "has_personalizer_compensation": True,
                        },
                    }
                ],
            }
        ),
        encoding="utf-8",
    )
    assert chl.main(["--seal-filter", "prism"]) == 0
    prism_out = json.loads(capsys.readouterr().out)
    assert prism_out["object_metadata_source"] == "cretan_hieroglyphic_objects.json"
    assert prism_out["records"][0]["santamaria_2025"]["readability_1_to_5"] == 5


@pytest.mark.unit
def test_ch_seal_sna_and_allograph_missing_data_exit_2(tmp_path: Path, monkeypatch, capsys) -> None:
    monkeypatch.setattr(chl, "BASE", tmp_path)
    assert sna.main(["--json"]) == 2
    assert "stopped:" in capsys.readouterr().err
    assert avt.main(["--json"]) == 2
    assert "stopped:" in capsys.readouterr().err


# ---------------------------------------------------------------------------
# Shipped data tests (@pytest.mark.data)
# ---------------------------------------------------------------------------


@pytest.mark.data
def test_lookup_support_and_seal_filter_live() -> None:
    sup_list = json.loads(_run_cli("cretan_hieroglyphic_lookup.py", "--support", "list").stdout)
    assert sup_list["total_inscriptions"] == sum(sup_list["support_class_counts"].values())
    assert sup_list["support_class_counts"]["bar_hh"] >= 30

    bars = json.loads(_run_cli("cretan_hieroglyphic_lookup.py", "--support", "bar_hh").stdout)
    assert bars["count"] == sup_list["support_class_counts"]["bar_hh"]
    assert all(r["support_class"] == "bar_hh" for r in bars["records"])

    counting = json.loads(_run_cli("cretan_hieroglyphic_lookup.py", "--seal-filter", "per_contare").stdout)
    assert counting["count"] == 4
    assert {r["id"] for r in counting["records"]} == {"CHIC_206", "CHIC_291", "CHIC_292", "KN_S_4_4_001"}

    clay = json.loads(_run_cli("cretan_hieroglyphic_lookup.py", "--seal-filter", "clay").stdout)
    assert clay["count"] > 150
    assert all(not r["support_class"].startswith("seal_") for r in clay["records"])

    audit_3d = json.loads(_run_cli("cretan_hieroglyphic_lookup.py", "--3d-audit").stdout)
    assert audit_3d["count"] >= 20
    assert all(r["three_d_audit"]["has_inscribe_3d_model"] for r in audit_3d["records"])
    assert "dbas_chs" in audit_3d["three_d_manifest_summary"]["external_databases"]

    row_3d = json.loads(_run_cli("cretan_hieroglyphic_lookup.py", "--chic-row", "CHIC_058", "--3d-audit").stdout)
    assert row_3d[0]["three_d_audit"]["has_inscribe_3d_model"] is True


@pytest.mark.data
def test_ch_seal_sna_cli_live() -> None:
    out = json.loads(_run_cli("ch_seal_sna.py", "--json").stdout)
    prism_sna = out["santamaria_2025_prism_sna"]
    assert prism_sna["graph_metrics"]["n_nodes"] >= 100
    assert 0.5 < prism_sna["graph_metrics"]["density"] < 0.95
    if prism_sna["readability_correlation"]["available"]:
        r_all = prism_sna["readability_correlation"]["all_prisms"]["r"]
        assert 0.35 < r_all < 0.55

    # Ferrara & Weingarten 036-092 -> 038-010 directional asymmetry
    fw = out["ferrara_weingarten_2022_formula_implications"]
    row_36_38 = next(
        r
        for r in fw["directional_implications"]
        if r["antecedent_A"] == "036-092" and r["consequent_B"] == "038-010"
    )
    assert row_36_38["co_occur_AB"] >= 12
    assert row_36_38["P_B_given_A"] > row_36_38["P_A_given_B"]
    assert row_36_38["fisher_p_greater"] < 1e-4

    # Civitillo personalizer compensation
    civ = out["civitillo_2023_personalizer_compensation"]
    assert civ["corpus_detected"]["p_greater"] < 1e-4
    assert civ["civitillo_2023_table2_benchmark"]["p_greater"] < 1e-6

    # Markdown output renders cleanly
    md = _run_cli("ch_seal_sna.py").stdout
    assert "Santamaría (2025)" in md
    assert "036-092" in md


@pytest.mark.data
def test_ch_allograph_vector_test_cli_live() -> None:
    out = json.loads(
        _run_cli(
            "ch_allograph_vector_test.py",
            "--pair",
            "036,057",
            "--pair",
            "018,054",
            "--pair",
            "008,009",
            "--pair",
            "068,086",
            "--json",
        ).stdout
    )
    by_pair = {tuple(r["pair"]): r for r in out["pair_results"]}

    # Same-document co-occurrence veto must fire on 036/057 and 018/054
    assert by_pair[("036", "057")]["co_occurrence_veto"] is True
    assert by_pair[("036", "057")]["verdict"] == "VETOED_DISTINCT_GRAPHEMES"
    assert "CHIC_306" in by_pair[("036", "057")]["co_occurring_documents"]
    assert by_pair[("018", "054")]["co_occurrence_veto"] is True
    assert "CHIC_306" in by_pair[("018", "054")]["co_occurring_documents"]

    # Complementary pairs must not be vetoed
    assert by_pair[("008", "009")]["co_occurrence_veto"] is False
    assert by_pair[("068", "086")]["co_occurrence_veto"] is False
    assert by_pair[("008", "009")]["poisson_binomial_null_p"] is not None

    # Paleographic shift LOO validation beats chance significantly
    loo = out["paleographic_shift_loo"]
    assert loo["n_anchors"] >= 20
    assert loo["exact_p_top1"] < 0.01

    # Top-10 scan CLI works in both markdown and JSON modes
    top_json = json.loads(_run_cli("ch_allograph_vector_test.py", "--top", "10", "--json").stdout)
    assert len(top_json["top_scan"]["top_unvetoed_pairs"]) == 10
    assert all(not r["co_occurrence_veto"] for r in top_json["top_scan"]["top_unvetoed_pairs"])
    md = _run_cli("ch_allograph_vector_test.py", "--top", "10").stdout
    assert "Paleographic Shift Vector" in md
    assert "VETOED_DISTINCT_GRAPHEMES" in md
