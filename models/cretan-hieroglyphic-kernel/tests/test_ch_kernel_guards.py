"""Unit and live-corpus tests for CH kernel sensitivity guardrails:
CH-RoleGate (--role-gate), CH-SmallCorpusGuard (--small-corpus-guard),
and Del Freo (2023) anchor stratification (--la-anchor-tier).

Attribution: di Mino
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import pytest

sys.dont_write_bytecode = True

SUITE_DIR = Path(__file__).resolve().parents[1]
if str(SUITE_DIR) not in sys.path:
    sys.path.insert(0, str(SUITE_DIR))

import ch_kernel


@pytest.mark.unit
def test_poisson_binomial_dft_matches_dp_and_binomial() -> None:
    """Hong (2013) DFT exact Poisson-binomial matches O(n^2) DP to <1e-12 and reduces to Binomial."""
    probs = [0.02, 0.08, 0.19, 0.45, 0.81]
    dp = ch_kernel.poisson_binomial_pmf_dp(probs)
    dft = ch_kernel.poisson_binomial_pmf_dft(probs)
    assert len(dp) == len(dft) == len(probs) + 1
    assert math.isclose(sum(dp), 1.0, abs_tol=1e-12)
    assert math.isclose(sum(dft), 1.0, abs_tol=1e-12)
    for a, b in zip(dp, dft):
        assert abs(a - b) < 1e-12

    p = 0.25
    n = 6
    homo = ch_kernel.poisson_binomial_pmf_dft([p] * n)
    for k in range(n + 1):
        expected = math.comb(n, k) * (p**k) * ((1.0 - p) ** (n - k))
        assert abs(homo[k] - expected) < 1e-12


@pytest.mark.unit
def test_filter_map_by_la_anchor_tier_invariants(tmp_path: Path) -> None:
    """Del Freo (2023) anchor tier filter preserves exact map on 'all' and stratifies df_t1 / df_t1_t2."""
    corr_path = tmp_path / "corr.json"
    corr_path.write_text(
        json.dumps(
            {
                "records": [
                    {"ch_number": "042", "linear_a_name": "a", "del_freo_2023_la_tier": "DF-T1"},
                    {"ch_number": "019", "linear_a_name": "sa", "del_freo_2023_la_tier": "DF-T2"},
                    {"ch_number": "052", "linear_a_name": "ne", "del_freo_2023_la_tier": "DF-T3"},
                    {"ch_number": "005", "linear_a_name": "zu", "del_freo_2023_la_tier": "DF-UnLB"},
                ]
            }
        ),
        encoding="utf-8",
    )
    sample = {"042": "a", "019": "sa", "052": "ne", "005": "zu"}

    kept_all, aud_all = ch_kernel.filter_map_by_la_anchor_tier(sample, "all", corr_path=corr_path)
    assert kept_all == sample
    assert aud_all["dropped_signs"] == 0

    kept_t1, aud_t1 = ch_kernel.filter_map_by_la_anchor_tier(sample, "df_t1", corr_path=corr_path)
    assert kept_t1 == {"042": "a"}
    assert aud_t1["retained_signs"] == 1

    kept_t12, aud_t12 = ch_kernel.filter_map_by_la_anchor_tier(sample, "df_t1_t2", corr_path=corr_path)
    assert kept_t12 == {"042": "a", "019": "sa"}
    assert aud_t12["retained_signs"] == 2

    # Fallback when correspondence file lacks del_freo_2023_la_tier
    kept_fb, aud_fb = ch_kernel.filter_map_by_la_anchor_tier(sample, "df_t1", corr_path=tmp_path / "missing.json")
    assert kept_fb == {"042": "a"}
    assert aud_fb["correspondence_metadata_source"].startswith("fallback:")


@pytest.mark.unit
def test_calibrate_cross_corpus_overlap_pb_synthetic() -> None:
    """Synthetic CH->LA overlap calibration computes exact DFT/DP agreement and detects exact hits."""
    ch_words = [("042", "019"), ("019", "095"), ("042", "095", "019")]
    val_map = {"042": "a", "019": "sa", "095": "ra"}
    la_words = {("a", "sa"), ("sa", "ra"), ("ka", "ta"), ("ta", "na")}
    res = ch_kernel.calibrate_cross_corpus_overlap_pb(ch_words, val_map, la_words, la_vocab_size=20)
    assert res["n_readable_words"] == 3
    assert res["n_exact_la_hits"] == 2
    assert res["matched_words"] == ["a-sa", "sa-ra"]
    assert res["max_dft_dp_diff"] < 1e-12
    assert 0.0 < res["hong_2013_dft_p_ge_k"] < 0.01


@pytest.mark.data
def test_ch_role_gate_and_small_corpus_guard_live(tmp_path: Path) -> None:
    """Live CH-RoleGate, CH-SmallCorpusGuard, and --la-anchor-tier execute cleanly and satisfy invariants."""
    exp14, exp24, ch_all, _, _, ch_post = ch_kernel.load_ch_split()
    raw_all = ch_kernel.extract_raw_ch_affix_pairs(ch_all)
    tables, signs = ch_kernel.r.load_tables(), ch_kernel.lid.sign_keys()
    alphabet = sorted(signs)
    syl_to_key = ch_kernel.build_syl_to_key(signs)
    fam_train, _ = ch_kernel.mi.load_family_splits(tables, signs, mode="omission")
    models = {
        fam: ch_kernel.mi.BoundAffixModel(
            ch_kernel.mi.extract_bound_affixes(ch_kernel.mi._cap_types(words)), alphabet
        )
        for fam, words in sorted(fam_train.items())
    }
    la_words, la_vocab, _ = ch_kernel.load_la_bigram_scorer()

    # 1. CH-RoleGate with live objects.json (if present) and absent objects.json fallback
    rg = ch_kernel.run_role_gate(exp14, exp24, syl_to_key, models, n_perm=100, seed=20261203)
    assert rg["slices"]["baseline_all"]["n_types"] == len(ch_all)
    assert rg["slices"]["poursat_8_formula_strip"]["n_types"] < len(ch_all)
    assert rg["slices"]["exclude_trial_seal_271"]["n_types"] <= len(ch_all)
    assert rg["slices"]["support_petschaft"]["n_types"] > 0
    assert rg["slices"]["support_prism"]["n_types"] > 0
    assert rg["slices"]["support_clay"]["n_types"] > 0
    if ch_kernel.CH_OBJ_PATH.is_file():
        assert rg["santamaria_readability_slices"]["available"] is True
        assert rg["santamaria_readability_slices"]["readability_4_5"]["n_types"] > 0
        assert rg["santamaria_readability_slices"]["readability_1_2"]["n_types"] > 0

    rg_no_obj = ch_kernel.run_role_gate(
        exp14, exp24, syl_to_key, models, obj_path=tmp_path / "absent.json", n_perm=50, seed=20261203
    )
    assert rg_no_obj["object_metadata_source"].startswith("fallback:")
    assert rg_no_obj["santamaria_readability_slices"]["available"] is False

    # 2. CH-SmallCorpusGuard: Corazza (2024) Zipf-tail n>=5 + Hong (2013) PB null
    sg = ch_kernel.run_small_corpus_guard(
        ch_all, ch_post, raw_all, exp14, exp24, la_words, la_vocab, syl_to_key, models, n_perm=100, seed=20261203
    )
    z = sg["corazza_2024_zipf_tail_ablation"]
    assert z["min_sign_token_freq"] == 5
    assert 0 < z["word_types_retained"] < z["word_types_baseline"]
    assert z["view_a_raw_polarity_n5"]["n_transitions"] > 0
    pb14 = sg["hong_2013_poisson_binomial_overlap_calibration"]["ch_all_vs_la_exp14_strict"]
    pb24 = sg["hong_2013_poisson_binomial_overlap_calibration"]["ch_all_vs_la_exp24_exploratory"]
    assert pb14["max_dft_dp_diff"] < 1e-12
    assert pb24["max_dft_dp_diff"] < 1e-12
    assert 0.0 <= pb14["hong_2013_dft_p_ge_k"] <= 1.0
    assert 0.0 <= pb24["hong_2013_dft_p_ge_k"] <= 1.0

    # 3. Del Freo (2023) --la-anchor-tier stratification on live exp14/exp24
    f14_t1, aud_t1 = ch_kernel.filter_map_by_la_anchor_tier(exp14, "df_t1")
    f14_t12, aud_t12 = ch_kernel.filter_map_by_la_anchor_tier(exp14, "df_t1_t2")
    assert set(f14_t1).issubset(set(f14_t12))
    assert set(f14_t12).issubset(set(exp14))
    assert aud_t1["retained_signs"] == 5
    assert aud_t12["retained_signs"] == 10


@pytest.mark.data
def test_guards_read_words_under_the_doubt_rule() -> None:
    """Both guards read words as load_ch_split does: a sign CHIC prints in italics ends its group's reading there too,
    and italics_path=None (--keep-doubtful) reads it as certain in the guards as in the corpus."""
    exp14, exp24, ch_all, _, _, ch_post = ch_kernel.load_ch_split()
    _, _, kept_all, _, _, _ = ch_kernel.load_ch_split(italics_path=None)
    raw_all = ch_kernel.extract_raw_ch_affix_pairs(ch_all)
    tables, signs = ch_kernel.r.load_tables(), ch_kernel.lid.sign_keys()
    alphabet = sorted(signs)
    syl_to_key = ch_kernel.build_syl_to_key(signs)
    fam_train, _ = ch_kernel.mi.load_family_splits(tables, signs, mode="omission")
    models = {
        fam: ch_kernel.mi.BoundAffixModel(
            ch_kernel.mi.extract_bound_affixes(ch_kernel.mi._cap_types(words)), alphabet
        )
        for fam, words in sorted(fam_train.items())
    }
    la_words, la_vocab, _ = ch_kernel.load_la_bigram_scorer()

    rg_doubt = ch_kernel.run_role_gate(exp14, exp24, syl_to_key, models, n_perm=20, seed=20261203)
    rg_kept = ch_kernel.run_role_gate(exp14, exp24, syl_to_key, models, italics_path=None, n_perm=20, seed=20261203)
    # 226 / 279 before PE Hh 017 a opened with a lost sign, [•]-080-057-070 (Tsipopoulou & Hallager 2010, 72);
    # 225 / 278 before PK_S_484, a second publication of CHIC_289, was excluded; 223 / 276 before PE He 011 a ended
    # in a lost sign, 061-013-[•] (Tsipopoulou & Hallager 2010, 77).
    assert rg_doubt["slices"]["baseline_all"]["n_types"] == len(ch_all) == 222
    assert rg_kept["slices"]["baseline_all"]["n_types"] == len(kept_all) == 275

    # The Zipf-tail sign counts come from the inscriptions, not from ch_all: the same words, read twice.
    def zipf(italics_path):
        sg = ch_kernel.run_small_corpus_guard(
            ch_all, ch_post, raw_all, exp14, exp24, la_words, la_vocab, syl_to_key, models,
            italics_path=italics_path, n_perm=20, seed=20261203,
        )
        z = sg["corazza_2024_zipf_tail_ablation"]
        return z["total_distinct_signs"], z["signs_retained_ge_threshold"]

    # 82 / 87 distinct signs before PE Hh 017 a opened with a lost sign: 080 stood in no other word.
    # 81 before CMS VI Add. 2 b read 057-005-031 (CMS VI.2, 696): 055 stands in no other word but italic ones.
    assert zipf(ch_kernel.CH_ITALICS_PATH) == (80, 43)
    assert zipf(None) == (86, 52)


@pytest.mark.data
def test_duplicate_publications_are_excluded_from_statistics() -> None:
    """A record that republishes another (duplicate_of) is the same object. The kernel skips records only by
    default_stats_excluded, so a duplicate must carry it, or one seal counts twice (PK_S_484 = CHIC_289)."""
    records = json.loads(ch_kernel.CH_INSC_PATH.read_text(encoding="utf-8"))["records"]
    ids = {r["id"] for r in records}
    duplicates = [r for r in records if r.get("duplicate_of")]
    assert duplicates, "no record carries duplicate_of, so this guard tests nothing"
    for r in duplicates:
        assert r["duplicate_of"] in ids, r["id"]
        assert r.get("default_stats_excluded") is True, r["id"]


@pytest.mark.data
def test_ch_kernel_cli_new_flags_and_backward_compatibility(tmp_path: Path) -> None:
    """CLI accepts --role-gate, --small-corpus-guard, and --la-anchor-tier; default omits new top-level keys."""
    out_default = tmp_path / "default.json"
    rc0 = ch_kernel.main(
        [
            "run",
            "--seed",
            "20261203",
            "--perms",
            "50",
            "--lb-perms",
            "50",
            "--power-draws",
            "1",
            "--power-perms",
            "20",
            "--l3-draws",
            "1",
            "--holdout-perms",
            "20",
            "--out",
            str(out_default),
        ]
    )
    assert rc0 == 0
    d0 = json.loads(out_default.read_text(encoding="utf-8"))
    assert "ch_role_gate" not in d0
    assert "ch_small_corpus_guard" not in d0
    assert "la_anchor_tier_audit" not in d0
    assert d0["manifest"]["policy"]["merge_into_linear_a"] is False
    assert d0["manifest"]["policy"]["promotion_allowed"] is False

    out_guarded = tmp_path / "guarded.json"
    rc1 = ch_kernel.main(
        [
            "run",
            "--seed",
            "20261203",
            "--perms",
            "50",
            "--lb-perms",
            "50",
            "--power-draws",
            "1",
            "--power-perms",
            "20",
            "--l3-draws",
            "1",
            "--holdout-perms",
            "20",
            "--role-gate",
            "--small-corpus-guard",
            "--la-anchor-tier",
            "df_t1_t2",
            "--out",
            str(out_guarded),
        ]
    )
    assert rc1 == 0
    d1 = json.loads(out_guarded.read_text(encoding="utf-8"))
    assert "ch_role_gate" in d1
    assert "ch_small_corpus_guard" in d1
    assert d1["la_anchor_tier_audit"]["la_anchor_tier"] == "df_t1_t2"
    assert d1["corpora_counts"]["exp14_core_signs"] == 10
    assert d1["manifest"]["policy"]["merge_into_linear_a"] is False
    assert d1["manifest"]["policy"]["promotion_allowed"] is False
