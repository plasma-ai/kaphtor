"""Unit tests for Test I (Unsupervised Bound-Affix Morphology & Corpus-Coverage Kernel)."""
from __future__ import annotations

import sys
from pathlib import Path

KERNEL_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KERNEL_DIR))
sys.path.insert(0, str(KERNEL_DIR / "render"))
import c_align as a  # noqa: E402
import lid           # noqa: E402
import morphology_i as mi  # noqa: E402


def test_extract_affixes_v3_enforces_stem_floor_and_v3_projection():
    # 4-sign word containing 2-sign word at tail (SE-TO-I-JA vs I-JA) must NOT produce an alen=2 pair
    words = [
        (("", "i"), ("J", "a")),
        (("S", "e"), ("T", "o"), ("", "i"), ("J", "a")),
        # True 3-sign stem + 2-sign prefix (A-DU-KU-MI-NA vs KU-MI-NA) MUST extract
        (("K", "u"), ("M", "i"), ("N", "a")),
        (("", "a"), ("D", "u"), ("K", "u"), ("M", "i"), ("N", "a")),
    ]
    ft = mi.extract_affixes_v3(words, alphabet_mode="c8_v3")
    assert ft["n_pre"] == 1
    assert ft["n_suf"] == 0
    assert ft["pre_counts"] == {("", "a"): 1}


def test_opaque_stem_extractor_recovers_strict_lb_edges_on_linear_a_only_stems():
    sign_table = a.load_signs()
    signs = lid.sign_keys()
    raw_types = [
        ("A", "TA", "I", "*301", "WA", "E"),
        ("A", "TA", "I", "*301", "WA", "JA"),
        ("SA", "RA2"),
        ("A", "SA", "RA2"),
        ("PA3", "NI"),
        ("PA3", "NI", "NA"),
    ]
    ft = mi.extract_opaque_stem_affixes_v3(raw_types, sign_table, signs, alphabet_mode="c12_v3")
    assert ft["n_pre"] == 1
    assert ft["pre_counts"] == {("", "a"): 1}
    assert ft["n_suf"] == 3
    assert ft["suf_counts"][("N", "a")] == 1
    assert ft["suf_counts"][("J", "a")] == 1
    assert ft["suf_counts"][("", "i")] == 1


def test_extract_affixes_v3_omits_non_common8_consonants_instead_of_merging_vowels():
    # Regression test: under c8_v3, {J, W, Q, Z} must be omitted, never collapsed into bare vowels ("", v3).
    words = [
        (("K", "a"), ("R", "u")),
        (("J", "a"), ("K", "a"), ("R", "u")),  # J-prefix must be masked in c8_v3, kept in c12_v3
        (("K", "a"), ("R", "u"), ("W", "e")),  # W-suffix must be masked in c8_v3, kept in c12_v3
        (("", "a"), ("K", "a"), ("R", "u")),   # Genuine bare vowel prefix must remain in both modes
    ]
    ft8 = mi.extract_affixes_v3(words, alphabet_mode="c8_v3")
    assert ft8["pre_counts"] == {("", "a"): 1}
    assert ft8["suf_counts"] == {}
    assert ft8["n_pre_masked"] == 1
    assert ft8["n_suf_masked"] == 1

    ft12 = mi.extract_affixes_v3(words, alphabet_mode="c12_v3")
    assert ft12["pre_counts"] == {("", "a"): 1, ("J", "a"): 1}
    assert ft12["suf_counts"] == {("W", "i"): 1}
    assert ft12["n_pre_masked"] == 0
    assert ft12["n_suf_masked"] == 0


def test_opaque_stem_extractor_distinguishes_masked_c8_edges_from_non_lb():
    sign_table = a.load_signs()
    signs = lid.sign_keys()
    raw_types = [
        ("A", "TA", "I", "*301", "WA", "E"),
        ("A", "TA", "I", "*301", "WA", "JA"),
    ]
    ft8 = mi.extract_opaque_stem_affixes_v3(raw_types, sign_table, signs, alphabet_mode="c8_v3")
    assert ft8["suf_counts"] == {("", "i"): 1}
    assert ft8["n_suf_masked"] == 1
    assert ft8["n_suf_non_lb"] == 0


def test_evaluate_v3_recovers_own_family():
    sem_train = [
        (("K", "a"), ("R", "u")),
        (("T", "a"), ("K", "a"), ("R", "u")),
        (("M", "a"), ("K", "a"), ("R", "u")),
        (("K", "a"), ("R", "u"), ("T", "i")),
        (("P", "a"), ("R", "a")),
        (("T", "a"), ("P", "a"), ("R", "a")),
        (("M", "a"), ("P", "a"), ("R", "a")),
        (("P", "a"), ("R", "a"), ("M", "a")),
        (("D", "a"), ("M", "u")),
        (("T", "a"), ("D", "a"), ("M", "u")),
    ]
    grk_train = [
        (("K", "a"), ("R", "u")),
        (("K", "a"), ("R", "u"), ("S", "i")),
        (("K", "a"), ("R", "u"), ("N", "o")),
        (("P", "a"), ("R", "a")),
        (("P", "a"), ("R", "a"), ("S", "i")),
        (("P", "a"), ("R", "a"), ("P", "i")),
        (("D", "a"), ("M", "u")),
        (("D", "a"), ("M", "u"), ("S", "i")),
        (("D", "a"), ("M", "u"), ("N", "o")),
    ]
    tr = {"semitic_ba": sem_train, "greek": grk_train}
    rs = mi.evaluate_v3(sem_train, tr, alphabet_mode="c8_v3", n_perm=100, seed=42)
    rg = mi.evaluate_v3(grk_train, tr, alphabet_mode="c8_v3", n_perm=100, seed=42)
    assert rs["winner"] == "semitic_ba"
    assert rg["winner"] == "greek"


def test_shared_cv_grid_helpers_distinguish_prefixing_and_suffixing():
    pre_words = [
        (("K", "a"), ("R", "u")),
        (("J", "a"), ("K", "a"), ("R", "u")),
        (("T", "a"), ("K", "a"), ("R", "u")),
        (("P", "a"), ("T", "i")),
        (("J", "a"), ("P", "a"), ("T", "i")),
        (("N", "a"), ("P", "a"), ("T", "i")),
    ]
    suf_words = [
        (("K", "a"), ("R", "u")),
        (("K", "a"), ("R", "u"), ("S", "i")),
        (("K", "a"), ("R", "u"), ("N", "o")),
        (("P", "a"), ("T", "i")),
        (("P", "a"), ("T", "i"), ("S", "i")),
        (("P", "a"), ("T", "i"), ("N", "o")),
    ]
    f_pre = mi.extract_bound_affixes(pre_words)
    f_suf = mi.extract_bound_affixes(suf_words)
    assert f_pre["pre_rate"] > 0.8
    assert f_suf["pre_rate"] < 0.2
    assert f_pre["pre_c_counts"]["J"] >= 2
    assert f_suf["suf_c_counts"]["S"] >= 2


def test_cap_types_stable_resists_small_vocabulary_perturbations():
    base = [(("K", "a"), ("R", "u"), ("T", v), ("M", v2)) for v in "aeiou" for v2 in "aeiou"]
    base += [(("P", "a"), ("N", v), ("S", v2), ("D", v3)) for v in "aei" for v2 in "aei" for v3 in "aei"]
    cap1 = set(mi._cap_types_stable(base, max_types=30, seed=20261218))
    perturbed = base + [(("J", "a"), ("M", "a"), ("T", "i"))]
    cap2 = set(mi._cap_types_stable(perturbed, max_types=30, seed=20261218))
    assert len(cap1) == 30 and len(cap2) == 30
    assert len(cap1 & cap2) >= 29


def test_exact_length_markov_preserves_length_histogram():
    ref = [
        (("K", "a"), ("R", "u")),
        (("P", "a"), ("T", "i")),
        (("D", "a"), ("M", "u"), ("N", "a")),
        (("S", "a"), ("R", "a"), ("M", "e")),
        (("T", "a"), ("N", "a"), ("T", "e"), ("K", "u")),
    ]
    mk = mi.generate_exact_length_markov(ref, seed=42)
    ref_hist = sorted(len(w) for w in ref)
    mk_hist = sorted(len(w) for w in mk)
    assert mk_hist == ref_hist


def test_triliteral_vowel_alternations_exact_floor():
    # Three V3 contrasts all on R -> p_min_c8 = 1/8 = 0.125
    words = [
        (("A", "a"), ("D", "a"), ("R", "a")),
        (("A", "a"), ("D", "a"), ("R", "o")),
        (("D", "a"), ("T", "a"), ("R", "a")),
        (("D", "a"), ("T", "a"), ("R", "e")),
        (("S", "i"), ("D", "a"), ("R", "e")),
        (("S", "i"), ("D", "a"), ("R", "o")),
    ]
    res = mi.extract_triliteral_vowel_alternations(words)
    assert res["n_pairs_v5"] == 3
    assert res["n_pairs_v3"] == 3
    assert res["occupied_v3_consonants"] == ["R"]
    assert res["p_min_c8"] == 0.125
    assert res["p_min_c12"] == round(1.0 / 12.0, 5)
