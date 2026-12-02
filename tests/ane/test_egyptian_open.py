"""Tests for all 14 open-licensed Egyptian and Coptic datasets ported to kaphtor (Waves 1, 2, and 3).

Verifies:
- Wave 1:
  - data/ane/egyptian-hieroglyphs/ (Unicode 18.0.0 UAX #57 Unikemet, Unicode License v3 / CC BY 4.0)
  - data/ane/oraec-coptic-etymologies/ (ORAEC Coptic Etymologies concordance, CC0 1.0)
  - data/share-alike/tla-late-egyptian-v19/ (TLA Late Egyptian v19, CC BY-SA 4.0)
  - data/share-alike/tla-demotic-v18/ (TLA Demotic v18, CC BY-SA 4.0)
  - data/share-alike/coptic-lexicon/ (Comprehensive Coptic Lexicon v1.2, CC BY-SA 4.0)
- Wave 2:
  - data/ane/jsesh-sign-descriptions/ (JSesh signs_description.xml, CC BY 4.0)
  - data/ane/hieratic-palaeography/ (Tsukuba HPDB Möller 1909-36, CC BY 4.0)
  - data/ane/egyptology-databases/ (Zenodo 10691757 bibliography, CC0 1.0)
  - data/share-alike/wiktionary-egyptian/ (Kaikki.org Ancient Egyptian w/ IPA, CC BY-SA 4.0)
- Wave 3:
  - data/ane/drat-ritual-alchemical/ (Dufault 2022 DRAT v1, CC BY 4.0)
  - data/ane/kilani-group-writing/ (Kilani 2019 Vocalisation in Group Writing, CC BY 4.0)
  - data/share-alike/ud-egyptian-pc/ (Universal Dependencies Earlier Egyptian, CC BY-SA 4.0)
  - data/share-alike/sae-egyptian-glossary/ (SAW Leipzig Science in Ancient Egypt, CC BY-SA 4.0)
  - data/share-alike/amarna-cuneiform-egyptian/ (ORACC aemw/amarna & aemw/myamarna, CC BY-SA 3.0)
- Unified MANIFEST.json schema, SHA-256 pins, byte/record counts, and anti-circularity policies
- Strict case-insensitive T5 copyright firewall (zero Vygus, PharaLex, Aegyptus.ttf, iClassifier, AKU-PAL,
  Coptic WordNet, ThotBank, HathorBank, RamsesTrainingSetModel, SITH Karnak, or local paths)
- tools/ane/query_egyptian_open.py CLI subcommands & boundary guards, and tools/ane/query_tla_lexfcs.py XML/CQL parser
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import unicodedata
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
ANE = REPO / "data" / "ane"
SA = REPO / "data" / "share-alike"
CLI = REPO / "tools" / "ane" / "query_egyptian_open.py"

sys.path.insert(0, str(REPO / "tools" / "ane"))
import query_tla_lexfcs

DATASET_DIRS = (
    ANE / "egyptian-hieroglyphs",
    ANE / "oraec-coptic-etymologies",
    ANE / "jsesh-sign-descriptions",
    ANE / "hieratic-palaeography",
    ANE / "egyptology-databases",
    ANE / "drat-ritual-alchemical",
    ANE / "kilani-group-writing",
    SA / "tla-late-egyptian-v19",
    SA / "tla-demotic-v18",
    SA / "coptic-lexicon",
    SA / "wiktionary-egyptian",
    SA / "ud-egyptian-pc",
    SA / "sae-egyptian-glossary",
    SA / "amarna-cuneiform-egyptian",
)


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


@pytest.mark.data
@pytest.mark.parametrize("folder", DATASET_DIRS, ids=lambda p: p.name)
def test_egyptian_open_manifest_hashes_and_policy(folder: Path) -> None:
    manifest = json.loads((folder / "MANIFEST.json").read_text(encoding="utf-8"))
    assert manifest.get("schema_version") == 1
    assert manifest.get("corpus_id") == folder.name
    assert manifest["policy"]["merge_into_linear_a"] is False
    assert manifest["policy"]["promotion_allowed"] is False
    assert manifest["policy"].get("scope")
    assert manifest.get("license")
    assert manifest.get("works")

    for fname, meta in manifest["files"].items():
        fpath = folder / fname
        assert fpath.exists(), f"Missing {fname} in {folder.name}"
        assert _sha256(fpath) == meta["sha256"]
        assert fpath.stat().st_size == meta["bytes"]
        if fname.endswith(".jsonl"):
            rows = [json.loads(line) for line in fpath.read_text(encoding="utf-8").splitlines() if line.strip()]
            assert len(rows) == meta["records"]
        elif fname.endswith(".json"):
            json.loads(fpath.read_text(encoding="utf-8"))


@pytest.mark.data
def test_egyptian_open_coptic_bridge_integrity() -> None:
    coptic_ids = {
        json.loads(line)["id"]
        for line in (SA / "coptic-lexicon" / "coptic_lemmas.jsonl").read_text(encoding="utf-8").splitlines()
        if line.strip()
    }
    bridge_rows = [
        json.loads(line)
        for line in (ANE / "oraec-coptic-etymologies" / "coptic_etymologies.jsonl").read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    assert len(bridge_rows) == 2177
    assert all(r["cdo_id"] in coptic_ids for r in bridge_rows)


@pytest.mark.data
def test_wave3_philological_quality_invariants() -> None:
    # Amarna: deduplicated 16 unique egy-020 tokens + 1,552 EA 014 tokens all with line_label & ref
    am_egy = [json.loads(l) for l in (SA / "amarna-cuneiform-egyptian" / "amarna_egy_tagged_tokens.jsonl").read_text("utf-8").splitlines() if l.strip()]
    ea14 = [json.loads(l) for l in (SA / "amarna-cuneiform-egyptian" / "ea014_tokens.jsonl").read_text("utf-8").splitlines() if l.strip()]
    assert len(am_egy) == 16
    assert len({(r["canonical_id"], r["ref"]) for r in am_egy}) == 16
    assert all(r.get("line_label") and r.get("ref") for r in am_egy)
    assert len(ea14) == 1552
    assert all(r.get("line_label") and r.get("ref") for r in ea14)

    # SAE: zero Plone header/backlink boilerplate, zero impossible Gardiner codes
    sae = [json.loads(l) for l in (SA / "sae-egyptian-glossary" / "sae_glossary.jsonl").read_text("utf-8").splitlines() if l.strip()]
    assert len(sae) == 178
    assert all("@@site-logo" not in r["text"] and "Referenziert von" not in r["text"] for r in sae)
    assert all(not ({"H40", "B13", "H25", "B31"} & set(r.get("gardiner_mentions") or [])) for r in sae)

    # UD_Egyptian-PC: 1,730 multiword tokens preserved
    ud_s = [json.loads(l) for l in (SA / "ud-egyptian-pc" / "ud_sentences.jsonl").read_text("utf-8").splitlines() if l.strip()]
    assert sum(len(r.get("multiword_tokens") or []) for r in ud_s) == 1730

    # Kilani: clean glosses & compound hyphens, zero stray quotes in hieroglyphs
    kil = [json.loads(l) for l in (ANE / "kilani-group-writing" / "kilani_attestations.jsonl").read_text("utf-8").splitlines() if l.strip()]
    assert next(r["gloss"] for r in kil if r["entry_id"] == "I.3") == "branch of date-palm"
    assert next(r["gloss"] for r in kil if r["entry_id"] == "II.1") == "a purple dye-plant, madder"
    assert next(r["gloss"] for r in kil if r["entry_id"] == "II.34a") == "staff, rod (sg.)"
    assert all("‘" not in (r.get("hieroglyphs") or "") for r in kil)


@pytest.mark.data
def test_t5_no_withheld_sources_or_local_paths() -> None:
    forbidden = (
        "vygus",
        "pharalex",
        "aegyptus.ttf",
        "aegyptusr.ttf",
        "iclassifier.net",
        "iclassifier.pw",
        "aku-pal.uni-mainz.de",
        "ramsestrainingsetmodel",
        "copwn.tsv",
        "coptic-wordnet",
        "thotbank",
        "hathorbank",
        "sith.huma-num.fr",
        "/users/",
    )
    catalog_url_pointers = {
        "iclassifier.net",
        "iclassifier.pw",
        "aku-pal.uni-mainz.de",
        "sith.huma-num.fr",
        "thotbank",
        "hathorbank",
    }
    for folder in DATASET_DIRS:
        for p in (*folder.glob("*.jsonl"), *folder.glob("*.json"), folder / "_index.md"):
            txt_lower = p.read_text(encoding="utf-8").lower()
            for term in forbidden:
                if folder.name == "egyptology-databases" and term in catalog_url_pointers:
                    continue
                assert term not in txt_lower, f"Forbidden string '{term}' found in {folder.name}/{p.name}"


@pytest.mark.data
def test_cli_subcommands_and_edge_guards() -> None:
    for args, check_fn in [
        (
            ["stats", "--json"],
            lambda d: (
                d["egyptian_hieroglyphs"]["signs"] == 5067
                and d["jsesh_sign_descriptions"]["signs"] == 6800
                and d["hieratic_palaeography"]["correspondence_rows"] == 937
                and d["egyptology_databases"]["entries"] == 209
                and d["drat_ritual_alchemical"]["recipes"] == 1362
                and d["kilani_group_writing"]["attestations"] == 101
                and d["kilani_group_writing"]["groups"] == 63
                and d["coptic_lexicon"]["entries"] == 11283
                and d["wiktionary_egyptian"]["entries"] == 5459
                and d["ud_egyptian_pc"]["sentences"] == 3764
                and d["sae_egyptian_glossary"]["articles"] == 178
                and d["amarna_cuneiform_egyptian"]["egy_tagged_tokens"] == 16
                and d["amarna_cuneiform_egyptian"]["ea014_tokens"] == 1552
            ),
        ),
        (["sign", "N35", "--json"], lambda d: d["count"] >= 1 and any(r["kEH_JSesh"] == "N35" for r in d["results"])),
        (["sign", "U+13216", "--json"], lambda d: d["count"] == 1 and d["results"][0]["kEH_JSesh"] == "N35"),
        (["sign", "U", "--json"], lambda d: d["count"] == 0),
        (["sign", "1", "--json"], lambda d: d["count"] == 0),
        (["sign", "--fval", "pr", "--json"], lambda d: d["count"] >= 1),
        (["jsesh", "A1", "--json"], lambda d: d["count"] == 1 and d["results"][0]["sign"] == "A1"),
        (["jsesh", "--tag", "foreigner", "--json"], lambda d: d["count"] >= 1),
        (["hieratic", "A26", "--json"], lambda d: d["count"] >= 1 and d["results"][0]["moller_no"] == "1"),
        (["wiktionary", "gp", "--ipa-only", "--json"], lambda d: d["count"] >= 1 and len(d["results"][0]["ipas"]) >= 1),
        (["databases", "Thot Sign List", "--json"], lambda d: d["count"] >= 1),
        (["drat", "--language", "Hieratic", "--json"], lambda d: d["count"] >= 100),
        (["kilani", "jkn", "--semitic-only", "--json"], lambda d: d["count"] >= 1 and d["results"][0]["entry_id"] == "I.1"),
        (["kilani", "--groups", "bU", "--json"], lambda d: d["count"] >= 1),
        (["kilani", "--words", "Ugarit", "--json"], lambda d: d["count"] >= 1),
        (["ud", "pr", "--json"], lambda d: d["count"] >= 1),
        (["sae", "Wb", "--json"], lambda d: d["count"] >= 50),
        (["amarna", "wr", "--json"], lambda d: sum(1 for r in d["results"] if r["egyptian_cf"] == "wr") == 2),
        (["amarna", "--ea014", "--unlemmatized", "--json"], lambda d: d["count"] == 406),
        (["coptic", "C5", "--json"], lambda d: d["count"] >= 1 and d["results"][0]["oraec_tla_id"] == "854495"),
        (["coptic", unicodedata.normalize("NFD", "Ägypten"), "--json"], lambda d: d["count"] >= 1),
        (["coptic", "--tla-id", "854495", "--json"], lambda d: d["count"] >= 1),
        (["late", "pr", "--json"], lambda d: d["count"] >= 1),
        (["demotic", "pr", "--json"], lambda d: d["count"] >= 1),
        (["etym", "854495", "--json"], lambda d: d["count"] >= 1 and d["results"][0]["coptic"]["id"] == "C5"),
    ]:
        res = subprocess.run(
            [sys.executable, str(CLI), *args],
            capture_output=True,
            text=True,
            check=True,
        )
        data = json.loads(res.stdout)
        assert check_fn(data), f"Unexpected CLI output for {args}: {data}"

    # Edge-case guards: empty etym identifier and negative --limit must fail cleanly (exit 2)
    r_empty_etym = subprocess.run([sys.executable, str(CLI), "etym", ""], capture_output=True, text=True)
    assert r_empty_etym.returncode == 2
    r_neg_limit = subprocess.run([sys.executable, str(CLI), "sign", "--limit", "-1"], capture_output=True, text=True)
    assert r_neg_limit.returncode == 2
    r_conflict = subprocess.run([sys.executable, str(CLI), "kilani", "--groups", "--words"], capture_output=True, text=True)
    assert r_conflict.returncode == 2


@pytest.mark.unit
def test_tla_lexfcs_xml_parser_cql_escaping_and_diagnostics() -> None:
    assert query_tla_lexfcs.build_lex_query(lemma="pr", pos="noun") == 'lemma="pr" AND pos="NOUN"'
    assert query_tla_lexfcs.build_lex_query(lemma='a" OR pos="VERB') == r'lemma="a\" OR pos=\"VERB"'
    with pytest.raises(ValueError):
        query_tla_lexfcs.build_lex_query()

    sample_xml = b"""<?xml version="1.0" encoding="UTF-8"?>
<sruResponse:searchRetrieveResponse xmlns:sruResponse="http://docs.oasis-open.org/ns/search-ws/sruResponse">
  <sruResponse:numberOfRecords>1</sruResponse:numberOfRecords>
  <sruResponse:records>
    <sruResponse:record>
      <sruResponse:recordData>
        <fcs:Resource xmlns:fcs="http://clarin.eu/fcs/resource">
          <fcs:ResourceFragment ref="https://thesaurus-linguae-aegyptiae.de/lemma/60220">
            <fcs:DataView type="application/x-clarin-fcs-lex+xml">
              <lex:Entry xmlns:lex="http://clarin.eu/fcs/dataview/lex" xml:lang="egy-x-earlier">
                <lex:Field type="entryId"><lex:Value>60220</lex:Value></lex:Field>
                <lex:Field type="lemma"><lex:Value xml:lang="egy-Latn-leidentr">pr</lex:Value></lex:Field>
                <lex:Field type="translation">
                  <lex:Value xml:lang="deu">Haus</lex:Value>
                  <lex:Value xml:lang="eng">house</lex:Value>
                </lex:Field>
                <lex:Field type="pos"><lex:Value>NOUN</lex:Value></lex:Field>
                <lex:Field type="gender"><lex:Value>Masc</lex:Value></lex:Field>
              </lex:Entry>
            </fcs:DataView>
          </fcs:ResourceFragment>
        </fcs:Resource>
      </sruResponse:recordData>
    </sruResponse:record>
  </sruResponse:records>
</sruResponse:searchRetrieveResponse>"""

    parsed = query_tla_lexfcs.parse_lexfcs_xml(sample_xml)
    assert parsed["number_of_records"] == 1
    assert parsed["returned"] == 1
    assert parsed["diagnostics"] == []
    entry = parsed["entries"][0]
    assert entry["entry_id"] == "60220"
    assert entry["lemma"] == "pr"
    assert entry["en"] == ["house"]
    assert entry["de"] == ["Haus"]
    assert entry["pos"] == ["NOUN"]
    assert entry["ref"] == "https://thesaurus-linguae-aegyptiae.de/lemma/60220"

    diag_xml = b"""<?xml version="1.0" encoding="UTF-8"?>
<sruResponse:searchRetrieveResponse xmlns:sruResponse="http://docs.oasis-open.org/ns/search-ws/sruResponse"
    xmlns:diag="http://docs.oasis-open.org/ns/search-ws/diagnostic">
  <sruResponse:numberOfRecords>0</sruResponse:numberOfRecords>
  <sruResponse:diagnostics>
    <diag:diagnostic>
      <diag:uri>info:srw/diagnostic/1/10</diag:uri>
      <diag:message>Query syntax error</diag:message>
      <diag:details>unexpected token</diag:details>
    </diag:diagnostic>
  </sruResponse:diagnostics>
</sruResponse:searchRetrieveResponse>"""
    parsed_diag = query_tla_lexfcs.parse_lexfcs_xml(diag_xml)
    assert parsed_diag["returned"] == 0
    assert len(parsed_diag["diagnostics"]) == 1
    assert parsed_diag["diagnostics"][0]["message"] == "Query syntax error"
