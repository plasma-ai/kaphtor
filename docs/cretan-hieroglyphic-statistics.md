---
name: docs/cretan-hieroglyphic-statistics
title: "Cretan Hieroglyphic Statistical Evidence & Control Reference"
desc: "Quantitative evidence ledger for Cretan Hieroglyphic (397 records (331 CHIC + 64 post-CHIC + 2 reference), 92 sign values (the coverage map gives 91.4% of Linear A tokens), 309 lexicon entries, 284 translations): phonotactic holdouts, Minoan 3-vowel triangle & imāla placebo controls, 7-family morphology benchmarks, pan-Cretan replication, seal combinatorial grammar, FMV graphic-replacement proofs, logo-syllabic dual-use & binary fraction laws, and hard empirical negative controls."
tags: [docs, cretan-hieroglyphic, statistics, phonology, morphology, aegean]
authors: "di Mino"
created: 2026-12-05T22:12:00Z
updated: 2027-01-02T05:19:15Z
---

# Cretan Hieroglyphic Statistical Evidence & Control Reference

> **Scope:** Living quantitative reference for Cretan Hieroglyphic (`CHIC` + post-CHIC, `397` records; `129` signs, `92` active phonetic hypotheses across `96` tracked signs (the coverage map gives `91.4%` of Linear A token mass); `309` lexicon entries; `284` tiered translations). Pairs directly with [[docs/cretan-hieroglyphic-guide|Cretan Hieroglyphic Guide]], [[data/linear-a/cretan-hieroglyphic/_index|data/linear-a/cretan-hieroglyphic/]], and [[models/cretan-hieroglyphic-kernel/README|models/cretan-hieroglyphic-kernel/]]. All `CH → Linear A` analyses enforce `merge_into_linear_a: false` and `promotion_allowed: false`.

Rows keep the sign values in force when each test was run; current values are in
`cretan_hieroglyphic_sign_values.json`.

---

## 1. Global Phonotactic & Out-of-Sample Holdout Benchmarks (`CH → Linear A`)

All bigram-PMI scores use authenticity-filtered CH (`CHIC_270` and `CHIC_307` doubted seals excluded, emblems `044-049 / 044-005 / 046-044` isolated) evaluated against intact non-`*Za*` Linear A bigrams with seeded anchor-shuffle nulls (`n_perm = 500–2,000`).

| Table State | Active Signs (CV) | LA Token Coverage | `M5` `ALL z` | `M5` `CLAY z` | `M5` `SEAL z` | `Post-CHIC p` | `Unseen p` | `M3` (`e→i, o→u`) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `Expanded-14` core | `14` (`13` CV) | `39.9%` strict / `41.5%` coarse | `+2.72` | — | — | — | `0.0133` | — |
| `Active-39` (`+005=za, 039=di, 013=ra`) | `39` (`37` CV) | `79.4%` (`29/52`) | `+4.96` (`+5.36` @500) | `+4.27` | `+3.91` | `0.0110` | `0.0200` | — |
| `M5 Active-41` (`+072=pa, 012=u`) | `41` (`39` CV) | `83.1%` (`31/52`) | **`+5.43`** (`@2k`) | **`+4.84`** | **`+4.23`** | **`0.0030`** | **`0.0075`** | `+3.88` (`Post 0.0035`) |
| **Live `Active-42` (`+009=i`, `387`-rec)** | **`42` (`40` CV)** | **`83.1%` (`31/52`)** | **`+5.88`** (`214/292`) | **`+5.52`** (`@2k`) | **`+4.30`** | **`0.0020`** | **`0.0040`** | **`+5.16`** (`233/292`, `Post/Unseen 0.0060`) |
| **Expanded `397`-rec (`+10` Post-CHIC)** | **`42` (`40` CV)** | **`83.1%` (`31/52`)** | **`+6.14`** *(FMV-7 excl.)* | **`+5.52`** | **`+4.30`** | **`0.0015`** (`z=+2.92`) | **`0.0015`** (`M3 z=+2.67`) | **`M3 POST z=+3.01 (p=0.0015)`** |

- **Individual ablations (`n_perm = 2,000`):** Plate-verified `072 = pa` (`CHIC_098 a` & `PE_He_009 a` medial, intact `L1 = 0.26`) holds `#1/50` Full `LocPMI` (`+0.77, 5/5` M5; `+0.85, 5/5` M3; rival `wi` `#26/50 -4.00, 2/5`); `012 = u` hits `4/4` positive (`u-ki +0.79, u-re +0.84, u-ti +2.32, u-na +2.85`); `009 = i` is unanimous `#1/50` Firm-13 in `M5` (`+3.23`, `Loc +0.89 7/7`, `L1 = 0.40`) and `#1/37` in `M3` (`+2.63`, `Loc +0.73 7/7`, `L1 = 0.32`).
- **FMV 7-document boundary quarantine (`#006, #010, #014, #019, #048, #068, #122` excluded):** Preserves `M5 ALL z = +6.14 (p = 0.0005)`, `M3 ALL z = +5.23 (p = 0.0005)`, `POST z = +4.18 (p = 0.0005)`, `UNSEEN z = +3.76 (p = 0.0010)`.

---

## 2. The Minoan Vowel Triangle & Archiphonemic Law (`15`-Scheme & `10`-Pair Placebo Control)

**Core Phonological Finding:**

- Minoan phonology across `CH → Linear A` matches a **3-vowel Semitic substrate (`a, i, u` rigidly distinct, `o` vestigial at `3.1%`)** written in a 5-vowel Aegean syllabary where `e`-signs split between **lowered `/i/` (`e~i`, `p = 0.0339`)** and ***imāla*-fronted `/a/` (`a~e`, especially `ra~re` / `na~ne` across `CH ↔ LA`, `z_tot = +4.60`)**.
- That single split explains why `CH 013 = ra ↔ LA re` (`KA-TA*-RA/KA-TA-RE`) and `CH 056-070-040 = DU-NA*-MI* ↔ LA DU-NE-MI ↔ DU-NI-MI` form one continuous phonological chain without forcing ad hoc sign swaps.

### 2.1 Linear A Empirical Vowel Frequencies (`396` Intact `len ≥ 3` Word Types)
- **`a = 42.0%`**, **`i = 24.7%`**, **`u = 16.4%`** (cardinal `{a, i, u}` = **`83.1%`**), **`e = 13.8%`**, **`o = 3.1%`** (vestigial, matching `0/5` `o`-row signs in CH).

### 2.2 Internal Linear A `10`-Single-Pair Placebo Control (`500`-Run Empirical-Vowel Null)

| Single-Pair Merger | Obs Pairs (`len ≥ 3`) | Null Mean | Obs/Exp | `z_excess` | `p_emp` | SameSite / SameRoot | Attested Spelling Pairs |
| --- | ---: | ---: | ---: | ---: | ---: | :---: | --- |
| **`e~i` (Front M3)** | **`3`** | `0.8` | **`4.00×`** | **`+2.66`** | **`0.0339`** | `2 / 2` | `KI-RE-TA₂ ↔ KI-RI-TA₂`, `TA-NA-TE ↔ TA-NA-TI`, `U-TA-I-SE ↔ U-TA-I-SI` (+ `PK 1 MA-TE-TI ↔ MA-TI-TI`, `HT 127a DU-NE-MI ↔ DU-NI-MI`) |
| **`a~e` (*imāla*)** | **`4`** | `1.4` | **`2.79×`** | **`+2.11`** | `0.0619` | `2 / 1` | `QA-KU-RE ↔ QE-KU-RE`, `JA-SA-SA-RA-MA ↔ -ME`, `DI-RA-DI-NA ↔ DI-RE-DI-NA`, `DA-TA-RA ↔ -RE` |
| `a~i` (Cardinal) | `4` | `3.6` | `1.10×` | `+0.18` | `0.4711` | `4 / 1` | Zero excess (cardinal separation) |
| `a~u` (Cardinal) | `1` | `1.8` | `0.55×` | `-0.61` | `0.8483` | `1 / 0` | Zero excess (cardinal separation) |
| `i~u` (Cardinal) | `0` | `0.9` | `0.00×` | `-1.00` | `1.0000` | `0 / 0` | Zero excess (cardinal separation) |
| `o~u` (Back M3) | `0` | `0.1` | `0.00×` | `-0.30` | `1.0000` | `0 / 0` | Underpowered (`o = 3.1%`) |

### 2.3 Exhaustive `15`-Scheme `5 → 3` `CH ↔ Linear A` Cross-Script Convergence (`300`-Run CH-Shuffle Null)
- Strict `M5` baseline on `115` intact `40`-CV CH words: **`16/115`** exact LA hits (`2` `len ≥ 3`).
- **`a~e, i~o` (`#1 / 15`):** `+9` new hits vs. `5.76` null (`z_new = +1.36`, **`z_tot = +4.60, p_tot = 0.0033`**), tripling `len ≥ 3` matches **`2 → 6`** (`RA-TI* ↔ RE-TI`, `KA-TA*-RA ↔ KA-TA-RE`, `A-SA-RE ↔ A-SA-RA₂`, `DU-RE ↔ DU-RA`, `RU*-RE ↔ RU-RA₂`, `DU-NA*-MI* ↔ DU-NE-MI`, `E*-JA ↔ A-JA/A-JE`). `RA-TI*` is the group of CHIC_264 read from the other end; the lexicon reads it `A*-TI*-RA`.
- **`e~i, o~u` (`M3`):** `+4` `len = 2` hits (`TI-KI/TE-KE`, `DA-RI/DA-RE`, `PA-DI/PA-DE`, `E-JA/I-JA`) vs. `4.55` null (`z_new = -0.27`, `z_tot = +3.61, p_tot = 0.0033`, `0` new `len ≥ 3` hits).

### 2.4 Regional Linear A Vowel Stratigraphy

| Linear A Site | Words | `a%` | `e%` | `i%` | `o%` | `u%` | `e/(e+i)` | `o/(o+u)` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Haghia Triada | `303` | `39.7` | `11.7` | `21.3` | `6.1` | `21.2` | `35.4%` | `22.4%` |
| Zakros | `69` | `38.3` | `18.2` | `26.1` | `3.2` | `14.2` | `41.1%` | `18.2%` |
| Knossos | `39` | `50.4` | `12.4` | `21.7` | `1.6` | `14.0` | `36.4%` | `10.0%` |
| Palaikastro | `31` | `48.3` | `14.4` | `25.4` | `2.5` | `9.3` | `36.2%` | `21.4%` |
| Khania | `34` | `44.3` | `14.2` | `27.4` | `0.9` | `13.2` | `34.1%` | `6.7%` |
| Phaistos | `28` | `38.8` | `12.9` | `34.1` | `4.7` | `9.4` | `27.5%` | `33.3%` |
| Arkhanes | `14` | `37.8` | `6.7` | `28.9` | `6.7` | `20.0` | `18.8%` | `25.0%` |
| Iouktas | `11` | `46.8` | `12.9` | `29.0` | `0.0` | `11.3` | `30.8%` | `0.0%` |

*(Palaikastro's `e/(e+i) = 36.2%` matches Knossos `36.4%` and Haghia Triada `35.4%`, refuting a pan-East-Crete `e`-inflation hypothesis.)*

---

## 3. Independent Non-Linear-A 7-Family Morphology Ruler (`ch_kernel.py` `View D`, `Test L3`, & LOO Ablation)

Evaluated strictly on [[models/cretan-hieroglyphic-kernel/README|models/cretan-hieroglyphic-kernel/ch_kernel.py]] (`BoundAffixModel` trained on 7 external language families—zero Linear A data; historical `n = 286` pre-italics benchmark snapshot below; see `models/cretan-hieroglyphic-kernel/README.md` for the live pinned `n = 222` CHIC-italics-filtered `runs/ch-kernel-ledger.json` with `16`-sign core `M = +3.09` / `Exp24` `25`-sign `M = +7.52`).

| Sign Table & Corpus State | View D `ALL` (`B = 5,000`) | Winner / Runner-Up | Semitic Margin `M` | `p_M` | Notes |
| --- | --- | --- | ---: | ---: | --- |
| **`Expanded-14` (`13` core CV, `n = 286`)** | `3/11` pre, `6/21` suf | **Semitic** / Hurrian | **`+2.96`** | **`0.01480`** | Pinned ledger (`31` raw transitions: `11` pre, `20` suf, `pre_rate = 0.3548`) |
| **`Exp24` (`22` frozen CV, `n = 286`, `EXPLORATORY`)** | `6/11` pre, `9/21` suf | **Semitic** / Hattic | **`+9.62`** | **`0.00340`** | `z_M = +2.076`; `Test L3` 100% monotonic (`+9.62 → +7.66 → +3.44 → +3.11`) |
| **Live `Active-40 CV` (`397`-rec, `29` tr)** | `6/10` pre, `15/20` suf | **Semitic** / Hurrian | **`+6.35`** | `0.0522` | Strict `122` words (`22` tr): Semitic `#1` (`+2.25`); `+028=u` lifts to `+7.00` |
| **Live `Active-40` minus redup. `070=na`** | `6/10` pre, `13/20` suf | **Semitic** / Hurrian | **`+10.13`** | **`0.0090`** | Beats `Exp24`; removes stem-final reduplication artifact (`du-na* → du-na*-na*`) |

- **Top Independent Semitic Morphological Pillars (LOO `n_perm = 2,000`):** **`CH 057 = da` (`ΔM = +5.539`, `#1` pillar)**, **`038 = ja` (`+3.085`)**, **`040 = mi` (`+1.931`)**, **`031 = re` (`+1.911`)**, **`025 = te` (`+1.577`)**, **`092 = ru` (`+1.516`)**, **`034 = su` (`+0.483`)**.
- **Reduplication Artifact Diagnosis & Symmetric Non-Reduplicative Control (`B = 5,000`, `n = 286`):** The sole major drags (`CH 070 = na` `-3.779`, `049 = ta` `-1.372`) stem from stem-final reduplication (`056-070 du-na* → 056-070-070` and `028-049 → 028-049-049`). Applying a symmetric non-reduplicative filter uniformly across **all 7 external training families, Linear B, and CH** strengthens the Linear B Greek gate (`M = +498.38 → +499.68, p_M = 0.01898`), sets CH `pre_rate = 0.3793` (`29` transitions), lifts live **`Active-40 CV` by `+2.37 LL` (`M = +4.11 → +6.48, p_cv = 0.04239, p_M = 0.06899`; `+028=u`: `+7.13`)**, and preserves **`12/12` (`100%`) Semitic `#1/7` wins** across both `CHIC-129` and `FMV-98` (`Exp14 p_M = 0.0148–0.0178`, `Exp24 p_M = 0.0034–0.0056`).
- **`CH-Test L3` Corruption Curve (`n = 286`, `0% → 10% → 20% → 30%`):** Strictly monotonic on **both** `Expanded-14` (`M = +2.96 → +2.20 → +1.00 → -0.64`; LA bigram `z = +2.34 → +1.72 → +0.88 → +0.09`) and `Exp24` (`M = +9.62 → +7.66 → +3.44 → +3.11`; LA bigram `z = +5.33 → +4.11 → +2.32 → +0.46`).
- **`CHIC → Post-CHIC` Holdout (`n_train = 266`, `n_post = 29`, `n_unseen = 20`):** Full Post-CHIC `z = +2.30, p = 0.0090`; strictly unseen `z = +1.77, p = 0.0440`.

---

## 4. Pan-Cretan Sub-Corpus & Cross-Site Replication

### 4.1 Lexically Disjoint 4-Archive CH Clay Replication (`n_perm = 500`)
- **`0` intact multi-sign words are shared between any pair of CH clay archives (`150` clay docs)**, yet all `6` CH sub-corpora independently pass Linear A alignment (`p = 0.0020–0.0180`):
  - `KN_CLAY` (`86` uniq words): **`z = +3.62, p = 0.0040`** (`73.7%` cov)
  - `MA_MU` (`23`): **`z = +2.15, p = 0.0180`** (`61.0%` cov)
  - `MA_PAL` (`16`): **`z = +2.20, p = 0.0120`** (**`84.4%` cov—`+23.4 pp` diachronic jump at Malia**)
  - `PE_CLAY` (`9`): **`z = +2.13, p = 0.0100`** (`79.3%` cov)
  - `SEAL` (`107`): **`z = +3.22, p = 0.0020`** | `SEALING` (`31`): **`z = +3.21, p = 0.0020`**
- **Site-specific CH sign enrichments:** `MA_PAL`: `013=ra` (`p = 0.0029`), `050=ti` (`p = 0.0030`), `016=ki` (`p = 0.0099`), `073=ku` (`p = 0.0102`); `KN_CLAY`-exclusive `054=ma` (`12:0:0:0, p = 0.0024`); `PE_CLAY` `039=di` & `033` (`p = 0.0005` each); `MA_MU` `051` (`p = 0.0049`), `041` (`p = 0.0183`).

### 4.2 Regional Linear A Site Affinity with Live `42`-Sign CH (`n_perm = 300`)
Independently clears `p < 0.05` across **four geographically distant Linear A archives**:

- **Haghia Triada** (`509` words): **`M5 z = +4.56 (p = 0.0033)`**, **`M3 z = +3.67 (p = 0.0033)`**
- **Khania** (`34`, West Crete): **`M5 z = +2.71 (p = 0.0033)`**, **`M3 z = +2.52 (p = 0.0133)`**
- **Palaikastro** (`32`, East Crete): **`M5 z = +2.13 (p = 0.0266)`**, **`M3 z = +2.98 (p = 0.0066)`** (`+0.85σ` lift)
- **Knossos** (`39`, North-Central): **`M5 z = +1.76 (p = 0.0465)`**, `M3 z = +0.29 (p = 0.3621)`
- Positive trends: **Phaistos** (`29`: `M5 +1.63 p = 0.0764`), **Zakros** (`79`: `M5 +1.45 p = 0.0831`).

---

## 5. Seal Combinatorial Grammar, Prestige Stratigraphy, & Accounting Laws

| Structural Law | Sample & Scope | Observed vs. Control | Exact `p`-Value |
| --- | --- | --- | ---: |
| **Hard-Stone Plural-Office Prism Law** | `45` Hard vs. `47` Soft multi-face prisms | `68.9%` (`31/45`, mean `1.93`) vs. `17.0%` (`8/47`, mean `1.04`) `≥2` formulas | **`6.62 × 10⁻⁷`** |
| **Clay-Archive vs. Seal/Sanctuary Fraction Split** | `55` fraction tokens (`301–309`) | Clay-bar `{Γ,Δ,Θ,Λ,Π}` `36:3` vs. Seal/Kato Syme `{Σ,Ϙ,⋋,⊙,ʒ}` `3:13` (`308 Ϙ` `5/5`, `309 ⋋` `3/3` `100%` seal/SY) | **`1.75 × 10⁻⁷`** |
| **Coupled Institutional Dyad A** | `112` multi-face seals | `038-010[-031] × 036-092[-031]`: `11` vs. `4.7` exp (`8/11` `-031` concord) | **`0.00040`** |
| **Coupled Institutional Dyad B** | `112` multi-face seals | `044-049 × 044-005`: `22` vs. `13.9` exp (`73.3%` co-occurrence) | **`0.00064`** |
| **`044-005` Hard-Stone Elite Enrichment** | `57` Hard vs. `46` Soft seals | `35.1%` vs. `8.7%` (`4.0×`; also `036-092-031 p = 0.0108`, `046-044 p = 0.0319`) | **`0.00199`** |
| **`044-005` Palace Stamping Enrichment** | `17` stamped clay sealings vs. `157` seal faces | `47.1%` (`8/17`) vs. `19.7%` (`31/157`) (`2.4×`) | **`0.02668`** |
| **Soft-Stone Prepalatial `095 = ra` Horizon** | `57` Hard vs. `46` Soft seals | `13.0%` (`6/46`) Soft vs. `1.8%` (`1/57`) Hard (`013` vs `095` `p = 0.0014`) | **`0.04299`** |
| **`94.0%` Free-Face Hapax Law** | `50` non-formula companion face types | `47/50` strict hapaxes (`a-ja 3×`, `a-ma-t* 2×`, `044-036-018 2×`) | — |
| **`CHIC #056` `~10%` `044-049` Portion Ledger** | `4/4` bulk rows (`258/2,623 = 9.84%`; first noted by `Facchetti 2008: 280 Fig. 7`; `CH 044` = *Petschaft* seal per `Karnava 2000`; `Ferrara & Cristiani 2016`; `Waal 2023`) | `10,000`-trial MC (`p_mean = 0.00030`, `p_max = 0.00040`, `p_CV = 0.00090`) | **`0.00030`** |
| **Malia Palace `CH 049 → CH 050` Arrow Flip** | `KN 25:4` vs. `MA/P 2:4` | Exact two-sided Fisher (`KN` vs all Malia `p = 0.03010`) | **`0.01609`** |
| **Clay-Only `042-…-011` Circumfix Law** | `4/4` clay vs. `0/6` seals | Replicated out-of-sample on `PE_Ha_003` (`a-ri*-i*`) | **`0.00476`** |
| **`CH 068` Clay-Initial Law** | `7:2` Clay:Seal (`70%` init, `0%` med) | Exact Fisher | **`0.0154`** |
| **`CH 061` Clay-Bulk & Thousands-Regime Law** | `45` tokens (`32` FIN, CLAY `p < 0.0001`) | `4/5` largest word-labeled numerals & `3/3` `1,000+` 3-sign words (`-061=ta` `#1/50` Final-only `10/11 +0.38`) | **`0.00082`** |
| **Linear A `-061` Bulk Control (Null)** | Direct logogram-free LA `BULK ≥100` | `0/5` (`0.0%`) final dental vs. `34/149` (`22.8%`) `SMALL` (ANY `3/8`, `p = 0.38`) | `0.5868` |
| **`CH 013` vs. `CH 031` Split** | Position (`44.0%` vs `74.6%` FIN) & Media | `5` co-occurring docs; `-031` sole multi-stem suffix (`5` stem-pairs, first isolated by `Facchetti & Negri 2003: 152`; `Facchetti 2008: 280 Fig. 6`) | **`0.0120` / `0.0413`** |

---

## 6. Four-Script Crosswalk & FMV Graphic-Replacement Calibrations (`CH ↔ LA ↔ PD ↔ AA`)

- **FMV (2022) "Missing `d`- & `k`-Series" Graphic-Replacement Proof:** `0/8` (`0.0%`) of CH's `d`- & `k`-series signs (`056=du, 057=da, 039=di, 027=da, 043=da; 047=ka, 016=ki, 073=ku`; `13.2%` intact CH tokens) are graphically conserved in Linear A vs. `15/32` (`46.9%`) across all other series (**exact Fisher `p = 0.01406`, `10,000`-shuffle `p_MC = 0.01470`**); on Core-13 alone, **`3/3` (`100%`)** of FMV-empty (`∅`) signs (`047=ka, 056=du, 073=ku`) hit FMV Table 1's 6 missing `d/k` syllables (**exact Fisher `p = 0.01399`**; all 40 CV `3/6` vs. `2/34`, **`p = 0.01784`, `p_MC = 0.01920`**).
- **FMV (2021 *BSA* p. 24) `CH 052 → CH 053` Double-Dissociation (`#125, #130`):** Reassigning plate-confirmed neck-less jugs `#125` & `#130` to `053` flips `#125` `0/2 (-2.50) → 2/2 (+1.44 M5, +1.19 M3)` as **`a-si*-su*-[045]`** (cf. `KH 9 A-SI-SU-PO-A`), lifts **`CH 052 = ne` `+11` ranks to `#1/50 (+1.30, 3/4)`** Full-40CV M5 (`me #45/50 -2.50`), keeps `CH 053 = si` `#1` FREE (`#3/50 +0.62, 10/11`), and leaves retained `#306.α` locked at `2/2 (+1.12 ne-ti*-ma)`.
- **Non-Archanes `CH 095` (*Wasservogel*) & Extrinsic `SM 137` Test:** On FMV's plate-confirmed non-Archanes bird faces (`#229.α 036-092-095` ↔ `036-092-031`; `#294.γ1 X 095-056-061-077`), **`CH 095 = ra` hits `2/2` (`#7/50 +0.23` M5)** while **`CH 095 = u` crashes `0/2` (`#25/50 -2.50`)**; FMV App. 3 `SM 137 = AB 50 (pu)` crashes **`0/3` (`-2.50`, `#37/50`)**.
- **FMV (2022) Appendix 2 (`49` syllabic `CH ↔ AB` pairs, `10,000` shuffles):** Classical anchors (`n = 13`): **`7/13` exact CV (`p = 0.0001`)**, `8/13` same consonant (`p = 0.0001`); blind statistical `Exp24` (`n = 8`): `0/8` exact (`p = 1.0000`), `2/8` same consonant (`p = 0.1559`); non-classical FMV pairs (`n = 39`): `0/39` pass `p < 0.05` LLO (`21/39` actively falsified).
- **`CH ↔ Phaistos Disc` Graphic-to-Phonetic Control (`10,000` shuffles):** `ADOPTED` pairs (`n = 5`): **`4/5` exact (`p = 0.00010`)**; all `11` valued graphic pairs: **`7/11` exact (`p = 0.00010`)**. Plate correction (`CHIC` p. 410): `CH 054` = `SM 50` two-handled amphora (`PROBABLE ma`), distinct from unnumbered `SM 74` cat mask (`AB 80 = PD 29 = AA 46 = ma`).
- **Blind Audit of FMV (2021) `144 → 98` Mergers & New Readings:** All `13` FMV syllabogram mergers affect only `7` intact non-emblem CH tokens (`0` for `074, 075, 080, 083, 085, 087`). Plate & phonetic double confirmation on **`CHIC #251 γ`** (Arkhanes gable `AM 1938.928`, p. 252): `094 → 019 (sa)` flips `e-ja (-2.50)` → **`sa-ja / ja-sa` (`+1.27` M5 / `+1.36` AE)** beside `042-019 (a-sa)` on face `β`. Plate `#305 α` (p. 285) confirms `CH 066` as double-stroke divider `||` (`042 || 016-062`). Blind phonetics supports `030 → 029 (te)` (`+0.97`) but refutes `015 → 012 (u)` (`#44/53 -2.50`) and `094 → 037 (wa)` (`#25/53 -1.17`).

---

## 7. Logo-Syllabic Dual-Use (`CHIC` p. 17), Binary Fractions, & Phonetic Adjuncts

Primary-plate audit of `9` `CHIC` plates (`p. 17` sign table + `#043`, `#045–#047`, `#053`, `#065–#068`, `#118`, `#122`) across all `33` logogram-bearing documents (`37` distinct `*NNN` logograms, `85` tokens):

- **`13` Primary-Plate Dual-Use Logo-Syllabic Pairs (`CHIC` p. 17):**
  - **`*151` = `CH 003` (*profile human head `VIR`, correcting prior horned-quadruped mislabel*)** → `CHIC #068` (`p. 123`) is a 5-man ration/banquet ledger (`*156 10` wine, `*151 5` men, `*175 1 ΠΠΠ` double-axe, `*153 15` wheat, `*154 8 ΠΠΠ` olives).
  - **`*152` = `CH 013` (`ra*`, *profile calf/animal head, correcting prior ovoid mislabel*)** → paired `1:1` with `092-031 1` (`ru*-re 1`, cf. `DULAT` `llú` / Akk. `lalû` *"suckling lamb/kid"*) on both `#065 b` and `#067 c`.
  - **`*155` = `CH 024` (`ni*`, *fig branch `FIC`*)** = exact CH precursor of Linear A dual-use `AB 30 ni = FIC`.
  - Remaining `10` verified pairs: `*154 ≈ 023` (`ri*`), `*160 ≈ 053` (`si*`, spotted amphora), `*170 = 074`, `*172 = 094`, `*173 = 093`, `*174 = 031` (`re`), `*175 = 042` (`a`, double-axe), `*176 = 050` (`ti*`, arrow/spear), `*177 = 062`, `*178 = 077` (`ru`, paired spotted sacks).
- **Zero-Contradiction Binary Fraction Proof (`304 Λ > 302 Δ > {303 Θ, 307 Σ}`):** All `9` compound fractions across Knossos (`#065–#067`), Malia (`#118`), and Phaistos (`#122`) plus Olivier & Godart's `4` official ligatures (`302+303`, `302+307`, `304+302`, `304+303`) obey strict transitive order matching Linear A's binary unit ladder (`304 Λ = 1/2`, `302 Δ = 1/4`, `303 Θ = 1/8`):
  - `#065 d`: `*158 1/4` + `*167 1/8` = **`*155 3/8`** (exact sum);
  - `#066 a`: `]6/8 → *167 5/8 → *155 4/8` (three consecutive descending eighths);
  - `#118 c`: `*155 4 3/4`, `*156 20 1/2`;
  - `#122 r.1` (Phaistos): `4 × 20 1/4 = 81` exact (`r.2` `25ΔΣ` locks `307 Σ < 1/4`).
- **Pre-Logogram Phonetic Adjuncts (`CHIC #065 b`, p. 119):** `042 *161 Θ` (`a` + oil/unguent vessel directly above bare `*161 300`) = exact CH precursor of Linear A `OLE+A` (`HT 2`); `CH 089` occurs `2/2` (`100%`) strictly before Knossos commodity logograms (`#065 b 089 *152 1`, `#047 b 089-044 *156 441`).
- **Decoded Commodity-Header Locks & Symmetric Controls:** `025-010` (`#043 a2`, `*153` GRA `32`, retired to `[025]-[010]` after `#043 a1` disproved `010/023` media-allography) carries exploratory LA `HT 91 TE-RI` under prior FMV `025=te, 010=ri`; `TA*-SA-RI*` (`#046 a`, `*166` chalice `100`) yields `0` Luwian / `0` Hittite / `0` Hurrian vs. `DULAT` `tỉšr` (*"cypress"*); `MI*-DA*` (`#118 b`) retains Luwian `*maddu-` (*"honey"*) beside PS `*mdd` / Ug. `md (III)`; `JA-KA-KA` (`#122`) stays `T0` unassigned (`0` PS/Luw/Hit/Hurr).

---

## 8. Post-CHIC Stub Audit & Corpus Provenance (`395` Records)

| Disposition | Count | Records & Primary-Source Basis |
| --- | ---: | --- |
| **Placeholder replaced with primary `CHIC` signs** | `1` | **`CMS_II_6230`** (`CMS II.6, no. 230` = `MP/94/2` = `PYR I (1/1) 02` = `#133bis`): primary **`070-019`** (`Del Freo 2008: 200 n. 6`; `Ferrara, Weingarten & Cadogan 2016, 2024 BSA item 11`); lifts kernel `n = 285 → 286`, transitions `29 → 31`, `Exp24 M = +9.38 → +9.62 (p_M = 0.00340)`. |
| **Upgraded `SOURCE_BLOCKED` → `TRANSCRIBED` (single sign)** | `1` | **`CMS_II_815`** (`CMS II.8.1 Nr. 15`, p. 161, `KSM P92/SF162`, MM IIA Knossos): isolated open human hand **`008`** (`default_stats_excluded: true`, `0` bigrams). |
| **Duplicate / concordance stubs (`default_stats_excluded: true`)** | `2` | **`CMS_V_Suppl_1B329`** (= `PE_I_1_3_001` `036-092`, `Krzyszkowska 2016: 125–128`); **`282_309_133_175_PYR_I_1_1_002`** (Del Freo 2024 summary of `CHIC #282, #309, #133, #175` + `CMS_II_6230`). |
| **Unreadable `]vest[` crumbs / unpublished / photo-only** | `7` | `PE_Hx_023–029` (`5`, MoDIA 9 ch. 15); `MA_V_S_1_3_002` (forthcoming `BCH`); `ZA_Yb_01_or_ZA_Yb_002` (photo only). |
| **Future primary-edition target (`3` Petras House Tomb seals)** | `3` | `PE_S_2_3_001`, `PE_S_1_3_001`, `PE_S_1_3_002` (`Krzyszkowska 2017: 149–151, Figs. 5–6`, MoDIA 21; `Del Freo, Rapport 2011–2015: 8`). |

---

## 9. Hard Empirical Ceilings & Saturation Negative Controls

| Negative Control / Ceiling Proof | Observed | Null / Control | `p`-Value |
| --- | ---: | ---: | ---: |
| **Final-4 Core-3-Vowel Slots (`nu, pu, wi, mu`) across `22` `n ≥ 3` unvalued signs** | **`0 / 22` clear** | `M5 + M3` dual kernel | — |
| **Blind 5-Family Acrophony Control (`25` Tier-A / `22` deduped icons, `10,000` shuffles)** | All 5 null (`Sem 3/22 C`, `Luw 2/10 C`, `Hur 1/6 C`, `Eg 2/22 C`, `Gk 1/22 C`) | Random assignment | `0.465–0.945` |
| **Systemic Egyptian Loan-Acrophony Control (`10,000` shuffles)** | `4/23` onset (`2/17` sure) | `2.77` null | `0.2925` |
| **Exhaustive `1`-Unknown `≥4`-Sign Frontier (`17 × 50 = 850` trials)** | **`0 / 850` LA**; `0/5` repeated signs agree | Bonferroni `0.0010` | — |
| **Exhaustive `100%`-Valued `≥4`-Sign Frontier (`13` words, Shoresh + 7 BA PN corpora)** | **`2 / 13` signal** (`I*-RU-RA-PI*` & `SU-DU-SA-TA*` `p_C = 0.020`) | `0/23` held-sign swaps hit | — |
| **Readable-Only `1`-Unknown Linear A Crossword (`len ≥ 3`)** | **`0` multi-hit signs** across `M5`, `M3`, `a~e`, and `3-vowel+imāla` (`67` intact words) | Agreement `≥ 2` words | — |
| **Knossos Linear B Cretan Toponyms (`32` toponyms vs. CH)** | **`0 / 32` exact** (`2/32` C-skel `p = 0.63`) | `2,000` shuffles | `1.0000` |
| **Beekes (2014) Pre-Greek Saturation (`1,106` entries vs. `22` `≥3`-C CH words)** | **`8 / 22` (`36.4%`)** | `9.30 / 22` (`42.3%`) | `0.7316` |
| **Bare `3-C` Semitic Saturation on Unread Linear A Hapaxes (`n = 24`)** | **`20 / 24` (`83.3%`)** | `19.0 / 24` (`79.2%`, `300`-run emp-3C) | `0.4286` |
| **Linear A `unread_words.json` (`69` clean `len ≥ 3`) `a~e` / `e~i` / `M3` Ceiling** | **`0` undamaged, undotted promotions** | `a~e`/`e~i` `p = 0.176`; `0/26` Shoresh | — |
| **Constrained Eblaite Rule E1 (`*n/*m` omission on `0`-SEM `3-C` CH words)** | **`0 / 7` (`0.0%`)** | `11.3%` SEM / `2.9%` SEM-only (`1k` runs) | `1.0000` |
| **Universal `KU-RO` Totaling Word in CH (`153` clay docs)** | **`1 / 153`** (`#057` `10+20+20=50`) | — | — |
| **`CH 042` Determinative Stripping Test (`89.5%` initial; testing `Ferrara 2018 §38`)** | `1/28` (`3.6%`) strip vs. `CH 028` `2/9` (`22.2%`) | Exact Fisher | `0.7718` |

---

## 10. Intact-Only Positional-Doublet & Allograph Controls (`Melchert 2027, Tables 2.1–2.3`)

Applying Melchert's (2027, pp. 91–96) positional-ratio, same-word contrast, and lexical-doublet audit strictly to **intact, unbracketed, undamaged, non-ligatured tokens** (`615` CH groups; `2,422` Linear A groups; filtering out broken-edge fragments before pairing):

### Cretan Hieroglyphic Contested Clusters

| Pair | Intact `n` | `IMFS` (`Init, Med, Fin, Stand`) | `χ²_pos` / `L1` | Same-Word | Intact Doublets | Ruling |
| --- | ---: | --- | ---: | ---: | --- | --- |
| **`049 vs 050`** | `113:23` | `[11,13,89,0]` vs `[8,5,10,0]` | `13.4` / `0.35` | `2` | — | Distinct phonemes (`ta` vs `ti`; `049` `78.8%` final) |
| **`013 vs 031`** | `25:70` | `[2,12,11,0]` vs `[6,12,52,0]` | `9.5` / `0.31` | `1` | `036-013` (`#304`) ~ `036-031` (`#112`) | Distinct/conditioned (`031` `74.3%` final vs `013` `44.0%`) |
| **`031 vs 095`** | `70:8` | `[6,12,52,0]` vs `[0,8,0,0]` | `25.9` / `0.83` | `0` | — | Positionally split (`095` `100%` medial, Prepalatial) |
| **`009 vs 011`** | `12:27` | `[4,4,4,0]` vs `[10,6,11,0]` | `0.6` / `0.11` | `1` | — | Matching position (`L1=0.11`) inside `i`-series (`008` `77.8%` init, `L1=0.41–0.44`) |
| **`010 vs 023`** | `52:14` | `[3,30,19,0]` vs `[1,7,6,0]` | `0.3` / `0.08` | `1` | — | Media-split (clay vs seal), not positional |
| **`036 vs 057`** | `28:39` | `[23,2,3,0]` vs `[25,10,4,0]` | `3.9` / `0.18` | `0` | — | Media-split (`036` seal-dominant `82.1%` init vs `057` clay) |

### Linear A Glide, Mid-Vowel, Series, & Standalone Controls

| Pair / Sign | Intact `n` | `χ²_pos` / `L1` | Same-Word | Verified Intact Minimal Pairs | Ruling |
| --- | ---: | ---: | ---: | --- | --- |
| **`A vs JA`** | `122:92` | `73.5` / `0.55` | `16` | `A-DI` (`KNZc6`) ~ `JA-DI` (`PHWc39`); `A-SA-SA-RA-ME` (`PRZa1`) ~ `JA-SA-SA-RA-ME` (`IOZa6/12`); `A-SI` (`HT9b`) ~ `JA-SI` (`KNZb4`); `A-WA-PI` (`KNZf31`) ~ `JA-WA-PI` (`PEZb7`) | Prefixal alternation (`A-~JA-`), not a redundant glide (`I vs JA`: `19` same-word, `χ²=42.6`) |
| **`RE vs RI`** | `76:52` | `20.1` / `0.39` | `2` | `KI-RE-TA₂` (`HT85b, HT129`) ~ `KI-RI-TA₂` (`HT114a, HT121`) | Distinct phonemes with intact Hagia Triada `e~i` doublet |
| **`TE vs TI`** | `117:75` | `39.3` / `0.37` | `7` | `TA-NA-TE` (`ZA10a`) ~ `TA-NA-TI` (`HT7a/10b/49a`); `U-TE` (`VRYZb3`) ~ `U-TI` (`HT10b`) | Distinct phonemes with cross-site `e~i` doublets |
| **`TA vs TA₂`** | `117:11` | `10.9` / `0.43` | `1` | `*312-TA` (`HT10b`) ~ `*312-TA₂` (`ZA6b`) | Conditioned cross-site variant (`TA₂` `9.1%` standalone) |
| **`SI vs TI`** | `176:75` | `80.4` / `0.58` | `1` | `KA-SI` (`HTWa1027`) ~ `KA-TI` (`HT63`); `SI-MA` (`PHZb4`) ~ `TI-MA` (`HTZf HM767`) | Distinct phonemes |
| **`O vs U`** | `23:44` | `41.3` / `0.70` | `0` | `0` intact doublets (`O` `69.6%` [`16/23`] standalone, `0` final) | Logogram/transaction-skewed `O`, not a free vocalic allograph of `U` |
| **Standalone boundary** | `260`–`7` | — | — | Standalone shares: `*301` `91.5%`, `*164` `80.0%`, `O` `69.6%`, `*305` `64.3%`, `*312` `57.1%` vs. syllabic `TA₂` `9.1%`, `WI` `12.5%`, `PU` `14.3%`, `*86` `33.3%` (`50%` init) | Quantitative logogram vs. syllabogram boundary |

---

## 11. Phonotactic Reduction & `CH → LA` Bound-Morphology Alignment (`Schirru 2027, §§3–5`)

Applying Schirru's (2027, pp. 176–193) phonotactic-reduction and Morphological Primacy tests strictly to **intact, unbracketed, undamaged, non-ligatured tokens** (`293` intact CH types; `628` intact LA types; `415` intact `len ≥ 3` LA types with vocalized penultimate sign: baseline `37.6%` front `{e,i}` [`156`] vs. `62.4%` back/low `{a,o,u}` [`259`]):

| Phonotactic / Affix Test (Intact Only) | Group A (`front : back/low`) | Group B (`front : back/low`) | `χ²` / Exact Fisher `p` | Ruling |
| --- | ---: | ---: | ---: | --- |
| **LA `-RE` vs. all other `len ≥ 3`** | `0 : 22` (`0.0%` front) | `156 : 237` (`39.7%` front) | `13.99` / **`0.00004`** | Exceptionless back/low-vowel law before `-RE` (`17 /a/`, `3 /u/`, `2 /o/`) |
| **LA `-RE` vs. `-RI`** | `0 : 22` (`0.0%`) | `3 : 2` (`60.0%`) | `14.85` / **`0.00342`** | Phonotactically conditioned liquid-suffix split |
| **LA `-RA` vs. `-RE`** | `5 : 14` (`26.3%`) | `0 : 22` (`0.0%`) | `6.59` / **`0.01552`** | Distinct conditioning; intact pair `DA-TA-RA ~ DA-TA-RE` |
| **LA `-NA` vs. `-NE`** | `19 : 10` (`65.5%`) | `4 : 10` (`28.6%`) | `5.18` / **`0.04834`** | Significant penultimate-vowel conditioning (`-NA` vs `-NI`: `p = 0.0711`) |
| **CH `-031` (`-re`, `len ≥ 3`)** | `1 : 9` (`10.0%` front) | — | — | Replicates LA `-RE` law (`7 /a/`, `2 /u/`; sole `/i/` is frozen formula `038-010-031`) |

- **Cross-Script Bound-Affix Continuity (`X → X-S` & `X → P-X`, intact only):** CH's `#1` detachable suffix (`-031` `re`, `5` pairs / `3` commuting stems) alongside `-049` (`ta`), `-070` (`na`), and `-040` (`mi`) aligns directly with LA's top detachable suffixes (`-JA` [`5`, `4` comm.], `-TI` [`3`], `-ME/-NA/-NE/-PA` [`2` pairs, `1–2` comm.], and `-RA/-RO/-TE` [`2` pairs, `4–5` comm.]). Prefixally, CH `042-` (`a`, `2`) and `028-` (`2`) align with LA's `#1` detachable prefix `A-` (`8` intact pairs / `8` commuting stems) and `I-` (`4`).

---

## 12. Lexicon Contact Stratification & Onomastic Firewall Ablation (`Persig 2027`; `Kerr 2027`; `Maras 2027`)

Stratifying the active Linear A (`745` entries) and Cretan Hieroglyphic (`69` entries) lexicons deterministically from existing `tags` and `semantic_field` along Persig's (2027, pp. 221–236) lexical contact strata and Kerr/Maras's (2027, pp. 159, 203) onomastic firewall (`personal_name`, `toponym`, `theonym`, `gentilic`, `epithet` excluded from matrix-language proofs):

| Lexicon & Ablation Stratum | Active `n` | Semitic Share | Non-Semitic / Contested Distribution |
| --- | ---: | ---: | --- |
| **LA—Stratum A: Core Grammar & Admin** *(non-onomastic, non-commodity)* | `81` (`47` T2+) | **`96.3%`** (`78/81`; **`95.7%`** T2+) | `2` Hurro-Urartian (`SA-RA-DI`, `ZU-DI-RA`), `1` Unassigned (`KI-DA-TA`, tagged `loanword`/`hapax`) |
| **LA—Stratum B: Technical Commodity / Trade Loans** *(Persig 1 & 6)* | `161` | `73.9%` (`119/161`) | `42` Unassigned/Null (logograms/commodities) |
| **LA—Stratum C: Ritual / Libation / Court Register** *(Persig 2 & 3)* | `105` | `99.0%` (`104/105`) | `1` Hurro-Urartian |
| **LA—Stratum D: Onomastic Firewall** *(Kerr p. 159 / Maras p. 203)* | `341` (`45.8%`) | `82.7%` (`282/341`) | **`37/40` (`92.5%`) Hurro-Urartian**, **`12/13` (`92.3%`) Egyptian**, **`2/2` (`100%`) Anatolian/IE** concentrate inside the onomastic firewall |
| **LA—Stratum E: Hapax / False-Friend Risk** *(Persig 4 & 5)* | `57` | `94.7%` (`54/57`) | `1` Egyptian, `2` Unassigned |
| **CH—Stratum A: Core Grammar & Admin** | `7` (`1` T2+) | `71.4%` (`5/7`) | `2` Unresolved/Multi-Rival (`A-RI*-I*`, `TI*-DA*-DU`) |
| **CH—Stratum C / D / E** | `15` / `12` / `32` (`46.4%` E) | `66.7%` / `83.3%` / `65.6%` | Nearly half (`46.4%`) of CH entries sit in Stratum E (hapax/multi-rival risk), reinforcing reliance on regional sign-matrix and bound-morphology controls |

---

## 13. Translation Audit: `'Sacred Coefficient'`, Pyrgi Rule, & Syntax Stratification (`Maras 2027`; `Tronci 2027`)

Auditing all `655` Linear A and `48` Cretan Hieroglyphic translations against Maras's (2027, §§6–7, pp. 205–208) 4-slot `'Sacred Coefficient'` and Pyrgi institutional-equivalence principle (`zilaθ ↔ mlk`) plus Tronci's (2027, pp. 240–272) five syntax/calque gates:

- **Maras 4-Slot `'Sacred Coefficient'` (`62` LA ritual translations; `2` CH monumental/ritual):** `6` peak-sanctuary libation tables fill all `4/4` slots (`IOZa2`, `IOZa8`, `KOZa1`, `PKZa12`, `SYZa2`, `TLZa1`; `12` fill `3/4`; `11` fill `2/4`), while **`26/62` (`41.9%`)** depend in part on bracketed restorations (`[...]`). Across `12/12` read attestations in `translations.json`, `A/JA-SA-SA-RA-ME` occupies Slot 4 (*'in righteousness'*, `√y-š-r`) while `JA-DI-KI-TU`/`A-DI-KI-TE` occupies Slot 3 (divine beneficiary). In CH, `ARCHANES_FORMULA` (`T3`) fills `3/4` slots intact, while `CHIC_328` (`T1`) fills `1/4` with `4` unvalued opening signs (`062, 002, 051, 094`) and explicit rivals.
- **Maras Pyrgi Institutional Equivalence:** CH carries `0/48` constitutional over-specification flags (`48/48` record symmetric rivals). In Linear A, `SA-RA₂` administrative headings are harmonized to functional institutional glosses (`"the queen/royal establishment"`, updating all `6` bare `"The queen:"` lines on `HT 30, 32, 33, 34, 105, 130`).
- **Tronci 5-Gate Genre & Finite-Stem Stratification:** **`593/655` (`90.5%`)** of LA translations are administrative tallies (`414`) or accounting lists (`179`), disqualified as free narrative word-order evidence under Gate 1. Explicit finite verbal-stem/aspect claims (`imperfective`, `tG-stem`, `middle-reflexive`, `imperative`, `D-stem`, `N-stem`, `participle`) occur in **`18` translations** (`16` ritual, `2` administrative—`8` intact unbracketed: `CRZf1`, `HT44a`, `IOZa6`, `IOZa14`, `KNZf31`, `KOZa1`, `SYZa4`, `ZAZb34`).
- **Linear A Unread Backlog & Coverage Ceiling Companion:** For the live intact Linear A coverage ledger and the dedicated stratification of the remaining intact Linear A corpus (`112` syllabic types, `131` signs/ligatures, `114` intact-bearing untranslated records, `951` non-intact/single-sign records) and its three-scenario decipherment ceiling, see [[wiki/linear-a/counts|Counts]] and [[docs/linear-a-unread|The Unread Linear A Corpus]].

### Primary-Plate Seal-Cat (`SM 74`) & Two-System Klasmatogram Laws (`395` Clean Records)

- **`SM 74` Cat × `044-005` Hard-Stone Law (`136` `CHIC` engraved seals):** Primary `CHIC` plates (`#247 γ, #287 γ/δ, #295 δ, #304 α, #309 α`) show unnumbered feline `SM 74` (`= AB 80 ma = PD 29 ma = AA 46 ma`) is **`5/5` hard stone (`p = 0.0165`)** and **`4/5` paired with `044-005` (`p = 0.00642` overall; `p = 0.0437` conditioned within hard-stone seals)**, floating across all 3 spatial positions on the `044-005` face (`{SM 74} X 044-005`, `XX 044-{SM 74}-005`, `X 044-005-{SM 74}`) as either a phonetic complement (`ma` reinforcing `044 = mV → MA-ZA`) or the heraldic emblem of the `044-005` office.
- **Plate-Corrected Two-System Klasmatogram Law (`p = 2.82 × 10⁻⁹`):** Correcting `CHIC #206 α` (`CHIC` p. 229) from OCR `⊙|ʒ|Σ|∆|I` → **`Ϙ | ⋋ | Σ | Δ`** (`308|309|307|302`) isolates **System I Clay Binary Fractions** (`#065–#068, #118, #122`: `{Λ, Θ, Γ, Π}` `21:0` clay-exclusive; `#122` sole clay `307 Σ`) from **System II Archanes/Sanctuary Boxed-Measure Quartet** (`#206, #291, #292, KN S (4/4) 01, CMS II,3 23, SY Hf 01`: `{Δ, Σ, Ϙ, ⋋}`, `{Ϙ, ⋋}` `0:12` seal/sanctuary-exclusive, **exact Fisher `p = 2.82 × 10⁻⁹`**; full `{Λ,Θ,Γ,Π,Δ}` vs. `{Σ,Ϙ,⋋}` `35:4` vs. `3:15`, **`p = 1.08 × 10⁻⁷`**), with all 4 boxed signs mapping 1-to-1 onto MM II Linear A fractions (`307 Σ → A 702 B`, `309 ⋋ → A 703 D`, `302 Δ → A 704 E`, `308 Ϙ → A 712 γ`, Del Freo 2024: 89 & n. 13).
- **Corpus Hygiene (`397 → 395` Clean Records):** Corrected `#206` (`HM/Coll. G. 3082`, `CMS III, •`), `#291/#292/#295` (`CMS II,2 315/217/316`), `KN S (4/4) 01` split registers/boxed signs, `11` Petras `vacat` OCR typos, and retired `2` duplicate/summary empty stubs (`CMS_V_Suppl_1B329` = `PE_I_1_3_001`; `282_309_133_175_PYR_I_1_1_002`).
### Logogram (`*151–*182`) & Dual-Use Acrophony Audit

- **Scope:** Primary-plate and symmetric five-family audit of all **`33` CHIC logograms (`*151–*182`)** and all **`28` unhyphenated `001–096` signs (`42` raw tokens)** across `395` cleaned CH records (`CHIC` pp. 17–19, 97–170, 285, 409–429; `FMV 2021`; Linear A/B ideogram controls).
- **Intact-Only Collapse of Standalone `001–096` Signs (`78.6%` Edge Fragments):** Auditing `sequence`, `raw_transcription`, and `face` removes **`33/42` (`78.6%`)** unhyphenated `001–096` tokens as broken or erased edge fragments (including four broken Petras tokens: `PE_He_012 a [•]-025-[•]`, `PE_He_014 a ] 041`, `PE_Ha_004 c 034-[.]`, and `PE_Hx_026 ] [` `039`). Only **`1`** intact pre-numeral single `001–096` entry survives in the corpus (`CHIC_056 α 044 44`, an intra-line shorthand for `044-049`), showing that bare pre-numeral single-sign abbreviations (`TE`, `SA`, `SI`, `DI`, etc.) are a **Linear A administrative innovation**, whereas CH pairs dedicated pictorial logograms with pre-logogram adjuncts—most notably the **unbroken three-script chain `CHIC_065 b 042 *161 Θ` → Linear A `OLE+A` → Linear B `OLE+A` (`12×`)**.
- **`10,000`-Shuffle Dual-Use Acrophony Control:** On the `n = 8` iconic valued dual-use pairs (`013, 023, 024, 031, 042, 050, 053, 077`), **strict blind primary basic vocabulary is null across all five families** (`Semitic 1/8 C p = 0.6890`, `Greek 2/8 p = 0.2464`, `Luwian 1/6 p = 0.4340`, `Egyptian 0/8 p = 1.0`, `Hurrian 0/3 p = 1.0`), whereas **post-hoc synonym expansion inflates both Semitic (`6/8 C p = 0.0002`, `3/8 CV p = 0.0047`) and Greek/Pre-Greek (`5/8 C p = 0.0017`, `3/8 CV p = 0.0003`) simultaneously**—demonstrating that bare acrophony cannot independently promote sign values or establish language affiliation.
- **Stratified Eastern Mediterranean Signary & Sole New Tier 1 Candidate:**
  - **Confirmed Pomegranate Acrophony (`PROBABLE`):** **`*178 = CH 077` (`ru`, `PROBABLE`)**—paired dotted/seeded ovoid pomegranate fruits measured in fraction `Δ = ¼` (`#065 c`) → Proto-Semitic `#2699 *rummān-` (*"pomegranate"*, `DULAT p. 499 lrmn`, `HALOT p. 1241`, `CAD N/2 p. 345 nurmû`, Egyptian loan `jnhmn` `Hoch no. 12`; Proto-Anatolian bans initial `r-`; Pre-Greek `ῥόα` rival), retiring `"paired sacks"`.
  - **Retained Dual-Use & Rebus Locks:** `056 [du]` (`*dūd-` / Ug. `dd II` oil cruet Kulturwort; scholarly rivals `Facchetti & Negri 2003: 151` / `Facchetti 2008: 279` `sV`, `Waal 2023: 189–190` cylinder-seal `SIGILLUM?`, Younger `ku`), `*152 = 013 [ra/re]` (`*riʾm-` sole `r-` bovine across five families, vowel supports rival `re`), `*156` (`VIN`, downstream Linear A `VIN+WA` `*wayn-` continuant), `053 [si]` (`#065 a ka-si* 1` rebus), `*175 = 042 [a]` (acrophonic *aor* precedence `Buchholz 1967, 1981`, noted `Donnelly 2026b`, beside three-family tie: Semitic `*ḫaṣṣinnu → ἀξίνη`, Hittite `ateš-`, Egyptian `jqḥw`; false-friend `*ʔagān-` basin retired).
  - **Non-Semitic Controls:** Pre-Greek botanical substrate `024/*155 [ni]` = `νικύλεον` (`FIC → LA/LB NI`, falsifying `*tiʾin-`; `Del Freo 2023: 70, 76`) and `031/*174 [re]` = `λείριον` (alongside `Nosch & Ulanowska 2021: 83–85` flax/*Linum*, liquid-initial `ri-no`); episodic Egyptian loan-acrophony `SM 74 [ma]` = `mjw/mꜣj` (distinct from `CH 054 = SM 50` amphora, merged with `*160` in `FMV 2021`; note `Phillips 2008: 227 n. 1232, 244 n. 1293` rejecting an Egyptian iconographic prototype for MM IB–II Cretan cat-heads) and `020/021 [pi]` = `bỉ.t`.
- **Plate & Corpus Reconciliations:** Corrected `003`/`*151` (`profile human head VIR`), `*152` (`calf/bovine head`), `*164`/`*165` (`early Linear A AB 180 HIDE + fraction`, `CHIC` pp. 18–19, `FMV 2021 §3.17`), `*167` (`061+072?` fractionable agricultural ligature, retiring `"loom-weight"`), `*170` (`073` circle + `028` sprig, retiring `074`; `#112 kkr` watchlist), `*171` (`3` sites incl. `SY_Hf_001`, `FMV 2021 → *158`, `≠ AB 171`), `*173` (decoupled from `093`), `*177` (fractionable `062`, retiring `"pin/staff"`), unified `*179/*180/*182 + *181` (`2/3/4`-bar whole-integer series + twin-crook `CHIC` p. 19 `↔ AB 38 / LB *134/*190`, retiring `"W11 jar-stand"`), fixed `CMS_II_1392` (`"*181-*134"` → `"*181"`), `CHIC_112` (`HM 1389` → `HM 1391`), and `#067 a` (`1̣0̣0̣` underdotted apparatus note).

### Zero-Circularity Sign-Tier Calibration (`N = 5,000` Permutations)

All 42 sign-value proposals active when the calibration was drawn (`8 PROBABLE`, `9 CANDIDATE`, `25 SPECULATIVE`; list below records the pre-promotion 7-CANDIDATE / 27-SPECULATIVE calibration snapshot before `034=su` and `039=di` cleared cross-media CANDIDATE gates) are calibrated under strictly non-speculative anchor gates: all five frozen seal and ritual formulas are stripped, `#270` and `#307` are excluded, and leave-one-out permutation tests (`N = 5,000`) compare `275` formula-stripped Cretan Hieroglyphic types against `536` intact Linear A types; `002 = pu`, `006 = qa`, `041 = nu` and `058 = tu`, entered after it, stand outside it, and `054 = ma`, one of its eight `PROBABLE` signs, has since fallen to `CANDIDATE`. Lexicon readings anchored on `PROBABLE` signs (`A-JA`, `A-SA`, `RU-JA`) remain capped by Linear A's own confidence tiers.

- **`PROBABLE` (`8` signs; `031 = re` and `038 = ja` alongside the six core anchors):**
  - **`CH 031 = re`:** Supported by four independent streams—unanimous graphic pedigree (`CHIC` p. 19; `FMV 2022` high; `Davis 2024`; Younger), formula-stripped leave-one-out `#1/49` (`p = 0.0024`, `11/12` hits; `p = 0.0178` without `005`/`056`, independently significant on clay `p = 0.038` and seals `p = 0.0138`, `#1/49` on unseen post-CHIC `p = 0.0514`), the leading detachable suffix (`p = 0.0003`) replicating Linear A's `-RE` back/low-vowel restriction (`6/6` on firm penults, `9/10` overall), and dual-use `*174` (`λείριον`).
  - **`CH 038 = ja`:** Supported by three independent streams—unanimous graphic pedigree (`CHIC` p. 19; `FMV 2022` high; `Davis 2024`; Younger), formula-stripped leave-one-out `p = 0.0368` (`10/11` hits; `6/6` on the six-sign core alone), and two intact `PROBABLE`-anchored Linear A whole-word matches (`042-038` `A-JA` `3×`, including post-CHIC Mt. Vrysinas, matching `PE Zc 4` and `SY Za 2`; `077-038` `RU-JA` on `#293`, matching `KN Wc 26`).
- **`CANDIDATE` (`7` signs):**
  - **`CH 013 = ra`:** The only tested sign outside the core set to survive Benjamini–Hochberg FDR across the `m = 25` testable secondary proposals (`Firm-13` `#1/49`, `p = 0.0018`, `q_BH = 0.045`; `Firm-10` clean `#1/49`, `p = 0.0022`; `PROBABLE-8` alone `#3/49`, `p = 0.0090`). Independently significant on clay (`p = 0.0108`) and seals (`p = 0.0022`), ranked `#2/49` in positional `L1` (`0.115`), clearly separated from rival `re` (`#25/49`), and chronologically distinct from Prepalatial `095 = ra` (`p = 0.0014`).
  - **Remaining six `CANDIDATE` signs:** `005 = za` (`#1/49`, `p = 0.0042`; `p = 0.0162` on `PROBABLE-7`; `#1/49`, `p = 0.0186` on deduplicated post-CHIC, held at `CANDIDATE` by the `AB 79 za/zu` vowel discrepancy and lack of an exact Linear A whole-word match), `056 = du` (clay `p = 0.0324` and post-CHIC `p = 0.0294`, `0/2` on seals, no published graphic chain), `068 = *28b` (clean zero-medial bimodal match, unvalued in Linear A), `047 = ka` (`#28/49`, `p = 0.3689`; graphic chain doubted), `073 = ku` (`0` firm edges across `n = 3` intact words), and `016 = ki` (`#41/49`, `p = 0.7331`).
- **`SPECULATIVE` (`27` signs; `m = 25` testable under Benjamini–Hochberg FDR):** None of the remaining testable signs survives FDR correction. Uncorrected `p < 0.05` scores without FDR clearance are `034 = su` (clay and seal support, positional `#2`, `q_BH = 0.134`), `039 = di` (`PROBABLE-8` `p = 0.0212`, no value collisions, `q_BH = 0.106`), `011 = i` (positional `#40`, three-way `i` collision), `050 = ti` (does not clear `PROBABLE-8` or seals), `053 = si` (`n = 4` edges), `023 = ri` (`#2` behind `ra`), and `057 = da` (`Firm-10` clean `p = 0.0902`); the other `20` signs return `p > 0.05`.

## 17. Active CV Collision Adjudication & Whole-Tablet Discourse Controls (2026-12-07)

- **Primary-Plate Collision Adjudication (`Active-42 → Active-36`, `83.1%` Linear A Coverage Preserved):** Direct `CHIC (1996)` plate inspection (`#043` pp. 94–95, `#182` pp. 216–217, `#225` pp. 238–239, `#293–295` pp. 276–277, `#306` pp. 284–285) and Petras `PE_Hh_016` retire six duplicate `SPECULATIVE` collision values to `REJECTED` without reducing `31/52` (`83.1%`) Linear A sound-value coverage:
  - **`te` (`029` retained; `025` `REJECTED`):** Unforked stalk `025` and Y-forked frond `029` co-occur on signet `CHIC_182` (`056-025-029-011 0`) and Petras bar `PE_Hh_016` (`L1 = 0.57`: `025` `42%` initial vs. `029` `53%` final). *(In the sign values `025=te` is `CANDIDATE` and `029=te` `SPECULATIVE`, and `CHIC_182` reads `si*-du`.)*
  - **`ri` (`023` retained; `010` `REJECTED`):** On Knossos medallion `CHIC_043` (`HM 1269`), the same scribe incised bent leg `010` twice (`a1, a2`) and three-leaved sprig `023` inside `a1 007-010-006-023`, refuting clay/seal allography while `010` fails `ri` LLO (`p = 0.35–0.57` vs. `023` `p = 0.010`).
  - **`da` (`057` retained; `027, 043` `REJECTED`; `036` `UNVALUED`):** The same hand cut arch/gate `036` and barred plow `057` on Malia gold prism `#306`, Malia bar `#112`, and Petras prism `PE_S_3_4_001` (refuting `036 ↔ 057` media-allography); low-count `027` (`n = 3`) and divergent `043` (`n = 6`, `L1 = 0.46`) retired.
  - **`pi` (`020` retained; `021` `REJECTED`) & `su` (`034` retained; `035` `REJECTED`):** `021` (`n = 5` tokens / `2` types, `100%` medial, `L1 = 1.71`) coexists synchronically with `020 = pi` in Knossos and Malia Mu archives; `035` (`n = 3` Malia clay tokens) is superseded by cross-media `CANDIDATE` `034 = su` (`45` tokens).
  - **Three Zero-Adjacency Multi-Sign Groups (`0` same-word collisions):** `CHIC_225` (`068-009-011`) is italicized `« Quasi hieroglyphs » CMS`, overturning the apparent `009/011` adjacency (`L1 = 0.27`, clay `p = 0.46`; `008` retained as Malia regional initial hand-doublet vs. Knossos `009`, `p = 0.018`); Prepalatial `095 = ra` (`PROBABLE`) vs. Protopalatial `013 = ra` (`CANDIDATE`, `p = 0.017`); `077 = ru` (`PROBABLE` pomegranate) vs. non-allographic `092 = ru` (`SPECULATIVE` lyre?, the sign of the published chain to `AB 26`, `#294.γ1` italicized; its `ko` rival meets `063 = ko` on `CHIC_052` and `CHIC_065`).
- **Held-Out `Active-36` Lexical-Saturation & Whole-Tablet Coherence Nulls:**
  - Five-family Shoresh decoy testing (`n = 500` decoys) across all remaining unaudited intact `len ≥ 3` `Active-36` words (`n = 8` outside the `106`-entry lexicon; `n = 44` pre-cleaning) returns **`0/8` (`0/44`) at `p_max ≤ 0.05`** (median `p_max = 0.8580` / `0.8473`, `0` Semitic-specific, `0` exact Linear A hits).
  - **Within-Tablet Semantic-Field Coherence (`19` multi-word clay bars, `52` intact word pairs, `1,000` shuffles):** Exact `semantic_field` clustering is `19.2%` vs. `17.5%` null (`z = +0.52, p = 0.2757`) and coarse domain clustering is `51.9%` vs. `43.5%` null (`z = +1.37, p = 0.1019`)—an honest null reflecting mixed-slot accounting bars.
  - **Intact Accounting & Stem-Detachment Pairs:** Enters intact Knossos heading **`PA*-TA*` (`072-049`)** at `tier 0 UNASSIGNED` (`#059.dA` `11`; `#065.d` `1` heading `*158 1/4 + *167 1/8 = *155 3/8`) and isolates two intact one-blocker morphological pairs: Knossos bulk stem **`057-069` (`#050.β 407`) ↔ `X 057-069-070` (`#038.b 110`)** and Petras **`X 039-070-086` (`PE_Hh_016.b 50`) ↔ `039-070-068` (`PE_Ha_003.b`)**.

---

## 18. Backward-Projection Tiering, Heterarchical Seal Networks & Small-Corpus Guardrails

### 18.1 Del Freo (2023) LA–LB Anchor Stratification of `active_core_17` (`4 / 5 / 6 / 2`)

Stratifying the historical `17`-sign `active_core_17` snapshot (retained for kernel compatibility prior to `025=te` entering the core as a 5th `DF-T1` anchor and `068` moving to `i` `SPECULATIVE`) against Del Freo's (2023, pp. 73–74, 87 Fig. 6) exact Linear A–B homophony tiers exposes where `LB → LA → CH` transfer compounds two layers of approximation (`Steele 2026: 20`):

| Del Freo (2023) LA–LB Tier | Share of `active_core_17` | CH Signs (`P` = `PROBABLE`, `C` = `CANDIDATE`) | Epistemic Weight |
| --- | ---: | --- | --- |
| **`DF-T1` (Strict 11)** | **`4 / 17`** | `042=a` (P), `038=ja` (P), `016=ki` (C), `034=su` (C) | Individually anchored in LA–LB homomorphic groups |
| **`DF-T2` (Probable 21)** | **`5 / 17`** | `019=sa` (P), `095=ra` (P), `077=ru` (P), `013=ra` (C), `054=ma` (C) | Sufficient probability via Cypriot/toponym/commodity controls |
| **`DF-T3` (Unverified AB, 30–31)** | **`6 / 17`** | `052=ne` (P), `031=re` (P), `047=ka` (C), `073=ku` (C), `056=du` (C), `039=di` (C) | Aggregate statistical homophony only; relies on independent CH distribution & `ch_kernel.py` |
| **`DF-UnLB` (LB-Undeciphered / LA-Only)** | **`2 / 17`** | `005=ṯ/z` (`AB 79`, `Del Freo 2023 n. 54`), `068=*28b` (`A 28b`, `Del Freo 2023 n. 20`) | Zero Linear B phonetic anchor; supported strictly by CH↔LA positional/distributional isomorphism |

### 18.2 Heterarchical Seal Networks, Formula Implication & Personalizer Compensation

| Quantitative Control | Source & Sample | Observed Metric | Exact `p`-Value | Structural Implication |
| --- | --- | --- | ---: | --- |
| **109-Prism Readability SNA** | `Santamaría 2025` (`N = 109` 3-/4-sided prisms; avg. degree `81.156`, density `0.751`) | Readability (`1–5` lux-calibrated) × sequence count **`r = 0.4436`** (`75.5%` Level 4–5 have `≥3` sequences; holds at `68.5%` on non-jasper prisms) | **`1.52 × 10⁻⁶`** | Refutes a rigid hard-vs-soft dichotomy; confirms vertical and horizontal (heterarchical) corporate differentiation (`5` all-feature vs. `4` text-only communities) |
| **Directional Formula Implication (`036-092 → 038-010`)** | `Ferrara & Weingarten 2022` (`16` `036-092[-031]` seals; East Crete cluster, absent at Knossos) | **`12 / 16`** strict engraved prisms (**`13 / 16`** including `#254`) co-occur with `038-010[-031]`; reverse fails (`038-010` occurs freely alone) | — | Asymmetric institutional subordination (`036-092` contingent on `038-010`), paired with sharp tinkering contrast (`044-005` `0` linear vs. `038-010` `23` linear; `9/26` [`36%`] cat Petschafte) |
| **All-Formula Prism Personalizer Compensation** | `Civitillo 2023` (`10` prisms `100%` filled by formulas vs. baseline prisms with free faces) | `8 / 10` compensate via intrusive `CHIC` Cat. 2/3c signs (`5/10`) or large decorative motifs (`3/10`); Petschafte carry `14/19` single non-formula hapaxes | **`4.14 × 10⁻⁸`** | Confirms iconic/abbreviative Cat. 2/3c signs substitute functionally for absent personal-name faces rather than encoding arbitrary ornament |

### 18.3 Small-Corpus Zipf-Tail Guardrails & Media-Shift Allograph Vector (`Corazza 2024`)

- **Zipf-Tail Overfitting Ceiling (`Corazza 2024, Ch. 4`):** With `~1,500–3,000` Cretan Hieroglyphic tokens and a steep Zipf tail of low-frequency signs (`n < 5`), high-parameter neural models and transformers are disqualified for decipherment; phonotactic and 7-family morphological channels must report frequency-capped ablations (`n >= 5` signs only) alongside full-corpus runs to rule out rare-sign memorization, and any unsupervised architecture must calibrate first on a related deciphered proxy script (`Cypro-Greek` benchmark in `Corazza et al. 2022`).
- **Seal → Clay Allograph Vector, Co-Occurrence Veto & Exact Poisson-Binomial Null (`Corazza 2024, Ch. 7.8–7.10`):** Adapting Corazza's media-shift paleographic vector (`Other → Tablet` in Cypro-Minoan, `69%` Top-1 / `100%` Top-5 LOO recovery, `p = 1.28 × 10⁻³⁰`) to CH's Seal→Clay boundary enforces two deterministic rules on every proposed sign merger: (1) a mandatory **same-document co-occurrence impossibility veto** (immediately rejecting putative allographs attested on the same object/face, e.g., `049/050`, `010/023` on `#043`, `025/029` on `#182`, `036/057` on `#306`/`#112`/`PE_S_3_4_001`, and `044/056` across `#013, #018, #049, #056, #180, #294 β` per `Waal 2023`), and (2) exact **Poisson-binomial nulls** (`Hong 2013`) whenever candidate target pools have unequal cardinalities.
