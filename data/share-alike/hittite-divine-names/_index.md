---
name: data/share-alike/hittite-divine-names
title: Hittite Divine Names (Cammarosano 2018, v0.2)
desc: "Michele Cammarosano's Hittite Divine Names v0.2 (1,176 general-list divine names and 4,382 cuneiform attestation rows with epithets and reading correspondences); CC BY-SA 4.0."
tags: [data, share-alike, anatolian, hittite, theonyms, religion, onomastics]
license: CC BY-SA 4.0
created: 2026-11-30T17:32:44Z
updated: 2026-11-30T17:32:44Z
---

# Hittite Divine Names (Cammarosano 2018, v0.2)

[[data/share-alike/_index|..]]

[[data/share-alike/hittite-divine-names/MANIFEST.json|MANIFEST.json]]: Licence (`CC BY-SA 4.0`), source OSF/Cuneiform Titbits URLs, anti-circularity policy (`merge_into_linear_a: false`), counts, and SHA-256 pins.

[[data/share-alike/hittite-divine-names/hdn_attestations.jsonl|hdn_attestations.jsonl]]: All `4,382` cuneiform attestation rows across `769` normalized divine names with epithets, tablet citations, and writing type.

[[data/share-alike/hittite-divine-names/hdn_list.jsonl|hdn_list.jsonl]]: All `1,176` General List divine-name rows (`phon: 1,012`, `sum: 106`, `akk: 58`) with determinatives, secondary-form links, reading correspondences, normalized `match_keys`, and joined attestation counts.

***

```bash
uv run --no-sync python tools/ane/query_anatolian_open.py hdn Tarhunt
uv run --no-sync python tools/ane/query_anatolian_open.py hdn --attestations Išḫara
```

CC BY-SA 4.0 (Cammarosano 2018, `https://osf.io/ghazk/`). Comparative Anatolian onomastic reference only; never enters Linear A data or language-identification kernels.
