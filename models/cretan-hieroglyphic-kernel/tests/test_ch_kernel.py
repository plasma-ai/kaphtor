"""Unit tests for the Cretan Hieroglyphic deterministic evaluation suite (ch_kernel.py)."""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

sys.dont_write_bytecode = True

SUITE_DIR = Path(__file__).resolve().parents[1]
if str(SUITE_DIR) not in sys.path:
    sys.path.insert(0, str(SUITE_DIR))

import ch_kernel

LEDGER_PATH = SUITE_DIR / "runs" / "ch-kernel-ledger.json"
FULL_ANE_LEDGER_PATH = SUITE_DIR / "runs" / "ch-kernel-full-ane-ledger.json"


def test_parse_ch_words_filters_damaged_and_logograms() -> None:
    """Undamaged >=2-sign syllabogram groups (001..096) parse cleanly; damaged/logogram groups are excluded."""
    assert ch_kernel.parse_ch_words("042-019-095 | 044-049") == [
        ("042", "019", "095"),
        ("044", "049"),
    ]
    assert ch_kernel.parse_ch_words("042-[019]-095 | 042-019? | vacat | 042-153 | 042") == []
    assert ch_kernel.parse_ch_words("038-010-031 / 056-047-031") == [
        ("038", "010", "031"),
        ("056", "047", "031"),
    ]


def test_parse_ch_words_never_joins_across_a_lost_or_foreign_sign() -> None:
    """A lost sign (•) or a sign outside the CH numbering (*566) breaks the group: no word is read across it."""
    assert ch_kernel.parse_ch_words("X 085-011-•-001 32") == []
    assert ch_kernel.parse_ch_words("028-•-049 | •-062-011-056 | 042-019-•-•") == []
    assert ch_kernel.parse_ch_words("X 042-033-011-*566") == []
    assert ch_kernel.parse_ch_words("X 042-033-011 | 080-057-070") == [
        ("042", "033", "011"),
        ("080", "057", "070"),
    ]


def test_extract_raw_ch_affix_pairs_containment_and_alternation() -> None:
    """Phonetics-free transition extractor detects stem containment and >=4-sign alternations deterministically."""
    synthetic = [
        ("010", "020"),
        ("042", "010", "020"),        # prefix containment: 042
        ("010", "020", "031"),        # suffix containment: 031
        ("011", "012", "013", "049"), # suffix alternation pair with 070
        ("011", "012", "013", "070"),
    ]
    out = ch_kernel.extract_raw_ch_affix_pairs(synthetic)
    assert out["n_types"] == 5
    assert out["n_pre"] == 1
    assert out["n_suf"] == 2
    assert out["n_transitions"] == 3
    assert out["pre_rate"] == round(1 / 3, 4)
    assert out["top_prefix_signs"] == [("042", 1)]
    assert dict(out["top_suffix_signs"]) == {"031": 1, "049": 1, "070": 1}


def test_load_ch_split_counts_and_emblem_exclusion() -> None:
    """Shipped CH corpus splits into exact audited counts with emblems and Archanes/Arkalochori excluded."""
    exp14, exp24, ch_all, ch_clay, ch_chic, ch_post = ch_kernel.load_ch_split()
    # 15 vocalized CV values (005 = ṯ and 068 = *28b stay out). 279 types since groups with a lost sign (•)
    # are no longer read as words (-11), numerals left the sign strings of PE He 001 and PE Hh 017 (+2), and
    # PE He 001 is no longer read across its two faces as 042-033-011-040 (-1).
    assert len(exp14) == 15
    assert len(exp24) == 24
    assert set(exp14).issubset(set(exp24))
    assert len(ch_all) == 279
    assert len(ch_clay) == 164
    assert len(ch_chic) == 255
    assert len(ch_post) == 33
    emblems = {("044", "049"), ("044", "005"), ("046", "044")}
    assert emblems.isdisjoint(set(ch_all))


def test_raw_ch_polarity_matches_audited_counts() -> None:
    """Zero-phonetics View A yields exact 28 transitions (10 pre, 18 suf) and deterministic tie-breaking."""
    _, _, ch_all, ch_clay, _, _ = ch_kernel.load_ch_split()
    raw_all = ch_kernel.extract_raw_ch_affix_pairs(ch_all)
    raw_clay = ch_kernel.extract_raw_ch_affix_pairs(ch_clay)
    assert raw_all["n_transitions"] == 28
    assert raw_all["n_pre"] == 10
    assert raw_all["n_suf"] == 18
    assert raw_all["pre_rate"] == 0.3571
    assert raw_all["top_prefix_signs"][0] == ("042", 2)
    assert raw_all["top_suffix_signs"][0] == ("031", 5)
    assert raw_clay["n_transitions"] == 9
    assert raw_clay["pre_rate"] == 0.5556


def test_manifest_policy_guards_and_ledger_check() -> None:
    """Manifest enforces observational-only policy flags, corpus_profile, and SHA-256 pins."""
    prev_ane = os.environ.get("KAPHTOR_ANE_DIR")
    try:
        os.environ["KAPHTOR_ANE_DIR"] = "/dev/null"
        manifest = ch_kernel.build_manifest()
        assert manifest["corpus_profile"] == "open"
        assert manifest["optional_ane_inputs"] == {}
        assert manifest["policy"]["merge_into_linear_a"] is False
        assert manifest["policy"]["promotion_allowed"] is False
        assert manifest["policy"]["exp24_status"] == "EXPLORATORY"
        assert len(manifest["inputs"]) == 11
        assert LEDGER_PATH.is_file(), f"Missing pinned ledger: {LEDGER_PATH}"
        assert ch_kernel.main(["check", "--ledger", str(LEDGER_PATH)]) == 0
        if FULL_ANE_LEDGER_PATH.is_file():
            # Swapping full_ane ledger into open environment must fail check!
            assert ch_kernel.main(["check", "--ledger", str(FULL_ANE_LEDGER_PATH)]) == 1
    finally:
        if prev_ane is None:
            os.environ.pop("KAPHTOR_ANE_DIR", None)
        else:
            os.environ["KAPHTOR_ANE_DIR"] = prev_ane

    if FULL_ANE_LEDGER_PATH.is_file() and prev_ane and Path(prev_ane).is_dir():
        full_manifest = ch_kernel.build_manifest()
        assert full_manifest["corpus_profile"] == "full_ane"
        assert len(full_manifest["optional_ane_inputs"]) == 4
        assert ch_kernel.main(["check", "--ledger", str(FULL_ANE_LEDGER_PATH)]) == 0
        # Swapping open ledger into full_ane environment must fail check!
        assert ch_kernel.main(["check", "--ledger", str(LEDGER_PATH)]) == 1


def test_projected_affix_scoring_is_seed_deterministic() -> None:
    """Identical seed yields byte-identical View D scores across repeated calls."""
    exp14, _, ch_all, _, _, _ = ch_kernel.load_ch_split()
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
    res1 = ch_kernel.score_projected_affix_feats(raw_all, exp14, syl_to_key, models, n_perm=200, seed=12345)
    res2 = ch_kernel.score_projected_affix_feats(raw_all, exp14, syl_to_key, models, n_perm=200, seed=12345)
    assert json.dumps(res1, sort_keys=True) == json.dumps(res2, sort_keys=True)
    assert res1["winner_joint_cv"] == "semitic"
    assert res1["mapped_pre_affix_tokens"] == "3/10"
    assert res1["mapped_suf_affix_tokens"] == "7/19"
