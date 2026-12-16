---
name: models/cretan-hieroglyphic-kernel/README
title: "Cretan Hieroglyphic Deterministic Statistical Evaluation Suite (CH-Calibrate, CH-Test I, CH-Test L3, CH-Holdout)"
desc: "Zero-LLM, seed-locked statistical evaluation suite for Cretan Hieroglyphic (CHIC + post-CHIC) reusing the 7-family bound-affix morphology ruler, size-matched n = 226 power calibration, anchor corruption curves, CHIC-to-post-CHIC out-of-sample holdout, and honest negative-control ledgers strictly from shipped kaphtor files."
tags: [cretan-hieroglyphic, probabilistic-model, morphology, readme]
created: 2026-12-03T15:50:00Z
updated: 2026-12-17T16:10:22Z
---

# Cretan Hieroglyphic Deterministic Statistical Evaluation Suite (CH-Calibrate, CH-Test I, CH-Test L3, CH-Holdout)

Using **zero LLMs** and **zero external folders**, `models/cretan-hieroglyphic-kernel/` evaluates Cretan Hieroglyphic (`data/linear-a/cretan-hieroglyphic/`, `397` inscriptions) on the exact same 7-family bound-affix morphology ruler trained by `models/language-id-kernel/morphology_i.py` (`anatolian`, `greek`, `hattic`, `hurrian`, `latin`, `semitic`, `sumerian`) strictly from shipped `kaphtor` CC BY 4.0 datasets.

Policy guardrails are enforced in code and verified by `ch_kernel.py check`:

- `policy.merge_into_linear_a: false`—Cretan Hieroglyphic records are never merged into Linear A language-ID inference.
- `policy.promotion_allowed: false`—this suite is observational verification only and never promotes speculative sign readings into `CANDIDATE` or `PROBABLE` tiers.
- `policy.exp24_status: "EXPLORATORY"`—all `Exp24` panels (`15` `PROBABLE/CANDIDATE` core signs + `9` bridge signs, among them `005` read as `za`) are segregated from the strict phonetic core (`15` vocalized CV signs; `005=ṯ` carries no vowel and stays out of it).

> *Terminology note:* The directory path `models/cretan-hieroglyphic-kernel/` and script name `ch_kernel.py` follow the sibling conventions of `models/language-id-kernel/` and `models/cypro-minoan-kernel/`; every CH channel is a deterministic frequentist/likelihood statistical evaluation rather than an SVM/Mercer kernel.

## Scoreboard (Pinned Ledger: `runs/ch-kernel-ledger.json`, `seed = 20261203`, `B = 5,000`)

| Suite Channel | Scope & Corpus | Observed (Shipped `kaphtor` Inputs) | Strict Null (`p_M` / `p_cv` / `p`) | Ceiling & Sensitivity Notes |
| --- | --- | --- | --- | --- |
| **CH-Calibrate (LB Gate)** | Full DAMOS Linear B calibration (`B = 2,000`) | **`greek` #1/7** (`M = +498.38`) | **`p_M = 0.01899`** (`PASS = true`) | Verifies the 7-family bound-affix ruler identifies Mycenaean Greek cleanly before touching CH |
| **CH-Calibrate (`n = 226` Power)** | Downsampled Linear B & Linear A matched to CH's exact non-emblem word-type count (`n = 226`, `20` draws/level, `B = 600`) | Linear B `greek`: `60–80%` rank-1 win, `10–30%` at `p_M ≤ 0.05` (`TOP_12` `10%`, `TOP_20` `20%`, `TOP_24` `30%`, `ALL_100%` `15%`). Linear A `semitic`: `40–90%` win, `5–45%` at `p_M ≤ 0.05` (`TOP_12` `5%`, `TOP_20` `15%`, `TOP_24` `20%`, `ALL_100%` `45%`) | Median `p_M`: LB `0.1256–0.2787`; LA `0.0682–0.2329` | Mathematically bounds what any single CH Test I run can prove at `n = 226` types and `12–24` anchored signs |
| **CH-Test I (View A)** | Zero phonetic values: exact stem-containment & `≥4`-sign alternation pairs on opaque CH sign IDs (`n = 226` all; `n = 134` clay) | All CH: `24` transitions (`10` pre, `14` suf → **`pre_rate = 0.4167`**). Top raw affixes: prefix `042`; suffixes `031`, then `049`, `070` | Phonetics-free typological polarity band | Sits between `semitic (0.3929)` and `sumerian (0.4915)`, above `anatolian (0.3902)` / `hattic (0.3837)` / `greek (0.3547)` / `hurrian (0.3211)` / `latin (0.2935)` |
| **CH-Test I (Views B & C)** | Strict 100%-readable CH words (`B = 5,000`) | View B (`15`-sign core, `13` types, `2` transitions): `hurrian` vs. `semitic` tie (`ΔLL = 0.002`). View C (`Exp24` `EXPLORATORY`, `41` types, `3` transitions): `semitic` `#1/7` (`M = +0.790`) | View B underpowered; View C `p_M = 0.09098`, `p_cv = 0.38412` | Only `13–41` CH words are 100% covered by `15–24` signs; strict word filtering drops >82% of raw transitions |
| **CH-Test I (View D, Strict Core)** | All `24` phonetics-free CH transitions + `15`-sign core projected bound affixes (`3/10` pre, `6/14` suf mapped; `B = 5,000`) | **`semitic` #1/7** (`M = +3.43` over `hurrian`) | `semitic` `#1/7` (`p_M = 0.01220`, `p_cv = 0.06759`) | Shipped `kaphtor` Semitic arm (OSHB Hebrew + Biblical Aramaic + Ugaritic EUPT + ORACC Akkadian); on the corpus of `279` types, adding wider late/non-Bronze-Age Semitic corpora softened `M` while keeping `semitic` `#1/7` |
| **CH-Test I (View D, `Exp24` Exploratory)** | All `24` raw CH transitions + `Exp24` projected bound affixes (`5/10` pre, `7/14` suf mapped; `B = 5,000`) | **`semitic` #1/7** (`M = +7.85` over `hurrian`); Clay-only `Exp24` (`n = 134`, `8` transitions): underpowered (`sumerian` `#1` by `M = +1.11` over `semitic`, `p_M = 0.08698`) | All CH `Exp24`: `semitic` `#1/7` (`p_M = 0.00720`) | Strictly tagged **`EXPLORATORY`** because `Exp24` includes speculative bridge signs |
| **CH-Test L3 (Corruption Curve)** | Random sign-value corruption (`0% / 10% / 20% / 30%`, `60` draws/level; backoff-smoothed PMI `k = 5.0`) | Strict `15`-sign core: LA bigram `z` **`+2.73 → +1.36 → +1.02 → +0.69`**, `M` **`+3.43 → +1.94 → +1.41 → +1.56`** (win `100% → 81.7% → 73.3% → 73.3%`; exact hits `3.00 → 2.35 → 2.15 → 2.00`). `Exp24` (`24` signs): LA bigram `z` **`+5.22 → +3.96 → +2.25 → +1.67`** (hits `5.00 → 4.60 → 3.78 → 3.90`; `M` **`+7.85 → +6.94 → +4.37 → +3.64`**) | Monotonic degradation across bigram `z`, the strict core's exact hits and `Exp24` `M`; `Exp24`'s exact hits fall to `20%` and then level off; the strict core's win rate and `M` fall to `20%` and then level off | Confirms signal tracks specific CH-to-LA sign assignments rather than marginal sign frequency |
| **CH-Holdout (`CHIC → Post-CHIC`)** | Freeze polarity & `Exp24` LA bigram model on `CHIC-331` (`n = 202`), test on `Post-CHIC` (`n = 33` total; `n = 24` strictly unseen excluding `9` overlapping types; `B = 1,000`) | Full `Post-CHIC` (`n = 33`): PMI `-0.5221` vs. null `-3.6281` (`1/6` hits); strictly unseen (`n = 24`): PMI `-0.9189` vs. `-3.6668` (`0/3` hits); `7/33 (21.2%)` end in a `CHIC` top-5 suffix (`4/33 = 12.1%` prefix) | Full `n = 33`: **`z = +2.16, p = 0.0090`**; strictly unseen `n = 24`: `z = +1.60, p = 0.0589` | Positive out-of-sample replication across post-1996 finds (Petras archive & cemetery seals, Vrysinas, Palaikastro Seal 484, Myrtos-Pyrgos `CMS II.6 no. 230`, CMS) on the full set; the strictly unseen `24` types fall short of `p = 0.05`; note `Exp24` is a fixed global exploratory map rather than re-estimated strictly on `CHIC-331` |

## Methodological & Epigraphic Controls

1. **Non-emblem parsing (`parse_ch_words`, `load_ch_split`):** Extracts undamaged `≥2`-sign syllabic sequences (`CH 001..096`) from `data/linear-a/cretan-hieroglyphic/cretan_hieroglyphic_inscriptions.json`, excluding `ARCHANES_FORMULA`, `ARKALOCHORI_AXE`, records flagged `default_stats_excluded`, and the three high-frequency seal emblems (`044-049`, `044-005`, `046-044`), yielding exactly `226` non-emblem word types (`134` clay-archive, `202` `CHIC`, `33` `post_chic`). A group with a break, a doubt, a lost sign (`•`) or a sign outside the CH numbering (`*566`) gives no word: no word is joined across a gap. Signs CHIC prints in italics, as doubtful (CHIC, p. 61; `cretan_hieroglyphic_chic_italics.json`, `219` signs on `160` faces), count as doubts: their groups give no word, and `53` CHIC word types leave the corpus. Any one witness read in full keeps a type, so `019-095-052` stands on CHIC_203 β, where CHIC prints `095` upright. The run stops on a layer sign that is not on its face, a bare number its face holds more than once, or a sign given twice, so the layer cannot mark the wrong sign. `run --keep-doubtful` reads those signs as certain (`279` types) and records `chic_doubtful_signs: "read_as_certain"` in the ledger's policy.
2. **Reading order:** Every group is read rightward, as CHIC prints it. By CHIC's marks (p. 63), `143` faces are `><`, to be read either way beginning with a sign at one end (`direction: "either_way"`); `16` are `0`, to be begun at any sign, or at the sign after an initial `X` (three of them: CHIC_132 a, CHIC_186 α, CHIC_192 α), and read either way (`direction: "ring"`); `10` are `>?`, rightward only likely (`direction: "uncertain"`). Reading every order these marks admit would need a null that permutes in the same way, a new test design that waits on a signed pre-registration.
3. **Zero-phonetics polarity before phonetic projection:** `extract_raw_ch_affix_pairs` mirrors `morphology_i.extract_bound_affixes` identically on raw numeric CH sign IDs (`001..096`), guaranteeing that the `24` stem-containment and `≥4`-sign alternation pairs cannot be biased by any sign-value table.
4. **Semitic arm sensitivity:** On shipped `kaphtor` inputs (`oshb_words.jsonl` [Hebrew + Biblical Aramaic], `eupt_tokens.jsonl`, `oracc_akkadian.jsonl`), the strict `15`-sign core View D reaches `M = +3.426, p_M = 0.01220` (`p_cv = 0.06759`). Because `CH-Calibrate` proves that `n = 226` with `15` signs is structurally power-limited—and, on the corpus of `279` types, adding wider post-Bronze-Age Semitic corpora (Syriac, Arabic, Ge'ez) plus Urartian softened the core margin while preserving `semitic` `#1/7`—neither the strict core nor `Exp24` is treated as a standalone decipherment proof.
5. **Honest negative controls (`honest_negative_controls` in the ledger):** Every ledger includes a recorded audit metadata table of six prior documented nulls and saturation ceilings (surfaced alongside positive results rather than re-executed live inside `ch_kernel.py`): `CH→LA` pictographic acrophony (`3/20`, `p ~ 0.31`), unvalued-sign bigram-LLO domino saturation (`0/25` pass `p_MC < 0.05`), 4-family coarse consonant-grid sweep (`0` pass), underconstrained CH fraction linear solver, cross-palace simulated annealing stop-gate (`Linear B` Pylos→Knossos `FDR 90.5%`), and underpowered Protopalatial Linear A stratigraphy (`n = 38`, `p = 0.26–1.00`).

## Opt-In Sensitivity Guardrails (100% Backward-Compatible)

Without the three flags below, `ch_kernel.py run` writes the same ledger, section for section, as before them. The pinned ledger is run with `--role-gate --small-corpus-guard` and so carries `ch_role_gate` and `ch_small_corpus_guard` beside the default sections. Both guards read words as `load_ch_split` does: a group with a sign CHIC prints in italics gives no word, and `--keep-doubtful` reads those signs as certain in the guards too.

- **`CH-RoleGate` (`--role-gate`):** Evaluates View A polarity and View D bound-affix projections under (a) full Poursat-8 seal-formula stripping (`219` types, `17` transitions, phonetics-free `pre_rate = 0.4118` against `0.4167`; the strict-core View D tips to `hurrian` by `ΔLL = 0.197` once `-031` formula suffixes are stripped, while `Exp24` keeps `semitic` `#1/7` at `M = +1.73`, `p_M = 0.08691`), (b) `#271` trial-seal exclusion (`225` types, `24` transitions—zero leverage on View A or View D), (c) Civitillo (2023) support-class slices (`Petschaft` vs. `Prism` vs. `Clay`), and (d) Santamaría (2025) Readability `4–5` vs. `1–2` slices when `cretan_hieroglyphic_objects.json` is present (falling back gracefully when absent). Both come from the shipped `cretan_hieroglyphic_objects.json`: the support slices hold `15` Petschaft, `83` prism and `135` clay word types, and in both readability slices (`49` types with `4` transitions at readability `4–5`, `19` types with `3` transitions at `1–2`) View D ranks `latin` first and `semitic` second (`M = −0.48` and `−0.77`).
- **`CH-SmallCorpusGuard` (`--small-corpus-guard`):** Runs (a) a Corazza (2024) Zipf-tail `n >= 5` sign-frequency capped ablation (`43/82` signs, `162/226` word types, `22` transitions—strict-core View D remains `semitic` `#1/7`, `M = +3.52`, `p_M = 0.02198`, confirming the morphological signal is not driven by Zipf-tail hapax signs), and (b) exact Hong (2013) DFT Poisson-binomial null calibration (cross-checked against exact $O(n^2)$ DP to `<1e-12`) on pattern-matched CH↔Linear A word overlap (`exp14` strict core `3/13` vs. `E = 0.51`, `p = 0.0113`; `Exp24` `EXPLORATORY` `5/41` vs. `E = 1.34`, `p = 0.00918`).
- **`--la-anchor-tier {all,df_t1,df_t1_t2}`:** Read-only sensitivity filter stratifying CH↔LA bridge anchors by Del Freo (2023, *Incunabula Graeca* 108, Fig. 6) homophony tiers (`all` default preserves baseline output bit-for-bit; `df_t1` retains `4` strict-core / `9` `Exp24` signs; `df_t1_t2` retains `9` strict-core / `17` `Exp24` signs—`semitic` remains `#1/7` in View D across both slices while margins soften predictably under severe anchor reduction). The tiers come from `del_freo_2023_la_tier` in the shipped `cretan_hieroglyphic_ch_la_correspondences.json`, and retain the same signs as the Fig. 6 syllable table the kernel falls back on.

## Quick Reproduction (Fresh Clone, Zero External Folders)

```bash
# 1. Verify all 12 shipped input SHA-256 hashes, policy flags, and Linear B gate
PYTHONDONTWRITEBYTECODE=1 python3 models/cretan-hieroglyphic-kernel/ch_kernel.py check \
  --ledger models/cretan-hieroglyphic-kernel/runs/ch-kernel-ledger.json

# 2. Run unit tests + CI guard tests
PYTHONDONTWRITEBYTECODE=1 uv run --no-sync python -m pytest -q \
  models/cretan-hieroglyphic-kernel/tests/ \
  tests/linear_a/test_cretan_hieroglyphic_kernel.py

# 3. Re-run the full deterministic suite from scratch (seed = 20261203, ~22s)
PYTHONDONTWRITEBYTECODE=1 python3 models/cretan-hieroglyphic-kernel/ch_kernel.py run \
  --seed 20261203 --perms 5000 --lb-perms 2000 --power-draws 20 --power-perms 600 \
  --l3-draws 60 --holdout-perms 1000 --role-gate --small-corpus-guard \
  --out models/cretan-hieroglyphic-kernel/runs/ch-kernel-ledger.json

# 4. Run with opt-in sensitivity guardrails and Del Freo anchor stratification
PYTHONDONTWRITEBYTECODE=1 python3 models/cretan-hieroglyphic-kernel/ch_kernel.py run \
  --seed 20261203 --role-gate --small-corpus-guard --la-anchor-tier df_t1_t2
```
