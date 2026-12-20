---
name: data/ane/hittite-open-lexicon
title: Open Hittite & Anatolian Lexica (TLHdig 0.4 & Sturtevant 1936)
desc: "Open-licensed Hittite/Anatolian lexical datasets: TLHdig 0.4 tablet-attested lemma inventory (9,367 lemmas across Hittite, Cuneiform Luwian, Hurrian, Hattic, and Palaic, CC BY 4.0) and Sturtevant (1936) A Hittite Glossary 2nd ed. (1,516 entries, Public Domain)."
tags: [data, ane, anatolian, hittite, luwian, lexicon, tlhdig]
license: CC BY 4.0 / Public Domain
created: 2026-11-30T17:32:44Z
updated: 2026-11-30T17:32:44Z
---

# Open Hittite & Anatolian Lexica (TLHdig 0.4 & Sturtevant 1936)

[[data/ane/_index|..]]

[[data/ane/hittite-open-lexicon/MANIFEST.json|MANIFEST.json]]: Licences (`CC BY 4.0` and `Public Domain`), anti-circularity policy (`merge_into_linear_a: false`), source DOIs/URLs, counts, and SHA-256 pins.

[[data/ane/hittite-open-lexicon/sturtevant_1936_glossary.jsonl|sturtevant_1936_glossary.jsonl]]: `1,516` entries (`1,233` lexemes + `283` cross-references) digitized from Edgar H. Sturtevant, *A Hittite Glossary*, 2nd ed. (1936, Public Domain via Internet Archive `hittiteglossary00stur`), with printed page locators and explicit `[1936 gloss]` historical caveats.

[[data/ane/hittite-open-lexicon/tlhdig_lemmas.jsonl|tlhdig_lemmas.jsonl]]: All `9,367` distinct `(language, lemma)` stems attested in TLHdig 0.4 (`doi:10.5281/zenodo.24373727`, CC BY 4.0) with TLHdig German glosses (`9,113` glossed), morphological tags, sample preserved spellings, and exact tablet/token counts across `266,708` analyzed tokens (`Hittite: 8,960`, `Cuneiform Luwian: 36`, `Hurrian: 63`, `Hattic: 17`, `Palaic: 291`).

***

```bash
uv run --no-sync python tools/ane/query_anatolian_open.py tlhdig watar
uv run --no-sync python tools/ane/query_anatolian_open.py sturtevant pahhur
```

Contains strictly CC BY 4.0 and Public Domain lexical data—zero copyrighted or CC BY-NC-ND dictionary text. Comparative Anatolian reference only; never enters Linear A data or the frozen baseline kernels (read only as a comparative rival lexicon by `auto_anchors_j.py --six-family` and sensitivity audits).
