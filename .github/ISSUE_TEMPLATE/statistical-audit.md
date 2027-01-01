---
name: Statistical audit
about: Submit an independent statistical test or stress-test of the language-ID suite.
title: "Statistical audit: "
labels: statistical-audit
---

<!--
Before opening an issue, review the shipped thirteen-test suite (models/language-id-kernel/README.md) and calibration
guide (models/language-id-kernel/ferrara-vetting-guide.md). Unanchored form-only matching—both bulk consonant-skeleton
lookup (docs/shoresh-v2-preregistration.md §1) and whole-corpus CV word-shape models (Tests A & B)—is already logged as
null.
-->

**Repository / code & commit hash tested:**

**Sign-value map used** (strict agreed Linear B `models/language-id-kernel/render/signs-a5-proposed.json`, tier-filtered `sign_values.json`, or custom):

**Positive-control calibration results** (required for form-level tests):
- Mycenaean Linear B (`data/share-alike/linear-b/linear_b_tokens.jsonl`) → Greek vs. Semitic:
- Attested ancient Semitic control (`data/share-alike/ugaritic/eupt_tokens.jsonl`, `data/contact/amarna_canaanite.jsonl`, `data/share-alike/cuneiform/oracc_akkadian.jsonl`, or lexical `data/contact/akkadian_lexicon.jsonl`) → Semitic vs. rivals:

**Summary of method, null model, and results:**

**Reproduction commands:**
