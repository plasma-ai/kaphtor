---
name: data/share-alike/tla-late-egyptian-v19
title: TLA Late Egyptian v19
desc: "3,606 Late Egyptian sentences and 3,030 aggregated TLA lemmas with hieroglyphs, Leiden transliterations, UPOS tags, and German translations from Thesaurus Linguae Aegyptiae corpus v19 (premium); CC BY-SA 4.0."
tags: [data, share-alike, egyptian, tla, late-egyptian]
license: CC BY-SA 4.0
created: 2026-12-01T16:25:00Z
updated: 2026-12-01T16:25:00Z
---

# TLA Late Egyptian v19

[[data/share-alike/_index|..]]

[[data/share-alike/tla-late-egyptian-v19/MANIFEST.json|MANIFEST.json]]: Licence (`CC BY-SA 4.0`), Hugging Face commit pin (`8af85941`), BBAW archival URN (`urn:nbn:de:kobv:b4-opus4-53989`), counts, and SHA-256 pins.

[[data/share-alike/tla-late-egyptian-v19/lemmas.jsonl|lemmas.jsonl]]: `3,030` unique TLA lemma entries aggregated from the corpus, with surface forms, UPOS counts, token/sentence frequencies, and sample hieroglyphic spellings.

[[data/share-alike/tla-late-egyptian-v19/sentences.jsonl|sentences.jsonl]]: All `3,606` Late Egyptian sentences from `thesaurus-linguae-aegyptiae/tla-late_egyptian-v19-premium` with hieroglyphs, transliteration, TLA lemma IDs, UPOS tags, dating, and German translations.

***

```bash
uv run --no-sync python tools/ane/query_egyptian_open.py late pr
uv run --no-sync python tools/ane/query_egyptian_open.py late --tla-id 60220 --sentences
```

CC BY-SA 4.0 (BBAW & SAW Leipzig). Comparative Late Bronze / New Kingdom Egyptian corpus only; never enters Linear A data or language-identification kernels.
