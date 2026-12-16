"""Tests for the Cretan Hieroglyphic, Phaistos Disc, and Anatolian wiki view builders."""
from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from tools.views import aegean, anatolian

REPO = Path(__file__).resolve().parents[2]
LINEAR_A = REPO / "data" / "linear-a"
ANE = REPO / "data" / "ane"
WIKI = REPO / "wiki"

FORBIDDEN_RE = re.compile(r"(?i)(?:anthropic|opus\s*4|openai|di\s+mino\s*&\s*claude|claude\s+vision|/Users/tomdimino)")

# A record says what the evidence is, never where in the project's work it turned up (AGENTS.md, "Sign values and
# lexicon entries"): no audit, probe, sweep, battery or campaign, no phase, goal or wave number, no dated stamp.
PROCESS_RE = re.compile(
    r"(?i)\b(?:audit(?:s|ed|ing)?|probe[sd]?|probing|sweeps?|battery|campaigns?|(?:phase|goal|wave) \d+|P\d\.\d+)\b"
    r"|\b20\d\d-\d\d-\d\d\b"
)
RECORD_SETS = [
    ("cretan-hieroglyphic/cretan_hieroglyphic_sign_values.json", "signs"),
    ("cretan-hieroglyphic/cretan_hieroglyphic_lexicon.json", "entries"),
    ("cretan-hieroglyphic/cretan_hieroglyphic_translations.json", "translations"),
    ("cretan-hieroglyphic/cretan_hieroglyphic_inscriptions.json", "records"),
    ("phaistos_disc.json", "signs"),
    ("phaistos_disc.json", "transcription"),
    ("phaistos_disc_sign_map.json", "sign_bridge"),
]


def _strings(node, path: tuple[str, ...] = ()):
    if isinstance(node, dict):
        for key, value in node.items():
            yield from _strings(value, (*path, str(key)))
    elif isinstance(node, list):
        for i, value in enumerate(node):
            yield from _strings(value, (*path, str(i)))
    elif isinstance(node, str):
        yield "/".join(path), node


def test_process_wording_is_caught_and_plain_evidence_passes() -> None:
    caught = ["A lead from the audit of the unvalued signs.", "corpus lexical battery second-generation sweep",
              "P3.3 controlled ablation (2026-12-12)", "Goal 26 Phase 6: re-graded", "the value the probe gave"]
    plain = ["di Mino (corpus evaluation)", "the corpus test weighs against the value",
             "sweeping curved stripes", "A 364 leads to ṯa", "Davis 2026, Table 9.2, trio 17"]
    assert all(PROCESS_RE.search(text) for text in caught)
    assert not any(PROCESS_RE.search(text) for text in plain)


@pytest.mark.data
@pytest.mark.parametrize("name, key", RECORD_SETS)
def test_records_say_what_the_evidence_is_not_where_it_turned_up(name: str, key: str) -> None:
    records = json.loads((LINEAR_A / name).read_text(encoding="utf-8"))[key]
    hits = [f"{path}: {m.group(0)!r}" for path, text in _strings(records) for m in PROCESS_RE.finditer(text)]
    assert not hits, f"process wording in {name}: " + "; ".join(hits)


def test_builders_return_empty_when_optional_data_absent(tmp_path: Path) -> None:
    assert aegean.cretan_hieroglyphic(tmp_path) == {}
    assert anatolian.pages(tmp_path) == {}
    assert anatolian.descs(tmp_path) == {}


@pytest.mark.data
def test_cretan_hieroglyphic_pages_counts_and_crosslinks() -> None:
    pages = aegean.cretan_hieroglyphic(LINEAR_A)
    sign_pages = [p for p in pages if p.startswith("wiki/aegean/cretan-hieroglyphic/signs/")]
    inscr_pages = [p for p in pages if p.startswith("wiki/aegean/cretan-hieroglyphic/inscriptions/")]
    lex_pages = [p for p in pages if p.startswith("wiki/aegean/cretan-hieroglyphic/lexicon/")]
    assert len(sign_pages) == 129
    assert len(inscr_pages) == 397
    assert len(lex_pages) == 176
    assert {
        "wiki/aegean/cretan-hieroglyphic/sign_index",
        "wiki/aegean/cretan-hieroglyphic/by_site",
        "wiki/aegean/cretan-hieroglyphic/by_category",
        "wiki/aegean/cretan-hieroglyphic/lexicon_index",
        "wiki/aegean/cretan-hieroglyphic/translations",
    } <= set(pages)

    ch042 = pages["wiki/aegean/cretan-hieroglyphic/signs/CH_042"]
    assert "U+F2126" in ch042
    assert "double-axe" in ch042.lower()
    assert "[[wiki/aegean/cretan-hieroglyphic/inscriptions/" in ch042
    assert "[[wiki/aegean/cretan-hieroglyphic/lexicon/A_JA\\|A-JA]]" in ch042

    chic049 = pages["wiki/aegean/cretan-hieroglyphic/inscriptions/KN/CHIC_049"]
    assert "[[wiki/aegean/cretan-hieroglyphic/signs/CH_044|CH_044]]" in chic049
    assert "[[wiki/aegean/cretan-hieroglyphic/lexicon/SU_DU\\|SU-DU]]" in chic049

    sarute = pages["wiki/aegean/cretan-hieroglyphic/lexicon/SA_RU_TE"]
    assert "[[wiki/aegean/cretan-hieroglyphic/signs/CH_029\\|CH_029]]" in sarute
    assert "[[wiki/aegean/cretan-hieroglyphic/inscriptions/KN/CHIC_038\\|CHIC_038]]" in sarute

    aja = pages["wiki/aegean/cretan-hieroglyphic/lexicon/A_JA"]
    assert "[[wiki/linear-a/words/A/A_JA|A-JA]]" in aja
    assert "[[wiki/linear-a/inscriptions/SY/SYZa/SYZa2|SY Za 2]]" in aja
    assert "[[wiki/linear-a/inscriptions/PE/PEZc/PEZc4|PE Zc 4]]" in aja


def test_ch_la_parallel_link_reads_both_parallel_formats() -> None:
    keys = {"SYZa2", "PEZc4", "IOZa14", "HT62+73"}
    words = {"A-JA", "SI-RU-TE"}
    assert aegean._ch_la_parallel_link("A-JA 'the Living One' (SY Za 2, PE Zc 4)", keys, words) == (
        "[[wiki/linear-a/words/A/A_JA|A-JA]] 'the Living One' "
        "([[wiki/linear-a/inscriptions/SY/SYZa/SYZa2|SY Za 2]], [[wiki/linear-a/inscriptions/PE/PEZc/PEZc4|PE Zc 4]])"
    )
    assert aegean._ch_la_parallel_link("IOZa14 (SI-RU-TE minimal pair)", keys, words) == (
        "[[wiki/linear-a/inscriptions/IO/IOZa/IOZa14|IOZa14]] ([[wiki/linear-a/words/S/SI_RU_TE|SI-RU-TE]] minimal pair)"
    )
    # A line number falls away for the key and stays in the label; unknown words and references stay text.
    assert aegean._ch_la_parallel_link("*28B-TI-[ ] (HT 62+73.3; GORILA I, 117), broken", keys, words) == (
        "\\*28B-TI-\\[ \\] ([[wiki/linear-a/inscriptions/HT/HT/HT62_plus_73|HT 62+73.3]]; GORILA I, 117), broken"
    )
    assert aegean._ch_la_parallel_link("DA-KI-TI, JA-DI-KI-TU (Diqqitu; the same root)", keys, words) == (
        "DA-KI-TI, JA-DI-KI-TU (Diqqitu; the same root)"
    )
    assert aegean._ch_la_parallel_link("", keys, words) == ""


@pytest.mark.data
def test_anatolian_pages_counts_and_crosslinks() -> None:
    pages = anatolian.pages(ANE)
    hiero_pages = [p for p in pages if p.startswith("wiki/anatolian/hieroglyphs/") and not p.endswith("/by_category")]
    mon_pages = [
        p for p in pages
        if p.startswith("wiki/anatolian/monuments/")
        and not p.endswith(("/by_period", "/luwian_inscribed"))
    ]
    assert len(hiero_pages) == 583
    assert len(mon_pages) == 163
    assert {
        "wiki/anatolian/hieroglyphs/by_category",
        "wiki/anatolian/monuments/by_period",
        "wiki/anatolian/monuments/luwian_inscribed",
    } <= set(pages)

    a001 = pages["wiki/anatolian/hieroglyphs/A/A001"]
    assert "U+14400" in a001 and "EGO" in a001 and "𔐀" in a001

    karabel = pages["wiki/anatolian/monuments/HMSI_001"]
    assert "Karabel" in karabel
    assert "LuwianSiteAtlas cross-reference" in karabel
    assert "hittitemonuments.com/karabel" in karabel


@pytest.mark.data
def test_generated_wiki_files_exist_and_have_no_leaks() -> None:
    targets = [
        WIKI / "aegean" / "phaistos_disc" / "disc.md",
        WIKI / "aegean" / "phaistos_disc" / "signs" / "PD02.md",
        WIKI / "aegean" / "cretan-hieroglyphic" / "signs" / "CH_042.md",
        WIKI / "aegean" / "cretan-hieroglyphic" / "inscriptions" / "KN" / "CHIC_049.md",
        WIKI / "aegean" / "cretan-hieroglyphic" / "lexicon" / "SA_RU_TE.md",
        WIKI / "aegean" / "cretan-hieroglyphic" / "lexicon_index.md",
        WIKI / "aegean" / "cretan-hieroglyphic" / "translations.md",
        WIKI / "anatolian" / "hieroglyphs" / "A" / "A001.md",
        WIKI / "anatolian" / "monuments" / "HMSI_001.md",
    ]
    for path in targets:
        assert path.exists(), f"Missing generated page {path}"
        m = FORBIDDEN_RE.search(path.read_text(encoding="utf-8"))
        assert m is None, f"Forbidden token {m.group(0)!r} in {path}"
