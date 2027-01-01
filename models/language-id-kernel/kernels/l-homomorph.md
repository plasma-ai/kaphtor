---
name: models/language-id-kernel/kernels/l-homomorph
title: "Test L: Backward-Projection Stress-Testing & Negative Controls"
desc: "Operationalizes Steele & Meißner (2017) and Salgarella (2020) backward-projection caution alongside Valério & Ferrara (2020), Ferrara, Montecchi & Valério (2022), and Ottaviano et al. (2026) via homomorph-core ablations, L1SO jackknives, corruption curves, and calibrated negative controls."
tags: [linear-a, kernel-l, backward-projection, stress-test, negative-controls]
created: 2026-11-24T00:00:00Z
updated: 2027-01-02T15:42:23Z
---

# Test L: Backward-Projection Stress-Testing & Negative Controls

[[models/language-id-kernel/kernels/_index|..]]

***

## 1. Role & Reproduction

- **Script:** `models/language-id-kernel/homomorph_l.py`
- **Unit Test:** `models/language-id-kernel/tests/test_homomorph_l.py`
- **Run Ledger:** `runs/kernels-kl-2027-01-01.json` (`kernel_l`); first run, `runs/kernels-kl-2026-11-24.json`
- **Primary References:** Steele & Meißner (2017) and Salgarella (2020) *(Linear B→Linear A backward-projection caution)*; Valério & Ferrara (2020, *WSR* 11), Ferrara, Montecchi & Valério (2022, *Pasiphae* 16: 81–109), and Ottaviano, Kelley, Cartolano & Ferrara (2026, *Curr. Anthr.* 67.4: 663–689) *(CH↔LA script continuity and code-separation boundaries)*.
- **Channel Classification:** **Adversarial robustness & negative-control harness** auditing Tests D, F, I, and J against backward-projection error.
- **Command:** `uv run --no-sync python models/language-id-kernel/homomorph_l.py --stage all --n-perm 1000 --trials 300`

## 2. Method & Four Audit Stages

Rather than treating Linear B→Linear A homomorph sign values as infallible, Test L explicitly tests whether `kaphtor`'s primary signals survive realistic palaeographic uncertainty and publishes calibrated failure boundaries alongside positive results:

1. **Stage L1 (Homomorph-Core, Full 12-Series Ablation & SigLA Word-Division Invariance on Test I):** Re-runs lexicon-free [[models/language-id-kernel/kernels/i-morphology|Test I]] (`omission` mode, `B = 500`) after removing contested Linear B consonant series (`Q+Z`; `Q+Z+W+J`), runs a complete **12-series single-drop ablation** across every consonant series (`D, J, K, M, N, P, Q, R, S, T, W, Z`), verifies invariance on Salgarella & Castellan's independent SigLA word segmentation (`data/linear-a/sigla_db.json`), and censuses Steele & Meißner's (2017) 11-sign Aegean–Cypriot homomorph core.
2. **Stage L2 (Leave-One-Consonant-Series-Out Jackknife on Tests D & J):** Systematically drops every consonant series present in the anchor sets one at a time across [[models/language-id-kernel/kernels/d-anchors|Test D]] (`8` active series) and [[models/language-id-kernel/kernels/j-auto-anchors|Test J]] (`7` active series) to verify that no single consonant assignment carries the lexical signal.
3. **Stage L3 (Steele–Meißner Backward-Projection Corruption Curve on Tests D & I):** Monte Carlo simulation randomly replacing a fraction $\varepsilon \in \{0.0, 0.1, 0.2, 0.3, 0.4, 0.5\}$ of all 12 Linear B consonant-series assignments (vowels intact), measuring Test D rank-1 win rates (`300` trials/`ε`), Test D permutation-significance survival (`p_perm <= 0.05` over `100` trials × `200` inner perms), and lexicon-free Test I morphology rank-1 win rates and mean margins (`100` trials/`ε`).
4. **Stage L4 (Honest Negative Controls & Code-Separation Boundaries):** Explicitly logs three calibrated null or saturation results alongside the positive channels: (a) macro-typological vowel inventories (Tests A & B: grid null not passed, `p_perm > 0.05`), (b) the pre-registered Cretan Hieroglyphic→Linear A pictographic acrophony null (`3/20, p ≈ 0.31`), and (c) a live single-sign open-dictionary ligature saturation test demonstrating that even Linear B fails Greek calibration under open-dictionary single-sign matching.

## 3. Data Called Upon

Calls the exact shipped corpora and modules of `anchors_d.py`, `auto_anchors_j.py`, `morphology_i.py`, and `kaphtor_kernel.py` with zero project-lexicon inputs, gated by `SIGNATURE.txt`.

## 4. Results (`runs/kernels-kl-2027-01-01.json` → `kernel_l`, `seed = 20261124`)

### Stage L1 — Contested-Series Drops, Full 12-Series Ablation & SigLA Invariance (Test I, `B = 500`)

| Subset | Dropped / Source | Tokens / Types | Winner | Semitic Margin `M` | `Z_M` | `p_M` |
| --- | --- | --- | --- | ---: | ---: | ---: |
| `full_strict_lb` | *(GORILA/corpus.json)* | `729 / 505` | **semitic** | `+40.219` | `+2.476` | **`0.00200`** |
| `sigla_word_division_invariance` | **`data/linear-a/sigla_db.json`** | `686 / 495` | **semitic (sole pass)** | **`+35.115`** | **`+2.661`** | **`0.00200`** *(all 6 rivals `0.172–1.000`)* |
| `drop_Q_Z` | `Q, Z` | `665 / 453` | **semitic** | **`+44.111`** | `+2.460` | **`0.00200`** |
| `drop_Q_Z_W_J` | `J, Q, W, Z` | `551 / 357` | **semitic** | `+27.570` | `+2.050` | **`0.00798`** |
| `all_12_single_series_drops` | **10 / 12 pass** (`D,J,K,M,N,P,Q,S,W,Z`) | `355–489` types | **semitic** | `+13.68..+47.30` | `+1.65..+2.87` | **`0.00200–0.03792`** |
| `drop_R` *(of 12)* | `R` *(largest vocab drop + `/r, l/`)* | `430 / 320` | semitic | `+8.62` | `+1.32` | `0.07385` *(marginal)* |
| `drop_T` *(of 12)* | `T` *(Semitic `t-`/`-t`)* | `515 / 325` | semitic | `+4.088` | `+0.642` | **`0.26347`** *(#1 deepest collapse)* |
| `aegean_cypriot_core_11` | *(11-sign core only)* | `30` tokens (`< 20` types) | *(underpowered)* | — | — | *(power floor logged)* |

These rows use an earlier five-vowel model of word edges, kept in `homomorph_l.py` for this check. It is not the current [[models/language-id-kernel/kernels/i-morphology|Test I]], whose language comparison is inconclusive (`p = 0.921`).

Across **all 12 single-series drops**, **`10 / 12`** pass both `p_M <= 0.05` and `p_cv <= 0.05`: **`drop T`** produces the #1 deepest collapse (`p_M = 0.26347`, consistent with Semitic `t-`/`-t` bound affixes), `drop R` weakens to marginal (`p_M = 0.07385`, largest vocabulary drop `505 → 320` + merged `/r, l/`), and `drop M` lowers margin (`+40.22 → +13.68`, consistent with mimation `*-m`/`ma-`) while still passing (`p_M = 0.03792`). On Salgarella & Castellan's independent SigLA word segmentation (`sigla_db.json`), Semitic remains the **sole passing language** (`M = +35.12, Z_M = +2.66, p_M = 0.00200, p_cv = 0.00200`).

### Stage L2 — Leave-One-Consonant-Series-Out Jackknife (`B = 1,000`)

- **Test D L1SO:** **`8 / 8` pass** (`winner = semitic`, `p_perm <= 0.05` across every consonant series removed; dropping `K` leaves `n_anchors = 3`, `Z = +4.09, p = 0.001`).
- **Test J L1SO (`FULL_8`):** **`7 / 7` pass on consonant-grid `p_perm <= 0.05`** (`0.001–0.037`, `winner = semitic` across all 7 series). Under the stricter dual-null `p_concept <= 0.05`, **`3 / 7`** pass (`D` `0.01429`, `T` `0.01508`, `R` `0.03333`; `N, P, S` relax to `0.075–0.383`), and dropping `K` removes 7 of 8 `FULL_8` anchors, leaving only `n_anchors = 1` (`SU-PU`, `p_concept = null`—complemented by Test D `drop K` `p = 0.001`, Test I `drop K` `M = +47.30, p_M = 0.00399`, and the [[models/language-id-kernel/kernels/j-auto-anchors|Test J]] `K`-free tier `LA_DROPK_5`, which has `p_perm = 0.04200` but fails `p_perm_common8 = 0.193` and `p_concept = 0.900`, underpowered at `n = 5`).

### Stage L3 — Steele–Meißner Random Corruption Curve on Tests D & I (`300` / `100` trials/`ε`)

*(Note: `ε = 0.0` runs `trials = 1` deterministic baseline; corruption perturbs consonant series only—with replacement, keeping vowels intact.)*

| Corruption `ε` | LB Greek (D) | LA Semitic (D) Rank-1 | LA Semitic (D) `mean ΔLL` | LA Semitic (D) `p_perm <= 0.05` | LA Semitic (I) Rank-1 (`mean M`) |
| ---: | ---: | ---: | ---: | ---: | ---: |
| `0.0` | `100.0%` (`+12.724`) | `100.0%` | `+12.374` | `100%` | `100.0%` (`+40.22`) |
| `0.1` | `100.0%` (`+10.864`) | `100.0%` | `+10.604` | **`99%`** | **`94.0%`** (`+31.08`) |
| `0.2` | `100.0%` (`+9.727`) | **`100.0%`** | `+9.084` | **`92%`** | **`86.0%`** (`+26.63`) |
| `0.3` | `99.67%` (`+7.937`) | **`98.67%`** | `+7.401` | **`83%`** | **`70.0%`** (`+18.92`) |
| `0.4` | `99.67%` (`+7.059`) | `95.67%` | `+6.126` | — | `56.0%` (`-3.72`) |
| `0.5` | `99.00%` (`+5.529`) | `89.67%` | `+4.347` | — | `58.0%` (`+2.38`) |

### Stage L4 — Honest Negative Controls & Code-Separation Boundaries

1. **Macro-typology (`Tests A & B`, run separately):** `/a, i, u/` token frequency (`~81%`) leaves both short of the grid null (`p_perm = 0.0995` and `0.2697`; see [[models/language-id-kernel/kernels/a-word-shape|Test A]] and [[models/language-id-kernel/kernels/b-kober-trios|Test B]]); consistent with Semitic but non-diagnostic alone.
2. **Cretan Hieroglyphic→Linear A pictographic acrophony (logged prior run):** Pre-registered test yields **`3/20`** matches (`p ≈ 0.31`, null)—aligning with Valério & Ferrara (2020) and Ottaviano et al. (2026) against naive phonocentric derivation.
3. **Single-sign open-dictionary ligature saturation (computed live):** Live calibration run (`B = 500`) confirms **Linear B fails its own Greek calibration gate** (`Z = +0.503, p = 0.39521`), proving that a ~60-sign syllabary saturates under single-sign open-dictionary matching and keeping [[models/language-id-kernel/kernels/f-acrophony|Test F]] strictly auxiliary.

## 5. What It Proves & Honest Limits

Test L shows that the lexical results do **not** depend on assuming 100% fidelity of Linear B→Linear A homomorphs: Tests D and J, and the earlier word-edge model of Stage L1, survive contested-series removal (`Q, Z, W, J`), every leave-one-series-out consonant-grid jackknife (`8/8` D, `7/7` J on `p_perm <= 0.05`, with Test J's stricter `p_concept <= 0.05` holding on `3/7` and `drop K` leaving `n = 1`), and 20%–30% random consonant-series corruption on Test D (`100%` / `98.67%` rank-1 win rates). Test L reruns Tests D and J and that model on altered inputs, so it measures how steady they are and adds no evidence of its own. At the same time, Stage L1 honestly logs that the 11-sign Aegean–Cypriot homomorph core alone yields too few Linear A word types (`30` tokens, `< 20` types) to test bound-affix morphology, and Stage L4 draws an explicit empirical line separating multi-syllable anchors and bound morphology from under-constrained single-sign acrophony.
