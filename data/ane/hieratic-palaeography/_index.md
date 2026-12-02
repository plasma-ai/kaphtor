---
name: data/ane/hieratic-palaeography
title: Hieratische Paläographie DB (Möller 1909–36)
desc: "2,065 Egyptian hieratic sign entries and 937 Möller–Gardiner–Unicode–JSesh–IFAO–Thot Sign List concordance rows from the University of Tsukuba Hieratische Paläographie DB (zero images); CC BY 4.0."
tags: [data, ane, egyptian, hieratic, palaeography, epigraphy]
license: CC BY 4.0
created: 2026-12-01T16:42:00Z
updated: 2026-12-01T16:42:00Z
---

# Hieratische Paläographie DB (Möller 1909–36)

[[data/ane/_index|..]]

[[data/ane/hieratic-palaeography/MANIFEST.json|MANIFEST.json]]: Licence (`CC BY 4.0`), source URL, counts, and SHA-256 pins.

[[data/ane/hieratic-palaeography/hpdb_correspondence.jsonl|hpdb_correspondence.jsonl]]: `937` concordance rows mapping `moller_no` to `gardiner_no`, `unicode_cp` (`636`), `jsesh`, `mdc`, `hieroglyphica`, `ifao`, `wikidata_id`, `tsl_id` (`42` Thot Sign List IDs), and visual descriptions.

[[data/ane/hieratic-palaeography/hpdb_items.jsonl|hpdb_items.jsonl]]: `2,065` hieratic index items from Georg Möller's *Hieratische Paläographie* vols. 1–3 (metadata and IIIF manifest pointers only; zero images redistributed).

***

```bash
uv run --no-sync python tools/ane/query_egyptian_open.py hieratic A26
uv run --no-sync python tools/ane/query_egyptian_open.py hieratic --moller 1
```

CC BY 4.0 (University of Tsukuba). Comparative Egyptian hieratic paleography reference only; never enters Linear A data or language-identification kernels.
