---
name: data/ane/anatolian-lexica
title: Open Anatolian comparative lexica (IE-CoR & Molina–Uvarova)
desc: "Open CC BY 4.0 comparative Anatolian lexical datasets: IE-CoR v1.1 core vocabulary (79 Luvian and 137 Hittite forms with cognate sets and loan flags) and Molina & Uvarova (2026) Emotion Vocabulary in Anatolian Languages (72 etymological entries across Luwian, Hittite, Palaic, Lydian, Lycian A/B, and Carian); CC BY 4.0."
tags: [data, ane, anatolian, luwian, hittite, lexicon, etymology]
license: CC BY 4.0
created: 2026-11-30T08:35:00Z
updated: 2026-11-30T08:35:00Z
---

# Open Anatolian comparative lexica (IE-CoR & Molina–Uvarova)

[[data/ane/_index|..]]

[[data/ane/anatolian-lexica/MANIFEST.json|MANIFEST.json]]: Licence (`CC BY 4.0`), source DOIs/URLs, anti-circularity policy (`merge_into_linear_a: false`), counts, and SHA-256 pins for both JSON files.

[[data/ane/anatolian-lexica/anatolian_emotions.json|anatolian_emotions.json]]: All 72 etymological emotion entries (`44` with Luwian forms, `65` with Hittite) from Maria Molina & Maria Uvarova (2026, Zenodo `10.5281/zenodo.19477826`), including Proto-Anatolian and PIE reconstructions, IE cognates, and semantic derivations.

[[data/ane/anatolian-lexica/iecor_anatolian.json|iecor_anatolian.json]]: All 216 Anatolian core-vocabulary forms (`79` Luvian, `137` Hittite across `142` concepts) extracted from IE-CoR v1.1 (`lexibank/iecor`), joined with Concepticon glosses, IE cognate sets, and loan events.

***

```bash
uv run --no-sync python tools/ane/query_anatolian_open.py iecor --language Luvian
uv run --no-sync python tools/ane/query_anatolian_open.py emotions --luwian-only
```

Both datasets are CC BY 4.0. Comparative Anatolian reference only; never enters Linear A data or the frozen baseline kernels (read only as a comparative rival lexicon by `auto_anchors_j.py --six-family` and sensitivity audits).
