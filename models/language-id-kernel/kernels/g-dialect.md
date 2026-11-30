---
name: models/language-id-kernel/kernels/g-dialect
title: "Kernel G: Libation-Formula Variant Coherence (PK Za 11)"
desc: "Tests whether five variant spelling pairs between the common libation formula and PK Za 11 (with PK Za 10/12) compress into a 4-rule phonological bundle rather than random scribal noise."
tags: [linear-a, kernel-g, dialect, palaikastro]
created: 2026-11-23T19:35:00Z
updated: 2026-12-01T18:15:00Z
---

# Kernel G: Libation-Formula Variant Coherence (PK Za 11)

[[models/language-id-kernel/kernels/_index|..]]

***

## 1. Role & Reproduction

- **Script:** `models/language-id-kernel/dialect_g.py`
- **Unit Test:** `models/language-id-kernel/tests/test_dialect_g.py`
- **Channel Classification:** Supporting phonological-regularity channel *(no rival language scored)*
- **Command:** `uv run --no-sync python models/language-id-kernel/dialect_g.py --n-perm 10000`

## 2. Method & Statistic

Evaluates five author-selected minimal pairs contrasting the common libation formula against the variant spellings on `PK Za 11` (and in part `PK Za 10`/`PK Za 12`) against a fixed 4-rule sign-substitution bundle (`NWS_ISOGLOSS_RULES`), comparing the observed hit count against $B = 10{,}000$ random 4-rule bundles sampled over the same CV feature space. No rival language family is scored.

## 3. Data Called Upon (`PALAIKASTRO_PAIRS`)

| Common Formula Form | Variant Form (`PK Za 11` / `10` / `12`) | CV Rule | Northwest Semitic Comparison (Philological) |
| --- | --- | --- | --- |
| `JA-SA-SA-RA-ME` | `A-SA-SA-RA-ME` *(split across 2 lines on `PK Za 11`)* | `JA -> A` | Initial glide loss (`y- > ʾ-`) |
| `JA-DI-KI-TU` | `A-DI-KI-TE-TE` *(`A-DI-KI-TE-TE-[?]` on `PK Za 11`)* | `JA -> A` | Initial glide loss (`y- > ʾ-`) |
| `A-TA-I-*301-WA-JA` | `A-TA-I-*301-WA-E` | `JA -> E` | Final diphthong contraction (`*-aya > -ē`) |
| `[U-NA-RU-KA-NA-SI]` *(unattested restoration)* | `U-NA-RU-KA-NA-TI` | `SI -> TI` | Interdental isogloss (`*ṯ > š / t`) |
| `I-PI-NA-MA` | `I-PI-NA-MI-NA` *(`PK Za 10`, `11`)* | `MA -> MI` | Enclitic vowel/expansion (`-ma ~ -mi-na`) |

- **Reference:** Self-contained rule engine (zero external files required).

## 4. Calibration & Null Distribution (`B = 10,000`)

- Random 4-rule bundles match an average of `0.00680` of the 5 pairs (`perm_mean = 0.00680`).

## 5. Linear A Results

- **5 / 5 minimal pairs match** the 4-rule bundle (**`Z_perm = +50.05`**, **`p_perm = 0.00010`**).

## 6. What It Proves & Honest Limits

Shows only that the five variant spellings compress into four regular sign-substitution rules rather than scattered scribal errors. Three strict limits apply: (1) **not a two-region dialect split**—all five right-hand forms come from one inscription (`PK Za 11`), while common forms occur at Palaikastro (`PK Za 8, 12, 15, 27`) and `A-SA-SA-RA-ME` occurs in Central Crete (`IO Zb 10`) and at Praisos (`PR Za 1`); (2) **`[U-NA-RU-KA-NA-SI]` is an unattested restoration** (`corpus.json` attests `U-NA-KA-NA-SI` on `KO Za 1, SY Za 2, TL Za 1, PK Za 8`, `U-NA-RU-KA[` on `IO Za 16`, and `U-NA-RU-KA-[?]-JA-SI` on `PK Za 12`); and (3) **no rival language is scored** and the pairs/rules are author-selected, so Kernel G is excluded from language-comparison tallies (`9 of 10` language tests).
