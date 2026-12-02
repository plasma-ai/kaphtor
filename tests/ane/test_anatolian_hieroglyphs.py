"""Tests for the 583-sign Anatolian (Luwian) Hieroglyphs signary, font, CLI, and T3/T5 firewall."""
from __future__ import annotations

import hashlib
import json
import re
import struct
from pathlib import Path

import pytest

from tools.ane import anatolian_hieroglyph_lookup as cli
from tools.paths import ANE_DATA, REPO, NotInCheckout

SIGNARY_DIR = ANE_DATA / "anatolian-hieroglyphs"
SIGNARY_PATH = SIGNARY_DIR / "signary.json"
TERMS_PATH = SIGNARY_DIR / "anatolian_syllabogram_hittite_terms.json"
MANIFEST_PATH = SIGNARY_DIR / "MANIFEST.json"
FONT_PATH = REPO / "assets/fonts/NotoSansAnatolianHieroglyphs-Regular.ttf"

FORBIDDEN_T5_RE = re.compile(
    r"\b(?:CHD|HED|HEG|EDHIL|CLL|HWHT)\b|Puhvel|Kloekhorst|Weeks\s+1985|Hoffner\s+1967|"
    r"Cuneiform\s+Luvian\s+Lexicon|\banat:|\bluw_root:|\{\s*'|/Users/|Thera-Knossos-Minos-Paper",
    re.IGNORECASE,
)


def _ttf_anatolian_codepoints(path: Path) -> set[int]:
    data = path.read_bytes()
    num_tables = struct.unpack(">H", data[4:6])[0]
    cmap_off = None
    for i in range(num_tables):
        tag, _, off, _ = struct.unpack(">4sIII", data[12 + i * 16:28 + i * 16])
        if tag == b"cmap":
            cmap_off = off
            break
    assert cmap_off is not None
    num_sub = struct.unpack(">H", data[cmap_off + 2:cmap_off + 4])[0]
    covered: set[int] = set()
    for i in range(num_sub):
        _, _, sub_off = struct.unpack(">HHI", data[cmap_off + 4 + i * 8:cmap_off + 12 + i * 8])
        pos = cmap_off + sub_off
        fmt = struct.unpack(">H", data[pos:pos + 2])[0]
        if fmt == 12:
            n_groups = struct.unpack(">I", data[pos + 12:pos + 16])[0]
            for g in range(n_groups):
                sc, ec, _ = struct.unpack(">III", data[pos + 16 + g * 12:pos + 28 + g * 12])
                for cp in range(sc, ec + 1):
                    if 0x14400 <= cp <= 0x1467F:
                        covered.add(cp)
    return covered


@pytest.mark.data
def test_signary_completeness_and_manifest_pin():
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    raw = SIGNARY_PATH.read_bytes()
    payload = json.loads(raw.decode("utf-8"))
    signs = payload["signs"]

    assert len(signs) == 583
    assert manifest["records"] == 583
    assert manifest["files"]["signary.json"]["sha256"] == hashlib.sha256(raw).hexdigest()
    assert len(raw) < (1 << 20), "signary.json exceeds 1 MB LFS boundary without LFS rule"

    terms_raw = TERMS_PATH.read_bytes()
    terms_payload = json.loads(terms_raw.decode("utf-8"))
    assert len(terms_payload["signs"]) == 583
    assert manifest["files"]["anatolian_syllabogram_hittite_terms.json"]["sha256"] == hashlib.sha256(terms_raw).hexdigest()
    assert len(terms_raw) < (1 << 20), "anatolian_syllabogram_hittite_terms.json exceeds 1 MB LFS boundary"
    assert terms_payload["policy"]["merge_into_linear_a"] is False
    assert terms_payload["policy"]["promotion_allowed"] is False

    # T5 copyright & hygiene firewall across both Anatolian JSON payloads
    for fname, blob in [("signary.json", raw), ("anatolian_syllabogram_hittite_terms.json", terms_raw)]:
        m = FORBIDDEN_T5_RE.search(blob.decode("utf-8"))
        assert m is None, f"T5 firewall violation in {fname}: {m.group(0)!r}"

    cps = [s["codepoint_int"] for s in signs]
    assert cps == list(range(0x14400, 0x14647))
    assert len({s["id"] for s in signs}) == 583
    assert len({s["glyph"] for s in signs}) == 583


@pytest.mark.data
def test_t3_anti_circularity_firewall():
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    assert manifest["policy"]["merge_into_linear_a"] is False
    assert manifest["policy"]["promotion_allowed"] is False
    cli_source = Path(cli.__file__).read_text(encoding="utf-8")
    assert "LINEAR_A_DATA" not in cli_source
    assert "data/linear-a" not in cli_source
    assert "language-id-kernel" not in cli_source


@pytest.mark.data
def test_noto_font_covers_all_583_codepoints():
    assert FONT_PATH.exists()
    covered = _ttf_anatolian_codepoints(FONT_PATH)
    assert covered == set(range(0x14400, 0x14647))


@pytest.mark.data
def test_lookup_resolution_and_queries(capsys):
    signs = cli.load_signary()["signs"]
    assert cli.resolve_sign("A001", signs)["unicode"] == "U+14400"
    assert cli.resolve_sign("u+14400", signs)["id"] == "A001"
    assert cli.resolve_sign("0X14400", signs)["id"] == "A001"
    assert cli.resolve_sign("*19", signs)["syllabic_values"] == ["á"]
    assert cli.resolve_sign("U+145B1", signs)["id"] == "A383"
    assert cli.resolve_sign("𔐀", signs)["id"] == "A001"

    # Audit regression guards (P0/P1 fixes)
    assert "sú" in cli.resolve_sign("A108", signs)["syllabic_values"]
    assert "zi4" in cli.resolve_sign("A128", signs)["syllabic_values"]
    assert "arha" in cli.resolve_sign("A216A", signs)["syllabic_values"]
    assert "tara/i-x" in cli.resolve_sign("A371A", signs)["syllabic_values"]
    assert "tì" in cli.resolve_sign("A528", signs)["syllabic_values"]
    assert "SOL2.THRONUS/MENSA" in cli.resolve_sign("A295", signs)["pieoffice_aliases"]["logographic"]
    assert "MANUS+MINUS?" in cli.resolve_sign("A062", signs)["logograms"]
    assert cli.resolve_sign("A224", signs)["syllabic_values"] == ["ha?", "pa?"]
    assert cli.resolve_sign("A382", signs)["pieoffice_aliases"]["syllabic"] == []
    assert "catalog_reference" in cli.resolve_sign("A526", signs)["functions"]

    pari = cli.match_syllable("pari", signs)
    assert any(r["id"] == "A014" for r in pari)

    a_folded = cli.match_syllable("a", signs)
    assert any(r["id"] == "A450" for r in a_folded)

    rex = cli.match_logogram("REX", signs)
    assert any(r["id"] == "A017" for r in rex)

    assert cli.main(["A001", "--json"]) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["id"] == "A001"
    assert "EGO" in out["logograms"]


def test_missing_dataset_raises_not_in_checkout(tmp_path):
    with pytest.raises(NotInCheckout):
        cli.signary_path(tmp_path)
