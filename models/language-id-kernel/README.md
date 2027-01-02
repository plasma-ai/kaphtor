---
name: models/language-id-kernel/README
title: "Linear A language identification · Tests A–M and exploratory Test R"
desc: "Results and replication commands for Tests A–M and the separate exploratory Test R on three-sign spellings in Linear A and the Ebla archives."
tags: [linear-a, probabilistic-model, language-identification, readme]
created: 2026-11-23T20:42:00Z
updated: 2027-01-02T16:05:04Z
---

# Linear A language identification · Tests A–M and exploratory Test R

## Summary

Using **agreed Linear B sign values alone**, **zero LLMs**, and **zero project-lexicon inputs** (`lexicon.json`, `translations.json`, and `onomasticon.json` are never read), this thirteen-test suite tests Linear A (`data/linear-a/corpus.json`) against seven ancient language families and isolates (**Semitic, Greek, Anatolian, Hurrian, Hattic, Sumerian, Latin**, plus **Egyptian** and **Kassite** onomastics). The thirteen Linear A comparisons run from a fresh clone, which includes the saved controls of Test E. A full refit of those controls requires [additional source files](kernels/e-verbal-frames.md#reproduction). An interactive dashboard mirrors the suite at [kernel.knossot.org](https://kernel.knossot.org/).

> *Terminology note:* The directory path `models/language-id-kernel/` and the 22 November 2026 pre-registration artifacts (`SIGNATURE.txt`, `kernel-specs.md`, `preregistration-draft.md`) retain their legacy `kernel` filenames for URL and hash stability, as do the pages under `kernels/`; each channel A–M is a statistical hypothesis test or robustness audit, not an SVM/Mercer kernel.

### Headline Findings

- **D, J and K examine overlapping anchors. F examines ligatures, and M tests conditional transfer** (alongside Test G's description of the variant spellings of `PK Za 11`, and Test L's backward-projection stress-tests and negative controls). **Tests A and B** capture `/a, i, u/` macro-typology, **Test H** documents Knossos-vs-Pylos intra-Aegean continuity (`p = 0.00077 / 0.00371`) and ranks Levantine Semitic personal names `#1` in V3 names-only comparisons (`p_full12 = 0.018–0.090`, `p_common8 = 0.83–0.90`), and **Tests C, E, and I** remain **Exploratory / Inconclusive** under strict randomized-grid / Markov nulls.
- **How to read the results.** D, J and K reuse words. J reports both the individual dictionary tests and the direct comparison with the strongest rival. Their p-values address different questions.
  1. **Test D—Pre-Linguistic Anchors (`anchors_d.py`):** **Semitic wins at a ~237,000 : 1 Bayes factor** (`ΔLL = +12.374` over Hurrian, `Z_perm = +7.46`, `p = 0.00010`, `0/10,000` swaps). Each likelihood is normalized over every word of the same length. The margin depends on the rivals' word lists, which have Greek *kados* and the Hurrian and Anatolian *aganni* among the vessel words. Survives all 8 leave-one-out drops (`p = 0.00010`) and dropping all 3 trade-loan suspects (`~2,720 : 1`, `Z = +6.30`). Pure arithmetic `KU-RO`/`KI-RO` alone leads at `16.5 : 1` (`p = 0.00640`), where Hurrian passes the grid as well. *Linear B gate:* Greek `Z = +8.00, p = 0.00010`; Semitic rejected (`p = 0.100`). *(Exploratory sensitivity ladder on the same synsets—[Test D′](kernel-d-sensitivity-expansion.md), `sensitivity_d_prime.py`, zero `KA-PA` inflation: adding blind untranslated `DA-RO-PA` on `HT 38` reaches **`~446,000 : 1`** strict-LB; folding `PA₃` on `HT 31`'s 3 vessel drawings reaches **`~0.91M–4.39M : 1`**, and **`~15.7M : 1`** with `PO-TO-KU-RO`; strict-LB sans trade loans **`~5,133 : 1`**, `K`-free **`58.4 : 1`**.)*
  2. **[Test J—Automated Dictionaries](kernels/j-auto-anchors.md).** On seven words covered by all six syllabic dictionaries, Bronze Age Semitic leads Sumerian by 2.793 nats. It stays ahead after each single-word omission. Reassigning consonants gives `p = 0.0675` and reassigning meanings gives `p = 0.4524`. Including `KI-RO` with a uniform prediction for the missing Hurrian entry gives `p = 0.0190` and `0.1756`. The individual Akkadian result (`p = 0.01190`) measures that dictionary’s own score under reassignment.
  3. **[Test I—Bound Morphology](kernels/i-morphology.md).** Of the 48 pairs that share a site, 40 share Haghia Triada. Edge and interior changes cluster at similar rates. Across 73 held-out decisions, adding the first and last signs to a spelling model costs 0.241 nats per decision. The language comparison remains inconclusive.
  4. **[Test K—Tablet Arithmetic](kernels/k-fractions.md).** Holding out whole tablets, `KU-RO` predicts 7 of 18 amounts. Under exchanges of marker sequences between lists matched by site and length, the exact totals comparison gives `p = 0.0000283`. Matching scribal groups too gives `p = 0.333`. `KI-RO` fits subtraction once. The direct language comparison stops at the Linear B control. The dictionary result for the pair (`p = 0.00720`) assumes both meanings.
  5. **[Test F—Ligatures and Adjacent Signs](kernels/f-acrophony.md).** The original ten give Semitic `Z = +5.53` and `p = 0.00010` on its own grid score. Adding `ME-VIN` and `VIN-SU` to the 29-item fitted comparison gives a Semitic lead of 3.718 nats over Hurrian. Without oil, Hurrian leads by 1.174 nats. F remains auxiliary.
  6. **Test G—Formula Variant Coherence (`dialect_g.py`):** **5 / 5** variant pairs (`PK Za 11` vs. common formula; `[U-NA-RU-KA-NA-SI]` is a restoration) are described by 4 regular CV rules, which no random bundle of 10,000 matches. A description and no test of significance: the rules were written from these pairs, and no rival language is scored. Not a two-region dialect split.
  7. **Test C—Size-Locked Inflected Phrase-Segmentation Cohesion (`liturgy_c.py`—*Exploratory / Inconclusive*):** Size-locked (`K = 3,000` `plene` / `2,836` `omission`) inflected running-text CV vocabularies scored continuously via Forward semi-Markov DP (`0/71–0/72` `0.0%` non-Semitic FP across shipped `dev` + Sumerian isolate controls under `p_max_margin`; `53%–67%` Akkadian and `73%–80%` Hebrew power). Semitic ranks `#1` on `IO Za 2` (`+1.91b`) and the deduplicated 33-vessel slices (`+20.71b` / `+18.80b`), **but** every slice and configuration remains null (`IO Za 2` `p_max_margin = 0.496–0.744`; `ba_only` `FORMULA_FAMILY_EXCL_32` `0.075` `full12`, `0.197` `common8`, `L1WO 0.163`); clean epigraphic screening leaves `18` formula vessels / `0` non-`J` paradigm edges (`p_min = 1.0`, or `1/8 = 0.125` across all clean `Za`).
  8. **Test M—Cross-Domain Posterior Transfer & Dictionary-Free QAP (`transfer_m.py`—*Conditional Supporting Evidence + Exploratory QAP*):** Transfers Test J's exact `40,320`-permutation `COMMON8` posterior (`LA_VESSEL_CLEAN_7`/`8`) onto Test F″'s equal-capacity ligatures (`ULTRA_29`, `STRICT_26`, `FULL_36`; pinned `runs/transfer-m-2026-12-21.json`). *Linear B gate:* `greek → greek` passes all four nulls (`gain = +3.982`, `p_left = 0.00176`, `p_right = 0.00154`, `p_dom = 0.00032`, `p_train = 0.00050`), while `greek → semitic` also leaks (`p_dom = 0.00488`). On Linear A, **`akkadian → semitic`** clears all four nulls across `CLEAN_7 → ULTRA_29`, `STRICT_26`, and `CLEAN_8 → ULTRA_29` (`p_left = 0.0017–0.0020`, `p_right = 0.0018–0.0066`, `p_dom = 0.016–0.043`, exact `p_train = 0.033–0.048`), and **`ba_sem_admin → semitic`** clears `p_left = 0.00015–0.00161`, `p_right = 0.00047–0.00226`, and `p_dom = 0.021–0.047` (`p_train = 0.107–0.238`), while Greek, Anatolian, and Hurrian all fail (`p_dom = 0.65–0.89`)—qualified by OIL dependence (`drop_OIL` `p_dom = 0.246–0.256`) and overlap with Tests J and F″. Companion **`--qap`** (zero dictionaries, zero anchors, permutation-equivariant `perm_then_res`, `w = 0.50`, `0/482` Semitic FP, `LB → Greek p_maxM = 0.0089–0.0205`) ranks `ba_semitic` `#1` across all five Linear A slices including toponym-free votives (`p_M = 0.012–0.054`, `p_maxM = 0.042` HT / `0.129–0.141` All).
- **Adversarial Stress-Testing & Negative Controls (`Test L`, `homomorph_l.py`):** Operationalizes Steele & Meißner (2017) and Salgarella (2020) backward-projection caution alongside Valério & Ferrara (2020) and Ferrara, Montecchi & Valério (2022) on CH↔LA continuity: **`8/8`** Test D and **`7/7`** Test J L1SO drops pass `p_perm <= 0.05` (Test J dual-null `p_concept` `3/7`); under `20%` / `30%` random consonant-series corruption, Test D Semitic holds **`100%`** / **`98.67%`** rank-1 (**`92%`** / **`83%`** `p_perm <= 0.05`); on the archived 5-vowel bound-affix sensitivity helper retained in `homomorph_l.py` (distinct from Test I's `V3` five-family model above), Salgarella & Castellan's independent **SigLA word segmentation (`sigla_db.json`)** yields `M = +35.12, p_M = 0.00200`, `10/12` single-series drops pass (`drop T` #1 collapse `p_M = 0.26347`), `drop Q+Z` gives `M = +44.11`, and `ε = 0.2 / 0.3` holds `86% / 70%` rank-1; and Stage L4 explicitly logs calibrated nulls (Tests A/B `p_perm > 0.05`, CH→LA acrophony `3/20, p ≈ 0.31`, and live Linear B single-sign open-dictionary ligature saturation `p = 0.39521`).
- **Joint `A + B + D` score, descriptive only.** The run gives a Stouffer score of `+5.429` (`+1.373` without D). A and B share words and training material. Both rank Semitic first. Neither lead is unusual under its consonant grid (`p = 0.0995` and `0.2697`).
- **Correction for many tests ([multiple-testing.md](multiple-testing.md)):** with J’s individual Akkadian score and K’s assigned pair, D, F, K and J pass at 5% under Benjamini-Hochberg, and only D and F under the stricter Benjamini-Yekutieli. D, J and K share words, so they are one body of evidence and not three.

For more—including the `2026-11-24` Test K & L analysis, a five-command adversarial vetting protocol, and the full ten-test baseline—see **[Significance & Interpretation (`2026-11-24`)](results-significance-2026-11-24.md)**, **[Bologna Adversarial Vetting Guide](ferrara-vetting-guide.md)**, and **[Baseline Significance Report (`2026-11-23`)](results-significance-2026-11-23.md)**.

### All Thirteen Test Scores at a Glance (`2027-01-01`)

| Test | Channel | Linear B / Dev Gate | Linear A Winner | Semitic Score & Margin | Null Test(s) | Signal Class | Deep Dive |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **A. Word-Shape LID** | 505 strict-LB types | LB → Greek `1.0/1.0` | **Semitic (#1)** | `5.538` bits/sign (`M = +0.922` vs Greek) | `Z_perm = +1.24, p = 0.0995` | Vowel-core macro-typology | [a-word-shape.md](kernels/a-word-shape.md) |
| **B. Kober Trios** | 599 cross-object pairs | Greek first on Linear B development data | **Semitic (#1)** | `20.0633` bits per pair (`+2.5344` vs Anatolian) | `Z = +0.707, exact p = 0.2697` | Inconclusive | [b-kober-trios.md](kernels/b-kober-trios.md) |
| **C. Liturgical Cohesion** | `IO Za 2` (`7`), `CORE_4`, `39`-type 33-vessel (`K=3,000`) | **PASS** (`101` shipped controls: `0/71` `0.0%` FP `plene`, `0/72` `omission`; Akk `53–67%`, Heb `73–80%`) | **Semitic (#1)** *(on `IO Za 2` & 33-vessel)* | `IO Za 2 +1.91b`; `EXCL_32 +18.80b` (`ba_only +17.62b`) | `IO Za 2 p_max=0.496–0.744`; `ba_only EXCL_32 0.075` *(L1WO `0.163`, C8 `0.197`)* | **Exploratory / Inconclusive** *(unanchored formula)* | [c-liturgy.md](kernels/c-liturgy.md) |
| **D. Pre-Linguistic Anchors** | 8 arithmetic/vessel/grain words | **PASS** (LB Greek `Z = +8.00`; Sem `p = 0.100`) | **Semitic (#1)** | `LL = -58.366`, **`ΔLL = +12.374`** (~237,000:1 BF) | **`Z = +7.46, p = 0.00010`** *(11/11 ablations pass)* | **Primary phonetic comparison** | [d-anchors.md](kernels/d-anchors.md) |
| **E. Verb endings and grammatical context** | 46 votive words of ≥4 signs | 5/5 for word edges. Direct context check failed. | **Hebrew verb forms (#1)** | `25.059` bits/word (`M = +1.056` vs Hurrian) | `Z = +0.85, p = 0.208` | Inconclusive. Context tested on known languages only. | [e-verbal-frames.md](kernels/e-verbal-frames.md) |
| **F. Ligature Acrophony** | 10 `GRA/OLE/VIN` adjuncts | **PASS** (LB Greek `Z = +4.31`; Sem `p = 0.362`) | **Semitic (#1)** | `LL = -20.367`, **`ΔLL = +28.17`** | **`Z = +5.53, p = 0.00010`** | Auxiliary phonetic *(single-sign)* | [f-acrophony.md](kernels/f-acrophony.md) |
| **G. Formula Variants** | 5 pairs (`PK Za 11` vs. common) | 10,000 random 4-rule bundles | **No rival scored** *(4-rule bundle)* | `5 / 5` exact hits (`perm_mean = 0.0068`) | none: the rules were written from the pairs | Description *(not regional; small `n = 5`)* | [g-dialect.md](kernels/g-dialect.md) |
| **H. Roster Onomastics & Continuity** | `57` `WORD 1` slots; KN-vs-PY exact overlap; `V3` names-only | **PASS** (Disjoint Pylos `441` Greek PNs → Greek `p = 0.0020` both grids) | KN-vs-PY continuity; **Levant Semitic PNs #1** in `V3` names-only | KN>PY PNs `16/824` vs `1/640`, places `5/114` vs `0/231`; `V3` Lev `5.14` vs Grk `5.47` | Fisher `p = 0.00077 / 0.00371`; `V3` `p_12 = 0.018–0.090`, `p_c8 = 0.83–0.90` | Cultural & onomastic diagnostic | [h-onomastics.md](kernels/h-onomastics.md) |
| **I. Bound morphology** | 505 strict types, 73 predictions and a 710-type comparison | Greek and BA controls pass. Direction model recognizes Hurrian but misses Hebrew, BA Semitic and Greek. | Inconclusive | BA Semitic `+3.06σ` vs Greek `+3.02σ` | Margin `p = 0.921`. Locality `p = 0.013`, Holm `0.065` | Exploratory | [Test I](kernels/i-morphology.md) |
| **J. Automated dictionary comparison** | 7 shared words from `CLEAN_8` | Greek wins on 9 Linear B words | Bronze Age Semitic | +2.793 nats vs Sumerian | Grid `p = 0.0675`, meanings `p = 0.4524` | Direct comparison inconclusive | [j-auto-anchors.md](kernels/j-auto-anchors.md) |
| **K. Fractions and accounting** | 332 forecasts across 79 objects | Direct Greek control `p = 0.5321` | `KU-RO` marks totals | Semitic `+0.979` in log similarity on the assigned pair | Totals `p = 0.0000283` by site and list length, `0.333` with hand matched | Accounting role supported. Language unresolved. | [k-fractions.md](kernels/k-fractions.md) |
| **L. Backward-Projection Audit** | SigLA, 12-series drops, L1SO, D+I corruption, L4 nulls | **PASS** (LB L3 `100%` at `ε=0.2`, `99.67%` at `0.3`; L4 LB ligatures fail `p = 0.395`) | **Robust (`Semitic`) + 3 calibrated nulls** | SigLA sole pass **`p_M = 0.0020`**; `10/12` single-drops; `ε=0.2` D **`92%`** `p<=0.05` / I **`86%`** | **`8/8` D & `7/7` J `p_perm` pass** *(J `p_concept` `3/7`)*; `Drop T` #1 collapse (`0.263`) | **Adversarial stress-test & negative controls** | [l-homomorph.md](kernels/l-homomorph.md) |
| **M. Cross-Domain Transfer & QAP** | Exact `40,320` M3 (`CLEAN_7/8 → ULTRA_29/STRICT_26/FULL_36`) + `--qap` | **PASS** (LB `grk→grk` `p_dom=0.00032, p_train=0.00050`; QAP `LB→grk p_maxM=0.0089–0.0205`, `0/482` Sem FP) | **Semitic (#1)** *(M3 & all `5` QAP slices)* | M3 `BA Sem +5.950`, `Akk +5.115` *(Grk `+0.42`, Anat `-0.16`, Hur `+0.98`)*; QAP `LA_HT M=+0.280/+0.329` | M3 `Akk` 4/4 nulls (`p_dom=0.016–0.043, p_train=0.033–0.048`); `BA Sem` `p_dom=0.021–0.047` (`p_train=0.107–0.238`, `drop_OIL=0.246`); QAP `p_maxM=0.129–0.141` All | **Conditional supporting evidence** *(M3 overlaps J/F″; QAP exploratory)* | [m-transfer.md](kernels/m-transfer.md) |

**[Test E](kernels/e-verbal-frames.md)** also asks whether a preceding pronoun helps predict a hidden verb ending on an unseen root. In an exploratory follow-up, weighting cues by their reliability in training improved predictions over spelling alone by 0.446 bits per ending in Hebrew and 0.319 in Arabic (plene). The Linear A score above still measures word edges.

### Exploratory Test R · [Three-sign spellings in Linear A and Ebla](kernels/r-ebla-spellings.md)

With vowels fixed, **17 of 225** Linear A spellings match the expanded Ebla collection. Preserving adjacent sign pairs gives **9.23 expected** (Holm `p = .0389` across R’s 70 comparisons). Seven matches need no consonant substitutions. The direct lead over Linear B is inconclusive (`p = .307`), and the spelling excess alone cannot distinguish borrowing from shared ancestry.

### Replicate the Top Results in Minutes (Fresh Clone, Zero External Folders)

```bash
git lfs install
git clone https://github.com/plasma-ai/kaphtor.git
cd kaphtor
uv sync --all-groups

# 1. Run the kernel tests and shipped-input checks
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=models/language-id-kernel uv run --no-sync python -m pytest -q models/language-id-kernel/tests/ tests/test_kernel_shipped_inputs.py

# 2. Reproduce the anchor comparisons (D, J, K), morphology diagnostics (I), Bologna audit (L), & transfer (M)
uv run --no-sync python models/language-id-kernel/anchors_d.py --calibrate --run-linear-a --n-perm 10000
uv run --no-sync python models/language-id-kernel/auto_anchors_j.py --hardened --cap 40 --n-perm 10000 --seed 20261125
uv run --no-sync python models/language-id-kernel/auto_anchors_j.py --hardened --bronze-age --cap 40 --n-perm 10000 --seed 20261125
uv run --no-sync python models/language-id-kernel/auto_anchors_j.py --six-family
uv run --no-sync python models/language-id-kernel/auto_anchors_j.py --direct-margin  # Normalized comparison, NumPy required
uv run --no-sync python models/language-id-kernel/morphology_i.py --n-perm 1000 --seed 20261218 --diagnostics
uv run --no-sync python models/language-id-kernel/morphology_i.py --predict --n-perm 9999 --seed 20261218 --json
uv run --no-sync python models/language-id-kernel/fractions_k.py --predict --json
uv run --no-sync python models/language-id-kernel/fractions_k.py --direct-margin --json
uv run --no-sync python models/language-id-kernel/fractions_k.py --n-perm 5000
uv run --no-sync python models/language-id-kernel/homomorph_l.py --stage all --n-perm 1000 --trials 300
uv run --no-sync python models/language-id-kernel/transfer_m.py --check models/language-id-kernel/runs/transfer-m-2026-12-21.json

# 3. Reproduce the remaining kernels (C, E, F, G, H) and A+B+D ablation manifest
uv run --no-sync python models/language-id-kernel/liturgy_c.py --calibrate --run-linear-a --n-perm 2000 --conv plene
uv run --no-sync python models/language-id-kernel/verbs_e.py --n-perm 500
uv run --no-sync python models/language-id-kernel/verbs_e.py --context  # Display saved known-language controls
uv run --no-sync python models/language-id-kernel/acrophony_f.py --calibrate --run-linear-a --n-perm 10000
uv run --no-sync python models/language-id-kernel/sensitivity_f_prime.py --mixture  # 29 ligatures and the expanded 31
uv run --no-sync python models/language-id-kernel/dialect_g.py --n-perm 10000
uv run --no-sync python models/language-id-kernel/onomastics_h.py --n-perm 1000
uv run --no-sync python models/language-id-kernel/onomastics_h.py --intra-aegean --names-only --n-perm 500 --mode omission
uv run --no-sync python models/language-id-kernel/kaphtor_kernel.py run --strict-lb-only --json
uv run --no-sync python models/language-id-kernel/kaphtor_kernel.py ablate models/language-id-kernel/runs/kober-b-2027-01-01.json

# 4. Correct the p-values for the number of tests, and drop each Test J word in turn
uv run --no-sync python models/language-id-kernel/multiple_testing.py
uv run --no-sync python models/language-id-kernel/auto_anchors_j.py --leave-one-out

# 5. Recompute the exploratory spelling comparisons from the shipped tables
python3 -I -B models/language-id-kernel/spelling_r.py --check
```

---

## Safeguards Against Circularity

- **Zero project-lexicon leakage:** No script here reads `lexicon.json`, `translations.json`, or `onomasticon.json`. Tests A–M use the project transcription and fixed word lists. Test R uses derived tables from SigLA and the project transcription, without proposed meanings or name labels.
- **Strict Linear B values only:** Only agreed Linear B syllabogram values (`render/series.json`, `render/signs-a5-proposed.json`) are used. None of the 38 proposed Linear A-only sign values enter the suite.
- **Known-language calibration gates:** Primary and high-impact tests must first identify real Mycenaean Linear B tablets (Pylos and Knossos, DAMOS-verified) as **Greek** and reject **Semitic** before scoring Linear A behind `SIGNATURE.txt`.
- **Orthogonal nulls:** Every consonant-specific claim is tested against consonant-series grid swaps, discriminative margin permutations, exact concept-label shuffling, or Monte Carlo sign-value corruption curves.

## Documentation & Ledgers

- **[results-significance-2026-11-24.md](results-significance-2026-11-24.md)**—Timestamped `2026-11-24` findings covering Tests K & L, review caveats, the `2026-11-25` Test J addendum, and the twelve-test synthesis
- **[kernel-d-sensitivity-expansion.md](kernel-d-sensitivity-expansion.md)**—Exploratory post-registration sensitivity study for hypothetical Test D′ (`sensitivity_d_prime.py`, `n = 8 → 13` clean zero-`KA-PA` ladder on `anchors_d.py`'s synsets: `~446,000 : 1` strict-LB, `~0.91M–15.7M : 1` with `HT 31 PA₃` vessels)
- **[multiple-testing.md](multiple-testing.md)**—p-values corrected for the number of tests (Benjamini-Hochberg and Benjamini-Yekutieli), and a table of the words, dictionaries and corpora the tests share (`multiple_testing.py`)
- **[kernel-f-sensitivity-expansion.md](kernel-f-sensitivity-expansion.md)**—Exploratory post-registration ligature expansion study for hypothetical Tests F′ & F″ (`sensitivity_f_prime.py`, `steelman_ligature_synsets.json`, `runs/kernel-f-sensitivity-2026-12-08.json`): tests `n = 10 → 36` clean pre-linguistic ligatures across `9` domains under both frozen `acrophony_f.py` synsets and a partition-normalized (`log Z_59`/`log Z_3481`) 5-language equal-capacity steelman model calibrated on `18` verified Greek Linear B ligatures (`Z_13 = +6.50, p = 0.00010`), without altering signed Test F
- **[luwian-steelman-sensitivity.md](luwian-steelman-sensitivity.md)**—Exploratory post-registration Luwian steelman sensitivity study (`sensitivity_luwian_steelman.py`, `runs/luwian-steelman-sensitivity-2026-11-30.json`): fortifies the Luwian/Anatolian arms across Tests H (`BONUS_SCRIBA + HDN`), J (10/10-concept open Anatolian arm from `TLHdig 0.4` + `Sturtevant 1936` + `IE-CoR` + `Molina–Uvarova`, which detects Greek's IE cousin signal on Linear B `p_concept=0.043` yet stays null on Linear A `p_concept=0.69–0.76`), E (`6/6` dev calibration, Luwian 4th on Linear A), and C (pure Luwian null on `IO Za 2`) without altering any frozen baseline
- **[ferrara-vetting-guide.md](ferrara-vetting-guide.md)**—Five-command zero-LLM adversarial vetting workbench for epigraphers and Bologna (INSCRIBE / SAPIENCE) reviewers
- **[docs/lexicon-api.md](../../docs/lexicon-api.md)**—Reference for the read-only Linear A Lexicon REST API (`api.linear-a.ai/v1`), MCP server (`mcp.linear-a.ai/mcp`), and live probabilistic language-ID endpoints (`/v1/kernel/summary`, `/v1/kernel/anchors`, `/v1/kernel/ligatures`)
- **[results-significance-2026-11-23.md](results-significance-2026-11-23.md)**—Timestamped baseline deep-dive explaining Tests A–J, rival behavior, and methodological limits
- **[kernels/_index.md](kernels/_index.md)**—Individual technical specifications for Tests A–M (`a-word-shape.md` … `m-transfer.md`)
- **[replication-guide.md](replication-guide.md)**—Master scoreboard, objectivity audit, shipped inputs, and optional override environment variables
- **[reference.md](reference.md)**—Mathematical specification, calibration tables, and signed Linear A run ledgers
- **[chronology.md](chronology.md)**—Statistical chronological breakdown of Cretan inscriptions (`corpus.json`, `sigla_db.json`, and Cretan Hieroglyphic): LM IB administrative dominance (`86.4–89.6%` of dated texts) vs. earlier `MM III–LM IA` prayers, inked cups, and libation formulas (`IO Za 2`, `SY Za`, `KN Zc 6–7`) and `LM IIIA` formula survivals (`KH Zc 106`, `PO Zc 1`)
- **[corpus-profile.md](corpus-profile.md)**—Descriptive profile of `data/linear-a/corpus.json` (`1,719` inscriptions; top 15 overall, top 10 administrative, and top 10 votive syllabic words; word-length and `81.8%` hapax distributions; top 15 syllabograms; `81.0%` `/a, i, u/` vowel core; logogram and support totals)
- **[forward-spelling.md](forward-spelling.md)**—Step-by-step walkthrough and worked examples (Latin, Greek, Hebrew, Ugaritic, Akkadian, Luwian, Hurrian) of how each language is forward-spelled into strict Linear B sign keys
- **[kernel-specs.md](kernel-specs.md)** & **[preregistration-draft.md](preregistration-draft.md)**—Design specification and signed pre-registration (`SIGNATURE.txt`)
- **[runs/](runs/_index.md)**—Timestamped SHA-256-verified JSON run ledgers (including `kaphtor-kernel-linear-a-2027-01-01.json`, `kernels-kl-2027-01-01.json` and `transfer-m-2026-12-21.json`)
- **[tests/](tests/_index.md)**—Tests for B–M, `kaphtor_kernel.py` and the multiple-testing correction
- `build_shipped_inputs.py`—Deterministic cut builder (`--check` verifies every shipped `.jsonl` bit-for-bit against upstream open corpora)
