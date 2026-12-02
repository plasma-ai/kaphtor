---
name: data/share-alike/amarna-cuneiform-egyptian
title: ORACC Amarna Cuneiform-Vocalized Egyptian & EA 014
desc: "16 deduplicated egy*-tagged cuneiform-vocalized Egyptian tokens (8 lemmas) across ORACC aemw/amarna & aemw/myamarna plus all 1,552 line-indexed tokens of EA 014 (P271097); CC BY-SA 3.0."
tags: [data, share-alike, egyptian, amarna, cuneiform, vocalization]
license: CC BY-SA 3.0
created: 2026-12-01T17:56:18Z
updated: 2026-12-01T17:56:18Z
---

# ORACC Amarna Cuneiform-Vocalized Egyptian & EA 014

[[data/share-alike/_index|..]]

[[data/share-alike/amarna-cuneiform-egyptian/MANIFEST.json|MANIFEST.json]]: Licence (`CC BY-SA 3.0`), provenance, record counts, and SHA-256 pins.

[[data/share-alike/amarna-cuneiform-egyptian/amarna_egy_tagged_tokens.jsonl|amarna_egy_tagged_tokens.jsonl]]: All `16` deduplicated `egy-020` cuneiform-vocalized Egyptian tokens across Amarna letters with `ref`, `line_label`, and `source_projects`.

[[data/share-alike/amarna-cuneiform-egyptian/ea014_tokens.jsonl|ea014_tokens.jsonl]]: All `1,552` line-indexed tokens of Amenhotep IV's Egyptian gift inventory `EA 014` (`P271097`, from `aemw/myamarna`), including `406` unlemmatized tokens.

***

```bash
uv run --no-sync python tools/ane/query_egyptian_open.py amarna wr
uv run --no-sync python tools/ane/query_egyptian_open.py amarna --ea014 --unlemmatized --limit 10
```

CC BY-SA 3.0 (ORACC aemw/amarna & aemw/myamarna). Comparative cuneiform-vocalized Egyptian slice only; never enters Linear A data or language-identification kernels.
