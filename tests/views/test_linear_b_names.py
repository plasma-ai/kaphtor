"""The Linear B names section: active intact names of linear_b_onomasticon.json, filed by language layer, with
prosopographical strata, morphological registries, undeciphered signs, read-only Linear A overlaps, and Aegean map."""
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import pytest

from tools.paths import LINEAR_A_DATA
from tools.views import linear_b_map, linear_b_names

WIKILINK = re.compile(r"\[\[([^\]|\\]+)")


def sample_entry(
    token: str,
    affiliation: str = "mycenaean_greek",
    categories: list[str] | None = None,
    intact: bool = True,
    suppressed: bool = False,
    **more,
) -> dict:
    base = {
        "token": token,
        "normalized": token.replace("-", ""),
        "consonantal_skeleton": "t-k",
        "lb_key": "tok",
        "unicode": "𐀅𐀂",
        "intact": intact,
        "suppressed_in_dmic_supl_2020": suppressed,
        "name_type": ["MN"],
        "name_categories": categories if categories is not None else ["personal_name"],
        "gender": "male",
        "sites": ["KN"],
        "site_counts": {"KN": 1},
        "tablet_series": ["Da"],
        "administrative_domains": ["livestock"],
        "prosopographical_slices": ["kn_da_dg"],
        "morphological_tags": ["aegean_to_anthroponym"],
        "scribal_hands": ["H117"],
        "attestations": ["KN Da 1156.2"],
        "frequency": 1,
        "source_verified_count": 1,
        "undeciphered_signs": [],
        "greek_certainty": "unhedged" if affiliation == "mycenaean_greek" else "none",
        "greek_candidates": ["Δαΐτας"] if affiliation == "mycenaean_greek" else [],
        "language_affiliation": affiliation,
        "affiliation_evidence": "handbook",
        "confidence_tier": "PROBABLE" if affiliation != "unknown" else "UNANALYZED",
        "la_counterpart": None,
        "compared_forms": [],
        "etymology": {},
        "authority_citations": {"dmic": {"lemma": token, "volume": "I", "page": 100}},
        "provenance": "auto_seeded",
    }
    base.update(more)
    return base


def test_only_active_intact_entries_ship():
    lb = linear_b_names.LinearBNames([
        sample_entry("pa-i-to", affiliation="aegean", categories=["place_name"], gender=None),
        sample_entry("]broken", intact=False),
        sample_entry("ghost-name", intact=True, suppressed=True),
        sample_entry("*83-re-jo", affiliation="unknown", undeciphered_signs=["*83"]),
    ])
    assert [e["token"] for e in lb.entries] == ["pa-i-to", "*83-re-jo"]
    assert lb.path(lb.by_token["pa-i-to"]) == "wiki/linear-b-names/aegean/names/pa_i_to"
    assert lb.path(lb.by_token["*83-re-jo"]) == "wiki/linear-b-names/unanalyzed/names/star/star83_re_jo"


def test_format_hand_normalizes_list_strings():
    assert linear_b_names._format_hand("['H117', 'H132']") == "H117 / H132"
    assert linear_b_names._format_hand("H104") == "H104"


def test_clean_text_strips_bare_urls():
    text = "Compare Petruševski (https://example.org/paper.pdf#page=6) for discussion."
    assert "http" not in linear_b_names._clean_text(text)
    assert "Petruševski" in linear_b_names._clean_text(text)


def test_skeleton_unescaped_in_backticks_and_project_reading_rendered():
    e = sample_entry(
        "*18-to-no",
        affiliation="aegean",
        consonantal_skeleton="*18-t-n",
        undeciphered_signs=["*18"],
        compared_forms=[
            {
                "form": "A-KI-RO",
                "language": "Linear A",
                "status": "speculative",
                "source": "ARKH 4b.4",
                "attribution": "di Mino",
                "note": "Parallel form.",
                "project_reading": {
                    "reading": "ʾAkiru",
                    "type": "personal_name",
                    "meaning": "ʾAkiru (personal name)",
                    "confidence": "SPECULATIVE",
                    "source": "di Mino, data/linear-a/onomasticon.json s.v. A-KI-RO",
                },
            }
        ],
    )
    lb = linear_b_names.LinearBNames([e])
    _, rendered = linear_b_names.name_page(lb, e)
    assert "`*18-t-n`" in rendered and "`\\*18-t-n`" not in rendered
    assert "Project reading (SPECULATIVE, personal_name): ʾAkiru" in rendered
    assert "data/linear-a/onomasticon.json s.v. A-KI-RO" in rendered


def test_shipped_linear_b_names_are_self_contained_and_deterministic():
    pages = linear_b_names.pages(LINEAR_A_DATA)
    descs = linear_b_names.descs(LINEAR_A_DATA)
    titles = linear_b_names.titles(LINEAR_A_DATA)
    summaries = linear_b_names.summaries(LINEAR_A_DATA)
    lb = linear_b_names.load(LINEAR_A_DATA)
    assert lb is not None
    assert sum(1 for text in pages.values() if 'kind: "lb_name"\n' in text) == len(lb.entries)
    assert pages == linear_b_names.pages(LINEAR_A_DATA)
    assert set(titles) == set(descs)
    assert set(summaries) <= set(descs)
    assert titles["wiki/linear-b-names"] == "Linear B Names"
    # Every internal wikilink resolves inside the section
    known = set(pages) | {f"{folder}/_index" for folder in descs}
    links = {t for text in [*pages.values(), *summaries.values()] for t in WIKILINK.findall(text)}
    assert links and not sorted(links - known)
    # Zero bare http/https URLs in any generated page
    for p, text in pages.items():
        assert "http://" not in text and "https://" not in text, f"URL leaked in {p}"
    # Every page path is ASCII
    assert all(p.isascii() for p in pages)


def test_linear_b_name_pages_match_the_manifest_counts():
    """One page per active intact name as MANIFEST.json counts them, each filed under its own language layer."""
    src = linear_b_names._data_file(LINEAR_A_DATA)
    counts = json.loads(src.with_name("MANIFEST.json").read_text(encoding="utf-8"))["counts"]
    raw = json.loads(src.read_text(encoding="utf-8"))["entries"]
    active = [e for e in raw if e.get("intact") is True and not e.get("suppressed_in_dmic_supl_2020")]
    assert len(raw) == counts["total_entries"]
    assert sum(1 for e in raw if e.get("intact") is True) == counts["intact_entries"]
    assert len(active) == counts["active_intact_entries"]
    name_pages = [p for p, text in linear_b_names.pages(LINEAR_A_DATA).items() if 'kind: "lb_name"\n' in text]
    assert len(name_pages) == counts["active_intact_entries"]
    filed = Counter(p.split("/")[2] for p in name_pages)
    expected = Counter(linear_b_names.LAYERS[linear_b_names.aff(e)][0] for e in active)
    assert filed == expected


def test_aegean_map_draws_and_refuses_unknown_site():
    lb = linear_b_names.load(LINEAR_A_DATA)
    assert lb is not None
    files = linear_b_names.assets(LINEAR_A_DATA)
    assert list(files) == ["wiki/linear-b-names/guide/aegean.svg"]
    drawn = files["wiki/linear-b-names/guide/aegean.svg"]
    assert drawn.startswith("<svg") and "<script" not in drawn
    assert linear_b_map.svg(lb) == drawn
    with pytest.raises(ValueError, match="ATLANTIS"):
        linear_b_map.by_site(linear_b_names.LinearBNames([sample_entry("da-na", sites=["ATLANTIS"])]))
