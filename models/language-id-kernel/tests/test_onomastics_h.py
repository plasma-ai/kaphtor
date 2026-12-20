"""Unit tests for Kernel H (Structurally-Gated Roster Onomastics)."""
from __future__ import annotations

import c_render as r
import lid
import onomastics_h as oh


def test_structural_roster_extraction_returns_57_unique_names():
    names = oh.extract_structural_roster_names()
    assert len(names) == 57
    assert len(set(names)) == 57
    assert all(len(w) >= 3 for w in names)


def test_shipped_levant_and_kassite_onomastica_load_cleanly():
    tables, signs = r.load_tables(), lid.sign_keys()
    levant = oh.load_oracc_levant_names(tables, signs, max_n=200)
    kassite = oh.load_kassite_names(tables, signs, max_n=200)
    assert len(levant) == 200
    assert len(kassite) == 200
    assert all(len(w) >= 3 and lid.valid(w, signs) for w in levant)
    assert all(len(w) >= 3 and lid.valid(w, signs) for w in kassite)


def test_intra_aegean_continuity_knossos_exceeds_pylos():
    ia = oh.evaluate_intra_aegean_continuity()
    pn = ia["personal_name"]
    pl = ia["place_name"]
    assert pn["kn_only_la_hits"] > pn["py_only_la_hits"]
    assert pn["fisher_p_kn_gt_py"] < 0.01
    assert pl["kn_only_la_hits"] > pl["py_only_la_hits"]
    assert pl["fisher_p_kn_gt_py"] < 0.01


def test_names_only_calibrates_disjoint_pylos_greek_pns():
    tables, signs = r.load_tables(), lid.sign_keys()
    res = oh.evaluate_names_only(tables, signs, mode="omission", n_perm=50, seed=20261218, n_draws=2)
    cal = res["calibration_pylos_greek_pn"]
    assert cal["n_target"] >= 100
    assert cal["winner"] == "mycenaean_greek_pn"
    assert cal["margin_obs"] > 0.5
    assert cal["permutations"]["full12"]["p_perm"] <= 0.05
    assert cal["permutations"]["common8"]["p_perm"] <= 0.05
