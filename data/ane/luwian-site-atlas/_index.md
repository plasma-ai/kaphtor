---
name: data/ane/luwian-site-atlas
title: LuwianSiteAtlas (Western Anatolian Bronze Age Sites)
desc: "Georeferenced catalogue of 483 Middle and Late Bronze Age Western Anatolian archaeological sites across 25 Turkish provinces from LuwianSiteAtlas (Zenodo 10.5281/zenodo.17128262), with coordinates, bibliography, and GeoNames/Luwian Studies URLs; CC BY 4.0."
tags: [data, ane, anatolian, luwian, geography, archaeology]
license: CC BY 4.0
created: 2026-12-01T00:34:57Z
updated: 2026-12-01T00:34:57Z
---

# LuwianSiteAtlas (Western Anatolian Bronze Age Sites)

[[data/ane/_index|..]]

[[data/ane/luwian-site-atlas/MANIFEST.json|MANIFEST.json]]: Licence (`CC BY 4.0`), DOI (`10.5281/zenodo.17128262`), anti-circularity policy (`merge_into_linear_a: false`), summary counts, and SHA-256 pin.

[[data/ane/luwian-site-atlas/luwian_sites.jsonl|luwian_sites.jsonl]]: All 483 Western Anatolian Bronze Age site records with latitude/longitude, province, district, bibliography, and GeoNames/site URLs.

***

```bash
uv run --no-sync python tools/ane/query_anatolian_open.py luwian-sites Karabel
```

Source: Luwian Studies Foundation, *LuwianSiteAtlas*, Zenodo (`10.5281/zenodo.17128262`), CC BY 4.0. Comparative Anatolian geography only; never enters Linear A data or language-identification kernels.
