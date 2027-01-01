---
name: models/language-id-kernel/reference
title: "Reference Documentation: Thirteen-Test Probabilistic Language Identification of Linear A"
desc: "Mathematical specification, calibration gates, signed A–D Linear A baseline, extended E–J ledgers, stress-test ablations, and methodological limits (see kernels/k-fractions.md, kernels/l-homomorph.md, and kernels/m-transfer.md for Tests K, L, & M)."
tags: [linear-a, reference, statistics, preregistration]
created: 2026-11-22T00:00:00Z
updated: 2027-01-02T15:42:35Z
---

# Reference Documentation: Thirteen-Test Probabilistic Language Identification of Linear A

[[models/language-id-kernel/_index|..]]

## 1. Design Principles & Anti-Circularity Guarantees

1. **Strict Linear B sign values only (`--strict-lb-only`):** Primary runs use only Bartoněk's secure Linear B syllabogram values (`signs-a5-proposed.json`). Contested or Linear A-only signs (`*301`, `*314`, `*306`, `*21F`, `PA₃`, `ZU`, etc.) remain opaque symbols.
2. **Zero circularity:** Project outputs (`lexicon.json`, `translations.json`, `onomasticon.json`) are never read as inputs.
3. **Zero LLMs:** Every score is computed by deterministic Python with fixed seeds (`20261122`) and verified SHA-256 manifests.
4. **Known-language calibration before unsealing:** The original signed comparison calibrated on known material before target scoring. Subsequent comparisons such as J’s direct margin reuse exposed words. For the full language-to-Linear-B conversion rules and worked examples across Latin, Greek, Semitic, Anatolian, and Hurrian, see [forward-spelling.md](forward-spelling.md).
5. **Consonant-series grid-permutation null:** The full grid draws random permutations $\sigma$ of the 12 consonant series (`D, J, K, M, N, P, Q, R, S, T, W, Z`) while holding vowels (`a, e, i, o, u`), word boundaries, and frequencies fixed. J’s direct comparison enumerates all permutations of the eight complete series instead.

---

## 2. Mathematical Summary of the Four Tests

* **Test A (`lid.py` + `pooled_signs`):** Pooled family Witten-Bell 3-gram models over CV sign keys, equalized by **total training signs** ($S = 3{,}700$ signs/arm, 5 seeded draws, glide rule applied to all rule-spelled sources). Margin $M_A(\text{arm}, X) = \min_{r \ne \text{arm}} H_A(r, X) - H_A(\text{arm}, X)$ in bits/sign.
* **[Test B](kernels/b-kober-trios.md)** scores cross-document pairs sharing a stem. Each type has at most twelve partners. The hierarchical model normalizes over compatible unordered affix pairs. All six arms train on 2,500 transitions per draw. The comparison covers all 161,280 consonant assignments that preserve the sign inventory.
* **Test D (`anchors_d.py`):** Pre-linguistic semantic anchors whose meanings are fixed by arithmetic or iconography before any language is named. Bounded synsets (4–6 core attested lexemes per concept per language) forward-spelled via `c_render.word` + glide rule. Scored by Bayesian marginal log-likelihood (log-mean-exp over synset, $\beta = 6.0$, normalized CV edit distance $d \in [0, 1]$) against $B = 10{,}000$ consonant-series permutations.
* **Test C (`liturgy_c.py`, exploratory):** Exact size-locked ($K = 3{,}000$ `plene` / $2{,}836$ `omission`) inflected running-text CV vocabularies across Semitic (OSHB Hebrew + ORACC Akkadian + Ugaritic, or `ba_only` Akkadian + Ugaritic), Anatolian (TLHdig Hittite + Luwian), Hurrian (TLHdig), and Greek (Diodorus), scored continuously via a Forward semi-Markov segmentation DP with opaque-sign marginalization and shared OOV fallback under `full12` and `common8` grid permutations (`p_sem_margin`, max-over-families `p_max_margin`, and `p_l1wo_margin`).
* **Joint Aggregator (`kaphtor_kernel.py`):** Unweighted Stouffer meta-$Z$ across primary channels A, B, and D: $Z_{\text{joint}} = (Z_A + Z_B + Z_D) / \sqrt{3}$. Descriptive only: A and B share their words and training corpora, so the sum is no standard normal deviate and has no p-value ([multiple-testing.md](multiple-testing.md)).

---

## 3. Calibration Results (Measured Before Unsealing Linear A)

### 3.1 Test A (`pilot_fix1.py`, `pooled_signs`, $S = 3{,}700$, `train`/`dev` split)
* **G1 (real Linear B tablets as Greek):** **1.0** under both omission and plene (fixed Round 3's omission failure `0.0 → 1.0`).
* **G2 (own-arm classification):** **1.0** across every language.
* **G3 (Central Semitic sisters without self):** Hebrew **1.0**, Syriac **1.0**, Geʿez **1.0**, Arabic **0.8** (omission) / **0.3** (plene against strict max `latin`-absent `0.6046`; **1.0** against $\theta_{95}$ and against all running-text non-Semitic languages, which sit at $\le 0.28$).
* *Falsified alternative:* Unpooling Semitic via $\min$ over 7 individual members failed ($\theta_{\text{Sem}}$ rose to `0.65–0.68` due to Akkadian absorbing Sumerian; Arabic G3 fell to `0.0`). Family arms remain pooled.

### 3.2 Test B development checks
Greek wins on the pooled Linear B development sample of 2,116 pairs. In the earlier pilot, the correct arm ranked first on 93/94 plene and 94/94 omission samples with a represented family. The plene miss was on Boğazköy Akkadian. These counts describe the pilot and not the present model.


### 3.3 Test D (`anchors_d.py --calibrate`, Linear B 6 anchors, $B = 10{,}000$ perms)
* **PASS:** **Greek** `LL = -42.156`, **`Z_perm = +8.00`**, **`p_perm = 0.00010`** (`0/10,000`); Anatolian (IE cousin) `-54.880` (`Z = +3.00`, $\Delta\text{LL} = -12.72$); Hurrian `-57.449` (`Z = +1.24, p = 0.117`); Semitic `-57.956` (`Z = +1.36, p = 0.100`).

### 3.4 Test C (`liturgy_c.py --calibrate`, 101 shipped controls `plene` / 102 `omission`, $K = 3{,}000$ / $2{,}836$, $B = 200$)
* **Bronze Age Akkadian `dev` ($n=15$):** `15/15` Semitic wins (`+15.43b` `plene`, `+17.54b` `omission`); `8/15` (`53%`) `full12` / `10/15` (`67%`) `common8` pass `p_max_margin < 0.05`.
* **Hebrew `dev` ($n=15$):** `15/15` Semitic wins (`+20.53b` `plene`, `+16.43b` `omission`); `11/15` (`73%`) `full12` / `12/15` (`80%`) `common8` pass `p_max_margin < 0.05`.
* **Non-Semitic / negative controls ($n=71$ `plene` / $72$ `omission` across Greek, Hittite, Hurrian, Luwian `dev`, and ORACC Sumerian isolate):** **`0/71` (`0.0%`)** FP in `plene` (`full12` & `common8`) and **`0/72` (`0.0%`)** FP in `omission` (`full12`) under `p_max_margin < 0.05`.

---

## 4. Linear A Results (`2027-01-01`, Strict Linear B Values Only)

The [ledger](runs/kober-b-2027-01-01.json) uses 505 types from 342 corpus records on 302 objects. A, C and D agree with [the shipped-data ledger](runs/kaphtor-kernel-linear-a-2027-01-01.json). The [signed run](runs/kaphtor-kernel-linear-a-20261122T222434Z.json) had additional training sources for A and B and earlier dictionaries for D.

| Channel | Role | Winner | Semitic / Hebrew Score | Runner-Up | $Z_{\text{perm}}$ (cons. grid) | $p_{\text{perm}}$ |
|---|---|---|---|---|---:|---:|
| **A. Word-Shape LID** | Primary | **Semitic** | `5.5376` bits/sign (`M = +0.9224`) | Greek (`6.4600`) | `+1.24` | `0.0995` |
| **B. Kober Trios** | Primary | **Semitic** | `20.0633` bits per pair (`M = +2.5344`) | Anatolian (`22.5977`) | `+0.707` | `0.2697` |
| **D. Pre-Linguistic Anchors** | Primary | **Semitic** | **`LL = -58.366`** ($\Delta\text{LL} = +12.37$) | Hurrian (`-70.740`) | **`+7.46`** | **`0.00010`** |
| **Joint Stouffer $Z$ (A+B+D)** | Descriptive | **Semitic** | — | — | `+5.429` | none *(channels share evidence)* |
| **C. Liturgical (`IO Za 2`)** | Exploratory | **Semitic** | `+1.91b` (`K=3,000`) | Hurrian | `-0.15` | `0.546` (`p_max=0.686`) |

**Leave-one-channel-out Stouffer $Z$ (descriptive)** All (`A+B+D`) `+5.429` | Drop A `+5.776` | Drop B `+6.150` | Drop D `+1.373`.

### 4.1 Test D Stress-Test Ablations (`runs/stress-test-cd-2027-01-01.json`, $B = 10{,}000$ perms each)

| Subset | $n$ | Winner | $\Delta\text{LL}$ vs. Runner-Up | $Z_{\text{perm}}$ | $p_{\text{perm}}$ |
|---|---:|---|---:|---:|---:|
| `FULL_8` | 8 | **Semitic** | `+12.37` (vs. Hurrian) | `+7.46` | `0.00010` |
| Leave-one-out (each of the 8 dropped) | 7 | **Semitic (8/8)** | `+9.07` to `+12.24` | `+6.58` to `+7.74` | **`0.00010`** *(all 8)* |
| **Drop 3 trade-loan suspects** (`A-KA-NU`, `KU-NI-SU`, `KA-DI`) | 5 | **Semitic** | **`+7.91`** (~2,720 : 1) | **`+6.30`** | **`0.00010`** |
| **Pure Arithmetic Only** (`KU-RO`, `KI-RO`) | 2 | **Semitic** | **`+2.80`** (~16.5 : 1) | **`+4.63`** | **`0.00640`** |

### 4.2 Test C Formula-Family Evaluation (`runs/liturgy-c-2026-12-18.json`, $K = 3{,}000$, $B = 2{,}000$)
* **`IO Za 2` (7 words):** `winner = semitic` (`+1.91b`, `Z = -0.15`, `p_sem_margin = 0.54623`, `p_max_margin = 0.68566`, `p_l1wo_margin = 0.76812`; `omission`: `+3.60b`, `p_max_margin = 0.49575`).
* **33-vessel Formula Family (`FORMULA_FAMILY_ALL_39`, `39` deduplicated readable types; `FORMULA_FAMILY_EXCL_32`, `32` non-`IO Za 2`):** `winner = semitic` (`+20.71b`, `p_max = 0.35582`; `EXCL_32`: `+18.80b`, `p_max = 0.25637`; `omission EXCL_32`: `+24.66b`, `p_max = 0.19040`). Under pure Bronze Age `ba_only` (Akkadian + Ugaritic), `EXCL_32` reaches `+17.62b` (`p_sem_margin = 0.06797`, `p_max_margin = 0.07496`, `L1WO = 0.16342`, `common8 = 0.19740`)—null across every slice and configuration.

---

### 4.3 Extended Tests E–H (`2026-11-22`, Strict Linear B Values Only)

| Test | Calibration Gate | Linear A Target | Winner | Margin / $\Delta\text{LL}$ | $Z_{\text{perm}}$ | $p_{\text{perm}}$ |
|---|---|---|---|---|---:|---:|
| **E. Word edges** (`verbs_e.py`) | **5/5** development samples | 46 votive words of ≥4 signs (`Za/Zb/Zc/Zf/Zg`) | **Hebrew verb forms** | `M = +1.056` bits/word vs Hurrian | `+0.85` *(perm mean `+0.16`)* | `0.208` |
| **F. Commodity Ligature Acrophony** (`acrophony_f.py`) | **PASS** (Linear B → Greek `Z = +4.31, p = 0.00070`; rivals rejected) | 10 `GRA/OLE/VIN` ligatures | **Semitic** | **`ΔLL = +28.17`** | **`+5.53`** | **`0.00010`** *(0/10,000)* |
| **G. Formula Variant Coherence** (`dialect_g.py`) | 10,000 random 4-rule bundles | 5 variant pairs (`PK Za 11` vs. common; `[U-NA-RU-KA-NA-SI]` restoration) | **No rival scored** *(4-rule bundle)* | `5 / 5` hits *(descriptive: rules written from the pairs)* | — | — |
| **H. Roster Onomastics & Continuity** (`onomastics_h.py`) | Disjoint Pylos `441` Greek PNs → Greek `p = 0.0020` both grids (`--names-only`); baseline `1,314`/arm | `57` roster slots (`WORD 1`) & KN-vs-PY exact overlap | KN-vs-PY continuity (`16/824` vs `1/640`, `5/114` vs `0/231`); `V3` **Levant Semitic PNs #1** | `V3` Lev `5.14` vs Grk `5.47` (baseline LB `5.88`, Lev `6.14`) | Fisher `0.000768 / 0.003711`; baseline `+1.56` | `V3` `p_12 = 0.018–0.090`, `p_c8 = 0.83–0.90` |

[Test E](kernels/e-verbal-frames.md) also measures the gain in log₂ probability of a hidden final sign when the model receives a preceding pronoun’s person and number. The direct check failed. Weighting cues by agreement on training roots improved predictions in an exploratory follow-up. Only the word-edge comparison above enters the Linear A results.

*Notes on E–H:* Test F's Semitic commodity synsets were compiled from *Ya Diktu* App. C.5 alongside standard rival qualifiers (now audited under a partition-normalized, equal-capacity 5-language steelman across `n = 10 → 36` ligatures in [kernel-f-sensitivity-expansion.md](kernel-f-sensitivity-expansion.md), keeping Test F strictly auxiliary). Test G describes the variants of `PK Za 11` by 4 rules written from them, scores no rival language, and does not establish a two-region dialect split. Test H compares 57 syntactic `WORD 1` slots against general Linear B, Hurrian, and Hittite tablet words alongside Levantine Semitic and Kassite personal-name rosters.

### 4.4 Tests I–J · Bound morphology and automated dictionary comparison

| Test | Calibration Gate | Linear A Target | Winner | Margin / $\Delta\text{LL}$ | Null #1 | Null #2 |
|---|---|---|---|---|---|---|
| **[I. Bound morphology](kernels/i-morphology.md)** (`morphology_i.py --predict`) | Direction controls miss Hebrew, BA Semitic and Greek | 73 decisions in 38 linked groups | Inconclusive | −0.241 nats per decision from adding edge evidence | Original 710-type margin p = .921 | 48 same-site pairs vs 38.16 expected, p = .013, Holm .065 |
| **[J. Automated dictionaries](kernels/j-auto-anchors.md)** (`auto_anchors_j.py --direct-margin`) | Greek leads on 9 Linear B controls (+4.620 nats) | 7 shared words of `CLEAN_8` | Bronze Age Semitic | +2.793 nats over Sumerian | Grid 2,722/40,320 | Meanings 19/42 |

[Test I’s prediction ledger](runs/morphology-i-predictions.json) records both alternative deletions through the longer spelling and the observed shorter form. Edge and interior changes share sites at similar rates (44/92 and 21/43). Holding out entire sites gives −0.188 nats per decision from edge evidence. The [diagnostics](runs/morphology-i-diagnostics.json) group documents by siglum.

For [J’s direct comparison](runs/auto-anchors-j-direct.json), normalize each candidate over every legal spelling of the given length. Average within each dictionary and meaning, then sum log probabilities over words. Each grid and meaning assignment compares the best entire Semitic list with the best Greek, Anatolian, Hurrian or Sumerian list. Egyptian remains on its own consonant-only scale.

### 4.5 Test K · Predicting accounting entries

[The arithmetic analysis](kernels/k-fractions.md) ranks raw markers by the number of distinct successful objects per rule. The strongest sum marker is `KU-RO` on seven tablets. Matching label sequences by site and run length gives 672/23,708,160. Adding scribal group gives 10/30. The broadest search across all six arithmetic rules gives 2,344/19,999 exceedances under the first label shuffle (`p = 0.11725` with the observed arrangement added). The K2 pair assumes the meaning of `KI-RO`. The normalized direct comparison stopped after the Greek control gave 21,456/40,320.

See [README.md](README.md) and [replication-guide.md](replication-guide.md) for the complete 13-test master scoreboard (including Tests K, L, & M) and fresh-clone commands.

---

## 5. Honest Scope & Methodological Limits

1. **Consonant-grid comparisons.** While Tests A (`+0.922`) and B (`+2.534`) both rank Semitic #1 in raw bits across the 505-type corpus, most of their lead persists under random consonant permutation (`perm_mean = +0.726` and `+2.221`, yielding `p = 0.0995` and `0.2697`), unanchored libation-formula Test C remains exploratory/inconclusive under `p_max_margin` and `L1WO` nulls (`IO Za 2` `p_max = 0.496–0.744`; `ba_only EXCL_32` `p_max = 0.075`, `L1WO = 0.163`, `common8 = 0.197`), and unanchored bound-affix Test I hits the `409/505 = 81.0%` strict-sample hapax ceiling (`p_m = 0.131–0.999`, `10%–25%` dual-gate power at `n = 505`, with an East-Semitic-heavy `97.3%` Akkadian arm, while related forms share a catalogue site at `p = 0.013`, Holm `0.065`). A and B leave the source of their raw leads unresolved. In the historical comparisons, **Test D (`Z = +7.46, p = 0.00010`)**, **Test J (`LA_DEDUP_9`: `p_perm = 0.00010, p_concept = 0.01050`; hardened `LA_VESSEL_CLEAN_8`: `0.0096 / 0.0119`, `LA_VESSEL_CLEAN_7`: `0.0030 / 0.0143`)**, **Test K (supplied roles for `KU-RO/KI-RO`, historical score `Z = +3.31, p = 0.00720`)**, **Test F (`Z = +5.53, p = 0.00010`, auxiliary)**, and **Test M (`akkadian → semitic` 4/4 nulls, conditional on overlapping J/F″ inputs)** carry consonant-specific signal that survives consonant-grid permutation.
2. **Pre-linguistic anchors (`Test D`) survive trade-loanword removal:** Dropping `A-KA-NU`, `KU-NI-SU`, and `KA-DI` still leaves a ~2,720 : 1 Bayes Factor (`Z = +6.30, p = 0.00010`), and pure arithmetic (`KU-RO`, `KI-RO`) alone yields `16.5 : 1`, `Z = +4.63, p = 0.00640`, where Hurrian passes the grid as well.
3. **The Bayes factor moves with the word lists and the spelling model:** the signed run compared unnormalized scores and gave ~794,000 : 1. Two fair additions to the rivals' lists, Greek *kados* and the Hurrian and Anatolian *aganni*, bring that score to ~123,000 : 1, and the normalized likelihood with the same lists gives ~237,000 : 1. The permutation p-value is `0.00010` throughout. Read the margin and the p-value together.
4. **What remains untested:** An unmodeled extinct language family (outside Semitic, Greek, Anatolian, Egyptian abjad, Hurrian, Hattic, Sumerian, and Latin) is bounded only by the consonant-grid permutation null and the Sumerian isolate control, not by a direct language model.
