---
name: models/language-id-kernel/kernels/c-liturgy
title: "Test C: Size-Locked Inflected Phrase-Segmentation Cohesion"
desc: "Exact size-locked inflected running-text CV vocabularies (Semitic, Anatolian, Hurrian, Greek) scored continuously via Forward semi-Markov segmentation on IO Za 2 and the 33-vessel libation formula family."
tags: [linear-a, kernel-c, liturgy, io-za-2]
created: 2026-11-23T19:35:00Z
updated: 2026-12-21T12:15:00Z
---

# Test C: Size-Locked Inflected Phrase-Segmentation Cohesion

[[models/language-id-kernel/kernels/_index|..]]

***

## 1. Role & Reproduction

- **Script:** `models/language-id-kernel/liturgy_c.py`
- **Unit Test:** `models/language-id-kernel/tests/test_liturgy_c.py`
- **Run Ledger:** `runs/liturgy-c-2026-12-18.json`
- **Channel Classification:** Exploratory / Inconclusive (unanchored votive libation register)
- **Command:** `uv run --no-sync python models/language-id-kernel/liturgy_c.py --calibrate --run-linear-a --n-perm 2000 --conv plene`

## 2. Method & Statistic

Builds exact **size-locked inflected running-text CV vocabularies** (cap `K = 3,000`, locked to the smallest family arm: `K = 3,000` in `plene`, `K = 2,836` in `omission`) strictly from `train` splits across four symmetric families:

- `semitic`: balanced OSHB Hebrew + ORACC Akkadian + Ugaritic (`--semitic-mode ba_only` restricts to 2nd-millennium Akkadian + Ugaritic).
- `anatolian`: TLHdig Hittite + Luwian.
- `hurrian`: TLHdig Hurrian.
- `greek`: Diodorus.

Every word in a prayer or formula slice is scored continuously (with no hard distance cliff) via a **Forward semi-Markov segmentation DP** (`oov_eps = 0.15`, `split_pen = 1.5`, `max_seg = 6`) mixing exact inflected CV forms, 1-sign-stripped stems, length-locked consonant skeletons, smoothed CV bigrams, and a shared OOV / proper-name fallback. Opaque Linear A signs (`*301`, `*307`, `*314`, `PA₃`, `PU₂`, `ZU`, `NWA`) act as neutral 1-sign boundaries identically across all families and are never deleted or crossed by multi-sign spans.

Three permutation nulls are evaluated under coherent consonant-series grid swaps (`full12` and `common8 = {D, K, M, N, P, R, S, T}`, holding vowels and opaque signs fixed):
1. `p_sem_margin`: Semitic margin over its best rival.
2. `p_max_margin`: max-over-all-families discriminative margin (controlling for multiple-language selection under randomized sign values).
3. `p_l1wo_margin`: Leave-One-Word-Out Semitic margin after dropping the single strongest word.

## 3. Data Called Upon

- **Targets:** `IO Za 2` (`7` strict-LB words, `*301` opaque), `CORE_RECURRING_4` (`4` undamaged types attested verbatim on `>= 2` vessels), `FORMULA_FAMILY_ALL_39` (`39` deduplicated undamaged strict-LB readable types across 33 vessels—stripping trailing commodity logograms `OLIV`/`OLE` on `SY Za 2`, deduplicating `U-NA-KA-NA-SI`, and excluding 1-readable-sign `PA₃-E`), and `FORMULA_FAMILY_EXCL_32` (`32` non-`IO Za 2` types).
- **Shipped corpora:** `data/share-alike/hebrew/oshb_words.jsonl` (CC BY 4.0), `data/share-alike/cuneiform/oracc_akkadian.jsonl` (CC0 1.0), `data/share-alike/ugaritic/eupt_tokens.jsonl`, `data/share-alike/anatolian/tlhdig_docs.jsonl` (CC BY 4.0), `data/share-alike/greek/diodorus_1_5.jsonl` (CC BY-SA 4.0), plus `data/share-alike/cuneiform/oracc_sumerian.jsonl` (CC0 1.0) as an out-of-family isolate calibration control.

## 4. Shipped Calibration Gate (`101` Controls in `plene` / `102` in `omission`, `B = 200`)

Evaluated on strictly disjoint held-out `dev` 7-word excerpts from shipped `kaphtor` corpora (`15` Akkadian, `15` Hebrew, `15` Greek, `15` Hittite, `15` Hurrian, `11`/`12` Luwian) plus `15` out-of-family ORACC Sumerian isolate excerpts (all deposited in `runs/liturgy-c-2026-12-18.json`, reproducible on a fresh clone with zero external files):

- **Positive Semitic controls (`n = 30`):**
  - **Bronze Age Akkadian (`n = 15`):** `15/15` Semitic wins (`+15.43b` mean margin `plene`, `+17.54b` `omission`); `8/15` (`53%`) `full12` / `10/15` (`67%`) `common8` pass `p_max_margin < 0.05` (`8/15` in `omission`).
  - **Hebrew (`n = 15`):** `15/15` Semitic wins (`+20.53b` `plene`, `+16.43b` `omission`); `11/15` (`73%`) `full12` / `12/15` (`80%`) `common8` pass `p_max_margin < 0.05` (`9/15` in `omission`).
- **Non-Semitic / negative controls (`n = 71` `plene` / `72` `omission` across Greek, Hittite, Hurrian, Luwian, and Sumerian isolate):**
  - `plene` (`full12`): **`0/71` (`0.0%`)** false positives on `p_sem_margin`, `p_max_margin`, and `L1WO`.
  - `plene` (`common8`): **`0/71` (`0.0%`)** false positives on `p_max_margin` and `L1WO` (note: Sumerian trips `p_sem_margin` `5/15` under `common8` before `p_max_margin` eliminates all 5 to `0/15`, illustrating why `p_max_margin` is required).
  - `omission` (`full12`): **`0/72` (`0.0%`)** false positives on `p_sem_margin`, `p_max_margin`, and `L1WO`.

## 5. Linear A Results (`B = 2,000`, `runs/liturgy-c-2026-12-18.json`)

| Config / Perm | Slice (`n`) | Winner | `SemM` | `Z_M` | PosW | `p_sem_margin` | `p_max_margin` | `p_l1wo_margin` (drop) |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| `ane_combined` · `plene` · `full12` (`K=3,000`) | `IO_ZA_2_7` (`7`) | `semitic` | `+1.91b` | `-0.15` | `3/7` | `0.54623` | `0.68566` | `0.76812` (`JA-DI-KI-TU`) |
| `ane_combined` · `plene` · `full12` (`K=3,000`) | `CORE_RECURRING_4` (`4`) | `hurrian` | `-0.48b` | `-0.27` | `2/4` | `0.59770` | `0.82409` | `0.62069` (`SI-RU-TE`) |
| `ane_combined` · `plene` · `full12` (`K=3,000`) | `FORMULA_FAMILY_ALL_39` (`39`) | `semitic` | `+20.71b` | `+0.38` | `22/39` | `0.35132` | `0.35582` | `0.45777` (`I-DA-MI`) |
| `ane_combined` · `plene` · `full12` (`K=3,000`) | `FORMULA_FAMILY_EXCL_32` (`32`) | `semitic` | `+18.80b` | `+0.64` | `19/32` | `0.25387` | `0.25637` | `0.39130` (`I-DA-MI`) |
| `ane_combined` · `plene` · `common8` (`K=3,000`) | `FORMULA_FAMILY_EXCL_32` (`32`) | `semitic` | `+18.80b` | `+0.17` | `19/32` | `0.42279` | `0.42279` | `0.62169` (`I-DA-MI`) |
| `ane_combined` · `omission` · `full12` (`K=2,836`) | `IO_ZA_2_7` (`7`) | `semitic` | `+3.60b` | `+0.17` | `3/7` | `0.42679` | `0.49575` | `0.71814` (`JA-DI-KI-TU`) |
| `ane_combined` · `omission` · `full12` (`K=2,836`) | `FORMULA_FAMILY_ALL_39` (`39`) | `semitic` | `+28.26b` | `+0.70` | `22/39` | `0.25137` | `0.25187` | `0.38481` (`I-DA-MI`) |
| `ane_combined` · `omission` · `full12` (`K=2,836`) | `FORMULA_FAMILY_EXCL_32` (`32`) | `semitic` | `+24.66b` | `+0.91` | `19/32` | `0.18941` | `0.19040` | `0.35432` (`I-DA-MI`) |
| `ba_only` (Akk+Ug) · `plene` · `full12` (`K=3,000`) | `IO_ZA_2_7` (`7`) | `hurrian` | `-1.08b` | `-0.24` | `3/7` | `0.61369` | `0.74413` | `0.68416` (`SI-RU-TE`) |
| `ba_only` (Akk+Ug) · `plene` · `full12` (`K=3,000`) | `FORMULA_FAMILY_ALL_39` (`39`) | `semitic` | `+16.54b` | `+1.00` | `18/39` | `0.16442` | `0.18541` | `0.27086` (`I-DA-MI`) |
| `ba_only` (Akk+Ug) · `plene` · `full12` (`K=3,000`) | `FORMULA_FAMILY_EXCL_32` (`32`) | `semitic` | `+17.62b` | `+1.50` | `15/32` | `0.06797` | `0.07496` | `0.16342` (`I-DA-MI`) |
| `ba_only` (Akk+Ug) · `plene` · `common8` (`K=3,000`) | `FORMULA_FAMILY_EXCL_32` (`32`) | `semitic` | `+17.62b` | `+0.86` | `15/32` | `0.19740` | `0.19740` | `0.36732` (`I-DA-MI`) |

## 6. What It Proves & Honest Limits

Semitic ranks `#1` across the combined-ANE `IO Za 2` and wider 33-vessel slices (and across all 33-vessel slices under `ba_only`), **but** every slice and configuration remains null under randomized consonant-series swaps (`IO Za 2`: `p_max_margin = 0.496–0.744`; `FORMULA_FAMILY_EXCL_32`: `p_max_margin = 0.075–0.423`, `L1WO = 0.163–0.622`). Four of `IO Za 2`'s seven unsegmented archaic strings (`A-TA-I-*301-WA-JA`, `JA-SA-SA-RA-ME`, `U-NA-KA-NA-SI`, `TA-NA-RA-TE-U-TI-NU`) fall back to the shared OOV/bigram floor across all four families. Without pre-linguistic semantic anchors, unanchored libation formulas remain **Exploratory / Inconclusive** under strict randomized-sign-value nulls; language identification rests instead on pre-linguistic anchor channels (Tests D, J, and K).

## 7. Epigraphic, Orthographic & Mathematical Ceiling Audit (`2026-12-21`)

Independent read-only audits across all `202` `Za–Zg` records established why unanchored liturgical models remain bounded as `Exploratory / Inconclusive`:

1. **Primary-corpus epigraphic screen:** Requiring aligned transliteration and Unicode with zero brackets, damage markers, or ambiguous line continuations—and excluding non-stone objects (the legacy 39-type inventory incorporates silver pin `PL Zf 1`, and `IO Za 2` carries damage/brackets on 3 of 7 tokens including `I-PI-NA-MA`)—yields **`18` clean formula stone vessels / `23` intact types** (`19` masked types, `55` scorable consonant positions across `9` sites).
2. **Exact paradigm-edge ceiling:** Across all `253` pairs of clean formula types, the only two single-sign alternations (`A-SA-SA-RA-ME ~ JA-SA-SA-RA-ME`, `A-TA-I-*301-WA-E ~ A-TA-I-*301-WA-JA`) both involve the `J`-series. In uncorrected forward spelling, non-Semitic comparators produce `0` word-initial `J`-series types (TLHdig writes `/jV-/` as `iV-` and Diodorus lacks `*y-`), creating a severe rendering asymmetry. Once `J` is masked or `iV- → yV-` parity is enforced, the clean formula edge graph has **`0` edges (`p_min = 1.0`)**, and expanding to all clean `Za` records leaves `3` edges on a single consonant series (`M`), capping any exact `COMMON8` edge test at **`p_min = 1/8 = 0.125`**.
3. **Calibrated alternatives hit the same ceiling:** Cross-register `Votive − Admin` modeling (`0%` non-Semitic FP; passes Linear B Greek, Hebrew, and Hittite at `p_max ≤ 0.015`) is null on Linear A (`p_maxM = 0.69–0.97`); Semi-Markov DP draws `46.7%` of its `FORMULA_39` margin from Cretan mountain toponyms (`I-DA*`, `JA-DI-KI-TU`, dropping `p_max` to `0.18–0.81` when stripped); and masked consonant-position modeling flips winner between `plene` (Semitic, `0.0083`) and `omission` (Anatolian, `0.0116`, Semitic `0.135`; winner separation `p = 0.64–0.82`).
4. **Source-independence note:** `data/ane/akkadian_literary.jsonl` and `data/contact/akkadian_lexicon.jsonl` share all `6,233` ORACC `cams/gkab` source IDs and are never treated as independent replication sets.
