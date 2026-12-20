"""Unit tests for Kernel J (Zero-Curation Automated Dictionary Audit)."""
from __future__ import annotations

import auto_anchors_j as aj
import c_align as a
import c_render as r
import lid


def test_vocalize_egyptian_maps_consonantal_roots():
    segs = aj._vocalize_egyptian("kftiw")
    assert segs is not None
    assert "k" in segs and "f" in segs and "t" in segs and "i" in segs and "u" in segs
    assert aj._vocalize_egyptian("a") is None


def test_gloss_specificity_prefers_earlier_and_shorter_gloss():
    pat = aj.CONCEPT_PATTERNS["TOTAL"]
    direct = aj._gloss_specificity("total, sum", pat)
    buried = aj._gloss_specificity("a long ceremonial phrase referring to the total amount", pat)
    assert direct < buried


def test_run_battery_identifies_matching_language_on_synthetic_synsets():
    sign_table = a.load_signs()
    # Synthetic minimal synsets (independent of external JSONL files)
    synsets = {
        "TOTAL": {
            "semitic": [tuple(a.keys("KU-RO", sign_table))],
            "greek": [tuple(a.keys("TO-SO", sign_table))],
            "anatolian": [tuple(a.keys("PA-TA", sign_table))],
            "hurrian": [tuple(a.keys("SU-NE", sign_table))],
            "egyptian": [tuple(a.keys("NE-PA", sign_table))],
        },
        "DEFICIT": {
            "semitic": [tuple(a.keys("KI-RO", sign_table))],
            "greek": [tuple(a.keys("O-PE-RO", sign_table))],
            "anatolian": [tuple(a.keys("MA-KU", sign_table))],
            "hurrian": [tuple(a.keys("TA-RI", sign_table))],
            "egyptian": [tuple(a.keys("SA-PA", sign_table))],
        },
    }
    lb = aj.run_battery([("TO-SO", "TOTAL"), ("O-PE-RO", "DEFICIT")], synsets, sign_table, n_perm=200, seed=42)
    assert lb["winner"] == "greek"
    assert lb["languages"]["greek"]["p_perm"] <= 0.05

    la = aj.run_battery([("KU-RO", "TOTAL"), ("KI-RO", "DEFICIT")], synsets, sign_table, n_perm=200, seed=42)
    assert la["winner"] == "semitic"
    assert la["languages"]["semitic"]["p_perm"] <= 0.05
    assert la["languages"]["semitic"]["p_concept"] is None  # 2! = 2 < 12


def test_exact_concept_shuffle_enumerates_distinct_labelings():
    sign_table = a.load_signs()
    synsets = {
        "TOTAL": {"semitic": [tuple(a.keys("KU-RO", sign_table))]},
        "DEFICIT": {"semitic": [tuple(a.keys("KI-RO", sign_table))]},
        "BOWL": {"semitic": [tuple(a.keys("A-KA-NU", sign_table))]},
        "JAR": {"semitic": [tuple(a.keys("KA-DI", sign_table))]},
    }
    parsed = [
        (tuple(a.keys("KU-RO", sign_table)), "TOTAL"),
        (tuple(a.keys("KI-RO", sign_table)), "DEFICIT"),
        (tuple(a.keys("A-KA-NU", sign_table)), "BOWL"),
        (tuple(a.keys("KA-DI", sign_table)), "JAR"),
    ]
    res = aj.exact_concept_shuffle(parsed, synsets, "semitic")
    assert res["n_concept_perms"] == 24  # 4!
    assert res["p_concept"] == round(1 / 24, 5)
    assert res["z_concept"] > 2.0


def test_dedup_and_expanded_prelinguistic_tiers_are_well_formed():
    sign_table = a.load_signs()
    assert len(aj.LA_DEDUP_7) == 7
    assert all(w != "PO-TO-KU-RO" for w, _ in aj.LA_DEDUP_7)
    assert len(aj.LA_DEDUP_9) == 9
    assert any(w == "DA-RO-PA" for w, _ in aj.LA_DEDUP_9)
    assert len(aj.LA_DEDUP_12) == 12
    assert len(aj.LA_DEDUP_11) == 11
    assert len(aj.LA_DEDUP_14) == 14
    assert len(aj.LA_DROPK_5) == 5
    assert len(aj.LB_ANCHORS_EXT9) == 9
    for tier in (aj.LA_DEDUP_7, aj.LA_DEDUP_9, aj.LA_DEDUP_12, aj.LA_DEDUP_11, aj.LA_DEDUP_14, aj.LA_DROPK_5, aj.LB_ANCHORS_EXT9):
        for w, concept in tier:
            assert concept in aj.CONCEPT_PATTERNS
            ks = a.keys(aj._normalize_doublet(w), sign_table)
            assert len(ks) >= 2
            assert all(isinstance(k, tuple) and len(k) == 2 for k in ks)
    # LA_DEDUP_9 must be 100% strict signs-a5-proposed.json without doublet folding
    for w, _ in aj.LA_DEDUP_9:
        ks = a.keys(w, sign_table)
        assert all(isinstance(k, tuple) and len(k) == 2 for k in ks)
    # LA_DROPK_5 must contain zero K-series signs
    for w, _ in aj.LA_DROPK_5:
        assert all(k[0] != "K" for k in a.keys(w, sign_table))


def test_word_to_cv_keys_strips_phonemic_slashes():
    tables, signs = r.load_tables(), lid.sign_keys()
    assert aj._word_to_cv_keys({"vocalization": "/kalil/", "normalized": "klyl"}, "semitic", tables, signs) is not None
    assert aj._word_to_cv_keys({"vocalization": "/kullu/", "normalized": "kl"}, "semitic", tables, signs) is not None


def test_expanded_dedup_tiers_pass_live_on_shipped_dictionaries():
    tables, signs = r.load_tables(), lid.sign_keys()
    sign_table = a.load_signs()
    synsets, _ = aj.extract_auto_synsets(tables, signs, max_per_concept=40)

    lb9 = aj.run_battery(aj.LB_ANCHORS_EXT9, synsets, sign_table, n_perm=500, seed=42)
    assert lb9["winner"] == "greek"
    assert lb9["languages"]["greek"]["p_perm"] <= 0.01
    assert lb9["languages"]["greek"]["p_concept"] <= 0.01
    assert lb9["languages"]["semitic"]["p_concept"] > 0.05

    la9 = aj.run_battery(aj.LA_DEDUP_9, synsets, sign_table, n_perm=500, seed=42)
    assert la9["winner"] == "semitic"
    assert la9["languages"]["semitic"]["p_perm"] <= 0.01
    assert la9["languages"]["semitic"]["p_concept"] <= 0.02
    assert la9["languages"]["greek"]["p_concept"] > 0.25
    assert la9["languages"]["sumerian"]["p_concept"] > 0.25

    la12 = aj.run_battery(aj.LA_DEDUP_12, synsets, sign_table, n_perm=500, seed=42)
    assert la12["winner"] == "semitic"
    assert la12["languages"]["semitic"]["p_perm"] <= 0.01
    assert la12["languages"]["semitic"]["p_concept"] <= 0.01

    dropk = aj.run_battery(aj.LA_DROPK_5, synsets, sign_table, n_perm=5000, seed=20261125)
    assert dropk["winner"] == "semitic"
    assert dropk["languages"]["semitic"]["p_perm"] <= 0.05


def test_deficit_and_vessel_regexes_exclude_known_false_positives():
    # DEFICIT must never match antonyms ('complete, perfect', 'end, completeness')
    dpat = aj.CONCEPT_PATTERNS["DEFICIT"]
    assert not dpat.search("complete, perfect")
    assert not dpat.search("end, completeness")
    assert not dpat.search("finished")
    assert dpat.search("shortfall, deficit")
    assert dpat.search("debt, owed")

    # Merged VESSEL excludes nautical 'vessel, ship' while keeping bowls, cups, jars, pots
    vpat = aj.HARDENED_CONCEPT_PATTERNS["VESSEL"]
    assert not vpat.search("vessel, ship")
    assert vpat.search("bowl, basin")
    assert vpat.search("jar, pot, amphora")


def test_hardened_unpooled_vessel_clean_tiers_and_common8_null():
    tables, signs = r.load_tables(), lid.sign_keys()
    sign_table = a.load_signs()
    # Hardened tiers must exclude KA-PA and use merged VESSEL
    assert all(w != "KA-PA" for w, _ in aj.LA_VESSEL_CLEAN_8)
    assert all(w not in ("KA-PA", "KA-DI") for w, _ in aj.LA_VESSEL_CLEAN_7)
    assert len(aj.LA_VESSEL_CLEAN_8) == 8
    assert len(aj.LA_VESSEL_CLEAN_7) == 7
    assert len(aj.LA_VESSEL_CLEAN_10) == 10

    syn_unp, _ = aj.extract_auto_synsets(
        tables, signs, max_per_concept=40, patterns=aj.HARDENED_CONCEPT_PATTERNS, unpooled_semitic=True
    )
    assert "akkadian" in syn_unp["TOTAL"] and "hebrew" in syn_unp["TOTAL"]

    lb = aj.run_battery(aj.LB_VESSEL_EXT9, syn_unp, sign_table, n_perm=500, seed=20261125)
    assert lb["winner"] == "greek"
    assert lb["languages"]["greek"]["p_perm_common8"] <= 0.01
    assert lb["languages"]["greek"]["p_concept"] <= 0.01
    assert lb["languages"]["akkadian"]["p_concept"] > 0.10

    la7 = aj.run_battery(aj.LA_VESSEL_CLEAN_7, syn_unp, sign_table, n_perm=500, seed=20261125)
    assert la7["winner"] == "akkadian"
    assert la7["languages"]["akkadian"]["p_perm_common8"] <= 0.02
    assert la7["languages"]["akkadian"]["p_concept"] <= 0.05
    assert la7["languages"]["greek"]["p_perm_common8"] > 0.05
    assert la7["languages"]["greek"]["p_concept"] > 0.50
    assert la7["languages"]["sumerian"]["p_perm_common8"] > 0.05
    assert la7["languages"]["sumerian"]["p_concept"] > 0.25
    assert "ba_sem_admin" not in syn_unp["TOTAL"]


def test_bronze_age_semitic_chronological_sensitivity_arm():
    tables, signs = r.load_tables(), lid.sign_keys()
    sign_table = a.load_signs()

    syn_ba_h, _ = aj.extract_auto_synsets(
        tables,
        signs,
        max_per_concept=40,
        patterns=aj.HARDENED_CONCEPT_PATTERNS,
        unpooled_semitic=True,
        include_ba_semitic=True,
    )
    assert "ba_sem_admin" in syn_ba_h["TOTAL"]

    lb = aj.run_battery(aj.LB_VESSEL_EXT9, syn_ba_h, sign_table, n_perm=2000, seed=20261125)
    assert lb["winner"] == "greek"
    assert lb["languages"]["greek"]["p_perm_common8"] <= 0.01
    assert lb["languages"]["ba_sem_admin"]["p_perm_common8"] > 0.05

    la7 = aj.run_battery(aj.LA_VESSEL_CLEAN_7, syn_ba_h, sign_table, n_perm=500, seed=20261125)
    assert la7["winner"] == "ba_sem_admin"
    assert la7["languages"]["ba_sem_admin"]["ll"] > la7["languages"]["akkadian"]["ll"]
    assert la7["languages"]["ba_sem_admin"]["p_perm_common8"] <= 0.01

    syn_ba_u, _ = aj.extract_auto_synsets(
        tables,
        signs,
        max_per_concept=40,
        patterns=aj.CONCEPT_PATTERNS,
        unpooled_semitic=True,
        include_ba_semitic=True,
    )
    la9 = aj.run_battery(aj.LA_DEDUP_9, syn_ba_u, sign_table, n_perm=500, seed=20261125)
    assert la9["winner"] == "ba_sem_admin"
    assert la9["languages"]["ba_sem_admin"]["p_perm_common8"] <= 0.01
    assert la9["languages"]["ba_sem_admin"]["p_concept"] <= 0.05


def test_ba_semitic_builder_filters_periods_licences_and_orthography():
    import build_shipped_inputs as bsi

    assert bsi._is_ba_doc("tcma/assur", "Middle Assyrian")
    assert bsi._is_ba_doc("rimanum", None)
    assert not bsi._is_ba_doc("tcma/nineveh", "Neo-Assyrian")
    assert not bsi._is_ba_doc("kish", "Neo-Babylonian")
    assert not bsi._is_ba_doc("tcma/nineveh", None)

    assert bsi._is_open_oracc_license("This data is released under the CC0 license")
    assert bsi._is_open_oracc_license("CC BY-SA 3.0")
    assert not bsi._is_open_oracc_license("CC BY-NC-SA 4.0")
    assert not bsi._is_open_oracc_license("")

    assert bsi._is_sumerogram_cf("TUG₂.GUZ.ZA")
    assert bsi._is_sumerogram_cf("ga-il₂")
    assert not bsi._is_sumerogram_cf("agannu")

    assert bsi._clean_akk_cf("saḫḫa(r)ru") == "saḫḫarru"
    assert bsi._clean_akk_cf("tigi(l)lû/u") == "tigillû"
    assert bsi._clean_akk_cf("še’u") == "šeʾu"
    assert bsi._clean_akk_cf("huraṣu") == "ḫuraṣu"


def test_exact_concept_meet_in_the_middle_matches_brute_force():
    import itertools

    concepts = ["TOTAL", "DEFICIT", "VESSEL", "VESSEL", "VESSEL", "WHEAT"]
    mat = [
        [2.0, -1.0, -2.0, -2.0, -2.0, -1.5],
        [-1.0, 1.5, -1.5, -1.5, -1.5, -1.0],
        [-2.0, -1.5, 1.0, 1.0, 1.0, -1.0],
        [-2.5, -1.0, 0.5, 0.5, 0.5, -0.5],
        [-1.5, -2.0, 0.8, 0.8, 0.8, -1.2],
        [-1.0, -1.2, -1.8, -1.8, -1.8, 1.8],
    ]
    res = aj._exact_concept_meet_in_the_middle(mat, concepts)
    distinct = sorted(set(itertools.permutations(concepts)))
    c_to_col = {c: concepts.index(c) for c in set(concepts)}
    obs = sum(mat[i][i] for i in range(len(concepts)))
    vals = [sum(mat[i][c_to_col[p[i]]] for i in range(len(concepts))) for p in distinct]
    ge = sum(1 for v in vals if v >= obs - 1e-10)
    assert res["n_concept_perms"] == len(distinct) == 120
    assert res["concept_tail"] == ge == 1
    assert res["p_concept"] == round(ge / len(distinct), 6)


def test_six_family_exact_null_calibration_and_linear_a():
    import subprocess
    import sys

    tables, signs = r.load_tables(), lid.sign_keys()
    sign_table = a.load_signs()
    preloaded = aj._iter_six_family_rows(tables, signs)
    assert set(preloaded) == {
        "ba_sem_admin",
        "akkadian",
        "greek",
        "anatolian",
        "hurrian",
        "sumerian",
        "egyptian_abjad",
    }

    syn_h, _ = aj.extract_six_family_synsets(
        tables, signs, max_per_concept=None, patterns=aj.HARDENED_CONCEPT_PATTERNS, preloaded_rows=preloaded
    )
    lb = aj.run_six_family_battery(aj.LB_VESSEL_EXT9, syn_h, sign_table)
    assert lb["winner"] == "greek"
    assert lb["languages"]["greek"]["exact_c8_tail"] == 1
    assert lb["languages"]["greek"]["exact_c8_n"] == 40320
    assert lb["languages"]["greek"]["concept_tail"] == 2
    assert lb["languages"]["greek"]["n_concept_perms"] == 181440
    assert lb["languages"]["greek"]["literal_matches"] == 3
    assert set(lb["languages"]["greek"]["literal_words"]) == {"TO-SO", "O-PE-RO", "SI-TO"}
    # All five rival families must fail the dual-null Linear B gate
    for rival in ("ba_sem_admin", "akkadian", "anatolian", "hurrian", "sumerian", "egyptian_abjad"):
        d = lb["languages"][rival]
        assert (d["p_perm_common8"] or 1.0) > 0.05 or (d["p_concept"] or 1.0) > 0.05, rival
    assert lb["languages"]["egyptian_abjad"]["separate_scale"] is True

    la7 = aj.run_six_family_battery(aj.LA_VESSEL_CLEAN_7, syn_h, sign_table)
    assert la7["winner"] == "ba_sem_admin"
    assert la7["languages"]["ba_sem_admin"]["exact_c8_tail"] == 11
    assert la7["languages"]["akkadian"]["p_perm_common8"] < 0.01
    assert la7["languages"]["akkadian"]["p_concept"] < 0.05
    for non_sem in ("greek", "anatolian", "hurrian", "sumerian", "egyptian_abjad"):
        assert la7["languages"][non_sem]["p_concept"] > 0.50, non_sem

    syn_l, _ = aj.extract_six_family_synsets(
        tables, signs, max_per_concept=None, patterns=aj.CONCEPT_PATTERNS, preloaded_rows=preloaded
    )
    la9 = aj.run_six_family_battery(aj.LA_DEDUP_9, syn_l, sign_table)
    assert la9["winner"] == "ba_sem_admin"
    assert la9["languages"]["ba_sem_admin"]["exact_c8_tail"] == 5
    assert la9["languages"]["ba_sem_admin"]["p_concept"] < 0.02
    assert la9["languages"]["akkadian"]["p_perm_common8"] < 0.01
    assert la9["languages"]["akkadian"]["p_concept"] < 0.01
    for non_sem in ("greek", "anatolian", "hurrian", "sumerian", "egyptian_abjad"):
        assert la9["languages"][non_sem]["p_concept"] > 0.50, non_sem

    bad = subprocess.run(
        [sys.executable, str(aj.HERE / "auto_anchors_j.py"), "--six-family", "--ligatures"],
        capture_output=True,
        text=True,
    )
    assert bad.returncode != 0


def test_optional_huehnergard_override_parses_vocalized_entries_without_altering_defaults(tmp_path):
    import json

    tables, signs = r.load_tables(), lid.sign_keys()
    # Unset default must not inject any external sensitivity arm
    assert "ba_sem_plus_hueh" not in aj._iter_six_family_rows(tables, signs)

    # Synthetic 3-row fixture verifying vocalization + syllabic_transcription parsing and unglossed skip
    fixture = tmp_path / "hueh_synth.jsonl"
    fixture.write_text(
        "\n".join(
            [
                json.dumps({"form": "kl", "vocalization": "/kullu/", "meaning": "all, entire"}),
                json.dumps({"form": "kd", "vocalization": "/kaddu/", "syllabic_transcription": "ka-du", "meaning": "pitcher"}),
                json.dumps({"form": "x", "vocalization": "/foo/", "meaning": ""}),
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    rows = aj._load_optional_huehnergard_rows(fixture, tables, signs)
    assert len(rows) == 3  # /kullu/, ka-du, /kaddu/
    preloaded = aj._iter_six_family_rows(tables, signs, huehnergard_path=fixture)
    assert "ba_sem_plus_hueh" in preloaded
    assert len(preloaded["ba_sem_plus_hueh"]) == len(preloaded["ba_sem_admin"]) + 3
