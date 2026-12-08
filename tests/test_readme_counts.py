"""The badges at the top of the README match the counts computed from the data, and the files that draw them.

Each badge is an SVG file in `assets/badges/`, written by `tools/views/badges.py`, and its `<img>` in the README's
badge block names what it shows in the alt text: `lexicon: 791 entries`, `code: Apache-2.0`. These tests read each
count back from the alt text, recompute every count the way the record's `counts` page does, and fail when a badge has
drifted; they also hold the README, the manifest and the SVG files together. Nothing here writes.
"""
import html
import json
import re

import pytest

from tools.paths import LINEAR_A_DATA, REPO, SEMITIC_ROOTS_DATA
from tools.views import badges as badge_tool

IMG = re.compile(r'<img alt="([^"]*)" src="([^"]*)">')
# "label: 1,234" or "label: 1,234 unit"; fixed text such as "Apache-2.0" or a DOI is not a count
COUNT = re.compile(r"(.+?): ([0-9][0-9,]*)(?: [a-z]+)?")
LIVE_FILES = ("corpus.json", "lexicon.json", "translations.json", "onomasticon.json", "unread_words.json",
              "sign_values.json", "census_classes.json")
README = REPO / "README.md"


def images(readme: str) -> list[tuple[str, str]]:
    """Each (alt, src) of the README's badge block, in order, the alt unescaped."""
    inner = readme.split(badge_tool.BEGIN, 1)[1].split(badge_tool.END, 1)[0]
    return [(html.unescape(alt), src) for alt, src in IMG.findall(inner)]


def count_of(alt: str) -> tuple[str, int] | None:
    """The label and count an alt text names, or None when it names fixed text."""
    m = COUNT.fullmatch(alt)
    return (m.group(1), int(m.group(2).replace(",", ""))) if m else None


def badges(readme: str) -> dict[str, int]:
    """Badge label -> its count, for each badge of the README whose alt text names a count."""
    return dict(c for alt, _ in images(readme) if (c := count_of(alt)))


def computed() -> dict[str, int]:
    from tools.views import counts, model

    m = model.load(LINEAR_A_DATA)
    complete, _ = counts.translation_counts({k: t["raw"] for k, t in m.translations.items()})
    roots = json.loads((SEMITIC_ROOTS_DATA / "semitic_roots.json").read_text(encoding="utf-8"))["roots"]
    ch_lexicon = json.loads(
        (LINEAR_A_DATA / "cretan-hieroglyphic" / "cretan_hieroglyphic_lexicon.json").read_text(encoding="utf-8")
    )["entries"]
    return {
        "corpus": len(m.corpus),
        "translations": complete,
        "lexicon": len(m.lexicon),
        "names": len(m.onomasticon),
        "Semitic roots": len(roots),
        "sign values": counts.sign_value_counts(m.sign_values["resolution_summary"])["total"],
        "CH lexicon": len(ch_lexicon),
    }


def test_an_alt_text_reads_as_its_label_and_count():
    assert count_of("Pre-Greek words: 3,291") == ("Pre-Greek words", 3291)
    assert count_of("corpus: 1,719 records") == ("corpus", 1719)
    assert count_of("code: Apache-2.0") is None
    assert count_of("DOI: 10.5281/zenodo.24375016") is None


def test_the_readme_shows_the_manifest_s_badges_in_order_with_the_gate_badge_before_the_eighth():
    srcs = [src for _, src in images(README.read_text(encoding="utf-8"))]
    ours = [f"{badge_tool.SRC}/{spec.key}.svg" for spec in badge_tool.MANIFEST]
    assert [s for s in srcs if s.startswith(badge_tool.SRC)] == ours
    assert srcs.index(ours[badge_tool.GATE_BEFORE]) - 1 == srcs.index(next(s for s in srcs if "gate.yml" in s))


def test_the_count_badges_are_the_manifest_s_counts():
    assert set(badges(README.read_text(encoding="utf-8"))) == {s.label for s in badge_tool.MANIFEST if s.count}


def test_each_alt_text_is_its_badge_s_title_and_aria_label():
    for alt, src in images(README.read_text(encoding="utf-8")):
        if not src.startswith(badge_tool.SRC):
            continue
        svg = (REPO / src).read_text(encoding="utf-8")
        title = re.search(r"<title>(.*?)</title>", svg)
        label = re.search(r'aria-label="([^"]*)"', svg)
        assert title and label, src
        assert (html.unescape(title.group(1)), html.unescape(label.group(1))) == (alt, alt), src


def test_no_shields_badge_remains():
    assert "img.shields.io" not in README.read_text(encoding="utf-8")


@pytest.mark.data
@pytest.mark.skipif(not all((LINEAR_A_DATA / name).exists() for name in LIVE_FILES)
                    or not (SEMITIC_ROOTS_DATA / "semitic_roots.json").exists(),
                    reason="the Linear A data or the root database is not in this checkout")
def test_each_count_badge_matches_the_data():
    shown = badges(README.read_text(encoding="utf-8"))
    assert shown == computed()
