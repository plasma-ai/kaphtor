"""Tests for kaphtor's Phase 2–3 open Anatolian & Luwian datasets, CLIs, typology control, and T3 firewall."""
from __future__ import annotations

import hashlib
import json
import shutil
from pathlib import Path

import pytest

from tools.ane import anatolian_typology_control as typo
from tools.ane import query_anatolian_open as cli
from tools.paths import ANE_DATA, SHARE_ALIKE, NotInCheckout

DATASETS = [
    (ANE_DATA / "hittite-monuments", "monuments.json", "CC BY 4.0", 163),
    (ANE_DATA / "anatolian-lexica", "iecor_anatolian.json", "CC BY 4.0", 216),
    (ANE_DATA / "anatolian-lexica", "anatolian_emotions.json", "CC BY 4.0", 72),
    (SHARE_ALIKE / "bonus-scriba", "names_in_seals.json", "CC BY-SA 3.0", 1350),
]


@pytest.mark.data
@pytest.mark.parametrize("folder,filename,expected_license,expected_count", DATASETS)
def test_phase2_manifest_pins_and_licenses(folder: Path, filename: str, expected_license: str, expected_count: int):
    manifest = json.loads((folder / "MANIFEST.json").read_text(encoding="utf-8"))
    raw = (folder / filename).read_bytes()
    assert manifest["license"] == expected_license
    assert manifest["policy"]["merge_into_linear_a"] is False
    assert manifest["policy"]["promotion_allowed"] is False
    assert manifest["files"][filename]["sha256"] == hashlib.sha256(raw).hexdigest()
    assert manifest["files"][filename]["records"] == expected_count
    assert len(raw) < (1 << 20), f"{filename} exceeds 1 MB LFS limit"


@pytest.mark.data
def test_phase2_t3_firewall():
    for mod in (cli, typo):
        src = Path(mod.__file__).read_text(encoding="utf-8")
        assert "LINEAR_A_DATA" not in src
        assert "data/linear-a" not in src
        assert "language-id-kernel" not in src


@pytest.mark.data
def test_phase2_cli_queries(capsys):
    assert cli.main(["stats", "--json"]) == 0
    stats = json.loads(capsys.readouterr().out)
    assert stats["hittite_monuments"]["luwian_inscribed"] == 122
    assert stats["iecor_anatolian"]["by_language"]["Luvian"] == 79
    assert stats["iecor_anatolian"]["luwian_varieties"] == {
        "both_cl_hl": 1,
        "cuneiform_luwian": 64,
        "hieroglyphic_luwian": 14,
    }
    assert stats["iecor_anatolian"]["loan_flagged"] == 3
    assert stats["anatolian_emotions"]["with_luwian"] == 44
    assert stats["bonus_scriba_seals"]["total_attestations"] == 1350
    assert stats["bonus_scriba_seals"]["distinct_owner_names"] == 622

    assert cli.main(["monuments", "Karabel", "--luwian-only", "--json"]) == 0
    mon = json.loads(capsys.readouterr().out)
    assert mon["count"] >= 1
    assert mon["records"][0]["name"] == "Karabel"

    assert cli.main(["seals", "SCRIBA", "--json"]) == 0
    seals = json.loads(capsys.readouterr().out)
    assert seals["count"] >= 10

    assert cli.main(["iecor", "--language", "Luwian", "--json"]) == 0
    ie = json.loads(capsys.readouterr().out)
    assert ie["count"] == 79

    assert cli.main(["emotions", "--luwian-only", "--json"]) == 0
    em = json.loads(capsys.readouterr().out)
    assert em["count"] == 44


def test_phase2_missing_raises_not_in_checkout(tmp_path):
    with pytest.raises(NotInCheckout):
        cli.load_monuments(tmp_path)
    with pytest.raises(NotInCheckout):
        cli.load_seals(tmp_path)
    with pytest.raises(NotInCheckout):
        typo.compute_typology_report(tmp_path, tmp_path)
    with pytest.raises(NotInCheckout):
        typo.load_dual_role_signs(tmp_path)


@pytest.mark.parametrize(
    "reading,expected_shape,expected_vowel,expected_cell",
    [
        ("á", "V", "a", "a"),
        ("a-x?", "V", "a", "a"),
        ("pi", "CV", "i", "pi"),
        ("sa-x", "CV", "a", "sa"),
        ("ta-x?", "CV", "a", "ta"),
        ("hwi-x", "CCV", "i", "hwi"),
        ("ra/i", "CV(a/i)", "a/i", "ra/i"),
        ("zi/a", "CV(a/i)", "a/i", "zi/a"),
        ("kwi/a", "CCV(a/i)", "a/i", "kwi/a"),
        ("hwi/a", "CCV(a/i)", "a/i", "hwi/a"),
        ("sara/i", "CVCV_or_VCV(a/i)", None, "sara/i"),
        ("tara/i-x", "CVCV_or_VCV(a/i)", None, "tara/i"),
        ("i+ra/i", "ligature_plus", None, None),
        ("a+ra/i", "ligature_plus", None, None),
        ("us", "VC", "u", "us"),
        ("ur", "VC", "u", "ur"),
        ("kar", "CVC", None, "kar"),
        ("pari", "CVCV_or_other", None, "pari"),
        ("mí.regio", "compound_or_mixed", None, None),
    ],
)
def test_phase3_classify_reading_unit(reading, expected_shape, expected_vowel, expected_cell):
    assert typo.classify_reading(reading) == (expected_shape, expected_vowel, expected_cell)


@pytest.mark.data
def test_phase3_typology_control_and_dual_role_isolation(tmp_path, capsys):
    report = typo.compute_typology_report()
    st = report["signary_typology"]
    assert st["total_signs"] == 583
    assert st["native_e_or_o_phonetic_readings"] == 0
    assert st["dual_role_signs"] == 62
    assert st["laroche_base_counts"]["dual_role_base_signs"] == 52
    assert st["monosyllabic_vowel_inventory"] == {"a": 50, "a/i": 16, "i": 31, "u": 33}
    assert st["monosyllabic_vowel_inventory_n"] == 130
    assert st["reading_shapes"]["VC"] == 2
    assert st["reading_shapes"]["CV(a/i)"] == 14
    assert st["reading_shapes"]["CCV(a/i)"] == 2
    assert st["reading_shapes"]["CVCV_or_VCV(a/i)"] == 9
    assert st["reading_shapes"]["ligature_plus"] == 7

    gc = report["glyptic_control_bonus_scriba"]
    assert gc["total_cleaned_attestations"] == 1350
    assert gc["deduplicated_personal_attestations"] == 1172
    assert gc["distinct_personal_owners"] == 622
    assert gc["dedup_with_office_title"] == 849

    sc = report["site_chronology_hmsi"]
    assert sc["total_sites"] == 163
    assert sc["luwian_inscribed_sites"] == 122

    # --dual-role must work with signary.json alone (without monuments or bonus-scriba)
    iso_dir = tmp_path / "anatolian-hieroglyphs"
    iso_dir.mkdir()
    shutil.copy2(ANE_DATA / "anatolian-hieroglyphs" / "signary.json", iso_dir / "signary.json")
    dual = typo.load_dual_role_signs(tmp_path)
    assert len(dual) == 62

    assert typo.main(["--json"]) == 0
    parsed = json.loads(capsys.readouterr().out)
    assert parsed["signary_typology"]["total_signs"] == 583

    assert typo.main(["--dual-role", "--json"]) == 0
    dual_json = json.loads(capsys.readouterr().out)
    assert dual_json["count"] == 62
