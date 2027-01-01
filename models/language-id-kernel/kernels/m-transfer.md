---
name: models/language-id-kernel/kernels/m-transfer
title: "Test M: Cross-Domain Posterior Transfer & Dictionary-Free QAP"
desc: "Cross-domain posterior transfer from Test J's anchors to Test F″'s ligatures, a dictionary-free QAP companion, and a retrospective comparison of the predictive lead across five target families under four nulls."
tags: [linear-a, kernel-m, transfer, qap, conditional]
created: 2026-12-21T12:20:00Z
updated: 2027-01-01T20:03:18Z
---

# Test M: Cross-Domain Posterior Transfer & Dictionary-Free QAP

[[models/language-id-kernel/kernels/_index|..]]

***

## 1. Role & Reproduction

- **Script:** `models/language-id-kernel/transfer_m.py`
- **Unit Test:** `models/language-id-kernel/tests/test_transfer_m.py`
- **Pinned Ledger:** `runs/transfer-m-2026-12-21.json` (`sha256: 6c9dcca8dfc44af25496e44932b330f6985841332007ec8101c8450f69213072`)
- **Channel Classification:**
  - **Part 1 (M3 Posterior Transfer):** Conditional on J and F″. The original result fails the eleven-test correction. The retrospective margin also fails.
  - **Part 2 (`--qap` Dictionary-Free QAP):** **Exploratory diagnostic** *(zero dictionaries, zero anchors, zero `{J, W, Q, Z}`)*
- **Commands:**
  - Full run (M3 transfer + LODO + QAP): `uv run --no-sync python models/language-id-kernel/transfer_m.py --all`
  - Byte-for-byte ledger verification: `uv run --no-sync python models/language-id-kernel/transfer_m.py --check models/language-id-kernel/runs/transfer-m-2026-12-21.json`
  - Dictionary-free QAP companion alone: `uv run --no-sync python models/language-id-kernel/transfer_m.py --qap`
  - Linear B prediction check alone: `uv run --no-sync python models/language-id-kernel/transfer_m.py --margins --calibration-only`
  - Retrospective comparison with counts and input hashes: `uv run --no-sync python models/language-id-kernel/transfer_m.py --margins`

## 2. Method & Statistics

### Part 1—Conditional Cross-Domain Posterior Transfer (Tamburini M3)

Adapts Tamburini's (2025) assignment-marginalization architecture to test whether the `COMMON8` consonant-series mapping learned strictly from **Test J's uncapped open-dictionary pre-linguistic anchors** transfers predictively onto **Test F″'s equal-capacity five-language commodity ligatures** (`beta = 6.0`):

$$P(\pi \mid \mathcal{A}, L_{\text{src}}) = \frac{\exp(\mathrm{LL}_{L_{\text{src}}}(\pi(\mathcal{A})))}{\sum_{\sigma \in S_8} \exp(\mathrm{LL}_{L_{\text{src}}}(\sigma(\mathcal{A})))}, \qquad \Delta_{\text{transfer}} = \mathbb{E}_{\pi \sim P}[g(\pi; \mathcal{L}, L_{\text{tgt}})] - \mathbb{E}_{\pi \sim \mathrm{Unif}(S_8)}[g(\pi; \mathcal{L}, L_{\text{tgt}})]$$

For 1-syllable ligatures, the expectation over all $8! = 40{,}320$ permutations reduces exactly (to machine precision) to the Frobenius inner product $\langle Q - \tfrac{1}{8}\mathbf{1}\mathbf{1}^T, W \rangle_F$, where $Q[c, c'] = \sum_{\pi: \pi(c)=c'} P(\pi)$ is the exact $8 \times 8$ doubly stochastic marginal posterior. Two-syllable ligatures (`SUS+SI+RE` in `FULL_36`) are evaluated via their exact $8 \times 8$ ordered-pair marginals.

Four required nulls plus two mandatory hostility checks are enforced on every transfer:
1. **Exact left `40,320` grid permutation (`p_left`):** Permutes target consonant outputs ($\tau \circ \pi$).
2. **Exact right `40,320` grid permutation (`p_right`):** Permutes source anchor inputs ($\pi \circ \tau$).
3. **Conditional domain-assignment shuffle (`p_dom`, `25,000` draws):** Shuffles 1-syllable commodity domains preserving domain multiplicities and prohibiting duplicate `(adjunct, domain)` assignments.
4. **Mandatory training-concept refitting shuffle (`p_train`):** Permutes concept labels on the training anchors (exact enumeration of all `210` distinct multiset assignments on `LA_VESSEL_CLEAN_7` and `336` on `LA_VESSEL_CLEAN_8`; `2,000` seeded draws on `LB_VESSEL_EXT9`), refitting the entire posterior $P(\pi)$ for each assignment.
5. **Mandatory Leave-One-Domain-Out (LODO):** Drops each of the `8` domains in `ULTRA_29` (`OIL`, `GRAIN`, `WINE`, `VESSEL`, `TEXTILE`/`PERSONNEL`, `LIVESTOCK`, `HIDE`, `OLIVE`).
6. **Linear B cross-family specificity check:** Explicitly tests `LB Greek → Semitic` and `LB BA Semitic → Semitic` alongside `LB Greek → Greek`.

### Part 2—Dictionary-Free Residualized Exact `40,320` QAP (`--qap`)

Uses **zero dictionaries, zero anchors, and zero `{J, W, Q, Z}`**. Extracts each corpus's `8 × 8` `COMMON8` adjacent-skeleton PMI matrix and `2 × 8` `BOS/EOS` word-boundary log-odds profile (`w = 0.50` symmetric) across seven shipped Bronze Age reference families (`ba_semitic`, `greek`, `anatolian`, `hurrian`, `hattic`, `sumerian`, `egyptian`). To eliminate universal human phonotactics without leaking the identity permutation, every candidate permutation $\pi \in S_8$ is **permuted first and residualized second** (`perm_then_res`: $\mathrm{unit}(P_\pi A P_\pi^T - \bar{R})$). Reports both single-family discriminative margin `p_margin` and 7-family selection-corrected `p_max_margin`.

## 3. Data Called Upon

- **Part 1 (M3):** Reuses Test J's shipped open dictionaries (`auto_anchors_j.py` uncapped `HARDENED_CONCEPT_PATTERNS`) and Test F″'s equal-capacity steelman synsets (`steelman_ligature_synsets.json`, `380` live-verified entries; `LB_18` calibration, `ULTRA_29`, `NO_FRAC_STRICT_26`, `FULL_36`).
- **Part 2 (`--qap`):** Shipped running-text corpora (`diodorus_1_5.jsonl`, `oracc_akkadian.jsonl`, `eupt_tokens.jsonl`, `oracc-levant/oracc_documents.jsonl`, `tlhdig_docs.jsonl`, `oracc_sumerian.jsonl`, `ud-egyptian-pc/ud_sentences.jsonl`), `linear_b_tokens.jsonl`, and `data/linear-a/corpus.json`. Zero project-lexicon files are read.

## 4. Verified Results (`runs/transfer-m-2026-12-21.json`)

### Part 1A—Linear B Calibration (`LB_VESSEL_EXT9 → LB_18`)

| Transfer Pair | Gain (nats vs `Unif(S_8)`) | `p_left` (exc / `40,320`) | `p_right` (exc / `40,320`) | `p_dom` | `p_train` (`2,001`) |
| --- | ---: | ---: | ---: | ---: | ---: |
| **LB `greek → greek`** | **`+3.982`** | **`0.00176` (`71`)** | **`0.00154` (`62`)** | **`0.00032`** | **`0.00050` (`1/2,001`)** |
| LB `greek → semitic` *(specificity check)* | `+1.963` | `0.03738` (`1,507`) | `0.00030` (`12`) | `0.00488` | `0.00050` (`1/2,001`) |
| LB `ba_sem_admin → semitic` *(negative)* | `+2.152` | `0.01696` (`684`) | `0.01820` (`734`) | `0.03140` | `0.02349` (`47/2,001`) |

### Part 1B—Linear A Cross-Domain Transfer

| Transfer Pair & Tier | Gain (nats) | `p_left` (exc) | `p_right` (exc) | `p_dom` | Exact `p_train` |
| --- | ---: | ---: | ---: | ---: | ---: |
| **`ba_sem_admin → semitic` (`CLEAN_7 → ULTRA_29`)** | **`+5.950`** | **`0.00020` (`8`)** | **`0.00047` (`19`)** | **`0.02996`** | `0.14762` (`31/210`) |
| **`akkadian → semitic` (`CLEAN_7 → ULTRA_29`)** | **`+5.115`** | **`0.00171` (`69`)** | **`0.00181` (`73`)** | **`0.02536`** | **`0.04286` (`9/210`)** |
| **`ba_sem_admin → semitic` (`CLEAN_7 → STRICT_26`)** | **`+6.021`** | **`0.00161` (`65`)** | **`0.00226` (`91`)** | **`0.02100`** | `0.23810` (`50/210`) |
| **`akkadian → semitic` (`CLEAN_7 → STRICT_26`)** | **`+5.141`** | **`0.00201` (`81`)** | **`0.00665` (`268`)** | **`0.01644`** | **`0.04762` (`10/210`)** |
| **`ba_sem_admin → semitic` (`CLEAN_8 → ULTRA_29`)** | **`+7.354`** | **`0.00047` (`19`)** | **`0.00089` (`36`)** | **`0.04696`** | `0.10714` (`36/336`) |
| **`akkadian → semitic` (`CLEAN_8 → ULTRA_29`)** | **`+6.275`** | **`0.00188` (`76`)** | **`0.00377` (`152`)** | **`0.04320`** | **`0.03274` (`11/336`)** |
| **`ba_sem_admin → semitic` (`CLEAN_7 → FULL_36`)** | **`+6.158`** | **`0.00015` (`6`)** | **`0.00050` (`20`)** | **`0.04184`** | `0.18571` (`39/210`) |
| `greek → greek` (`CLEAN_7 → ULTRA_29`) | `+0.415` | `0.13217` (`5,329`) | `0.21553` (`8,690`) | `0.65157` | `0.33810` (`71/210`) |
| `anatolian → anatolian` (`CLEAN_7 → ULTRA_29`) | `-0.161` | `0.53098` (`21,409`) | `0.63408` (`25,566`) | `0.82029` | `0.40000` (`84/210`) |
| `hurrian → hurrian` (`CLEAN_7 → ULTRA_29`) | `+0.984` | `0.32465` (`13,090`) | `0.35982` (`14,508`) | `0.88720` | `0.48571` (`102/210`) |

### Part 1C—Mandatory Leave-One-Domain-Out (`CLEAN_7 → ULTRA_29`)

Dropping **7 of 8 domains** preserves `p_dom ≤ 0.074` (`drop_HIDE`, `drop_LIVESTOCK`, `drop_OLIVE`, `drop_PERSONNEL`, `drop_VESSEL` all remain `p_dom = 0.012–0.040`; `drop_GRAIN` Akk `0.038` / BA Sem `0.063`; `drop_WINE` `0.061–0.074`), whereas **dropping `OIL`** raises `p_dom` to **`0.24559` (BA Semitic) / `0.25583` (Akkadian)**—demonstrating substantial dependence on the `OIL` domain.

### Part 2—Dictionary-Free Residualized Exact `40,320` QAP (`--qap`, `perm_then_res`, `w = 0.50`)

Independent control audits (`482` non-Semitic draws at `n = 505` and `n = 106`, including out-of-set Latin) produced **`0/482` (`0.0%`) Semitic false positives**, `0/20` Latin `p_max_margin` false positives, and `95%–100%` Bronze Age Semitic power.

| Slice | `omission` Winner (`r`, `M`) | `omission` `p_margin` / `p_max_margin` | `plene` Winner (`r`, `M`) | `plene` `p_margin` / `p_max_margin` |
| --- | --- | ---: | --- | ---: |
| **Calib: `LINEAR_B`** | **`greek`** (`+0.660`, `+0.313`) | **`0.00084` / `0.02051`** *(Sem `0.807`)* | **`greek`** (`+0.673`, `+0.419`) | **`0.00010` / `0.00893`** *(Sem `0.893`)* |
| `LA_ALL_505` | **`ba_semitic`** (`+0.374`, `+0.206`) | `0.05422` / `0.12865` | **`ba_semitic`** (`+0.349`, `+0.257`) | `0.01902` / `0.14075` |
| `LA_HT` (`258`) | **`ba_semitic`** (`+0.394`, `+0.280`) | **`0.01372` / `0.04236`** | **`ba_semitic`** (`+0.396`, `+0.329`) | `0.00412` / `0.07284` |
| `LA_NON_HT` (`265`) | `ba_semitic` (`+0.234`, `+0.017`) | `0.28150` / `0.87619` | `ba_semitic` (`+0.151`, `+0.005`) | `0.20838` / `0.97140` |
| `LA_VOT_116` | **`ba_semitic`** (`+0.313`, `+0.212`) | `0.01411` / `0.07252` | **`ba_semitic`** (`+0.224`, `+0.196`) | `0.00809` / `0.22066` |
| `LA_VOT_NOTOPO` (`106`) | **`ba_semitic`** (`+0.325`, `+0.217`) | `0.01230` / `0.07051` | **`ba_semitic`** (`+0.238`, `+0.170`) | `0.01319` / `0.27964` |

### Retrospective comparison within Part 1

The five-family comparison builds on calibration methods developed by [@Dionysus8535](https://github.com/Dionysus8535).

The original score averages log probabilities. The predictive comparison averages the probabilities over the fitted maps first, then takes the log for each ligature. Each of the five targets receives the same map distribution, learned on the source anchors alone. Subtract the log prediction under uniform maps for that target and sum over ligatures. The statistic is the Semitic transfer gain less the largest rival gain, with Greek as the positive target on Linear B. The gain comparison is conditional on the source. It cannot establish language identity.

Use the original `CLEAN_7`, Akkadian source, `ULTRA_29`, β = 6 and seed 20261221. For each common draw compare the observed lead with the largest gain minus the second largest among all five targets, allowing any winner. Count ties. Enumerations include the identity and use k/B. Samples use (k + 1)/(B + 1). Keep the largest of the four tails. A positive gain and a positive absolute score over uniform signs are also required. Report every domain omission and flag any change of winner. The Bronze Age Semitic source remains a sensitivity analysis.

On Linear B, all four original tails were below 0.05 even for both wrong targets. The revised Greek gain leads Hurrian by 1.951 nats (largest p = 0.03472). Both Semitic controls have negative margins. This single calibration checks specificity only on these data.

| Required null | Original gain | Predictive lead |
| --- | ---: | ---: |
| Left grid | 69/40,320 | 3,009/40,320 |
| Right grid | 73/40,320 | 1,922/40,320 |
| Domain, 25,000 accepted draws | 633 exceedances, p = 0.02536 | 2,920 exceedances, p = 0.11684 |
| Training labels | 9/210 | 34/210 |
| Largest p | 0.04286 | 0.16190 |
| BH / BY over eleven | 0.0943 / 0.2848 | 0.2968 / 0.8964 if substituted |

On Linear A the gain is +3.873 nats for Semitic and +2.379 for Hurrian. The +1.494 lead survives all eight omissions, narrowing to +0.431 without oil. The 19 additions alone give a +0.196 lead but a negative absolute score against uniform signs. The predictive comparison remains inconclusive. The original ledger, the [suite table](../multiple-testing.md) and the QAP companion remain unchanged. These observations have already been examined.

## 5. Honest Scope & Qualifications

1. **Shared inputs.** M3 reuses J’s anchors and F″’s ligatures. Its nominal tails do not provide independent confirmation. The original Akkadian result clears four nominal thresholds on three overlapping samples. The Bronze Age Semitic source misses the training-label threshold on each.
2. **Three explicit limitations in M3:** (a) **OIL dependence** (dropping `OIL` lifts `p_dom` to `0.246–0.256`), (b) **Linear B cross-family leakage** (`LB greek → semitic` also yields `p_dom = 0.00488`, showing that shared consonant-grid structure across LB/Semitic reduces strict cross-family exclusivity), and (c) epigraphic sensitivity (`KN Zc 7` writes `A-KA-NU-ZA-TI` continuously).
3. **Dictionary-free QAP (`--qap`) is Exploratory:** `ba_semitic` ranks `#1` across all five Linear A slices (including toponym-free votives) under both conventions with `0/482` Semitic FP, yet full-corpus 7-family `p_max_margin` remains `0.129–0.141` (`LA_NON_HT` is null at `0.88–0.97`, and dropping `D` flips the winner).
4. **Layer-1 vs. Layer-2 framing (Huehnergard 2005, 2019):** As in [[models/language-id-kernel/kernels/j-auto-anchors|Test J §6d]], M3 evaluates **Layer-1 family-level correspondence** (where 2nd-millennium Akkadian / Bronze Age Semitic preserves the archaic Proto-Semitic `/a, i, u/` vocalism and case-vowel structure expected of a c. 2000–1450 BCE Semitic language); internal Central Semitic subgrouping innovations (`*yaqtulu`, `tG`, `*š > *h`) remain Layer-2 philological diagnostics outside M3's scope.
