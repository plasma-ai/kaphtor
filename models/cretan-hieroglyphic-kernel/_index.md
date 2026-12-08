---
name: models/cretan-hieroglyphic-kernel
title: "Cretan Hieroglyphic Deterministic Statistical Evaluation Suite"
desc: "Zero-LLM, seed-locked statistical evaluation suite (CH-Calibrate, CH-Test I, CH-Test L3, CH-Holdout) evaluating Cretan Hieroglyphic on the 7-family bound-affix morphology ruler strictly from shipped kaphtor files."
tags: [cretan-hieroglyphic, probabilistic-model, morphology]
created: 2026-12-03T15:50:00Z
updated: 2026-12-07T23:06:00Z
---

# Cretan Hieroglyphic Deterministic Statistical Evaluation Suite

[[models/_index|..]]

[[models/cretan-hieroglyphic-kernel/README|README]]: Zero-LLM, seed-locked statistical evaluation suite for Cretan Hieroglyphic (CHIC + post-CHIC) reusing the 7-family bound-affix morphology ruler, size-matched n = 289 power calibration, anchor corruption curves, CHIC-to-post-CHIC out-of-sample holdout, and honest negative-control ledgers strictly from shipped kaphtor files.

[[models/cretan-hieroglyphic-kernel/ch_kernel.py|ch_kernel.py]]: Self-contained stdlib CLI (`manifest`, `run`, `check`) executing all Cretan Hieroglyphic statistical channels with SHA-256 input verification and `merge_into_linear_a: false` / `promotion_allowed: false` policy guards.

[[models/cretan-hieroglyphic-kernel/runs/_index|runs/]]: Timestamped SHA-256-verified JSON run ledgers for the deterministic Cretan Hieroglyphic statistical evaluation suite.

[[models/cretan-hieroglyphic-kernel/tests/_index|tests/]]: Unit tests for ch_kernel.py covering CH sign-group parsing, phonetics-free affix extraction, corpus splits, policy guards, determinism, and SHA-256 ledger checking.

***

Deterministic, zero-LLM statistical evaluation suite for Cretan Hieroglyphic (`CH-Calibrate`, `CH-Test I`, `CH-Test L3`, `CH-Holdout`) running strictly on shipped `kaphtor` datasets with `merge_into_linear_a: false` and `promotion_allowed: false` guardrails. See `README.md` for the full scoreboard and reproduction commands.
