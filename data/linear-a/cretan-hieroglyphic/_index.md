---
name: data/linear-a/cretan-hieroglyphic
title: Cretan Hieroglyphic reference layer
desc: "Cretan Hieroglyphic reference layer: 129 CHIC signs (G-series PUA map, no .ttf), 397 inscriptions (331 CHIC + 64 post-CHIC + Archanes + Arkalochori), 397-object physical-support/SNA table, 92 sign values of 96 signs tracked (91.4% LA token coverage), 309-entry lexicon, 284 translations, 66 CH–LA links (Del Freo 2023 tiered), 105-row CH–LA regional sign matrix (10 corpora), 96 syllabogram words, 56 Phaistos–CH–Egyptian bridges, FMV 2021 (98 signs), and 31 INSCRIBE 3D links; CC BY 4.0."
tags: [data, linear-a, cretan-hieroglyphic, aegean, epigraphy]
license: CC BY 4.0
created: 2026-12-01T00:34:57Z
updated: 2026-12-31T18:10:00Z
---

# Cretan Hieroglyphic reference layer

[[data/linear-a/_index|..]]

[[data/linear-a/cretan-hieroglyphic/MANIFEST.json|MANIFEST.json]]: Licences, source provenance, anti-circularity policy (`merge_into_linear_a: false`), summary counts, and SHA-256 pins for every file in this folder.

[[data/linear-a/cretan-hieroglyphic/cretan_hieroglyphic_ch_la_correspondences.json|cretan_hieroglyphic_ch_la_correspondences.json]]: Sixty-six Cretan Hieroglyphic to Linear A/B sign correspondences with scholarly attributions, bridge provenance, and Del Freo (2023) Linear A reliability-tier annotations (`DF-T1`/`DF-T2`/`DF-T3`/`DF-AOnly`/`DF-UnLB`) and active-core guardrail summary.

[[data/linear-a/cretan-hieroglyphic/cretan_hieroglyphic_chic_italics.json|cretan_hieroglyphic_chic_italics.json]]: The 219 sign and logogram numbers CHIC prints in italics, as doubtful (CHIC, p. 61), on 160 faces of 122 records, keyed by record and face as in the inscriptions file; `013#2` is the second 013 of a face.

[[data/linear-a/cretan-hieroglyphic/cretan_hieroglyphic_font_map.json|cretan_hieroglyphic_font_map.json]]: Exact 148-entry CHIC `G`-series Private Use Area codepoint table (`U+F20E0–U+F21B7`, including `G301–G604` fractions/stiktograms and clay `.1` variants; no `.ttf` binary is redistributed).

[[data/linear-a/cretan-hieroglyphic/cretan_hieroglyphic_inscriptions.json|cretan_hieroglyphic_inscriptions.json]]: Structured catalogue of 397 inscriptions (331 CHIC + 64 post-CHIC including the Petras archive and cemetery seals verified against `MoDIA 21`, Malia Sector Pi `MA_V_Yb_004`, Mt. Vrysinas prism, Mt. Juktas cushion seal, Katalimata Chamaizi vase, Knossos Bougada Metochi, and Palaikastro Seal 484 + Archanes formula and Arkalochori axe) with findspots, support classes, sign sequences, and Jasink/Civitillo/Notti/Santamaría 2025 apparatus notes. `date` is CHIC's: a plain date is by find context, `?` marks a likely one, and square brackets a date by style; CHIC gives no style date for seals (CHIC, p. 33). The Petras archive is dated `MM IIB` after Tsipopoulou and Hallager (2010, 26). `attested` gives `75` seals their date by style, `71` after Yule (1980), `CHIC_205`, `206` and `313` after Jasink (2011) and `CR_S_1_1_007` after Civitillo (2024b), with the page, and Yule's group where there is one.

[[data/linear-a/cretan-hieroglyphic/cretan_hieroglyphic_lexicon.json|cretan_hieroglyphic_lexicon.json]]: Word-level Cretan Hieroglyphic lexicon modeled directly after Linear A `lexicon.json` (`309` entries: `1` tier 3 `PROBABLE`, `7` tier 2 `CANDIDATE`, `292` tier 1 `SPECULATIVE`, `9` tier 0 `UNASSIGNED` controls) with corpus attestations, `DULAT`/ANE primary-source cognates, Linear A parallels, and explicit symmetric multi-family rivals.

[[data/linear-a/cretan-hieroglyphic/cretan_hieroglyphic_missing_sound_values.json|cretan_hieroglyphic_missing_sound_values.json]]: Complete 52-value Linear A syllabary coverage map for Cretan Hieroglyphic (`17` core `47.4%` strict / `47.4%` coarse + `25` speculative = `42/52` values covering `91.4%` of Linear A token mass; `10` missing values), tracking full-syllabary hub stress-tests, 5-vowel and 3-vowel archiphonemic calibrations, Ventris consonant-skeleton grids, and hard-stone vs. soft-steatite seal stratigraphy.

[[data/linear-a/cretan-hieroglyphic/cretan_hieroglyphic_objects.json|cretan_hieroglyphic_objects.json]]: Structured 397-object physical-support, semiotic, and social-network metadata table integrating Civitillo (2023) 8-class support taxonomy, Santamaría (2025) 109-prism lux-calibrated readability and color SNA dataset, Anastasiadou (2025) 3-group glyptic stratigraphy (`MSG`/`HDG`/`MWS`), and Ferrara & Weingarten (2022) visual-tinkering and Petschaft dossiers, plus `16` isolated-sign Petschafte and `4` non-statistical watchlist comparanda.

[[data/linear-a/cretan-hieroglyphic/cretan_hieroglyphic_sign_values.json|cretan_hieroglyphic_sign_values.json]]: Ninety-six tracked Cretan Hieroglyphic signs (`92` active comparative phonetic/logographic values: `7` PROBABLE including `031=re`, `038=ja`, `077=ru`, `10` CANDIDATE including two-valued `005=ṯ/z`, `013=ra`, `025=te`, `034=su`, `039=di`, `047=ka`, `054=ma`, `056=du`, `073=ku`, `75` SPECULATIVE including `001=mu`, `003=mu`, `004=a`, `007=mi`, `010=wi`, `014=ḥi`, `015=u`, `017=ḫu`, `018=ka`, `022=a`, `026=se`, `027=da`, `030=te`, `033=da`, `035=su`, `036=pe`, `043=qa`, `044=mu`, `045=sa`, `046=na`, `048=qa`, `051=pa`, `055=ma`, `058=tu`, `059=ka`, `060=ta`, `062=je`, `063=me`, `064=pa`, `065=ma`, `067=i`, `068=i`, `071=ḥa`, `076=ze`, `078=ṣi`, `079=i`, `080=na`, `081=sa`, `082=nu`, `083=nu`, `084=sa`, `085=wa`, `086=i`, `087=na`, `088=ju`, `089=da`, `090=ri`, `093=ta`, `094=e`, `096=ri`; plus `4` without a sound value: word divider `066`, numbers `074` and `075`, and `091`), each sign opening with its value or `unassigned`, its alternate, rival, and rejected values below, and for `89` signs a `logogram`, the sign's real-world referent, with the word for it where one is known, with its sources; `first_attestation` gives the earliest dated record of `92` signs (all but `048`, `091`, `093` and `094`), with a range where the date has only limits, and `earlier_possible` for an older record whose sign is in doubt or whose date is by style alone; plus comparative dual-use logograms, Del Freo (2023) backward-projection guardrails, and CHIC contextual accounting classes.

[[data/linear-a/cretan-hieroglyphic/cretan_hieroglyphic_signs.json|cretan_hieroglyphic_signs.json]]: Full 129-sign Cretan Hieroglyphic signary (`CH_001`–`CH_309`), with CHIC 1996 *Planches des signes* verified visual labels (`36/36` active signs audited), exact `G`-series PUA codepoints, corpus frequency and positional statistics, Linear A correspondences, Phaistos Disc bridge comparanda, and starred-logogram comparative/contextual notes.

[[data/linear-a/cretan-hieroglyphic/cretan_hieroglyphic_source_manifest.json|cretan_hieroglyphic_source_manifest.json]]: Source provenance manifest recording primary editions, secondary sign-list tables, the Woudhuizen (1997) Bee-Sign attribution correction, public bibliographic DOIs/locators (`51` registry entries), and source-blocked items.

[[data/linear-a/cretan-hieroglyphic/cretan_hieroglyphic_translations.json|cretan_hieroglyphic_translations.json]]: Strictly tiered Cretan Hieroglyphic reading and translation ledger (`284` entries: `10` tier 3 `PROBABLE`, `16` tier 2 `CANDIDATE`, `258` tier 1 `SPECULATIVE`) using Linear A's ascending tier convention.

[[data/linear-a/cretan-hieroglyphic/cretan_regional_sign_matrix.json|cretan_regional_sign_matrix.json]]: Zero-redundancy `105`-row cross-regional CH↔LA sign-presence and media-stratigraphy matrix across `10` Cretan corpora (`5` CH + `5` LA), linking canonical foreign keys (`sign-registry.json`, `cretan_hieroglyphic_signs.json`, `cretan_hieroglyphic_ch_la_correspondences.json`) under Melchert's (2027, Table 2.4) 4-class local-repertoire taxonomy (`11` pan-Cretan anchors, `23` local adaptations, `32` regional/graphic-phonetic splits, `39` restricted) and Marazzi's (2027, §2.3 & Plate 3.VIII) synchronic ductus stratigraphy (`37/43` shared rows in synchronic coexistence).

[[data/linear-a/cretan-hieroglyphic/cretan_syllabogram_semitic_egyptian_words.json|cretan_syllabogram_semitic_egyptian_words.json]]: Reviewed Semitic, Unikemet 18.0.0 Egyptian, and Kilani (2019) vocalized picture-words for all 96 Cretan Hieroglyphic syllabograms (`001–096`; `86` pictured/unsure + `10` abstract/merged/note-only; permutation `chance` panel included), synced with Expanded-14 promotions `047=ka` and `073=ku` and CFM 2024 Table 7.2 identifications. Each label names the picture its words were chosen for; for some signs, `012`, `046` and `055` among them, that picture differs from the one in `cretan_hieroglyphic_sign_values.json`.

[[data/linear-a/cretan-hieroglyphic/fmv2021_signlist.json|fmv2021_signlist.json]]: Ferrara, Montecchi & Valério (2021) 98-sign Cretan Hieroglyphic sign inventory and concordance.

[[data/linear-a/cretan-hieroglyphic/inscribe_3d_models.json|inscribe_3d_models.json]]: Pointer index of 31 ERC INSCRIBE (University of Bologna) Cretan Hieroglyphic 3D web viewer URLs (including `CMS V 025b` and `CMS V Suppl. IB 310`), Ravanelli et al. (2022, 2025) focus-stacked macro-photogrammetry metrology standards, and `MUSINT II` / `DBAS-CHS` cross-links; links only, no meshes redistributed.

[[data/linear-a/cretan-hieroglyphic/phaistos_cretan_egyptian_anatolian_sign_bridge.json|phaistos_cretan_egyptian_anatolian_sign_bridge.json]]: Fifty-six cross-script pictographic bridges linking Phaistos Disc, Cretan Hieroglyphic, and Unikemet 18.0.0 Egyptian hieroglyphs with Kilani (2019) vocalized Late Bronze Age / Coptic parallels; each bridge also has an `anatolian` field for the Anatolian Hieroglyphic signs that depict its subject (a striding man, an ox head, a bee, a hafted axe, a ship), where concordances with that script are recorded.

***

```bash
uv run tools/linear_a/cretan_hieroglyphic_lookup.py --list
uv run tools/linear_a/cretan_hieroglyphic_lookup.py CH_042
uv run tools/linear_a/cretan_hieroglyphic_lookup.py --target-system "Phaistos Disc"
uv run tools/linear_a/cretan_hieroglyphic_lookup.py --completion-audit
uv run tools/linear_a/cretan_hieroglyphic_lookup.py --missing-sounds missing
```
