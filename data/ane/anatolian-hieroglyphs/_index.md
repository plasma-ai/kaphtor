---
name: data/ane/anatolian-hieroglyphs
title: Anatolian Hieroglyphs signary
desc: "Complete 583-sign Unicode 18.0.0 Anatolian (Luwian) Hieroglyphs signary (U+14400–U+14646) with visual annotations (583/583), Unicode N4282 cross-refs (96), filtered ACLT2 HLuw attestations (240), HPM 2012 mappings (282), and open Luwian/Hittite lexical readings across all 583 signs; CC BY 4.0."
tags: [data, ane, anatolian, luwian, hieroglyphs, epigraphy]
license: CC BY 4.0
created: 2026-11-30T08:15:00Z
updated: 2026-12-01T20:55:00Z
---

# Anatolian Hieroglyphs signary

[[data/ane/_index|..]]

[[data/ane/anatolian-hieroglyphs/MANIFEST.json|MANIFEST.json]]: Upstream open-license provenance (`Unicode License v3`, `MIT`, `LPPL 1.3c`, `OFL-1.1`, `CC BY 4.0`), anti-circularity policy (`merge_into_linear_a: false`), bibliography, counts, and SHA-256 file pins.

[[data/ane/anatolian-hieroglyphs/anatolian_syllabogram_hittite_terms.json|anatolian_syllabogram_hittite_terms.json]]: Open-licensed Luwian and Hittite lexical, corpus, and classification annotations for all `583` Unicode 18.0.0 Anatolian Hieroglyphic signs (`154` unique syllabic/logosyllabic, `174` pure logograms, `12` numerals/markers/catalog refs, `8` HPM 2012 / post-Laroche recoveries, `69` ACLT2-attested `L###` signs, `64` N4282 variants, and `102` undeciphered seal emblems; CC BY 4.0).

[[data/ane/anatolian-hieroglyphs/signary.json|signary.json]]: All 583 assigned code points of the Unicode 18.0.0 Anatolian Hieroglyphs block (`U+14400–U+14646`, `A001`–`A530` and lettered variants), with visual annotations (`583/583`), Laroche thematic categories (`A`–`K`, `M`), UCD annotations (`145` syllabic, `15` logosyllabic, `236` logogram, `12` numeral), restored Unicode N4282 cross-references (`96`), filtered live ACLT2 HLuw corpus attestations (`240`), HPM Signlist 2012 mappings (`282`), `pieoffice-js` aliases (`583/583`), `LuwianType` macros (`579/583`), and `chli3_verified: false` (`0/583` pending manual CHLI III audit).

***

Anatolian Hieroglyphs (Hieroglyphic Luwian) is a Late Bronze Age and Iron Age logo-syllabic writing system of Anatolia and northern Syria, used here as an isolated comparative script and typological control alongside Aegean scripts.

The signary is compiled deterministically from open-licensed upstream sources: the Unicode Standard 18.0.0 Character Database (`NamesList.txt` and `UnicodeData.txt`, Unicode License v3), Unicode N4282 cross-references, `pieoffice-js` (`src/converters/luwian.ts`, MIT License), `LuwianType` v1.3 (`luwiantype.sty`, LPPL 1.3c), ACLT2 open corpus attestations, HPM Signlist 2012, TLHdig 0.4 (CC BY 4.0), Sturtevant 1936 (Public Domain), IE-CoR v1.1 (CC BY 4.0), and open-access 2019–2025 articles, paired with `assets/fonts/NotoSansAnatolianHieroglyphs-Regular.ttf` (SIL OFL 1.1, verified to map all 583/583 code points). No copyrighted text from closed Hittite/Luwian dictionaries, Laroche (1960), Marazzi (1998), Hawkins (*CHLI* I–III, 2000/2024), or Payne (2014) is reproduced; `chli3_verified: false` (`0/583`) marks every entry awaiting manual verification against Hawkins & Weeden (2024).

```bash
uv run --no-sync python tools/ane/anatolian_hieroglyph_lookup.py A001
uv run --no-sync python tools/ane/anatolian_hieroglyph_lookup.py "*19"
uv run --no-sync python tools/ane/anatolian_hieroglyph_lookup.py --syllable pari
uv run --no-sync python tools/ane/anatolian_hieroglyph_lookup.py --logogram REX
uv run --no-sync python tools/ane/anatolian_hieroglyph_lookup.py --stats
```

Nothing here enters the Linear A corpus, lexicon, or language-identification kernels, and nothing here may be used as evidence for a Linear A sign value. The compilation is CC BY 4.0; upstream components keep their own open licenses listed in `MANIFEST.json`.
