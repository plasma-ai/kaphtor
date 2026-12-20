---
name: models/language-id-kernel/kernels/h-onomastics
title: "Test H: Structurally-Gated Roster Onomastics & Intra-Aegean Continuity"
desc: "Compares 57 structurally-identified Linear A personal-name slots (WORD 1) against Bronze Age onomastic pools, plus zero-renderer Knossos-vs-Pylos continuity and V3 names-only diagnostics calibrated on disjoint Pylos Greek names."
tags: [linear-a, kernel-h, onomastics, names]
created: 2026-11-23T19:35:00Z
updated: 2026-12-21T12:15:00Z
---

# Test H: Structurally-Gated Roster Onomastics & Intra-Aegean Continuity

[[models/language-id-kernel/kernels/_index|..]]

***

## 1. Role & Reproduction

- **Script:** `models/language-id-kernel/onomastics_h.py`
- **Unit Test:** `models/language-id-kernel/tests/test_onomastics_h.py`
- **Channel Classification:** Cultural and onomastic milieu diagnostic
- **Commands:**
  - Baseline 5-pool roster score: `uv run --no-sync python models/language-id-kernel/onomastics_h.py --n-perm 1000`
  - Zero-renderer KN-vs-PY continuity & V3 names-only diagnostic: `uv run --no-sync python models/language-id-kernel/onomastics_h.py --intra-aegean --names-only --n-perm 500 --mode omission`
  - With external Anatolian seal owners (`BONUS_SCRIBA`, opt-in per manifest): `uv run --no-sync python models/language-id-kernel/onomastics_h.py --names-only --include-bonus-scriba --n-perm 500 --mode omission`

## 2. Method & Statistics

1. **Baseline syntactic roster (`n = 57`):** Extracts putative Linear A personal names **purely by tablet syntax**—undamaged `>=3`-sign syllabic words immediately followed by the numeral `1` on administrative tablets (`n = 57` unique types)—and scores them against size-equalized (`budget = 1,314`/arm) 3-gram CV models under $B = 1{,}000$ consonant-series permutations.
2. **Zero-Renderer Intra-Aegean Continuity (`--intra-aegean`):** Directly intersects intact, non-suppressed Linear B personal names and place names (`data/share-alike/linear-b/linear_b_onomasticon.json`, excluding `suppressed_in_dmic_supl_2020`) with undamaged strict-LB Linear A words (`data/linear-a/corpus.json`), contrasting **Knossos-only (`KN`)** vs. **Pylos-only (`PY`)** entries via exact one-sided Fisher's exact test with zero forward-spelling renderer.
3. **Apples-to-Apples Names-vs-Names (`--names-only`):** Restricts every comparator to pure personal names in cuneiform-safe `V3` (`e → i, o → u`) with initial `iV- → yV-` glide parity (`levant_semitic_pn` ORACC PN/RN vs. explicitly `mycenaean_greek` Linear B personal names, plus opt-in external `BONUS_SCRIBA` Anatolian seal owners respecting `MANIFEST.json` `promotion_allowed: false`). Excludes `data/ane/kassite-concordances/entries.jsonl` from pure non-Semitic arms because Kassite-period Babylonian concordances mix Akkadian/Semitic and Kassite names. Calibrates on a **disjoint Pylos-only Greek PN holdout (`n = 143`)** and reports BOTH `full12` and fixed-`{J,W,Q,Z}` `COMMON8` permutation `p`-values.

## 3. Data Called Upon

- **Target:** `57` structurally-gated `WORD 1` roster names & `505` strict-LB types (`data/linear-a/corpus.json`).
- **Shipped onomastic pools:**
  - `data/share-alike/oracc-levant/name_occurrences.jsonl` (Ugarit, Amarna, Alalakh PN/RN; CC BY-SA 3.0)
  - `data/share-alike/linear-b/linear_b_onomasticon.json` (DAMOS-verified active intact KN/PY personal & place names; CC BY-NC-SA 4.0)
  - `data/share-alike/linear-b/linear_b_tokens.jsonl` & `data/share-alike/anatolian/tlhdig_docs.jsonl` (baseline general-word pools)
  - `data/ane/kassite-concordances/entries.jsonl` (baseline Kassite-period Babylonian personal names; Public Domain)
  - *(Opt-in external only: `data/share-alike/bonus-scriba/names_in_seals.json`, CC BY-SA 3.0, `promotion_allowed: false`; optional `KAPHTOR_AMORITE_ONOMASTICON`.)*

## 4. Verified Results

### A. Zero-Renderer Intra-Aegean Continuity (`--intra-aegean`)

| Linear B Category | Knossos-Only (`KN`) LA Overlap | Pylos-Only (`PY`) LA Overlap | Exact Fisher `p` (`KN > PY`) |
| --- | ---: | ---: | ---: |
| **Personal Names** | **`16 / 830`** (`3` in `WORD 1` roster) | `1 / 656` (`0` in roster) | **`0.000685`** |
| **Place Names** | **`5 / 114`** (`0` in roster) | `0 / 238` (`0` in roster) | **`0.003354`** |

### B. Apples-to-Apples `V3` Names-vs-Names (`--names-only`, `B = 500`, `draws = 8`, `seed = 20261218`)

| Target & Mode | Arms (`budget`/arm) | Winner | Bits / Sign (Lower = Better) | Margin | `p_full12` | `p_common8` |
| --- | --- | --- | --- | ---: | ---: | ---: |
| **Calib: Disjoint Pylos Greek PNs (`n=143`, `omission`)** | 2-arm (`124`) | **`mycenaean_greek_pn`** | Grk `4.6830` vs Lev `5.9465` | `+1.2635` | **`0.00200`** | **`0.00200`** |
| **Calib: Disjoint Pylos Greek PNs (`n=143`, `omission` + BS)** | 3-arm (`124`) | **`mycenaean_greek_pn`** | Grk `4.6830` vs Anat `5.9333`, Lev `5.9465` | `+1.2503` | **`0.00200`** | **`0.00200`** |
| **Linear A `WORD 1` Roster (`n=57`, `omission`)** | 2-arm (`297`) | **`levant_semitic_pn`** | Lev `5.2276` vs Grk `5.5207` | `+0.2931` | `0.04192` | `0.89820` |
| **Linear A `WORD 1` Roster (`n=57`, `omission` + BS)** | 3-arm (`160`) | **`levant_semitic_pn`** | Lev `5.3176` vs Grk `5.5414`, Anat `5.7140` | `+0.2237` | `0.09581` | `0.89621` |
| **Linear A `WORD 1` Roster (`n=57`, `plene` + BS)** | 3-arm (`161`) | **`levant_semitic_pn`** | Lev `5.2688` vs Grk `5.5420`, Anat `5.7310` | `+0.2732` | `0.05589` | `0.80040` |

### C. Baseline Five-Pool Roster Score (`n = 57`, `budget = 1,314`/arm, `B = 1,000`)

| Comparison Pool | Bits / Sign (Lower = Better) | Rank / Notes |
| --- | ---: | --- |
| **`mycenaean_lb`** | **`5.8791`** | #1 (general PY/KN tablet words, including Minoan-substrate Knossos names) |
| **`levant_semitic`** | **`6.1407`** | #2 (`M = -0.2617`, `perm_mean = -0.7662`, `Z_perm = +1.56, p = 0.06494`) |
| `kassite` | `6.9268` | #3 (mixed Kassite-period Babylonian concordance) |
| `hurrian` | `7.1879` | #4 |
| `anatolian` | `7.4262` | #5 |

## 5. What It Proves & Honest Limits

1. **Strong Knossian continuity without any spelling renderer:** Linear A overlaps Knossos-only Linear B personal names (`16/830` vs `1/656` at Pylos, `p = 0.000685`) and place names (`5/114` vs `0/238`, `p = 0.003354`), explaining why general Knossos-heavy Linear B tablets rank `#1` in the baseline 5-pool run.
2. **Cultural milieu, not standalone language identification:** Once Linear B is restricted to explicitly Mycenaean Greek personal names, **LBA Levantine Semitic personal names rank `#1`** ahead of Mycenaean Greek and external Anatolian seal owners (`+0.22–0.29` bits/sign, `p_full12 = 0.042–0.096`), while Pylos Greek PNs cleanly calibrate as Greek (`p = 0.00200` on both alphabets). However, holding `{J, W, Q, Z}` fixed (`COMMON8`) moves Linear A's targeted `p` to `0.80–0.90`. Test H therefore remains a **cultural and onomastic diagnostic**, not an independent genetic language-identification proof.
