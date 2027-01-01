---
name: data/ane/elisir-eblaite
title: ELiSiR Eblaite lexicon
desc: The 31 published entries, with 81 forms, of Erica Scarpa's ELiSiR (51 entries and 113 forms with drafts), a linked-data lexicon of Eblaite, each with its forms, senses and editorial note, CC BY 4.0.
tags: [data, eblaite, lexicon]
license: CC BY 4.0
created: 2026-11-13T19:10:00Z
updated: 2026-12-31T22:30:00Z
---

# ELiSiR Eblaite lexicon

[[data/ane/_index|..]]

[[data/ane/elisir-eblaite/MANIFEST.json|MANIFEST.json]]: The source repository and commit (`23823a3b`), the source files' checksums, the licence, counts and the output's checksum.

[[data/ane/elisir-eblaite/records.jsonl|records.jsonl]]: 31 published lexical entries (out of 51 total entries including 20 drafts), each with its canonical form, other forms, senses, citations and the source's JSON-LD in `raw`.

***

Erica Scarpa, *ELISIR* (Zenodo, 2025, doi:10.5281/zenodo.17051643; gitlab.com/erica-scarpa/elisir, commit `23823a3b`), CC BY 4.0.

```bash
uv run --no-sync python -m tools.ane.aneq elisir father
```
