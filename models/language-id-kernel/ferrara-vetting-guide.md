---
name: models/language-id-kernel/ferrara-vetting-guide
title: "Epigraphic & Statistical Vetting Guide for Bologna (INSCRIBE / SAPIENCE) Reviewers"
desc: "Five-command zero-LLM adversarial workbench enabling epigraphers to test, ablate, and attempt to falsify kaphtor's thirteen-test Linear A suite in under two minutes."
tags: [linear-a, probabilistic-model, vetting, bologna, inscribe, sapience]
created: 2026-11-24T00:00:00Z
updated: 2027-01-02T15:42:35Z
---

# Epigraphic & Statistical Vetting Guide for Bologna (INSCRIBE / SAPIENCE) Reviewers

[[models/language-id-kernel/_index|..]]

***

**Purpose:** A five-command, zero-LLM adversarial workbench designed so epigraphers and computational linguists—including reviewers from the Bologna INSCRIBE and SAPIENCE projects—can attempt to **falsify** `kaphtor`'s Linear A language-identification signal in under two minutes, using strict Linear B values only (`*301`, `AB79`, `*314`, `*21F` excluded) and real Mycenaean Linear B (`DAMOS`) calibration gates.

---

## Five Challenges ("Try to Break It")

### Challenge 1—Strip Every Cult Text, Vessel, and Grain Word: Run Strictly on Corazza et al. (2021) Fractions (**Test K**)

```bash
uv run --no-sync python models/language-id-kernel/fractions_k.py --no-lid
uv run --no-sync python models/language-id-kernel/fractions_k.py --autopsy-conflicts
uv run --no-sync python models/language-id-kernel/fractions_k.py --n-perm 5000
uv run --no-sync python models/language-id-kernel/fractions_k.py --predict
uv run --no-sync python models/language-id-kernel/fractions_k.py --direct-margin
```

- **What to check:** Stages K0–K1 are 100% language-free: applying Corazza, Ferrara, Montecchi, Tamburini & Valério (2021, *JAS* 125: 105214) to raw Unicode `A700` glyphs yields **`0` strict `> 1` compound-fraction violations** across `55` compound fractions (resolving `HT 27a` `JE+B = 19/20`, whereas Bennett legacy fails at `13/12 > 1`), blindly discovers `KU-RO` at rank #1 (`9` exact integer sums vs `<= 1` for any other token), and outputs the 5-item `HT 123+124a` `*308`-column (`H = A + 1/4`) conflict ledger for 3D/RTI re-reading. Stage K2 scores *only* accounting words against open dictionaries: Linear B (`TO-SO / O-PE-RO`) selects **Greek** (`Z = +2.35, p = 0.02200`; Semitic rejected `p = 0.41712`), while Linear A's deduplicated pair (`KU-RO / KI-RO`) selects **Semitic** (`Z = +3.31, p = 0.00720, ΔLL = +0.979`), with LSJ Greek just above the threshold (`p = 0.05439`) (full triad `KU-RO / PO-TO-KU-RO / KI-RO` also ranks Semitic #1 at `Z = +3.06, p = 0.00540, ΔLL = +0.456`).

[Test K’s prediction check](kernels/k-fractions.md) holds out whole objects. Seven of 18 eligible KU-RO entries match the predicted sum. Four distinguish addition from counting. The direct language comparison stops at the failed Linear B control. The dictionary comparison above assumes both accounting meanings.

### Challenge 2—Inspect the Lexicon-Free Bound-Affix & Corpus-Coverage Screen (**Test I—Exploratory / Inconclusive**)

```bash
uv run --no-sync python models/language-id-kernel/morphology_i.py --n-perm 1000 --seed 20261218 --diagnostics
uv run --no-sync python models/language-id-kernel/morphology_i.py --predict --n-perm 9999 --seed 20261218
```

- **What to check:** Zero dictionaries, zero semantic anchors, five Bronze Age arms in cuneiform-safe `V3` (`e→i, o→u`, cleanly omitting `{J, W, Q, Z}` under `c8_v3`) with stable-hash capping (`PASS:greek` on Linear B and `PASS:semitic_ba` on Bronze Age Semitic dev in both `c8_v3` and `c12_v3`; `0/20` Semitic FP on exact length-histogram Markov controls). Across Linear A's `409/505 = 81.0%` strict-sample hapax corpus (`101` distinct relations; `91` `c8_v3` / `107` `c12_v3` obs), Greek ranks last on votives (`-0.54σ`), and Bronze Age Semitic ranks `#1` on votives (`+1.21σ` / `+1.23σ` `c12_v3`) and full `c12_v3` All (`+3.06σ` opaque)—yet restoring all `205` undamaged words with Linear A-only stem signs (`505 → 710`) adds only `+10` strict-LB-affix observations (`107 → 117`), leaving all splits `INCONCLUSIVE` (`p_m = 0.131–0.999`, reflecting `10%–25%` dual-gate power even for genuine BA Semitic at `n = 505`, and a `97.3%` Akkadian-weighted `semitic_ba` arm; see [[models/language-id-kernel/kernels/i-morphology|i-morphology.md]]).

[Test I’s prediction check](kernels/i-morphology.md) uses catalogue sites. With 48 of 101 pairs sharing a site, the matched p is .013 and Holm gives .065. Compare edges (44/92) with interiors (21/43). Inspect the 73 predictions made without linked spellings or documents. The edge model loses 0.241 nats per decision against spelling alone and misses the Hebrew, Bronze Age Semitic and Greek controls.

### Challenge 3—Assume 20%–30% of Backward-Projected Linear B Values Are Wrong (**Test L**)

```bash
uv run --no-sync python models/language-id-kernel/homomorph_l.py --stage all --n-perm 1000 --trials 300
```

- **What to check:** Operationalizes Steele & Meißner (2017) and Salgarella (2020) backward-projection caution alongside Valério & Ferrara (2020) and Ferrara, Montecchi & Valério (2022) on CH↔LA continuity: **8/8** L1SO drops pass Test D (`p_perm <= 0.05`); **7/7** pass Test J on `p_perm <= 0.05` (`p_concept <= 0.05` on `3/7`); and at `ε = 0.2` / `ε = 0.3` random consonant-series corruption, Test D Semitic holds **`100%`** / **`98.67%`** rank-1 (**`92%`** / **`83%`** `p_perm <= 0.05`). On the archived 5-vowel bound-affix sensitivity helper retained for `homomorph_l.py` (distinct from Test I's `V3` five-family model above), Salgarella & Castellan's independent **SigLA word segmentation (`sigla_db.json`, `686` words / `495` types)** yields `M = +35.12, Z_M = +2.66, p_M = 0.00200`, `10/12` single-series drops pass (`drop T` #1 collapse `p_M = 0.26347`), `drop Q+Z` gives `M = +44.11, p_M = 0.00200`, and `ε = 0.2 / 0.3` holds `86% / 70%` rank-1.

### Challenge 4—Eliminate Researcher Curation Across Six Open Families (**Test J—Hardened & Six-Family**)

```bash
uv run --no-sync python models/language-id-kernel/auto_anchors_j.py --hardened --cap 40 --n-perm 10000 --seed 20261125
uv run --no-sync python models/language-id-kernel/auto_anchors_j.py --six-family
```

- **What to check:** Every headword is auto-extracted by fixed concept regexes from shipped open lexica (ORACC Akkadian, 2nd-millennium Bronze Age Semitic `3,984` lemmas, Hebrew, LSJ Greek `101,410` glosses, open Anatolian, ORACC Hurrian, ePSD2 Sumerian `3,589` lemmas, and Wiktionary Egyptian abjad `5,459` entries) and tested against frequency-safe `COMMON8` consonant-grid swaps (`p_perm_common8`) and exact concept shuffles (`p_concept`). In the `2026-12-17` hardened audit (`--hardened`) and `2026-12-20` exact `40,320`-draw six-family audit (`--six-family`, running `cap = 40` and uncapped side-by-side), **Greek** uniquely passes the Linear B gate (uncapped `LB_VESSEL_EXT9`: `p_c8 = 0.000025`, `p_slot = 0.000011`, `3` literal matches `TO-SO`, `O-PE-RO`, `SI-TO`; all five rival families fail), while on Linear A **ORACC Akkadian** is the sole dual-null pass across all five tiers (`LA_VESSEL_CLEAN_7/8/10` and `LA_DEDUP_9/12`, `p_c8 = 0.00035–0.00856`, `p_slot = 0.00247–0.01429`), **Bronze Age Semitic** leads log-likelihood on all five tiers (`p_c8 = 0.00010–0.00154`, dual-null on `LA_DEDUP_9/12`), and all five non-Semitic rivals (`Greek`, `Anatolian`, `Egyptian abjad`, `Hurrian`, `Sumerian`) fail at `p_slot = 0.352–0.986`.

### Challenge 5—Verify Our Honest Negative Controls (**Test L4**)

```bash
uv run --no-sync python models/language-id-kernel/homomorph_l.py --stage l4 --n-perm 500
```

- **What to check:** We explicitly publish where statistical methods **fail**: (1) Tests A & B (`/a, i, u/` vowels) are non-diagnostic (`p_perm = 0.0995` and `0.2697`); (2) Cretan Hieroglyphic→Linear A pictographic acrophony tests **null** (`3/20, p ≈ 0.31`, aligning with Valério & Ferrara 2020 and Ottaviano et al. 2026); (3) single-sign open-dictionary ligatures saturate the ~60-sign syllabary so heavily that **even Linear B fails Greek calibration (`Z = +0.503, p = 0.39521`)**, keeping [[models/language-id-kernel/kernels/f-acrophony|Test F]] (and its bounded equal-capacity multi-domain audit, [[models/language-id-kernel/kernel-f-sensitivity-expansion|Tests F′ & F″]]) strictly auxiliary.

---

## Calibration Gates for External Benchmarks

Before drawing conclusions from any new statistical test over Linear A (see also [kernel.knossot.org](https://kernel.knossot.org/) and [[models/language-id-kernel/corpus-profile|corpus-profile.md]]), calibrate the unmodified pipeline on **both** Greek and attested ancient Semitic controls already shipped in this repository:

1. **Mycenaean Linear B → Greek gate:** `data/share-alike/linear-b/linear_b_tokens.jsonl` (must identify Greek and reject Semitic).
2. **Attested ancient Semitic controls:**
   - **Running-text / gloss surface controls:** Ugaritic (`data/share-alike/ugaritic/eupt_tokens.jsonl`), Amarna Canaanite syllabic glosses (`data/contact/amarna_canaanite.jsonl`), and Standard Babylonian Akkadian running text (`data/share-alike/cuneiform/oracc_akkadian.jsonl`).
   - **Lexical control:** Akkadian lexicon (`data/contact/akkadian_lexicon.jsonl`).

Any form-level detector that rejects attested Ugaritic tablets, Amarna Canaanite glosses, or Akkadian (for example, by scoring surface or onomastic words against OCP-filtered citation roots, or using a permutation null whose deduplicated target-set size differs from the observed corpus) fails calibration before Linear A is ever scored.
