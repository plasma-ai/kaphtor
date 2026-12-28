"""Unit tests for the Cretan Hieroglyphic deterministic evaluation suite (ch_kernel.py)."""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import pytest

sys.dont_write_bytecode = True

SUITE_DIR = Path(__file__).resolve().parents[1]
if str(SUITE_DIR) not in sys.path:
    sys.path.insert(0, str(SUITE_DIR))

import ch_kernel

LEDGER_PATH = SUITE_DIR / "runs" / "ch-kernel-ledger.json"
FULL_ANE_LEDGER_PATH = SUITE_DIR / "runs" / "ch-kernel-full-ane-ledger.json"


@pytest.mark.unit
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


@pytest.mark.unit
def test_parse_ch_words_never_joins_across_a_lost_or_foreign_sign() -> None:
    """A lost sign (•) or a sign outside the CH numbering (*566) breaks the group: no word is read across it."""
    assert ch_kernel.parse_ch_words("X 085-011-•-001 32") == []
    assert ch_kernel.parse_ch_words("028-•-049 | •-062-011-056 | 042-019-•-•") == []
    assert ch_kernel.parse_ch_words("X 042-033-011-*566") == []
    assert ch_kernel.parse_ch_words("X 042-033-011 | 080-057-070") == [
        ("042", "033", "011"),
        ("080", "057", "070"),
    ]


@pytest.mark.unit
def test_signs_chic_prints_in_italics_end_the_reading() -> None:
    """A sign CHIC prints in italics, as doubtful (CHIC, p. 61), ends the reading as `?` does: its group gives no word."""
    assert ch_kernel.mark_doubtful("019-095-052", ["095"]) == "019-095?-052"
    assert ch_kernel.parse_ch_words(ch_kernel.mark_doubtful("019-095-052", ["095"])) == []
    seq = "X 060-013 X 028-029-002 X 013-•["
    assert ch_kernel.mark_doubtful(seq, ["013#2"]) == "X 060-013 X 028-029-002 X 013?-•["
    assert ch_kernel.parse_ch_words(ch_kernel.mark_doubtful(seq, ["013#1"])) == [("028", "029", "002")]
    assert ch_kernel.parse_ch_words(ch_kernel.mark_doubtful(seq, [])) == [("060", "013"), ("028", "029", "002")]
    # A logogram in italics leaves the syllabic word beside it whole.
    assert ch_kernel.parse_ch_words(ch_kernel.mark_doubtful("038-047 *153 20", ["*153"])) == [("038", "047")]
    # *159 and *159bis are two logograms, and a four-digit quantity is no sign.
    assert ch_kernel.mark_doubtful("*159bis 1102 *159 3", ["*159"]) == "*159bis 1102 *159? 3"
    assert ch_kernel.mark_doubtful("*159bis 1102 *159 3", ["*159bis"]) == "*159bis? 1102 *159 3"


@pytest.mark.unit
def test_mark_doubtful_refuses_a_token_it_cannot_place() -> None:
    """A sign missing from the sequence, a repeated sign without its `#n`, or a token given twice raises ValueError."""
    with pytest.raises(ValueError, match="not in"):
        ch_kernel.mark_doubtful("019-095-052", ["013"])
    with pytest.raises(ValueError, match="not in"):
        ch_kernel.mark_doubtful("013-060-013", ["013#3"])
    # Two 013 on the face: a bare 013 could be either, so the layer must say which.
    with pytest.raises(ValueError, match="#n"):
        ch_kernel.mark_doubtful("013-060-013", ["013"])
    with pytest.raises(ValueError, match="twice"):
        ch_kernel.mark_doubtful("019-095-052", ["095", "095"])
    with pytest.raises(ValueError, match="twice"):
        ch_kernel.mark_doubtful("013-060-013", ["013#1", "013#1"])


@pytest.mark.data
def test_load_ch_split_reads_the_chic_italics() -> None:
    """A word whose only witness holds a doubtful sign leaves the corpus; one with a certain witness stays."""
    _, _, ch_all, _, _, _ = ch_kernel.load_ch_split()
    # 068-046-019 stands only on CHIC_030 a, all three signs in italics.
    assert ("068", "046", "019") not in ch_all
    # 019-095-052: 095 is in italics on eight CHIC faces and upright on CHIC_203 β, the one witness read in full
    # (KN S (4/4) 001 is outside the default statistics).
    assert ("019", "095", "052") in ch_all


@pytest.mark.unit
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


@pytest.mark.data
def test_load_ch_split_counts_and_emblem_exclusion() -> None:
    """Shipped CH corpus splits into exact audited counts with emblems and Archanes/Arkalochori excluded."""
    exp14, exp24, ch_all, ch_clay, ch_chic, ch_post = ch_kernel.load_ch_split()
    # 16 vocalized CV values (005 = ṯ carries no vowel and stays out; 025 = te entered the core). 279 types since groups with a lost sign (•)
    # are no longer read as words (-11), numerals left the sign strings of PE He 001 and PE Hh 017 (+2), and
    # PE He 001 is no longer read across its two faces as 042-033-011-040 (-1); 226 since a group with a sign
    # CHIC prints in italics, as doubtful, gives no word (-53, all CHIC); 225 since PE Hh 017 a opens with a lost
    # sign, [•]-080-057-070 (Tsipopoulou & Hallager 2010, 72), and so gives no word (-1, post-CHIC, clay); 223
    # since PK_S_484, Younger's Seal 484 (2019, 334), is excluded as a second publication of CHIC_289 (-2:
    # 034-056-092 and 034-010; post-CHIC 32 to 29, its 011-056 standing also on CHIC seals); 222 since PE He 011 a
    # ends in a lost sign, 061-013-[•] (Tsipopoulou & Hallager 2010, 77), and so gives no word (-1, post-CHIC, clay).
    assert len(exp14) == 16
    assert len(exp24) == 25
    assert set(exp14).issubset(set(exp24))
    assert len(ch_all) == 222
    assert len(ch_clay) == 132
    assert len(ch_chic) == 202
    assert len(ch_post) == 28
    _, _, kept_all, kept_clay, kept_chic, kept_post = ch_kernel.load_ch_split(italics_path=None)
    assert (len(kept_all), len(kept_clay), len(kept_chic), len(kept_post)) == (275, 162, 255, 28)
    emblems = {("044", "049"), ("044", "005"), ("046", "044")}
    assert emblems.isdisjoint(set(ch_all))


@pytest.mark.data
def test_raw_ch_polarity_matches_audited_counts() -> None:
    """Zero-phonetics View A yields exact 24 transitions (11 pre, 13 suf) and deterministic tie-breaking.

    Before groups with a sign CHIC prints in italics left the corpus: 28 (10 pre, 18 suf), clay 9 at 0.5556.
    24 (10 pre) before CMS VI Add. 2 a read 049-034-056 as CMS VI.2 (695) prints it: 049 stands before 034-056.
    25 (14 suf) before PK_S_484, a second publication of CHIC_289, left the corpus: its 034-056-092 gave -092.
    """
    _, _, ch_all, ch_clay, _, _ = ch_kernel.load_ch_split()
    raw_all = ch_kernel.extract_raw_ch_affix_pairs(ch_all)
    raw_clay = ch_kernel.extract_raw_ch_affix_pairs(ch_clay)
    assert raw_all["n_transitions"] == 24
    assert raw_all["n_pre"] == 11
    assert raw_all["n_suf"] == 13
    assert raw_all["pre_rate"] == 0.4583
    assert raw_all["top_prefix_signs"][0] == ("042", 2)
    assert raw_all["top_suffix_signs"][0] == ("031", 5)
    assert raw_clay["n_transitions"] == 8
    assert raw_clay["pre_rate"] == 0.625


@pytest.mark.data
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
        assert manifest["policy"]["chic_doubtful_signs"] == "end_the_reading"
        assert ch_kernel.build_manifest(keep_doubtful=True)["policy"]["chic_doubtful_signs"] == "read_as_certain"
        assert len(manifest["inputs"]) == 12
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


@pytest.mark.data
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
    # 3/10 before CMS VI Add. 2 a read 049-034-056 (CMS VI.2, 695); 3/11 before 025 = te entered the core.
    assert res1["mapped_pre_affix_tokens"] == "4/11"
    # 7/19 before groups with a sign CHIC prints in italics left the corpus; 6/14 before PK_S_484, a second
    # publication of CHIC_289, left it, and with it the unmapped -092 of 034-056-092 beside 034-056.
    assert res1["mapped_suf_affix_tokens"] == "6/13"
