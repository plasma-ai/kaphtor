---
name: data/linear-a/phaistos_disc
title: Phaistos Disc corpus, lexicon, and sign map
desc: The Phaistos Disc transcription (61 sign groups across Side A and Side B, 45 distinct signs, 241 occurrences, verified against Evans/GORILA) and exploratory cross-script sign bridge to Linear A and Cretan Hieroglyphic; CC BY 4.0.
tags: [data, linear-a, phaistos-disc, aegean]
license: CC BY 4.0
created: 2026-12-01T00:34:57Z
updated: 2026-12-02T17:45:00Z
---

Three JSON files (`phaistos_disc.json`, `phaistos_disc_lexicon.json`, `phaistos_disc_sign_map.json`) read by `tools/linear_a/phaistos_disc_lookup.py` and rendered into the record wiki by `tools/views/aegean.py`.

`phaistos_disc.json` holds `metadata`, `signs` (the 45 Unicode Phaistos Disc signs `U+101D0–U+101FC` plus the combining oblique stroke `U+101FD`), and `transcription` (`side_A` with 31 groups and `side_B` with 30 groups, 241 sign occurrences). Readings are explicitly marked `EXPLORATORY`, below the decipherment's confidence tiers. Per-sign notes record four language-blind structural laws (`4/4` `-12`/`-35` stem overlap *p* = 0.0001; prefix-stem stripping *p* = 0.0001; oblique-stroke complementarity on `45-07` and `31-26` Fisher *p* = 0.0030; word-internal `02-12-...` vs. `...-12` `0/19` complementarity), the Arkalochori hoard `PD 02` positional-snap lock (`PD 12 = qe` `#39/47` → `#6/47` [`#5/48`], `PD 02 + PD 08` `-52.6%` L1 vs. LLO Linear A `I`), matched-null & Leave-Libation-Out empirical ceiling controls (quarantining `PD 12 = se` and doublet `PD 25 = ma?`), and exploratory LLO/Tropper-`k` leads (`PD 12`, `PD 18`, `PD 22`, `PD 24`, `PD 26`, `PD 27`, `PD 36`, `PD 40`) with explicit Ugaritic `DULAT`/`CUC` falsifiers and no phonetic values promoted.

`phaistos_disc_sign_map.json` holds `sign_bridge` and positional statistics comparing Phaistos Disc signs against proposed Linear A and Cretan Hieroglyphic intermediaries, separating scholarly correspondences (including Meissner & Salgarella 2024 Table 7.1) from exploratory project bridge proposals.

```bash
uv run tools/linear_a/phaistos_disc_lookup.py --stats
uv run tools/linear_a/phaistos_disc_lookup.py --sign 2
uv run tools/linear_a/phaistos_disc_lookup.py --neighbours 12
```

`phaistos_disc_lexicon.json` aggregates the 61 stamped sign groups into 53 distinct word-level lexicon entries (`35` tier 1 `EXPLORATORY` readings covering `41` tokens and `18` tier 0 `UNASSIGNED` ceiling controls covering `20` tokens; `32` word types / `37` tokens 100% vocalized), pairing each entry's Unicode glyphs, held-source transliteration, and 100%-bijective 29-sign exploratory working reading (`28` distinct CV syllabograms plus `PD 02` clause-initial prefix/determinative, `0` collisions) with primary-source Semitic comparanda, symmetric five-family rival checks, and Linear A and Cretan Hieroglyphic parallels.
