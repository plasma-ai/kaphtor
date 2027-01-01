---
name: models/language-id-kernel
title: "Linear A Multi-Test Probabilistic Language Identification Suite"
desc: "Replicable, zero-LLM thirteen-test probabilistic framework (Tests A–M: word-shape LID, Kober trios, liturgical cohesion, pre-linguistic anchors, verbal frames, ligature acrophony, dialect coherence, roster onomastics & continuity, bound-affix morphology, zero-curation dictionary audit, Corazza–Ferrara fractions, backward-projection stress-testing, and cross-domain posterior transfer / QAP) with permutation and corruption controls."
tags: [linear-a, probabilistic-model, language-identification, preregistration]
created: 2026-11-22T00:00:00Z
updated: 2027-01-02T15:42:35Z
---

# Linear A Multi-Test Probabilistic Language Identification Suite

[[models/_index|..]]

[[models/language-id-kernel/README|README]]: Summary, scoreboard, replication commands and documentation index for the thirteen tests of what language Linear A records.

[[models/language-id-kernel/SIGNATURE.txt|SIGNATURE.txt]]: ...

[[models/language-id-kernel/accounting_k.py|accounting_k.py]]: ...

[[models/language-id-kernel/acrophony_f.py|acrophony_f.py]]: ...

[[models/language-id-kernel/anchors_d.py|anchors_d.py]]: ...

[[models/language-id-kernel/auto_anchors_j.py|auto_anchors_j.py]]: ...

[[models/language-id-kernel/build_shipped_inputs.py|build_shipped_inputs.py]]: ...

[[models/language-id-kernel/chronology|chronology]]: Dates of the Cretan inscriptions in Linear A and Cretan Hieroglyphic, counted by period, with the administrative archives set apart from the prayers, inked cups and libation formulas.

[[models/language-id-kernel/corpus-profile|corpus-profile]]: Descriptive statistics of the Linear A corpus: inscriptions, word and sign frequencies, hapax rate, vowels, supports and commodity logograms.

[[models/language-id-kernel/dialect_g.py|dialect_g.py]]: ...

[[models/language-id-kernel/ferrara-vetting-guide|ferrara-vetting-guide]]: Five-command zero-LLM adversarial workbench enabling epigraphers to test, ablate, and attempt to falsify kaphtor's thirteen-test Linear A suite in under two minutes.

[[models/language-id-kernel/forward-spelling|forward-spelling]]: Step-by-step specification and 25 worked examples across all seven candidate families (Latin, Greek, Hebrew, Ugaritic, Akkadian, Hittite, Luwian, Hurrian, Hattic, Sumerian) showing how the thirteen-test suite converts each language's orthography into strict Linear B CV sign keys.

[[models/language-id-kernel/fractions_k.py|fractions_k.py]]: ...

[[models/language-id-kernel/homomorph_l.py|homomorph_l.py]]: ...

[[models/language-id-kernel/kaphtor_kernel.py|kaphtor_kernel.py]]: ...

[[models/language-id-kernel/kernel-d-sensitivity-expansion|kernel-d-sensitivity-expansion]]: Exploratory post-registration sensitivity study quantifying how Test D's pairwise Bayes factors scale from 8 to 9–13 pre-linguistic anchors (zero KA-PA inflation) under the same synsets as Test D.

[[models/language-id-kernel/kernel-f-sensitivity-expansion|kernel-f-sensitivity-expansion]]: Two exploratory extensions of Test F to more ligatures and commodities, with a fitted background model, commodity omissions and a check of the wine words.

[[models/language-id-kernel/kernel-specs|kernel-specs]]: Design specification for the multi-kernel suite: each kernel's inputs, statistic, null and calibration gate.

[[models/language-id-kernel/kernels/_index|kernels/]]: One page for each of the thirteen tests (A–M), with its method, data, calibration, Linear A results and limits.

[[models/language-id-kernel/kober_b.py|kober_b.py]]: ...

[[models/language-id-kernel/lid.py|lid.py]]: ...

[[models/language-id-kernel/liturgy_c.py|liturgy_c.py]]: ...

[[models/language-id-kernel/luwian-steelman-sensitivity|luwian-steelman-sensitivity]]: Exploratory post-registration sensitivity study fortifying the Luwian and Anatolian rival arms across Tests H, J, E, and C using strictly shipped open-licensed corpora (BONUS_SCRIBA seals, Cammarosano HDN, TLHdig 0.4 lemmas, Sturtevant 1936, IE-CoR, and Molina–Uvarova) without altering any frozen baseline.

[[models/language-id-kernel/margin_j.py|margin_j.py]]: ...

[[models/language-id-kernel/morphology_i.py|morphology_i.py]]: ...

[[models/language-id-kernel/multiple-testing|multiple-testing]]: The p-values of the suite corrected together, and a table of the words, dictionaries and texts that the tests share.

[[models/language-id-kernel/multiple_testing.py|multiple_testing.py]]: ...

[[models/language-id-kernel/onomastics_h.py|onomastics_h.py]]: ...

[[models/language-id-kernel/pilot.py|pilot.py]]: ...

[[models/language-id-kernel/pilot_fix1.py|pilot_fix1.py]]: ...

[[models/language-id-kernel/prediction_i.py|prediction_i.py]]: ...

[[models/language-id-kernel/preregistration-draft|preregistration-draft]]: Pre-registration draft for language identification by forward spelling: hypothesis, corpora, statistic, null and decision rule.

[[models/language-id-kernel/reference|reference]]: Mathematical specification, calibration gates, signed A–D Linear A baseline, extended E–J ledgers, stress-test ablations, and methodological limits (see kernels/k-fractions.md, kernels/l-homomorph.md, and kernels/m-transfer.md for Tests K, L, & M).

[[models/language-id-kernel/render/_index|render/]]: Frozen Linear B syllabary tables and the forward-spelling and alignment helpers the tests read.

[[models/language-id-kernel/replication-guide|replication-guide]]: Master scoreboard, objectivity audit, shipped reference inputs, and fresh-clone reproduction instructions for all thirteen probabilistic language-identification tests.

[[models/language-id-kernel/results-significance-2026-11-23|results-significance-2026-11-23]]: Timestamped analytical report explaining what each of the ten probabilistic tests (A–J) establishes, why its null model matters, how rival languages behaved, and where the honest methodological limits stand.

[[models/language-id-kernel/results-significance-2026-11-24|results-significance-2026-11-24]]: Timestamped analytical report covering Test K (Corazza–Ferrara 2021 fraction verification and blind KU-RO discovery), Test L (backward-projection stress-testing and calibrated negative controls), and the twelve-test synthesis.

[[models/language-id-kernel/runs/_index|runs/]]: JSON ledgers of the Linear A runs, their known-language controls, stress tests and exploratory sensitivity studies.

[[models/language-id-kernel/sensitivity_d_prime.py|sensitivity_d_prime.py]]: ...

[[models/language-id-kernel/sensitivity_f_prime.py|sensitivity_f_prime.py]]: ...

[[models/language-id-kernel/sensitivity_luwian_steelman.py|sensitivity_luwian_steelman.py]]: ...

[[models/language-id-kernel/steelman_ligature_synsets.json|steelman_ligature_synsets.json]]: ...

[[models/language-id-kernel/stress_test_cd.py|stress_test_cd.py]]: ...

[[models/language-id-kernel/tests/_index|tests/]]: Unit and regression tests for Tests B–M, the kaphtor_kernel.py command line, the multiple-testing correction and the sensitivity studies.

[[models/language-id-kernel/transfer_m.py|transfer_m.py]]: ...

[[models/language-id-kernel/verbal_context_e.py|verbal_context_e.py]]: ...

[[models/language-id-kernel/verbal_model_e.py|verbal_model_e.py]]: ...

[[models/language-id-kernel/verbal_sources_e.py|verbal_sources_e.py]]: ...

[[models/language-id-kernel/verbs_e.py|verbs_e.py]]: ...

[[models/language-id-kernel/wine_attestation_f.py|wine_attestation_f.py]]: ...

***

## 1. How This Was Developed (Lineage)

This folder supersedes the earlier standalone computational tests previously housed in `kaphtor` (preserved in `kaphtor` git history: `meaning_shuffle`, `paradigm_b`, `protocol_c`, and `d7_structural`; `shoresh_v2` remains active alongside this suite for per-word Linear A and Cretan Hieroglyphic cognate matching—see `docs/shoresh-v2-preregistration.md`) and the LLM-reader adjudication trials (`ioza2-adjudication` Protocols A–E).

Two empirical findings drove this redesign:
1. **The open-dictionary freedom wall (`D0-INFORMATION-BUDGET.md`):** Working *backward* from a Linear A word to a 62,201-entry Semitic dictionary gives ~43 bits of reader freedom against ~1 bit of evidence, and ~90% of arbitrary consonant skeletons find a match.
2. **LLM cost & pretraining contamination (Protocols D–E):** Language-model readers are expensive, non-deterministic, and retain prior exposure to published Linear A proposals.

In response, we built a **100% deterministic, zero-LLM, forward-spelled thirteen-test suite (Tests A–M)** that anyone can run locally, calibrated first on known ancient languages (including real Linear B tablets) before touching Linear A, and paired with **consonant-series grid-permutation**, **exact concept-label shuffle**, and **backward-projection corruption** controls.

## 2. Architecture: What Each Module Calls Upon and Tests

| File | Role | Inputs Called Upon | What It Tests |
|---|---|---|---|
| `kaphtor_kernel.py` | Unified CLI (`manifest`, `calibrate`, `run`, `ablate`) | All 4 tests, `SIGNATURE.txt`, `corpus.json`, SHA-256 manifest | Runs primary channels A+B+D, supporting channel C, a descriptive Stouffer $Z$, and leave-one-channel-out ablations |
| `multiple_testing.py` | Correction for many tests | The published p-value of each test, with its ledger named in the script | Benjamini-Hochberg and Benjamini-Yekutieli q-values over eleven tests and within Test J ([multiple-testing.md](multiple-testing.md)) |
| `lid.py` (+ `pilot_fix1.py`) | **Test A**—Word-shape forward LID (`pooled_signs`, $S=3{,}700$, order 3) | OSHB (Hebrew/Aramaic), Quran (Arabic), ORACC (Akkadian/Sumerian/Urartian), TraCES (Geʿez), EUPT (Ugaritic), Ephrem (Syriac), TLHdig (Hittite/Luwian/Hurrian/Hattic), LSJ + Diodorus + DAMOS Linear B (Greek), LiLa LatInfLexi (Latin); Protocol C `c_render.py` + `c_align.py` | Corpus-wide phonotactics, vowel distribution, and CV n-gram fit across all 505 distinct legible strict-Linear-B Linear A word types |
| `kober_b.py` | **Test B**—Kober pairs and trios | Cross-document samples with 2,500 training pairs per draw | At most twelve partners per type, normalized pair probabilities and an exact comparison over 161,280 legal grids |
| `anchors_d.py` | **Test D**—Pre-linguistic semantic anchors ($B=10{,}000$ grid perms) | Bounded synsets (Semitic, Greek, Anatolian, Hurrian) + `c_render.py` + `c_align.py`; calibrated on Linear B's own 6 anchors (`TO-SO`, `O-PE-RO`, `TI-RI-PO`, `DI-PA`, `SI-TO`, `WO-NO`) | Words whose meanings are fixed by arithmetic or pictographic/container adjacency *before* any language is named (`KU-RO`, `KI-RO`, `A-KA-NU`, `SU-PU`, `PA-TA-QE`, `KA-DI`, `KU-NI-SU`, `PA-RA`) |
| `liturgy_c.py` | **Test C** *(Exploratory)*—Size-locked inflected phrase-segmentation cohesion ($K=3{,}000$) | OSHB Hebrew + ORACC Akkadian + Ugaritic, TLHdig Hittite/Luwian & Hurrian, Diodorus Greek; calibrated on 101 shipped `dev`/isolate controls (`0/71` `0.0%` FP `plene`, `0/72` `omission`) | Continuous Forward semi-Markov DP across `IO Za 2`, `CORE_RECURRING_4`, and the deduplicated 39-type 33-vessel formula family under `full12`/`common8` `p_sem_margin`, `p_max_margin`, and `L1WO` nulls (Semitic `#1` on `IO Za 2` & 33-vessel; exploratory/inconclusive under strict nulls) |
| `verbs_e.py` | **Test E**—Verb endings and grammatical context | 46 Linear A votive words against Hebrew `HV*` forms, Greek, Hittite, Hurrian and Latin. Separate controls use Hebrew and Arabic running text and Latin paradigms. | Compare word edges on Linear A. On known languages, hide the last sign and test how much person and number add to spelling. |
| `acrophony_f.py` | **Test F**—Commodity ligature acrophony ($B=10{,}000$ perms) | Bounded commodity-qualifier synsets (`OIL`, `GRAIN`, `WINE`, `TEXTILE`); calibrated on Linear B ligatures (`OLE+PA/WE/A`, `GRA+PE`, `TELA+TE/PU`) | Whether Linear A commodity adjuncts (`GRA+KU/PA/QE`, `OLE+KI/MI/DI/TA/NE/RI`, `VIN+RA`) match initial CV acrophones of Semitic qualifiers |
| `dialect_g.py` | **Test G**—Formula variant coherence (`PK Za 11`, $B=10{,}000$) | 5 variant pairs (`PK Za 11` vs. common formula; `[U-NA-RU-KA-NA-SI]` restoration); 4-rule bundle (`JA->A`, `JA->E`, `SI->TI`, `MA->MI`) | Describes five variant spellings by 4 regular CV rules written from them (`5/5`; no significance claimed, no rival language scored; not a two-region dialect split) |
| `onomastics_h.py` | **Test H**—Roster onomastics & intra-Aegean continuity (`--intra-aegean`, `--names-only`) | Linear A `WORD 1` (`n=57`), `505` strict-LB types, `linear_b_onomasticon.json`, shipped ORACC Levant PN/RN (`1,314`), Kassite-period Babylonian names, DAMOS LB, TLHdig (`BONUS_SCRIBA` external opt-in) | Zero-renderer KN-vs-PY continuity (`16/824` vs `1/640` PNs `p=0.000768`; `5/114` vs `0/231` places `p=0.003711`) plus `V3` names-only calibration on disjoint Pylos Greek PNs (`p=0.0020` both grids) and Linear A `WORD 1` (`levant_semitic_pn` `#1`, `p_12=0.018–0.090`, `p_c8=0.83–0.90`) |
| `morphology_i.py` | **Test I**—Bound morphology and prediction | 505 strict types, 73 predictions and the original 710-type comparison | `--predict` checks catalogue sites and holds out related forms and objects. Same-site p = .013, Holm .065. Edge evidence lowers log score. The language-family margin is inconclusive (p = .921). |
| `auto_anchors_j.py` | **Test J**—Automated dictionary comparison | Shipped Semitic, Greek, Anatolian, Hurrian and Sumerian dictionaries. Egyptian consonant-only results stay separate. | `--direct-margin` normalizes predictions and reselects both sides on every draw. `--six-family` gives the individual dictionary tests. |
| `fractions_k.py` | **Test K**—Fractions and accounting | Unicode entries and editorial marks from `corpus.json`. Separate J dictionary inputs for K2. | `--predict` hides quantities and holds out objects. `--direct-margin` tests calibration before scoring the pair. |
| `homomorph_l.py` | **Test L**—Backward-projection stress-testing & negative controls | `anchors_d.py`, `auto_anchors_j.py`, `morphology_i.py`, `kaphtor_kernel.py` | L1 homomorph-core & contested-series drops (`drop Q+Z M=+44.11 p=0.0020`, `drop T` collapses `p=0.263`), L2 L1SO jackknife (`8/8` D, `7/7` J on `p_perm`, J `p_concept` `3/7`), L3 Steele–Meißner corruption curve (`100%` Semitic rank-1 at `ε=0.2`), L4 calibrated nulls (A/B `p_perm>0.05`, CH→LA acrophony `3/20`, live LB single-sign open-dict ligature saturation `p=0.395`) |
| `transfer_m.py` | **Test M**—Cross-domain posterior transfer (M3) & dictionary-free QAP (`--qap`) | `auto_anchors_j.py` uncapped synsets, `steelman_ligature_synsets.json`, shipped 7-family running-text corpora | Conditional supporting evidence transferring Test J's exact `40,320` posterior onto Test F″ ligatures with left/right grids, conditional domain shuffles, exact training-concept refits, and LODO audit, paired with a zero-anchor `perm_then_res` QAP exploratory diagnostic (`runs/transfer-m-2026-12-21.json`) |
| `sensitivity_d_prime.py` | Exploratory Test D′ sensitivity runner | `anchors_d.py` (its `SYNSETS`, pinned by SHA-256) | Reproduces `runs/kernel-d-sensitivity-2026-11-27.json` (`n=8->13` zero-`KA-PA` ladder, `~237,000–15.7M:1`, plus strict-LB `no-loans`/`drop-K` and quarantined `KA-PA` row) |
| `sensitivity_f_prime.py` | Exploratory Tests F′ & F″ ligature runner | Frozen `acrophony_f.py` + `steelman_ligature_synsets.json` (`380` verified entries) + `SIGNATURE.txt` | Reproduces `runs/kernel-f-sensitivity-2026-12-08.json` (`n=10->36` ligature ladder, `18`-item LB Greek calibration, exact `Z_59`/`Z_3481` normalization, `13`-series + `59`-sign + domain-shuffle + Uniform-59 nulls, LODO, `beta`, and Protocol C controls) without altering signed Test F |
| `sensitivity_luwian_steelman.py` | Exploratory Luwian steelman sensitivity runner | Shipped `BONUS_SCRIBA`, `HDN`, `TLHdig 0.4` lemmas, `Sturtevant 1936`, `IE-CoR`, `Molina–Uvarova`, and isolated `Luw` `tlhdig_docs.jsonl` | Reproduces `runs/luwian-steelman-sensitivity-2026-11-30.json` fortifying Luwian/Anatolian across Tests H, J, E, and C without altering any frozen baseline |
| `wine_attestation_f.py` | Test F wine audit | `runs/acrophony-f-mixture.json` and the wine word lists | Whether the Semitic lead on ligatures holds as generic words leave the wine lists |
| `margin_j.py` | Test J direct comparison | Test J's dictionaries | Exact margins between the best Semitic dictionary and its strongest rival on shared words |
| `accounting_k.py` | Test K prediction | Intact tablet entries of `corpus.json` | Predicts each quantity from the entries before it, with the tablet held out |
| `prediction_i.py` | Test I prediction | Linear A word types of the strict sample | Which one-sign deletion leaves an attested spelling |
| `verbal_context_e.py` (+ `verbal_model_e.py`, `verbal_sources_e.py`) | Test E controls | Hebrew, Arabic and Latin texts and paradigms | How far a preceding pronoun helps to predict a hidden verb ending, on known languages only |
| `stress_test_cd.py` | Ablation & sensitivity runner | `anchors_d.py`, `liturgy_c.py`, `formula_family.json` | 11-way Test D leave-one-anchor-out + trade-loanword drop (110,000 perms) and Test C full-formula-family test |
| `build_shipped_inputs.py` | Reproducible corpus cut builder | Upstream open corpora (`--check` verifies bit-for-bit) | Cuts all 12 shipped Git LFS reference inputs under `data/share-alike/` |
| `kernels/` | Per-test reference specs (`a-word-shape.md` … `m-transfer.md`) | All 13 tests & `runs/*.json` ledgers | Dedicated technical page per test covering method, corpora called, calibration gate, results, and limits |
| `ferrara-vetting-guide.md` | Bologna adversarial vetting protocol | Tests I, J, K, L | Five-command "Try to Break It" falsification workbench for INSCRIBE / SAPIENCE reviewers |
| `README.md` | GitHub landing guide | All 13 tests & docs | Executive summary, full 13-test scoreboard, fresh-clone replication commands, and links to all docs |
| `results-significance-2026-11-24.md` | Timestamped `2026-11-24` findings | Tests K & L & `runs/kernels-kl-2026-11-24.json` | Significance analysis of Tests K & L, review caveats, and twelve-test synthesis |
| `results-significance-2026-11-23.md` | Timestamped baseline report | Tests A–J & `runs/*.json` ledgers | Test-by-test statistical and linguistic interpretation, rival behavior, null analysis, and methodological limits |
| `reference.md` | Full technical reference | All calibration and signed Linear A run records | Equations, calibration gates, complete results ledger, permutation diagnostics, and scope/limits |
| `SIGNATURE.txt` | Freeze & authorization record | SHA-256 manifest of all 10 core files | Gates execution on Linear A (`kaphtor_kernel.py run` refuses without it) |

## 3. Quick Reproduction (Fresh Clone, Zero External Folders)

```bash
# 1. Run the kernel tests and shipped-input checks
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=models/language-id-kernel uv run --no-sync python -m pytest -q models/language-id-kernel/tests/ tests/test_kernel_shipped_inputs.py

# 2. Verify SHA-256 manifest, Linear B anchor calibration gate, and leave-one-channel-out ablation
uv run --no-sync python models/language-id-kernel/kaphtor_kernel.py manifest
uv run --no-sync python models/language-id-kernel/kaphtor_kernel.py calibrate --n-perm 10000
uv run --no-sync python models/language-id-kernel/kaphtor_kernel.py ablate models/language-id-kernel/runs/kaphtor-kernel-linear-a-2027-01-01.json

# 3. Run standalone Kernels C–M from shipped inputs
uv run --no-sync python models/language-id-kernel/liturgy_c.py --calibrate --run-linear-a --n-perm 2000 --conv plene
uv run --no-sync python models/language-id-kernel/anchors_d.py --calibrate --run-linear-a --n-perm 10000
uv run --no-sync python models/language-id-kernel/verbs_e.py --n-perm 500
uv run --no-sync python models/language-id-kernel/verbs_e.py --context  # Display saved known-language controls
uv run --no-sync python models/language-id-kernel/acrophony_f.py --calibrate --run-linear-a --n-perm 10000
uv run --no-sync python models/language-id-kernel/dialect_g.py --n-perm 10000
uv run --no-sync python models/language-id-kernel/onomastics_h.py --n-perm 1000
uv run --no-sync python models/language-id-kernel/onomastics_h.py --intra-aegean --names-only --n-perm 500 --mode omission
uv run --no-sync python models/language-id-kernel/morphology_i.py --n-perm 1000 --seed 20261218 --diagnostics
uv run --no-sync python models/language-id-kernel/morphology_i.py --predict --n-perm 9999 --seed 20261218 --json
uv run --no-sync python models/language-id-kernel/auto_anchors_j.py --hardened --cap 40 --n-perm 10000 --seed 20261125
uv run --no-sync python models/language-id-kernel/auto_anchors_j.py --hardened --bronze-age --cap 40 --n-perm 10000 --seed 20261125
uv run --no-sync python models/language-id-kernel/auto_anchors_j.py --six-family
uv run --no-sync python models/language-id-kernel/auto_anchors_j.py --direct-margin  # Normalized comparison, NumPy required
uv run --no-sync python models/language-id-kernel/fractions_k.py --predict --json
uv run --no-sync python models/language-id-kernel/fractions_k.py --direct-margin --json
uv run --no-sync python models/language-id-kernel/fractions_k.py --n-perm 5000
uv run --no-sync python models/language-id-kernel/homomorph_l.py --stage all --n-perm 1000 --trials 300
uv run --no-sync python models/language-id-kernel/transfer_m.py --check models/language-id-kernel/runs/transfer-m-2026-12-21.json
```

See `README.md`, `kernels/_index.md`, `replication-guide.md` and `reference.md` for per-test specs, full calibration tables, signed results, and honest methodological boundaries.
