---
name: data/linear-a/cretan-hieroglyphic
title: Cretan Hieroglyphic reference layer
desc: "Cretan Hieroglyphic reference layer: 129 CHIC signs (G-series PUA map, no .ttf), 387 inscriptions, 48 sign-value proposals (38 active across PROBABLE/CANDIDATE/SPECULATIVE), 58-entry word-level lexicon, 27 tiered translations, 40 CH–LA links, 96 syllabogram Semitic/Egyptian words, 56 Phaistos–Cretan–Egyptian picture bridges, FMV 2021 (98 signs), and 29 INSCRIBE 3D links; CC BY 4.0."
tags: [data, linear-a, cretan-hieroglyphic, aegean, epigraphy]
license: CC BY 4.0
created: 2026-12-01T00:34:57Z
updated: 2026-12-02T23:00:00Z
---

# Cretan Hieroglyphic reference layer

[[data/linear-a/_index|..]]

[[data/linear-a/cretan-hieroglyphic/MANIFEST.json|MANIFEST.json]]: Licences, source provenance, anti-circularity policy (`merge_into_linear_a: false`), summary counts, and SHA-256 pins for every file in this folder.

[[data/linear-a/cretan-hieroglyphic/cretan_hieroglyphic_ch_la_correspondences.json|cretan_hieroglyphic_ch_la_correspondences.json]]: Forty Cretan Hieroglyphic to Linear A sign correspondences with scholarly attributions and bridge provenance.

[[data/linear-a/cretan-hieroglyphic/cretan_hieroglyphic_font_map.json|cretan_hieroglyphic_font_map.json]]: Exact 148-entry CHIC `G`-series Private Use Area codepoint table (`U+F20E0–U+F21B7`, including `G301–G604` fractions/stiktograms and clay `.1` variants; no `.ttf` binary is redistributed).

[[data/linear-a/cretan-hieroglyphic/cretan_hieroglyphic_inscriptions.json|cretan_hieroglyphic_inscriptions.json]]: Structured catalogue of 387 CHIC inscriptions with findspots, support classes, and sign sequences.

[[data/linear-a/cretan-hieroglyphic/cretan_hieroglyphic_lexicon.json|cretan_hieroglyphic_lexicon.json]]: Word-level Cretan Hieroglyphic lexicon modeled directly after Linear A `lexicon.json` (`58` entries: `1` tier 3 `PROBABLE`, `7` tier 2 `CANDIDATE`, `44` tier 1 `SPECULATIVE`, `6` tier 0 `UNASSIGNED` controls) with auto-populated corpus attestations, `DULAT`/ANE primary-source cognates, Linear A parallels, and explicit symmetric 5-family rivals.

[[data/linear-a/cretan-hieroglyphic/cretan_hieroglyphic_missing_sound_values.json|cretan_hieroglyphic_missing_sound_values.json]]: Complete 52-value Linear A syllabary coverage map for Cretan Hieroglyphic (14 verified `Expanded-14`, active `SPECULATIVE` hypotheses, missing values ranked by Linear A corpus frequency, Full-48 hub stress-test notes, `Exp18` domino pass, Ventris consonant-skeleton grid notes, and hard-stone vs. soft-steatite seal stratigraphy).

[[data/linear-a/cretan-hieroglyphic/cretan_hieroglyphic_objects.json|cretan_hieroglyphic_objects.json]]: Object-level metadata container linked to CHIC inscription records.

[[data/linear-a/cretan-hieroglyphic/cretan_hieroglyphic_sign_values.json|cretan_hieroglyphic_sign_values.json]]: Forty-eight comparative phonetic/logographic value proposals for Cretan Hieroglyphic signs (`4` PROBABLE, `10` CANDIDATE including `047=ka` and `073=ku`, `24` SPECULATIVE including hub-proof cross-media & Ventris C-grid leads and two values entered on readings, `070=na` and word-final `061=-t`, `10` REJECTED; `38` active), plus comparative starred-logogram candidates and CHIC contextual accounting classes.

[[data/linear-a/cretan-hieroglyphic/cretan_hieroglyphic_signs.index.json|cretan_hieroglyphic_signs.index.json]]: Compact lookup index over all 129 Cretan Hieroglyphic sign records.

[[data/linear-a/cretan-hieroglyphic/cretan_hieroglyphic_signs.json|cretan_hieroglyphic_signs.json]]: Full 129-sign Cretan Hieroglyphic signary (`CH_001`–`CH_309`), with CHIC p. 17 verified visual labels, exact `G`-series PUA codepoints, corpus frequency and positional statistics, Linear A correspondences, Phaistos Disc bridge comparanda, and starred-logogram comparative/contextual notes.

[[data/linear-a/cretan-hieroglyphic/cretan_hieroglyphic_source_manifest.json|cretan_hieroglyphic_source_manifest.json]]: Source provenance manifest recording primary editions, secondary sign-list tables, and source-blocked items.

[[data/linear-a/cretan-hieroglyphic/cretan_hieroglyphic_translations.json|cretan_hieroglyphic_translations.json]]: Strictly tiered Cretan Hieroglyphic reading and translation ledger (`27` entries: `1` tier 3 `PROBABLE`, `10` tier 2 `CANDIDATE`, `16` tier 1 `SPECULATIVE`) using Linear A's ascending tier convention.

[[data/linear-a/cretan-hieroglyphic/cretan_syllabogram_semitic_egyptian_words.json|cretan_syllabogram_semitic_egyptian_words.json]]: Reviewed Semitic, Unikemet 18.0.0 Egyptian, and Kilani (2019) vocalized picture-words for all 96 Cretan Hieroglyphic syllabograms (`001–096`; `86` pictured/unsure + `10` abstract/merged/note-only; permutation `chance` panel included), synced with Expanded-14 promotions `047=ka` and `073=ku` and CFM 2024 Table 7.2 identifications.

[[data/linear-a/cretan-hieroglyphic/fmv2021_signlist.json|fmv2021_signlist.json]]: Ferrara, Montecchi & Valério (2021) 98-sign Cretan Hieroglyphic sign inventory and concordance.

[[data/linear-a/cretan-hieroglyphic/inscribe_3d_models.json|inscribe_3d_models.json]]: Pointer index of 29 ERC INSCRIBE (University of Bologna) Cretan Hieroglyphic 3D web viewer URLs; links only, no meshes redistributed.

[[data/linear-a/cretan-hieroglyphic/phaistos_cretan_egyptian_sign_bridge.json|phaistos_cretan_egyptian_sign_bridge.json]]: Fifty-six cross-script pictographic bridges linking Phaistos Disc, Cretan Hieroglyphic, and Unikemet 18.0.0 Egyptian hieroglyphs with Kilani (2019) vocalized Late Bronze Age / Coptic parallels.

***

```bash
uv run tools/linear_a/cretan_hieroglyphic_lookup.py --list
uv run tools/linear_a/cretan_hieroglyphic_lookup.py CH_042
uv run tools/linear_a/cretan_hieroglyphic_lookup.py --target-system "Phaistos Disc"
uv run tools/linear_a/cretan_hieroglyphic_lookup.py --completion-audit
uv run tools/linear_a/cretan_hieroglyphic_lookup.py --missing-sounds missing
```
