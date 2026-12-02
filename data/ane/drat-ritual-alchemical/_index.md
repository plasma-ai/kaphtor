---
name: data/ane/drat-ritual-alchemical
title: DRAT — Database of Ritual and Alchemical Texts (Dufault 2022)
desc: "1,362 ritual, medical-magical, and alchemical recipes across 440 Hieratic, Demotic, Coptic, and Greek manuscripts from Olivier Dufault's DRAT v1 (Zenodo 5967736); CC BY 4.0."
tags: [data, ane, egyptian, ritual, alchemy, papyrology]
license: CC BY 4.0
created: 2026-12-01T17:56:18Z
updated: 2026-12-01T18:00:37Z
---

# DRAT — Database of Ritual and Alchemical Texts (Dufault 2022)

[[data/ane/_index|..]]

[[data/ane/drat-ritual-alchemical/MANIFEST.json|MANIFEST.json]]: Licence (`CC BY 4.0`), provenance, record counts, and SHA-256 pins.

[[data/ane/drat-ritual-alchemical/drat_info.json|drat_info.json]]: Upstream `Info` sheet notes and coding documentation from `DRAT.xlsx`.

[[data/ane/drat-ritual-alchemical/drat_records.jsonl|drat_records.jsonl]]: All `1,362` normalized recipe records across `440` manuscripts with dating, provenance, script/language, `century_weights`, and 16 recipe `categories`.

***

```bash
uv run --no-sync python tools/ane/query_egyptian_open.py drat --language Hieratic
uv run --no-sync python tools/ane/query_egyptian_open.py drat --category Alchemy
```

CC BY 4.0 (Olivier Dufault / Zenodo 5967736). Comparative ritual/alchemical catalog only; never enters Linear A data or language-identification kernels.
