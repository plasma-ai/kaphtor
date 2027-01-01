"""Unit tests for multiple_testing.py: the BH and BY step-up, and that its page and p-values agree."""
from __future__ import annotations

import re
from pathlib import Path

import pytest

import multiple_testing as mt

HERE = Path(mt.__file__).resolve().parent


def test_q_values_match_a_worked_example():
    # m = 4: BH is p * 4 / rank, taken down from the largest p so that q never falls as p rises
    p = [0.04, 0.01, 0.03, 0.02]
    assert mt.q_values(p) == pytest.approx([0.04, 0.04, 0.04, 0.04])
    assert mt.q_values([0.001, 0.5, 0.02]) == pytest.approx([0.003, 0.5, 0.03])
    # BY multiplies by 1 + 1/2 + 1/3
    assert mt.q_values([0.001, 0.5, 0.02], dependent=True) == pytest.approx([0.0055, 0.5 * 11 / 6, 0.055])
    assert max(mt.q_values([0.9, 0.95], dependent=True)) == 1.0


def test_every_rival_scoring_test_is_counted_once():
    tests = mt.across_tests()
    assert list(tests) == list("ABCDEFHIJKM")
    assert all(0 < p <= 1 for p, _ in tests.values())


def test_a_test_with_two_nulls_enters_with_the_larger_p():
    akkadian = mt._load(mt.J_HARDENED_LEDGER)["linear_a_vessel_clean_8"]["languages"]["akkadian"]
    grid, concept = akkadian["p_perm_common8"], akkadian["p_concept"]
    assert grid < concept
    assert mt.across_tests()["J"][0] == concept
    transfer = mt._load(mt.M_LEDGER)["m3_transfer"]["linear_a_transfer"]["akkadian_to_semitic_clean7_ultra29"]
    nulls = [transfer["p_left"], transfer["p_right"], transfer["p_dom"], transfer["train_concept_shuffle"]["p_train"]]
    assert all(mt.across_tests()["M"][0] >= p for p in nulls)


def test_within_j_counts_every_tier_and_language_by_the_larger_p():
    for ledger, tiers, languages in ((mt.J_HARDENED_LEDGER, 3, 4), (mt.J_SIX_FAMILY_LEDGER, 5, 7)):
        data = mt._load(ledger)
        block = data["runs"]["uncapped"] if "runs" in data else data
        family = mt.within_j(ledger)
        assert len(family) == tiers * languages
        for name, p in family.items():
            tier, language = name.rsplit(" ", 1)
            row = block[f"linear_a_{tier}"]["languages"][language]
            assert p >= row["p_perm_common8"] and p >= row["p_concept"], name


def test_page_prints_the_computed_q_values():
    page = (HERE / "multiple-testing.md").read_text(encoding="utf-8")
    for row in mt.table()["across_tests"]["rows"]:
        line = next(x for x in page.splitlines() if re.match(rf"\| \*{{0,2}}{row['name']}\b", x))
        for value in (f"{row['p']:.5f}", f"{row['q_bh']:.4f}", f"{row['q_by']:.4f}"):
            assert value in line, (row["name"], value)
