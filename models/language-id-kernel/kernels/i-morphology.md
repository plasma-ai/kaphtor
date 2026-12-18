---
name: models/language-id-kernel/kernels/i-morphology
title: "Test I: Unsupervised Bound-Affix Morphology"
desc: "Five-family Bronze Age bound-affix morphology model in cuneiform-safe V3 with joint alphabet-permutation Z-standardization, comparing strict-LB (n=505) and full opaque-stem (n=710) Linear A coverage across administrative and votive registers."
tags: [linear-a, kernel-i, morphology, exploratory, inconclusive]
created: 2026-11-23T19:35:00Z
updated: 2026-12-18T10:35:00Z
---

# Test I: Unsupervised Bound-Affix Morphology

[[models/language-id-kernel/kernels/_index|..]]

***

## 1. Role & Reproduction

- **Script:** `models/language-id-kernel/morphology_i.py`
- **Unit Test:** `models/language-id-kernel/tests/test_morphology_i.py`
- **Channel Classification:** Exploratory / Inconclusive (lexicon-free morphology & corpus-coverage diagnostic)
- **Command:** `uv run --no-sync python models/language-id-kernel/morphology_i.py --n-perm 1000 --seed 20261218`

## 2. Method & Statistic

Automatically extracts **strict one-sided bound affixes** from distinct word types (`alen = 1` on `len(stem) >= 2`, `alen = 2` strictly on `len(stem) >= 3` to prevent 2-sign slicing of 4-sign words, plus `len(stem) >= 3` single-sided alternations) and fits five Bronze Age language-family arms under sample-size-invariant proportional Dirichlet smoothing (`lam = 0.05`):

1. **Cuneiform-safe three-vowel projection (`V3: e → i, o → u`):** Places cuneiform corpora (which write no `/o/`) and vocalized Aegean/Semitic corpora on the exact same vowel grid, evaluated under both **`c8_v3`** (`COMMON8 = {D, K, M, N, P, R, S, T} × V3`, masking sparse `{J, W, Q, Z}`) and **`c12_v3`** (`12 series × V3`).
2. **Batch permutation Z-standardization & FWER dual gate:** Scores prefix and suffix CV log-likelihoods across $B = 1{,}000$ joint $S_C \times S_3$ consonant-and-vowel relabelings, standardizing each family to $Z_f = (S_f - \mu_f) / \sigma_f$. A target passes (`PASS:<winner>`) iff both FWER margin (`p_m <= 0.05`) and FWER top-score (`p_t <= 0.05`) clear `0.05`; otherwise the verdict is `INCONCLUSIVE`.
3. **Strict-LB (`n = 505`) vs. Full Opaque-Stem (`n = 710`) Coverage & GORILA Registers:** Because morphological segmentation requires phonetic values *only* on the extracted prefix/suffix edge sign—not inside the stem—Test I evaluates both the `505` strict-Linear-B types and all `710` undamaged multi-sign Linear A types (retaining Linear A-only stem signs like `*301`, `*306`, `*310`, `*188`, `PA₃`, `RA₂`, `TA₂` as opaque symbols while requiring 100% agreed core Linear B values on the extracted edge sign), alongside GORILA clay administrative (`non-Z*`) vs. votive/libation (`Za–Zg`) splits.

## 3. Data Called Upon

- **Target:** `data/linear-a/corpus.json` (`505` undamaged strict-LB types; `710` undamaged opaque-stem types; `Admin` vs. `Votive Za–Zg` splits).
- **Five Bronze Age training arms:** **Greek** (`diodorus_1_5.jsonl`, inflected running prose—never uninflected LSJ lemmas), **Bronze Age Semitic** (`oracc_akkadian.jsonl` + `eupt_tokens.jsonl` + `oracc-levant/oracc_documents.jsonl` Ugarit/Amarna Middle Babylonian), **Anatolian** (`tlhdig_docs.jsonl` `Hit`/`Luw`), **Hurrian** (`tlhdig_docs.jsonl` `Hur`), and **Hattic** (`tlhdig_docs.jsonl` `Hat`/`Hattian`).
- **Calibration & negative controls:** DAMOS-verified Mycenaean Linear B (`linear_b_tokens.jsonl`), held-out Bronze Age Semitic dev split, out-of-set **Latin** (`latinf_forms.jsonl`), and length-matched zero-morphology bigram Markov pseudo-corpora (`n = 505`).

## 4. Calibration & Negative Controls (`B = 1,000`, `seed = 20261218`)

- **Linear B (`n = 2,500`, `1,185` pairs):** **`PASS:greek`** in `c12_v3` (`Z = +2.66`, `p_m = 0.0090`, `p_t = 0.0080`; Semitic `-0.13σ`); Greek `#1` in `c8_v3` (`Z = +2.97`, `p_t = 0.0010`, `p_m = 0.0609`; `10/10` Greek wins on `@505` subsamples).
- **Bronze Age Semitic Dev (`n = 2,500`, `1,602` pairs):** **`PASS:semitic_ba`** in `c8_v3` (`Z = +4.27`, `p_m = 0.0310`, `p_t = 0.0010`); Semitic `#1` in `c12_v3` (`Z = +3.88`, `p_t = 0.0010`; `10/10` Semitic wins on `@505` subsamples).
- **Out-of-Set Latin (`n = 2,500`, `759` pairs):** **`INCONCLUSIVE`** in both `c8_v3` (`p_m = 0.1039`, `p_t = 0.6244`) and `c12_v3` (`p_m = 0.3437`, `p_t = 0.0769`), `0/10` (`0%` FP) on `@505` subsamples in `c8_v3`.
- **Length-Matched Zero-Morphology Bigram Markov (`20` draws @ `n = 505`):** **`0/20` (`0%` FP)** in `c8_v3`.

## 5. Linear A Results (`B = 1,000`, `seed = 20261218`)

| Target | `n` Types | Pairs | `c8_v3` (`COMMON8 × V3`) Verdict & Z-Scores | `c12_v3` (`12 series × V3`) Verdict & Z-Scores |
| --- | ---: | ---: | --- | --- |
| **Strict-LB All** | `505` | `107` | `INCONCLUSIVE` (`anat +2.47, hat +2.44, sem +2.18, hur +2.11, grk +1.05`; `p_m=0.949`) | `INCONCLUSIVE` (**`sem_ba #1 +2.75σ`**, `hur +2.49, hat +2.44, anat +2.44, grk +2.24`; `p_m=0.567`) |
| **Strict-LB Admin (`non-Z*`)** | `398` | `68` | `INCONCLUSIVE` (`hat +2.45, anat +2.35, hur +2.26, sem +1.97, grk +1.01`; `p_m=0.831`) | `INCONCLUSIVE` (`hat +2.97, sem +2.91, hur +2.87, anat +2.72, grk +2.44`; `p_m=0.869`) |
| **Strict-LB Votive (`Za–Zg`)** | `116` | `22` | `INCONCLUSIVE` (`anat +1.40, sem +1.13, hat +0.86, hur +0.68, grk -0.50`; `p_m=0.559`) | `INCONCLUSIVE` (**`sem_ba #1 +1.01σ`**, `anat +0.49, hur +0.12, hat +0.08, grk -0.52`; `p_m=0.257`) |
| **Full Opaque-Stem All** | `710` | `117` | `INCONCLUSIVE` (`hat +2.42, anat +2.37, hur +2.14, sem +2.06, grk +1.06`; `p_m=0.901`) | `INCONCLUSIVE` (**`sem_ba #1 +2.95σ`**, `hur +2.70, hat +2.66, anat +2.58, grk +2.52`; `p_m=0.550`) |
| **Full Opaque-Stem Admin** | `565` | `74` | `INCONCLUSIVE` (`hat +2.41, anat +2.26, hur +2.24, sem +1.85, grk +1.08`; `p_m=0.764`) | `INCONCLUSIVE` (**`sem_ba #1 +3.12σ`**, `hur +3.04, hat +3.04, anat +2.80, grk +2.77`; `p_m=0.841`) |
| **Full Opaque-Stem Votive** | `155` | `24` | `INCONCLUSIVE` (`anat +1.42, sem +1.19, hat +0.88, hur +0.77, grk -0.71`; `p_m=0.596`) | `INCONCLUSIVE` (**`sem_ba #1 +1.07σ`**, `anat +0.68, hur +0.33, hat +0.31, grk -0.59`; `p_m=0.355`) |

Expanding coverage from the `505` strict-Linear-B types to all `710` undamaged multi-sign types (`+205` words containing Linear A-only stem signs) adds only **`+10`–`+11` strict-LB-affix pairs** (`107 → 117`, e.g., `A-SA-RA₂`, `I-QA-*118`, `PA₃-NI-NA`, `A-TA-I-*301-WA-E/JA`; plus `1` prefix and `4` suffixes whose edge sign itself is non-LB). Observed prefix shares under strict one-sided containment (`extract_affixes_v3`): Linear B `0.300` (`355/1,185`), Greek `0.330` (`4,670/14,155`), Bronze Age Semitic `0.424` (`5,029/11,853`), and Linear A `0.458` (`49/107` strict-LB; `0.444` across `710` opaque-stem types).

## 6. What It Demonstrates & Corpus-Size Ceiling

1. **Sharply non-Greek across all splits:** Greek ranks dead last on every Linear A split (`+1.05σ` on all strict-LB words and `-0.50σ` to `-0.71σ` on votive `Za–Zg`), in sharp contrast to Mycenaean Linear B (`PASS:greek` in `c12_v3`, `+2.97σ` in `c8_v3`).
2. **Bronze Age Semitic ranks `#1` across All, Admin, and Votive under `c12_v3` (full opaque-stem corpus):** Retaining `{J, W}` glides lifts `semitic_ba` to `#1` on full (`+2.95σ`), administrative (`+3.12σ`), and votive (`+1.07σ`) Linear A—consistent with `JA-`/`A-`/`I-` prefix enrichment above Linear A's non-affixing singletons (`A-` `23.8%` vs. `9.6%`, `JA-` `7.9%` vs. `4.4%`, `-TA` `9.3%` vs. `3.8%`, `-ME` `5.8%` vs. `< 3.5%`).
3. **Why unsupervised morphology remains `INCONCLUSIVE`:** All four `/a, i, u/` Ancient Near Eastern families (Bronze Age Semitic, Anatolian, Hurrian, Hattic) cluster within `~0.3σ` of one another (`p_m = 0.26–0.95`). Even restoring all `205` undamaged words with Linear A-only stem signs (`505 → 710`) adds only `10–11` bound pairs because of Linear A's `81.8%` hapax rate—demonstrating an absolute corpus-size ceiling on unanchored bound-affix language identification. Test I is therefore held as **Exploratory / Inconclusive** and never combined with [[models/language-id-kernel/kernels/j-auto-anchors|Test J]].
