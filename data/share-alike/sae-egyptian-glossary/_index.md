---
name: data/share-alike/sae-egyptian-glossary
title: SAE Leipzig — Science in Ancient Egypt Glossary
desc: "178 scholarly German glossary articles on Ancient Egyptian medical, botanical, mineral, and metrological terminology from SAW Leipzig Science in Ancient Egypt; CC BY-SA 4.0."
tags: [data, share-alike, egyptian, medicine, botany, lexicon]
license: CC BY-SA 4.0
created: 2026-12-01T17:56:18Z
updated: 2026-12-01T17:56:18Z
---

# SAE Leipzig — Science in Ancient Egypt Glossary

[[data/share-alike/_index|..]]

[[data/share-alike/sae-egyptian-glossary/MANIFEST.json|MANIFEST.json]]: Licence (`CC BY-SA 4.0`), provenance, record counts, and SHA-256 pins.

[[data/share-alike/sae-egyptian-glossary/sae_glossary.jsonl|sae_glossary.jsonl]]: All `178` clean `#content-core` glossary articles with Erman–Grapow `wb_refs`, `medwb_refs`, `brugsch_wb_refs`, `tla_ids`, validated `gardiner_mentions`, `cited_authorities`, and `referenced_by`.

***

```bash
uv run --no-sync python tools/ane/query_egyptian_open.py sae Rizinus
uv run --no-sync python tools/ane/query_egyptian_open.py sae kꜣkꜣ
```

CC BY-SA 4.0 (Sächsische Akademie der Wissenschaften zu Leipzig). Comparative Egyptian lexicographical reference only; never enters Linear A data or language-identification kernels.
