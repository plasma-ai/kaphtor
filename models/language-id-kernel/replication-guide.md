---
name: models/language-id-kernel/replication-guide
title: "Replication guide · Tests A–M and exploratory Test R"
desc: "Calibration, shipped inputs and reproduction commands for Tests A–M and the exploratory Test R spelling comparison."
tags: [linear-a, probabilistic-model, replication, preregistration]
created: 2026-11-23T00:00:00Z
updated: 2027-01-02T16:05:04Z
---

# Replication guide · Tests A–M and exploratory Test R

[[models/language-id-kernel/_index|..]]

This guide covers the thirteen Linear A comparisons, their calibration criteria and the commands to reproduce them from a fresh clone. It distinguishes the shipped inputs from the additional sources needed to refit Test E’s grammatical controls.

---

## 1. Anti-Circularity & Objectivity Guarantees

1. **Zero project-lexicon leakage:** No script in `models/language-id-kernel/` reads `lexicon.json`, `translations.json`, or `onomasticon.json`. Linear A inputs include fixed word lists such as J’s `CLEAN_8` and targets read from `data/linear-a/corpus.json` (GORILA/SigLA transliterations) using only agreed Linear B sign values (`render/series.json`, `render/signs-a5-proposed.json`; any sensitivity tier folding GORILA doublet `AB 56 / PA₃` is explicitly flagged).
2. **Zero LLMs & 100% deterministic:** The Python runners use exact enumeration or fixed PRNG seeds (`seed = 20261122` / `20261123` / `20261124` / `20261125` / `20261218` / `20261221`). Rerunning the current commands reproduces the active JSON ledgers in `runs/` deterministically (note: `auto_anchors_j.py` subsequently removed `finished|complete|end` antonyms from `DEFICIT`, slightly improving legacy pooled `LA_DEDUP_9` `p_concept` from `0.01310` to `0.01050` relative to the archived `2026-11-25` ledger).
3. **Mandatory known-language calibration gates:** Every primary or high-impact test is first calibrated on known ancient languages (including real Linear B tablets, where **Greek** must win and **Semitic** must be rejected) before scoring Linear A.
4. **Limits of the rankings.** Tests A and B rank Semitic first. Their consonant-grid p-values are `0.0995` and `0.2697`. Neither establishes a language identification. Test G is descriptive.
5. **Correction for many tests:** [multiple-testing.md](multiple-testing.md) gives each test's p-value corrected for the eleven that are counted, and a table of the words, dictionaries and corpora the tests share.

---

## 2. Thirteen-Test Master Scoreboard (Strict Linear B Values Only)

| Test | Script | Runs on Fresh Clone? | Calibration Gate | Null Model(s) | Linear A Result | Honest Scope / Caveat |
|---|---|---|---|---|---|---|
| **A. Word-Shape LID** | `lid.py` + `pilot_fix1.py` | **YES** | Linear B → Greek (1.0/1.0) | Consonant-grid swaps | Semitic #1 (`M = +0.922` bits/sign, `Z_perm = +1.24`, `p = 0.0995`) | Vowel-core `/a, i, u/` typology |
| **[B. Kober Trios](kernels/b-kober-trios.md)** | `kober_b.py` | **YES** | Greek first on 2,116 Linear B development pairs | All 161,280 legal grids | Semitic first (`+2.5344` bits per pair over Anatolian, `Z = +0.707`, `p = 0.2697`) | Inconclusive |
| **C. Liturgical Cohesion** | `liturgy_c.py` | **YES** | **PASS** (101 shipped controls: `0/71` `0.0%` FP `plene`, `0/72` `omission`; Akk `53%–67%`, Heb `73%–80%`) | Size-locked `K=3,000` inflected DP + `full12`/`common8` `p_max_margin` & `L1WO` | Semitic `#1` on `IO Za 2` (`+1.91b`, `p_max=0.686`) and deduplicated 39-type 33-vessel slices (`EXCL_32`: `ba_only` `p_max=0.075`, `L1WO=0.163`, `C8=0.197`) | Exploratory / inconclusive on unanchored libation formulas |
| **D. Pre-Linguistic Anchors** | `anchors_d.py` | **YES** | **PASS** (Linear B → Greek `Z = +8.00, p = 0.00010`; Semitic `p = 0.100`) | 10,000 consonant-grid swaps + 11-way ablations | **Semitic wins** (`ΔLL = +12.37`, **~237,000:1 BF**, `Z = +7.46`, `p = 0.00010`; `NO_LOANS_5` ~2,720:1; `ARITH_2` 16.5:1, `p = 0.00640`) | Curated equal-size synsets (checked retrospectively in Test J) |
| **[E. Verb endings and grammatical context](kernels/e-verbal-frames.md)** | `verbs_e.py` | Edge model and saved controls | 5/5 for edges. Direct context check failed. | Consonant-grid swaps for edges | Hebrew verb forms #1 (`M = +1.056`, `Z = +0.85`, `p = 0.208`) | Inconclusive on 46 votive words. Weighted follow-up on known languages only. |
| **F. Ligature Acrophony** | `acrophony_f.py` | **YES** | **PASS** (Linear B → Greek `Z = +4.31, p = 0.00070`; Semitic `p = 0.362`) | 10,000 consonant-grid swaps | **Semitic wins** (`ΔLL = +28.17`, `Z = +5.53`, `p = 0.00010`) | Curated single-syllable qualifier synsets; auxiliary channel (see exploratory [Tests F′ & F″](kernel-f-sensitivity-expansion.md)) |
| **G. Formula Variants** | `dialect_g.py` | **YES** | 10,000 random 4-rule bundles | Random 4-rule phonological bundles *(no rival language)* | **5/5 pairs (`PK Za 11` vs. common)** match 4-rule bundle | A description: the rules were written from the pairs. Small sample (`n = 5`); `[U-NA-RU-KA-NA-SI]` restoration; not a regional split |
| **H. Roster Onomastics & Continuity** | `onomastics_h.py` | **YES** | **PASS** (Disjoint Pylos `441` Greek PNs → Greek `p=0.0020` both grids) | Exact KN-vs-PY Fisher + `full12`/`COMMON8` V3 names-only | KN>PY PNs `16/824` vs `1/640` (`p=0.00077`), places `5/114` vs `0/231` (`p=0.00371`); `V3` Lev PNs `#1` (`5.14` vs Grk `5.47`, `p_12=0.018–0.090`, `p_c8=0.83–0.90`) | Cultural/onomastic diagnostic; `BONUS_SCRIBA` external opt-in |
| **[I. Bound morphology](kernels/i-morphology.md)** | `morphology_i.py` | **YES** | Original family controls pass. Direction controls miss Hebrew, BA Semitic and Greek. | `--diagnostics` reproduces the 505/710-type comparison. `--predict` holds out related spellings and documents. | Inconclusive. Edge evidence costs 0.241 nats per decision. Same-site p = .013, Holm .065. | 9,999 profile shuffles. Roster exclusion uses Test H. |
| **[J. Automated dictionary comparison](kernels/j-auto-anchors.md)** | `auto_anchors_j.py --direct-margin` | Yes, with NumPy | Greek leads on 9 words | Exact joint grid and meaning comparisons | Bronze Age Semitic +2.793 nats vs Sumerian on 7 words (`p = 0.0675` and `0.4524`) | Inconclusive. Individual dictionary results with `--six-family`. |
| **[K. Tablet arithmetic](kernels/k-fractions.md)** | `fractions_k.py` | Yes, NumPy for the direct comparison | Direct comparison stopped on Linear B (`p = 0.5321`) | Shuffle amounts within runs or marker sequences by site and length | 7 exact `KU-RO` totals. One `KI-RO` subtraction. | The Semitic grid result, `p = 0.00720`, assumes the roles. |
| **L. Backward-Projection Audit** | `homomorph_l.py` | **YES** | **PASS** (LB L3 `100%` at `ε=0.2`, `99.67%` at `0.3`; L4 LB ligatures fail `p=0.395`) | SigLA invariance, 12 single-series drops, D/J L1SO, `ε=0.1–0.5` corruption, L4 nulls | **SigLA sole pass** (`p_M=0.0020`); **`10/12`** I single drops (`drop T` #1 collapse `p=0.263`); `8/8` D & `7/7` J L1SO `p_perm<=0.05`; at `ε=0.2` D `100%` (`92% p<=0.05`) & I `86%` | Logs 11-sign core power floor (`30` tokens) & 3 calibrated negative controls |
| **M. Cross-Domain Transfer & QAP** | `transfer_m.py` | **YES** | **PASS** (LB `grk→grk` `p_dom=0.00032, p_train=0.00050`; QAP `LB→grk p_maxM=0.0089–0.0205`, `0/482` Sem FP) | Exact `40,320` left/right grids + conditional domain shuffle + exact training-concept refit + LODO; `--qap` `perm_then_res` | **M3:** `Akk` 4/4 nulls (`p_dom=0.016–0.043, p_train=0.033–0.048`); `BA Sem` `p_dom=0.021–0.047` (`p_train=0.107–0.238`); rivals fail (`0.65–0.89`). **QAP:** `ba_sem` #1 on `5/5` slices (`p_maxM=0.042` HT / `0.129–0.141` All) | Conditional supporting evidence (overlaps J/F″; `drop_OIL` `p_dom=0.246–0.256`; LB `grk→sem` leakage); QAP exploratory |

---

## 3. Running Out-of-the-Box on Any Fresh `kaphtor` Clone

The thirteen Linear A comparisons use shipped inputs. For J’s direct comparison use Python 3.12 or later with the project’s NumPy dependency. For Test E, `--context` displays [saved results](runs/verbal-context-e.json). [Refitting the known-language controls](kernels/e-verbal-frames.md#reproduction) also requires the Hebrew lemma-to-root index, segmented Arabic text and original Latin paradigm tables.

[Exploratory Test R](kernels/r-ebla-spellings.md) recomputes exact distributions from the shipped tables using only the Python standard library. Rebuilding those tables from the original readings requires the cited editions.

```bash
# 1. Full kernel unit test suite + shipped-input count guards
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=models/language-id-kernel uv run --no-sync python -m pytest -q models/language-id-kernel/tests/ tests/test_kernel_shipped_inputs.py

# 2. Tests A, B, C and D together
uv run --no-sync python models/language-id-kernel/kaphtor_kernel.py manifest
uv run --no-sync python models/language-id-kernel/kaphtor_kernel.py calibrate --n-perm 10000
uv run --no-sync python models/language-id-kernel/kaphtor_kernel.py run --strict-lb-only --json  # Compare with runs/kober-b-2027-01-01.json
uv run --no-sync python models/language-id-kernel/liturgy_c.py --calibrate --run-linear-a --n-perm 2000 --conv plene

# 3. Kernels D, F, G (Anchors, Ligature Acrophony, Palaikastro Dialect)
uv run --no-sync python models/language-id-kernel/anchors_d.py --calibrate --run-linear-a --n-perm 10000
uv run --no-sync python models/language-id-kernel/acrophony_f.py --calibrate --run-linear-a --n-perm 10000
uv run --no-sync python models/language-id-kernel/sensitivity_f_prime.py --mixture  # 29 ligatures and the expanded 31
uv run --no-sync python models/language-id-kernel/dialect_g.py --n-perm 10000

# 4. Kernels E, H, I, J, K, L, M (Verbal Frames, Onomastics, Morphology, Zero-Curation Dicts, Fractions, Stress-Test, Transfer/QAP)
uv run --no-sync python models/language-id-kernel/verbs_e.py --n-perm 500
uv run --no-sync python models/language-id-kernel/verbs_e.py --context  # Display saved known-language controls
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

# 5. Exploratory Test R and post-registration sensitivities
python3 -I -B models/language-id-kernel/spelling_r.py --check
uv run --no-sync python models/language-id-kernel/sensitivity_d_prime.py --check models/language-id-kernel/runs/kernel-d-sensitivity-2026-11-27.json
uv run --no-sync python models/language-id-kernel/sensitivity_f_prime.py --check models/language-id-kernel/runs/kernel-f-sensitivity-2026-12-08.json
uv run --no-sync python models/language-id-kernel/sensitivity_luwian_steelman.py --check models/language-id-kernel/runs/luwian-steelman-sensitivity-2026-11-30.json
```

### Shipped Inputs & Optional Override Environment Variables

| Environment Variable | Shipped Default | Used By | Purpose |
|---|---|---|---|
| `KAPHTOR_CORPUS_JSON` | `data/linear-a/corpus.json` *(CC BY-NC-SA 4.0)* | `kaphtor_kernel.py`, `verbs_e.py`, `onomastics_h.py` | GORILA/SigLA Linear A corpus |
| `KAPHTOR_LSJ_JSONL` | `data/share-alike/greek/lsj_lb_keys.jsonl` *(CC BY-SA 4.0)* | `lid.py` | LSJ Greek headwords in Linear B spelling (117,130) |
| `KAPHTOR_LSJ_GLOSSES_JSONL` | `data/share-alike/greek/lsj_glosses.jsonl` *(CC BY-SA 4.0)* | `auto_anchors_j.py` | LSJ Linear B keys + primary glosses (101,410) |
| `KAPHTOR_DIODORUS_XML` | `data/share-alike/greek/diodorus_1_5.jsonl` *(CC BY-SA 4.0)* | `lid.py`, `liturgy_c.py`, `verbs_e.py`, `morphology_i.py` | Perseus inflected running Greek text (Diodorus Books 1–5) |
| `KAPHTOR_LINEAR_B_JSONL` | `data/share-alike/linear-b/linear_b_tokens.jsonl` *(CC BY-NC-SA 4.0)* | `render/c_texts.py`, `lid.py`, `onomastics_h.py`, `morphology_i.py` | Pylos/Knossos syllabic tokens verified against DAMOS |
| `KAPHTOR_OSHB_JSONL` | `data/share-alike/hebrew/oshb_words.jsonl` *(CC BY 4.0)* | `render/c_texts.py`, `lid.py`, `liturgy_c.py`, `verbs_e.py` | Open Scriptures Hebrew Bible pointed Hebrew/Aramaic words |
| `KAPHTOR_EUPT_JSONL` | `data/share-alike/ugaritic/eupt_tokens.jsonl` *(CC BY-SA 4.0)* | `render/c_texts.py`, `lid.py` | EUPT vocalized Ugaritic tokens |
| `KAPHTOR_LATIN_CSV` | `data/share-alike/latin/latinf_forms.jsonl` *(CC BY-SA 4.0)* | `lid.py`, `verbs_e.py`, `morphology_i.py` | LiLa LatInfLexi inflected Latin control |
| `KAPHTOR_TLHDIG_JSONL` | `data/share-alike/anatolian/tlhdig_docs.jsonl` *(CC BY 4.0)* | `render/c_texts.py`, `lid.py`, `liturgy_c.py`, `verbs_e.py`, `onomastics_h.py`, `morphology_i.py` | TLHdig 0.3 Hittite, Luwian, Hurrian, Hattic and Boğazköy Akkadian documents |
| `KAPHTOR_ORACC_DIR` | `data/share-alike/cuneiform` *(CC0 1.0)* | `lid.py`, `liturgy_c.py`, `morphology_i.py` | ORACC CC0 Old/Standard Babylonian Akkadian and Sumerian documents |
| `KAPHTOR_SUMERIAN_LEXICON_JSONL` | `data/share-alike/cuneiform/sumerian_epsd2_lexicon.jsonl` *(CC0 1.0)* | `auto_anchors_j.py` | Clean vocalized Sumerian ePSD2 glossed lexicon (3,589 lemmas) |
| `KAPHTOR_BA_SEMITIC_LEXICON_JSONL` | `data/share-alike/oracc-ba-semitic/ba_semitic_admin_lexicon.jsonl` *(CC BY-SA 3.0)* | `auto_anchors_j.py` (`--bronze-age`, `--six-family`) | Strictly 2nd-millennium Bronze Age administrative Semitic lexicon (3,984 lemmas: 3,851 Akkadian, 133 Amarna Canaanite) |
| `KAPHTOR_HURRO_URARTIAN_JSONL` | `data/share-alike/oracc-hurro-urartian/hurro_urartian_oracc_glossary.jsonl` *(CC BY-SA 3.0)* | `auto_anchors_j.py` (`--six-family`) | Open ORACC Hurro-Urartian glossary (1,029 rows; 154 unique `xhu` Hurrian lemmas) |
| `KAPHTOR_STURTEVANT_JSONL` | `data/ane/hittite-open-lexicon/sturtevant_1936_glossary.jsonl` *(Public Domain)* | `auto_anchors_j.py` (`--six-family`) | Sturtevant (1936) Hittite glossary (1,516 entries) for open Anatolian arm |
| `KAPHTOR_TLHDIG_LEMMAS_JSONL` | `data/ane/hittite-open-lexicon/tlhdig_lemmas.jsonl` *(CC BY 4.0)* | `auto_anchors_j.py` (`--six-family`) | TLHdig 0.4 tablet-attested Anatolian lemma inventory (9,367 lemmas with German glosses) |
| `KAPHTOR_IECOR_ANATOLIAN_JSON` | `data/ane/anatolian-lexica/iecor_anatolian.json` *(CC BY 4.0)* | `auto_anchors_j.py` (`--six-family`) | IE-CoR v1.1 Hittite and Luvian core vocabulary (216 forms) |
| `KAPHTOR_ANATOLIAN_EMOTIONS_JSON` | `data/ane/anatolian-lexica/anatolian_emotions.json` *(CC BY 4.0)* | `auto_anchors_j.py` (`--six-family`) | Molina & Uvarova (2026) Anatolian comparative entries (72 entries) |
| `KAPHTOR_WIKTIONARY_EGYPTIAN_JSONL` | `data/share-alike/wiktionary-egyptian/wiktionary_egyptian.jsonl` *(CC BY-SA 4.0)* | `auto_anchors_j.py` (`--six-family`) | Wiktionary Ancient Egyptian lexicon (5,459 entries; scored consonant-only as abjad via Shoresh v2) |
| `KAPHTOR_CONTACT_DIR` | `data/contact` *(open Semitic lexica)* | `auto_anchors_j.py` | Akkadian and Hebrew open lexica (open Anatolian, Hurrian, and Egyptian abjad ship above for `--six-family`; override only to add private JSONLs) |
| `KAPHTOR_ORACC_LEVANT_NAMES` | `data/share-alike/oracc-levant/name_occurrences.jsonl` *(CC BY-SA 3.0)* | `onomastics_h.py` | LBA Levant personal/royal names (Ugarit, Amarna, Alalakh) |
| `KAPHTOR_KASSITE_NAMES` | `data/ane/kassite-concordances/entries.jsonl` *(Public Domain)* | `onomastics_h.py` | Kassite-period personal names (Clay/Hinke/Radau/King) |
| `KAPHTOR_ANE_DIR` | *(optional—unset by default)* | `lid.py`, `liturgy_c.py` | Optional non-shipped extras (TraCES Geʿez CC BY-NC-ND, Quran, Ephrem Syriac, Urartian) |
| `KAPHTOR_AMORITE_ONOMASTICON` | *(optional—unset by default)* | `onomastics_h.py` | Optional Gelb/Huffmon Amorite personal-name list |
| `KAPHTOR_HUEHNERGARD_GLOSSARY_JSONL` | *(optional—unset by default)* | `auto_anchors_j.py` (`--six-family`) | Optional non-shipped Huehnergard (2012) vocalized Ugaritic sensitivity arm (`ba_sem_plus_hueh`, never shipped; excluded from shipped winner rankings) |
