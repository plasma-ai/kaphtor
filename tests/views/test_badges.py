"""`tools/views/badges.py`: the README badges drawn from a fixture's counts with the committed glyph table.

The badges read inline counts and `assets/badges/glyphs.json`; the command runs on a fixture data folder, badge folder
and README under tmp_path, so nothing in the checkout is written. The glyph table's own check needs fontTools and
skips without it.
"""
import json
import shutil
from dataclasses import replace

import pytest

from tools.paths import REPO
from tools.views import badges as tool

COUNTS = {"corpus": {"records": 1719, "documents": 1603}, "lexicon": {"entries": 791},
          "translations": {"complete": 591, "incomplete": 125}, "names": 396, "semitic_roots": 5189,
          "sign_values": {"total": 42}}
README = f"<h1>kaphtor</h1>\n\n<p align=\"center\">\n{tool.BEGIN}\nold\n{tool.END}\n</p>\n\nBody.\n"


@pytest.fixture(scope="module")
def glyphs():
    return json.loads((REPO / "assets" / "badges" / tool.GLYPHS).read_text(encoding="utf-8"))


def values(**changes):
    out = json.loads(json.dumps(COUNTS))
    out["cretan_hieroglyphic"] = {"lexicon": 106}
    out["lexicon"].update(changes)
    return out


def made(**changes):
    return {b.key: b for b in tool.badges(values(**changes))}


def test_the_same_counts_draw_the_same_bytes_twice(glyphs):
    first = [tool.draw(b, glyphs) for b in tool.badges(values())]
    assert first == [tool.draw(b, glyphs) for b in tool.badges(values())]


def test_a_count_that_gains_a_digit_widens_its_badge_by_a_digit_and_a_comma(glyphs):
    narrow, wide = (tool.draw(made(entries=n)["lexicon"], glyphs)[1] for n in (999, 1000))
    advance = glyphs["runs"]["value"]["glyphs"]["0"][0] + glyphs["runs"]["value"]["glyphs"][","][0]
    assert wide - narrow in (int(advance), int(advance) + 1)


def test_a_count_of_zero_draws():
    assert made(entries=0)["lexicon"].alt == "lexicon: 0 entries"


def test_the_alt_text_names_the_unit_the_badge_leaves_out():
    badges = made()
    assert (badges["corpus"].alt, badges["corpus"].unit) == ("corpus: 1,719 records", "records")
    assert (badges["lexicon"].alt, badges["lexicon"].unit) == ("lexicon: 791 entries", "")
    assert (badges["code"].alt, badges["code"].lit) == ("code: Apache-2.0", False)


def test_the_corpus_tablet_breaks_where_it_always_has():
    points = [(round(x, 2), y) for x, y in tool.edge("corpus", 100)]
    assert points == [(98.4, 0), (99.2, 5), (97.9, 11), (97.5, 14), (99.3, 20)]


def test_markup_in_the_alt_text_is_escaped_in_the_title_and_the_aria_label(glyphs):
    badge = replace(made()["names"], alt='a & b <c> "d"')
    svg, _ = tool.draw(badge, glyphs)
    assert "<title>a &amp; b &lt;c&gt; \"d\"</title>" in svg
    assert 'aria-label="a &amp; b &lt;c&gt; &quot;d&quot;"' in svg


def test_a_character_with_no_glyph_stops_and_names_it(glyphs):
    with pytest.raises(tool.MissingGlyph, match="'É'"):
        tool.draw(replace(made()["names"], label="é"), glyphs)


def test_badge_n_carries_sign_n_of_the_formula_and_the_divider_opens_the_second_word():
    badges = tool.badges(values())
    assert [b.sign for b in badges] == ["AB008", "AB059", "AB028", "A301", "AB054",
                                       "AB057", "AB057", "AB007", "AB067", "AB069"]
    assert [b.divider for b in badges] == [False] * 6 + [True] + [False] * 3


def test_more_badges_than_signs_stop():
    with pytest.raises(ValueError, match="FORMULA"):
        tool.badges(values(), tool.MANIFEST * 3)


@pytest.mark.parametrize("bad", ["791", 7.5, True, -1])
def test_a_count_that_is_not_a_whole_number_stops(bad):
    with pytest.raises(ValueError, match="lexicon.entries"):
        tool.badges(values(entries=bad))


def test_the_block_puts_the_gate_badge_before_the_eighth_badge():
    lines = tool.block(tool.badges(values())).splitlines()
    assert lines[tool.GATE_BEFORE:tool.GATE_BEFORE + 2] == ["  <br>", f"  {tool.GATE}"]
    assert 'src="assets/badges/code.svg"' in lines[tool.GATE_BEFORE + 2]


def test_a_readme_without_one_pair_of_markers_is_refused():
    for text in ("no markers\n", f"{tool.END}\n{tool.BEGIN}\n", f"{tool.BEGIN}\n{tool.BEGIN}\n{tool.END}\n"):
        with pytest.raises(ValueError, match="README.md"):
            tool.splice(text, "x")


# The command on a fixture checkout.

@pytest.fixture
def checkout(tmp_path):
    data, folder = tmp_path / "data", tmp_path / "badges"
    (data / "cretan-hieroglyphic").mkdir(parents=True)
    folder.mkdir()
    (data / "stats.json").write_text(json.dumps(COUNTS), encoding="utf-8")
    (data / tool.CH_LEXICON).write_text(json.dumps({"entries": [{}] * 106}), encoding="utf-8")
    shutil.copy2(REPO / "assets" / "badges" / tool.GLYPHS, folder / tool.GLYPHS)
    (tmp_path / "README.md").write_text(README, encoding="utf-8")
    return tmp_path


def run(checkout, *args):
    return tool.main(["--data", str(checkout / "data"), "--badges", str(checkout / "badges"),
                      "--readme", str(checkout / "README.md"), "--backups", str(checkout / "backups"), *args])


def test_check_is_the_default_writes_nothing_and_names_each_stale_file(checkout, capsys):
    assert run(checkout) == 1
    out = capsys.readouterr().out
    assert "corpus.svg" in out and "README.md" in out and "--write" in out
    assert not list((checkout / "badges").glob("*.svg"))
    assert (checkout / "README.md").read_text(encoding="utf-8") == README


def test_write_backs_up_the_readme_writes_every_badge_and_leaves_them_current(checkout, capsys):
    assert run(checkout, "--write") == 0
    assert sorted(p.stem for p in (checkout / "badges").glob("*.svg")) == sorted(s.key for s in tool.MANIFEST)
    readme = (checkout / "README.md").read_text(encoding="utf-8")
    assert '<img alt="lexicon: 791 entries" src="assets/badges/lexicon.svg">' in readme and "\nold\n" not in readme
    assert readme.endswith(f"{tool.END}\n</p>\n\nBody.\n")
    assert [p.read_text(encoding="utf-8") for p in (checkout / "backups").iterdir()] == [README]
    capsys.readouterr()
    assert run(checkout) == 0
    assert capsys.readouterr().out == "badges: current\n"


def test_a_badge_the_manifest_does_not_name_is_stale_and_write_moves_it_to_the_backups(checkout, capsys):
    assert run(checkout, "--write") == 0
    (checkout / "badges" / "retired.svg").write_text("<svg/>\n", encoding="utf-8")
    assert run(checkout) == 1
    assert "retired.svg (not in the manifest)" in capsys.readouterr().out
    assert run(checkout, "--write") == 0
    assert not (checkout / "badges" / "retired.svg").exists()
    assert any(p.read_text(encoding="utf-8") == "<svg/>\n" for p in (checkout / "backups").iterdir())


def test_a_missing_count_or_marker_stops_with_exit_2(checkout, capsys):
    (checkout / "README.md").write_text("no markers\n", encoding="utf-8")
    assert run(checkout) == 2
    assert "stopped: README.md" in capsys.readouterr().err
    (checkout / "README.md").write_text(README, encoding="utf-8")
    (checkout / "data" / "stats.json").write_text(json.dumps({"corpus": {}}), encoding="utf-8")
    assert run(checkout) == 2
    assert "stopped: a key the badges read is missing" in capsys.readouterr().err


def test_print_lists_the_badges_and_touches_no_file(checkout, capsys):
    assert run(checkout, "--print") == 0
    printed = json.loads(capsys.readouterr().out)
    assert [b["key"] for b in printed["badges"]] == [s.key for s in tool.MANIFEST]
    assert printed["first_row_px"] > 0
    assert not list((checkout / "badges").glob("*.svg"))


def test_the_glyph_table_is_what_the_fonts_give():
    pytest.importorskip("fontTools")
    text = json.dumps(tool.glyph_table(REPO / "assets" / "fonts"), ensure_ascii=False, indent=1) + "\n"
    assert text == (REPO / "assets" / "badges" / tool.GLYPHS).read_text(encoding="utf-8")
