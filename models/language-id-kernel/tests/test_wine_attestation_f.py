"""Retrospective WINE evidence audit for Test F."""

import importlib
import json
import math
import sys
from itertools import product
from pathlib import Path

import pytest

KERNEL_DIR = Path(__file__).resolve().parent.parent
if str(KERNEL_DIR) not in sys.path:
    sys.path.insert(0, str(KERNEL_DIR))
w = importlib.import_module("wine_attestation_f")

pytestmark = pytest.mark.data


@pytest.fixture(scope="module")
def report():
    return w.run(json.loads(w.REFERENCE.read_text(encoding="utf-8")))


def test_reproduces_ledger_and_unfiltered_f(report):
    expected = json.loads((KERNEL_DIR / "runs/wine-attestation-f.json").read_text(encoding="utf-8"))
    assert report == expected
    assert not report["promotion_allowed"]
    assert (report["linear_b_n"], report["linear_b_wine"]) == (18, 0)
    comparisons = report["results"]["original"]["comparisons"]
    assert comparisons["29"]["semitic_margin"] == pytest.approx(5.05783, abs=1e-5)
    assert comparisons["31_no_oil"]["semitic_margin"] == pytest.approx(-1.174226, abs=1e-6)
    assert report["omit_wine"]["31_no_oil"]["n"] == 13


def test_exact_rows_and_attested_qualifiers(report):
    rows = report["inventory"]
    assert len({r["id"] for r in rows}) == len(rows) == 46
    assert all(r["assessment"] and r["locator"] for r in rows)
    expanded = [r for r in rows if r["list"] == "expanded"]
    assert len(expanded) == 30
    assert {r["headword"] for r in expanded if r["class"] == "qualifier"} == {"ṭābu", "eruthros", "nḏm"}
    assert {r["headword"] for r in expanded if r["class"] == "generic"} == {
        "mitgaima", "dšr", "šuḫi", "niri", "timeri", "šeḫali",
    }
    assert {r["headword"] for r in expanded if r["class"] == "related"} == {"išpanduzzi", "ḥaluli", "tuli"}
    assert report["results"]["documented"]["initials"]["egyptian"] == ["JU", "NA", "SE", "WE"]


def test_unreviewed_word_blocks_scoring():
    synsets = json.loads(w.f.SYNSETS_PATH.read_text(encoding="utf-8"))
    synsets["domains"]["WINE"]["languages"]["greek"][0]["headword"] = "unreviewed"
    with pytest.raises(ValueError, match="inventory drift"):
        w.inventory(synsets, w.f.cr.load_tables())


def test_missing_competitor_is_not_a_zero_or_a_win(report):
    for name, missing in [("names", ["hurrian"]), ("documented", ["hurrian"]),
                          ("qualifiers", ["anatolian", "hurrian"])]:
        result = report["results"][name]
        assert result["missing"] == missing
        assert all(result["scores"][lang] is None for lang in missing)
        assert result["matched"] is None
        assert all(v is None for v in result["comparisons"].values())


def test_generic_removal_and_equal_capacity(report):
    original, filtered, broader = (report["results"][s] for s in ("original", "omit_generic", "related"))
    assert [len(filtered["initials"][lang]) for lang in w.LANGS] == [6, 6, 5, 2, 5]
    assert broader["initials"]["hurrian"] == ["KA", "TU"]
    assert broader["matched"]["combinations"] == math.comb(6, 2)**2 * 3 * 6
    lo, hi = broader["matched"]["semitic_margin_range"]["31_no_oil"]
    assert lo < 0 < hi
    for language in ("semitic", "greek"):
        assert original["scores"][language] == filtered["scores"][language]
    assert broader["comparisons"]["31_no_oil"]["winner"] == "hurrian"
    keys = [k for k in report["samples"] if k.startswith("no_oil_drop_")]
    assert len(keys) == 8
    flips = [k for k in keys if broader["comparisons"][k]["winner"] == "semitic"]
    assert flips == ["no_oil_drop_VIN+KA"]
    for k in keys:
        assert set(report["samples"][k]) == set(report["samples"]["31_no_oil"]) - {k.removeprefix("no_oil_drop_")}


def test_bounds_against_cartesian_product():
    gains = dict(zip(w.LANGS, [[1, 4], [2, 3, 6], [1, 3], [5], [2, 7]], strict=True))
    margins = [s - max(rivals) for s, *rivals in product(*gains.values())]
    assert w.bounds(gains) == [min(margins), max(margins)]


def test_one_witness_two_alternatives(report):
    for name, sign in (("campbell", "SO"), ("spelling", "SU")):
        probe = report["probes"][name]
        assert probe["initial"] == sign
        assert probe["result"]["initials"]["hurrian"] == [sign]
        assert probe["result"]["matched"]["combinations"] == 288
        for lang in w.LANGS:
            if lang != "hurrian":
                assert probe["result"]["scores"][lang] == report["results"]["documented"]["scores"][lang]
    assert report["probes"]["campbell"]["result"]["comparisons"]["31_no_oil"]["winner"] == "semitic"
    assert report["probes"]["spelling"]["result"]["comparisons"]["31_no_oil"]["winner"] == "hurrian"
