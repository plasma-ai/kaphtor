---
name: models/cretan-hieroglyphic-kernel/README
title: "Cretan Hieroglyphic Deterministic Statistical Evaluation Suite (CH-Calibrate, CH-Test I, CH-Test L3, CH-Holdout)"
desc: "Zero-LLM, seed-locked statistical evaluation suite for Cretan Hieroglyphic (CHIC + post-CHIC) reusing the 7-family bound-affix morphology ruler, size-matched n = 281 power calibration, anchor corruption curves, CHIC-to-post-CHIC out-of-sample holdout, and honest negative-control ledgers strictly from shipped kaphtor files."
tags: [cretan-hieroglyphic, probabilistic-model, morphology, readme]
created: 2026-12-03T15:50:00Z
updated: 2026-12-03T15:55:00Z
---

# Cretan Hieroglyphic Deterministic Statistical Evaluation Suite (CH-Calibrate, CH-Test I, CH-Test L3, CH-Holdout)

Using **zero LLMs** and **zero external folders**, `models/cretan-hieroglyphic-kernel/` evaluates Cretan Hieroglyphic (`data/linear-a/cretan-hieroglyphic/`) on the exact same 7-family bound-affix morphology ruler trained by `models/language-id-kernel/morphology_i.py` (`anatolian`, `greek`, `hattic`, `hurrian`, `latin`, `semitic`, `sumerian`) strictly from shipped `kaphtor` CC BY 4.0 datasets.

Policy guardrails are enforced in code and verified by `ch_kernel.py check`:

- `policy.merge_into_linear_a: false`—Cretan Hieroglyphic records are never merged into Linear A language-ID inference.
- `policy.promotion_allowed: false`—this suite is observational verification only and never promotes speculative sign readings into `CANDIDATE` or `PROBABLE` tiers.
- `policy.exp24_status: "EXPLORATORY"`—all `Exp24` panels (`13` `PROBABLE/CANDIDATE` core signs + `10` speculative bridge signs) are segregated from the strict `Expanded-14` core (`13` vocalized CV signs).

> *Terminology note:* The directory path `models/cretan-hieroglyphic-kernel/` and script name `ch_kernel.py` follow the sibling conventions of `models/language-id-kernel/` and `models/cypro-minoan-kernel/`; every CH channel is a deterministic frequentist/likelihood statistical evaluation rather than an SVM/Mercer kernel.

## Scoreboard (Pinned Ledger: `runs/ch-kernel-2026-12-03.json`, `seed = 20261203`, `B = 5,000`)

| Suite Channel | Scope & Corpus | Observed (Shipped `kaphtor` Inputs) | Strict Null (`p_M` / `p_cv` / `p`) | Ceiling & Sensitivity Notes |
| --- | --- | --- | --- | --- |
| **CH-Calibrate (LB Gate)** | Full DAMOS Linear B calibration (`B = 2,000`) | **`greek` #1/7** (`M = +498.38`) | **`p_M = 0.01899`** (`PASS = true`) | Verifies the 7-family bound-affix ruler identifies Mycenaean Greek cleanly before touching CH |
| **CH-Calibrate (`n = 281` Power)** | Downsampled Linear B & Linear A matched to CH's exact non-emblem word-type count (`n = 281`, `20` draws/level, `B = 600`) | Linear B `greek`: `75–95%` rank-1 win, `0–30%` at `p_M ≤ 0.05` (`TOP_12` `0%`, `TOP_20` `5%`, `TOP_24` `30%`, `ALL_100%` `30%`). Linear A `semitic`: `50–90%` win, `15–60%` at `p_M ≤ 0.05` (`TOP_12` `20%`, `TOP_20` `15%`, `TOP_24` `45%`, `ALL_100%` `60%`) | Median `p_M`: LB `0.0865–0.2446`; LA `0.0283–0.1498` | Mathematically bounds what any single CH Test I run can prove at `n = 281` types and `13–23` anchored signs |
| **CH-Test I (View A)** | Zero phonetic values: exact stem-containment & `≥4`-sign alternation pairs on opaque CH sign IDs (`n = 281` all; `n = 171` clay) | All CH: `27` transitions (`10` pre, `17` suf → **`pre_rate = 0.3704`**); Clay: `11` transitions (`5` pre, `6` suf → `pre_rate = 0.4545`). Top raw affixes: prefix `042 (×2)`; suffixes `031 (×5)`, `049 (×2)`, `070 (×2)` | Phonetics-free typological polarity band | Sits inside `semitic (0.3929)` / `anatolian (0.3902)` / `hattic (0.3837)` / `greek (0.3547)`, above `hurrian (0.3211)` & `latin (0.2935)`, below `sumerian (0.4915)` |
| **CH-Test I (Views B & C)** | Strict 100%-readable CH words (`B = 5,000`) | View B (`Expanded-14`, `13` types, `2` transitions): `hurrian` vs. `semitic` tie (`ΔLL = 0.002`). View C (`Exp24` `EXPLORATORY`, `45` types, `3` transitions): `semitic` `#1/7` (`M = +0.790`) | View B underpowered; View C `p_M = 0.09098`, `p_cv = 0.38412` | Only `13–45` CH words are 100% covered by `13–23` signs; strict word filtering drops >85% of raw transitions |
| **CH-Test I (View D, Strict Core)** | All `27` phonetics-free CH transitions + `Expanded-14` projected bound affixes (`3/10` pre, `6/18` suf mapped; `B = 5,000`) | **`semitic` #1/7** (`M = +3.090` over `hurrian`) | **`p_M = 0.01580`**, `p_cv = 0.06759` | Shipped `kaphtor` Semitic arm (OSHB Hebrew + Biblical Aramaic + Ugaritic EUPT + ORACC Akkadian); adding wider late/non-Bronze-Age Semitic corpora (Syriac, Arabic, Ge'ez) + Urartian softens `M` (`+0.753, p_M = 0.25295`) while keeping `semitic` `#1/7` |
| **CH-Test I (View D, `Exp24` Exploratory)** | All `27` raw CH transitions + `Exp24` projected bound affixes (`5/10` pre, `9/18` suf mapped; `B = 5,000`) | **`semitic` #1/7** (`M = +9.679` over `latin`); Clay-only `Exp24` (`n = 171`, `2/5` pre, `0/6` suf mapped): `sumerian` `#1` (`M = +0.579`, `semitic` `#2`, `p_M = 0.25095`) | All CH `Exp24`: **`p_M = 0.00240`**, `p_cv = 0.07758`; Clay-only `Exp24`: underpowered (`0/6` suffixes mapped, `sumerian p_M = 0.17477`) | Strictly tagged **`EXPLORATORY`** because `Exp24` includes `10` speculative bridge signs |
| **CH-Test L3 (Corruption Curve)** | Random sign-value corruption (`0% / 10% / 20% / 30%`, `20` draws/level; backoff-smoothed PMI `k = 5.0`) | `Expanded-14`: LA bigram `z` **`+1.38 → +0.78 → +0.18 → -0.45`**, `M` **`+3.09 → +2.33 → +1.09 → -0.56`** (`100% → 55%` win; exact hits `3.00 → 1.85`). `Exp24`: LA bigram `z` **`+5.34 → +4.06 → +1.94 → +0.85`** (`9.00 → 4.85` hits; `M` `+9.68 → +8.17 → +3.68 → +4.85`, 20-draw jitter at `30%`) | Monotonic degradation across bigram `z`, exact hits, and `Expanded-14` `M` | Confirms signal tracks specific CH-to-LA sign assignments rather than marginal sign frequency |
| **CH-Holdout (`CHIC → Post-CHIC`)** | Freeze polarity & `Exp24` LA bigram model on `CHIC-331` (`n = 266`), test on `Post-CHIC` (`n = 19` total; `n = 15` strictly unseen excluding `4` overlapping types; `B = 1,000`) | Full `Post-CHIC` (`n = 19`): PMI `+0.2225` vs. null `-3.3612` (`1/3` hits); strictly unseen (`n = 15`): PMI `+0.3933` vs. `-3.3460` (`0/2` hits); `6/19 (31.6%)` end in a `CHIC` top-5 suffix (`1/19 = 5.3%` prefix) | Full `n = 19`: **`z = +1.97, p = 0.0130`**; strictly unseen `n = 15`: **`z = +1.91, p = 0.0170`** | Positive out-of-sample replication on post-1996 finds (Petras, Vrysinas, CMS); note `Exp24` is a fixed global exploratory map rather than re-estimated strictly on `CHIC-331` |

## Methodological & Epigraphic Controls

1. **Non-emblem parsing (`parse_ch_words`, `load_ch_split`):** Extracts undamaged `≥2`-sign syllabic sequences (`CH 001..096`) from `data/linear-a/cretan-hieroglyphic/cretan_hieroglyphic_inscriptions.json`, excluding `ARCHANES_FORMULA`, `ARKALOCHORI_AXE`, records flagged `default_stats_excluded`, and the three high-frequency seal emblems (`044-049`, `044-005`, `046-044`), yielding exactly `281` non-emblem word types (`171` clay-archive, `266` `CHIC`, `19` `post_chic`).
2. **Zero-phonetics polarity before phonetic projection:** `extract_raw_ch_affix_pairs` mirrors `morphology_i.extract_bound_affixes` identically on raw numeric CH sign IDs (`001..096`), guaranteeing that the `27` stem-containment and `≥4`-sign alternation pairs cannot be biased by any sign-value table.
3. **Semitic arm sensitivity:** On shipped `kaphtor` inputs (`oshb_words.jsonl` [Hebrew + Biblical Aramaic], `eupt_tokens.jsonl`, `oracc_akkadian.jsonl`), `Expanded-14` View D reaches `M = +3.090, p_M = 0.01580` (`p_cv = 0.06759`). Because `CH-Calibrate` proves that `n = 281` with `13` signs is structurally power-limited—and adding wider post-Bronze-Age Semitic corpora (Syriac, Arabic, Ge'ez) plus Urartian softens `Expanded-14` to `M = +0.753, p_M = 0.25295` while preserving `semitic` `#1/7`—neither `Expanded-14` nor `Exp24` is treated as a standalone decipherment proof.
4. **Honest negative controls (`honest_negative_controls` in the ledger):** Every ledger includes a recorded audit metadata table of six prior documented nulls and saturation ceilings (surfaced alongside positive results rather than re-executed live inside `ch_kernel.py`): `CH→LA` pictographic acrophony (`3/20`, `p ~ 0.31`), unvalued-sign bigram-LLO domino saturation (`0/25` pass `p_MC < 0.05`), 4-family coarse consonant-grid sweep (`0` pass), underconstrained CH fraction linear solver, cross-palace simulated annealing stop-gate (`Linear B` Pylos→Knossos `FDR 90.5%`), and underpowered Protopalatial Linear A stratigraphy (`n = 38`, `p = 0.26–1.00`).

## Quick Reproduction (Fresh Clone, Zero External Folders)

```bash
# 1. Verify all 11 shipped input SHA-256 hashes, policy flags, and Linear B gate
PYTHONDONTWRITEBYTECODE=1 python3 models/cretan-hieroglyphic-kernel/ch_kernel.py check \
  --ledger models/cretan-hieroglyphic-kernel/runs/ch-kernel-2026-12-03.json

# 2. Run unit tests + CI guard tests
PYTHONDONTWRITEBYTECODE=1 uv run --no-sync python -m pytest -q \
  models/cretan-hieroglyphic-kernel/tests/ \
  tests/linear_a/test_cretan_hieroglyphic_kernel.py

# 3. Re-run the full deterministic suite from scratch (seed = 20261203, ~22s)
PYTHONDONTWRITEBYTECODE=1 python3 models/cretan-hieroglyphic-kernel/ch_kernel.py run \
  --seed 20261203 --perms 5000 --lb-perms 2000 --power-draws 20 --power-perms 600 \
  --l3-draws 20 --holdout-perms 1000 \
  --out models/cretan-hieroglyphic-kernel/runs/ch-kernel-2026-12-03.json
```
