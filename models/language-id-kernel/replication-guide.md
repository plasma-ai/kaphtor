---
name: models/language-id-kernel/replication-guide
title: "Replication & Objectivity Guide (Tests A–L)"
desc: "Master scoreboard, objectivity audit, shipped reference inputs, and fresh-clone reproduction instructions for all twelve probabilistic language-identification tests."
tags: [linear-a, probabilistic-model, replication, preregistration]
created: 2026-11-23T00:00:00Z
updated: 2026-12-18T12:25:00Z
---

# Replication & Objectivity Guide (Tests A–L)

[[models/language-id-kernel/_index|..]]

This guide documents how to replicate every test in `models/language-id-kernel/` from a fresh `kaphtor` clone with zero external folders, which optional environment variables override or extend the shipped corpora, and the exact objectivity and calibration boundaries of all twelve tests.

---

## 1. Anti-Circularity & Objectivity Guarantees

1. **Zero project-lexicon leakage:** No script in `models/language-id-kernel/` reads `lexicon.json`, `translations.json`, or `onomasticon.json`. Every Linear A target is read strictly from `data/linear-a/corpus.json` (GORILA/SigLA transliterations) using only agreed Linear B sign values (`render/series.json`, `render/signs-a5-proposed.json`; any sensitivity tier folding GORILA doublet `AB 56 / PA₃` is explicitly flagged).
2. **Zero LLMs & 100% deterministic:** All twelve tests run in pure Python with fixed PRNG seeds (`seed = 20261122` / `20261123` / `20261124` / `20261125` / `20261218`). Rerunning the current commands reproduces the active JSON ledgers in `runs/` deterministically (note: `auto_anchors_j.py` subsequently removed `finished|complete|end` antonyms from `DEFICIT`, slightly improving legacy pooled `LA_DEDUP_9` `p_concept` from `0.01310` to `0.01050` relative to the archived `2026-11-25` ledger).
3. **Mandatory known-language calibration gates:** Every primary or high-impact test is first calibrated on known ancient languages (including real Linear B tablets, where **Greek** must win and **Semitic** must be rejected) before scoring Linear A.
4. **Honest negative/weak reporting:** Tests whose raw-bit lead is driven by `/a, i, u/` vowel-core macro-typology rather than consonant identity (**A, B**) are explicitly labeled as typological (`Z_perm < 0`), not consonant-specific proof.

---

## 2. Twelve-Test Master Scoreboard (Strict Linear B Values Only)

| Test | Script | Runs on Fresh Clone? | Calibration Gate | Null Model(s) | Linear A Result | Honest Scope / Caveat |
|---|---|---|---|---|---|---|
| **A. Word-Shape LID** | `lid.py` + `pilot_fix1.py` | **YES** | Linear B → Greek (1.0/1.0) | Consonant-grid swaps | Semitic #1 (`M = +0.623` bits/sign, `Z_perm = -0.21`) | Vowel-core `/a, i, u/` typology |
| **B. Unsupervised Kober Trios** | `kober_b.py` | **YES** | 62/62 (100%) dev accuracy | Consonant-grid swaps | Semitic #1 (`M = +2.288` bits/tr, `Z_perm = -1.09`) | Vowel-core `/a, i, u/` typology |
| **C. Liturgical Cohesion** | `liturgy_c.py` | **YES** | **PASS** (101 shipped controls: `0/71` `0.0%` FP `plene`, `0/72` `omission`; Akk `53%–67%`, Heb `73%–80%`) | Size-locked `K=3,000` inflected DP + `full12`/`common8` `p_max_margin` & `L1WO` | Semitic `#1` on `IO Za 2` (`+1.91b`, `p_max=0.686`) and deduplicated 39-type 33-vessel slices (`EXCL_32`: `ba_only` `p_max=0.075`, `L1WO=0.163`, `C8=0.197`) | Exploratory / inconclusive on unanchored libation formulas |
| **D. Pre-Linguistic Anchors** | `anchors_d.py` | **YES** | **PASS** (Linear B → Greek `Z = +7.97, p = 0.00010`; Semitic `p = 0.111`) | 10,000 consonant-grid swaps + 11-way ablations | **Semitic wins** (`ΔLL = +13.58`, **~794,000:1 BF**, `Z = +7.37`, `p = 0.00010`; `NO_LOANS_5` ~1,860:1; `ARITH_2` `p = 0.00640`) | Curated equal-size synsets (audited blind by Test J) |
| **E. Verbal Edge-Frames** | `verbs_e.py` | **YES** | 5/5 (100%) dev calibration | Consonant-grid swaps | Semitic verbs #1 (`M = +1.056`, `Z = +0.85`, `p = 0.208`) | Positive direction, underpowered at `n = 46` votive words |
| **F. Ligature Acrophony** | `acrophony_f.py` | **YES** | **PASS** (Linear B → Greek `Z = +4.31, p = 0.00070`; Semitic `p = 0.362`) | 10,000 consonant-grid swaps | **Semitic wins** (`ΔLL = +28.17`, `Z = +5.53`, `p = 0.00010`) | Curated single-syllable qualifier synsets; auxiliary channel (see exploratory [Tests F′ & F″](kernel-f-sensitivity-expansion.md)) |
| **G. Formula Variants** | `dialect_g.py` | **YES** | 10,000 random 4-rule bundles | Random 4-rule phonological bundles *(no rival language)* | **5/5 pairs (`PK Za 11` vs. common)** match 4-rule bundle (`p = 0.00010`) | Small sample (`n = 5`); `[U-NA-RU-KA-NA-SI]` restoration; not a regional split |
| **H. Roster Onomastics** | `onomastics_h.py` | **YES** | Size-equalized (`1,314`/arm) | Consonant-grid swaps | Mycenaean LB tablet words #1 (`5.88`), **ORACC Levant Semitic names #2** (`6.14`, `Z = +1.56, p = 0.065`, ahead of Kassite `6.93`, Hurr `7.19`, Anat `7.43`) | LB/Hurrian/Hittite pools are general tablet words; cultural milieu |
| **I. Bound Affix Morphology** | `morphology_i.py` | **YES** | **PASS** (`0/20` Markov FP `c8_v3`; Linear B → `PASS:greek` `c12_v3` `0.0090/0.0080`; BA Sem `PASS` `c8_v3` `0.031/0.001`) | Joint `S_C × S_3` batch Z-standardization (`c8_v3` / `c12_v3`) across `505` strict-LB & `710` opaque-stem types (`Admin`/`Votive`) | **Exploratory / Inconclusive** (Greek last; `sem_ba #1` on All/Admin/Votive `c12_v3` opaque `n=710`, `+2.95σ`, `p_m = 0.550` / `c8_v3 0.901`) | `+205` opaque-stem words add only `+10` pairs (`81.8%` hapax ceiling across ANE `/a,i,u/` families) |
| **J. Zero-Curation Dict Audit** | `auto_anchors_j.py` | **YES** | **PASS** (Hardened `LB_VESSEL_EXT9`: Greek `318.9:1`, `p_c8=0.00010, p_c=0.00020`; Akk `0.344/0.251`, Heb `0.431/0.465`, Sux `0.284/0.065`) | Frequency-safe `COMMON8` consonant-grid swaps **AND** exact/MC concept-label shuffle (`--hardened` unpooled + pooled tiers) | **Akkadian / Semitic sole dual-null pass** (`LA_VESSEL_CLEAN_8` `29.6:1, 0.00960/0.01190`; `CLEAN_7` `27.0:1, 0.00300/0.01429`; `CLEAN_10` `+PA₃` `28.6:1, 0.00230/0.00380`; Grk `0.093–0.169/0.988–1.000`, Sux `0.053–0.125/0.539–0.723`; pooled `LA_DEDUP_9` `36.0:1, 0.00030/0.01310`) | `LA_VESSEL_CLEAN_10` folds `AB 56/PA₃`; single-syllable `--ligatures` saturates open dicts |
| **K. Corazza–Ferrara Fractions** | `fractions_k.py` | **YES** | **PASS** (LB `TO-SO/O-PE-RO` Greek `Z=+2.48, p=0.01440`; Sem `0.428`) | 5,000 consonant-grid swaps + language-free metrology (`1,719` recs) | `0` Corazza `>1` violations (`55` compounds); blind `KU-RO` #1 (`9` sums); **dedup `KU-RO/KI-RO` Semitic #1** (`Z=+3.44, p=0.00720, ΔLL=+1.214`; LSJ Greek rejected `0.0544`) | Targeted `n=2–3` accounting bridge + 5-item 3D/RTI conflict ledger |
| **L. Backward-Projection Audit** | `homomorph_l.py` | **YES** | **PASS** (LB L3 `100%` at `ε=0.2–0.3`; L4 LB ligatures fail `p=0.395`) | SigLA invariance, 12 single-series drops, D/J L1SO, `ε=0.1–0.5` corruption, L4 nulls | **SigLA sole pass** (`p_M=0.0020`); **`10/12`** I single drops (`drop T` #1 collapse `p=0.265`); `8/8` D & `7/7` J L1SO `p_perm<=0.05`; at `ε=0.2` D `99.67%` (`90% p<=0.05`) & I `86%` | Logs 11-sign core power floor (`30` tokens) & 3 calibrated negative controls |

---

## 3. Running Out-of-the-Box on Any Fresh `kaphtor` Clone

All twelve tests run directly from the shipped, open-licensed inputs in `data/` with zero external folders:

```bash
# 1. Full kernel unit test suite (53) + shipped-input count guards (8) = 61 total
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=models/language-id-kernel uv run --no-sync python -m pytest -q models/language-id-kernel/tests/ tests/test_kernel_shipped_inputs.py

# 2. Unified Kernels A + B + C + D (manifest, calibration gate, signed Linear A run)
uv run --no-sync python models/language-id-kernel/kaphtor_kernel.py manifest
uv run --no-sync python models/language-id-kernel/kaphtor_kernel.py calibrate --n-perm 10000
uv run --no-sync python models/language-id-kernel/liturgy_c.py --calibrate --run-linear-a --n-perm 2000 --conv plene

# 3. Kernels D, F, G (Anchors, Ligature Acrophony, Palaikastro Dialect)
uv run --no-sync python models/language-id-kernel/anchors_d.py --calibrate --run-linear-a --n-perm 10000
uv run --no-sync python models/language-id-kernel/acrophony_f.py --calibrate --run-linear-a --n-perm 10000
uv run --no-sync python models/language-id-kernel/dialect_g.py --n-perm 10000

# 4. Kernels E, H, I, J, K, L (Verbal Frames, Onomastics, Bound Morphology, Zero-Curation Dicts, Fractions, Stress-Test)
uv run --no-sync python models/language-id-kernel/verbs_e.py --n-perm 500
uv run --no-sync python models/language-id-kernel/onomastics_h.py --n-perm 1000
uv run --no-sync python models/language-id-kernel/morphology_i.py --n-perm 1000 --seed 20261218
uv run --no-sync python models/language-id-kernel/auto_anchors_j.py --hardened --cap 40 --n-perm 10000 --seed 20261125
uv run --no-sync python models/language-id-kernel/fractions_k.py --n-perm 5000
uv run --no-sync python models/language-id-kernel/homomorph_l.py --stage all --n-perm 1000 --trials 300

# 5. Exploratory post-registration sensitivity runners (read-only over frozen baselines)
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
| `KAPHTOR_CONTACT_DIR` | `data/contact` *(open Semitic lexica)* | `auto_anchors_j.py` | Akkadian and Hebrew open lexica (override to add private Ugaritic/Anatolian/Hurrian/Egyptian JSONLs) |
| `KAPHTOR_ORACC_LEVANT_NAMES` | `data/share-alike/oracc-levant/name_occurrences.jsonl` *(CC BY-SA 3.0)* | `onomastics_h.py` | LBA Levant personal/royal names (Ugarit, Amarna, Alalakh) |
| `KAPHTOR_KASSITE_NAMES` | `data/ane/kassite-concordances/entries.jsonl` *(Public Domain)* | `onomastics_h.py` | Kassite-period personal names (Clay/Hinke/Radau/King) |
| `KAPHTOR_ANE_DIR` | *(optional—unset by default)* | `lid.py`, `liturgy_c.py` | Optional non-shipped extras (TraCES Geʿez CC BY-NC-ND, Quran, Ephrem Syriac, Urartian) |
| `KAPHTOR_AMORITE_ONOMASTICON` | *(optional—unset by default)* | `onomastics_h.py` | Optional Gelb/Huffmon Amorite personal-name list |
