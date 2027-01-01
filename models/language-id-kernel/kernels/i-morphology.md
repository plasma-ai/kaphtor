---
name: models/language-id-kernel/kernels/i-morphology
title: "Test I: Bound Morphology and Prediction"
desc: "Word forms that differ by a sign at the edge, compared by find site and language family, and a prediction test that holds out related forms and documents."
tags: [linear-a, kernel-i, morphology, exploratory, inconclusive]
created: 2026-11-23T19:35:00Z
updated: 2027-01-02T01:19:11Z
---

# Test I: Bound Morphology and Prediction

[[models/language-id-kernel/kernels/_index|..]]

**Exploratory and inconclusive.** Similar spellings cluster at Haghia Triada. This occurs about as often when the extra sign falls inside the word as when it falls at an edge. A model trained on other spellings and documents did worse on average when it used the first and last signs to predict which end to remove. The language of the corpus remains open.

## 1. Prediction and locality

Run from the repository root. The first command produces the [prediction ledger](../runs/morphology-i-predictions.json). The second produces the [diagnostic ledger](../runs/morphology-i-diagnostics.json).

```sh
uv run --no-sync python models/language-id-kernel/morphology_i.py --predict --n-perm 9999 --seed 20261218 --json
uv run --no-sync python models/language-id-kernel/morphology_i.py --diagnostics --n-perm 1000 --seed 20261218 --json
```

The [runner](../morphology_i.py) shares its pair inventory with the [prediction code](../prediction_i.py). [Prediction tests](../tests/test_prediction_i.py) cover split boundaries, ambiguous forms, controls and replay. The [morphology tests](../tests/test_morphology_i.py) cover extraction and scoring. The analysis is retrospective.

### Do related spellings cluster at a site?

The 101 relationships come from 505 distinct undamaged spellings with secure Linear B sign values.

The analysis uses `site` in `data/linear-a/corpus.json` and [the census rules for physical objects](../../../tools/views/counts.py). Of the **48** relationships sharing a site, **40** share Haghia Triada. Among single-sign edge additions with both spellings in the same site and register, Haghia Triada accounts for 38 of 42.

| Comparison | Observed | Mean under shuffle | At least as large / 9,999 | Raw p | Holm p |
|---|---:|---:|---:|---:|---:|
| Same site | 48 / 101 | 38.16 | 129 | .0130 | .0650 |
| Same site after removing Haghia Triada | 8 / 37 | 6.41 | 2,844 | .2845 | .8535 |
| Same object within site | 4 / 101 | 1.38 | 438 | .0439 | .1756 |
| Same object within site and recorded hand | 4 / 101 | 3.86 | 6,627 | .6628 | 1 |
| Same-site rate at edges minus interior | −1.01 pp | +2.11 pp | 6,715 | .6716 | 1 |

Each shuffle moves the complete set of witnesses for a spelling together. Types can exchange profiles only at the same length, number of physical objects and pattern of support (tablet or other) and register (Za–Zg or other) across those objects. Object comparisons also fix site, then scribal attribution, retaining missing hands as a separate category. A type shared by several pairs moves once. These one-sided tests assume exchangeability within the stated groups. The Monte Carlo estimate adds one to the upper-tail count and denominator. Holm covers all five exploratory locality comparisons. The [suite correction](../multiple-testing.md) uses the language comparison below.

**Are edges special?** For every pair differing by exactly one sign, locate the deletion before looking up either site. The same-site rates are **44/92 (47.8%)** at the edges and **21/43 (48.8%)** in the interior. `I-DA-DA / I-DA` permits either deletion of `DA` and is set aside. The last row tests whether the edge advantage exceeds that under shuffled provenance. Interior alterations may themselves carry grammar. They check how specific the local clustering is to word edges.

### Can other forms predict which end to remove?

For `A-KA-RU` (HT 2, HT 86a/b), removing the first sign yields `KA-RU` (HT 97a). Removing the last yields `A-KA`, absent from the strict set. Either end could win. The label records only which shorter spelling occurs. It supplies no gloss or grammatical function.

Of 505 spellings, 166 are too short, 254 have neither alternative, eight have both and four share a physical object with the shorter form. For example, `DI-DE-RU` on HT 86a and `DI-DE` on HT 86b are excluded even though the longer form recurs elsewhere. **73 decisions remain**, 33 left and 40 right.

Group together each full spelling and both possible trims, including unattested alternatives, under V3 (`e → i`, `o → u`). Connect the 101 relationships above as well. Withhold the entire connected group and every object on which any of its members occurs. Rebuild the training labels on what remains. The 38 groups guard against copying related spellings. Actual roots remain unknown and folds share training data.

| Exclusion | Decisions | Correct with spelling | Correct with spelling and edges | Gain in nats per decision |
|---|---:|---:|---:|---:|
| Related spellings and objects | 73 | 36 | 38 | −0.241 |
| Also recorded hands | 73 | 38 | 41 | −0.222 |
| Also sites | 73 | 44 | 40 | −0.188 |
| Omit Test H roster candidates | 53 | 28 | 30 | −0.205 |
| Rebuild without Haghia Triada | 25 | 21 | 19 | −0.071 |

The direction frequency alone gives 40 correct. Adding edge evidence to ordinary spelling gets two more answers right than spelling alone, but the model puts too much confidence in wrong answers. It loses log score in 23 of 38 groups. Weighting groups equally gives −0.208 nats. Deleting one group at a time from the scored rows gives −0.267 to −0.202. These are sensitivity ranges. They do not measure sampling uncertainty from independent trials.

The shared model also trails a model using only edge examples in the query’s site and register by 0.104 nats on the document split. Unknown hands cannot be withheld as identified scribes. [Test H](h-onomastics.md) flags 57 possible roster names from words of at least three signs followed by `1`. The sensitivity check excludes pairs touching them from training and scoring and removes these forms from the spelling model. This proxy can miss names and include common words.

#### Scoring rule

Both models start with the training log odds of removing the first sign, adding ½ to each side count. The spelling model adds the log likelihood ratio of the two proposed bases under a V3 bigram model with word boundaries, one vote per training type and ½ per possible next sign or end. The edge model adds the first and last sign log likelihood ratios conditional on side, with ½ per key on the 39-key grid. Missing either class gives zero edge evidence. The combined model adds both terms with unit weight. Correlation between the terms can make the result overconfident. The gain is the paired difference in log probability assigned to the observed answer.

### Can the edge model distinguish known languages?

Each reference learns the direction of deletion on its training types. The same stable cap of 2,500 types and omission spelling apply to every source. The comparison separates OSHB Hebrew from the Akkadian-heavy Bronze Age reference and uses TLHdig Hurrian alone. The other arms use Diodorus, Hittite with Luwian, and Hattic. Controls use development documents or the independent Linear B corpus. The known-language task measures single-trim attestation in capped type lists. The additional physical-object filter applies to Linear A only.

Purge reference examples sharing the query or either trim under V3, extending protection to the full spelling group for Linear A. Score both sides with equal prior odds and average their mean log scores equally. A reference must beat an even guess and every competitor to lead. Latin is outside the reference set.

| Control | Decisions | Expected | Result |
|---|---:|---|---|
| OSHB Hebrew | 499 | Hebrew | All below an even guess |
| Bronze Age Semitic | 777 | Bronze Age Semitic | All below an even guess |
| TLHdig Hurrian | 365 | Hurrian | Hurrian leads (+0.018 nats) |
| Linear B | 561 | Greek | All below an even guess |
| Latin | 107 | No winner | No winner |

**Calibration fails.** On Linear A the descriptive gains are Bronze Age Semitic −0.049, Hebrew −0.094, Anatolian −0.109, Hurrian −0.113, Hattic −0.123 and Greek −0.160 nats. None improves on equal odds. This result cannot identify a language or exclude Semitic grammar. A decisive grammar test needs independent evidence for which grammatical role each form fills.

## 2. Language-family comparison

Automatically extracts **strict one-sided bound affixes** from distinct word types (`alen = 1` on `len(stem) >= 2`, `alen = 2` strictly on `len(stem) >= 3` to prevent 2-sign slicing of 4-sign words, plus `len(stem) >= 3` single-sided alternations) and fits five Bronze Age language-family arms under sample-size-invariant proportional Dirichlet smoothing (`lam = 0.05`) using **stable SHA-256 hash type-capping** (`_cap_types_stable`, `max_types = 2,500`, invariant to minor vocabulary insertions/deletions):

1. **Cuneiform-safe three-vowel projection (`V3: e → i, o → u`):** Places cuneiform corpora (which write no `/o/`) and vocalized Aegean/Semitic corpora on the exact same vowel grid, evaluated under both **`c8_v3`** (`COMMON8 = {D, K, M, N, P, R, S, T} × V3`, cleanly omitting sparse `{J, W, Q, Z}` edges rather than collapsing them into bare vowels) and **`c12_v3`** (`12 series × V3`).
2. **Batch permutation Z-standardization & FWER dual gate:** Scores prefix and suffix CV log-likelihoods across $B = 1{,}000$ joint $S_C \times S_3$ consonant-and-vowel relabelings, standardizing each family to $Z_f = (S_f - \mu_f) / \sigma_f$. A target passes (`PASS:<winner>`) iff both FWER margin (`p_m <= 0.05`) and FWER top-score (`p_t <= 0.05`) clear `0.05`; otherwise the verdict is `INCONCLUSIVE`.
3. **Strict-LB (`n = 505`, `729` tokens, `409/505 = 81.0%` hapax) vs. Full Opaque-Stem (`n = 710`) Coverage & GORILA Registers:** Evaluates both strict-Linear-B types (`101` distinct relations / `107` edge observations) and all `710` undamaged multi-sign Linear A types (retaining Linear A-only stem signs as opaque symbols while requiring agreed core Linear B values on the extracted edge sign), alongside GORILA clay administrative (`non-Z*`) vs. votive/libation (`Za–Zg`) splits.
4. **Diagnostics (`--diagnostics`):** Runs (a) strict 3-sign equal-length final-vowel alternation audit, (b) tablet-support-matched provenance permutations (`same_site`, `same_tablet`), (c) exact length-histogram order-1 Markov false-positive controls (`20` draws matching `{2:166, 3:195, 4:105, 5:30, 6:6, 7:2, 8:1}`), and (d) exact length-matched `n = 505` small-sample power checks on Linear B and held-out Bronze Age Semitic.

## 3. Data Called Upon

- **Target:** `data/linear-a/corpus.json` (`505` undamaged strict-LB types; `710` undamaged opaque-stem types; `Admin` vs. `Votive Za–Zg` splits).
- **Five Bronze Age training arms:** **Greek** (`diodorus_1_5.jsonl`, inflected running prose—never uninflected LSJ lemmas), **Bronze Age Semitic** (`oracc_akkadian.jsonl` + `eupt_tokens.jsonl` + `oracc-levant/oracc_documents.jsonl` Ugarit/Amarna Middle Babylonian), **Anatolian** (`tlhdig_docs.jsonl` `Hit`/`Luw`), **Hurrian** (`tlhdig_docs.jsonl` `Hur`), and **Hattic** (`tlhdig_docs.jsonl` `Hat`/`Hattian`).
- **Calibration & negative controls:** DAMOS-verified Mycenaean Linear B (`linear_b_tokens.jsonl`), held-out Bronze Age Semitic dev split, out-of-set **Latin** (`latinf_forms.jsonl`), and exact length-histogram zero-morphology bigram Markov pseudo-corpora (`n = 505`).

## 4. Calibration, Negative Controls & Small-Sample Power (`B = 1,000`, `seed = 20261218`)

- **Linear B (`n = 2,500`, `921` distinct relations; `797` `c8_v3` / `1,157` `c12_v3` obs):** **`PASS:greek`** in BOTH **`c8_v3`** (`Z = +3.48`, `p_m = 0.0370`, `p_t = 0.0010`; Semitic `+0.23σ`) and **`c12_v3`** (`Z = +2.93`, `p_m = 0.0080`, `p_t = 0.0020`; Semitic `-0.34σ`).
- **Bronze Age Semitic Dev (`n = 2,500`, `1,437` distinct relations; `1,648` `c8_v3` / `1,706` `c12_v3` obs):** **`PASS:semitic_ba`** in BOTH **`c8_v3`** (`Z = +4.38`, `p_m = 0.0160`, `p_t = 0.0010`) and **`c12_v3`** (`Z = +4.01`, `p_m = 0.0390`, `p_t = 0.0010`).
- **Arm Composition & Cross-Branch Scope (`--diagnostics`):** Under the `2,500`-type cap, `semitic_ba` is **`97.3%` East Semitic Akkadian** (`1,743` ORACC Akkadian + `689` Levant MB Akkadian) vs. `94` Ugaritic (`68` Ugaritic-only). Accordingly, held-out 1st-millennium Northwest Semitic (`hebrew`, `aramaic`) and sparse `ugaritic` dev all score `INCONCLUSIVE` against this Akkadian-dominated arm (`p_m = 0.068–0.842`).
- **Out-of-Set Latin (`n = 2,500`, `490` distinct relations; `789` `c8_v3` / `804` `c12_v3` obs):** **`INCONCLUSIVE`** in both `c8_v3` (`p_m = 0.0390`, `p_t = 0.4555`) and `c12_v3` (`p_m = 0.1798`, `p_t = 0.0360`).
- **Exact Length-Histogram Bigram Markov (`20` draws @ Linear A exact length histogram):** **`0/20` (`0%`) Semitic FP** in both `c8_v3` and `c12_v3` (`3/20` any-family FP in `c8_v3`, `4/20` in `c12_v3`, driven by Linear B/Hurrian bigram generators).
- **Small-Sample Power at Exact Linear A Size (`20` draws @ `n = 505`):** Genuine held-out **Bronze Age Semitic** ranks `#1` `17/20` (`c8_v3`) and `18/20` (`c12_v3`) times, yet clears the strict dual gate only **`5/20` (`25%`) in `c8_v3`** and **`2/20` (`10%`) in `c12_v3`** (Linear B Greek: `15/20` rank `#1`, `3/20` dual pass in `c8_v3`; `19/20` rank `#1`, `12/20` dual pass in `c12_v3`).

## 5. Linear A Results (`B = 1,000`, `seed = 20261218`)

| Target | `n` Types | Rel / Obs (`c8` / `c12`) | `c8_v3` (`COMMON8 × V3`) Verdict & Z-Scores | `c12_v3` (`12 series × V3`) Verdict & Z-Scores |
| --- | ---: | ---: | --- | --- |
| **Strict-LB All** | `505` | `101` (`91 / 107`) | `INCONCLUSIVE` (`hat +2.24, hur +2.15, anat +2.02, sem +1.81, grk +1.67`; `p_m=0.861`) | `INCONCLUSIVE` (**`sem_ba #1 +2.88σ`**, `grk +2.70, hur +2.54, hat +2.44, anat +2.30`; `p_m=0.644`) |
| **Strict-LB Admin (`non-Z*`)** | `398` | `66` (`59 / 68`) | `INCONCLUSIVE` (`hat +2.39, hur +2.17, grk +1.94, anat +1.70, sem +1.30`; `p_m=0.641`) | `INCONCLUSIVE` (`grk +3.06, hat +2.97, sem +2.86, hur +2.84, anat +2.57`; `p_m=0.809`) |
| **Strict-LB Votive (`Za–Zg`)** | `116` | `19` (`17 / 22`) | `INCONCLUSIVE` (**`sem_ba #1 +0.98σ`**, `anat +0.98, hur +0.43, hat +0.18, grk -0.63`; `p_m=0.999`) | `INCONCLUSIVE` (**`sem_ba #1 +1.21σ`**, `anat +0.46, hur +0.18, hat +0.08, grk -0.54`; `p_m=0.131`) |
| **Full Opaque-Stem All** | `710` | `99 / 117 obs` | `INCONCLUSIVE` (`hat +2.30, hur +2.30, anat +2.18, grk +1.79, sem +1.78`; `p_m=0.996`) | `INCONCLUSIVE` (**`sem_ba #1 +3.06σ`**, `grk +3.02, hur +2.76, hat +2.66, anat +2.54`; `p_m=0.921`) |
| **Full Opaque-Stem Admin** | `565` | `65 / 74 obs` | `INCONCLUSIVE` (`hat +2.36, hur +2.26, grk +2.01, anat +1.75, sem +1.32`; `p_m=0.825`) | `INCONCLUSIVE` (`grk +3.36, sem +3.15, hat +3.04, hur +3.03, anat +2.73`; `p_m=0.587`) |
| **Full Opaque-Stem Votive** | `155` | `18 / 24 obs` | `INCONCLUSIVE` (`anat +1.15, sem +0.92, hur +0.62, hat +0.34, grk -0.82`; `p_m=0.697`) | `INCONCLUSIVE` (**`sem_ba #1 +1.23σ`**, `anat +0.65, hur +0.39, hat +0.31, grk -0.54`; `p_m=0.200`) |

## 6. Locality diagnostic and power limits

1. **Siglum grouping (`--diagnostics`).** The diagnostic groups documents by the letters of the siglum, which separates `HT`, `HTW` and `HTZ`, all from Haghia Triada. Section 1 uses the catalogue's sites and its counts are the ones to cite. Across the `101` distinct strict-LB relations, **`44` share a site** against a permutation matching the number of distinct tablet IDs of `26.25` (**`p = 0.00100`**), and **`4` occur on the same physical tablet** (`ZA10a`: `TA-NA-TE / A-TA-NA-TE`, `HT6a`: `KA-PA / KA-PA-QE`, `HT86`: `DI-DE / DI-DE-RU`, `HT122`: `DA-RE / SI-DA-RE`) against `1.17` expected (**`p = 0.02697`**).
2. **Restricted 3-sign final-vowel alternations hit a bounded permutation floor:** Strict 3-sign types (`n = 195`) yield only `4` final-vowel pairs preserving the final consonant (`A-DA-RA/RO`, `DA-TA-RA/RE`, `SI-DA-RE/RO`, `TA-NA-TE/TI`), leaving **`3` distinct V3 contrasts—all on `R`**—with uniform endpoint counts `q_Ra = q_Ri = q_Ru = 2`, bounding any isolated permutation test at **`p_min = 1/8 = 0.125` (`c8`) / `1/12 = 0.0833` (`c12`)**.
3. **Why unsupervised morphology remains `INCONCLUSIVE`:** At Linear A's `409/505 = 81.0%` strict-sample hapax rate (`101` distinct relations; `91` `c8_v3` / `107` `c12_v3` edge observations), even genuine Bronze Age Semitic dev text has only `10%–25%` dual-gate power despite ranking `#1` `85%–90%` of the time, the `semitic_ba` arm is `97.3%` East Semitic Akkadian (failing to calibrate on held-out Hebrew/Aramaic), and the four `/a, i, u/` ANE arms cluster tightly (`p_m = 0.131–0.999`). Test I therefore stands as **Exploratory / Inconclusive** and is never combined with [[models/language-id-kernel/kernels/j-auto-anchors|Test J]].
