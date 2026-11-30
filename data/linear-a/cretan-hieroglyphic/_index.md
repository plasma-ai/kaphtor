---
name: data/linear-a/cretan-hieroglyphic
title: Cretan Hieroglyphic reference layer
desc: "Cretan Hieroglyphic reference layer: 129 CHIC signs with verified p. 17 visual labels, exact CHIC G-series PUA mappings (U+F20E0–U+F21B7, 148-entry font map, no .ttf binary), 387 CHIC inscriptions, 40 CH–Linear A correspondences, FMV 2021 sign list (98 signs), and 29 ERC INSCRIBE 3D viewer links; CC BY 4.0."
tags: [data, linear-a, cretan-hieroglyphic, aegean, epigraphy]
license: CC BY 4.0
created: 2026-11-30T18:12:09Z
updated: 2026-11-30T18:12:09Z
---

# Cretan Hieroglyphic reference layer

[[data/linear-a/_index|..]]

[[data/linear-a/cretan-hieroglyphic/MANIFEST.json|MANIFEST.json]]: Licences, source provenance, anti-circularity policy (`merge_into_linear_a: false`), summary counts, and SHA-256 pins for every file in this folder.

[[data/linear-a/cretan-hieroglyphic/cretan_hieroglyphic_ch_la_correspondences.json|cretan_hieroglyphic_ch_la_correspondences.json]]: Forty Cretan Hieroglyphic to Linear A sign correspondences with scholarly attributions and bridge provenance.

[[data/linear-a/cretan-hieroglyphic/cretan_hieroglyphic_font_map.json|cretan_hieroglyphic_font_map.json]]: Exact 148-entry CHIC `G`-series Private Use Area codepoint table (`U+F20E0–U+F21B7`, including `G301–G604` fractions/stiktograms and clay `.1` variants; no `.ttf` binary is redistributed).

[[data/linear-a/cretan-hieroglyphic/cretan_hieroglyphic_inscriptions.json|cretan_hieroglyphic_inscriptions.json]]: Structured catalogue of 387 CHIC inscriptions with findspots, support classes, and sign sequences.

[[data/linear-a/cretan-hieroglyphic/cretan_hieroglyphic_objects.json|cretan_hieroglyphic_objects.json]]: Object-level metadata container linked to CHIC inscription records.

[[data/linear-a/cretan-hieroglyphic/cretan_hieroglyphic_sign_values.json|cretan_hieroglyphic_sign_values.json]]: Forty comparative phonetic/logographic value proposals for Cretan Hieroglyphic signs with explicit scholarly status.

[[data/linear-a/cretan-hieroglyphic/cretan_hieroglyphic_signs.index.json|cretan_hieroglyphic_signs.index.json]]: Compact lookup index over all 129 Cretan Hieroglyphic sign records.

[[data/linear-a/cretan-hieroglyphic/cretan_hieroglyphic_signs.json|cretan_hieroglyphic_signs.json]]: Full 129-sign Cretan Hieroglyphic signary (`CH_001`–`CH_309`), with CHIC p. 17 verified visual labels, exact `G`-series PUA codepoints, corpus frequency and positional statistics, Linear A correspondences, and Phaistos Disc bridge comparanda.

[[data/linear-a/cretan-hieroglyphic/cretan_hieroglyphic_source_manifest.json|cretan_hieroglyphic_source_manifest.json]]: Source provenance manifest recording primary editions, secondary sign-list tables, and source-blocked items.

[[data/linear-a/cretan-hieroglyphic/fmv2021_signlist.json|fmv2021_signlist.json]]: Ferrara, Montecchi & Valério (2021) 98-sign Cretan Hieroglyphic sign inventory and concordance.

[[data/linear-a/cretan-hieroglyphic/inscribe_3d_models.json|inscribe_3d_models.json]]: Pointer index of 29 ERC INSCRIBE (University of Bologna) Cretan Hieroglyphic 3D web viewer URLs; links only, no meshes redistributed.

***

```bash
uv run tools/linear_a/cretan_hieroglyphic_lookup.py --list
uv run tools/linear_a/cretan_hieroglyphic_lookup.py CH_042
uv run tools/linear_a/cretan_hieroglyphic_lookup.py --target-system "Phaistos Disc"
uv run tools/linear_a/cretan_hieroglyphic_lookup.py --completion-audit
```
