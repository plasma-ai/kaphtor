---
name: data/ane/anatolian-hieroglyphs
title: Anatolian Hieroglyphs signary
desc: "Complete 583-sign Unicode 18.0.0 Anatolian (Luwian) Hieroglyphs signary (U+14400–U+14646) with Laroche/Hawkins/Herbordt A-numbers, thematic categories, UCD syllabic/logosyllabic/logographic annotations, pieoffice-js aliases, and LuwianType macro cross-references; CC BY 4.0."
tags: [data, ane, anatolian, luwian, hieroglyphs, epigraphy]
license: CC BY 4.0
created: 2026-11-30T08:15:00Z
updated: 2026-11-30T08:15:00Z
---

# Anatolian Hieroglyphs signary

[[data/ane/_index|..]]

[[data/ane/anatolian-hieroglyphs/MANIFEST.json|MANIFEST.json]]: Upstream open-license provenance (`Unicode License v3`, `MIT`, `LPPL 1.3c`, `OFL-1.1`), anti-circularity policy (`merge_into_linear_a: false`), bibliography, counts, and SHA-256 file pins.

[[data/ane/anatolian-hieroglyphs/signary.json|signary.json]]: All 583 assigned code points of the Unicode 18.0.0 Anatolian Hieroglyphs block (`U+14400–U+14646`, `A001`–`A530` and lettered variants), with Laroche thematic categories (`A`–`K`, `M`), UCD annotations (`145` syllabic, `15` logosyllabic, `236` logogram, `12` numeral), `pieoffice-js` transliteration aliases (`583/583`), `LuwianType` LaTeX macro cross-references (`579/583`), and `chli3_verified` audit flags.

***

Anatolian Hieroglyphs (Hieroglyphic Luwian) is a Late Bronze Age and Iron Age logo-syllabic writing system of Anatolia and northern Syria, used here as an isolated comparative script and typological control alongside Aegean scripts.

The signary is compiled deterministically from open-licensed upstream sources: the Unicode Standard 18.0.0 Character Database (`NamesList.txt` and `UnicodeData.txt`, Unicode License v3), `pieoffice-js` (`src/converters/luwian.ts`, MIT License), and `LuwianType` v1.3 (`luwiantype.sty`, LPPL 1.3c), paired with `assets/fonts/NotoSansAnatolianHieroglyphs-Regular.ttf` (SIL OFL 1.1, verified to map all 583/583 code points). No copyrighted text from Laroche (1960), Marazzi (1998), Hawkins (*CHLI* I–III, 2000/2024), or Payne (2014) is reproduced; `chli3_verified: false` marks every entry awaiting manual verification against Hawkins & Weeden (2024).

```bash
uv run --no-sync python tools/ane/anatolian_hieroglyph_lookup.py A001
uv run --no-sync python tools/ane/anatolian_hieroglyph_lookup.py "*19"
uv run --no-sync python tools/ane/anatolian_hieroglyph_lookup.py --syllable pari
uv run --no-sync python tools/ane/anatolian_hieroglyph_lookup.py --logogram REX
uv run --no-sync python tools/ane/anatolian_hieroglyph_lookup.py --stats
```

Nothing here enters the Linear A corpus, lexicon, or language-identification kernels, and nothing here may be used as evidence for a Linear A sign value. The compilation is CC BY 4.0; upstream components keep their own open licenses listed in `MANIFEST.json`.
