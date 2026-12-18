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
