---
name: data/ane/hittite-monuments
title: Hittite Monuments Site Index (HMSI)
desc: "Georeferenced index of 163 Hittite and Neo-Hittite stone monuments (122 Luwian-inscribed) from Tayfun Bilgin's Hittite Monuments Site Index (Zenodo 10.5281/zenodo.7755994), with period, monument type, languages, coordinates, museum, and site links; CC BY 4.0."
tags: [data, ane, anatolian, luwian, hittite, monuments, epigraphy]
license: CC BY 4.0
created: 2026-11-30T08:35:00Z
updated: 2026-11-30T08:35:00Z
---

# Hittite Monuments Site Index (HMSI)

[[data/ane/_index|..]]

[[data/ane/hittite-monuments/MANIFEST.json|MANIFEST.json]]: Licence (`CC BY 4.0`), DOI (`10.5281/zenodo.7755994`), anti-circularity policy (`merge_into_linear_a: false`), summary counts, and SHA-256 pin for `monuments.json`.

[[data/ane/hittite-monuments/monuments.json|monuments.json]]: All 163 stone monument records (`122` with Hieroglyphic Luwian inscriptions, `40` Empire Period, `126` Neo-Hittite Period) with longitude/latitude, coordinate accuracy, museum, dimensions, `in_situ` status, and direct `hittitemonuments.com` URLs.

***

```bash
uv run --no-sync python tools/ane/query_anatolian_open.py monuments --luwian-only
uv run --no-sync python tools/ane/query_anatolian_open.py monuments Karabel --json
```

Source: Tayfun Bilgin, *Hittite Monuments Site Index (HMSI)*, Zenodo (`10.5281/zenodo.7755994`), CC BY 4.0. Comparative Anatolian geography only; never enters Linear A data or kernels.
