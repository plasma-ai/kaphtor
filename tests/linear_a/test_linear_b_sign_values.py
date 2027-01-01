"""linear_b_sign_values.json agrees with itself, with the Linear B onomasticon and with the Linear B sign map."""
from __future__ import annotations

import json
import re

import pytest

from tools.paths import LINEAR_A_DATA, LINEAR_B_DATA

pytestmark = pytest.mark.data

TIERS = {"CONFIRMED", "PROBABLE", "CANDIDATE", "SPECULATIVE"}


def _load(path):
    return json.loads(path.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def table():
    return _load(LINEAR_B_DATA / "linear_b_sign_values.json")


def test_summary_matches_the_records(table):
    signs, summary = table["signs"], table["resolution_summary"]
    valued = {s: r["primary"]["tier"] for s, r in signs.items() if r["primary"]}
    assert (summary["total"], summary["with_value"]) == (len(signs), len(valued))
    assert summary["no_value"] == [s for s in signs if s not in valued]
    assert {s: t for t, group in summary["by_tier"].items() for s in group} == valued
    assert {s: u for u, group in summary["usable"].items() for s in group} == {
        s: r["usable"] for s, r in signs.items()
    }


def test_each_value_has_a_tier_grounds_and_a_proposer(table):
    for sign, rec in table["signs"].items():
        if rec["primary"] is None:
            assert rec["usable"] == "no" and rec["proposed_by"] is None, sign
            continue
        assert rec["primary"]["tier"] in TIERS, sign
        assert rec["primary"]["vowel"] and rec["confirmed_by"] and rec["proposed_by"], sign


def test_words_have_the_sign_and_match_the_onomasticon(table):
    names = {e["token"]: e for e in _load(LINEAR_B_DATA / "linear_b_onomasticon.json")["entries"]}
    for sign, rec in table["signs"].items():
        assert not (rec["words"] and rec["usable"] == "no"), sign
        for word in rec["words"]:
            assert re.search(re.escape(sign) + r"(?!\d)", word["word"]), (sign, word["word"])
            entry = names[word["word"]]
            assert (entry["language_affiliation"], entry["confidence_tier"]) == (word["language"], word["tier"]), (
                word["word"]
            )


def test_glyphs_are_those_of_the_sign_map(table):
    rows = {r["sign_number"]: r for r in _load(LINEAR_A_DATA / "linear-b-sign-map.json")["signs"]}
    for sign, rec in table["signs"].items():
        row = rows[f"B{int(sign[1:]):03d}"]
        assert (rec["unicode"], rec["unicode_glyph"]) == (row["unicode"], row["unicode_glyph"]), sign
        assert rec["sign_number"] == f"B {sign[1:]}", sign


def test_datasheet_table_matches_the_records(table):
    text = (LINEAR_B_DATA / "linear_b_sign_values.md").read_text(encoding="utf-8")
    rows = [[c.strip() for c in line.strip("|\n").split("|")] for line in text.splitlines() if line.startswith("| `*")]
    want = []
    for sign, rec in table["signs"].items():
        p = rec["primary"] or {"value": "none", "sound": "", "tier": ""}
        want.append([f"`{sign}`", p["value"], p["sound"], p["tier"], rec["usable"]])
    assert rows == want


def test_no_intact_name_read_with_the_value_is_left_out(table):
    """A Semitic or Hurrian name with one of these signs is read with its value, so it is listed."""
    names = _load(LINEAR_B_DATA / "linear_b_onomasticon.json")["entries"]
    for sign, rec in table["signs"].items():
        listed = {w["word"] for w in rec["words"]}
        for e in names:
            if re.search(re.escape(sign) + r"(?!\d)", e["token"]) and e["language_affiliation"] in ("semitic", "hurrian"):
                assert e["token"] in listed, (sign, e["token"])
