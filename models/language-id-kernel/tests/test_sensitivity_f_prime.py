"""Unit tests for exploratory Tests F' & F'' ligature sensitivity suite (sensitivity_f_prime.py).

Attribution: di Mino
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import pytest

KERNEL_DIR = Path(__file__).resolve().parent.parent
if str(KERNEL_DIR) not in sys.path:
    sys.path.insert(0, str(KERNEL_DIR))
if str(KERNEL_DIR / "render") not in sys.path:
    sys.path.insert(0, str(KERNEL_DIR / "render"))

import acrophony_f as af          # noqa: E402
import c_align as ca              # noqa: E402
import c_render as cr             # noqa: E402
import sensitivity_f_prime as sf  # noqa: E402

pytestmark = pytest.mark.unit

FROZEN_ACROPHONY_F_SHA = "c01ff2ed5a025b3577ec8cd3722e328c5b8daeb40bfb9c9c600c16154855c4b8"
FROZEN_SIGNATURE_SHA = "19ced99c5e05a0a93ec943b50d92dc501433b17f3d36dbe27021c730c53ee5c6"


def test_frozen_baselines_and_ledger_sha256_intact() -> None:
    assert sf._sha256(sf.ACROPHONY_F_PATH) == FROZEN_ACROPHONY_F_SHA
    assert sf._sha256(sf.SIGNATURE) == FROZEN_SIGNATURE_SHA
    assert len(af.LINEAR_A_LIGATURES) == 10
    assert len(af.LINEAR_B_LIGATURES) == 6
    ledger = json.loads(sf.DEFAULT_LEDGER.read_text(encoding="utf-8"))
    meta = ledger["_meta"]
    assert meta["frozen_baselines_unchanged"] is True
    assert meta["acrophony_f_sha256"] == FROZEN_ACROPHONY_F_SHA
    assert meta["signature_sha256"] == FROZEN_SIGNATURE_SHA
    assert meta["synsets_sha256"] == sf._sha256(sf.SYNSETS_PATH)


def test_steelman_synsets_equal_capacity_and_live_c_render_parity() -> None:
    synsets = json.loads(sf.SYNSETS_PATH.read_text(encoding="utf-8"))
    tables = cr.load_tables()
    expected_k = {
        "OIL": 10, "GRAIN": 10, "WINE": 6, "TEXTILE": 8, "HIDE": 6,
        "LIVESTOCK": 8, "VESSEL": 8, "PERSONNEL": 8, "OLIVE": 6, "WOOL": 6,
    }
    assert {d: info["capacity_k"] for d, info in synsets["domains"].items()} == expected_k
    built = sf.build_steelman_tables(synsets, tables)
    total = sum(len(built[d][l]) for d in expected_k for l in sf.LANGS_5)
    assert total == 380
    # Zero duplicate headwords per (domain, language)
    for d in expected_k:
        for l in sf.LANGS_5:
            hws = [e["headword"] for e in built[d][l]]
            assert len(hws) == len(set(hws)) == expected_k[d]


def test_epigraphic_hygiene_dedup_and_zero_lb_invariants() -> None:
    sign_table = ca.load_signs()
    all_items = (
        sf.TIER_0_BASE_10
        + sf.TIER_1_CORE4_STRICT
        + sf.TIER_2_CORE4_COMPOUND_NEW
        + sf.TIER_3_NEW_DOMAINS_DEDUP_10
        + [sf.MARU_ITEM]
    )
    for adjs, _, _ in all_items:
        ks = sf.parse_item_keys(adjs, sign_table)
        assert len(ks) == len(adjs)
    # Single deduplicated (A, VESSEL) and (SA, HIDE) entries in Tier 3
    t3_pairs = [(tuple(a), d) for a, d, _ in sf.TIER_3_NEW_DOMAINS_DEDUP_10]
    assert t3_pairs.count((("A",), "VESSEL")) == 1
    assert t3_pairs.count((("SA",), "HIDE")) == 1
    assert sf.MARU_ITEM not in sf.TIER_3_NEW_DOMAINS_DEDUP_10
    # Exact 18 verified Linear B calibration items (16 rock-solid + 2 probable)
    synsets = json.loads(sf.SYNSETS_PATH.read_text(encoding="utf-8"))
    lb_items = synsets["linear_b_calibration_gate"]["items"]
    assert len(lb_items) == 18
    assert sum(1 for x in lb_items if x.get("certainty") == "rock_solid") == 16
    assert not any(x["ligature"] in {"VAS+PO", "OLIV+A", "OLIV+TI"} for x in lb_items)


def test_f_base_10_bit_for_bit_parity_with_frozen_acrophony_f() -> None:
    tables = cr.load_tables()
    sign_table = ca.load_signs()
    orig = af.run_battery(af.LINEAR_A_LIGATURES, tables, sign_table, n_perm=200, seed=20261122, beta=6.0)
    f_prime = sf.run_frozen_f_prime(tables, sign_table, n_perm=200, seed=20261122, beta=6.0)["F_BASE_10"]
    for lang in sf.LANGS_4:
        assert f_prime["languages"][lang]["ll"] == orig["languages"][lang]["ll"]
        assert f_prime["languages"][lang]["z_perm"] == orig["languages"][lang]["z_perm"]
        assert f_prime["languages"][lang]["p_perm"] == orig["languages"][lang]["p_perm"]
    assert f_prime["languages"]["semitic"]["ll"] == -20.3668
    assert f_prime["delta_ll"] == 28.1663


def test_linear_b_calibration_gates_pass_greek() -> None:
    res = sf.run_all(n_perm=200, n_perm_ablation=100, seed=20261122, beta=6.0)
    gates = res["part2_calibration_gates"]
    for gname, min_dll in [("LB_CAL_BASE_6", 8.0), ("LB_CAL_ROCK_SOLID_16", 20.0), ("LB_CAL_VERIFIED_18", 20.0)]:
        g = gates[gname]
        assert g["winner"] == "greek"
        assert g["delta_ll"] > min_dll
        assert g["languages"]["greek"]["p_perm_13"] <= 0.01
        assert g["languages"]["greek"]["p_perm_59"] <= 0.01
        assert g["languages"]["greek"]["p_domain"] <= 0.03


def test_ladder_invariants_zero_lb_lift_and_no_frac_rival_peak() -> None:
    res = sf.run_all(n_perm=200, n_perm_ablation=100, seed=20261122, beta=6.0)
    fp = res["part1_frozen_f_prime"]
    for tname in ("F_BASE_10", "F_CORE4_ULTRA_18", "F_CORE4_ZERO_LB_20", "F_CORE4_ALL_24", "F_CORE4_COMPOUNDS_26"):
        assert fp[tname]["winner"] == "semitic"
        assert fp[tname]["languages"]["semitic"]["p_perm"] <= 0.01

    f2 = res["part2_f_double_prime_ladder"]
    # Zero-LB strictly outperforms including LB overlaps
    assert f2["F2_ALL_ZERO_LB_31"]["delta_ll"] > f2["F2_FULL_36"]["delta_ll"]
    assert f2["F2_ALL_ULTRA_29"]["winner"] == "semitic"
    assert f2["F2_ALL_ULTRA_29"]["languages"]["semitic"]["p_perm_13"] <= 0.02
    assert f2["F2_ALL_ULTRA_29"]["languages"]["semitic"]["p_perm_59"] <= 0.01
    # Cleanest No-Fraction-Rival tier exceeds F2_BASE_10 in both delta_ll and domain specificity
    assert f2["F2_ALL_NO_FRAC_RIVAL_27"]["winner"] == "semitic"
    assert f2["F2_ALL_NO_FRAC_RIVAL_27"]["delta_ll"] > f2["F2_BASE_10"]["delta_ll"]
    assert f2["F2_ALL_NO_FRAC_RIVAL_27"]["languages"]["semitic"]["p_domain"] <= 0.01


def test_lodo_and_consonant_only_controls() -> None:
    res = sf.run_all(n_perm=100, n_perm_ablation=100, seed=20261122, beta=6.0)
    lodo = res["part3a_lodo_ultra29"]
    assert len(lodo) == 8
    sem_wins = [d for d, r in lodo.items() if r["winner"] == "semitic"]
    assert len(sem_wins) == 7
    assert "OIL" not in sem_wins  # Honest boundary: dropping OIL flips to Hurrian

    cons = res["part3c_consonant_only_control"]
    assert cons["LB_CAL_VERIFIED_18"]["winner"] == "greek"
    assert cons["F2_BASE_10"]["winner"] == "semitic"
    assert cons["F2_ALL_ULTRA_29"]["winner"] == "semitic"


def test_fitted_share_at_zero_at_one_and_in_between() -> None:
    assert sf.fit_mixture([-1.0, -2.0]) == (0.0, 0.0)
    assert sf.fit_mixture([1.0, 2.0]) == (3.0, 1.0)
    # Ratios 2 and 1/2: log(1 + p) + log(1 - p/2) peaks at p = 1/2, where it is log(9/8).
    gain, share = sf.fit_mixture([math.log(2.0), math.log(0.5)])
    assert share == pytest.approx(0.5, abs=1e-12)
    assert gain == pytest.approx(math.log(9 / 8), abs=1e-12)
    # The fit is never below uniform, never below the unmixed model, and no share on a fine grid beats it.
    ratios = [2.1, -3.0, 0.4, -0.7, 1.3]
    gain, share = sf.fit_mixture(ratios)
    assert 0 < share < 1
    assert gain > max(0.0, math.fsum(ratios))
    grid = [math.fsum(math.log1p(p / 1000 * math.expm1(x)) for x in ratios) for p in range(1001)]
    assert max(grid) <= gain + 1e-12
    for bad in ([], [math.nan], [math.inf]):
        with pytest.raises(ValueError, match="finite"):
            sf.fit_mixture(bad)


def test_deterministic_reproducibility_cli_and_signature_guard(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    r1 = sf.run_all(n_perm=40, n_perm_ablation=40, seed=20261122, beta=6.0)
    r2 = sf.run_all(n_perm=40, n_perm_ablation=40, seed=20261122, beta=6.0)
    assert json.dumps(r1, sort_keys=True) == json.dumps(r2, sort_keys=True)

    ledger_tmp = tmp_path / "ledger.json"
    assert sf.main(["--n-perm", "40", "--n-perm-ablation", "40", "--write-ledger", str(ledger_tmp)]) == 0
    assert sf.main(["--n-perm", "40", "--n-perm-ablation", "40", "--check", str(ledger_tmp)]) == 0

    monkeypatch.setattr(sf, "SIGNATURE", tmp_path / "MISSING_SIGNATURE.txt")
    assert sf.main(["--json"]) == 2

def test_wine_signs_are_distinct_and_preserve_the_transcription():
    items, sources = sf.adjacent_wine()
    assert items == [(["ME"], "WINE", "ME-VIN"), (["SU"], "WINE", "VIN-SU")]
    assert [(r["record"], r["sigla_code"]) for r in sources] == [("ZA15a", "A507"), ("ZA5a", "A593")]
    assert not any(x in sf.TIER_0_BASE_10 + sf.TIER_1_CORE4_STRICT for x in items)
    rows = json.loads(sf.WINE_CORPUS.read_text())
    rows["ZA5a"]["transliteratedWords"][2] = "VIN+SU"
    with pytest.raises(ValueError, match="ZA5a"):
        sf.adjacent_wine(corpus=rows)


def test_wine_comparison_refits_after_omission():
    signs = ca.load_signs()
    tables = sf.build_steelman_tables(json.loads(sf.SYNSETS_PATH.read_text()), cr.load_tables())
    keys = sorted({k for k in signs.values() if isinstance(k, tuple)})
    lp, _, lp2 = sf.precompute_logp_tables(tables, keys)
    items, _ = sf.adjacent_wine()
    baseline = sf.TIER_0_BASE_10
    old = sf.mixture_slice(baseline, signs, lp, lp2, 6.0)
    combined = sf.mixture_slice(baseline + items, signs, lp, lp2, 6.0)
    assert combined["drop"]["WINE"] == old["drop"]["WINE"]
    assert combined["drop"]["OIL"]["n"] == old["drop"]["OIL"]["n"] + 2
    assert set(combined["all"]["scores"]) == set(sf.LANGS_5)
    with pytest.raises(ValueError, match="Repeated"):
        sf.mixture_slice(baseline + items + items[:1], signs, lp, lp2, 6.0)
