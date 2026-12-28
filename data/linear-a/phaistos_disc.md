---
name: data/linear-a/phaistos_disc
title: Phaistos Disc corpus and sign map
desc: The Phaistos Disc transcription (61 sign groups across Side A and Side B, 45 distinct signs, 241 occurrences, verified against Evans/GORILA) and exploratory cross-script sign bridge to Linear A and Cretan Hieroglyphic; CC BY 4.0.
tags: [data, linear-a, phaistos-disc, aegean]
license: CC BY 4.0
created: 2026-12-01T00:34:57Z
updated: 2026-12-28T22:26:19Z
---

Two JSON files (`phaistos_disc.json`, `phaistos_disc_sign_map.json`) read by `tools/linear_a/phaistos_disc_lookup.py` and rendered into the record wiki by `tools/views/aegean.py`.

`phaistos_disc.json` holds `metadata`, `signs` (the 45 Unicode Phaistos Disc signs `U+101D0–U+101FC` plus the combining oblique stroke `U+101FD`), and `transcription` (`side_A` with 31 groups and `side_B` with 30 groups, 241 sign occurrences). No group carries a reading. Fourteen signs carry a sound value, each from a Linear A sign compared with them; `PD 25` is matched with *86, which has no known value, and the other thirty are `unassigned`. The values are marked `EXPLORATORY`, below the decipherment's confidence tiers. Per-sign notes record four language-blind structural laws (the stems shared by `-12` and `-35`, prefix-stem stripping, the oblique stroke's complementary distribution on `45-07` and `31-26`, and `02-12-...` never standing beside `...-12` within a word), the initial position `PD 02` keeps on the Arkalochori axe too (with it set aside, `PD 12 = qe` comes among the best positional fits to Linear A), and the alternates of `PD 12` and `PD 25`.

`phaistos_disc_sign_map.json` holds `sign_bridge` and positional statistics comparing Phaistos Disc signs against proposed Linear A and Cretan Hieroglyphic intermediaries, separating scholarly correspondences (including Meissner & Salgarella 2024 Table 7.1) from exploratory project bridge proposals. Each sign opens with its value (`la_phonetic_value`, or `unassigned` where none stands) and its confidence, then its own `evidence`, its `alternates` and its `rejected` values; each sign record in `phaistos_disc.json` carries the same under `la_correspondence`, beside its own `bridge_basis`.

```bash
uv run tools/linear_a/phaistos_disc_lookup.py --stats
uv run tools/linear_a/phaistos_disc_lookup.py --sign 2
uv run tools/linear_a/phaistos_disc_lookup.py --neighbours 12
```
