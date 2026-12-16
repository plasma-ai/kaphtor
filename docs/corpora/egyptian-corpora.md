---
name: docs/corpora/egyptian-corpora
title: Egyptian Text Corpora
desc: Acquisition routes, file formats and gaps for all 14 open Egyptian and Coptic corpora in kaphtor (Waves 1–3), including ORAEC/TLA Earlier/Late Egyptian and Demotic, UD_Egyptian-PC, Kilani 2019 group writing, SAE Leipzig glossary, DRAT, Amarna cuneiform-vocalized Egyptian, Coptic Lexicon v1.2, Wiktionary IPA, Unikemet 18.0.0, JSesh, and HPDB hieratic.
tags: [corpora, docs]
created: 2026-10-22T18:14:10Z
updated: 2026-12-12T03:36:00Z
---

# Egyptian Text Corpora

Acquisition routes, file formats, and gap analysis for the Egyptian texts layer:
the full ORAEC/TLA corpus (every open-access Egyptian text, Old Kingdom through
Greco-Roman).

## Local corpora

This repository ships only the sets under `data/`; each folder's index lists them.

| File | Rows | Source |
|---|---|---|
| `data/share-alike/egyptian/egyptian_documents.jsonl` | 13,026 documents | ORAEC corpus_raw_data |
| `egyptian_sentences.jsonl` (not in this repository: 103 MB, waits for LFS or a release asset) | 101,796 sentences | same |
| `data/ane/pnm-v6/` | 60,488 name attestations plus linked people, spellings, titles, dossiers, inscriptions, and sources | PNM v6, Zenodo DOI 10.5281/zenodo.15806808 |
| `data/ane/prosopographia-memphitica/` | 2,409 New Kingdom Memphite persons, 1,574 name rows | ProM, release 2024-11-15, Zenodo DOI 10.5281/zenodo.3856410 |
| `data/share-alike/tla-v18-names/` | 9,186 proper-name tokens, 1,644 lemmas | TLA Original Earlier Egyptian sentences, corpus v18 (CC BY-SA 4.0) |
| `data/share-alike/tla-late-egyptian-v19/` | 3,606 sentences, 3,030 aggregated lemmas | TLA Late Egyptian sentences, corpus v19, premium (CC BY-SA 4.0) |
| `data/share-alike/tla-demotic-v18/` | 13,383 sentences, 5,683 aggregated lemmas | TLA Demotic sentences, corpus v18, premium (CC BY-SA 4.0) |
| `data/share-alike/coptic-lexicon/` | 11,283 vocalized Coptic lexical entries (2,177 joined to ORAEC/TLA IDs) | Comprehensive Coptic Lexicon v1.2, KELLIA / BBAW / DDGLC, Refubium DOI 10.17169/refubium-27566 (CC BY-SA 4.0) |
| `data/ane/oraec-coptic-etymologies/` | 2,177 CDO ↔ ORAEC/TLA Earlier Egyptian & Demotic lemma links | ORAEC `coptic_etymologies` (CC0 1.0) |
| `data/ane/egyptian-hieroglyphs/` | 5,067 Unicode 18.0.0 Egyptian hieroglyphs (`U+13000–U+143FF`) with descriptions, classifier roles, and 4,218 Gardiner phonetic values | Unicode UAX #57 `Unikemet-18.0.0.txt` (Unicode License v3 / CC BY 4.0 compilation) |
| `data/ane/jsesh-sign-descriptions/` | 6,800 Egyptian hieroglyph descriptions, phonetic/ideographic values, visual tags, and variant links | Serge Rosmorduc, JSesh `signs_description.xml` (CC BY 4.0) |
| `data/ane/hieratic-palaeography/` | 2,065 Möller hieratic sign items and 937 Möller–Gardiner–Unicode–JSesh–IFAO–TSL concordance rows (zero images) | University of Tsukuba Hieratische Paläographie DB (CC BY 4.0) |
| `data/ane/egyptology-databases/` | 209 catalogued digital Egyptological databases and datasets | Ilin-Tomich & Konrad 2024, Zenodo DOI 10.5281/zenodo.10691757 (CC0 1.0) |
| `data/ane/drat-ritual-alchemical/` | 1,362 ritual, medical-magical, and alchemical recipes across 440 Hieratic/Demotic/Coptic/Greek manuscripts | Dufault 2022 DRAT v1, Zenodo DOI 10.5281/zenodo.5967736 (CC BY 4.0) |
| `data/ane/kilani-group-writing/` | 101 dated group-writing vocalized attestations (56 with Semitic cognates, 101 with Coptic), 63 syllabic groups, 125 word-index entries | Kilani 2019, *Vocalisation in Group Writing*, LingAeg StudMon 20, DOI 10.37011/studmon.20 (CC BY 4.0) |
| `data/share-alike/ud-egyptian-pc/` | 3,764 sentences, 42,926 tokens, 1,730 multiword tokens (with compound TLA IDs & hieroglyphs), 2,093 Earlier Egyptian lemmas (Pyramid & Coffin Texts) | Universal Dependencies `UD_Egyptian-PC` commit `1d3ac884` (CC BY-SA 4.0) |
| `data/share-alike/sae-egyptian-glossary/` | 178 medical, botanical, mineral, and metrological glossary articles (95 Erman–Grapow Wb, 5 MedWb, 8 Brugsch Wb, 15 TLA IDs) | SAW Leipzig *Science in Ancient Egypt* (CC BY-SA 4.0) |
| `data/share-alike/amarna-cuneiform-egyptian/` | 16 deduplicated `egy-020`-tagged Amarna cuneiform-vocalized Egyptian tokens + 1,552 line-indexed tokens of EA 014 (`P271097`) gift inventory | Derived from ORACC `aemw/amarna` & `aemw/myamarna` in `data/share-alike/oracc-levant/` (CC BY-SA 3.0) |
| `data/share-alike/wiktionary-egyptian/` | 5,459 English-glossed Ancient Egyptian entries (4,321 with dated Old/Middle/Late Egyptian IPA vocalizations; secondary heuristic layer) | English Wiktionary via Kaikki.org / Wiktextract (CC BY-SA 4.0) |
| `data/ane/gauthier-dng/` | 7,443 entries of Gauthier's *Dictionnaire des noms géographiques* t. 1–6, a page finder | archive.org scans, OCR text layer |

Query the open Egyptian signaries, hieratic concordances, group-writing vocalizations, Late Egyptian, Demotic, Earlier Egyptian treebank, SAE medical/botanical glossary, DRAT ritual catalog, Amarna cuneiform-vocalized Egyptian, Coptic lexicon, Wiktionary vocalization layer, and cross-stage etymology bridge locally, or consult the live TLA v20 Text+ LexFCS SRU endpoint one bounded query at a time:

```bash
python3 tools/ane/query_egyptian_open.py stats
python3 tools/ane/query_egyptian_open.py sign N35
python3 tools/ane/query_egyptian_open.py jsesh A1
python3 tools/ane/query_egyptian_open.py hieratic A26
python3 tools/ane/query_egyptian_open.py kilani jkn
python3 tools/ane/query_egyptian_open.py kilani --groups bU
python3 tools/ane/query_egyptian_open.py drat --language Hieratic
python3 tools/ane/query_egyptian_open.py ud pr
python3 tools/ane/query_egyptian_open.py sae kft
python3 tools/ane/query_egyptian_open.py amarna wr
python3 tools/ane/query_egyptian_open.py wiktionary gp --ipa-only
python3 tools/ane/query_egyptian_open.py databases "Thot Sign List"
python3 tools/ane/query_egyptian_open.py coptic house
python3 tools/ane/query_egyptian_open.py late pr
python3 tools/ane/query_egyptian_open.py demotic pr
python3 tools/ane/query_egyptian_open.py etym 854495
python3 tools/ane/query_tla_lexfcs.py --lemma pr --limit 10
```

**Withheld Egyptian lexica (not shipped in kaphtor):** compilations lacking clear open redistribution licenses—such as Vygus (2018) / PharaLex, Aegyptus font tables, iClassifier project exports, AKU-PAL bulk JSON, Coptic WordNet, ThotBank, Ramses-derived models, and SITH Karnak toponym scrapes—remain local-only research caches and never enter `data/`.

The name layers are described in `proper-name-and-place-authorities.md`.

## ORAEC (backbone)

**github.com/oraec/corpus_raw_data** (main branch)—the Open Richly Annotated
Egyptian Corpus, an open GitHub republication of the Thesaurus Linguae
Aegyptiae corpus data via AED/AES (Simon D. Schweitzer).

- 13,026 document JSONs (`oraec1.json` … `oraec13026.json`), ~92 MB
- **License: CC BY-SA 4.0** for corpus files (authors: TLA contributors, see
  repo README); CC0 for `mapping_oraec_trismegistos.csv`,
  `mapping_oraec_wikidata.tsv`, `collocation/`, `statistics/`
- Per-document: `oraecid`, `title`, `date[]` (named reigns/periods),
  `origplace[]`, `objecttype[]`, `bibliography`, `sentences[]`
- Per-sentence: `translation` (**German**—search with German keywords:
  Kreta not Crete, Seevölker not Sea Peoples) + `token[]` with `written_form`,
  `lemma_form`, `lemmaID`, `pos`, morphological features, some `hiero`
- Sibling repo `oraec/corpus` (gh-pages) serves stable per-text HTML at
  `https://oraec.github.io/corpus/<oraecid>.html` — cite those URLs, don't parse them
- Companion: HuggingFace `thesaurus-linguae-aegyptiae/tla-*` datasets carry the
  same data with numeric `dateNotBefore`/`dateNotAfter`

## Schema notes

Both files carry the common fields (id, language, source_corpus,
form_original, normalized, match_keys, meaning, pos, semantic_domain,
source_refs, review_status). Extensions:

- **Documents** (`egytext:doc:oraec1234`): title, period, dynasty, reign,
  date_not_before/after (coarse period ranges, negative = BCE), genre,
  objecttype (raw German), provenance, bibliography, trismegistos_id,
  sentence_count
- **Sentences** (`egytext:sent:oraec1234-s7`): document_id, oraecid,
  sentence_index, transliteration (joined written_forms), lemma_ids, pos_seq,
  translation_language (`de`/`none`), match_keys = normalized lemma forms
  (dots/brackets/digits stripped, lowercased: `Kft.w` → `kftw`)
- Sentence index file maps oraecid → sentence ids (document retrieval);
  lemma lookups go through DuckDB match_keys

Transliteration conventions: TLA Unicode Egyptological (ꜣ ꜥ ꞽ ḥ ḫ š ṯ ḏ).
Folding ꜣ→ʔ, ꜥ→ʕ, ꞽ→y, j→y lets Semitic roots scan Egyptian lemmata.

## ORAEC texts naming Keftiu or the Levant

| oraecid | Text |
|---|---|
| oraec7 | London Medical Papyrus (BM EA 10059): Keftiu Spells #32 (s163-166), #33 (s167-169) |
| oraec21 | Admonitions of Ipuwer: s99, Keftiu |
| oraec32 | Ebers portion: s107 "Keftiu beans" |
| oraec82 | Stele of Montuhotep (CG 20539): "priest of Horus-of-Keftiu" |
| oraec84 | pChester Beatty IV: Hatti/Keftiu goods list |
| oraec47 | Wenamun: Tjeker at Dor |
| oraec408 | Astarte Papyrus: Canaanite Baal-Yam myth in Egyptian |
| oraec20/710 | Annals of Amenemhat II (Mit Rahina) |
| oraec448 | Taking of Joppa |

## Gap table (not in ORAEC's open set)

| Text | In ORAEC | Edition |
|---|---|---|
| Tempest Stele of Ahmose | absent | Ritner & Moeller, JNES 73 (2014), DOI 10.1086/675069 (paywalled) |
| Annals of Thutmose III (Karnak) | absent (only pTurin Syrienfeldzug, which is not the annals) | Breasted, ARE II §§391-540 |
| Theban tomb captions (TT100 Rekhmire, TT86, TT131), Keftiu tribute scenes | absent | Davies, *Tomb of Rekh-mi-Rē* vols I-II (MetPublications) |
| Kom el-Hetan statue-base lists | absent | Cline & Stannish 2011 (open access) for the PWN V Aegean list; Edel & Görg 2005 for all five bases |
| BM EA 5647 Keftiu names | absent | Dautais & Gabolde 2025, tables 1-2; proposed Greek matches remain proposals |
| Medinet Habu Ramesses III war inscriptions | absent | Epigraphic Survey, OIP 8 + OIP 9 (ISAC official PDFs) |
| Merneptah Great Karnak Inscription + Israel Stele | absent (only literary eulogies) | Breasted, ARE III; KRI IV for the full edition |
| Papyrus Harris I (BM 9999) | absent (pHarris 500 is not pHarris I) | Breasted, ARE IV; Grandet 1994 |
| Onomasticon of Amenope | absent | Gardiner, AEO II; Herbin 1987 for the BM EA 10474 witness |
| Execration Texts (Berlin/Brussels) | absent | Sethe 1926 (Berlin); Posener 1940 (Brussels) |
| Amarna Letters | **Akkadian, not Egyptian** | the Akkadian layer (`cuneiform-corpora.md`); Moran's translation |

## Lichtheim

Lichtheim, *Ancient Egyptian Literature* vols 1–3, is the standard English
translation of many ORAEC texts, whose own translations are German. ORAEC titles
use German name forms (Thutmose→Thutmosis, Rekhmire→Rechmire).

## Comparative contact & orthography controls

- **Stratigraphic Aegyptiaca ceiling (`Phillips 2008`, Vol. 1 Ch. 7 & 19):** Stratified Egyptian scarabs reach Crete only from late Dynasty XI / early MM IA with purely decorative faces, fall into a comparative dearth during MM IB–II, and include zero inscribed Egyptian scarabs on Crete during MM IB–LM IA (`p. 134`); Canaanite scarabs begin only in MM IIB, and the MM IB–II Cretan cat-head motif lacks an established Middle Kingdom Egyptian iconographic prototype (`p. 227 n. 1232, p. 244 n. 1293`).
- **Orthography, loanword deflation & POS priors (`Schneider 2022`; `Winand 2017`):** Middle Kingdom Execration orthography uses monoconsonantals plus `w/j` *matres lectionis* with `Eg. ꜣ = Sem. /l, r/`, distinct from New Kingdom group writing (`Schneider 2022, 3–5`). Of ~350 presumed New Kingdom Semitic loans in `Hoch 1994`, Schneider reassesses only ~110 as definitely Semitic beside `≥300` likely non-Semitic loans, while `Winand 2017` (cited `Schneider 2022, 4–6`) establishes steep contact priors: `83%` nouns, `16%` verbs, `1%` function words/particles, `>40%` hapaxes, and `90%` occurring `≤8×` (with Old Nubian and Meroitic loans providing an independent pre-Coptic vocalization check alongside Amarna cuneiform).
- **Classifier vs. phonogram function classes (`Lincke & Kammerzell 2012`, Tables 1, 3–5):** Treat Egyptian "determinatives" as token-level bound classifiers (`[+meaningful, -autonomous]`) distinct from autonomous logograms, phonograms, and phonetic interpretants, separating lexical (Level-1) from proper-name/discourse referent (Level-2) classifiers.
