"""Exact checks for Test J's retrospective direct comparison."""

import itertools
import math

import auto_anchors_j as j
import pytest


@pytest.fixture
def direct():
    pytest.importorskip("numpy")
    import margin_j

    return margin_j


def test_partitions_match_d_for_every_length(direct):
    word = (("K", "u"), ("R", "o"))
    for n, val in enumerate(direct.log_totals(word, j.ad._alphabet(), 5, 6.0), start=1):
        assert val == pytest.approx(j.ad.log_total((word,), n, 6.0), abs=1e-10)


def test_probabilities_sum_to_one_even_with_missing_entries(direct):
    alphabet = (("K", "i"), ("K", "u"), ("R", "u"))
    forms = [alphabet[:2], alphabet[1:] * 2]
    for inventory in (forms, [], [(("Z", "u"),)]):
        for n in (2, 3):
            total = math.fsum(
                math.exp(direct.score(w, inventory, alphabet, 3, 6.0)) for w in itertools.product(alphabet, repeat=n)
            )
            assert total == pytest.approx(1.0, abs=1e-12)


def test_concepts_are_multisets_and_have_one_identity(direct):
    labels = ["b", "a", "b", "a"]
    orders = direct.assignments(labels)
    assert orders.tolist()[0] == [1, 0, 1, 0]
    assert len(orders) == len(set(map(tuple, orders))) == 6
    assert sorted(map(tuple, orders)) == sorted(set(itertools.permutations((1, 0, 1, 0))))


def test_reselects_both_best_sources_and_rivals_and_includes_ties(direct):
    import numpy as np

    data = np.array([[4.0, 3.0, 2.0, 1.0], [1.0, 6.0, 1.0, 3.0], [5.0, 2.0, 1.0, 5.0], [4.0, 2.0, 2.0, 2.0]])
    margins = direct.contrast(data, [0, 1], [2, 3])
    np.testing.assert_allclose(margins, [2, 3, 0, 2])
    assert direct.tail(margins) == {"extreme": 3, "total": 4, "p": 0.75}
    assert direct.tail(np.zeros(4))["p"] == 1


def test_shared_rows_are_removed_for_every_language(direct):
    pairs = [("A", "vessel"), ("B", "total"), ("C", "vessel")]
    cells = {"vessel": {"x": [1], "y": [3]}, "total": {"x": [2], "y": []}}
    assert direct.common_rows(pairs, cells, ("x", "y")) == [0, 2]


def test_length_conditioning_and_all_supported_counts(direct):
    labels = [c for w, c in j.LA_VESSEL_CLEAN_8]
    lengths = [len(w.split("-")) for w, c in j.LA_VESSEL_CLEAN_8]
    all_orders = direct.assignments(labels)
    assert len(all_orders) == 336
    assert int(direct.length_mask(all_orders, lengths).sum()) == 48
    shared = [i for i, c in enumerate(labels) if c != "DEFICIT"]
    orders = direct.assignments([labels[i] for i in shared])
    assert len(orders) == 42
    assert int(direct.length_mask(orders, [lengths[i] for i in shared]).sum()) == 12


def test_fixed_loan_weight_is_on_probability_scale(direct):
    import numpy as np

    p = np.array([[[0.9, 0.6, 0.1, 0.11, 0.12, 0.13]]])
    result = np.exp(direct.borrowing(np.log(p), 0.25))
    np.testing.assert_allclose(result[:, :, :6], p)
    assert result[0, 0, 6] == pytest.approx(0.3)
    assert result[0, 0, 7] == pytest.approx(0.225)


def test_failed_control_never_scores_linear_a(direct, monkeypatch):
    calls = []

    def fake(pairs, synsets, sign_table, *, linear_b):
        calls.append(linear_b)
        row = dict(margin_nats=1.0, grid=dict(extreme=1, total=100), concept=dict(extreme=2, total=12))
        return {"full_uniform": {"direct": row}}

    monkeypatch.setattr(direct, "analyze", fake)
    result = direct.evaluate_setting(None, None, True)
    assert calls == [True]
    assert not result["calibrated"] and not result["target_performed"]
    assert "linear_a" not in result


def test_joint_panel_matches_independent_brute_force(direct):
    import numpy as np

    rng = np.random.default_rng(20261123)
    labels = ["a", "b", "a", "c"]
    lengths = [2, 2, 3, 3]
    cells = rng.normal(size=(4, 3, 6))
    grid = rng.normal(size=(4, 24, 6))
    grid[:, 0] = [cells[i, ord(c) - 97] for i, c in enumerate(labels)]
    pairs = [(str(i), c) for i, c in enumerate(labels)]
    data = (grid, cells, ["a", "b", "c"], lengths)

    def gap(rows):
        totals = [math.fsum(col) for col in zip(*rows)]
        return max(totals[:2]) - max(totals[2:])

    found = direct.panel(pairs, data, [0, 1, 2, 3])["direct"]
    observed = gap(grid[:, 0])
    assert found["margin_nats"] == pytest.approx(observed)
    assert found["grid"]["extreme"] == sum(gap(grid[:, k]) >= observed - 1e-10 for k in range(24))
    values = {o: gap([cells[i, ord(c) - 97] for i, c in enumerate(o)]) for o in set(itertools.permutations(labels))}
    assert found["concept"]["extreme"] == sum(x >= observed - 1e-10 for x in values.values())
    assert found["concept_within_length"]["extreme"] == sum(
        x >= observed - 1e-10 and sorted(o[:2]) == ["a", "b"] for o, x in values.items()
    )


def test_saved_panel_and_omissions():
    import json
    from pathlib import Path

    report = json.loads((Path(__file__).resolve().parents[1] / "runs" / "auto-anchors-j-direct.json").read_text())
    for mode in ["uncapped", "cap_40"]:
        block = report[mode]
        assert block["calibrated"] and block["target_performed"]
        assert block["linear_b"]["full_uniform"]["direct"]["source"] == "greek"
        target = block["linear_a"]
        excluded = [r for r in target["rows"] if not r["common"]]
        assert [r["word"] for r in excluded] == ["KI-RO"]
        assert excluded[0]["counts"]["hurrian"] == 0
        assert excluded[0]["log_likelihood"]["hurrian"] == pytest.approx(-2 * math.log(59))
        for panel in ("common", "full_uniform"):
            data = target[panel]
            assert set(data["omit_word"]) == set(data["words"])
            for name, estimate in data["log_likelihood"].items():
                assert estimate == pytest.approx(
                    math.fsum(r["log_likelihood"][name] for r in target["rows"] if r["word"] in data["words"]), abs=1e-8
                )
            for key in ("grid", "concept", "concept_within_length"):
                t = data["direct"][key]
                assert 1 <= t["extreme"] <= t["total"]
                assert t["p"] == t["extreme"] / t["total"]
    primary = report["uncapped"]["linear_a"]["common"]["direct"]
    assert primary["grid"]["extreme"] == 2722 and primary["grid"]["total"] == 40320
    assert primary["concept"]["extreme"] == 19 and primary["concept"]["total"] == 42
