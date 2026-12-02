---
name: data/share-alike/tla-demotic-v18
title: TLA Demotic v18
desc: "13,383 Demotic sentences and 5,683 aggregated TLA Demotic lemmas with Leiden transliterations, UPOS tags, and German translations from Thesaurus Linguae Aegyptiae corpus v18 (premium); CC BY-SA 4.0."
tags: [data, share-alike, egyptian, tla, demotic]
license: CC BY-SA 4.0
created: 2026-12-01T16:25:00Z
updated: 2026-12-01T16:25:00Z
---

# TLA Demotic v18

[[data/share-alike/_index|..]]

[[data/share-alike/tla-demotic-v18/MANIFEST.json|MANIFEST.json]]: Licence (`CC BY-SA 4.0`), Hugging Face commit pin (`c02baaad`), BBAW archival URN (`urn:nbn:de:kobv:b4-opus4-53998`), counts, and SHA-256 pins.

[[data/share-alike/tla-demotic-v18/lemmas.jsonl|lemmas.jsonl]]: `5,683` unique TLA Demotic lemma entries aggregated from the corpus, with surface forms, UPOS counts, and token/sentence frequencies.

[[data/share-alike/tla-demotic-v18/sentences.jsonl|sentences.jsonl]]: All `13,383` Demotic sentences from `thesaurus-linguae-aegyptiae/tla-demotic-v18-premium` with transliteration, TLA Demotic lemma IDs, UPOS tags, dating, and German translations.

***

```bash
uv run --no-sync python tools/ane/query_egyptian_open.py demotic pr
uv run --no-sync python tools/ane/query_egyptian_open.py demotic --tla-id d2010 --sentences
```

CC BY-SA 4.0 (BBAW & SAW Leipzig). Comparative Demotic Egyptian corpus bridging Earlier/Late Egyptian to Coptic; never enters Linear A data or language-identification kernels.
