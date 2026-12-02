---
name: data/linear-a/phaistos_disc
title: Phaistos Disc corpus and sign map
desc: The Phaistos Disc transcription (61 sign groups across Side A and Side B, 45 distinct signs, 241 occurrences, verified against Evans/GORILA) and exploratory cross-script sign bridge to Linear A and Cretan Hieroglyphic; CC BY 4.0.
tags: [data, linear-a, phaistos-disc, aegean]
license: CC BY 4.0
created: 2026-12-01T00:34:57Z
updated: 2026-12-01T22:05:00Z
---

Two JSON files read by `tools/linear_a/phaistos_disc_lookup.py` and rendered into the record wiki by `tools/views/aegean.py`.

`phaistos_disc.json` holds `metadata`, `signs` (the 45 Unicode Phaistos Disc signs `U+101D0–U+101FC` plus the combining oblique stroke `U+101FD`), and `transcription` (`side_A` with 31 groups and `side_B` with 30 groups, 241 sign occurrences). Readings are explicitly marked `EXPLORATORY`, below the decipherment's confidence tiers. Per-sign notes also record four language-blind structural laws (`4/4` `-12`/`-35` stem overlap *p* = 0.0001; prefix-stem stripping *p* = 0.0001; oblique-stroke complementarity on `45-07` and `31-26` Fisher *p* = 0.0030; word-internal `02-12-...` vs. `...-12` `0/19` complementarity) and exploratory syllabotactic leads (`PD 12`, `PD 18`, `PD 25`, `PD 26`, `PD 27`, `PD 40`), with no new phonetic values promoted.

`phaistos_disc_sign_map.json` holds `sign_bridge` and positional statistics comparing Phaistos Disc signs against proposed Linear A and Cretan Hieroglyphic intermediaries, separating scholarly correspondences (including Meissner & Salgarella 2024 Table 7.1) from exploratory project bridge proposals.

```bash
uv run tools/linear_a/phaistos_disc_lookup.py --stats
uv run tools/linear_a/phaistos_disc_lookup.py --sign 2
uv run tools/linear_a/phaistos_disc_lookup.py --neighbours 12
```
