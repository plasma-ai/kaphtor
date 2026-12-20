---
name: models/language-id-kernel
title: "Linear A Multi-Test Probabilistic Language Identification Suite"
desc: "Replicable, zero-LLM thirteen-test probabilistic framework (Tests A–M: word-shape LID, Kober trios, liturgical cohesion, pre-linguistic anchors, verbal frames, ligature acrophony, dialect coherence, roster onomastics & continuity, bound-affix morphology, zero-curation dictionary audit, Corazza–Ferrara fractions, backward-projection stress-testing, and cross-domain posterior transfer / QAP) with permutation and corruption controls."
tags: [linear-a, probabilistic-model, language-identification, preregistration]
created: 2026-11-22T00:00:00Z
updated: 2026-12-23T04:19:26Z
---

# Linear A Multi-Test Probabilistic Language Identification Suite

[[models/_index|..]]

[[models/language-id-kernel/README|README]]: Executive summary, full thirteen-test scoreboard, fresh-clone replication guide, Bologna adversarial vetting protocol, and index to all per-test specifications.

[[models/language-id-kernel/SIGNATURE.txt|SIGNATURE.txt]]: ...

[[models/language-id-kernel/acrophony_f.py|acrophony_f.py]]: ...

[[models/language-id-kernel/anchors_d.py|anchors_d.py]]: ...

[[models/language-id-kernel/auto_anchors_j.py|auto_anchors_j.py]]: ...

[[models/language-id-kernel/build_shipped_inputs.py|build_shipped_inputs.py]]: ...

[[models/language-id-kernel/chronology|chronology]]: Statistical audit of Cretan inscription dates across corpus.json, sigla_db.json, and cretan_hieroglyphic_inscriptions.json, separating administrative LM IB archives (87.6–90.2% of dated texts) from earlier MM III–LM IA prayers, inked cups, and libation formulas (including IO Za 2) and Protopalatial MM II Cretan Hieroglyphic (77.1%).

[[models/language-id-kernel/corpus-profile|corpus-profile]]: Programmatically verified descriptive statistics of data/linear-a/corpus.json (1,719 inscriptions; 1,029 undamaged multi-sign syllabic tokens across 715 types; 81.8% hapax rate; top 15 overall, top 10 administrative, and top 10 votive words; 81.0% /a, i, u/ vowel core; support and commodity-logogram counts).

[[models/language-id-kernel/dialect_g.py|dialect_g.py]]: ...

[[models/language-id-kernel/ferrara-vetting-guide|ferrara-vetting-guide]]: Five-command zero-LLM adversarial workbench enabling epigraphers to test, ablate, and attempt to falsify kaphtor's thirteen-test Linear A suite in under two minutes.

[[models/language-id-kernel/forward-spelling|forward-spelling]]: Step-by-step specification and 25 worked examples across all seven candidate families (Latin, Greek, Hebrew, Ugaritic, Akkadian, Hittite, Luwian, Hurrian, Hattic, Sumerian) showing how the thirteen-test suite converts each language's orthography into strict Linear B CV sign keys.

[[models/language-id-kernel/fractions_k.py|fractions_k.py]]: ...

[[models/language-id-kernel/homomorph_l.py|homomorph_l.py]]: ...

[[models/language-id-kernel/kaphtor_kernel.py|kaphtor_kernel.py]]: ...

[[models/language-id-kernel/kernel-d-sensitivity-expansion|kernel-d-sensitivity-expansion]]: Exploratory post-registration sensitivity study quantifying how Test D's pairwise Bayes factors scale from 8 to 9–13 pre-linguistic anchors (zero KA-PA inflation) under anchors_d.py's 100% frozen synsets, without altering signed Test D.

[[models/language-id-kernel/kernel-f-sensitivity-expansion|kernel-f-sensitivity-expansion]]: Exploratory post-registration sensitivity and multi-domain ligature study (n = 10 → 36 clean pre-linguistic ligatures across 9 domains, 380 primary-verified equal-capacity synset entries, exact Z_59/Z_3481 normalization, 13-series + 59-sign + domain-shuffle nulls, and 18-item Linear B Greek calibration) without altering signed acrophony_f.py.

[[models/language-id-kernel/kernel-specs|kernel-specs]]: Design specification for the multi-kernel suite: each kernel's inputs, statistic, null and calibration gate.

[[models/language-id-kernel/kernels/_index|kernels/]]: Per-test technical specifications covering method, corpora called, calibration gates, verified Linear A ledgers, and honest limits for all thirteen probabilistic tests (A–M).

[[models/language-id-kernel/kober_b.py|kober_b.py]]: ...

[[models/language-id-kernel/lid.py|lid.py]]: ...

[[models/language-id-kernel/liturgy_c.py|liturgy_c.py]]: ...

[[models/language-id-kernel/luwian-steelman-sensitivity|luwian-steelman-sensitivity]]: Exploratory post-registration sensitivity study fortifying the Luwian and Anatolian rival arms across Tests H, J, E, and C using strictly shipped open-licensed corpora (BONUS_SCRIBA seals, Cammarosano HDN, TLHdig 0.4 lemmas, Sturtevant 1936, IE-CoR, and Molina–Uvarova) without altering any frozen baseline.

[[models/language-id-kernel/morphology_i.py|morphology_i.py]]: ...

[[models/language-id-kernel/onomastics_h.py|onomastics_h.py]]: ...

[[models/language-id-kernel/pilot.py|pilot.py]]: ...

[[models/language-id-kernel/pilot_fix1.py|pilot_fix1.py]]: ...

[[models/language-id-kernel/preregistration-draft|preregistration-draft]]: Pre-registration draft for language identification by forward spelling: hypothesis, corpora, statistic, null and decision rule.

[[models/language-id-kernel/reference|reference]]: Mathematical specification, calibration gates, signed A–D Linear A baseline, extended E–J ledgers, stress-test ablations, and methodological limits (see kernels/k-fractions.md, kernels/l-homomorph.md, and kernels/m-transfer.md for Tests K, L, & M).

[[models/language-id-kernel/render/_index|render/]]: Frozen Linear B syllabary tables and the forward-spelling and alignment helpers the tests read.

[[models/language-id-kernel/replication-guide|replication-guide]]: Master scoreboard, objectivity audit, shipped reference inputs, and fresh-clone reproduction instructions for all thirteen probabilistic language-identification tests.

[[models/language-id-kernel/results-significance-2026-11-23|results-significance-2026-11-23]]: Timestamped analytical report explaining what each of the ten probabilistic tests (A–J) establishes, why its null model matters, how rival languages behaved, and where the honest methodological limits stand.

[[models/language-id-kernel/results-significance-2026-11-24|results-significance-2026-11-24]]: Timestamped analytical report covering Test K (Corazza–Ferrara 2021 fraction verification and blind KU-RO discovery), Test L (backward-projection stress-testing and calibrated negative controls), and the twelve-test synthesis.

[[models/language-id-kernel/runs/_index|runs/]]: Timestamped JSON ledgers of the signed Linear A multi-test run, Test C and D stress-test ablations, Tests I, J, K, L, and M runs, and exploratory sensitivity expansions (Test D′, Tests F′/F″, and Luwian steelman).

[[models/language-id-kernel/sensitivity_d_prime.py|sensitivity_d_prime.py]]: ...

[[models/language-id-kernel/sensitivity_f_prime.py|sensitivity_f_prime.py]]: ...

[[models/language-id-kernel/sensitivity_luwian_steelman.py|sensitivity_luwian_steelman.py]]: ...

[[models/language-id-kernel/steelman_ligature_synsets.json|steelman_ligature_synsets.json]]: ...

[[models/language-id-kernel/stress_test_cd.py|stress_test_cd.py]]: ...

[[models/language-id-kernel/tests/_index|tests/]]: Unit tests (69 total across 15 files) for Tests B–M, the unified kaphtor_kernel.py CLI, and exploratory Test D′, Tests F′/F″, and Luwian steelman sensitivity runners.

[[models/language-id-kernel/transfer_m.py|transfer_m.py]]: ...

[[models/language-id-kernel/verbs_e.py|verbs_e.py]]: ...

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
| `kaphtor_kernel.py` | Unified CLI (`manifest`, `calibrate`, `run`, `ablate`) | All 4 tests, `SIGNATURE.txt`, `corpus.json`, SHA-256 manifest | Runs primary channels A+B+D, supporting channel C, Stouffer meta-$Z$, and leave-one-channel-out ablations |
| `lid.py` (+ `pilot_fix1.py`) | **Test A**—Word-shape forward LID (`pooled_signs`, $S=3{,}700$, order 3) | OSHB (Hebrew/Aramaic), Quran (Arabic), ORACC (Akkadian/Sumerian/Urartian), TraCES (Geʿez), EUPT (Ugaritic), Ephrem (Syriac), TLHdig (Hittite/Luwian/Hurrian/Hattic), LSJ + Diodorus + DAMOS Linear B (Greek), LiLa LatInfLexi (Latin); Protocol C `c_render.py` + `c_align.py` | Corpus-wide phonotactics, vowel distribution, and CV n-gram fit across all 505 distinct legible strict-Linear-B Linear A word types |
| `kober_b.py` | **Test B**—Unsupervised Kober-trio / paradigm-delta model ($N_{\text{tr}}=2{,}900$) | Same forward-spelled training corpora + Protocol C `c_align.py` | Automatically extracted stem-sharing pairs/trios and prefix/suffix/stem-vowel transition distributions (Kober's "list of 3's") without hand-picking |
| `anchors_d.py` | **Test D**—Pre-linguistic semantic anchors ($B=10{,}000$ grid perms) | Bounded synsets (Semitic, Greek, Anatolian, Hurrian) + `c_render.py` + `c_align.py`; calibrated on Linear B's own 6 anchors (`TO-SO`, `O-PE-RO`, `TI-RI-PO`, `DI-PA`, `SI-TO`, `WO-NO`) | Words whose meanings are fixed by arithmetic or pictographic/container adjacency *before* any language is named (`KU-RO`, `KI-RO`, `A-KA-NU`, `SU-PU`, `PA-TA-QE`, `KA-DI`, `KU-NI-SU`, `PA-RA`) |
| `liturgy_c.py` | **Test C** *(Exploratory)*—Size-locked inflected phrase-segmentation cohesion ($K=3{,}000$) | OSHB Hebrew + ORACC Akkadian + Ugaritic, TLHdig Hittite/Luwian & Hurrian, Diodorus Greek; calibrated on 101 shipped `dev`/isolate controls (`0/71` `0.0%` FP `plene`, `0/72` `omission`) | Continuous Forward semi-Markov DP across `IO Za 2`, `CORE_RECURRING_4`, and the deduplicated 39-type 33-vessel formula family under `full12`/`common8` `p_sem_margin`, `p_max_margin`, and `L1WO` nulls (Semitic `#1` on `IO Za 2` & 33-vessel; exploratory/inconclusive under strict nulls) |
| `verbs_e.py` | **Test E**—Verbal edge-frame forward model (`>=4`-sign words) | OSHB `HV*` finite verbs vs. Diodorus Greek, TLHdig Hittite/Hurrian, LatInfLexi Latin; Linear A votive `>=4`-sign words (`Za/Zb/Zc/Zf/Zg`) | Whether non-administrative Linear A long words match Semitic prefix+suffix verbal frames better than suffixing Aegean/Anatolian rivals |
| `acrophony_f.py` | **Test F**—Commodity ligature acrophony ($B=10{,}000$ perms) | Bounded commodity-qualifier synsets (`OIL`, `GRAIN`, `WINE`, `TEXTILE`); calibrated on Linear B ligatures (`OLE+PA/WE/A`, `GRA+PE`, `TELA+TE/PU`) | Whether Linear A commodity adjuncts (`GRA+KU/PA/QE`, `OLE+KI/MI/DI/TA/NE/RI`, `VIN+RA`) match initial CV acrophones of Semitic qualifiers |
| `dialect_g.py` | **Test G**—Formula variant coherence (`PK Za 11`, $B=10{,}000$) | 5 variant pairs (`PK Za 11` vs. common formula; `[U-NA-RU-KA-NA-SI]` restoration); 4-rule bundle (`JA->A`, `JA->E`, `SI->TI`, `MA->MI`) | Whether five variant spellings compress into 4 regular CV rules vs. random 4-rule bundles (`5/5`, `p=0.00010`; no rival language scored; not a two-region dialect split) |
| `onomastics_h.py` | **Test H**—Roster onomastics & intra-Aegean continuity (`--intra-aegean`, `--names-only`) | Linear A `WORD 1` (`n=57`), `505` strict-LB types, `linear_b_onomasticon.json`, shipped ORACC Levant PN/RN (`1,314`), Kassite-period Babylonian names, DAMOS LB, TLHdig (`BONUS_SCRIBA` external opt-in) | Zero-renderer KN-vs-PY continuity (`16/830` vs `1/656` PNs `p=0.000685`; `5/114` vs `0/238` places `p=0.003354`) plus `V3` names-only calibration on disjoint Pylos Greek PNs (`p=0.0020` both grids) and Linear A `WORD 1` (`levant_semitic_pn` `#1`, `p_12=0.042–0.096`, `p_c8=0.80–0.90`) |
| `morphology_i.py` | **Test I** *(Exploratory)*—Five-family Bronze Age bound-affix morphology (`V3`, `c8_v3`/`c12_v3`, `--diagnostics`) | `505` strict-LB (`101` rel; `91`/`107` obs) & `710` opaque-stem Linear A types (`Admin`/`Votive`) vs. shipped Bronze Age Semitic, Anatolian, Hurrian, Hattic, and Greek corpora | Stable-hash proportional-Dirichlet (`lam=0.05`) `V3` (`e→i, o→u`) bound-affix screen with clean `c8_v3` masking and joint `S_C × S_3` Z-standardization: `PASS:greek` on Linear B & `PASS:semitic_ba` on BA Semitic dev in both `c8_v3`/`c12_v3`, `0/20` Semitic exact-length Markov FP, real Linear A site/tablet locality (`p=0.0010 / 0.027`), and `INCONCLUSIVE` on Linear A (`p_m=0.131–0.999`, `409/505 = 81.0%` hapax, `10%–25%` dual-gate power @ `n=505`, `semitic_ba` `97.3%` Akkadian) |
| `auto_anchors_j.py` | **Test J**—Zero-curation automated dictionary audit (`--hardened` + `--bronze-age` + `--six-family` exact `40,320` + pooled tiers) | Shipped open JSONL/JSON lexica (`akkadian`/`hebrew`, `lsj_glosses.jsonl` `101,410`, CC0 `sumerian_epsd2_lexicon.jsonl` `3,589`, `oracc-ba-semitic` `3,984`, `oracc-hurro-urartian`, `sturtevant`/`tlhdig`/`iecor`/`anatolian_emotions`, `wiktionary_egyptian`); fixed English (+ German for TLHdig) concept regexes | Audits pre-linguistic anchors with zero hand-picked synsets under dual phonetic + semantic nulls: in the `2026-12-17` hardened unpooled audit (`--hardened`), single-language ORACC Akkadian is the sole dual-null pass across `LA_VESSEL_CLEAN_8` (`29.6:1`, `0.00960/0.01190`), `LA_VESSEL_CLEAN_7` (`27.0:1`, `0.00300/0.01429`), and `LA_VESSEL_CLEAN_10` (`+PA₃`: `28.6:1`, `0.00230/0.00380`) while Linear B calibrates as Greek (`LB_VESSEL_EXT9`: `318.9:1`); `--bronze-age` raises the Semitic LL lead on all 5 tiers (`47.3:1`/`56.7:1`/`76.8:1`, `p_c8=0.0002–0.0016`, dual-null on `LA_DEDUP_9/12`, `p_concept=0.100–0.134` on merged `VESSEL`), and `--six-family` runs exact `40,320` `COMMON8` + exact multiset concept shuffles side-by-side at `cap=40` and uncapped across all 6 open families (Greek uniquely passes Linear B at `0.000025/0.000011`; all 5 non-Semitic rivals fail Linear A at `p_slot=0.352–0.986`) |
| `fractions_k.py` | **Test K**—Corazza–Ferrara (2021) fractions & blind accounting discovery ($B=5{,}000$) | Raw Aegean Unicode numerals & `A700` fraction glyphs in `data/linear-a/corpus.json`; Test J shipped open lexica | Language-free Stage K0–K1 emits 5-item 3D/RTI conflict ledger (`HT 123+124a`, `KH 7a`/`HT 89`, `MA 10b`, `A709/L`) and blindly surfaces `KU-RO` #1 (`9` exact integer sums); Stage K2 calibrates Linear B `TO-SO`/`O-PE-RO` as Greek (`p=0.01440`) and ranks Linear A `KU-RO`/`PO-TO-KU-RO`/`KI-RO` Semitic #1 (`Z=+3.22, p=0.00500, ΔLL=+0.691`) |
| `homomorph_l.py` | **Test L**—Backward-projection stress-testing & honest negative controls | `anchors_d.py`, `auto_anchors_j.py`, `morphology_i.py`, `kaphtor_kernel.py` | L1 homomorph-core & contested-series drops (`drop Q+Z M=+44.33 p=0.0020`, `drop T` collapses `p=0.265`), L2 L1SO jackknife (`8/8` D, `7/7` J on `p_perm`, J `p_concept` `2/7`), L3 Steele–Meißner corruption curve (`99.67%` Semitic rank-1 at `ε=0.2`), L4 calibrated nulls (A/B `Z_perm<0`, CH→LA acrophony `3/20`, live LB single-sign open-dict ligature saturation `p=0.395`) |
| `transfer_m.py` | **Test M**—Cross-domain posterior transfer (M3) & dictionary-free QAP (`--qap`) | `auto_anchors_j.py` uncapped synsets, `steelman_ligature_synsets.json`, shipped 7-family running-text corpora | Conditional supporting evidence transferring Test J's exact `40,320` posterior onto Test F″ ligatures with left/right grids, conditional domain shuffles, exact training-concept refits, and LODO audit, paired with a zero-anchor `perm_then_res` QAP exploratory diagnostic (`runs/transfer-m-2026-12-21.json`) |
| `sensitivity_d_prime.py` | Exploratory Test D′ sensitivity runner | Frozen `anchors_d.py` (`SYNSETS` unchanged) + `SIGNATURE.txt` | Reproduces `runs/kernel-d-sensitivity-2026-11-27.json` (`n=8->13` zero-`KA-PA` ladder, `~1.58M–7.97M:1`, plus strict-LB `no-loans`/`drop-K` and quarantined `KA-PA` row) without altering signed Test D |
| `sensitivity_f_prime.py` | Exploratory Tests F′ & F″ ligature runner | Frozen `acrophony_f.py` + `steelman_ligature_synsets.json` (`380` verified entries) + `SIGNATURE.txt` | Reproduces `runs/kernel-f-sensitivity-2026-12-08.json` (`n=10->36` ligature ladder, `18`-item LB Greek calibration, exact `Z_59`/`Z_3481` normalization, `13`-series + `59`-sign + domain-shuffle + Uniform-59 nulls, LODO, `beta`, and Protocol C controls) without altering signed Test F |
| `sensitivity_luwian_steelman.py` | Exploratory Luwian steelman sensitivity runner | Shipped `BONUS_SCRIBA`, `HDN`, `TLHdig 0.4` lemmas, `Sturtevant 1936`, `IE-CoR`, `Molina–Uvarova`, and isolated `Luw` `tlhdig_docs.jsonl` | Reproduces `runs/luwian-steelman-sensitivity-2026-11-30.json` fortifying Luwian/Anatolian across Tests H, J, E, and C without altering any frozen baseline |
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
# 1. Run all kernel unit tests (69) + shipped-input count guards (8) = 77 total
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=models/language-id-kernel uv run --no-sync python -m pytest -q models/language-id-kernel/tests/ tests/test_kernel_shipped_inputs.py

# 2. Verify SHA-256 manifest, Linear B anchor calibration gate, and leave-one-channel-out ablation
uv run --no-sync python models/language-id-kernel/kaphtor_kernel.py manifest
uv run --no-sync python models/language-id-kernel/kaphtor_kernel.py calibrate --n-perm 10000
uv run --no-sync python models/language-id-kernel/kaphtor_kernel.py ablate models/language-id-kernel/runs/kaphtor-kernel-linear-a-20261122T222434Z.json

# 3. Run standalone Kernels C–M from shipped inputs
uv run --no-sync python models/language-id-kernel/liturgy_c.py --calibrate --run-linear-a --n-perm 2000 --conv plene
uv run --no-sync python models/language-id-kernel/anchors_d.py --calibrate --run-linear-a --n-perm 10000
uv run --no-sync python models/language-id-kernel/verbs_e.py --n-perm 500
uv run --no-sync python models/language-id-kernel/acrophony_f.py --calibrate --run-linear-a --n-perm 10000
uv run --no-sync python models/language-id-kernel/dialect_g.py --n-perm 10000
uv run --no-sync python models/language-id-kernel/onomastics_h.py --n-perm 1000
uv run --no-sync python models/language-id-kernel/onomastics_h.py --intra-aegean --names-only --n-perm 500 --mode omission
uv run --no-sync python models/language-id-kernel/morphology_i.py --n-perm 1000 --seed 20261218 --diagnostics
uv run --no-sync python models/language-id-kernel/auto_anchors_j.py --hardened --cap 40 --n-perm 10000 --seed 20261125
uv run --no-sync python models/language-id-kernel/auto_anchors_j.py --hardened --bronze-age --cap 40 --n-perm 10000 --seed 20261125
uv run --no-sync python models/language-id-kernel/auto_anchors_j.py --six-family
uv run --no-sync python models/language-id-kernel/fractions_k.py --n-perm 5000
uv run --no-sync python models/language-id-kernel/homomorph_l.py --stage all --n-perm 1000 --trials 300
uv run --no-sync python models/language-id-kernel/transfer_m.py --check models/language-id-kernel/runs/transfer-m-2026-12-21.json
```

See `README.md`, `kernels/_index.md`, `replication-guide.md` and `reference.md` for per-test specs, full calibration tables, signed results, and honest methodological boundaries.
