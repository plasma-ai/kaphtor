"""Unit tests for Kernel C (liturgy_c.py). Pure synthetic data; touches no corpora or Linear A."""
from __future__ import annotations

import collections

import liturgy_c as lc


def _w(*sylls: str) -> tuple:
    return tuple(("", s.lower()) if len(s) == 1 else (s[:-1].upper(), s[-1].lower()) for s in sylls)


def _synth_table() -> dict:
    tbl = {}
    for c in ("", "K", "P", "T", "R", "S", "M", "N", "W", "D", "J", "Q", "Z"):
        for v in ("a", "e", "i", "o", "u"):
            k = (c + v).upper() if c else v.upper()
            tbl[k] = (c, v)
    return tbl


def test_parse_strict_word_marks_opaque_signs_as_none():
    tbl = _synth_table()
    parsed = lc.parse_strict_word("A-TA-I-*301-WA-JA", tbl)
    assert len(parsed) == 6
    assert parsed[3] is None
    assert parsed[0] == ("", "a") and parsed[5] == ("J", "a")


def test_common8_series_matches_anchors_and_morphology():
    assert lc.COMMON8_SERIES == ("D", "K", "M", "N", "P", "R", "S", "T")


def test_formula_family_hygiene():
    tbl = _synth_table()
    assert len(lc.FORMULA_FAMILY_39) == 39
    assert len(set(lc.FORMULA_FAMILY_39)) == 39
    assert len(lc.FORMULA_FAMILY_EXCL_32) == 32
    for w in lc.FORMULA_FAMILY_39:
        assert not w.endswith("-OLIV") and not w.endswith("-OLE")
        parsed = lc.parse_strict_word(w, tbl)
        assert sum(k is not None for k in parsed) >= 2


def test_opaque_sign_blocks_cross_gap_gluing():
    sem_counts = collections.Counter({_w("KA", "NA"): 50, _w("SI", "RU"): 50})
    riv_counts = collections.Counter({_w("WO", "QO"): 50, _w("ZO", "DO"): 50})
    lms = {
        "semitic": lc.InflectedFamilyLM("semitic", sem_counts, k_types=2),
        "hurrian": lc.InflectedFamilyLM("hurrian", riv_counts, k_types=2),
    }
    bg_lp, default_bg = lc.build_shared_background(lms)

    # KA-*-NA must NOT delete '*' and glue KA to NA into an exact match for KA-NA
    gapped = (*_w("KA"), None, *_w("NA"))
    s_sem = lc.score_word_dp(lms["semitic"], gapped, bg_lp, default_bg)
    s_riv = lc.score_word_dp(lms["hurrian"], gapped, bg_lp, default_bg)
    assert abs(s_sem - s_riv) < 1e-12
    trace = lc.viterbi_seg_trace(lms["semitic"], gapped, bg_lp, default_bg)
    assert trace == ["KA[aff]", "*[opaque]", "NA[aff]"]


def test_semimarkov_dp_scores_multisegment_and_opaque_cleanly():
    sem_counts = collections.Counter({
        _w("KA", "NA", "SI"): 20,
        _w("SI", "RU", "TE"): 20,
        _w("PI", "NA", "MA"): 20,
        _w("SA", "RA", "ME"): 20,
        _w("TA", "NA", "RA"): 20,
        _w("DI", "KI", "TU"): 20,
    })
    riv_counts = collections.Counter({
        _w("WO", "QO", "ZO"): 20,
        _w("ZO", "DO", "WE"): 20,
        _w("QO", "WE", "DU"): 20,
        _w("DO", "ZE", "WO"): 20,
        _w("WE", "QO", "DA"): 20,
        _w("ZE", "WO", "QI"): 20,
    })
    lms = {
        "semitic": lc.InflectedFamilyLM("semitic", sem_counts, k_types=6),
        "hurrian": lc.InflectedFamilyLM("hurrian", riv_counts, k_types=6),
    }
    bg_lp, default_bg = lc.build_shared_background(lms)

    # Multi-segment compound concatenating two Semitic stems must strongly favor Semitic
    compound = _w("KA", "NA", "SI", "PI", "NA", "MA")
    s_sem = lc.score_word_dp(lms["semitic"], compound, bg_lp, default_bg)
    s_riv = lc.score_word_dp(lms["hurrian"], compound, bg_lp, default_bg)
    assert s_sem > s_riv + 2.0

    # Opaque sign inserted between segments still favors Semitic cleanly
    with_opaque = (*_w("KA", "NA", "SI"), None, *_w("SI", "RU", "TE"))
    assert lc.score_word_dp(lms["semitic"], with_opaque, bg_lp, default_bg) > lc.score_word_dp(lms["hurrian"], with_opaque, bg_lp, default_bg)


def test_eval_slice_detects_matching_family_with_pmax_and_l1wo():
    tbl = _synth_table()
    sem_counts = collections.Counter({
        _w("PI", "NA", "MA"): 25,
        _w("SI", "RU", "TE"): 25,
        _w("KA", "NA", "SI"): 25,
        _w("SA", "RA", "ME"): 25,
        _w("DI", "KI", "TU"): 25,
        _w("TA", "NA", "RA"): 25,
    })
    riv1_counts = collections.Counter({
        _w("WO", "QO", "ZO"): 25,
        _w("ZO", "DO", "WE"): 25,
        _w("QO", "WE", "DU"): 25,
        _w("DO", "ZE", "WO"): 25,
        _w("WE", "QO", "DA"): 25,
        _w("ZE", "WO", "QI"): 25,
    })
    riv2_counts = collections.Counter({
        _w("MO", "NO", "PE"): 25,
        _w("PE", "TO", "RO"): 25,
        _w("NO", "RO", "KE"): 25,
        _w("TO", "KE", "MO"): 25,
        _w("RO", "MO", "PE"): 25,
        _w("KE", "PE", "NO"): 25,
    })
    lms = {
        "semitic": lc.InflectedFamilyLM("semitic", sem_counts, k_types=6),
        "hurrian": lc.InflectedFamilyLM("hurrian", riv1_counts, k_types=6),
        "anatolian": lc.InflectedFamilyLM("anatolian", riv2_counts, k_types=6),
    }
    bg_lp, default_bg = lc.build_shared_background(lms)

    prayer = ["I-PI-NA-MA", "SI-RU-TE", "U-KA-NA-SI", "JA-SA-RA-ME", "JA-DI-KI-TU", "TA-NA-RA"]
    res = lc.eval_slice("SYNTH_PRAYER", prayer, lms, bg_lp, default_bg, tbl, n_perm=100, perm_mode="full12", seed=7)
    assert res["winner"] == "semitic"
    assert res["sem_margin_bits"] > 5.0
    assert res["p_sem_margin"] <= 0.02
    assert res["p_max_margin"] <= 0.02
    assert res["p_l1wo_margin"] <= 0.02
    assert res["n_pos_words"] == 6
