---
name: docs/linear-a-unread
title: "The Unread Linear A Corpus: Stratification, Bottlenecks, Falsification Gates & Empirical Ceiling"
desc: "Forensic breakdown of the remaining intact Linear A corpus (113 canonical kaphtor / 112 skill syllabic types, 131 signs and ligatures, 114 untranslated intact-bearing records, and 951 non-intact/single-sign records), high-leverage sign and seal-network bottlenecks, seven empirically calibrated falsification gates, and a three-scenario coverage ceiling model."
tags: [docs, linear-a, unread, statistics, methodology]
authors: "di Mino"
created: 2026-12-05T23:45:00Z
updated: 2026-12-08T00:05:00Z
---

# The Unread Linear A Corpus: Stratification, Bottlenecks, Falsification Gates & Empirical Ceiling

[[docs/_index|..]]

> **Scope & Division of Labor:** Live headline counts and intact-coverage percentages are computed automatically from `data/linear-a/` in [[wiki/linear-a/counts|Counts]]; the per-sign sole-blocker table lives in [[wiki/linear-a/unread_signs|Unread signs]]; the published-edition census lives in [[docs/corpus-census|Corpus Census]]; and Cretan Hieroglyphic + cross-script statistics live in [[docs/cretan-hieroglyphic-statistics|Cretan Hieroglyphic Statistics]]. This document owns what none of those pages cover: the forensic stratification of the remaining intact Linear A backlog, its structural bottlenecks, the seven falsification gates governing promotion, and the mathematically bounded decipherment ceiling.

---

## 1. The Full `1,719`-Record Landscape & the Clean Undotted Denominator

Across the `1,719` records in `corpus.json` (`1,603` documents):

- **Translated in `translations.json`:** **`654`** corpus records (`38.0%` of all records; `translations.json` holds `655` keys including external `LMP-Spell33`).
- **Untranslated intact-bearing pool (Bucket 3):** **`114`** records (`≥ 2` intact non-numeral tokens or `≥ 1` intact syllabic word; `112` Linear A + `2` non-LA Troy II/III whorls `TROZg1–2`). Within the `766`-record Linear A intact-bearing pool (`654 + 112`), **`85.4%`** (`654/766`) already carry translations.
- **Non-Bucket-3 untranslated epigraphic floor:** **`951`** records (`1,065 - 114`), none of which can support syntactic translation under Tronci/Maras criteria:

| Non-Bucket-3 Untranslated Category (`n = 951`) | Records | % of 951 | Representative Witnesses |
| --- | ---: | ---: | --- |
| Single-sign mark on `Nodule` | `586` | `61.6%` | `HTWa1022` (`I+*301`), `HTWa1031` (`DA`), `HTWa1032` (`RO`) |
| Damaged fragments only (`0` intact non-numeral tokens) | `158` | `16.6%` | `APZa<3>`, `ARKH1a`, `HT112a` |
| Single-sign mark on `Roundel` | `55` | `5.8%` | `GOWc1b` (`*23M 5`), `HTWc3019`, `KHWc2001` (`O`) |
| Empty or pure lacuna (`𐝫` only) | `46` | `4.8%` | `HT142`, `HT154jb`, `HT154m` |
| Single intact sign/rule + damaged fragment | `40` | `4.2%` | `ARKH1b`, `ARKH4a`, `GO2v` |
| Single intact sign on `Tablet`/`Vessel`/`Stone`/`Metal` | `36` | `3.8%` | `ARMZg1` (`*301+*311`), `CRZf5`, `HT154b` |
| Pure numerals / fractions only | `27` | `2.8%` | `HT136b` (`24`), `HT154g` (`6 ¹⁄₂`) |
| Single-sign mark on `Sealing` | `3` | `0.3%` | `HTWb2001` (`RO`), `HTWb2002`, `ZAWb37` (`SI`) |

### Why Raw Intact Denominators Understate True Coverage
Direct cross-checking of the **`113`** raw-intact syllabic word types in `kaphtor/data/linear-a/corpus.json` (`122` tokens; `112` types / `120` tokens in the skill snapshot, where `HTWa1029–1030` tokenize `*301 / *301` as two single signs rather than joined split-face `*301-*301`) not in `lexicon.json` against `unread_words.json` and GORILA apparatus reveals:

1. **`21` types (`26` tokens)** are ruled `"Not a word."` (`20` explicit in `unread_words.json` + split-face nodule join `*301-*301` on `HTWa1029–1030`: cross-face nodule joins, two-column logogram pairs, masons' marks, erased drafts, cross-line wraps).
2. **`47` types (`47` tokens)** are ruled `"Not readable."`—**`47/47` (`100%`)** carry primary GORILA damage, underdotted signs, erasures, or uncertain edges invisible in plain `transliteratedWords`.
3. **`1` type (`2` tokens)** (`PI-MI-TI-TA-RA₂`, `TROZg1–2`) comes from Troy II/III spindle whorls (`2700–2250 BCE`) outside Cretan Linear A.
4. **Clean, undotted, genuine-LA syllabic denominator:** `629 - 21 - 47 - 1 = 560` types (`628 - 20 - 47 - 1 = 560` in the skill snapshot), of which **`516/560` (`92.1%`)** are already in `lexicon.json` before any further decipherment.
5. Similarly, **`32` of the `131` Bucket 2 non-syllabic types (`111/271` tokens = `41.0%`)** are mechanical metrology/fractions (`24` Unicode fraction strings + `DOUBLE MINA`), horizontal layout dashes (`—`, `54` tokens), tally strokes, leaked lacuna markers, or line-break/erasure ghosts (`ME`, `NA`).

---

## 2. Bucket 1—Remaining Intact Syllabic Words (`113` Kaphtor / `112` Skill Types)

### 2.1 Four-Tier Partition (`A1 + A2 + A3 + A4 = 113` Kaphtor / `112` Skill)

| Tier | Sub-Tier | Types | Tokens | Scope & Disposition |
| --- | --- | ---: | ---: | --- |
| **A1** | **Immediate Reconciliation & Compound Splitting** | **`20`** | **`22`** | **`7` substantive `ono`/`tr` entries (`A1a`):** `*188-DU` (`F=3`, ready as `*188` sub-entry), `4` multi-word/logogram splits (`JA-DI-KI-TE-TE-*307-PU2-RE`, `JA-SU-MA-TU-OLIV`, `U-NA-KA-NA-SI-OLE`, `ZU-*301-SE-DE-*21F-*118`), `1` WP4 PN-only (`SI-RU-MA-RI-TA₂`), `1` unvetted hold (`E-*82`, relies on `*82 = si` at `0.25`). **`13` already-lexiconized *scriptio continua* / vessel-caption / logogram splits (`A1b`):** `A-KA-NU-ZA-TI`, `JA-SA-RA-A-NA-NE`, `JA-SA-SA-RA-MA`, `SA-SA-RA-ME`, `NA-MA-MA-TI-TI-*319`, `*903-I-DU-WI`, `DI-𐄉-TI-DU`, `4` `HT31` vessel captions (`*402-VS-PA-TA-QE`, `*402-VS-QA-PA3`, `*402-VS-SU-PA3-RA`, `*415-VS-SU-PU`), `SI-CYP`, `TE-AROM`. *(Audit note: `9` of the `16` `in_ono/tr` raw hits are unglossed stubs with `reading: null` and are routed to A2/A3/A4.)* |
| **A2** | **High-ROI Morphological, Commutation, Ritual & Heading Targets** | **`19`** | **`20`** | **Top non-PN locks (`4`):** `SA-VIN` (only cross-site word: `HT114b`/`ZA15a`, SigLA `A522`), `*403-VS-DA-RO-PA` (`HT38` unread vessel caption), `RU-I-KO` (`HT24a` heading), `SU-RE` (`HT32` `108`, obeys Schirru `-RE` law; `len=2` caution). **Morphological/ritual locks (`9`):** `WI-JA-SU-MA-TI-TI-*319` (`WI-JA-SU` commutes cleanly with `NA-MA`), `WA-TU-MA-RE` (Schirru `-RE` + `-MA-RE` + LB `wa-tu`), `O-TA-NI-ZA-SE` (Zakros `-ZA-SE`), `A-SA-SU-MA-I-SE` (`A-SA-` + `-I-SE`), `QA-SA-RA-KU` (`SYZa10`), `I-KI-RU-QE` (`THEZg16`), `A-RA-KO-KU-QA-WA-SA-TO-MA-RO-AU-TA-DE-PO-NI-ZA` (`KO(?)Zf2` bronze bowl around `TO-MA-RO`), `RU-RA2` (`HT11b` facsimile test vs. `SA-RA2` / `A-RU-RA`), `KI-RE-ZA` (`ZA1a` Davis `ZA`/`TA2` test vs. `KI-RE-TA2`). **Headings/rosters under Kerr WP4 firewall (`6`):** `A-PU2-NA-DU`, `QE-TI-RA-DU`, `WI-TE-RO`, `MA-TE-TI`, `MI-DA-RA`, `TI-DU-NI`. |
| **A3** | **Conditionally Tractable & Single-`*`-Sign Probes** | **`24`** | **`24`** | **`11` readable `no *` probes (`A3a`):** `TA-JA` (`HTZd157+156` numeral-`'5'` falsification test), `WA-O-MI` (cleanest undotted `len=3`), `WA-PI-TI-NA-RA2` (`len=5`), `JA-TI-TU-KU` (`len=4`), `TE-MU-SA-SE` (`100`), `A-JE-SA`, `TA-MA-PI`, `PA-RI-DE`, `DU-AROM-A`, `VIN-SU`, `GRA-TI-E`. **`13` single-`*`-sign frames (`A3b`):** see §2.2. |
| **A4** | **Empirical / Epigraphic / Statistical Ceiling** | **`50`** *(49 skill)* | **`56`** *(54 skill)* | `21` `"Not a word."` (`20` explicit + `*301-*301` split-face nodules `HTWa1029–1030`, `26` tok) + `5` concatenated logogram/fraction strings (`5` tok) + `3` non-Cretan/doubtful/illegible (`PI-MI-TI-TA-RA₂` [2], `VIN-MI`, `E-TA2-QE`) + `3` multi-starred (`*188-*86`, `*355-E-*354`, `*86-SI-*118-KA`) + `3` damaged `len=2` starred (`I-*308`, `RE-*86`, `SE-*332`) + `15` isolated `len=2` dotted/doubtful/Cypro-Minoan hapaxes (`A-DA, A-SI, DA-KI, DA-KU, KU-PI, NI-MI, NI-RA, PO-SA, RE-TI, SA-PO, TA-KE, TI-MA, TO-ME, TU-SU, U-TE`). |

### 2.2 High-Leverage Single-`*`-Sign Bottlenecks (`A3b`)

| Bottleneck Sign | Status on File | Tractable Word(s) Unlocked | Structural Hook |
| --- | --- | --- | --- |
| **`*323`** | Unresolved | `SA-*323-MI` (`HT29`) + `HT31`/`HT96a` | Highest cross-document unresolved syllabic bottleneck (`3` Bucket 1 entries). |
| **`*331`** | Unresolved | `NU-DU-*331` (`HT40`) | Whole, undotted tablet heading (`NU-DU-*331 · TE · GRA 207`). |
| **`*342`** | Unresolved | `PA-*342-I` (`HT43`) | Whole, undotted `3`-sign entry between dividers. |
| **`*22F`** | Logogram `CAPf` | `ZU-*22F-DI` (`HT101`) | Undotted tablet heading; Judson (2017) flags syllabic usage. |
| **`*349`** | Unresolved | `A-TO-*349-TO-I` (`KH11`) | `len = 5`, `-TO-I` gentilic; testable against Melena's `*349 = jo`. |
| **`*301`** | `na` (`0.80`) | `A-*301-KI-TA-A` (`TYZb4`), `*301-NA` (`KH5`) | Tests `A-NA-KI-TA-A` (`len = 5` pithos) with zero new sign conjecture. |
| **`*305`** | `da` (`0.60`) | `RI-*305` (`HT146`) | Whole, undotted `RI-DA` (`30` list); subject to `len = 2` + WP4 firewall. |
| **`*164` / `*86`** | Tentative (`0.30`) / Retired (`0.0`) | `*164-RI-DA` (`THEZg15`), `*86-SI-NI` (`HT140`) | Cloth logogram on loom weight (`*164`) vs. Uchitel ship+`SI`+`NI` split (`*86`, syllabic value retired). |
| **`*321` / `*345` / `*806`** | Unresolved | `KU-*321` (`ZA18a`), `JA-*345` (`HT119`), `*806-VIN` (`PYR1`) | Undotted `len = 2` / wine-qualifier frames awaiting independent sign locks. |

---

## 3. Bucket 2—Remaining Intact Signs, Ligatures & Metrology (`131` Types, `271` Tokens)

### 3.1 Three-Tier Partition (`B1 + B2 + B3 = 131`)

| Tier | Sub-Tier | Types | Tokens | Cross-Site | Disposition |
| --- | --- | ---: | ---: | ---: | --- |
| **B1a–c** | Compositional ligatures (`55` `component_read` + `9` `unread`/`unlisted` with read components) & `value_on_file` (`JU`, `*320`) | **`66`** | **`99`** | `6` | Immediate compositional/promotion wave (`16` already glossed in `translations.json`). |
| **B1d** | Mechanical metrology & fractions (`24` Linear A fraction strings + `DOUBLE MINA`) | **`25`** | **`50`** | `4` | Deterministic normalization against `sign_values.json` `fractions`. |
| **B2** | Priority standalone signs & syllabograms (`freq ≥ 2` or quantified/structurally locked) | **`20`** | **`48`** | `4` | Targeted visual, distributional, seal-network, and `CH ↔ LA` research wave. |
| **B3** | Non-lexical artifacts (`—` [54], tally strokes, numerals, `\U0001076b`, `*811`), word-split ghosts (`ME`, `NA`), and isolated `freq = 1` countermarks/marks (`*365–*369, *371, *800, *809, MI, RA₂, JE, *323, 𐁁`) | **`20`** | **`74`** | `2` | `7` types (`61` tok) excluded via corpus hygiene; `13` types (`13` tok) sit at the empirical ceiling. |

### 3.2 High-Leverage Compositional Patterns & Seal-Network Locks
- **Unified Fraction-Rider Ligature Rule (`18` ligatures, `29` tokens):** One metrological rule (`+E = 1/4`, `+F = 1/8`, `+B = 1/5`, `+K = 1/10`, `+H = 1/16`, `+L = A709`, `+L2 = 1/20`, `+L4 = 1/40`, `+Ω = A713`) resolves `7` `GRA+` ligatures (`12` tok), the entire `5`-item Malia `HIDE+` 2×2 paradigm (`MA4a/6a`), `*412+E/F` + `*405+Ω` (`MA10a/b`), `OLE+E`, and `CYP+K`.
- **Recurring Adjunct Leverage:** Beyond fractions, `+RO` (`4` types / `6` tok), `+DA` (`4/5`), `+KI` (`4/5`), `+QE` (`4/4`), `+SE` (`4/4`), `+SI` (`7/9`), and `+TE` (`VIN+TE`, `TE+RO`) recur directly across solved `lexicon.json` ligatures (`47` already read).
- **New SigLA Seal-Network Lock on `#1` Ligature `*301+*311` (`10` tokens):** `CMS V Supp. 1A no. 156` (`12` Khania roundels, `51` impressions) stamps *exclusively* `*301+*311` (`8` roundels), lexicon `MI+*301` (`2`), and `*322` (`2`), anchoring `*301+*311` inside the `*301` (`nawā`) camp/ration bureau.
- **Top-10 Priority Standalone Signs (`B2`, `34` tokens):**
  1. **`O`** (`16` tok, CS: HT/KH/KN): `10/11` Khania roundels share `CMS V 236 / V Supp. 1A 144, 163` with `5` tripod-vessel roundels (`*408/*409/*411-VS`), falsifying LB `o-pe-ro` and locking a container/measure domain (`HT113 O 2½`).
  2. **`*334`** (`2` tok, `KH6/7a`): animate ration-recipient receiving `¼–½ CYP+D` beside `*22M`/`VIR+*313b`.
  3. **`*328`** (`2` tok, MM II `PHWc46` `¹⁄₄`, `PHZb<47>`): exact visual cognate of **`CH 031 (re)`** (FMV 2022 App. 2).
  4. **`*82`** (`2` tok, `KHWa1003–1004` + `ZA4a E-*82 50`): `CMS V Supp. 1A no. 153` stamps *exclusively* `*82` (`2×`) and `A-KI-DA-RO` (`2×`, formerly read as the legume `*316+KI` with `DA+RO`).
  5. **`WI`** (`2` tok, CS: `HT102` `10` beside `MA-ZU` + `KNZg57b` ivory): counted recipient/personnel class on `HT102`.
  6. **`TA₂`** (`HT11a/137`, `KH29/60`): cross-site pre-commodity staple qualifier (`TA₂ GRA`, `TA₂-CYP`).
  7. **`*348`** (`KH11 .3`): exact columnar parallel to tribute `SI` before `CYP 𐝇𐝉`.
  8. **`*339`** (`PH15a/12a`): `*318`-family pictograph beside `VIR`/`HIDE`.
  9. **`*346`** (`HT122b`): heading transaction sign before `VIR+[?]`.
  10. **Structural Closures (`A` [`6` tok] & `NE` [`3` tok]):** `CMS II,6 no. 142` (`19/20` multi-sign names) + `HT37` close `A` as an abbreviated personal/institutional name rather than a commodity; reclassifying `HTZd156`'s `2` `NE` tokens to `*319` leaves `HTZf168` (`NE / DA`) as the sole remaining token.

---

## 4. Bucket 3—Untranslated Intact-Bearing Documents (`114` Records)

| Tier | Sub-Tier | Records | Scope & Readiness |
| --- | --- | ---: | --- |
| **C1** | **Zero-Blocker `100%` Covered** (`14` `intact ≥ 2` + `14` `intact = 1, syl = 1`) | **`28`** | `14` intact receipts/tablets/sealings ready immediately (`HT146`, `HTWa1021bis`, `HTWb229`, `HTWc<3018>`, `ZO1`, `8` Khania vessel roundels, `HTWa1029–1030` tags); `7` partial/paired tablets (`HT52a`, `KH12`, `ZA12a/b`, `HT128b`, `HT45a`, `PEZb7`); `4` heavy-damage (`KH8`, `KH73`, `MA2b`, `ARKH4b`); `2` false-`100%` Troy stubs (`TROZg1–2`). |
| **C2** | **High-ROI `1–2` Blocker, Multi-Syllabic, Ritual & 4-Sided-Bar Queue** | **`39`** | `5` effective-`100%` tablets blocked only by `—`/fractions/`DOUBLE MINA` (`HT50a, PH1a, KH61, HT45b, PH8a`); `7` multi-syllabic ledgers (`HT128a, HT25b, PE2, HT16, KH11, HT26b, TY3a`); `12` `50%–89%` 1–2 blocker docs (`KNZg57b` ivory, `THEZg5` ostracon, `THEZg16` triton, `HTZf168` metal, `HT110b, HT58, ZA18a, ZA1a, HT113, HT39, HT107, PH28b`); `6` `CH↔LA` 4-sided bars & `0%→100%` compositional unlocks (`MA10a/b, PK3, MA4a, HT22, HT114b`); `9` clean `0%` ritual/vessel/roundel/tablet texts (`SYZa10, IOZa<1>, GOWc1a, THEZb13, TYZb4, PHZb5, PKZb25, LAZb1(bis), THE9`). |
| **C3** | **Low-Coverage / Artifact / Heavy-Damage / Nodule Ceiling** | **`47`** | `17` confirmed `"Not a word."` parser artifacts (`C3a`), `10` RILA-S1 doubtful/Cypro-Minoan/worn vessels (`C3b`), `5` terse 1–2 sign nodules/roundels (`C3c`), `9` heavy-damage 1-token/tally fragments (`C3d`), `6` heavy-damage/unresolved-star/concatenated-logogram tablets (`C3e`). |

*Note: `9` Bucket 3 records already have a translated recto/verso partner (`KNZg57b↔a`, `HT110b↔a`, `HT25b↔a`, `HT26b↔a`, `PH28b↔a`, `TY3a↔b`, `HT114b↔a`, `HT24b↔a`, `ZA21a↔b`), and filing just `5` non-lexical Bucket 2 tokens (`—`, `𐝍`, `DOUBLE MINA`, `𐝇𐝉`, `𐝉`) removes blockers across `18` Bucket 3 records.*

---

## 5. Seven Empirically Calibrated Falsification Gates

No unread form may be promoted into `lexicon.json`, `onomasticon.json`, or `translations.json` without passing all seven guardrails (see [[docs/cretan-hieroglyphic-statistics|§8–§13]] and [[docs/confidence|Confidence]]):

1. **Bare-3C Saturation Ceiling (`gm54`):** Bare 3-consonant Semitic matching on unread LA hapaxes hits `20/24` (`83.3%`) vs. `19.0/24` (`79.2%`) random null (`p = 0.4286`). Bare consonantal matches on unanchored `len ≤ 3` hapaxes are rejected; promotion requires Shoresh decoy-calibrated `p < 0.05` (competitors enabled) plus `≥ 2` independent structural locks (paradigm commutation, semantic-slot/commodity lock, LB/CH continuity, or `len ≥ 4` vocalic alignment). Isolated `len = 2` hapaxes are ineligible absent a virtual bilingual.
2. **Vowel-Mutation & `1`-Unknown Ceiling (`gm58`, `gm60`, `gm66`):** Exhaustive `a~e`/`e~i`/`o~u` relaxation over `69` clean `len ≥ 3` `unread_words.json` entries produced `0` undamaged promotions (`0/26` `len ≥ 4` passed Shoresh `p_max < 0.05`; `gm56_1unk`: `0/850`). Zero promotions from vowel relaxation or single-word `*`-sign substitution alone.
3. **Kerr's Onomastic Firewall (`WP4`):** `45.8%` (`341/745`) of the lexicon is onomastic (`92.5%` of Hurro-Urartian and `92.3%` of Egyptian entries sit here, while Core Grammar & Admin is `96.3%` Semitic). Unetymologized roster entries (`WORD 1`) are quarantined in `onomasticon.json` as unverified PNs rather than forced into lexical glosses.
4. **Melchert's Intact-Only Gate (`WP2`):** Mandatory `break_check.py` + `word_in_context.py` + SigLA crop + GORILA apparatus inspection before any doublet, variant, or promotion. Dotted/erased/broken-edge forms cannot anchor new sign values or `Tier ≥ 2` readings.
5. **Schirru's Bound-Morphology & Phonotactic Laws (`WP3`):** Proposed segmentations must respect the exceptionless `-RE` back/low law (`22/22`, Fisher `p = 4×10⁻⁵`) and `-NA/-NE` front/back conditioning (`p = 0.0483`).
6. **Maras & Tronci Translation Gates (`WP5`):** Ritual vessels map explicitly to Maras's 4-slot Sacred Coefficient with bracketed restorations separated from intact text; institutional titles obey the Pyrgi rule; accounting lines/nodules never receive forced finite verbs.
7. **Symmetric 5-Family Rival + Linear B Control:** Every lexical candidate is tested symmetrically against Semitic, Egyptian, Anatolian/Luwian, Hurrian (+ Hattic), and Greek/Pre-Greek (`Beekes`/`EDG`/`Rosół`), plus a Linear B administrative control, entering strictly at **Tier 1 (`SPECULATIVE`)**.

---

## 6. Quantitative Coverage Ceiling Model

All syllabic and all-intact percentages below are anchored to the canonical `kaphtor/data/linear-a/` denominators reported live in [[wiki/linear-a/counts|Counts]] (`629` intact syllabic types / `914` tokens; `874` all-intact types / `2,728` tokens; `1,719` all records / `766` LA intact-bearing pool [`768` incl. `TROZg1–2`]). Non-lexical hygiene (`30` punct/fraction types [`108` tok] + `21` `"Not a word."` [`26` tok, incl. `*301-*301`]) is tracked separately in the **Total Accounted-For** row so formatting glyphs never inflate linguistic coverage.

| Milestone / Metric | Baseline (Lex-only / Combined) | Conservative | Realistic Target | Theoretical Upper Bound |
| --- | ---: | ---: | ---: | ---: |
| **After Wave 1** *(Reconciliation, Compositional Ligatures, Zero-Blocker Docs)* | — | `+15` B1, `+18` B2, `+26` docs | `+28` B1, `+26` B2, `+38` docs | `+35` B1, `+32` B2, `+40` docs |
| ↳ Intact Syllabic Types (`N = 629`) | `516` (`82.0%`) / `532` (`84.6%`) | `531` (`84.4%`) | **`544` (`86.5%`)** | `551` (`87.6%`) |
| ↳ Intact Syllabic Tokens (`N = 914`) | `792` (`86.7%`) / `811` (`88.7%`) | `809` (`88.5%`) | **`824` (`90.2%`)** | `831` (`90.9%`) |
| ↳ All-Intact Types (`N = 874`, lexical/sign) | `630` (`72.1%`) / `665` (`76.1%`) | `663` (`75.9%`) | **`684` (`78.3%`)** | `697` (`79.7%`) |
| ↳ All-Intact Tokens (`N = 2,728`, lexical/sign) | `2,335` (`85.6%`) / `2,387` (`87.5%`) | `2,384` (`87.4%`) | **`2,409` (`88.3%`)** | `2,424` (`88.9%`) |
| ↳ Translated Records (`1,719` all / `766` LA intact) | `654` (`38.0%` / `85.4%`) | `680` (`39.6%` / `88.8%`) | **`692` (`40.3%` / `90.3%`)** | `694` (`40.4%` / `90.6%`) |
| **After Wave 2** *(Morphology, Top Logograms, 1–2 Blocker Docs, PN Firewall)* | — | `+4` B1, `+10` B2, `+14` docs | `+17` B1, `+25` B2, `+24` docs | `+32` B1, `+42` B2, `+36` docs |
| ↳ Intact Syllabic Types (`N = 629`) | `516` (`82.0%`) | `535` (`85.1%`) | **`561` (`89.2%`)** | `583` (`92.7%`) |
| ↳ Intact Syllabic Tokens (`N = 914`) | `792` (`86.7%`) | `813` (`88.9%`) | **`841` (`92.0%`)** | `863` (`94.4%`) |
| ↳ *Clean Undotted LA Syllabic (`N = 560`)* | `516` (`92.1%`) | `535` (`95.5%`) | **`549` (`98.0%`)** | `558` (`99.6%`) |
| ↳ All-Intact Types (`N = 874`, lexical/sign) | `630` (`72.1%`) | `677` (`77.5%`) | **`726` (`83.1%`)** | `771` (`88.2%`) |
| ↳ All-Intact Tokens (`N = 2,728`, lexical/sign) | `2,335` (`85.6%`) | `2,408` (`88.3%`) | **`2,478` (`90.8%`)** | `2,538` (`93.0%`) |
| ↳ *Total Accounted-For (`+30` punct/frac + `21` non-words)* | `681` (`77.9%`) / `2,469` (`90.5%`) | `728` (`83.3%`) / `2,542` (`93.2%`) | **`777` (`88.9%`) / `2,612` (`95.7%`)** | `822` (`94.1%`) / `2,672` (`97.9%`) |
| ↳ Translated Records (`1,719` all / `766` LA intact) | `654` (`38.0%` / `85.4%`) | `694` (`40.4%` / `90.6%`) | **`716` (`41.7%` / `93.5%`)** | `730` (`42.5%` / `95.3%`) |
| **Wave 3 — Hard Empirical Ceiling** *(Unsolvable Without New Finds)* | — | `146` types / `72` LA docs | **`97` types (`11.1%`) / `116` tok (`4.3%`) / `50` LA docs** | `52` types / `36` LA docs |

### Why Wave 3 Is a Permanent Mathematical Floor
Crossing beyond **`~89.3%` raw intact syllabic types (`~98.0%` clean undotted)**, **`~90.9%` all-intact lexical/sign tokens (`~95.8%` accounted-for)**, or **`~41.7%` of all corpus records (`~93.5%` of the intact-bearing LA pool)** is blocked by four independent information-theoretic limits until new inscriptions, tablet joins, or bilinguals are excavated:

1. **Primary GORILA Damage (`22–47` Bucket 1 types):** Dotted, erased, or edge-broken readings cannot establish sound laws or `Tier ≥ 2` etymologies.
2. **2C/3C Saturation (`gm54`):** Unanchored `len = 2` hapaxes (`15` dotted/doubtful) and bare `3C` hapaxes (`79.2%` random Semitic hit rate) lack the bits of information needed to separate signal from noise across five contact families.
3. **Zero-Degree-of-Freedom Hapax Signs (`13` Bucket 2 marks + opaque partial ligatures):** Single-occurrence nodule countermarks and vessel marks with no arithmetic or recurring seal network offer zero cross-validation (`gm56_1unk`).
4. **Isolated Single-Item & Fragmentary Records (`50` LA intact-bearing docs + `951` non-Bucket-3 records):** Single-sign sealings, broken scraps, and isolated vessel handles cannot yield defensible clause-level translations under Tronci's syntax gates.
