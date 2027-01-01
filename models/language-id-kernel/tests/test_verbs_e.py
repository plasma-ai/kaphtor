"""Regression checks for Test E. Use synthetic forms and aggregate results only."""

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import verbs_e as e  # noqa: E402


def test_failed_calibration_stops_before_target(monkeypatch, tmp_path):
    """Give every arm the same inputs and force a calibration tie."""
    marker = tmp_path / "marker"
    marker.touch()
    monkeypatch.setattr(e, "SIGNATURE", marker)
    monkeypatch.setattr(sys, "argv", ["verbs_e.py", "--n-perm", "1"])
    words = [(("T", "a"), ("M", "a"), ("P", "a"), ("N", "a"))]
    docs = [("test", words)]
    monkeypatch.setattr(e, "hebrew_verb_docs", lambda *a: docs)
    monkeypatch.setattr(e.lid, "select", lambda *a: docs)
    monkeypatch.setattr(e.lid, "diodorus_docs", lambda *a: (docs, {}))
    monkeypatch.setattr(e.lid, "segment_docs", lambda *a: [])
    monkeypatch.setattr(e.lid, "written_docs", lambda *a: (docs, {}))
    monkeypatch.setattr(e, "load_linear_a_votive_long", lambda: pytest.fail("read target after failed calibration"))
    assert e.main() != 0


def test_context_summary_is_independent_of_linear_a(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["verbs_e.py", "--context"])
    monkeypatch.setattr(e, "SIGNATURE", Path("no-such-signature"))
    monkeypatch.setattr(e, "load_linear_a_votive_long", lambda: pytest.fail("read target"))
    assert e.main() == 0
    report = json.loads(capsys.readouterr().out)
    assert report["target_performed"] is False
    assert report["direct_control_passed"] is False
    assert report["panels"]["plene"]["development"]["arabic"]["weighted_vs_spelling"]["bits"] > 0


def test_partial_control_inputs_cannot_fall_back_to_target(monkeypatch, tmp_path):
    monkeypatch.setattr(sys, "argv", ["verbs_e.py", "--context", "--ingest", str(tmp_path)])
    monkeypatch.setattr(e, "load_linear_a_votive_long", lambda: pytest.fail("read target"))
    with pytest.raises(SystemExit) as exc:
        e.main()
    assert exc.value.code == 2


def test_original_edge_score_is_invariant_to_ending_reassignment():
    data = [tuple("abcd"), tuple("efgh")]
    m = e.EdgeFrameModel(data, list("abcdefgh"))
    assert m.bits_per_word(data) == pytest.approx(m.bits_per_word([tuple("abgh"), tuple("efcd")]))


def test_readers_require_finite_verb_and_keep_adjacent_disagreements(tmp_path):
    from collections import Counter
    from verbal_sources_e import hebrew, part

    chapter = next(str(i) for i in range(100) if part(str(i)) != "reserved")
    p = {name: tmp_path / name for name in ("hebrew", "roots")}
    p["roots"].write_text(json.dumps(dict(language="heb", root_consonantal="root", lemma="L")))
    rows = []
    for i, tag in enumerate(["HVprfsa", "HVqsmsa", "HVqc", "HVqa", "HPp2ms", "HC/Vqp3ms"]):
        rows.append(
            dict(
                morphology=tag,
                reference=chapter + ".1",
                word_index=i,
                id=str(i),
                lemma_parts=["c", "L"] if "/" in tag else ["L"],
                surface_parts=["c", "V"] if "/" in tag else ["V"],
            )
        )
    p["hebrew"].write_text("".join(json.dumps(row) + "\n" for row in rows))
    counts = Counter()
    items = list(hebrew(p, counts))
    assert counts["excluded_nonfinite_or_unknown"] == 4
    assert [(w.form, w.cue, w.role, w.cue_kind) for w in items] == [("V", "2s", "3s", "bare")]


def test_prepositional_pronouns_are_retained_separately(tmp_path):
    from collections import Counter
    from verbal_sources_e import arabic, part

    chapter = next(str(i) for i in range(1, 115) if part("quran:" + str(i)) != "reserved")
    p = tmp_path / "example.tsv"
    p.write_text(
        "".join(
            chapter + ":1:" + x + "\n"
            for x in [
                "1:1\tA\tP\tP|PREF",
                "1:2\tB\tN\tPRON|3MP",
                "2:1\tC\tV\tPERF|ROOT:C|LEM:C|3MS",
                "3:1\tD\tN\tPRON|3MS",
                "4:1\tE\tV\tPERF|ROOT:E|LEM:E|3MS",
            ]
        )
    )
    data = list(arabic({"arabic": p}, Counter()))
    assert [(t.cue_kind, t.cue, t.role) for t in data] == [("prepositional", "3p", "3s"), ("bare", "3s", "3s")]


@pytest.fixture
def controls():
    pytest.importorskip("scipy")
    import verbal_context_e

    return verbal_context_e


def make_word(doc, root, letters, role="1s"):
    from verbal_sources_e import Word, Item

    return Word(Item("hebrew", doc, root, root, root, role, "", "", False, "", ""), tuple(letters))


def test_no_leakage_of_documents_roots_lemmas_or_visible_prefixes(controls):
    from verbal_sources_e import part
    from dataclasses import replace

    docs = {name: next(str(i) for i in range(100) if part(str(i)) == name) for name in ["train", "dev", "reserved"]}
    held = make_word(docs["dev"], "r", "abcd")
    fit = next(w for i in range(100) if (w := make_word(docs["train"], str(i), "efgh")).fold != held.fold)
    pool = [
        fit,
        held,
        replace(fit, signs=tuple("abcg")),
        replace(held, meta=replace(held.meta, doc=docs["train"])),
        replace(fit, meta=replace(fit.meta, lemma="r")),
        replace(fit, meta=replace(fit.meta, doc=docs["reserved"])),
    ]
    assert controls.partition(pool, held.fold) == ([fit], [held])


def test_probability_mixture_and_root_weighting(controls):
    from types import SimpleNamespace

    good = SimpleNamespace(family="x", cue="1p", role="1p")
    bad = SimpleNamespace(family="y", cue="2s", role="1s")
    assert controls.reliability([good] * 25 + [bad])["weight"] == 0.5
    assert controls.reliability([])["weight"] == 0.5
    assert 2 ** controls.mixture(-1, -3, 0.25) == pytest.approx(0.25 * 0.5 + 0.75 * 0.125)


def test_only_visible_material_reaches_the_features(controls):
    from verbal_model_e import features

    w = make_word("a", "r", "abcd")
    v = make_word("b", "r", "abce")
    assert features(w.visible, "role", "1s") == features(v.visible, "role", "1s")
    assert features(w.visible, "spelling", "1s") == features(w.visible, "spelling", "2p")
    with pytest.raises(ValueError):
        features(w.visible, "role", None)


def test_normalization_and_centered_role_forecast(controls):
    import numpy as np

    alphabet = tuple("abcdef")
    train = [
        make_word("a", str(i), "a" + s + "c" + z, r)
        for i in range(5)
        for s in alphabet
        for z, r in (("e", "1s"), ("f", "3p"))
    ]
    model = controls.Predictor(train, alphabet, "role")
    visible = [tuple("abc"), tuple("bca")]
    actual = model.forecast(visible, ["1s", "3p"])
    swapped = model.forecast(visible, ["3p", "1s"])
    assert actual[0, 4] + actual[1, 5] > swapped[0, 4] + swapped[1, 5]
    np.testing.assert_allclose(np.exp(actual).sum(axis=1), [1.0, 1.0])
    direct = actual - np.mean([model.forecast(visible, [r, r]) for r in controls.ROLES], axis=0)
    fast = controls.centered_adjustment(model, visible, ["1s", "3p"])
    np.testing.assert_allclose(fast - fast[:, 0:1], direct - direct[:, 0:1], atol=1e-11)


def test_mixture_cannot_rescue_the_original_decision(controls):
    doc = e.context_report(None, None)
    assert controls.failures(doc["panels"]) == doc["failed_or_unavailable"]
    assert "plene/arabic/cue_vs_spelling" in doc["failed_or_unavailable"]
    for p in doc["panels"].values():
        assert p["development"]["latin"]["weighted_vs_spelling"]["performed"] is False
        for phase in ("development", "training_check"):
            for lang in ("hebrew", "arabic"):
                m = p[phase][lang]["weighted_vs_spelling"]
                assert m["wins"] + m["losses"] + m["ties"] == m["groups"]
                assert m["omit_one_min"] <= m["bits"] <= m["omit_one_max"]
