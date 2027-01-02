---
name: models
title: Models
desc: Replicable computational and probabilistic models for Linear A language identification, Cretan Hieroglyphic evaluation, and Cypro-Minoan statistical analysis.
tags: [models, linear-a, cretan-hieroglyphic, cypro-minoan]
created: 2026-11-22T00:00:00Z
updated: 2027-01-02T16:05:04Z
---

# Models

[[_index|..]]

[[models/cretan-hieroglyphic-kernel/_index|cretan-hieroglyphic-kernel/]]: Zero-LLM, seed-locked statistical evaluation suite (CH-Calibrate, CH-Test I, CH-Test L3, CH-Holdout) evaluating Cretan Hieroglyphic on the 7-family bound-affix morphology ruler strictly from shipped kaphtor files.

[[models/cypro-minoan-kernel/_index|cypro-minoan-kernel/]]: Zero-LLM, T5-compliant six-test statistical suite (CM-G, CM-E, CM-O, CM-B, CM-I, CM-H) testing Cypro-Minoan subcorpora, IG XV 1 Amathus Eteocypriot continuity vs. 7 ancient language families, orthographic glide laws, stem productivity, and clay-ball onomastics strictly from shipped kaphtor files.

[[models/language-id-kernel/_index|language-id-kernel/]]: Thirteen language-identification tests (A–M) and a separate exploratory comparison of three-sign Linear A spellings with Ebla (R).

***

Deterministic, zero-LLM probabilistic and statistical model suites for Linear A (`language-id-kernel/`), Cretan Hieroglyphic (`cretan-hieroglyphic-kernel/`, observational-only with `merge_into_linear_a: false`), and Cypro-Minoan (`cypro-minoan-kernel/`, kept strictly isolated under T3 so Linear A models never read Cypro-Minoan data and Cypro-Minoan models never read Linear A data).
