---
name: data/ane/cms-chic-seals
title: CMS Heidelberg / DAI Arachne CHIC Seals Metadata
desc: "Metadata index of 339 Cretan Hieroglyphic seals and sealings (268 georeferenced) harvested from the DAI iDAI.objects Arachne REST API (CMS Heidelberg), with findspot coordinates and Arachne entity URLs only (zero images redistributed)."
tags: [data, ane, aegean, cretan-hieroglyphic, seals, cms, epigraphy]
license: Open metadata (DAI Arachne pointers only)
created: 2026-12-01T00:34:57Z
updated: 2026-12-01T00:34:57Z
---

# CMS Heidelberg / DAI Arachne CHIC Seals Metadata

[[data/ane/_index|..]]

[[data/ane/cms-chic-seals/MANIFEST.json|MANIFEST.json]]: Provenance, pointer-only image policy (`images_redistributed: false`), anti-circularity policy (`merge_into_linear_a: false`), counts, and SHA-256 pin.

[[data/ane/cms-chic-seals/cms_chic_seals.jsonl|cms_chic_seals.jsonl]]: 339 Cretan Hieroglyphic seal and sealing records (`CMS` catalogue numbers, localities, iDAI.gazetteer IDs, coordinates, and direct `arachne.dainst.org` URLs).

***

```bash
uv run --no-sync python tools/ane/query_anatolian_open.py cms-seals Malia
```

Metadata pointers only—no seal photographs or drawings are redistributed in this repository. Never enters Linear A data or language-identification kernels.
