---
name: models/language-id-kernel/kernels
title: "Individual test references · A–M and exploratory R"
desc: "Methods, data, controls and limits for Tests A–M and the exploratory comparison of three-sign spellings with Ebla."
tags: [linear-a, probabilistic-model, kernels, reference]
created: 2026-11-23T19:35:00Z
updated: 2027-01-02T16:05:04Z
---

# Individual test references · A–M and exploratory R

[[models/language-id-kernel/_index|..]]

[[models/language-id-kernel/kernels/a-word-shape|a-word-shape]]: Pooled sign-parity Witten-Bell 3-gram CV language identification across all 505 undamaged strict-Linear-B Linear A word types.

[[models/language-id-kernel/kernels/b-kober-trios|b-kober-trios]]: Pairs of word forms that share a stem, drawn from different documents and scored by their affix changes in six language families against every legal reassignment of the consonants.

[[models/language-id-kernel/kernels/c-liturgy|c-liturgy]]: Exact size-locked inflected running-text CV vocabularies (Semitic, Anatolian, Hurrian, Greek) scored continuously via Forward semi-Markov segmentation on IO Za 2 and the 33-vessel libation formula family.

[[models/language-id-kernel/kernels/d-anchors|d-anchors]]: Eight anchors scored against four families. The retrospective comparison measures the lead over the strongest rival under sign and concept permutations.

[[models/language-id-kernel/kernels/e-verbal-frames|e-verbal-frames]]: Word edges of the longer votive words compared with five languages, and controls on known languages that hide a verb's last sign and measure how much a preceding pronoun helps to predict it.

[[models/language-id-kernel/kernels/f-acrophony|f-acrophony]]: Signs joined to the grain, oil, wine and cloth logograms, compared with the first syllables of commodity words in four language families.

[[models/language-id-kernel/kernels/f-wine-attestation|f-wine-attestation]]: Source check of the wine words in Test F: which are names of wine, which are attested with wine, and how far the comparison depends on the rest.

[[models/language-id-kernel/kernels/g-dialect|g-dialect]]: Describes how four sign substitutions cover five variant spelling pairs between the common libation formula and PK Za 11 (with PK Za 10/12); no test of significance.

[[models/language-id-kernel/kernels/h-onomastics|h-onomastics]]: Compares 57 structurally-identified Linear A personal-name slots (WORD 1) against Bronze Age onomastic pools, plus zero-renderer Knossos-vs-Pylos continuity and V3 names-only diagnostics calibrated on disjoint Pylos Greek names.

[[models/language-id-kernel/kernels/i-morphology|i-morphology]]: Word forms that differ by a sign at the edge, compared by find site and language family, and a prediction test that holds out related forms and documents.

[[models/language-id-kernel/kernels/j-auto-anchors|j-auto-anchors]]: Anchor words looked up by rule in open dictionaries, with the leading language compared directly with its strongest rival.

[[models/language-id-kernel/kernels/k-fractions|k-fractions]]: Fraction values after Corazza et al. (2021), amounts predicted from the entries before them, and the accounting words compared with three languages.

[[models/language-id-kernel/kernels/l-homomorph|l-homomorph]]: Operationalizes Steele & Meißner (2017) and Salgarella (2020) backward-projection caution alongside Valério & Ferrara (2020), Ferrara, Montecchi & Valério (2022), and Ottaviano et al. (2026) via homomorph-core ablations, L1SO jackknives, corruption curves, and calibrated negative controls.

[[models/language-id-kernel/kernels/m-transfer|m-transfer]]: Cross-domain posterior transfer from Test J's anchors to Test F″'s ligatures, a dictionary-free QAP companion, and a retrospective comparison of the predictive lead across five target families under four nulls.

[[models/language-id-kernel/kernels/r-ebla-spellings|r-ebla-spellings]]: Three-sign Linear A spellings compared with the Ebla texts and 13 other collections, against an exact count of the spellings that keep the same neighboring signs.

***

Each page covers one test in `models/language-id-kernel/`, recording its exact script, statistical model, shipped reference corpora, known-language calibration gate, Linear A results and limits. All thirteen tests run deterministically with zero LLMs, zero project-lexicon inputs, and strict Linear B sign values alone.

| Channel Group | Test | Script | Role |
| --- | --- | --- | --- |
| Macro-Typology | [[models/language-id-kernel/kernels/a-word-shape|Test A: Word-Shape LID]] | `lid.py` + `pilot_fix1.py` | Primary macro-typology (`A+B+D`) |
| Macro-Typology | [[models/language-id-kernel/kernels/b-kober-trios|Test B: Unsupervised Kober Trios]] | `kober_b.py` | Primary macro-typology (`A+B+D`) |
| Register | [[models/language-id-kernel/kernels/c-liturgy|Test C: Liturgical Phrase-Segmentation]] | `liturgy_c.py` | **Exploratory / Inconclusive** (`IO Za 2` & vessel family) |
| Lexical Anchors | [[models/language-id-kernel/kernels/d-anchors|Test D: Pre-Linguistic Anchors]] | `anchors_d.py` | **Primary phonetic comparison** (`A+B+D`) |
| Morphology | [[models/language-id-kernel/kernels/e-verbal-frames|Test E: Verb Endings and Context]] | `verbs_e.py` | Inconclusive on Linear A. Context checked on known languages only. |
| Lexical Anchors | [[models/language-id-kernel/kernels/f-acrophony|Test F: Ligature Acrophony]] | `acrophony_f.py` | Auxiliary phonetic |
| Dialect | [[models/language-id-kernel/kernels/g-dialect|Test G: Libation-Formula Variant Coherence]] | `dialect_g.py` | Description of spelling variants (no significance test) |
| Onomastics | [[models/language-id-kernel/kernels/h-onomastics|Test H: Roster Onomastics & Continuity]] | `onomastics_h.py` | Cultural/onomastic diagnostic (`KN`-vs-`PY` + `V3` names-only) |
| Morphology | [[models/language-id-kernel/kernels/i-morphology|Test I: Bound Morphology and Prediction]] | `morphology_i.py` | 73 decisions on unseen forms. Locality and language remain inconclusive. |
| Lexical Anchors | [[models/language-id-kernel/kernels/j-auto-anchors|Test J: Automated Dictionaries]] | `auto_anchors_j.py` | Semitic leads on shared words. Direct comparison inconclusive. |
| Metrology | [[models/language-id-kernel/kernels/k-fractions|Test K: Fractions and Tablet Arithmetic]] | `fractions_k.py` | Seven held-out `KU-RO` totals. Direct language comparison uncalibrated. |
| Robustness | [[models/language-id-kernel/kernels/l-homomorph|Test L: Backward-Projection Audit]] | `homomorph_l.py` | **Adversarial stress-test & negative controls** |
| Cross-Domain Transfer | [[models/language-id-kernel/kernels/m-transfer|Test M: Cross-Domain Transfer & QAP]] | `transfer_m.py` | Conditional on J and F″. Fails correction. Exploratory QAP. |
| Spelling overlap | [Test R · Ebla spellings](r-ebla-spellings.md) | `spelling_r.py` | Exploratory spelling excess. Lead over Linear B inconclusive. |
