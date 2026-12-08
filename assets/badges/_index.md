---
name: assets/badges
title: README badges
desc: The README's badges as SVG files, each letter, digit and Linear A sign an outlined path, written by tools/views/badges.py.
tags: [assets, badges]
license: CC BY 4.0 AND OFL-1.1
created: 2026-12-08T01:16:55Z
updated: 2026-12-08T01:17:10Z
---

# README badges

[[assets/_index|..]]

[[assets/badges/ch-lexicon.svg|ch-lexicon.svg]]: The Cretan Hieroglyphic lexicon's entries, with JA after the word divider, the first sign of JA-DI-KI-TU.

[[assets/badges/code.svg|code.svg]]: The code's licence, Apache-2.0, with DI.

[[assets/badges/corpus.svg|corpus.svg]]: The corpus records, with A, the formula's first sign.

[[assets/badges/data.svg|data.svg]]: The data's licence, CC BY 4.0, with KI.

[[assets/badges/doi.svg|doi.svg]]: The concept DOI on Zenodo, with TU.

[[assets/badges/glyphs.json|glyphs.json]]: The outlines the badges are drawn with, JetBrains Mono for the text and Noto Sans Linear A for the signs, written by `tools/views/badges.py --glyphs`.

[[assets/badges/lexicon.svg|lexicon.svg]]: The Linear A lexicon's entries, with I.

[[assets/badges/names.svg|names.svg]]: The onomasticon's names, with *301.

[[assets/badges/semitic-roots.svg|semitic-roots.svg]]: The rows of the Semitic root database, with WA.

[[assets/badges/sign-values.svg|sign-values.svg]]: The Linear A sign values, resolved and proposed, with JA.

[[assets/badges/translations.svg|translations.svg]]: The complete translations, with TA.

***

`tools/views/badges.py` writes every file here from `data/linear-a/stats.json` and the Cretan Hieroglyphic lexicon,
and the gate fails when one is stale. In README order the badges carry the signs of the libation formula on IO Za 2,
A-TA-I-\*301-WA-JA · JA-DI-KI-TU. The badges are under CC BY 4.0, like the banners; `glyphs.json` holds outlines drawn
from the fonts in `assets/fonts/` and keeps their SIL Open Font License 1.1.
