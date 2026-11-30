---
name: data/share-alike/bonus-scriba
title: BONUS_SCRIBA Hittite & Luwian hieroglyphic seal names
desc: "1,350 Hittite and Luwian personal-name attestations (622 distinct personal owners; 12 upstream blank rows skipped and 21 citation-continuation rows merged) from Late Bronze Age hieroglyphic seal impressions (Boğazköy-Ḫattuša Nişantepe, Ugarit, Emar, peripheral Anatolia) digitized in Shai Gordin's BONUS_SCRIBA dataset, CC BY-SA 3.0."
tags: [data, share-alike, anatolian, luwian, hittite, seals, onomastics]
license: CC BY-SA 3.0
created: 2026-11-30T08:35:00Z
updated: 2026-11-30T09:00:00Z
---

# BONUS_SCRIBA Hittite & Luwian hieroglyphic seal names

[[data/share-alike/_index|..]]

[[data/share-alike/bonus-scriba/MANIFEST.json|MANIFEST.json]]: Licence (`CC BY-SA 3.0`), upstream URL (`DigitalPasts/BONUS_SCRIBA`), anti-circularity policy (`merge_into_linear_a: false`), bibliography, counts, and SHA-256 pin for `names_in_seals.json`.

[[data/share-alike/bonus-scriba/names_in_seals.json|names_in_seals.json]]: All 1,350 seal-name attestations (`622` distinct personal owners, `82` explicit hieroglyphic readings, `1,089` primary titles, `848` Nişantepe bullae) with 12 upstream blank separator rows removed, 21 citation-continuation rows merged onto preceding seals, ditto-blank owner names resolved into `owner_name`, and anonymous Tabarna formula (`Na4 KISIB`) and upstream duplicate blocks flagged explicitly.

***

```bash
uv run --no-sync python tools/ane/query_anatolian_open.py seals --with-reading
uv run --no-sync python tools/ane/query_anatolian_open.py seals SCRIBA --json
```

Source: Shai Gordin (`DigitalPasts/BONUS_SCRIBA`, `Names_in_seals.csv`), CC BY-SA 3.0. Anything derived from this dataset carries the same share-alike terms. Never enters Linear A data or kernels.
