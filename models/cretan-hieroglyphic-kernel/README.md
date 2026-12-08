---
name: models/cretan-hieroglyphic-kernel/README
title: "Cretan Hieroglyphic Deterministic Statistical Evaluation Suite (CH-Calibrate, CH-Test I, CH-Test L3, CH-Holdout)"
desc: "Zero-LLM, seed-locked statistical evaluation suite for Cretan Hieroglyphic (CHIC + post-CHIC) reusing the 7-family bound-affix morphology ruler, size-matched n = 279 power calibration, anchor corruption curves, CHIC-to-post-CHIC out-of-sample holdout, and honest negative-control ledgers strictly from shipped kaphtor files."
tags: [cretan-hieroglyphic, probabilistic-model, morphology, readme]
created: 2026-12-03T15:50:00Z
updated: 2026-12-16T17:26:26Z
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
| **CH-Calibrate (`n = 279` Power)** | Downsampled Linear B & Linear A matched to CH's exact non-emblem word-type count (`n = 279`, `20` draws/level, `B = 600`) | Linear B `greek`: `65–95%` rank-1 win, `0–30%` at `p_M ≤ 0.05` (`TOP_12` `0%`, `TOP_20` `15%`, `TOP_24` `30%`, `ALL_100%` `30%`). Linear A `semitic`: `70–90%` win, `30–55%` at `p_M ≤ 0.05` (`TOP_12` `30%`, `TOP_20` `35%`, `TOP_24` `30%`, `ALL_100%` `55%`) | Median `p_M`: LB `0.1356–0.2288`; LA `0.0291–0.1498` | Mathematically bounds what any single CH Test I run can prove at `n = 279` types and `12–24` anchored signs |
| **CH-Test I (View A)** | Zero phonetic values: exact stem-containment & `≥4`-sign alternation pairs on opaque CH sign IDs (`n = 279` all; `n = 164` clay) | All CH: `28` transitions (`10` pre, `18` suf → **`pre_rate = 0.3571`**). Top raw affixes: prefix `042`; suffixes `031`, then `009`, `049`, `070` | Phonetics-free typological polarity band | Sits between `greek (0.3547)` and `hattic (0.3837)`, above `hurrian (0.3211)` / `latin (0.2935)`, below `anatolian (0.3902)` / `semitic (0.3929)` / `sumerian (0.4915)` |
| **CH-Test I (Views B & C)** | Strict 100%-readable CH words (`B = 5,000`) | View B (`15`-sign core, `18` types, `2` transitions): `hurrian` vs. `semitic` tie (`ΔLL = 0.002`). View C (`Exp24` `EXPLORATORY`, `49` types, `3` transitions): `semitic` `#1/7` (`M = +0.790`) | View B underpowered; View C `p_M = 0.09098`, `p_cv = 0.38412` | Only `18–49` CH words are 100% covered by `15–24` signs; strict word filtering drops >82% of raw transitions |
| **CH-Test I (View D, Strict Core)** | All `28` phonetics-free CH transitions + `15`-sign core projected bound affixes (`3/10` pre, `7/19` suf mapped; `B = 5,000`) | **`semitic` #1/7** (`M = +3.46` over `hurrian`) | `semitic` `#1/7` (`p_M = 0.03599`, `p_cv = 0.02779`) | Shipped `kaphtor` Semitic arm (OSHB Hebrew + Biblical Aramaic + Ugaritic EUPT + ORACC Akkadian); adding wider late/non-Bronze-Age Semitic corpora softens `M` while keeping `semitic` `#1/7` |
| **CH-Test I (View D, `Exp24` Exploratory)** | All `28` raw CH transitions + `Exp24` projected bound affixes (`5/10` pre, `9/19` suf mapped; `B = 5,000`) | **`semitic` #1/7** (`M = +9.53` over `latin`); Clay-only `Exp24` (`n = 164`, `9` transitions): underpowered (`sumerian` `#1` by `M = +0.93` over `semitic`, `p_M = 0.17477`) | All CH `Exp24`: `semitic` `#1/7` (`p_M = 0.00280`) | Strictly tagged **`EXPLORATORY`** because `Exp24` includes speculative bridge signs |
| **CH-Test L3 (Corruption Curve)** | Random sign-value corruption (`0% / 10% / 20% / 30%`, `60` draws/level; backoff-smoothed PMI `k = 5.0`) | Strict `15`-sign core: LA bigram `z` **`+2.72 → +1.17 → +0.85 → +0.29`**, `M` **`+3.46 → +2.30 → +1.82 → +1.90`** (win `100% → 83.3% → 80.0% → 76.7%`; exact hits `4.00 → 3.08 → 2.87 → 2.53`). `Exp24` (`24` signs): LA bigram `z` **`+5.49 → +4.15 → +2.27 → +1.71`** (hits `7.00 → 6.38 → 4.80 → 4.98`; `M` **`+9.53 → +7.84 → +4.96 → +4.11`**) | Monotonic degradation across bigram `z`, the strict core's exact hits and `Exp24` `M`; `Exp24`'s exact hits fall to `20%` and then level off; the strict core's win rate falls at every level, and its `M` falls to `20%` and then levels off | Confirms signal tracks specific CH-to-LA sign assignments rather than marginal sign frequency |
| **CH-Holdout (`CHIC → Post-CHIC`)** | Freeze polarity & `Exp24` LA bigram model on `CHIC-331` (`n = 255`), test on `Post-CHIC` (`n = 33` total; `n = 24` strictly unseen excluding `9` overlapping types; `B = 1,000`) | Full `Post-CHIC` (`n = 33`): PMI `-0.5221` vs. null `-3.6281` (`1/6` hits); strictly unseen (`n = 24`): PMI `-0.9189` vs. `-3.6668` (`0/3` hits); `7/33 (21.2%)` end in a `CHIC` top-5 suffix (`4/33 = 12.1%` prefix) | Full `n = 33`: **`z = +2.16, p = 0.0090`**; strictly unseen `n = 24`: `z = +1.60, p = 0.0589` | Positive out-of-sample replication across post-1996 finds (Petras archive & cemetery seals, Vrysinas, Palaikastro Seal 484, Myrtos-Pyrgos `CMS II.6 no. 230`, CMS) on the full set; the strictly unseen `24` types fall short of `p = 0.05`; note `Exp24` is a fixed global exploratory map rather than re-estimated strictly on `CHIC-331` |

## Methodological & Epigraphic Controls

1. **Non-emblem parsing (`parse_ch_words`, `load_ch_split`):** Extracts undamaged `≥2`-sign syllabic sequences (`CH 001..096`) from `data/linear-a/cretan-hieroglyphic/cretan_hieroglyphic_inscriptions.json`, excluding `ARCHANES_FORMULA`, `ARKALOCHORI_AXE`, records flagged `default_stats_excluded`, and the three high-frequency seal emblems (`044-049`, `044-005`, `046-044`), yielding exactly `279` non-emblem word types (`164` clay-archive, `255` `CHIC`, `33` `post_chic`). A group with a break, a doubt, a lost sign (`•`) or a sign outside the CH numbering (`*566`) gives no word: no word is joined across a gap.
2. **Zero-phonetics polarity before phonetic projection:** `extract_raw_ch_affix_pairs` mirrors `morphology_i.extract_bound_affixes` identically on raw numeric CH sign IDs (`001..096`), guaranteeing that the `28` stem-containment and `≥4`-sign alternation pairs cannot be biased by any sign-value table.
3. **Semitic arm sensitivity:** On shipped `kaphtor` inputs (`oshb_words.jsonl` [Hebrew + Biblical Aramaic], `eupt_tokens.jsonl`, `oracc_akkadian.jsonl`), the strict `15`-sign core View D reaches `M = +3.460, p_M = 0.03599` (`p_cv = 0.02779`). Because `CH-Calibrate` proves that `n = 279` with `15` signs is structurally power-limited—and adding wider post-Bronze-Age Semitic corpora (Syriac, Arabic, Ge'ez) plus Urartian softens the core margin while preserving `semitic` `#1/7`—neither the strict core nor `Exp24` is treated as a standalone decipherment proof.
4. **Honest negative controls (`honest_negative_controls` in the ledger):** Every ledger includes a recorded audit metadata table of six prior documented nulls and saturation ceilings (surfaced alongside positive results rather than re-executed live inside `ch_kernel.py`): `CH→LA` pictographic acrophony (`3/20`, `p ~ 0.31`), unvalued-sign bigram-LLO domino saturation (`0/25` pass `p_MC < 0.05`), 4-family coarse consonant-grid sweep (`0` pass), underconstrained CH fraction linear solver, cross-palace simulated annealing stop-gate (`Linear B` Pylos→Knossos `FDR 90.5%`), and underpowered Protopalatial Linear A stratigraphy (`n = 38`, `p = 0.26–1.00`).

## Quick Reproduction (Fresh Clone, Zero External Folders)

```bash
# 1. Verify all 11 shipped input SHA-256 hashes, policy flags, and Linear B gate
PYTHONDONTWRITEBYTECODE=1 python3 models/cretan-hieroglyphic-kernel/ch_kernel.py check \
  --ledger models/cretan-hieroglyphic-kernel/runs/ch-kernel-ledger.json

# 2. Run unit tests + CI guard tests
PYTHONDONTWRITEBYTECODE=1 uv run --no-sync python -m pytest -q \
  models/cretan-hieroglyphic-kernel/tests/ \
  tests/linear_a/test_cretan_hieroglyphic_kernel.py

# 3. Re-run the full deterministic suite from scratch (seed = 20261203, ~22s)
PYTHONDONTWRITEBYTECODE=1 python3 models/cretan-hieroglyphic-kernel/ch_kernel.py run \
  --seed 20261203 --perms 5000 --lb-perms 2000 --power-draws 20 --power-perms 600 \
  --l3-draws 60 --holdout-perms 1000 \
  --out models/cretan-hieroglyphic-kernel/runs/ch-kernel-ledger.json
```
