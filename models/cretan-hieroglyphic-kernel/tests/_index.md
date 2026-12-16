---
name: models/cretan-hieroglyphic-kernel/tests
title: tests
desc: Unit tests for ch_kernel.py covering CH sign-group parsing, phonetics-free affix extraction, corpus splits, policy guards, determinism, and SHA-256 ledger checking.
tags: [cretan-hieroglyphic, probabilistic-model, tests]
created: 2026-12-03T15:50:00Z
updated: 2026-12-17T16:10:22Z
---

# tests

[[models/cretan-hieroglyphic-kernel/_index|..]]

[[models/cretan-hieroglyphic-kernel/tests/test_ch_kernel.py|test_ch_kernel.py]]: Unit tests for `ch_kernel.py` (`CH-Calibrate`, `CH-Test I`, `CH-Test L3`, `CH-Holdout`, and policy/manifest verification).

[[models/cretan-hieroglyphic-kernel/tests/test_ch_kernel_guards.py|test_ch_kernel_guards.py]]: Unit and data tests for `ch_kernel.py` sensitivity guards (`CH-RoleGate`, `CH-SmallCorpusGuard`, Hong 2013 Poisson-binomial null, and `--la-anchor-tier`), and the doubt rule (CHIC's italics) in both guards.

***

Unit tests for `ch_kernel.py` verifying undamaged CH sign-group parsing, phonetics-free raw bound-affix transition extraction, `CHIC` vs. `post_chic` and clay-archive corpus splits, deterministic `BoundAffixModel` projection, policy guardrails (`merge_into_linear_a: false`, `promotion_allowed: false`), and SHA-256 ledger validation.
