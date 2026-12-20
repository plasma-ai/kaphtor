---
name: models/language-id-kernel/replication-guide
title: "Replication & Objectivity Guide (Tests A–M)"
desc: "Master scoreboard, objectivity audit, shipped reference inputs, and fresh-clone reproduction instructions for all thirteen probabilistic language-identification tests."
tags: [linear-a, probabilistic-model, replication, preregistration]
created: 2026-11-23T00:00:00Z
updated: 2026-12-21T12:20:00Z
---

# Replication & Objectivity Guide (Tests A–M)

[[models/language-id-kernel/_index|..]]

This guide documents how to replicate every test in `models/language-id-kernel/` from a fresh `kaphtor` clone with zero external folders, which optional environment variables override or extend the shipped corpora, and the exact objectivity and calibration boundaries of all thirteen tests.

---

## 1. Anti-Circularity & Objectivity Guarantees

1. **Zero project-lexicon leakage:** No script in `models/language-id-kernel/` reads `lexicon.json`, `translations.json`, or `onomasticon.json`. Every Linear A target is read strictly from `data/linear-a/corpus.json` (GORILA/SigLA transliterations) using only agreed Linear B sign values (`render/series.json`, `render/signs-a5-proposed.json`; any sensitivity tier folding GORILA doublet `AB 56 / PA₃` is explicitly flagged).
2. **Zero LLMs & 100% deterministic:** All thirteen tests run in pure Python with fixed PRNG seeds (`seed = 20261122` / `20261123` / `20261124` / `20261125` / `20261218` / `20261221`). Rerunning the current commands reproduces the active JSON ledgers in `runs/` deterministically (note: `auto_anchors_j.py` subsequently removed `finished|complete|end` antonyms from `DEFICIT`, slightly improving legacy pooled `LA_DEDUP_9` `p_concept` from `0.01310` to `0.01050` relative to the archived `2026-11-25` ledger).
3. **Mandatory known-language calibration gates:** Every primary or high-impact test is first calibrated on known ancient languages (including real Linear B tablets, where **Greek** must win and **Semitic** must be rejected) before scoring Linear A.
4. **Honest negative/weak reporting:** Tests whose raw-bit lead is driven by `/a, i, u/` vowel-core macro-typology rather than consonant identity (**A, B**) are explicitly labeled as typological (`Z_perm < 0`), not consonant-specific proof.

---

## 2. Thirteen-Test Master Scoreboard (Strict Linear B Values Only)

| Test | Script | Runs on Fresh Clone? | Calibration Gate | Null Model(s) | Linear A Result | Honest Scope / Caveat |
|---|---|---|---|---|---|---|
| **A. Word-Shape LID** | `lid.py` + `pilot_fix1.py` | **YES** | Linear B → Greek (1.0/1.0) | Consonant-grid swaps | Semitic #1 (`M = +0.623` bits/sign, `Z_perm = -0.21`) | Vowel-core `/a, i, u/` typology |
| **B. Unsupervised Kober Trios** | `kober_b.py` | **YES** | 62/62 (100%) dev accuracy | Consonant-grid swaps | Semitic #1 (`M = +2.288` bits/tr, `Z_perm = -1.09`) | Vowel-core `/a, i, u/` typology |
| **C. Liturgical Cohesion** | `liturgy_c.py` | **YES** | **PASS** (101 shipped controls: `0/71` `0.0%` FP `plene`, `0/72` `omission`; Akk `53%–67%`, Heb `73%–80%`) | Size-locked `K=3,000` inflected DP + `full12`/`common8` `p_max_margin` & `L1WO` | Semitic `#1` on `IO Za 2` (`+1.91b`, `p_max=0.686`) and deduplicated 39-type 33-vessel slices (`EXCL_32`: `ba_only` `p_max=0.075`, `L1WO=0.163`, `C8=0.197`) | Exploratory / inconclusive on unanchored libation formulas |
| **D. Pre-Linguistic Anchors** | `anchors_d.py` | **YES** | **PASS** (Linear B → Greek `Z = +7.97, p = 0.00010`; Semitic `p = 0.111`) | 10,000 consonant-grid swaps + 11-way ablations | **Semitic wins** (`ΔLL = +13.58`, **~794,000:1 BF**, `Z = +7.37`, `p = 0.00010`; `NO_LOANS_5` ~1,860:1; `ARITH_2` `p = 0.00640`) | Curated equal-size synsets (audited blind by Test J) |
| **E. Verbal Edge-Frames** | `verbs_e.py` | **YES** | 5/5 (100%) dev calibration | Consonant-grid swaps | Semitic verbs #1 (`M = +1.056`, `Z = +0.85`, `p = 0.208`) | Positive direction, underpowered at `n = 46` votive words |
| **F. Ligature Acrophony** | `acrophony_f.py` | **YES** | **PASS** (Linear B → Greek `Z = +4.31, p = 0.00070`; Semitic `p = 0.362`) | 10,000 consonant-grid swaps | **Semitic wins** (`ΔLL = +28.17`, `Z = +5.53`, `p = 0.00010`) | Curated single-syllable qualifier synsets; auxiliary channel (see exploratory [Tests F′ & F″](kernel-f-sensitivity-expansion.md)) |
| **G. Formula Variants** | `dialect_g.py` | **YES** | 10,000 random 4-rule bundles | Random 4-rule phonological bundles *(no rival language)* | **5/5 pairs (`PK Za 11` vs. common)** match 4-rule bundle (`p = 0.00010`) | Small sample (`n = 5`); `[U-NA-RU-KA-NA-SI]` restoration; not a regional split |
| **H. Roster Onomastics & Continuity** | `onomastics_h.py` | **YES** | **PASS** (Disjoint Pylos `143` Greek PNs → Greek `p=0.0020` both grids) | Exact KN-vs-PY Fisher + `full12`/`COMMON8` V3 names-only | KN>PY PNs `16/830` vs `1/656` (`p=0.00069`), places `5/114` vs `0/238` (`p=0.00335`); `V3` Lev PNs `#1` (`5.23` vs Grk `5.52`, `p_12=0.042–0.096`, `p_c8=0.80–0.90`) | Cultural/onomastic diagnostic; `BONUS_SCRIBA` external opt-in |
| **I. Bound Affix Morphology** | `morphology_i.py` | **YES** | **PASS** (LB `PASS:greek` & BA Sem `PASS` in both `c8_v3`/`c12_v3`; `0/20` Sem exact-length Markov FP) | Joint `S_C × S_3` Z-standardization + provenance locality + exact-length Markov (`505` strict-LB & `710` opaque) | **Exploratory / Inconclusive** (site locality `44` vs `26.25`, `p=0.0010`; tablet `4`, `p=0.027`; `sem_ba #1` on `c12_v3` All & votives, `p_m=0.131–0.999`) | `409/505 = 81.0%` hapax (`101` rel; `91`/`107` obs); `10–25%` dual-gate power @ `n=505` (`semitic_ba` `97.3%` Akkadian) |
| **J. Zero-Curation Dict Audit** | `auto_anchors_j.py` | **YES** | **PASS** (Uncapped 6-family `LB_VESSEL_EXT9`: Greek `p_c8=0.000025, p_slot=0.000011`, `3` lit; all `5` rivals fail) | Exact `40,320` `COMMON8` grid swaps **AND** exact multiset concept-label shuffle (`--six-family`, `--hardened`, `--bronze-age`) | **Akkadian sole dual-null pass on all `5` LA tiers** (`p_c8=0.00035–0.00856, p_slot=0.00247–0.01429`); **BA Semitic** `#1` LL on `5/5` (`47.3–76.8:1` cap 40, `p_c8=0.00010–0.00154`, dual-null `DEDUP_9/12`); all `5` non-Sem rivals fail (`p_slot=0.352–0.986`) | `BA Sem` merged-`VESSEL` `p_slot=0.100–0.133`; Hurrian `3/4–3/5` cov; `--ligatures` saturates open dicts |
| **K. Corazza–Ferrara Fractions** | `fractions_k.py` | **YES** | **PASS** (LB `TO-SO/O-PE-RO` Greek `Z=+2.48, p=0.01440`; Sem `0.428`) | 5,000 consonant-grid swaps + language-free metrology (`1,719` recs) | `0` Corazza `>1` violations (`55` compounds); blind `KU-RO` #1 (`9` sums); **dedup `KU-RO/KI-RO` Semitic #1** (`Z=+3.44, p=0.00720, ΔLL=+1.214`; LSJ Greek rejected `0.0544`) | Targeted `n=2–3` accounting bridge + 5-item 3D/RTI conflict ledger |
| **L. Backward-Projection Audit** | `homomorph_l.py` | **YES** | **PASS** (LB L3 `100%` at `ε=0.2–0.3`; L4 LB ligatures fail `p=0.395`) | SigLA invariance, 12 single-series drops, D/J L1SO, `ε=0.1–0.5` corruption, L4 nulls | **SigLA sole pass** (`p_M=0.0020`); **`10/12`** I single drops (`drop T` #1 collapse `p=0.265`); `8/8` D & `7/7` J L1SO `p_perm<=0.05`; at `ε=0.2` D `99.67%` (`90% p<=0.05`) & I `86%` | Logs 11-sign core power floor (`30` tokens) & 3 calibrated negative controls |
| **M. Cross-Domain Transfer & QAP** | `transfer_m.py` | **YES** | **PASS** (LB `grk→grk` `p_dom=0.00032, p_train=0.00050`; QAP `LB→grk p_maxM=0.0089–0.0205`, `0/482` Sem FP) | Exact `40,320` left/right grids + conditional domain shuffle + exact training-concept refit + LODO; `--qap` `perm_then_res` | **M3:** `Akk` 4/4 nulls (`p_dom=0.016–0.043, p_train=0.033–0.048`); `BA Sem` `p_dom=0.021–0.047` (`p_train=0.107–0.238`); rivals fail (`0.65–0.89`). **QAP:** `ba_sem` #1 on `5/5` slices (`p_maxM=0.042` HT / `0.129–0.141` All) | Conditional supporting evidence (overlaps J/F″; `drop_OIL` `p_dom=0.246–0.256`; LB `grk→sem` leakage); QAP exploratory |

---

## 3. Running Out-of-the-Box on Any Fresh `kaphtor` Clone

All thirteen tests run directly from the shipped, open-licensed inputs in `data/` with zero external folders:

```bash
# 1. Full kernel unit test suite (69) + shipped-input count guards (8) = 77 total
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=models/language-id-kernel uv run --no-sync python -m pytest -q models/language-id-kernel/tests/ tests/test_kernel_shipped_inputs.py

# 2. Unified Kernels A + B + C + D (manifest, calibration gate, signed Linear A run)
uv run --no-sync python models/language-id-kernel/kaphtor_kernel.py manifest
uv run --no-sync python models/language-id-kernel/kaphtor_kernel.py calibrate --n-perm 10000
uv run --no-sync python models/language-id-kernel/liturgy_c.py --calibrate --run-linear-a --n-perm 2000 --conv plene

# 3. Kernels D, F, G (Anchors, Ligature Acrophony, Palaikastro Dialect)
uv run --no-sync python models/language-id-kernel/anchors_d.py --calibrate --run-linear-a --n-perm 10000
uv run --no-sync python models/language-id-kernel/acrophony_f.py --calibrate --run-linear-a --n-perm 10000
uv run --no-sync python models/language-id-kernel/dialect_g.py --n-perm 10000

# 4. Kernels E, H, I, J, K, L, M (Verbal Frames, Onomastics, Morphology, Zero-Curation Dicts, Fractions, Stress-Test, Transfer/QAP)
uv run --no-sync python models/language-id-kernel/verbs_e.py --n-perm 500
uv run --no-sync python models/language-id-kernel/onomastics_h.py --n-perm 1000
uv run --no-sync python models/language-id-kernel/onomastics_h.py --intra-aegean --names-only --n-perm 500 --mode omission
uv run --no-sync python models/language-id-kernel/morphology_i.py --n-perm 1000 --seed 20261218 --diagnostics
uv run --no-sync python models/language-id-kernel/auto_anchors_j.py --hardened --cap 40 --n-perm 10000 --seed 20261125
uv run --no-sync python models/language-id-kernel/auto_anchors_j.py --hardened --bronze-age --cap 40 --n-perm 10000 --seed 20261125
uv run --no-sync python models/language-id-kernel/auto_anchors_j.py --six-family
uv run --no-sync python models/language-id-kernel/fractions_k.py --n-perm 5000
uv run --no-sync python models/language-id-kernel/homomorph_l.py --stage all --n-perm 1000 --trials 300
uv run --no-sync python models/language-id-kernel/transfer_m.py --check models/language-id-kernel/runs/transfer-m-2026-12-21.json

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
