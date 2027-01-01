---
name: models/language-id-kernel/kernels/d-anchors
title: "Test D: Pre-Linguistic Semantic Anchors"
desc: "Eight anchors scored against four families. The retrospective comparison measures the lead over the strongest rival under sign and concept permutations."
tags: [linear-a, kernel-d, anchors, primary]
created: 2026-11-23T19:35:00Z
updated: 2027-01-01T20:03:18Z
---

# Test D: Pre-Linguistic Semantic Anchors

[[models/language-id-kernel/kernels/_index|..]]

***

## 1. Role & Reproduction

- **Script:** `models/language-id-kernel/anchors_d.py` + `stress_test_cd.py`
- **Unit Test:** `models/language-id-kernel/tests/test_anchors_d.py`
- **Run Ledgers:** `runs/kaphtor-kernel-linear-a-2027-01-01.json`, `runs/stress-test-cd-2027-01-01.json`; as signed, `runs/kaphtor-kernel-linear-a-20261122T222434Z.json`, `runs/stress-test-cd-2026-11-22.json`
- **Channel Classification:** **Primary phonetic comparison** (core phonetic driver of `A+B+D`)
- **Command:** `uv run --no-sync python models/language-id-kernel/anchors_d.py --calibrate --run-linear-a --n-perm 10000`

## 2. Method & Statistic

Scores **eight Linear A words whose meanings are fixed pre-linguistically** by tablet arithmetic or adjacent vessel/grain logograms before any language is named. Each modeled language supplies a bounded synset (4–7 core attested lexemes per concept, the same number for each rival), forward-spelled through `render/c_render.word` + glide rule and scored by Bayesian marginal log-likelihood (log-mean-exp over synset) against $B = 10{,}000$ consonant-series grid permutations.

A synset word $u$ gives the Linear A word $w$, of $n$ signs, the probability

$$P(w \mid u, n) = \frac{\exp(-\beta\, d(w, u))}{\sum_{v} \exp(-\beta\, d(v, u))}$$

where $d \in [0, 1]$ is the CV edit distance to the nearest spelling of $u$, $\beta = 6.0$, and $v$ runs over every word of $n$ signs that the 59 agreed Linear B values can write. The sum is exact. The probabilities therefore add to one for every synset word, and a ratio of two languages' likelihoods is a Bayes factor under this spelling model. $\beta$ is a chosen constant, and the ratio moves with it and with the word lists.

## 3. Data Called Upon

- **Target (`LINEAR_A_ANCHORS_STRICT`):** `KU-RO` (`TOTAL`), `KI-RO` (`DEFICIT`), `A-KA-NU`, `SU-PU`, `PA-TA-QE`, `KA-DI` (`VESSEL_CUP`), `KU-NI-SU`, `PA-RA` (`GRAIN`).
- **Calibration target (`LINEAR_B_ANCHORS`):** `TO-SO` (`TOTAL`), `O-PE-RO` (`DEFICIT`), `TI-RI-PO` (`VESSEL_CUP`), `DI-PA` (`VESSEL_CUP`), `SI-TO` (`GRAIN`), `WO-NO` (`WINE`).
- **Reference:** Self-contained bounded synsets for Semitic, Greek, Anatolian, and Hurrian + `render/series.json` (zero external files required; audited blind without hand-curation by [[models/language-id-kernel/kernels/j-auto-anchors|Test J]]).
- **Words added to the signed lists:** Greek `kados` (κάδος, Beekes 2010, 614), and `aganni` for Anatolian and Hurrian (CAD A/1, 142–143; Laroche 1980, 37). The Semitic list had both vessel words, as `kadu` and `aganu`, and its rivals lacked them.
- **What changed since the signed run:** the signed run compared closeness scores, $\exp(-\beta d)$ without the sum above, and gave `ΔLL = +13.585` (~794,000 : 1). On that score the two added words bring it to `+11.717` (~123,000 : 1). The normalized likelihood, with the same words, gives `+12.374` (~237,000 : 1). `p` is `0.00010` in all three.

## 4. Calibration Gate (`B = 10,000`)

- **Linear B Gate:** **PASS**
  - **Greek:** `LL = -42.156`, **`Z_perm = +8.00`**, **`p_perm = 0.00010`** (`0/10,000`)
  - Anatolian (IE cousin): `LL = -54.880` (`Z_perm = +3.00, p = 0.0027`, $\Delta\text{LL} = -12.72$)
  - Hurrian: `LL = -57.449` (`Z_perm = +1.24, p = 0.117`)
  - **Semitic (rejected):** `LL = -57.956` (`Z_perm = +1.36, p = 0.100`)

## 5. Linear A Results & 11-Way Ablations (`runs/stress-test-cd-2027-01-01.json`, `B = 10,000`)

| Language | `LL` | `Z_perm` | `p_perm` |
| --- | ---: | ---: | ---: |
| **Semitic** | **`-58.366`** | **`+7.46`** | **`0.00010`** |
| Hurrian | `-70.740` | `+3.62` | `0.00130` |
| Anatolian | `-74.311` | `+2.35` | `0.01840` |
| Greek | `-74.949` | `+2.35` | `0.01580` |

Each rival also beats most scrambled grids on its own (`p ≤ 0.0184`), so the `p` alone does not separate the languages. The margin, `ΔLL`, has to be read with it.

| Subset | $n$ | Winner | Semitic `LL` | $\Delta\text{LL}$ vs. Runner-Up | `Z_perm` | `p_perm` |
| --- | ---: | --- | ---: | ---: | ---: | ---: |
| **`FULL_8`** | **8** | **Semitic** | **`-58.366`** | **`+12.374`** (~237,000 : 1) | **`+7.46`** | **`0.00010`** |
| `DROP_KU-RO` | 7 | Semitic | `-52.763` | `+9.709` | `+7.68` | `0.00010` |
| `DROP_KI-RO` | 7 | Semitic | `-52.790` | `+12.237` | `+7.74` | `0.00010` |
| `DROP_A-KA-NU` | 7 | Semitic | `-49.411` | `+11.553` | `+7.54` | `0.00010` |
| `DROP_SU-PU` | 7 | Semitic | `-53.264` | `+9.072` | `+6.58` | `0.00010` |
| `DROP_PA-TA-QE` | 7 | Semitic | `-45.967` | `+12.139` | `+7.48` | `0.00010` |
| `DROP_KA-DI` | 7 | Semitic | `-52.466` | `+11.205` | `+7.74` | `0.00010` |
| `DROP_KU-NI-SU` | 7 | Semitic | `-49.553` | `+9.900` | `+6.71` | `0.00010` |
| `DROP_PA-RA` | 7 | Semitic | `-52.347` | `+10.803` | `+6.96` | `0.00010` |
| **`DROP_3_TRADE_LOANS`** (`A-KA-NU`, `KU-NI-SU`, `KA-DI`) | **5** | **Semitic** | **`-34.698`** | **`+7.910`** (~2,720 : 1) | **`+6.30`** | **`0.00010`** |
| **`ARITHMETIC_ONLY_2`** (`KU-RO`, `KI-RO`) | **2** | **Semitic** | **`-11.179`** | **`+2.803`** (~16.5 : 1) | **`+4.63`** | **`0.00640`** |

## 6. How often does the lead recur?

[@Dionysus8535](https://github.com/Dionysus8535) developed the rival-margin comparison adapted here.

Run `python3 models/language-id-kernel/stress_test_cd.py --margins` for the retrospective comparisons. The command checks the existing Linear B gate first and prints JSON without overwriting a ledger. The statistic uses unrounded log-likelihoods and the same mapping for all four arms. Each draw compares Semitic with Hurrian, with the highest-scoring rival on that draw, and separately compares the two highest scores regardless of language. In Linear B the focal arm is Greek.

| Comparison | Linear A, Semitic +12.374 over Hurrian | Linear B, Greek +12.724 over Anatolian |
| --- | ---: | ---: |
| Fixed pair, full grid | 6 / 19,958,400 | 12 / 3,991,680 |
| Best rival on each grid | 6 / 19,958,400 | 10 / 3,991,680 |
| Any winner over second on each grid | 6 / 19,958,400 | 10 / 3,991,680 |
| Any winner, eight complete consonant series | 1 / 40,320 | 2 / 40,320 |
| Any winner, concepts reassigned with signs fixed | 1 / 840 | 1 / 360 |
| Same, within each word length | 1 / 180 | 1 / 48 |

Exact tails count ties and the observed arrangement. Each assignment of the eight used Linear A series or seven Linear B series represents equally many full permutations. The twelve-series shuffle can create unavailable syllables. The eight complete series preserve the sign inventory. Concept permutations keep the number of words per concept. Only the observed labeling reaches the observed lead, even allowing any family to win.

The separate 10,000 draws use seed 20261122 and the add-one estimate. For the largest lead by any family, ten of the eleven subsets have zero exceedances. Arithmetic alone has 63 and misses the strict Bonferroni cutoff across these eleven subsets. This retrospective family is separate from the eleven suite-wide tests. The original suite correction still uses the individual score.

With signs and meanings fixed, Semitic scores higher than Hurrian on all eight words. Independently reversing each word's paired difference gives a one-sided tail of 1/256. Reversing entire concept groups together gives 1/16 (0.0625), the smallest possible with four groups. Both calculations assume the chosen units can exchange scores under the null. Shared vocabulary and repeated contexts limit independence. The grid tails measure sensitivity to sign assignments. They cannot establish that Hurrian generated the data or rule it out.

## 7. Scope of the evidence

Under these curated word lists, Semitic leads after all eight single-word omissions, removal of the three possible trade loans (`~2,720 : 1`), and pure arithmetic (`KU-RO`/`KI-RO`) alone, where the margin is small (`~16.5 : 1` over Hurrian). Because its bounded synsets are curated, [[models/language-id-kernel/kernels/j-auto-anchors|Test J]] checks the same anchor class using automated dictionary extraction. The shared words limit independence. The words the three tests share are set out in [[models/language-id-kernel/multiple-testing|Multiple Testing & Shared Data]]. For an exploratory sensitivity study scaling the same synsets to `n = 8 → 13` zero-`KA-PA` anchors (`~446,000 : 1` strict-LB, `~912,000–15.7M : 1` with `HT 31 PA₃` vessels), see [[models/language-id-kernel/kernel-d-sensitivity-expansion|Hypothetical Test D′ (`n = 8 → 13`)]].
