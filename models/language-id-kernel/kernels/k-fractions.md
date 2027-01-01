---
name: models/language-id-kernel/kernels/k-fractions
title: "Test K: Fractions and Tablet Arithmetic"
desc: "Fraction values after Corazza et al. (2021), amounts predicted from the entries before them, and the accounting words compared with three languages."
tags: [linear-a, kernel-k, metrology, fractions, corazza-2021]
created: 2026-11-24T00:00:00Z
updated: 2027-01-02T01:05:12Z
---

# Test K: Fractions and Tablet Arithmetic

[[models/language-id-kernel/kernels/_index|..]]

**The arithmetic supports reading `KU-RO` as a total. It leaves `KI-RO` open.** On seven different Haghia Triada tablets the quantities before `KU-RO` predict its amount exactly. Four of these equations distinguish addition from counting entries. Only one `KI-RO` amount fits subtraction. With that tablet held out, the other tablets supply no successful subtraction example for this marker.

## Predicting the amount

The scan in Stage K1 below searches backwards from a visible amount for any sequence that adds to it. The prediction hides the amount and fixes each rule’s inputs before scoring. Both methods use material already inspected by the researchers. The [prediction ledger](../runs/accounting-k-predictions.json) retains every eligible row and failed forecast.

| Marker | Eligible rows | Objects | Predictions made with the object held out | Correct | Abstentions |
|---|---:|---:|---:|---:|---:|
| `KU-RO` | 18 | 14 | 18 | 7 | 0 |
| `KI-RO` | 5 | 3 | 4 | 0 | 1 |
| `PO-TO-KU-RO` | 1 | 1 | 0 | 0 | 1 |

The seven successful `KU-RO` predictions remain the same when holding out each scribal group. All unassigned hands form a single group. The eleven misses matter. A list may be incomplete, involve different commodities, span columns or use another convention. This run makes no repairs to force a balance.

### Where the sums work

Locators refer to one-based rows of `words` in the [corpus](../../../data/linear-a/corpus.md). The edition’s token rows can differ from lines on the physical object. The ledger also gives each marker’s zero-based word index.

| Face and row | Earlier amounts | Predicted and observed | Does counting entries give the same answer? |
|---|---|---:|---|
| HT 104 · 5 | 45½ + 20½ + 29 | 95 | No |
| HT 11b · 8 | 40 + 30 + 50 + 30 + 30 | 180 | No |
| HT 89 · 6 | 23 + 22 + 24 + 13 + 5 | 87 | No |
| HT 9b · 12 | 3 + 3 + 8 + 2 + 2 + 2 + 4 | 24 | No |
| HT 88 · 11 | Six entries of 1 | 6 | Yes |
| HT 94b · 7 | Five entries of 1 | 5 | Yes |
| HT 117a · 12 | Ten entries of 1 | 10 | Yes |

Only `SA-RU` on HT 95a also matches a running sum (10 + 10 = 20). The nine `KU-RO` hits of the K1 scan include HT 25b, where two preceding entries carry `VIR+[?]`, and HT 127b, where reaching 292 requires the erased 14. Treating erasures as absent gives 278 on HT 127b. Reinstating the erased material restores that eighth match. Stopping at every erased row leaves seven. The Bennett and Corazza tables give the same seven matches. HT 104 includes halves, which the two tables value alike.

### How unusual is the concentration under one marker?

The question of totals comes from the K1 scan. The statistic is the **largest number of distinct objects** with an exact running sum under any one raw marker. For each comparison, the winning marker is free to change. Multiple hits on one object can contribute only one vote to the same marker and rule.

| Reassignment of whole marker sequences | Highest count | At least that high | Exact one-sided p |
|---|---:|---:|---:|
| Same site and number of entries | 7 | 672 / 23,708,160 | 0.0000283 |
| Same, excluding prefixes entirely in units of one | 4 | 240 / 241,920 | 0.000992 |
| Same site, number of entries **and scribal group** | 7 | 10 / 30 | 0.3333 |

Within each group, exchange the complete ordered marker sequences between runs without replacement. The numerical lists, marker frequencies, repetitions within a run and positions stay intact. Only destinations containing an exact sum can affect this statistic. The denominators count assignments to those destinations, each with the same number of completions. Matching on scribal group leaves five of the seven successful positions fixed. This stricter check is inconclusive.

A broader question allows **any of the six rules** to win. In 19,999 draws (seed 20261124), shuffling amounts inside each run gave at least seven successful objects for one marker and rule in 117 draws (`p = 0.00590`). Exchanging whole marker sequences by site and run length gave 2,344 such draws (`p = 0.11725`). Both Monte Carlo tails use `(extreme + 1)/(draws + 1)`. The result depends on what is exchangeable. In particular, moving amounts can destroy a convention of placing large quantities last. The small exact tail above is specific to addition.

### Reading the KI-RO evidence

HT 34, physical line 6, has `SA+MU+KU 100`, `PA₃ 70` and `KI-RO 30 [[7]]` (token rows 10–12). Excluding the erased 7 gives **100 − 70 = 30**. The [SigLA record](../../../data/linear-a/sigla_db.md) identifies `AB67` and `AB02` at positions 23–24 and marks position 25 erased and unread. It supplies no independent numerical confirmation of 30. Both stopping at the erasure and counting the erased 7 remove the subtraction hit. A partition of 100 into two allocations also balances. The equation alone cannot tell us whether anything was owed.

The corpus has fifteen exact `KI-RO` tokens on ten objects. Their different contexts matter.

- **Five numerical targets.** HT 34 supplies the only match. On HT 15, 684 − 570 gives 114 against the recorded 400. On HT 123+124a the three eligible amounts in rows 3, 6 and 12 also miss. The adjacent entries involve different columns, so these failures concern this simple rule.
- **Four headings.** HT 88, HT 94b and HT 117a contain `KI-RO` in the heading before lists of ones that close with `KU-RO`. HT 37 has a heading followed by two usable amounts. A heading supplies no subtraction target.
- **Six other occurrences.** HT 1 lacks two preceding amounts. On HT 30 the nearer marker is `CYP`. HT 93b and two further occurrences on HT 123+124a have damage. The token arrays on HT 123+124b differ in length.

`PO-TO-KU-RO` has one eligible same-face prediction on HT 122b. A sum across faces would require a separate rule. Nothing here assigns that compound an independent second vote for `KU-RO`.

### What the program sees

1. Inspect the 1,719 records and restrict forecasts to the 434 tablet faces. Record all five pairs of unequal token arrays. Three are tablets (HT 120, HT 123+124b and PE 2). Use [Kaphtor’s catalogue grouping](../../../docs/corpus-census.md) to keep all faces of the same object together.
2. Read exact Unicode quantities from `words`. Use parallel transcription marks for damage and cancellation. Ignore explicitly erased tokens in the main reading. Break a run at a heading, separator, uncertain entry, unrecognized value or row without an interpretable marker and trailing amount. The last raw sign group before an amount identifies the marker. No word meanings, root assignments or dictionary entries enter these forecasts.
3. The 102 runs with at least three entries give **332 target rows, 194 markers and 79 objects**. For each row after the first two, predict the sum so far, opening amount minus subsequent entries, sum of the last two, penultimate minus last, entry count, and last amount. Compute with exact fractions. Retain every tie.
4. For each marker, use the rule with the most distinct successful training objects. Exclude the entire target object or scribal group from selection. Abstain when no rule has positive support or the best rules tie. The reassignment counts above measure the maximum association in the full search. The held-out forecasts separately measure prediction.

### Can these two words identify a language?

Stage K2 **supplies** TOTAL for `KU-RO` and DEFICIT for `KI-RO`. Semitic leads on the similarity score (`p = 0.00720` against its own scrambled grids). Sumerian also clears that grid test (`p = 0.03079`). The [suite correction](../multiple-testing.md) uses this figure.

The [direct comparison](../runs/accounting-k-direct.json) uses [J’s normalization](j-auto-anchors.md), with credit to [@Dionysus8535](https://github.com/Dionysus8535) for the rival comparison adapted in D and J. It keeps K’s three dictionaries and cap of 40. It requires Greek to lead the strongest rival on Linear B with a one-sided grid tail at most 0.05. Greek leads Sumerian by only 0.144 nats. **21,456 of 40,320** shared consonant grids yield at least this lead (`p = 0.5321`). Swapping the two meanings improves the Greek margin. Only two assignments exist, so even the smallest attainable meaning tail is ½. The control failed and the runner stopped before scoring Linear A. The arithmetic result supports a function for `KU-RO`. It does not identify the language.

[Prediction and scoring code](../accounting_k.py) · [Regression checks](../tests/test_accounting_k.py)

## 1. Role & Reproduction

- **Script:** `models/language-id-kernel/fractions_k.py`
- **Unit Test:** `models/language-id-kernel/tests/test_fractions_k.py`
- **Run Ledger:** `runs/kernels-kl-2027-01-01.json` (`kernel_k`); first run, `runs/kernels-kl-2026-11-24.json`
- **Primary Reference:** Corazza, M., S. Ferrara, B. Montecchi, F. Tamburini, & M. Valério (2021), "The mathematical values of fraction signs in the Linear A script: A computational, statistical and typological approach", *Journal of Archaeological Science* 125: 105214 (`10.1016/j.jas.2020.105214`); full constraint-programming specification (`3,794,740` valid assignments ranked by four objective metrics) in Corazza (2024, Ch. 5).
- **Comparative Epigraphic & 3D Autopsy Context:** Negri (2023, pp. 209–220) documents the unresolved `HT 9a` vs. `PE 1` `J`/`E` fraction tension, the `MA Wc <5>b CER1'E' 4` ration-unit bridge toward Linear B concrete metrograms, and CH↔LA boundary texts (`#068`, `#122`); Ravanelli, Lastilla & Ferrara (2022), Ravanelli et al. (2025), and Jasink, Faralli & Kruklidis (2017) define the focus-stacked macro-photogrammetry, Radiance Scaling, and INSCRIBE/MUSINT II 3D workflows directly applicable to the 5-item epigraphic conflict ledger below.

The amount predictions and dictionary comparisons answer separate questions. The direct comparison requires NumPy in the project environment (Python 3.12 or later). All commands use shipped inputs.

Run from the repository root.

```bash
uv run --no-sync python models/language-id-kernel/fractions_k.py --predict --json
uv run --no-sync python models/language-id-kernel/fractions_k.py --direct-margin --json
uv run --no-sync python models/language-id-kernel/fractions_k.py --no-lid
uv run --no-sync python models/language-id-kernel/fractions_k.py --autopsy-conflicts
uv run --no-sync python models/language-id-kernel/fractions_k.py --n-perm 5000
```

## 2. Method & Statistic

1. **Stage K0 (Language-Free Arithmetic & 3D Autopsy Ledger):** Parses raw Aegean Unicode numerals (`U+10107..U+1012A`) and Linear A fraction glyphs (`U+10740..U+10755`) directly from `data/linear-a/corpus.json` using Corazza et al. (2021) Table 4 optimal values (`J=1/2, E=1/4, F=1/8, D=1/6, B=1/5, K=1/10, H=1/16, A=1/24, L2=1/20, L3=1/30, L4=1/40, L6=1/60, X=1/12, W=2/5, JE=3/4, DD=1/3`), compares exact sum balances against the older Bennett/GORILA convention, and emits a machine-readable conflict ledger (`--autopsy-conflicts`) targeting residual epigraphic anomalies for 3D/RTI re-examination.
2. **Stage K1 (Blind Sum-Word Discovery):** Scans all 1,719 Linear A records with zero lexicon, etymology, or linguistic assumptions for any token followed by a numeral ($\ge 4$) equal to the exact contiguous sum of two or more preceding quantities.
3. **Stage K2.** The dictionary run assigns meanings to a pair and a triad in advance. It stops when Greek fails to win outright on Linear B, the Greek grid p exceeds 0.05 or Semitic also passes that grid.

## 3. Data Called Upon

- **Primary corpus (Stages K0–K1):** `data/linear-a/corpus.json` (`1,719` records; raw `words` Unicode glyphs and `transliteratedWords` tokens only).
- **Shipped open dictionaries (Stage K2, via `auto_anchors_j.py`):**
  - `semitic`: `data/contact/akkadian_lexicon.jsonl` (CC0 1.0) + `data/contact/hebrew_lexicon.jsonl` (CC BY 4.0 / PD)
  - `greek`: `data/share-alike/greek/lsj_glosses.jsonl` (`101,410` glossed LSJ entries; CC BY-SA 4.0)
  - `sumerian`: `data/share-alike/cuneiform/sumerian_epsd2_lexicon.jsonl` (`3,589` clean vocalized ePSD2 lemmas; CC0 1.0)
- **Linear B calibration targets:** `TO-SO` (`TOTAL`), `O-PE-RO` (`DEFICIT`).
- **Linear A accounting triad:** `KU-RO` (`TOTAL`), `PO-TO-KU-RO` (`TOTAL`), `KI-RO` (`DEFICIT`).

## 4. Stage K0–K1 Language-Free Output

- **Compound-fraction properness (`55` compound fractions across `1,719` records):** **Corazza et al. (2021) produces `0` strict `> 1` violations** (resolving `HT 27a` `JE+B` = `3/4 + 1/5 = 19/20 < 1`, leaving only two adjacent `J J` = `1` entries on `PH 9b` and `PH 22a`), whereas **Bennett legacy (`B = 1/3`) fails strictly `> 1`** on `HT 27a` (`3/4 + 1/3 = 13/12 > 1`).
- **Sum search.** Among 1,719 records, `KU-RO` ranks first with nine matches on HT 104, HT 117a, HT 11b, HT 127b, HT 25b, HT 88, HT 89, HT 94b and HT 9b (95, 10, 180, 292, 52, 6, 87, 5 and 24). No other marker exceeds one. All nine totals are integers. The addends can include fractions and erased material. The targeted prediction above fixes the start before checking the amount.
- **3D/RTI Epigraphic Conflict Ledger (`5` logged targets):**
  1. `HT 123+124a` (`*308` column): `H = A + 1/4` incompatible with Corazza Table 4 (`H = 1/16, A = 1/24`) under current GORILA reading.
  2. `HT 123+124a` (`KI-RO 6` column): `A711 (X)` fails to balance `KI-RO 6` for any `X < 1` under current reading.
  3. `KH 7a` Row 5 & `HT 89`: `A732 (JE = 3/4, 31x across 24 docs)` and `L2 = 1/20` fracture margins (`1.80` ration vs `[ ]18` worker count on `KH 7a`; `CYP 2 JE + NI 2 E = 5.0` on `HT 89`).
  4. `MA 10b`: Early Neopalatial MM IIIB 4-sided bar `*405+OMEGA (A713)` vessel-capacity ligature (`0` intact sum equations; cross-check against Cretan Hieroglyphic klasmatograms).
  5. `A709 (L)` exclusion (`8` corpus tokens across `6` docs): statistically rejected as an independent fraction sign by Corazza et al. (2021 fn. 2); check for damaged `L2`–`L6` strokes at fracture edges.

## 5. Stage K2 with supplied roles (`cap = 40`, `B = 5,000`, `seed = 20261124`)

### Linear B Calibration Gate (`TO-SO`, `O-PE-RO`)

| Language | `LL` | `Z_perm` | `p_perm` | Outcome |
| --- | ---: | ---: | ---: | --- |
| **Greek (LSJ)** | **`-7.811`** | **`+2.35`** | **`0.02200`** | **PASS (#1, `ΔLL = +0.269`)** |
| Sumerian (ePSD2) | `-8.081` | `+1.23` | `0.10778` | Rejected |
| Semitic (Akk+Heb) | `-10.097` | `+0.14` | `0.41712` | Rejected |

### Linear A Deduplicated Accounting Pair (`KU-RO`, `KI-RO`—matching Linear B's 2-word pair)

| Language | `LL` | `Z_perm` | `p_perm` | Outcome |
| --- | ---: | ---: | ---: | --- |
| **Semitic (Akk+Heb)** | **`-7.021`** | **`+3.31`** | **`0.00720`** | **PASS (#1, `ΔLL = +0.979` vs Greek, `+1.678` vs Sumerian)** |
| Greek (LSJ) | `-8.000` | `+1.62` | `0.05439` | Rejected, narrowly |
| Sumerian (ePSD2) | `-8.698` | `+2.29` | `0.03079` | #3 (`ΔLL = -1.678`), though it passes the grid |

### Linear A Full Accounting Triad (`KU-RO`, `PO-TO-KU-RO`, `KI-RO`)

| Language | `LL` | `Z_perm` | `p_perm` | Outcome |
| --- | ---: | ---: | ---: | --- |
| **Semitic (Akk+Heb)** | **`-11.338`** | **`+3.06`** | **`0.00540`** | **#1 (`ΔLL = +0.456` vs Greek, `+1.505` vs Sumerian)** |
| Greek (LSJ) | `-11.793` | `+2.68` | `0.00980` | #2 *(shared `K–R` double-counted via `PO-TO-KU-RO`)* |
| Sumerian (ePSD2) | `-12.842` | `+2.75` | `0.01660` | #3 *(shared `K–R` double-counted via `PO-TO-KU-RO`)* |

## 6. What the evidence supports

Adding `PO-TO-KU-RO` repeats the `K–R` sequence. The `LL` values measure log similarity. Their exponentiated differences cannot be interpreted as Bayes factors. [D](d-anchors.md), [J](j-auto-anchors.md) and K share words. K provides support for a total marker, while the proposed deficit meaning remains an assumption in the language comparison.
