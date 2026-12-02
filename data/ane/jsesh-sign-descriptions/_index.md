---
name: data/ane/jsesh-sign-descriptions
title: JSesh Egyptian Hieroglyph Sign Descriptions
desc: "6,800 Egyptian hieroglyph sign descriptions parsed from Serge Rosmorduc's JSesh signs_description.xml (1,667 with phonetic/ideographic values, 6,686 with visual tags, 2,797 with variant links); CC BY 4.0."
tags: [data, ane, egyptian, hieroglyphs, jsesh, epigraphy]
license: CC BY 4.0
created: 2026-12-01T16:42:00Z
updated: 2026-12-01T16:42:00Z
---

# JSesh Egyptian Hieroglyph Sign Descriptions

[[data/ane/_index|..]]

[[data/ane/jsesh-sign-descriptions/MANIFEST.json|MANIFEST.json]]: Licence (`CC BY 4.0`, explicitly declared in `rosmord/jsesh` `README.md`), commit pin (`99e9732c`), counts, and SHA-256 pin.

[[data/ane/jsesh-sign-descriptions/jsesh_signs.jsonl|jsesh_signs.jsonl]]: All `6,800` sign records with `values` (`transliteration`, `type`, `use`), `descriptions`, `determinatives`, `variants`, `contains`, and `tags`.

***

```bash
uv run --no-sync python tools/ane/query_egyptian_open.py jsesh A1
uv run --no-sync python tools/ane/query_egyptian_open.py jsesh --tag foreigner
```

CC BY 4.0 (Serge Rosmorduc / JSesh). Comparative Egyptian sign metadata only; never enters Linear A data or language-identification kernels.
