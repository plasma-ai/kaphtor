"""Unit tests for Test M (Cross-Domain Posterior Transfer M3 & Dictionary-Free QAP Companion)."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

KERNEL_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KERNEL_DIR))
sys.path.insert(0, str(KERNEL_DIR / "render"))

import transfer_m as tm  # noqa: E402


def test_frobenius_transfer_gain_matches_bruteforce_40320():
    rng = np.random.default_rng(1234)
    ll = rng.normal(0.0, 2.0, size=tm.N_PERMS)
    post = tm._posterior_from_ll(ll)
    q_mat = tm._marginal_q_matrix(post)
    # Row and column sums of Q must equal 1.0 (doubly stochastic)
    assert np.allclose(q_mat.sum(axis=0), 1.0, atol=1e-12)
    assert np.allclose(q_mat.sum(axis=1), 1.0, atol=1e-12)

    w_mat = rng.normal(0.0, 1.0, size=(8, 8))
    # Brute force g(pi) = sum_c W[c, pi(c)] across all 40,320 permutations
    g_brute = np.sum(w_mat[np.arange(8)[None, :], tm.ALL_PERMS], axis=1)
    brute_gain = float(np.dot(post, g_brute) - g_brute.mean())
    fast_gain = tm._transfer_gain_exact(post, q_mat, w_mat, None)
    assert abs(brute_gain - fast_gain) < 1e-12


def test_exact_left_right_exceedances_identity_delta():
    # Sharp delta posterior at identity (perm 0) + diagonal reward matrix -> unique max at identity (1/40320)
    post = np.zeros(tm.N_PERMS, dtype=np.float64)
    post[0] = 1.0
    q_mat = tm._marginal_q_matrix(post)
    w_mat = np.eye(8, dtype=np.float64) * 2.0
    obs = tm._transfer_gain_exact(post, q_mat, w_mat, None)
    left_ge, right_ge = tm._exact_left_right_exceedances(q_mat, w_mat, obs_gain=obs)
    assert left_ge == 1
    assert right_ge == 1


def test_qap_perm_then_res_is_strictly_permutation_equivariant():
    rng = np.random.default_rng(20261221)
    ref_mats = {
        f"fam_{i}": (rng.normal(0.0, 1.0, size=(8, 8)), rng.normal(0.0, 1.0, size=(2, 8)))
        for i in range(4)
    }
    a_pmi = rng.normal(0.0, 1.0, size=(8, 8))
    a_bnd = rng.normal(0.0, 1.0, size=(2, 8))

    # Permute target by a non-trivial permutation sigma; the multiset of scores across S_8 MUST be identical!
    sigma = np.array([3, 7, 1, 5, 0, 6, 2, 4], dtype=np.intp)
    a_pmi_p = a_pmi[sigma[:, None], sigma[None, :]]
    a_bnd_p = a_bnd[:, sigma]

    # Check that if we align ref_mats["fam_0"] with a_pmi vs permute both, exact winner score is invariant
    ref_mats_p = {
        k: (m[sigma[:, None], sigma[None, :]], b[:, sigma])
        for k, (m, b) in ref_mats.items()
    }
    r1 = tm.eval_qap_perm_then_res(a_pmi, a_bnd, ref_mats, bnd_weight=0.50)
    r2 = tm.eval_qap_perm_then_res(a_pmi_p, a_bnd_p, ref_mats_p, bnd_weight=0.50)
    assert r1["winner"] == r2["winner"]
    for fam in ref_mats:
        assert abs(r1["families"][fam]["r"] - r2["families"][fam]["r"]) < 1e-4
        assert r1["families"][fam]["p_margin"] == r2["families"][fam]["p_margin"]
        assert r1["families"][fam]["p_max_margin"] == r2["families"][fam]["p_max_margin"]


def test_training_concept_shuffle_exact_multiset_count():
    # 7 anchors with counts {TOTAL:1, DEFICIT:1, WHEAT:1, VESSEL:4} -> 7! / 4! = 210 distinct assignments
    anchors = [
        ("KU-RO", "TOTAL"), ("KI-RO", "DEFICIT"), ("KU-NI-SU", "WHEAT"),
        ("A-KA-NU", "VESSEL"), ("SU-PU", "VESSEL"), ("PA-TA-QE", "VESSEL"), ("DA-RO-PA", "VESSEL"),
    ]
    rng = np.random.default_rng(7)
    cache = {
        (i, c): rng.normal(0.0, 0.2, size=tm.N_PERMS)
        for i in range(len(anchors))
        for c in ("TOTAL", "DEFICIT", "WHEAT", "VESSEL")
    }
    w_mat = rng.normal(0.0, 0.5, size=(8, 8))
    res = tm._training_concept_shuffle_p(anchors, cache, w_mat, None, obs_gain=0.0)
    assert res["exact"] is True
    assert res["n_distinct_total"] == 210
    assert res["n_evaluated"] == 210


def test_predictive_lead_on_linear_b_passes_greek_and_fails_both_wrong_targets():
    res = tm.prediction_report(calibration_only=True)
    assert "linear_a" not in res
    control = res["control"]
    greek = control["greek_to_greek"]
    assert greek["nominal"] is True
    assert greek["margin"] > 0
    assert greek["p"] == max(row["p"] for row in greek["nulls"].values()) < 0.05
    for name in ("greek_to_semitic", "ba_sem_to_semitic"):
        wrong = control[name]
        assert wrong["target"] == "semitic"
        assert wrong["gain"]["semitic"] > 0  # A gain alone would let the wrong target through
        assert wrong["margin"] < 0
        assert wrong["p"] > 0.05
        assert wrong["nominal"] is False
    assert res["calibrated"] is True
