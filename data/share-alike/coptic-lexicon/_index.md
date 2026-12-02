---
name: data/share-alike/coptic-lexicon
title: Comprehensive Coptic Lexicon v1.2 (KELLIA / CDO)
desc: "11,283 vocalized Coptic lexical entries from the Comprehensive Coptic Lexicon v1.2 (BBAW / DDGLC / KELLIA, Refubium DOI 10.17169/refubium-27566) with dialectal forms, multilingual glosses, and 2,177 joined ORAEC/TLA Earlier Egyptian and Demotic lemma links; CC BY-SA 4.0."
tags: [data, share-alike, egyptian, coptic, lexicon]
license: CC BY-SA 4.0
created: 2026-12-01T16:25:00Z
updated: 2026-12-01T16:25:00Z
---

# Comprehensive Coptic Lexicon v1.2 (KELLIA / CDO)

[[data/share-alike/_index|..]]

[[data/share-alike/coptic-lexicon/MANIFEST.json|MANIFEST.json]]: Licence (`CC BY-SA 4.0`), Refubium DOI (`10.17169/refubium-27566`), KELLIA GitHub commit pin (`f365e2d2`), counts, and SHA-256 pin.

[[data/share-alike/coptic-lexicon/coptic_lemmas.jsonl|coptic_lemmas.jsonl]]: All `11,283` TEI lexical entries parsed from `Comprehensive_Coptic_Lexicon-v1.2-2020.xml` (`3,382` carrying TEI `<etym>` nodes), each with dialectal orthographies (`S`, `B`, `A`, `L`, `F`, `Ak`, etc.), English/German/French translations, and `2,177` joined `oraec_tla_id` / `demotic_tla_id` links from `data/ane/oraec-coptic-etymologies/` (`CC0 1.0`).

***

Provides vocalized Coptic reflexes for historical Egyptian phonology and acrophonic vocalization checks, keyed directly to stable Coptic Dictionary Online (`C*`) and TLA Egyptian/Demotic lemma IDs.

```bash
uv run --no-sync python tools/ane/query_egyptian_open.py coptic house
uv run --no-sync python tools/ane/query_egyptian_open.py coptic --tla-id 854495
```

CC BY-SA 4.0 (BBAW & DDGLC / KELLIA). Comparative Egyptian–Coptic lexicon only; never enters Linear A data or language-identification kernels.
