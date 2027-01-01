---
name: models/language-id-kernel/kernel-d-sensitivity-expansion
title: "Hypothetical Test D′: Post-Registration Sensitivity Study (n = 8 → 13 Anchors)"
desc: "Exploratory post-registration sensitivity study quantifying how Test D's pairwise Bayes factors scale from 8 to 9–13 pre-linguistic anchors (zero KA-PA inflation) under the same synsets as Test D."
tags: [linear-a, kernel-d, anchors, sensitivity, exploratory]
created: 2026-11-27T10:46:00Z
updated: 2027-01-01T18:45:00Z
---

# Hypothetical Test D′: Post-Registration Sensitivity Study (n = 8 → 13 Anchors)

[[models/language-id-kernel/_index|..]]

***

> **Methodological Status — Post-Registration Exploratory Sensitivity Study:**
> [[models/language-id-kernel/kernels/d-anchors|Test D]] keeps the eight anchors that were signed (`anchors_d.py`, `n = 8`, `~237,000 : 1`). This study evaluates a standalone script (`sensitivity_d_prime.py`) using `anchors_d.py`'s own `SYNSETS`, `cv_distance`, and `beta = 6.0` scorer across expanded pre-linguistic anchor tiers (`n = 8 → 13`)—including **blind untranslated `DA-RO-PA` (`HT 38 *403-VS`)** and **`HT 31`'s three `PA₃` (`AB 56`) vessel drawings**. No Semitic word was added for the new anchors. The word lists have two words the signed ones lacked, Greek `kados` and, for Anatolian and Hurrian, `aganni`; both favor the rivals, and every figure here includes them.

- **Script:** `models/language-id-kernel/sensitivity_d_prime.py` (unit test: `tests/test_sensitivity_d_prime.py`)
- **Reproduce bit-for-bit:** `uv run --no-sync python models/language-id-kernel/sensitivity_d_prime.py --check models/language-id-kernel/runs/kernel-d-sensitivity-2026-11-27.json`
- **Ledger:** [`runs/kernel-d-sensitivity-2026-11-27.json`](runs/kernel-d-sensitivity-2026-11-27.json) (`B = 10,000`, `seed = 20261122`, full-precision `delta_ll` and `exp(delta_ll)`, SHA-256 of `anchors_d.py` & `SIGNATURE.txt`)
- **Zero-Curation Companion:** [[models/language-id-kernel/kernels/j-auto-anchors|Test J]] (`runs/auto-anchors-j-standalone-2026-11-25.json`)

---

## 1. Epigraphic Hygiene & Tier Definitions (Why `KA-PA` Is Quarantined)

Every word added to the clean sensitivity ladder (`D_PURE_8` through `D_EXT_13_POTO`) is fixed pre-linguistically by a **literal vessel drawing (`HT 31` / `HT 38`)** or **tablet arithmetic (`HT 122b` `PO-TO-KU-RO`)**, with every epigraphic caveat separated by tier:

- **Why `KA-PA` is excluded from all clean tiers:** Although `auto_anchors_j.py` inherited `KA-PA` (`BOWL`) from its `HT 140` oil-list occurrence (`KA-PA ½` beside `OLE+U`), `corpus.json` contains **zero vessel pictograms** for `KA-PA`; 4 of its 6 attestations (`HT 6a`, `HT 94a`, `HT 102`, `HT 105`) are tablet-initial personnel/grain headings, and `data/linear-a/lexicon.json` itself classes `KA-PA` primarily as a toponym (`village, settlement`). Including `KA-PA` inflates the `D_EXT_12` Bayes factor by `~4.8×` (`+1.56` nats). It is therefore **excluded** from the clean ladder and quarantined to a single bottom comparison row (`D_EXT_13_WITH_KAPA`).
- **Base-tier epigraphic notes (inherited from `D_BASE_8`):** `A-KA-NU` (`KN Zc 7`) is Gordon's segmentation of continuous `A-KA-NU-ZA-TI` on an inked clay cup; `KA-DI` (`ZA 15b`) stands before `VIN 3`; `PA-RA` (`HT 128a`) is a tablet heading above `GRA` entries (and recurs dotted on `PH 3a` beside `MA+RU`). `D_PURE_8` and `D_VESSEL_11` test dropping `PA-RA` explicitly.
- **`PA₃` (`AB 56`) doublet-folding disclosure:** `render/signs-a5-proposed.json` (§15 ruling 3) leaves `PA3` opaque. Strict-LB tiers (`pa3_folded = false`) keep `signs-a5-proposed.json` unmodified; `PA₃` tiers (`pa3_folded = true`) explicitly set `PA3 -> ("P", "a")` on `HT 31`'s three literal vessel drawings (`QA-PA₃`, `KA-RO-PA₃`, `SU-PA₃-RA`).

---

## 2. Exact `B = 10,000` Odds Ladder (`runs/kernel-d-sensitivity-2026-11-27.json`, `seed = 20261122`)

| Hypothetical Tier | `n` | `PA₃` Fold? | Sign / Inclusion Scope | Winner vs. Runner-Up | `ΔLL` | **Pairwise BF (`exp(ΔLL)`)** | Semitic `LL` | Semitic `Z` (`p_perm`) | Runner-Up `Z` (`p_perm`) |
| --- | ---: | :---: | --- | --- | ---: | ---: | ---: | --- | --- |
| **`D_BASE_8`** | `8` | No | Test D (strict LB) | **Semitic** vs. Hurrian | `+12.3741` | **`~237k : 1`** (`236,600`) | `-58.366` | `+7.46` (`0.00010`) | `+3.62` (`0.00130`) |
| **`D_PURE_8`** | `8` | No | Strict LB (`-PA-RA`, `+` blind `DA-RO-PA` `HT 38`) | **Semitic** vs. Hurrian | `+11.4366` | **`~93k : 1`** (`92,648`) | `-64.075` | `+7.08` (`0.00010`) | `+3.44` (`0.00240`) |
| **`D_STRICT_9`** | `9` | No | All strict LB (`D_BASE_8` + blind `DA-RO-PA`) | **Semitic** vs. Hurrian | **`+13.0073`** | **`~446k : 1`** (`445,634`) | `-70.094` | `+7.46` (`0.00010`) | `+3.51` (`0.00200`) |
| **`D_VESSEL_11`** | `11` | Yes | `D_PURE_8` + `3` `HT 31` `PA₃→PA` vessels (`-PA-RA`) | **Semitic** vs. Hurrian | **`+13.7232`** | **`~912k : 1`** (`911,781`) | `-93.454` | `+6.69` (`0.00010`) | `+3.11` (`0.00400`) |
| **`D_EXT_12`** | `12` | Yes | `D_STRICT_9` + `3` `HT 31` `PA₃→PA` vessels | **Semitic** vs. Hurrian | **`+15.2938`** | **`~4.39M : 1`** (`4,385,619`) | `-99.472` | `+6.88` (`0.00010`) | `+3.15` (`0.00250`) |
| **`D_EXT_13_POTO`** | `13` | Yes | `D_EXT_12` + `PO-TO-KU-RO` *(notes `KU-RO` overlap)* | **Semitic** vs. Hurrian | **`+16.5712`** | **`~15.7M : 1`** (`15,731,469`) | `-114.774` | `+6.68` (`0.00010`) | `+3.00` (`0.00290`) |
| **`D_NO_LOANS_STRICT_6`** | `6` | No | Strict LB (`D_STRICT_9` minus `A-KA-NU, KU-NI-SU, KA-DI`) | **Semitic** vs. Hurrian | `+8.5434` | **`~5,133 : 1`** | `-46.425` | `+6.06` (`0.00010`) | `+1.94` (`0.04080`) |
| **`D_DROPK_STRICT_4`** | `4` | No | Strict LB `K`-free (`SU-PU, PA-TA-QE, PA-RA, DA-RO-PA`) | **Semitic** vs. Greek | `+4.0673` | **`58.4 : 1`** | `-35.247` | `+4.06` (`0.00050`) | `+1.79` (`0.04540`) |
| **`D_NO_LOANS_PA3_9`** | `9` | Yes | `PA₃`-folded (`D_EXT_12` minus 3 trade loans; zero `KA-PA`) | **Semitic** vs. Greek | `+10.6085` | **`~40,478 : 1`** | `-75.804` | `+5.42` (`0.00010`) | `+1.96` (`0.03330`) |
| **`D_DROPK_PA3_6`** | `6` | Yes | `PA₃`-folded `K`-free (`D_EXT_12` minus all `K`-series) | **Semitic** vs. Anatolian | `+4.7493` | **`115.5 : 1`** | `-54.200` | `+3.46` (`0.00080`) | `+1.48` (`0.06699`) |
| *`D_EXT_13_WITH_KAPA`* | *`13`* | *Yes* | *Quarantined: `D_EXT_12` + disputed `HT 140` `KA-PA` (no pictogram)* | *Semitic vs. Hurrian* | *`+16.8522`* | *`~20.8M : 1` (`20,835,484`)* | *`-105.130`* | *`+6.50` (`0.00010`)* | *`+3.07` (`0.00270`)* |

---

## 3. Per-Anchor Breakdown on Clean `D_EXT_12` (Test D's `SYNSETS`, Zero `KA-PA`)

Because the `SYNSETS` were **not** edited to fit the added anchors, three vessel words score better for Greek or Anatolian than for Semitic—yet Semitic's net Bayes factor still scales from `~237k : 1` (`D_BASE_8`) to **`~446k : 1`** (`D_STRICT_9`) and **`~4.39M : 1`** (`D_EXT_12`). A longer word has more possible spellings, so its `LL` is lower for every language:

| Anchor | Slot | Semitic Best Match (`d`, `LL`) | Hurrian `LL` | Greek `LL` | Anatolian `LL` | Net Effect vs. Rivals |
| --- | --- | --- | ---: | ---: | ---: | --- |
| `KU-RO` | `TOTAL` | `kullu` (`0.175`, **`-5.603`**) | `-8.268` | `-7.921` | `-8.994` | Semitic `+2.32` vs. Greek |
| `KI-RO` | `DEFICIT` | `kilu` (`0.175`, **`-5.576`**) | `-5.713` | `-8.172` | `-6.981` | Semitic `+0.14` vs. Hurrian |
| `A-KA-NU` | `VESSEL_CUP` | `aganu` (`0.000`, **`-8.955`**) | `-9.776` | `-12.219` | `-9.791` | Semitic `+0.82` vs. Hurrian *(`aganni`)* |
| `SU-PU` | `VESSEL_CUP` | `suppu` (`0.000`, **`-5.101`**) | `-8.404` | `-8.479` | `-7.827` | Semitic `+2.73` vs. Anatolian |
| `PA-TA-QE` | `VESSEL_CUP` | `karpatu` (`0.617`, `-12.399`) | `-12.634` | `-12.252` | **`-12.245`** | Anatolian `+0.15` vs. Semitic |
| `KA-DI` | `VESSEL_CUP` | `kadu` (`0.175`, **`-5.900`**) | `-7.069` | `-6.627` | `-7.921` | Semitic `+0.73` vs. Greek *(`kados`)* |
| `KU-NI-SU` | `GRAIN` | `kunišu` (`0.000`, **`-8.813`**) | `-11.287` | `-12.051` | `-12.294` | Semitic `+2.47` vs. Hurrian |
| `PA-RA` | `GRAIN` | `barru` (`0.175`, **`-6.018`**) | `-7.589` | `-7.228` | `-8.259` | Semitic `+1.21` vs. Greek |
| `DA-RO-PA` *(blind)* | `VESSEL_CUP` | `karpatu` (`0.487`, `-11.728`) | `-12.361` | **`-11.355`** | `-11.998` | Greek `+0.37` *(still `+0.63` vs. #2 Hurrian)* |
| `QA-PA₃` *(PA₃ fold)* | `VESSEL_CUP` | `karpatu` (`0.533`, **`-7.671`**) | `-8.603` | `-8.042` | `-7.818` | Semitic `+0.15` vs. Anatolian *(Semitic `/q/` renders `K`, not `Q`)* |
| `KA-RO-PA₃` *(PA₃ fold)* | `VESSEL_CUP` | `karpatu` (`0.275`, **`-10.425`**) | `-11.713` | `-11.112` | `-11.597` | Semitic `+0.69` vs. Greek |
| `SU-PA₃-RA` *(PA₃ fold)* | `VESSEL_CUP` | `suppu` (`0.367`, `-11.283`) | `-11.349` | `-11.851` | **`-10.804`** | Anatolian `+0.48` *(still `+0.07` vs. #2 Hurrian)* |

Key mechanisms confirmed by per-anchor decomposition:
1. **Why `D_STRICT_9` (`+ DA-RO-PA` alone) rises from `~237k : 1` to `~446k : 1`:** Although untranslated `DA-RO-PA` favors Greek by `0.37` nats, it still beats #2 Hurrian by `+0.63` nats (`~1.9×`).
2. **Why `D_EXT_12` (`~4.39M : 1`) rises further without synset tuning:** Against #2 Hurrian, `KA-RO-PA₃` adds `+1.29` nats, `QA-PA₃` `+0.93` and `SU-PA₃-RA` `+0.07` (it favors Anatolian, because `zubāra` is absent from the synset), `+2.29` nats together.
3. **Strict-LB ablations survive without `PA₃` or `KA-PA`:** Removing all three trade-loan suspects (`D_NO_LOANS_STRICT_6`) holds **`~5,133 : 1`** (`Z = +6.06, p = 0.00010`), and removing every `K`-series word (`D_DROPK_STRICT_4`) holds **`58.4 : 1`** (`Z = +4.06, p = 0.00050`).

---

## 4. How to Interpret `~446k–15.7M : 1`

- **Within the tested closed model space** (`semitic`, `greek`, `anatolian`, `hurrian`, conditioned on Linear B sign values), a pairwise `1%` prior for Semitic against the runner-up becomes `99.96%` on `D_BASE_8` (`~237k : 1`), `99.98%` on `D_STRICT_9` (`~446k : 1`) and above `99.99%` on `D_EXT_13_POTO` (`~15.7M : 1`). These hold only if the spelling model and its constant `beta = 6.0` do.
- **How far the word lists move these figures:** two vessel words added to the rivals' lists divided the `D_BASE_8` ratio by about `6.5`, as measured before the likelihoods were normalized. A Bayes factor from curated lists is good to an order of magnitude at most.
- **Why Test D stays at `n = 8`:**
  1. **Pre-registration integrity:** The eight anchors are the ones signed before the run. Added anchors are reported here, apart from Test D.
  2. **Model-assumption ceiling, not sample-size ceiling:** Above `~1,000 : 1`, further multiplication of a curated pairwise likelihood ratio does not answer the remaining non-random critiques—curated-synset bias, loanword borrowing, sign-value error, or an unattested extinct isolate. Curated lists are met by **zero-curation [[models/language-id-kernel/kernels/j-auto-anchors|Test J]]** (`LA_VESSEL_CLEAN_8`, Akkadian `p_concept = 0.01190`), and sign-value error by **[[models/language-id-kernel/kernels/l-homomorph|Test L]]**'s corruption stress-tests. Both use words that Test D uses, so neither is independent of it ([[models/language-id-kernel/multiple-testing|Multiple Testing & Shared Data]]).
