"""Adversarial checks of the amount prediction and calibration in Test K."""

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import fractions_k as k


def test_legacy_control_loss_refuses_linear_a(monkeypatch):
    seen = []
    monkeypatch.setattr(k.aj, "extract_auto_synsets", lambda *args, **kw: ({}, {}))

    def score(pairs, *args, **kw):
        seen.append(pairs)
        return {"winner": "semitic", "languages": {"greek": {"p_perm": 0.3}, "semitic": {"p_perm": 0.01}}}

    monkeypatch.setattr(k.aj, "run_battery", score)
    result = k.run_stage_k2()
    assert seen == [k.LB_ACCOUNTING_PAIR]
    assert "linear_a_accounting_pair_dedup" not in result


def test_quantity_predictions_ignore_answer_and_do_not_select_a_suffix():
    from accounting_k import forecasts

    assert forecasts([7, 2, 3]) == (12, 2, 5, -1, 3, 3)
    assert forecasts([100, 70])[3] == 30


def test_fractional_addends_hidden_and_exact():
    from accounting_k import inspect_runs, parse

    records = k.load_corpus_records()
    runs, _ = parse({"HT104": records["HT104"]}, k.CORAZZA_2021)
    trial = inspect_runs(runs)[-1]
    assert trial["prefix"] == ["91/2", "41/2", "29"]
    assert trial["observed"] == "95" and trial["matches"] == ["sum"]


def test_grouping_and_abstentions():
    from accounting_k import holdout

    rows = [
        dict(marker="a", document=d, hand=h, matches=hits, predictions={"sum": "10", "count": "3"}, observed="10")
        for d, h, hits in [("HT1", "A", ["sum"]), ("HT1", "A", ["sum"]), ("HT2", "A", ["count"]), ("HT3", "B", [])]
    ]
    holdout(rows, "document")
    holdout(rows, "hand")
    assert rows[0]["without_document"]["rule"] == "count"
    assert rows[1]["without_hand"]["rule"] is None
    assert rows[2]["without_document"]["training_objects"] == 1
    assert rows[3]["without_document"]["rule"] is None


def test_readings_do_not_steer_the_prediction():
    from accounting_k import analyze

    original = k.load_corpus_records()["HT104"]
    masked = dict(
        original, transliteratedWords=["X" if w not in ["\n", "𐄁"] else w for w in original["transliteratedWords"]]
    )
    changed = dict(masked, words=masked["words"][:-1] + ["𐄈"])
    a, b, c = [analyze({"HT104": row}, k.CORAZZA_2021)[1]["trials"][-1] for row in [original, masked, changed]]
    assert a["display"] != b["display"]
    assert a["marker"] == b["marker"]
    assert a["predictions"] == b["predictions"] == c["predictions"]
    assert c["observed"] != a["observed"]


def test_erasure_and_damage_prevent_spurious_matches():
    from accounting_k import analyze

    records = k.load_corpus_records()
    sample = {name: records[name] for name in ["HT34", "HT127b", "HT85a", "HT120", "HT25b"]}

    def hits(mode):
        report = analyze(sample, k.CORAZZA_2021, mode)[1]
        assert "HT120" in report["audit"]["unaligned"]
        assert not any(x["display"].startswith("KU-RO") and x["face"] in ["HT85a", "HT25b"] for x in report["trials"])
        return {(x["face"], x["display"], r) for x in report["trials"] for r in x["matches"]}

    a, b, c = hits("omit"), hits("break"), hits("read")
    assert ("HT34", "KI-RO", "difference") in a - b - c
    assert ("HT127b", "KU-RO", "sum") in c - a - b


def test_folds_group_sides_and_joins():
    from accounting_k import doc_id

    assert doc_id("HT123+124a") == doc_id("HT123+124b")
    assert doc_id("HT9a") == doc_id("HT9b")
    assert doc_id("HT154a") != doc_id("HT154b")
    assert doc_id("HT154ja") == doc_id("HT154jb")


def test_exact_label_assignment_matches_exhaustive_permutations():
    import itertools
    from collections import Counter
    from fractions import Fraction

    from accounting_k import Entry, exact_label_tail, scan_nulls

    def example(name, values, markers):
        return [Entry(name, i, i, x, x, Fraction(q), "site", "scribe") for i, (q, x) in enumerate(zip(values, markers))]

    runs = [
        example("HT1a", [1, 2, 3, 6], "abxx"),
        example("HT1b", [3, 1, 4, 8], "cdyx"),
        example("HT2", [2, 1, 3, 8], "efxy"),
        example("HT3", [3, 3, 7, 2], "ghzz"),
    ]

    def brute(sources):
        hits = {
            (sources[i][pos].marker, entry.document)
            for i, run in enumerate(runs)
            for pos, entry in enumerate(run)
            if pos >= 2 and entry.amount == sum(x.amount for x in run[:pos])
        }
        return max(Counter(marker for marker, _ in hits).values())

    d = exact_label_tail(runs)
    assert d["observed"] == brute(runs) == 2
    assert d["p"] == sum(brute(s) >= 2 for s in itertools.permutations(runs)) / 24
    assert scan_nulls(runs, draws=25) == scan_nulls(runs, draws=25)


def test_legacy_gate_rejects_ties_and_wrong_target_success():
    result = dict(
        winner="greek",
        languages={
            "greek": dict(ll=-3, p_perm=0.04),
            "semitic": dict(ll=-4, p_perm=0.10),
            "sumerian": dict(ll=-3, p_perm=0.20),
        },
    )
    assert not k.calibration_passed(result)
    result["languages"]["sumerian"]["ll"] = -4
    assert k.calibration_passed(result)
    result["languages"]["semitic"]["p_perm"] = 0.01
    assert not k.calibration_passed(result)


def test_normalized_pair_stops_after_greek_control(monkeypatch):
    pytest.importorskip("numpy")
    import accounting_k as a

    original = a.pair_margin

    def guard(pairs, synsets, focus):
        assert pairs == k.LB_ACCOUNTING_PAIR
        return original(pairs, synsets, focus)

    monkeypatch.setattr(a, "pair_margin", guard)
    actual = json.loads(json.dumps(a.direct_margin()))
    saved = json.loads((k.HERE / "runs/accounting-k-direct.json").read_text())
    assert not actual["calibrated"] and not actual["target_performed"] and "linear_a" not in actual
    assert actual["control"]["grid"] == saved["control"]["grid"]
    assert actual["control"]["meaning"] == saved["control"]["meaning"]
    assert actual["control"]["margin_nats"] == pytest.approx(saved["control"]["margin_nats"])


def test_saved_predictions_recompute_from_corpus():
    import accounting_k as a

    saved = json.loads((k.HERE / "runs/accounting-k-predictions.json").read_text())
    runs, main = a.analyze(k.load_corpus_records(), k.CORAZZA_2021)
    assert saved["primary"] == main
    assert saved["exact_sum"]["labels_by_site_length"] == a.exact_label_tail(runs)
    assert saved["exact_sum"]["without_unit_prefixes"] == a.exact_label_tail(runs, omit_units=True)
    assert saved["exact_sum"]["also_match_hand"] == a.exact_label_tail(runs, by_hand=True)
    for mode in ("amounts_within_run", "labels_by_site_length"):
        for values in saved["scan"][mode].values():
            assert sum(values["histogram"].values()) == saved["scan"]["draws"]
            n = sum(n for score, n in values["histogram"].items() if int(score) >= values["observed"])
            assert n == values["extreme"]
            assert (1 + n) / (saved["scan"]["draws"] + 1) == values["p"]
