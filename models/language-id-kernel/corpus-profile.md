---
name: models/language-id-kernel/corpus-profile
title: "Linear A Corpus Profile: Word Frequencies, Sign & Vowel Distributions, & Support Breakdown"
desc: "Programmatically verified descriptive statistics of data/linear-a/corpus.json (1,719 inscriptions; 1,029 undamaged multi-sign syllabic tokens across 715 types; 81.8% hapax rate; top 15 overall, top 10 administrative, and top 10 votive words; 81.0% /a, i, u/ vowel core; support and commodity-logogram counts)."
tags: [linear-a, corpus-statistics, word-frequency, phonology, vowel-distribution, reference]
created: 2026-12-02T20:49:00Z
updated: 2026-12-15T20:18:00Z
---

# Linear A Corpus Profile: Word Frequencies, Sign & Vowel Distributions, & Support Breakdown

[[models/language-id-kernel/_index|..]] · [[models/language-id-kernel/chronology|Chronology]]

This reference sheet records verified descriptive statistics computed directly from `data/linear-a/corpus.json` (`1,719` inscriptions: `1,675` on Crete, `44` off-island; snapshot date `2026-12-02`). All word-frequency, sign-frequency, and length tables filter strictly to **undamaged, pure-syllabic multi-sign words (`>=2` signs)**—excluding damaged tokens (`[`, `]`, `?`), vessel ideograms (`*-VS`), commodity ligatures (`+`), and numerals—so counts match the exact clean universe scored by Tests A–M.

---

## 1. Corpus Totals at a Glance

| Metric | Value | Notes |
|---|---:|---|
| **Total inscriptions (`corpus.json`)** | **1,719** | `1,675` on Crete (`97.4%`), `44` off-island (`2.6%`) |
| **Independent SigLA database (`sigla_db.json`)** | **802** | `784` Cretan, `18` off-island (tablets/roundels/nodules with word-division flags) |
| **Clean multi-sign syllabic tokens (`>=2` signs)** | **1,029** | Excludes damaged strings, numerals, commodity/vessel ideograms (`*-VS`) |
| **Unique clean multi-sign syllabic types** | **715** | **`585` hapax legomena (`81.8%`)** occur exactly once |
| **Strict-Linear-B undamaged `>=2`-sign types** | **505** | Exact sign-value universe scored by Tests A, B, and I |
| **Syntactic `WORD 1` roster slots (`H-strict` / `H-wide`)** | **57 / 85** | `>=3`-sign (`57`: `42` HT, `17` non-HT) and `>=2`-sign (`85`) slots scored by Tests H and M |
| **Strict-Linear-B `/a, i, u/` vowel share** | **81.0%** | `/a/ 40.7%`, `/i/ 24.2%`, `/u/ 16.1%` vs. `/e/ 13.8%`, `/o/ 5.2%` (`2,102` syllabogram vowels) |

---

## 2. Most Common Syllabic Words in the Corpus

### Top 15 Overall (Undamaged Pure-Syllabic `>=2` Signs)

| Rank | Word | Tokens | Docs | Sites | Admin | Votive (`Z*`) | Context Note |
|---:|---|---:|---:|---:|---:|---:|---|
| 1 | **`KU-RO`** | **36** | 33 | 3 | 36 | 0 | Summation total (`Tests D, J, K`) |
| 2 | **`SA-RA₂`** | **20** | 20 | 1 | 20 | 0 | Haghia Triada grain/allocation header |
| 3 | **`KI-RO`** | **15** | 11 | 1 | 15 | 0 | Deficit / owed entry (`Tests D, J, K`) |
| 4 | **`A-TA-I-*301-WA-JA`** | **10** | 10 | **5** | 0 | 10 | Libation formula opener (widest cross-site spread; `Test C`) |
| 5 | **`KU-PA₃-NU`** | **8** | 7 | 2 | 8 | 0 | Administrative personal name / title |
| 6 | **`I-RA₂`** | **8** | 8 | 1 | 8 | 0 | Haghia Triada recurring lexical item |
| 7 | **`DA-RE`** | **7** | 7 | 3 | 7 | 0 | Cross-site administrative header |
| 8 | **`A-DU`** | **7** | 7 | 1 | 7 | 0 | Haghia Triada header |
| 9 | **`KA-PA`** | **6** | 6 | 1 | 6 | 0 | Haghia Triada administrative term |
| 10 | **`MA-DI`** | **6** | 6 | 2 | 6 | 0 | Cross-site administrative term / PN |
| 11 | **`SA-RU`** | **6** | 6 | 1 | 6 | 0 | Haghia Triada administrative term |
| 12 | **`DI-NA-U`** | **6** | 5 | 2 | 5 | 1 | Cross-genre term (admin + votive) |
| 13 | **`SI-KA`** | **6** | 6 | 1 | 6 | 0 | Haghia Triada administrative term |
| 14 | **`SI-RU-TE`** | **6** | 6 | 4 | 0 | 6 | Libation formula clause (`IO Za 2`, `IO Za 14–15`, `KO Za 1`, `SY Za 3`, `VRY Za 1`) |
| 15 | **`KU-NI-SU`** | **5** | 5 | 1 | 5 | 0 | Grain-context anchor (`Tests D, J`) |

*(Note: Vessel ideograms `*411-VS` (`15` tokens) and `*409-VS` (`5` tokens) are excluded from the syllabic word table above.)*

### Genre Split: Top 10 Administrative vs. Top 10 Votive (`Za–Zg`)

| Rank | Administrative (`HT`, `KH`, `ZA`, `PH`, …) | Tokens (Docs / Sites) | Votive / Ritual (`Za–Zg`) | Tokens (Docs / Sites) |
|---:|---|---:|---|---:|
| 1 | `KU-RO` | 36 (33 / 3) | `A-TA-I-*301-WA-JA` | 10 (10 / 5) |
| 2 | `SA-RA₂` | 20 (20 / 1) | `SI-RU-TE` | 6 (6 / 4) |
| 3 | `KI-RO` | 15 (11 / 1) | `JA-SA-SA-RA-ME` | 5 (5 / 4) |
| 4 | `KU-PA₃-NU` | 8 (7 / 2) | `I-PI-NA-MA` | 4 (4 / 3) |
| 5 | `I-RA₂` | 8 (8 / 1) | `NU-RO` | 2 (2 / 2) |
| 6 | `DA-RE` | 7 (7 / 3) | `A-SA-SA-RA-ME` | 2 (2 / 2) |
| 7 | `A-DU` | 7 (7 / 1) | `JA-SI` | 2 (2 / 2) |
| 8 | `KA-PA` | 6 (6 / 1) | `I-DA` | 2 (4 / 3)* |
| 9 | `MA-DI` | 6 (6 / 2) | `A-JA` | 2 (2 / 2) |
| 10 | `SA-RU` | 6 (6 / 1) | `I-PI-NA-MI-NA` | 2 (2 / 1) |

*(`I-DA` also appears twice in administrative documents, giving `4` total documents across `3` sites.)*

---

## 3. Word-Length Distribution & Hapax Rate

| Syllabograms | Unique Types (`715`) | % of Types | Tokens (`1,029`) | % of Tokens |
|---:|---:|---:|---:|---:|
| **2 signs** | 232 | 32.4% | 420 | 40.8% |
| **3 signs** | 281 | 39.3% | 367 | 35.7% |
| **4 signs** | 132 | 18.5% | 156 | 15.2% |
| **5 signs** | 45 | 6.3% | 52 | 5.1% |
| **6 signs** | 16 | 2.2% | 25 | 2.4% |
| **7 signs** | 4 | 0.6% | 4 | 0.4% |
| **8 signs** | 3 | 0.4% | 3 | 0.3% |
| **16–19 signs** *(scriptio continua)* | 2 | 0.3% | 2 | 0.2% |

- **Two- and three-sign words make up `71.7%` of types and `76.5%` of tokens.**
- **Longest undivided sign strings:** `KN Zf 13` (19 signs, Mavro Spelio gold ring, `LM IA`: `A-RE-NE-SI-DI-*301-PI-KE-PA-JA-TA-RI-SE-TE-RI-MU-A-JA-KU`), `KO(?) Zf 2` (16 signs, gold pin), `PK Za 15` / `PK Za 8` (8 signs: `JA-DI-KI-TE-TE-DU-PU₂-RE` / `JA-DI-KI-TE-TE-*307-PU₂-RE`), and `IO Za 6` (8 signs: `I-NA-TA-I-ZU-DI-SI-KA`).
- **Hapax legomena:** **`585 / 715` (`81.8%`)** of clean multi-sign types appear only once—a direct structural consequence of the small surviving corpus, explaining why unsupervised whole-corpus tests (`Tests A, B, I`) must equalize vocabulary budgets and guard against small-sample variance.

---

## 4. Top 15 Syllabograms & Vowel Distribution

### Top 15 Syllabograms Inside Multi-Sign Words (`3,062` sign occurrences)

| Rank | Sign | Count | Share | Rank | Sign | Count | Share | Rank | Sign | Count | Share |
|---:|---|---:|---:|---:|---|---:|---:|---:|---|---:|---:|
| 1 | `A` | 139 | 4.54% | 6 | `SA` | 109 | 3.56% | 11 | `RA` | 86 | 2.81% |
| 2 | `KU` | 122 | 3.98% | 7 | `DA` | 105 | 3.43% | 12 | `RE` | 86 | 2.81% |
| 3 | `I` | 113 | 3.69% | 8 | `NA` | 100 | 3.27% | 13 | `KI` | 85 | 2.78% |
| 4 | `TA` | 112 | 3.66% | 9 | `KA` | 93 | 3.04% | 14 | `RO` | 85 | 2.78% |
| 5 | `JA` | 111 | 3.63% | 10 | `SI` | 89 | 2.91% | 15 | `MA` | 85 | 2.78% |

### Strict-Linear-B Vowel Distribution (`2,102` syllabogram vowels in `>=2`-sign tokens)

| Vowel | Count | Share | Macro-Typological Note |
|---|---:|---:|---|
| **`/a/`** | 855 | **40.7%** | Dominant open vowel |
| **`/i/`** | 508 | **24.2%** | Core three-vowel triangle (`/a, i, u/` = **`81.0%`**) |
| **`/u/`** | 339 | **16.1%** | Drives macro-typological preference in Tests A & B (`Z_perm < 0`) |
| **`/e/`** | 290 | **13.8%** | Secondary mid vowel |
| **`/o/`** | 110 | **5.2%** | Strongly depressed vs. Greek/Linear B (`/o/`-heavy) |

### Surface Adjacent-Identical Onset Rate vs. Root OCP (`c_render.py` Benchmark)

Comparing attested Linear A surface words directly against abstract Proto-Semitic citation roots (`data/semitic-roots/semitic_roots.json`, which reflect Greenberg's Obligatory Contour Principle on `C₁–C₂` and show `8.7%` adjacent-identical radicals across unique clean triliteral skeletons [`244 / 2,816`] and `10.0%` across unique clean `>=2`-radical skeletons [`336 / 3,358`] via `tools/core/root_index.ps_radical_keys`, mostly `C₂=C₃` geminates) creates a false mismatch: attested ancient Semitic **surface** corpora contain personal names, reduplicated stems, geminated/derived forms, and affixed words that do not obey root-level OCP. Of the `505` strict-Linear-B types in §1, `471` have `>=2` consonant onsets, collapsing to `331` distinct 12-class consonant skeletons and `280` distinct 9-class skeletons. Rendering every shipped corpus through the same forward CV renderer (`render/c_render.py`, `>=2` consonant onsets, strict agreed Linear B classes) places Linear A within the attested Semitic surface range under strict 12-class values:

| Corpus (Strict Linear B CV-Rendered) | CV Types (`>=2` Onsets) | 12-Class Skeleton Adj-Dup (`D≠T, Q≠K, Z≠S`) | 9-Class Skeleton Adj-Dup (`D=T, Q=K, Z=S`) |
|---|---:|---:|---:|
| **Linear A (`data/linear-a/corpus.json`)** | 471 | **16.6%** (`55 / 331`) | **24.3%** (`68 / 280`) |
| **Hebrew (`oshb_words.jsonl`, `omission` / `plene`)** | 25,379 / 33,107 | **16.9% / 17.4%** | **20.5% / 20.6%** |
| **Akkadian (`oracc_akkadian.jsonl`, `omission` / `plene`)** | 7,157 / 8,345 | **18.1% / 19.6%** | **20.4% / 22.0%** |
| **Ugaritic (`eupt_tokens.jsonl`, `omission` / `plene`)** | 489 / 510 | **11.6% / 11.5%** | **13.7% / 13.5%** |
| **Linear B (`linear_b_tokens.jsonl`, Mycenaean Greek)** | 2,535 | **12.4%** (`168 / 1,356`) | **15.9%** (`178 / 1,123`) |
| **Luwian (`tlhdig_docs.jsonl`, `omission` / `plene`)** | 464 / 519 | **16.1% / 20.6%** | **16.8% / 23.1%** |
| **Hurrian (`tlhdig_docs.jsonl`, `omission` / `plene`)** | 4,324 / 4,934 | **21.5% / 21.2%** | **22.3% / 21.7%** |

*(All percentage columns report rates over deduplicated unique consonant skeletons for each corpus; `tlhdig_docs.jsonl` is language-filtered from `data/share-alike/anatolian/tlhdig_docs.jsonl`.)* Under strict 12-class Linear B values, Linear A (`16.6%` of unique skeletons; `13.4%` across all `471` CV types) sits within `0.3` percentage points of Biblical Hebrew (`16.9%` omission) and below Akkadian (`18.1%–19.6%`). Under the coarser 9-class voicing collapse (`D=T, Q=K, Z=S`), Linear A reaches `24.3%` of unique skeletons (`68 / 280`; `19.1%` across all `471` CV types), slightly above Akkadian `plene` (`22.0%`) and Hurrian (`22.3%`) as small-corpus voicing mergers collapse distinct skeletons. Any form-level test whose null rejects Linear A on adjacent-identical onsets must first be validated against attested Semitic surface corpora rather than abstract root dictionaries.

---

## 5. Top Commodity Logograms & Support Types

### Top Commodity & Personnel Logograms (ASCII-Tagged Standalone / Ligature Heads in `corpus.json`)

| Logogram | Meaning | Occurrences |
|---|---|---:|
| `OLE` | Olive oil (`A 302`) | 121 |
| `GRA` | Grain / wheat (`AB 120`) | 113 |
| `CYP` | Cyperus / condiment (`AB 125`) | 87 |
| `VIN` | Wine (`AB 131a`) | 56 |
| `VIR` | Man / personnel (`AB 100`) | 54 |
| `OLIV` | Olives (`AB 122`) | 26 |
| `TELA` | Cloth / textile (`AB 159`) | 4 |
| `SUS` | Pig (`AB 85`) | 3 |
| `CAP` | Goat (`AB 22`) | 2 |

### Top 10 Physical Supports (`N = 1,719` Inscriptions)

| Support | Count | Share |
|---|---:|---:|
| **Nodule** | 891 | 51.8% |
| **Tablet** | 434 | 25.2% |
| **Roundel** | 151 | 8.8% |
| **Clay vessel** | 76 | 4.4% |
| **Stone vessel** | 51 | 3.0% |
| **Metal object** | 19 | 1.1% |
| **Lames (short thin tablet)** | 18 | 1.0% |
| **Stone object** | 11 | 0.6% |
| **Sealing** | 10 | 0.6% |
| **Architecture** | 6 | 0.3% |
| *Other supports (inked vessels, bars, graffiti, ivory, etc.)* | 52 | 3.0% |

See [[models/language-id-kernel/chronology|chronology.md]] for the full chronological distribution across these supports, sites, and ritual formulas.
