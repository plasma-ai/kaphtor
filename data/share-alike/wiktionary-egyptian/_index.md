---
name: data/share-alike/wiktionary-egyptian
title: Wiktionary Ancient Egyptian Lexicon (Kaikki.org)
desc: "5,459 English-glossed Ancient Egyptian lexical entries extracted from Wiktionary via Kaikki.org / Wiktextract, including 4,321 entries with reconstructed Old, Middle, and Late Egyptian IPA vocalizations and 2,516 etymology notes; CC BY-SA 4.0."
tags: [data, share-alike, egyptian, lexicon, phonology, vocalization]
license: CC BY-SA 4.0
created: 2026-12-01T16:42:00Z
updated: 2026-12-01T16:42:00Z
---

# Wiktionary Ancient Egyptian Lexicon (Kaikki.org)

[[data/share-alike/_index|..]]

[[data/share-alike/wiktionary-egyptian/MANIFEST.json|MANIFEST.json]]: Licence (`CC BY-SA 4.0`), source URL, secondary-source caveat, counts, and SHA-256 pin.

[[data/share-alike/wiktionary-egyptian/wiktionary_egyptian.jsonl|wiktionary_egyptian.jsonl]]: All `5,459` Ancient Egyptian entries (`4,321` carrying dated Old/Middle/Late Egyptian IPA reconstructions, `2,516` with etymology notes, plus English glosses and canonical forms).

***

Provides English glosses and secondary IPA vocalization reconstructions (synthesizing Loprieno, Peust, and Allen) alongside the primary TLA/ORAEC and KELLIA Coptic layers. Treat IPA fields as secondary vocalization leads and verify critical claims against primary Coptic reflexes, cuneiform transcriptions, or TLA/AED.

```bash
uv run --no-sync python tools/ane/query_egyptian_open.py wiktionary pr
uv run --no-sync python tools/ane/query_egyptian_open.py wiktionary --gloss olive
```

CC BY-SA 4.0 (Wiktionary / Kaikki.org). Comparative Egyptian lexicon only; never enters Linear A data or the frozen baseline kernels (read only as a comparative abjad rival by `auto_anchors_j.py --six-family`).
