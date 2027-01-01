---
name: models/language-id-kernel/kernels/f-acrophony
title: "Test F: Commodity Ligature Acrophony"
desc: "Signs joined to the grain, oil, wine and cloth logograms, compared with the first syllables of commodity words in four language families."
tags: [linear-a, kernel-f, acrophony, ligatures]
created: 2026-11-23T19:35:00Z
updated: 2027-01-02T15:42:23Z
---

# Test F: Commodity Ligature Acrophony

[[models/language-id-kernel/kernels/_index|..]]

***

## 1. Role & Reproduction

- **Script:** `models/language-id-kernel/acrophony_f.py`
- **Unit Test:** `models/language-id-kernel/tests/test_acrophony_f.py`
- **Channel Classification:** Auxiliary consonant-specific phonetic channel
- **Command:** `uv run --no-sync python models/language-id-kernel/acrophony_f.py --calibrate --run-linear-a --n-perm 10000`

## 2. Method & Statistic

Tests whether single-sign syllabic adjuncts ligatured onto `GRA` (grain), `OLE` (oil), `VIN` (wine), and `TELA` (textile) logograms match the initial CV syllable (acrophone) of candidate commodity terms and qualifiers across Semitic, Greek, Anatolian, and Hurrian under $B = 10{,}000$ consonant-series grid permutations.

## 3. Data Called Upon

- **Linear A Target (`n = 10`):** `GRA+KU`, `GRA+PA`, `GRA+QE`, `OLE+KI`, `OLE+MI`, `OLE+DI`, `OLE+TA`, `OLE+NE`, `OLE+RI`, `VIN+RA`.
- **Linear B Calibration Target (`n = 6`):** `OLE+PA`, `OLE+WE`, `OLE+A`, `GRA+PE`, `TELA+TE`, `TELA+PU`.
- **Reference:** Self-contained bounded commodity-qualifier synsets + frozen `render/series.json` (zero external files required).

## 4. Calibration Gate (Linear B Ligatures, `B = 10,000`)

- **PASS:**
  - **Greek:** `LL = -9.414`, **`Z_perm = +4.31`**, **`p_perm = 0.00070`**
  - Anatolian: `LL = -22.808` (`Z_perm = +1.62, p = 0.06029`)
  - Hurrian: `LL = -24.272` (`Z_perm = +0.54, p = 0.28057`)
  - **Semitic (rejected):** `LL = -27.853` (`Z_perm = +0.45, p = 0.36196`)

## 5. Linear A Results (`B = 10,000`)

| Language | `LL` | `Z_perm` | `p_perm` |
| --- | ---: | ---: | ---: |
| **Semitic** | **`-20.367`** | **`+5.53`** | **`0.00010`** (`0/10,000`, $\Delta\text{LL} = +28.17$) |
| Hurrian | `-48.533` | `-0.32` | `0.58304` |
| Greek | `-51.520` | `-0.09` | `0.51035` |
| Anatolian | `-53.227` | `-1.10` | `0.89431` |

### Two retrospective comparisons

**Exact permutation test.** On the original ten ligatures, 30 of 19,958,400 assignments of the eight observed consonant series to twelve slots matched or exceeded the Semitic score. That gives **1 in 665,280** under random reassignment (unadjusted p ≈ 0.000001503).

**Fixed likelihood ratios.** After removing six generic descriptions from the wine lists, the fixed model favored Semitic over Hurrian by **1.36 million to 1** on 27 strict ligatures and **1.33 million to 1** on 31 observations including ME-VIN and VIN-SU.

Against a uniform distribution over 59 signs, the same Semitic model led by 7.88 to 1 on 27 observations and trailed by 64 to 1 on 31.

## 6. Scope of the evidence

Shows strong consonant-specific acrophonic alignment on Linear A commodity adjuncts. However, Test J's `--ligatures` check demonstrated that single-syllable acrophones saturate a large uncapped open dictionary (Greek hits 46–48 of ~55 CV syllables, causing Linear B to miss its Greek gate at `p = 0.348`). Test F is therefore classified as an **auxiliary** channel behind multi-syllable anchors ([[models/language-id-kernel/kernels/d-anchors|D]] + [[models/language-id-kernel/kernels/j-auto-anchors|J]]). For an exploratory post-registration expansion across newly catalogued ligatures (`n = 10 → 36`) using both frozen synsets and a partition-normalized 5-language equal-capacity steelman model without altering signed `acrophony_f.py`, see [[models/language-id-kernel/kernel-f-sensitivity-expansion|Hypothetical Tests F′ & F″]].

[@Dionysus8535](https://github.com/Dionysus8535) developed the partial-acrophony approach adapted for F″.

The [partial acrophony comparison](../kernel-f-sensitivity-expansion.md#partial-acrophony) fits a uniform background to the expanded model. The 29-item Semitic lead falls from 5.058 to 0.085 nats when oil is omitted. The 19 additions alone give a lead of 0.093 nats.

## 7. Ligatures and adjacent signs

The [expanded run](../runs/acrophony-f-mixture.json) adds two Zakros wine sequences, `ME-VIN` on ZA 15a and `VIN-SU` on ZA 5a. It preserves the order in each transcription and tests whether the accompanying sign could abbreviate a qualifier in either position. The 31-item sample retains all five languages. Semitic leads Hurrian by **3.718 nats** overall. Without oil, **Hurrian leads by 1.174** on the remaining 21 items. This broader comparison is exploratory and contributes no additional suite p-value.

Run `python3 models/language-id-kernel/sensitivity_f_prime.py --mixture` to reproduce the comparison and its omissions. [The source notes](../kernel-f-sensitivity-expansion.md#two-wine-sequences-from-zakros) distinguish the catalogue readings from the proposed function of the signs.

## 8. Which words describe wine?

The [wine check](f-wine-attestation.md) checks all 30 expanded and 16 original list entries. Three expanded modifiers have a cited wine phrase. Six have only general support in the sources reviewed. Removing those six across all languages reduces the fitted Hurrian lead without oil from **1.174 to 0.173 nats**. Only vine and fruit terms remain for Hurrian. Requiring wine names or documented modifiers leaves no five-language comparison in the supplied lists.

The fixed ratios in §5 use the [`omit_generic` rule](../wine_attestation_f.py) and the formula `exp(LL_Semitic − LL_Hurrian)`. The strict 27 exclude `VIN+SA` and `HIDE+SA` from the 29. The expanded 31 retain both and add the two Zakros sequences.

Campbell’s proposed Hurrian wine term `šōvali` falls outside both lists. Its initial and the limits of the cuneiform evidence are examined separately. The ten-ligature result, the Greek control and the suite statistics do not depend on this check.
