---
name: data/ane/kilani-group-writing
title: Kilani (2019) — Vocalisation in Egyptian Group Writing
desc: "101 dated Egyptian group-writing vocalized attestations (56 with Semitic cognates, 101 with Coptic/IPA), 63 syllabic groups, and 125 word-index entries from Marwan Kilani (2019); CC BY 4.0."
tags: [data, ane, egyptian, vocalization, group-writing, semitic-contact]
license: CC BY 4.0
created: 2026-12-01T17:56:18Z
updated: 2026-12-01T17:56:18Z
---

# Kilani (2019) — Vocalisation in Egyptian Group Writing

[[data/ane/_index|..]]

[[data/ane/kilani-group-writing/MANIFEST.json|MANIFEST.json]]: Licence (`CC BY 4.0`), provenance, record counts, and SHA-256 pins.

[[data/ane/kilani-group-writing/kilani_attestations.jsonl|kilani_attestations.jsonl]]: All `101` Appendix A vocalized attestations across Periods 1–3 with Unicode hieroglyphs, group readings, reconstructions, Coptic/IPA, and `56` Semitic cognate notes.

[[data/ane/kilani-group-writing/kilani_groups.jsonl|kilani_groups.jsonl]]: All `63` syllabic group-writing signs and variant spellings linked to Appendix A entry IDs.

[[data/ane/kilani-group-writing/kilani_word_index.jsonl|kilani_word_index.jsonl]]: All `125` Egyptian words and Levantine toponyms discussed in the monograph.

***

```bash
uv run --no-sync python tools/ane/query_egyptian_open.py kilani jkn --semitic-only
uv run --no-sync python tools/ane/query_egyptian_open.py kilani --groups bU
uv run --no-sync python tools/ane/query_egyptian_open.py kilani --words Ugarit
```

CC BY 4.0 (Marwan Kilani 2019, doi:10.37011/studmon.20). Comparative vocalization reference only; never enters Linear A data or language-identification kernels.
