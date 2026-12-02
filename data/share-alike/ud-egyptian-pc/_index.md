---
name: data/share-alike/ud-egyptian-pc
title: UD_Egyptian-PC — Universal Dependencies Earlier Egyptian Treebank
desc: "3,764 Old and Middle Egyptian sentences (42,926 tokens, 1,730 multiword tokens with compound TLA IDs/hieroglyphs, 2,093 lemmas) from Pyramid and Coffin Texts (UD_Egyptian-PC); CC BY-SA 4.0."
tags: [data, share-alike, egyptian, treebank, pyramid-texts, coffin-texts]
license: CC BY-SA 4.0
created: 2026-12-01T17:56:18Z
updated: 2026-12-01T18:00:38Z
---

# UD_Egyptian-PC — Universal Dependencies Earlier Egyptian Treebank

[[data/share-alike/_index|..]]

[[data/share-alike/ud-egyptian-pc/MANIFEST.json|MANIFEST.json]]: Licence (`CC BY-SA 4.0`), provenance, record counts, and SHA-256 pins.

[[data/share-alike/ud-egyptian-pc/ud_lemmas.jsonl|ud_lemmas.jsonl]]: All `2,093` aggregated Earlier Egyptian lemmas with token frequencies and UPOS distributions.

[[data/share-alike/ud-egyptian-pc/ud_sentences.jsonl|ud_sentences.jsonl]]: All `3,764` sentences (`42,926` syntactic tokens + `1,730` multiword tokens carrying compound TLA lemma IDs and hieroglyphs).

***

```bash
uv run --no-sync python tools/ane/query_egyptian_open.py ud pr
uv run --no-sync python tools/ane/query_egyptian_open.py ud pr --sentences --limit 5
```

CC BY-SA 4.0 (Universal Dependencies UD_Egyptian-PC). Comparative Earlier Egyptian treebank only; never enters Linear A data or language-identification kernels.
