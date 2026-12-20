---
name: models/language-id-kernel/reference
title: "Reference Documentation: Thirteen-Test Probabilistic Language Identification of Linear A"
desc: "Mathematical specification, calibration gates, signed A–D Linear A baseline, extended E–J ledgers, stress-test ablations, and methodological limits (see kernels/k-fractions.md, kernels/l-homomorph.md, and kernels/m-transfer.md for Tests K, L, & M)."
tags: [linear-a, reference, statistics, preregistration]
created: 2026-11-22T00:00:00Z
updated: 2026-12-21T13:30:00Z
---

# Reference Documentation: Thirteen-Test Probabilistic Language Identification of Linear A

[[models/language-id-kernel/_index|..]]

## 1. Design Principles & Anti-Circularity Guarantees

1. **Strict Linear B sign values only (`--strict-lb-only`):** Primary runs use only Bartoněk's secure Linear B syllabogram values (`signs-a5-proposed.json`). Contested or Linear A-only signs (`*301`, `*314`, `*306`, `*21F`, `PA₃`, `ZU`, etc.) remain opaque symbols.
2. **Zero circularity:** Project outputs (`lexicon.json`, `translations.json`, `onomasticon.json`) are never read as inputs.
3. **Zero LLMs:** Every score is computed by deterministic Python with fixed seeds (`20261122`) and verified SHA-256 manifests.
4. **Known-language calibration before unsealing:** Every channel was calibrated on known ancient languages (including real Linear B tablets) while Linear A remained sealed behind `SIGNATURE.txt`. For the full language-to-Linear-B conversion rules and worked examples across Latin, Greek, Semitic, Anatolian, and Hurrian, see [forward-spelling.md](forward-spelling.md).
5. **Consonant-series grid-permutation null:** Every channel is tested against random permutations $\sigma$ of the 12 consonant series (`D, J, K, M, N, P, Q, R, S, T, W, Z`) while holding vowels (`a, e, i, o, u`), word boundaries, and frequencies fixed.

---

## 2. Mathematical Summary of the Four Tests

* **Test A (`lid.py` + `pooled_signs`):** Pooled family Witten-Bell 3-gram models over CV sign keys, equalized by **total training signs** ($S = 3{,}700$ signs/arm, 5 seeded draws, glide rule applied to all rule-spelled sources). Margin $M_A(\text{arm}, X) = \min_{r \ne \text{arm}} H_A(r, X) - H_A(\text{arm}, X)$ in bits/sign.
* **Test B (`kober_b.py`):** Unsupervised extraction of stem-sharing word pairs/trios via `c_align.align` (shared run $\ge 2$ signs, affix residue $\le 2$ signs/side, plus stem-final consonant-series vowel alternations). Hierarchical Witten-Bell model $P_L(\text{pol}, e_1, e_2) = P_L(\text{pol}) P_L(e_1, e_2 \mid \text{pol})$ equalized at $N_{\text{tr}} = 2{,}900$ transitions/arm.
* **Test D (`anchors_d.py`):** Pre-linguistic semantic anchors whose meanings are fixed by arithmetic or iconography before any language is named. Bounded synsets (4–6 core attested lexemes per concept per language) forward-spelled via `c_render.word` + glide rule. Scored by Bayesian marginal log-likelihood (log-mean-exp over synset, $\beta = 6.0$, normalized CV edit distance $d \in [0, 1]$) against $B = 10{,}000$ consonant-series permutations.
* **Test C (`liturgy_c.py`, exploratory):** Exact size-locked ($K = 3{,}000$ `plene` / $2{,}836$ `omission`) inflected running-text CV vocabularies across Semitic (OSHB Hebrew + ORACC Akkadian + Ugaritic, or `ba_only` Akkadian + Ugaritic), Anatolian (TLHdig Hittite + Luwian), Hurrian (TLHdig), and Greek (Diodorus), scored continuously via a Forward semi-Markov segmentation DP with opaque-sign marginalization and shared OOV fallback under `full12` and `common8` grid permutations (`p_sem_margin`, max-over-families `p_max_margin`, and `p_l1wo_margin`).
* **Joint Aggregator (`kaphtor_kernel.py`):** Unweighted Stouffer meta-$Z$ across primary channels A, B, and D: $Z_{\text{joint}} = (Z_A + Z_B + Z_D) / \sqrt{3}$.

---

## 3. Calibration Results (Measured Before Unsealing Linear A)

### 3.1 Test A (`pilot_fix1.py`, `pooled_signs`, $S = 3{,}700$, `train`/`dev` split)
* **G1 (real Linear B tablets as Greek):** **1.0** under both omission and plene (fixed Round 3's omission failure `0.0 → 1.0`).
* **G2 (own-arm classification):** **1.0** across every language.
* **G3 (Central Semitic sisters without self):** Hebrew **1.0**, Syriac **1.0**, Geʿez **1.0**, Arabic **0.8** (omission) / **0.3** (plene against strict max `latin`-absent `0.6046`; **1.0** against $\theta_{95}$ and against all running-text non-Semitic languages, which sit at $\le 0.28$).
* *Falsified alternative:* Unpooling Semitic via $\min$ over 7 individual members failed ($\theta_{\text{Sem}}$ rose to `0.65–0.68` due to Akkadian absorbing Sumerian; Arabic G3 fell to `0.0`). Family arms remain pooled.

### 3.2 Test B (`pilot_kober_b.py`, `B_only`, plene, $N_{\text{tr}} = 2{,}900$, `train`/`dev` split)
* **Own-arm accuracy:** **62 / 62 (100%)** across all 14 languages, including real Linear B tablets (`+1.12`, `sem = -1.12`).
* **Sister recovery (without self):** Hebrew `+3.88`, Aramaic `+3.46`, Syriac `+3.27`, Geʿez `+2.70`, Arabic `+1.56`, Ugaritic `+0.75`, Luwian `+1.53`, Urartian `+1.00`, vs. Sumerian isolate `+0.27`.

### 3.3 Test D (`anchors_d.py --calibrate`, Linear B 6 anchors, $B = 10{,}000$ perms)
* **PASS:** **Greek** `LL = -11.321`, **`Z_perm = +7.97`**, **`p_perm = 0.00010`** (`0/10,000`); Anatolian (IE cousin) `-24.476` (`Z = +3.29`, $\Delta\text{LL} = -13.15$); Hurrian `-28.086` (`Z = +1.40, p = 0.097`); Semitic `-28.598` (`Z = +1.28, p = 0.111`).

### 3.4 Test C (`liturgy_c.py --calibrate`, 101 shipped controls `plene` / 102 `omission`, $K = 3{,}000$ / $2{,}836$, $B = 200$)
* **Bronze Age Akkadian `dev` ($n=15$):** `15/15` Semitic wins (`+15.43b` `plene`, `+17.54b` `omission`); `8/15` (`53%`) `full12` / `10/15` (`67%`) `common8` pass `p_max_margin < 0.05`.
* **Hebrew `dev` ($n=15$):** `15/15` Semitic wins (`+20.53b` `plene`, `+16.43b` `omission`); `11/15` (`73%`) `full12` / `12/15` (`80%`) `common8` pass `p_max_margin < 0.05`.
* **Non-Semitic / negative controls ($n=71$ `plene` / $72$ `omission` across Greek, Hittite, Hurrian, Luwian `dev`, and ORACC Sumerian isolate):** **`0/71` (`0.0%`)** FP in `plene` (`full12` & `common8`) and **`0/72` (`0.0%`)** FP in `omission` (`full12`) under `p_max_margin < 0.05`.

---

## 4. Signed Linear A Results (`2026-11-22`, Strict Linear B Values Only)

Run record: `runs/kaphtor-kernel-linear-a-20261122T222434Z.json` (505 distinct undamaged Linear A types across 340 documents; 164.9 s; `SIGNATURE.txt` records the original `2026-11-22` pre-port SHA-256 manifest verified at run time—in this standalone `kaphtor` port, the 3 `render/*.json` sign/series tables retain byte-identical SHA-256 digests, while 7 scripts/docs were subsequently adapted for standalone relative paths, YAML frontmatter, and shipped CC0/CC-BY input loaders without altering the A–D scoring algorithms).

| Channel | Role | Winner | Semitic / Hebrew Score | Runner-Up | $Z_{\text{perm}}$ (cons. grid) | $p_{\text{perm}}$ |
|---|---|---|---|---|---:|---:|
| **A. Word-Shape LID** | Primary | **Semitic** | `5.4902` bits/sign (`M = +0.6230`) | Hurrian (`6.1133`) | `-0.21` | `0.587` |
| **B. Kober Trios** | Primary | **Semitic** | `22.3622` bits/tr (`M = +2.2880`) | Hurrian (`24.6502`) | `-1.09` | `0.846` |
| **D. Pre-Linguistic Anchors** | Primary | **Semitic** | **`LL = -19.072`** ($\Delta\text{LL} = +13.58$) | Hurrian (`-32.656`) | **`+7.37`** | **`0.00010`** |
| **Joint Stouffer $Z$ (A+B+D)** | Aggregate | **Semitic** | — | — | **`+3.504`** | **`0.00023`** |
| **C. Liturgical (`IO Za 2`)** | Exploratory | **Semitic** | `+1.91b` (`K=3,000`) | Hurrian | `-0.15` | `0.546` (`p_max=0.686`) |

**Leave-One-Channel-Out Stouffer $Z$:** All (`A+B+D`) `+3.504` | Drop A `+4.442` | Drop B `+5.060` | Drop D `-0.919`.

### 4.1 Test D Stress-Test Ablations (`runs/stress-test-cd-2026-11-22.json`, $B = 10{,}000$ perms each)

| Subset | $n$ | Winner | $\Delta\text{LL}$ vs. Runner-Up | $Z_{\text{perm}}$ | $p_{\text{perm}}$ |
|---|---:|---|---:|---:|---:|
| `FULL_8` | 8 | **Semitic** | `+13.58` (vs. Hurrian) | `+7.37` | `0.00010` |
| Leave-one-out (each of the 8 dropped) | 7 | **Semitic (8/8)** | `+10.53` to `+13.23` | `+6.45` to `+7.67` | **`0.00010`** *(all 8)* |
| **Drop 3 trade-loan suspects** (`A-KA-NU`, `KU-NI-SU`, `KA-DI`) | 5 | **Semitic** | **`+7.53`** (~1,860 : 1) | **`+6.22`** | **`0.00010`** |
| **Pure Arithmetic Only** (`KU-RO`, `KI-RO`) | 2 | **Semitic** | **`+2.61`** (~13.6 : 1) | **`+4.59`** | **`0.00640`** |

### 4.2 Test C Formula-Family Evaluation (`runs/liturgy-c-2026-12-18.json`, $K = 3{,}000$, $B = 2{,}000$)
* **`IO Za 2` (7 words):** `winner = semitic` (`+1.91b`, `Z = -0.15`, `p_sem_margin = 0.54623`, `p_max_margin = 0.68566`, `p_l1wo_margin = 0.76812`; `omission`: `+3.60b`, `p_max_margin = 0.49575`).
* **33-vessel Formula Family (`FORMULA_FAMILY_ALL_39`, `39` deduplicated readable types; `FORMULA_FAMILY_EXCL_32`, `32` non-`IO Za 2`):** `winner = semitic` (`+20.71b`, `p_max = 0.35582`; `EXCL_32`: `+18.80b`, `p_max = 0.25637`; `omission EXCL_32`: `+24.66b`, `p_max = 0.19040`). Under pure Bronze Age `ba_only` (Akkadian + Ugaritic), `EXCL_32` reaches `+17.62b` (`p_sem_margin = 0.06797`, `p_max_margin = 0.07496`, `L1WO = 0.16342`, `common8 = 0.19740`)—null across every slice and configuration.

---

### 4.3 Extended Tests E–H (`2026-11-22`, Strict Linear B Values Only)

| Test | Calibration Gate | Linear A Target | Winner | Margin / $\Delta\text{LL}$ | $Z_{\text{perm}}$ | $p_{\text{perm}}$ |
|---|---|---|---|---|---:|---:|
| **E. Verbal Edge-Frames** (`verbs_e.py`) | **5/5 (100%)** (`dev` `>=4`-sign verbs/words) | 46 votive `>=4`-sign words (`Za/Zb/Zc/Zf/Zg`) | **Semitic verbs** | `M = +1.056` bits/word | `+0.85` *(perm mean `+0.16`)* | `0.208` |
| **F. Commodity Ligature Acrophony** (`acrophony_f.py`) | **PASS** (Linear B → Greek `Z = +4.31, p = 0.00070`; rivals rejected) | 10 `GRA/OLE/VIN` ligatures | **Semitic** | **`ΔLL = +28.17`** | **`+5.53`** | **`0.00010`** *(0/10,000)* |
| **G. Formula Variant Coherence** (`dialect_g.py`) | 10,000 random 4-rule bundles | 5 variant pairs (`PK Za 11` vs. common; `[U-NA-RU-KA-NA-SI]` restoration) | **No rival scored** *(4-rule bundle)* | `5 / 5` hits | **`+50.05`** | **`0.00010`** |
| **H. Roster Onomastics & Continuity** (`onomastics_h.py`) | Disjoint Pylos `143` Greek PNs → Greek `p = 0.0020` both grids (`--names-only`); baseline `1,314`/arm | `57` roster slots (`WORD 1`) & KN-vs-PY exact overlap | KN-vs-PY continuity (`16/830` vs `1/656`, `5/114` vs `0/238`); `V3` **Levant Semitic PNs #1** | `V3` Lev `5.23` vs Grk `5.52` (baseline LB `5.88`, Lev `6.14`) | Fisher `0.000685 / 0.003354`; baseline `+1.56` | `V3` `p_12 = 0.042–0.096`, `p_c8 = 0.80–0.90` |

*Notes on E–H:* Test F's Semitic commodity synsets were compiled from *Ya Diktu* App. C.5 alongside standard rival qualifiers (now audited under a partition-normalized, equal-capacity 5-language steelman across `n = 10 → 36` ligatures in [kernel-f-sensitivity-expansion.md](kernel-f-sensitivity-expansion.md), keeping Test F strictly auxiliary). Test G tests 4-rule compression on `PK Za 11` without scoring any rival language and does not establish a two-region dialect split. Test H compares 57 syntactic `WORD 1` slots against general Linear B, Hurrian, and Hittite tablet words alongside Levantine Semitic and Kassite personal-name rosters.

### 4.4 Tests I–J (`2026-11-23`, Bound Morphology & Zero-Curation Dictionary Audit)

| Test | Calibration Gate | Linear A Target | Winner | Margin / $\Delta\text{LL}$ | Null #1 | Null #2 |
|---|---|---|---|---|---|---|
| **I. Bound Affix Morphology** (`morphology_i.py`, `kernels/i-morphology.md`) | **PASS** (LB `PASS:greek` & BA Sem `PASS:semitic_ba` in both `c8_v3`/`c12_v3`; `0/20` Sem exact-length Markov FP) | `505` strict-LB (`101` rel; `91`/`107` obs) & `710` opaque-stem types (`Admin`/`Votive`) | **Exploratory / Inconclusive** *(site locality `p = 0.0010`; `sem_ba #1` on `c12_v3` All & votives)* | `c12_v3` opaque `n=710`: `sem_ba +3.06σ` vs `grk +3.02, hur +2.76, hat +2.66, anat +2.54` | `p_m = 0.921` (`c12_v3`), `0.996` (`c8_v3`); splits `0.131–0.999` | Site `44` vs `26.25` (`p = 0.0010`), tablet `4` (`p = 0.027`); `409/505 = 81.0%` hapax (`10–25%` dual-gate power @ `n=505`; arm `97.3%` Akkadian) |
| **J. Zero-Curation Dict Audit** (`auto_anchors_j.py`, `runs/auto-anchors-j-six-family-2026-12-20.json`, `runs/auto-anchors-j-ba-sensitivity-2026-12-19.json`, `runs/auto-anchors-j-hardened-2026-12-17.json`, `runs/auto-anchors-j-standalone-2026-11-25.json`) | **PASS** (Uncapped 6-family `LB_VESSEL_EXT9`: Greek `p_c8=0.000025, p_slot=0.000011`, `3` lit; all `5` rivals fail) | Hardened `LA_VESSEL_CLEAN_7`/`8`/`10` & dedup `LA_DEDUP_9`/`12` (`cap=40` & uncapped) | **Semitic / Akkadian** *(only dual-null pass)* | Hardened `CLEAN_8` **`+3.386` (`29.6:1`)**, `CLEAN_7` **`+3.295` (`27.0:1`)**, `CLEAN_10` **`+3.355` (`28.6:1`)** *(BA Sem `#1` LL on `5/5`, `+3.50` to `+4.95` nats uncapped)* | Exact `COMMON8`: Akk `0.00035–0.00856`; BA Sem `0.00010–0.00154` | Exact `p_slot`: Akk **`0.00247–0.01429`** (`5/5` tiers); BA Sem **`0.01448`/`0.03585`** (`DEDUP_9/12`, `0.100–0.133` merged `VESSEL`); all `5` non-Sem rivals **`0.352–0.986`** |

See [README.md](README.md) and [replication-guide.md](replication-guide.md) for the complete 13-test master scoreboard (including Tests K, L, & M) and fresh-clone commands.

---

## 5. Honest Scope & Methodological Limits

1. **Consonant-specific phonetic signal resides in Tests D, J, K, and F (plus conditional posterior transfer in Test M and regularity in G)—not A, B, or unanchored Tests C and I:** While Tests A (`+0.623`) and B (`+2.288`) both rank Semitic #1 in raw bits across the 505-type corpus, their lead persists under random consonant permutation (`perm_mean = +0.643` and `+2.770`, yielding `Z_perm = -0.21` and `-1.09`), unanchored libation-formula Test C remains exploratory/inconclusive under `p_max_margin` and `L1WO` nulls (`IO Za 2` `p_max = 0.496–0.744`; `ba_only EXCL_32` `p_max = 0.075`, `L1WO = 0.163`, `common8 = 0.197`), and unanchored bound-affix Test I hits the `409/505 = 81.0%` strict-sample hapax ceiling (`p_m = 0.131–0.999`, `10%–25%` dual-gate power at `n = 505`, with an East-Semitic-heavy `97.3%` Akkadian arm, despite real site locality `p = 0.0010`). Thus A and B reflect **vowel-core and syllabic macro-typology** (`/a, i, u/` dominance), whereas **Test D (`Z = +7.37, p = 0.00010`)**, **Test J (`LA_DEDUP_9`: `p_perm = 0.00030, p_concept = 0.01310`; hardened `LA_VESSEL_CLEAN_8`: `0.0096 / 0.0119`, `LA_VESSEL_CLEAN_7`: `0.0030 / 0.0143`)**, **Test K (`KU-RO/KI-RO`: `Z = +3.44, p = 0.00720`)**, **Test F (`Z = +5.53, p = 0.00010`, auxiliary)**, and **Test M (`akkadian → semitic` 4/4 nulls, conditional on overlapping J/F″ inputs)** carry consonant-specific signal that survives consonant-grid permutation.
2. **Pre-linguistic anchors (`Test D`) survive trade-loanword removal:** Dropping `A-KA-NU`, `KU-NI-SU`, and `KA-DI` still leaves a ~1,860 : 1 Bayes Factor (`Z = +6.22, p = 0.00010`), and pure arithmetic (`KU-RO`, `KI-RO`) alone yields `Z = +4.59, p = 0.00640`.
3. **What remains untested:** An unmodeled extinct language family (outside Semitic, Greek, Anatolian, Egyptian abjad, Hurrian, Hattic, Sumerian, and Latin) is bounded only by the consonant-grid permutation null and the Sumerian isolate control, not by a direct language model.
