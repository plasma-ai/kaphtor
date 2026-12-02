---
name: data/ane/egyptology-databases
title: Bibliography of Egyptological Databases and Datasets
desc: "209 catalogued digital Egyptological databases, corpora, sign lists, and lexical datasets compiled by Alexander Ilin-Tomich and Tobias Konrad (Zenodo doi:10.5281/zenodo.10691757); CC0 1.0."
tags: [data, ane, egyptian, bibliography, catalog]
license: CC0 1.0
created: 2026-12-01T16:42:00Z
updated: 2026-12-01T16:42:00Z
---

# Bibliography of Egyptological Databases and Datasets

[[data/ane/_index|..]]

[[data/ane/egyptology-databases/MANIFEST.json|MANIFEST.json]]: Licence (`CC0 1.0`), Zenodo DOI (`10.5281/zenodo.10691757`), counts, and SHA-256 pin.

[[data/ane/egyptology-databases/egyptology_databases.jsonl|egyptology_databases.jsonl]]: All `209` catalog entries with titles, authors, URLs, DOIs, and notes (empty Zotero columns omitted).

***

```bash
uv run --no-sync python tools/ane/query_egyptian_open.py databases "Thot Sign List"
```

Public domain (`CC0 1.0`). Discovery bibliography only; never enters Linear A data or language-identification kernels.
