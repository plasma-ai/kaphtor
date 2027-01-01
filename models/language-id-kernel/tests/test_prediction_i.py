"""Regression and leakage checks for the retrospective Test I."""

import json
import math
import sys
from pathlib import Path

import pytest

KERNEL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KERNEL))
sys.path.insert(0, str(KERNEL.parents[1]))
import prediction_i as pi

A, VI, U, E, VO = [("", v) for v in "aiueo"]
X, Y, Z = ("K", "a"), ("M", "u"), ("T", "a")


def hit(face, site="HT", hand="", register="other"):
    return pi.Witness(face, site, register, True, hand)


def test_answers_use_exact_stubs_before_projecting_vowels():
    labels, excluded = pi.choices([(A, X, Y), (X, Y), (A, X), (A, VO, Z), (A, U)])
    assert labels == {}
    assert excluded == {"short": 3, "both": 1, "neither": 1}
    assert pi.choices([(A, X, Y), (X, Y)])[0] == {(A, X, Y): 1}
    assert pi.choices([(A, X, Y), (A, X)])[0] == {(A, X, Y): 0}


def test_both_faces_and_fragment_aliases_cannot_cross_a_split():
    words = {(A, X): {hit("HT86a")}, (A, X, Y): {hit("HT86b"), hit("HT95a")}}
    assert pi.independent_choices(words) == ({}, {"short": 1, "shared_object": 1})
    assert hit("HT154aa").document == hit("HT154ab").document != hit("HT154ba").document
    assert hit("IOZa<1a>").document == hit("IOZa<1b>").document


def test_even_a_missing_alternative_connects_related_spellings_transitively():
    words = [(A, E, Y), (VI, Y, Z), (Y, Z), (X, A, U)]
    group = pi.components(words)
    assert group[words[0]] == frozenset(words[:3])
    assert group[words[3]] == frozenset(words[3:])


def test_remove_linked_group_and_documents_then_expand_by_hand_or_site():
    sample = {
        (A, X): {hit("HT12a", hand="1")},
        (X, Z): {hit("HT12b")},
        (Y, VI): {hit("HT5", hand="1")},
        (A, X, Y): {hit("HT67")},
        (X, U): {hit("HT4"), hit("ZA1", "ZA")},
    }
    group = {(A, X), (A, X, Y)}
    assert set(pi.retain(sample, group, "document")) == {(Y, VI), (X, U)}
    assert set(pi.retain(sample, group, "hand")) == {(X, U)}
    assert pi.retain(sample, group, "site") == {(X, U): {hit("ZA1", "ZA")}}
    with pytest.raises(ValueError):
        pi.retain(sample, group, "invalid")


def test_interior_and_edge_comparison_excludes_repeated_sign_ambiguity():
    words = [(A, Y), (X, A, Y), (A, Z, Y), (A, A, Y)]
    labels = {v: k for u, v, k in pi.single_deletions(words)}
    assert labels == {(X, A, Y): "edge", (A, Z, Y): "interior", (A, A, Y): "ambiguous"}


def test_strata_hold_object_profiles_and_unknown_hands_fixed():
    w = (X, A)
    a = {hit("HT12a"), hit("HT12b")}
    b = {hit("ZA5", "ZA", "1")}
    assert pi.stratum(w, a, "context") == pi.stratum(w, b, "context")
    assert pi.stratum(w, a, "site") != pi.stratum(w, b, "site")
    assert pi.stratum(w, a, "hand") != pi.stratum(w, {hit("HT5", hand="1")}, "hand")
    assert pi.stratum(w, a, "context") != pi.stratum(w, {hit("HT6", register="Z")}, "context")
    assert pi.stratum(w, a, "context") != pi.stratum(w, a | b, "context")


def test_shuffles_move_complete_profiles_and_correct_all_five():
    words = {(A, Y): {hit("HT1")}, (X, A, Y): {hit("HT2")}, (A, Z, Y): {hit("ZA3", "ZA")}}
    result = pi.locality(words, 7, 99)
    assert result == pi.locality(dict(reversed(list(words.items()))), 7, 99)
    contrast = result["edge_minus_interior"]
    assert contrast["observed"] == 1 and contrast["edge_shared"] == 1 and contrast["interior_shared"] == 0
    assert contrast["p_plus_one"] == (contrast["ge"] + 1) / 100
    assert contrast["holm"] == 1
    assert result["object_given_site"]["p_plus_one"] is None
    with pytest.raises(ValueError):
        pi.shuffle_locality(words, "site", 0, 7)


def test_recurrent_edge_learns_a_direction_and_backoff_is_neutral():
    labels = {(X, A, Y): 1, (X, VI, U): 1, (A, VI, Z): 0, (E, U, Z): 0}
    predict = pi.edge_model(labels)
    assert predict((X, Z, U)) > 0 > predict((A, Y, Z))
    assert pi.edge_model({(X, A, Y): 1})((X, U, Z)) == 0
    assert pi.log_score(0, 1) == pytest.approx(-math.log(2))


def test_reference_purge_reaches_vowel_twins_even_on_the_wrong_side():
    ref = pi.Reference([(X, E, Y), (X, E), (A, Y, Z), (Y, Z)])
    query = (VI, Y, Y)
    assert ref.all(query) != 0
    assert ref.score(query, pi.stubs(query)) == 0


def test_empty_controls_cannot_win_or_create_gain():
    assert pi.transfer({}, {})["winner"] is None
    assert pi.compare([], "a", "b") is None
    assert pi.performance([]) == {}


def test_document_predictions_and_roles_reconcile_to_shipped_words():
    words = pi.provenance()
    result = pi.internal(words)
    assert result["n"] + sum(result["excluded"].values()) == len(words) == 505
    assert result["n"] == 73 and result["edge_gain"]["groups"] == 38
    assert result["excluded"] == {"short": 166, "both": 8, "neither": 254, "shared_object": 4}
    ledger = json.loads((KERNEL / "runs/morphology-i-predictions.json").read_text())
    assert ledger["predictions"]["document"] == result
    assert len(ledger["types"]) == len(words)
    roster = set(pi.onomastics_h.extract_structural_roster_names(pi.m.CORPUS_JSON))
    assert {w for w, row in ledger["types"].items() if row["roster"]} == {pi.form(w) for w in roster}
    assert ledger["predictions"]["without_roster"] == pi.internal(words, exclude=roster)
    assert sum(p["legacy_shared"] for p in ledger["locality"]["pairs"]) == 44
    assert sum(bool(p["sites"]) for p in ledger["locality"]["pairs"]) == 48
    assert ledger["references"]["interpretation"] == "uncalibrated"
    assert set(ledger["references"]["failed_controls"]) == {"linear_b", "hebrew", "semitic_ba"}


def test_replay_preserves_legacy_support_buckets_and_order():
    docs, _ = pi.m.kk.load_linear_a_strict_words()
    output = pi.m.evaluate_provenance_locality(docs)
    previous = json.loads((KERNEL / "runs/morphology-i-diagnostics.json").read_text())
    assert json.loads(json.dumps(output)) == previous["diagnostics"]["provenance_locality"]
