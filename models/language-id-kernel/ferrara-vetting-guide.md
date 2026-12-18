---
name: models/language-id-kernel/ferrara-vetting-guide
title: "Epigraphic & Statistical Vetting Guide for Bologna (INSCRIBE / SAPIENCE) Reviewers"
desc: "Five-command zero-LLM adversarial workbench enabling epigraphers to test, ablate, and attempt to falsify kaphtor's twelve-test Linear A suite in under two minutes."
tags: [linear-a, probabilistic-model, vetting, bologna, inscribe, sapience]
created: 2026-11-24T00:00:00Z
updated: 2026-12-17T22:21:00Z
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
```

- **What to check:** Stages K0–K1 are 100% language-free: applying Corazza, Ferrara, Montecchi, Tamburini & Valério (2021, *JAS* 125: 105214) to raw Unicode `A700` glyphs yields **`0` strict `> 1` compound-fraction violations** across `55` compound fractions (resolving `HT 27a` `JE+B = 19/20`, whereas Bennett legacy fails at `13/12 > 1`), blindly discovers `KU-RO` at rank #1 (`9` exact integer sums vs `<= 1` for any other token), and outputs the 5-item `HT 123+124a` `*308`-column (`H = A + 1/4`) conflict ledger for 3D/RTI re-reading. Stage K2 scores *only* accounting words against open dictionaries: Linear B (`TO-SO / O-PE-RO`) selects **Greek** (`Z = +2.48, p = 0.01440`; Semitic rejected `p = 0.42811`), while Linear A's deduplicated pair (`KU-RO / KI-RO`) selects **Semitic** (`Z = +3.44, p = 0.00720, ΔLL = +1.214`) and **rejects LSJ Greek (`p = 0.05439`)** (full triad `KU-RO / PO-TO-KU-RO / KI-RO` also ranks Semitic #1 at `Z = +3.22, p = 0.00500, ΔLL = +0.691`).

### Challenge 2—Inspect the Lexicon-Free Bound-Affix & Corpus-Coverage Screen (**Test I — Exploratory / Inconclusive**)

```bash
uv run --no-sync python models/language-id-kernel/morphology_i.py --n-perm 1000 --seed 20261218
```

- **What to check:** Zero dictionaries, zero semantic anchors, five Bronze Age arms in cuneiform-safe `V3` (`e→i, o→u`) with `0%` length-matched Markov FP (`c8_v3`) and `PASS:greek` on Linear B (`c12_v3`, `p_m = 0.0090`). On Linear A, Greek ranks dead last (`-0.50σ` to `-0.71σ` on votive `Za–Zg`) and Bronze Age Semitic ranks `#1` across All (`+2.95σ`), Admin (`+3.12σ`), and Votive (`+1.07σ`) full opaque-stem splits under `c12_v3`—yet restoring all `205` undamaged words with Linear A-only stem signs (`505 → 710`) adds only `+10` strict-LB-affix pairs (`107 → 117`), leaving all four `/a, i, u/` ANE families within `0.3σ` (`p_m = 0.35–0.90`, `INCONCLUSIVE`; see [[models/language-id-kernel/kernels/i-morphology|i-morphology.md]]).

### Challenge 3—Assume 20%–30% of Backward-Projected Linear B Values Are Wrong (**Test L**)

```bash
uv run --no-sync python models/language-id-kernel/homomorph_l.py --stage all --n-perm 1000 --trials 300
```

- **What to check:** Operationalizes Steele & Meißner (2017) and Salgarella (2020) backward-projection caution alongside Valério & Ferrara (2020) and Ferrara, Montecchi & Valério (2022) on CH↔LA continuity: **8/8** L1SO drops pass Test D (`p_perm <= 0.05`); **7/7** pass Test J on `p_perm <= 0.05` (`p_concept <= 0.05` on `2/7`); and at `ε = 0.2` / `ε = 0.3` random consonant-series corruption, Test D Semitic holds **`99.67%`** / **`95.67%`** rank-1 (**`90%`** / **`80%`** `p_perm <= 0.05`). On the archived 5-vowel bound-affix sensitivity helper retained for `homomorph_l.py` (distinct from Test I's `V3` five-family model above), Salgarella & Castellan's independent **SigLA word segmentation (`sigla_db.json`, `686` words / `495` types)** yields `M = +35.12, Z_M = +2.66, p_M = 0.00200`, `10/12` single-series drops pass (`drop T` #1 collapse `p_M = 0.26547`), `drop Q+Z` gives `M = +44.33, p_M = 0.00200`, and `ε = 0.2 / 0.3` holds `86% / 70%` rank-1.

### Challenge 4—Eliminate Researcher Curation and Add CC0 Sumerian + LSJ Greek (**Test J — Hardened**)

```bash
uv run --no-sync python models/language-id-kernel/auto_anchors_j.py --hardened --cap 40 --n-perm 10000 --seed 20261125
```

- **What to check:** Every headword is auto-extracted by fixed English concept regexes from open JSONL lexica (ORACC Akkadian, Hebrew, ePSD2 Sumerian `3,589` lemmas, and LSJ Greek `101,410` glosses) and tested against frequency-safe `COMMON8` consonant-grid swaps (`p_perm_common8`) and concept shuffles (`p_concept`). In the `2026-12-17` hardened audit (stripping `finished|complete|end` antonyms from `DEFICIT`, quarantining `KA-PA`, merging `BOWL ∪ JAR` into ship-free `VESSEL`, and unpooling single-language arms), **ORACC Akkadian** is the sole dual-null pass across **`LA_VESSEL_CLEAN_8`** (`29.6:1`, `0.00960 / 0.01190`), **`LA_VESSEL_CLEAN_7`** (`27.0:1`, `0.00300 / 0.01429`), and **`LA_VESSEL_CLEAN_10`** (`+ PA₃`, `28.6:1`, `0.00230 / 0.00380`), while Greek (`0.093–0.169 / 0.988–1.000`) and Sumerian (`0.053–0.125 / 0.539–0.723`) fail both nulls. Greek is the sole pass on Linear B (`LB_VESSEL_EXT9`: `318.9:1`, `0.00010 / 0.00020`; Akkadian `0.344 / 0.251`, Hebrew `0.431 / 0.465`, Sumerian `0.284 / 0.065`).

### Challenge 5—Verify Our Honest Negative Controls (**Test L4**)

```bash
uv run --no-sync python models/language-id-kernel/homomorph_l.py --stage l4 --n-perm 500
```

- **What to check:** We explicitly publish where statistical methods **fail**: (1) Tests A & B (`/a, i, u/` vowels) are non-diagnostic (`Z_perm < 0`); (2) Cretan Hieroglyphic→Linear A pictographic acrophony tests **null** (`3/20, p ≈ 0.31`, aligning with Valério & Ferrara 2020 and Ottaviano et al. 2026); (3) single-sign open-dictionary ligatures saturate the ~60-sign syllabary so heavily that **even Linear B fails Greek calibration (`Z = +0.503, p = 0.39521`)**, keeping [[models/language-id-kernel/kernels/f-acrophony|Test F]] (and its bounded equal-capacity multi-domain audit, [[models/language-id-kernel/kernel-f-sensitivity-expansion|Tests F′ & F″]]) strictly auxiliary.

---

## Calibration Gates for External Benchmarks

Before drawing conclusions from any new statistical test over Linear A (see also [kernel.knossot.org](https://kernel.knossot.org/) and [[models/language-id-kernel/corpus-profile|corpus-profile.md]]), calibrate the unmodified pipeline on **both** Greek and attested ancient Semitic controls already shipped in this repository:

1. **Mycenaean Linear B → Greek gate:** `data/share-alike/linear-b/linear_b_tokens.jsonl` (must identify Greek and reject Semitic).
2. **Attested ancient Semitic controls:**
   - **Running-text / gloss surface controls:** Ugaritic (`data/share-alike/ugaritic/eupt_tokens.jsonl`), Amarna Canaanite syllabic glosses (`data/contact/amarna_canaanite.jsonl`), and Standard Babylonian Akkadian running text (`data/share-alike/cuneiform/oracc_akkadian.jsonl`).
   - **Lexical control:** Akkadian lexicon (`data/contact/akkadian_lexicon.jsonl`).

Any form-level detector that rejects attested Ugaritic tablets, Amarna Canaanite glosses, or Akkadian (for example, by scoring surface or onomastic words against OCP-filtered citation roots, or using a permutation null whose deduplicated target-set size differs from the observed corpus) fails calibration before Linear A is ever scored.
