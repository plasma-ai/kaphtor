"""Palace of Nestor IV: the reading rules, and the local index where it is built."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.core.pon4 import clean, siglum_key, tokens
from tools.linear_a import pon4_query as Q

DOT = "\u0323"
FONT_DOT = "\U000100EF"


def read(line):
    return [(t["clean"], t["status"]) for t in tokens(line)]


def test_damage_dots_on_a_commodity_sign_mean_damage():
    dotted = f"c{FONT_DOT}a{FONT_DOT}p{FONT_DOT}m"
    (sign, number) = tokens(f"{dotted}  63")
    assert (sign["clean"], sign["base"], sign["status"]) == ("capm", "CAP", "damaged")
    assert (number["clean"], number["status"]) == ("63", "intact")
    assert tokens("capm")[0]["status"] == "intact"


def test_an_open_bracket_does_not_reach_the_signs_after_the_space():
    assert read(f"te-w{DOT}a{DOT}[          vir 1") == [("te-wa", "broken"), ("vir", "intact"), ("1", "intact")]
    assert read("na-ka[-jo   vir 1")[0] == ("na-ka-jo", "restored")
    assert read("o-ka , pe-]re-ku") == [("o-ka", "intact"), ("pe-re-ku", "restored")]


def test_a_closed_pair_is_restored_across_spaces():
    assert read("e-na[-po-ro              vir ]1") == [("e-na-po-ro", "restored"), ("vir", "restored"), ("1", "broken")]


def test_erased_signs():
    assert read("⟦ke-ke⟧ ko-wa") == [("ke-ke", "erased"), ("ko-wa", "intact")]


@pytest.mark.parametrize("word, kind, base", [
    ("ovisf", "ideogram", "OVIS"), ("*146", "ideogram", "*146"), ("*201vas", "ideogram", "*201"), ("KAPO", "ideogram", "KAPO"),
    ("t", "measure", None), ("1/2", "numeral", None), ("IIIII", "numeral", None), ("vacat", "editorial", None),
    ("*34-ke-ja", "syllabic", None), ("ko", "syllabic", None), ("φ", "other", None), ("Φ", "other", None)])
def test_token_types(word, kind, base):
    (t,) = tokens(word)
    assert (t["type"], t["base"]) == (kind, base)


def test_clean_and_siglum_key():
    assert clean(f"pe-]re-ku˻ ˼wa-na-k{DOT}a[") == "pe-re-ku wa-na-ka"
    assert clean("ra₂-ke") == "ra2-ke"
    assert {siglum_key(s) for s in ("PY Cn(4) 45", "cn45", "Cn 45")} == {"cn 45"}
    assert siglum_key("616") == "616"


def test_a_missing_index_exits_2_and_names_the_builder(tmp_path, capsys):
    with pytest.raises(SystemExit) as stop:
        Q.connect(tmp_path / "none.sqlite")
    assert stop.value.code == 2
    assert "build_pon4_index.py" in capsys.readouterr().err


@pytest.fixture(scope="module")
def db():
    if not Q.INDEX.exists():
        pytest.skip("the local index is not built")
    return Q.connect()


def ids(db, name):
    return {(h["doc_id"], h["kind"]) for h in Q.find_documents(db, name)}


def test_former_numbers_reach_the_present_tablet(db):
    assert ids(db, "Fn 867") == {("Fn 837", "quasi-join")}
    assert ids(db, "Ua 1586") == {("La 626", "join")} or ("La 626", "join") in ids(db, "1586")
    assert ids(db, "616") == {("An 616", "number"), ("Un 616", "number")}


def test_a_word_finished_above_the_line_is_found_whole(db):
    hits = {(h["doc_id"], h["label"]) for h in Q.word_hits(db, "a-ko-so-ta-o") if h["status"] == "supralinear"}
    assert hits == {("Cn 45", ".6")}


def test_readings_and_notes_checked_on_the_page(db):
    assert "Es 650" in {h["doc_id"] for h in Q.word_hits(db, "pi-ro-te-ko-to")}
    assert {h["face"] for h in Q.word_hits(db, "pe-re-ku") if h["doc_id"] == "Va 15"} == {"Recto", "Verso"}
    notes = [n for n in Q.document(db, "Va 15")["apparatus"] if n["raw"].startswith("Change of size")]
    assert [n["face"] for n in notes] == ["Verso"]


def test_raw_search_keeps_the_brackets(db):
    assert {h["doc_id"] for h in Q.word_hits(db, "pe-]re-ku", raw=True)} == {"Va 15"}
    assert not Q.word_hits(db, "pe-]re-ku-zz", raw=True)


def test_a_star_or_bracket_in_a_query_is_literal(db):
    assert {h["clean"] for h in Q.word_hits(db, "*34-ke-ja")} == {"*34-ke-ja"}


def test_hands(db):
    assert {r["key"] for r in Q.hand_rows(db, "14")} == {r["key"] for r in Q.hand_rows(db, "H 15")}
    assert {r["key"] for r in Q.hand_rows(db, "Class iv")} == {"Hand 91 (Class iv)", "Hand 93 (Class iv)"}
    assert {r["key"] for r in Q.hand_rows(db, "1")} == {"Hand 1"}
    assert not Q.hand_rows(db, "999")


def test_page_and_introduction(db):
    assert Q.page_text(db, "18")["documents"] == ["Va 15"] or "Va 15" in Q.page_text(db, "18")["documents"]
    assert Q.page_text(db, "xxvii")["passages"][0]["section"].startswith("The Identification of the Scribes")
    assert Q.page_text(db, "9999") is None


def test_the_index_cannot_be_written(db):
    import sqlite3
    with pytest.raises(sqlite3.OperationalError):
        db.execute("DELETE FROM documents")
