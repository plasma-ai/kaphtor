---
name: data/ane/oraec-coptic-etymologies
title: ORAEC Coptic Etymologies concordance
desc: "2,177 public-domain concordance rows linking Coptic Dictionary Online lemma IDs to ORAEC/TLA Earlier Egyptian (1,695) and TLA Demotic (1,827) lemma IDs; CC0 1.0."
tags: [data, ane, egyptian, coptic, etymology]
license: CC0 1.0
created: 2026-12-01T16:25:00Z
updated: 2026-12-01T16:25:00Z
---

# ORAEC Coptic Etymologies concordance

[[data/ane/_index|..]]

[[data/ane/oraec-coptic-etymologies/MANIFEST.json|MANIFEST.json]]: Licence (`CC0 1.0`), upstream GitHub commit pin (`95d6316a`), counts, and SHA-256 pin.

[[data/ane/oraec-coptic-etymologies/coptic_etymologies.jsonl|coptic_etymologies.jsonl]]: All `2,177` rows mapping `cdo_id` (Coptic Dictionary Online) to `oraec_tla_id` (`1,695` populated) and `demotic_tla_id` (`1,827` populated; `1,345` carry both).

***

Converted without loss from `oraec/coptic_etymologies` (`digitizing_coptic_etymologies_coptic_list_entries.csv`, CC0 1.0). All `2,177` `cdo_id` values join cleanly to `data/share-alike/coptic-lexicon/coptic_lemmas.jsonl`, enabling vocalized Coptic reflexes to be traced back to consonantal Earlier Egyptian and Demotic TLA lemma IDs.

```bash
uv run --no-sync python tools/ane/query_egyptian_open.py etym 854495
uv run --no-sync python tools/ane/query_egyptian_open.py etym C5
```

Public domain (`CC0 1.0`). Comparative Egyptian–Coptic reference only; never enters Linear A data or language-identification kernels.
