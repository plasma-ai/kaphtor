---
name: models/language-id-kernel/kernel-f-sensitivity-expansion
title: "Hypothetical Tests F′ & F″: Post-Registration Ligature Expansion & Multi-Domain Model (n = 10 → 36)"
desc: "Two exploratory extensions of Test F to more ligatures and commodities, with a fitted background model, commodity omissions and a check of the wine words."
tags: [linear-a, kernel-f, acrophony, ligatures, sensitivity, exploratory]
created: 2026-12-08T16:40:00Z
updated: 2027-01-02T15:42:35Z
---

# Hypothetical Tests F′ & F″: Post-Registration Ligature Expansion & Multi-Domain Model (n = 10 → 36)

[[models/language-id-kernel/_index|..]]

***

> **Methodological Status—Post-Registration Exploratory Sensitivity & Multi-Domain Study:**
> Frozen [[models/language-id-kernel/kernels/f-acrophony|Test F]] (`acrophony_f.py`, `n = 10`, gated by `SIGNATURE.txt`) remains **100% unmodified** to preserve pre-registration integrity (`SHA-256: c01ff2ed5a025b3577ec8cd3722e328c5b8daeb40bfb9c9c600c16154855c4b8`). This study pairs two read-only evaluations in `sensitivity_f_prime.py`:
> 1. **Test F′** tests all newly catalogued Core-4 ligatures (`n = 10 → 26`) against `acrophony_f.py`'s **100% frozen `COMMODITY_SYNSETS`** (zero synset edits).
> 2. **Test F″** introduces a **5-language equal-capacity steelman model** (`semitic`, `greek`, `anatolian`, `hurrian`, `egyptian`; `380` candidate entries across `10` pictographically fixed domains in `steelman_ligature_synsets.json`) with **unique-acrophone deduplication**, **exact partition-function normalization (`log Z_59` / `log Z_3481`)**, **`13`-series (`+ZERO`) + `59`-sign + domain-assignment + `Uniform-59` nulls**, and an expanded **`18`-ligature Linear B → Greek calibration gate**.

- **Script:** `models/language-id-kernel/sensitivity_f_prime.py` (unit tests: `tests/test_sensitivity_f_prime.py`)
- **Synsets:** `models/language-id-kernel/steelman_ligature_synsets.json` (`380/380` renderings checked through `render/c_render.py`)
- **Reproduce bit-for-bit:** `uv run --no-sync python models/language-id-kernel/sensitivity_f_prime.py --check models/language-id-kernel/runs/kernel-f-sensitivity-2026-12-08.json`
- **Ledger:** [`runs/kernel-f-sensitivity-2026-12-08.json`](runs/kernel-f-sensitivity-2026-12-08.json) (`B = 10,000`, `seed = 20261122`, SHA-256 pins of frozen `acrophony_f.py`, `SIGNATURE.txt`, and `steelman_ligature_synsets.json`)
- **Companion Sensitivity Study:** [[models/language-id-kernel/kernel-d-sensitivity-expansion|Test D′]] (`sensitivity_d_prime.py`)

---

## 1. Epigraphic Hygiene & Tier Partition (`n = 10 → 36` Clean Pre-Linguistic Ligatures)

Every ligature added to the clean ladder is fixed pre-linguistically by a pictographic commodity/entity ideogram and strict Linear B syllabograms in `render/signs-a5-proposed.json`. Metrological fractions (`GRA+B/E/F/H/K/L2/L3`, `CYP+D/E/K`, `HIDE+B/L`, `*412+E/F`), opaque non-pictographic bases (`*188, *301, *304, *307, *401`), Linear A-specific adjuncts (`*312, *21F, *307, *313`), non-pictographic syllabic monograms (`KI+MU`, `SA+MU+KU`, `MI+JA+RU`, `SI+SE`, `TE+RO`), and damaged tokens are strictly excluded:

- **`TIER_0_BASE_10` (`10` items, `0/10` DAMOS Linear B overlap):** Exact `acrophony_f.py` baseline (`GRA+KU/PA/QE`, `OLE+KI/MI/DI/TA/NE/RI`, `VIN+RA`).
- **`TIER_1_CORE4_STRICT` (`14` new items on the original `4` domains):** `GRA+DA`, `OLE+A/E/RA/TU/U`, `VIN+KA/SA/TE/WA`, `VINb+WI`, `TELA+KU/SE/TE`.
  - **DAMOS Linear B overlaps (`4` excluded in Zero-LB tiers):** `OLE+A` (`13×`), `OLE+RA` (`PY Fr 1215`, `1×`), `TELA+KU` (`9×`), `TELA+TE` (`65×`; `TEL Zb 1` is also contested as `TELA` or Linear A per Karnava 2005 and Petrakis 2012a).
  - **Primary-edition dotted (`1` excluded in Undotted/Ultra tiers):** `TELA+SE` (`THE 8`, printed dotted `TELA+ṢẸ` in Nosch & Weilhartner 2026, 126).
  - **Fraction-homograph & Salgarella (2020) fraction-rival flags:** `OLE+E` (`A613`) is confirmed syllabic `AB 38 E` by `HT 21 .3 OLE+E 3 JE` (fraction `E = 1/4` follows numeral `3` separately), yet excluded from `F2_ALL_ULTRA_29`; `F2_ALL_NO_FRAC_RIVAL_27` additionally removes `VIN+SA` (`A589`) and `HIDE+SA` (`A600–601`), where Salgarella (2020, 108 & n. 64) proposes fractional `SA`.
- **`TIER_2_CORE4_COMPOUND_NEW` (`2` deduplicated new pairs):** `OLE+KI+ME` and `OLE+QE+DI` contribute `(ME, OIL)` and `(QE, OIL)` without double-counting `KI` or `DI`.
- **`TIER_3_NEW_DOMAINS_DEDUP_10` (`10` deduplicated pictographic items across `5` new domains):** `*404/*407+A` (deduplicated single `(A, VESSEL)`), `*406VAS+KE`, `*413+SU`, `TI+*412VAS` (excluded in `F2_ALL_STRICT_VESSEL_28` as contents-ambiguous), `*OLIV+TU`, `CAPm+KU`, `HIDE+SA[B/L]` (deduplicated single `(SA, HIDE)`), `QI+SI` (`ZA 9`, pictographic `OVIS+SI`), 2-syllable `SUS+SI+RE` (`PH(?) 31a`, partial LB overlap via `SUS+SI` `14×`, excluded in Zero-LB tiers), and `VIR+KA`.
- **Disclosed 2-Syllable Wool Monogram (`MA+RU`, `WOOL`):** Kept outside `F2_FULL_36` and disclosed solely in `F2_FULL_37_WITH_MARU` (direct ancestor of LB `LANA`, `246` DAMOS docs).

### Anti-Circularity Synset Hygiene (`steelman_ligature_synsets.json`)

Every domain has strictly equal capacity `K` across all `5` languages (`OIL 10, GRAIN 10, WINE 6, TEXTILE 8, HIDE 6, LIVESTOCK 8, VESSEL 8, PERSONNEL 8, OLIVE 6, WOOL 6` = `380` entries, `76` per language):

- **Lexical choices.** Semitic `VESSEL` uses Bronze Age `sappu` (`SA`, `CAD S:167`, `DULAT 753–754`) rather than retro-projected `*suppu`; `PERSONNEL` uses `malku` (`MA`) alongside `kāhinu` (`KA`) rather than `kāribu`; `HIDE` uses `nādu` (`NA`, `CAD N/1:99`) rather than mistranslated `ṣarīpu`; `WINE` omits vessel `kadu`, beer `šikaru`, and Iron Age `raqḥu` (`K = 6` symmetrically across all 5 languages) and keeps Bronze Age NWS `yaynu` (`JA`, post-`*w > y` shift) rather than tuning to Minoan `*waynu`; `TEXTILE` uses Bronze Age `saqqu` (`CAD S:168`) rather than Iron Age Egyptian loan `šēšu`; `LIVESTOCK` contains strictly live-animal/herd qualifiers across all `5` arms (excluding `'flesh/meat'` from both Semitic and Hurrian).
- **Hurrian coverage.** A gloss can support a word’s general meaning while leaving its commodity use open. The six WINE candidates include four such adjectives and two vine or fruit terms.
- **Exact discrete probability normalization:** Each domain/language synset is deduplicated to unique `(C, V)` acrophones (eliminating `+log m` duplicate-acrophone bonuses) and normalized by its exact partition function `log Z_59(dom, lang)` over the `59`-sign Linear A CV grid (and `log Z_3481` over all `59 × 59` 2-sign sequences for `SUS+SI+RE` and `MA+RU`).

---

## 2. Part 1 (`Test F′`): 100% Frozen `acrophony_f.py` Synsets (`B = 10,000`, `beta = 6.0`)

| Tier | `n` | Winner vs. Runner-Up | `ΔLL` | `log₁₀(BF)` | Semitic `Z_perm` (`p_perm`) | Semitic `p_domain` |
|---|---:|---|---:|---:|---:|---:|
| **`F_BASE_10`** *(exact `acrophony_f.py` parity)* | `10` | **Semitic** vs. Hurrian | `+28.166` | `12.23` | `+5.53` (`0.00010`) | `0.00160` |
| `F_NEW_ULTRA_8` *(OOS new only)* | `8` | Anatolian vs. Hurrian | `+0.835` | `0.36` | `+0.68` (`0.29507`) | `0.78182` |
| `F_NEW_ONLY_14` *(OOS new only)* | `14` | Anatolian vs. Hurrian | `+1.472` | `0.64` | `+1.16` (`0.12389`) | `0.81302` |
| **`F_CORE4_ULTRA_18`** | `18` | **Semitic** vs. Hurrian | `+23.955` | `10.40` | `+4.74` (`0.00010`) | `0.00130` |
| **`F_CORE4_ZERO_LB_20`** | `20` | **Semitic** vs. Hurrian | `+21.916` | `9.52` | `+4.94` (`0.00010`) | `0.00140` |
| **`F_CORE4_ALL_24`** | `24` | **Semitic** vs. Hurrian | `+15.177` | `6.59` | `+4.49` (`0.00010`) | `0.01680` |
| **`F_CORE4_COMPOUNDS_26`** | `26` | **Semitic** vs. Hurrian | `+16.833` | `7.31` | `+4.41` (`0.00010`) | `0.01120` |

---

## 3. Part 2 (`Test F″`): Partition-Normalized 5-Language Steelman Model (`B = 10,000`, `beta = 6.0`)

### A. Linear B → Greek Calibration Gates (`PASS` on all three sets)

Unverified `VAS+PO` (Killen 2024, 764: vessel name unknown) and unattested `OLIV+A`/`OLIV+TI` (Killen 2024, 534) are excluded from the calibration gate, leaving `18` verified Greek ligatures (`16` rock-solid + `2` probable `OVIS+TA`/`SUS+KA`) across `6` domains (`OIL, GRAIN, TEXTILE, HIDE, LIVESTOCK, VESSEL`):

| Calibration Set | `n` (`doms`) | Winner vs. Runner-Up | `ΔLL` | `log₁₀(BF)` | `vs Unif-59` | Greek `Z_13` (`p_13` / `p_59`) | Greek `p_domain` |
|---|---:|---|---:|---:|---:|---:|---:|
| **`LB_CAL_BASE_6`** | `6` (`3`) | **Greek** vs. Hurrian | `+9.297` | `4.04` | `10^+3.98` | `+3.92` (`0.00050` / `0.00010`) | `0.01770` |
| **`LB_CAL_ROCK_SOLID_16`** | `16` (`6`) | **Greek** vs. Semitic | **`+23.096`** | **`10.03`** | **`10^+11.14`** | **`+6.23` (`0.00010` / `0.00010`)** | **`0.00010`** |
| **`LB_CAL_VERIFIED_18`** | `18` (`6`) | **Greek** vs. Semitic | **`+22.589`** | **`9.81`** | **`10^+12.48`** | **`+6.50` (`0.00010` / `0.00010`)** | **`0.00010`** |

*(Semitic's secondary Linear B lift `Z_13 = +2.98–3.22` stems from Bronze Age Wanderwörter shared with Greek—`TUN+KI` *kitānu → khitōn*, `TELA+PU` *būṣu*, `VAS+A/KA` *ʾagānu/kadu*—while trailing Greek by `+22.6` to `+23.1` nats.)*

### B. Linear A Multi-Domain Expansion Ladder (`B = 10,000`, `beta = 6.0`)

| Tier | `n` (`doms`) | Winner vs. Runner-Up | `ΔLL` | `log₁₀(BF)` | `vs Unif-59` | Sem `Z_13` (`p_13` / `p_59`) | Sem `Z_dom` (`p_domain`) |
|---|---:|---|---:|---:|---:|---:|---:|
| **`F2_BASE_10`** *(baseline on steelman)* | `10` (`3`) | **Semitic** vs. Hurrian | `+14.600` | `6.34` | `10^+3.37` | `+3.73` (`0.00040` / `0.00010`) | `+2.33` (`0.00750`) |
| `F2_OOS_NEW_CORE4_ULTRA_8` *(OOS)* | `8` (`3`) | Hurrian vs. Semitic | `+0.883` | `0.38` | `10^-1.55` | `+0.62` (`0.27107` / `0.16188`) | `+0.45` (`0.34447`) |
| `F2_OOS_NEW_DOMAINS_10` *(OOS)* | `10` (`5`) | Hurrian vs. Semitic | `+4.107` | `1.78` | `10^+0.84` | `+1.73` (`0.05339` / `0.02610`) | `-1.85` (`0.96270`) |
| `F2_OOS_ALL_NEW_ULTRA_19` *(OOS)* | `19` (`8`) | Hurrian vs. Semitic | `+2.779` | `1.21` | `10^-2.83` | `+1.47` (`0.08149` / `0.03300`) | `-0.03` (`0.51755`) |
| **`F2_CORE4_ULTRA_18`** | `18` (`3`) | **Semitic** vs. Hurrian | `+13.718` | `5.96` | `10^+1.43` | `+3.10` (`0.00170` / `0.00030`) | `+2.51` (`0.00470`) |
| **`F2_CORE4_ZERO_LB_20`** | `20` (`4`) | **Semitic** vs. Hurrian | `+13.747` | `5.97` | `10^+0.51` | `+2.99` (`0.00230` / `0.00070`) | `+2.23` (`0.01360`) |
| **`F2_ALL_NO_FRAC_RIVAL_27`** *(strictest clean)* | `27` (`7`) | **Semitic** vs. Hurrian | **`+15.849`** | **`6.88`** | **`10^+0.90`** | **`+3.68` (`0.00060` / `0.00010`)** | **`+2.98` (`0.00130`)** |
| **`F2_ALL_STRICT_VESSEL_28`** *(`-TI+*412VAS`)* | `28` (`8`) | **Semitic** vs. Hurrian | `+11.901` | `5.17` | `10^+0.27` | `+3.19` (`0.00210` / `0.00010`) | `+2.46` (`0.00680`) |
| **`F2_ALL_ULTRA_29`** *(primary clean tier)* | `29` (`8`) | **Semitic** vs. Hurrian | **`+11.821`** | **`5.13`** | `10^-0.67` | **`+3.08` (`0.00300` / `0.00020`)** | **`+2.09` (`0.01870`)** |
| **`F2_ALL_ZERO_LB_31`** | `31` (`9`) | **Semitic** vs. Hurrian | `+11.851` | `5.15` | `10^-1.60` | `+2.99` (`0.00320` / `0.00040`) | `+1.89` (`0.03120`) |
| **`F2_FULL_36`** *(incl. LB overlaps)* | `36` (`9`) | **Semitic** vs. Hurrian | `+7.443` | `3.23` | `10^-2.92` | `+2.74` (`0.00560` / `0.00070`) | `+1.50` (`0.06659`) |
| `F2_FULL_37_WITH_MARU` *(+ `WOOL`)* | `37` (`10`) | **Semitic** vs. Hurrian | `+7.322` | `3.18` | `10^-2.49` | `+2.83` (`0.00490` / `0.00030`) | `+1.50` (`0.06659`) |

*(Three additional intermediate tiers are archived in `runs/kernel-f-sensitivity-2026-12-08.json`: `F2_OOS_NEW_CORE4_14` [`n = 14`, Anatolian vs. Hurrian `ΔLL = +0.904`], `F2_OOS_NEW_DOMAINS_ZERO_LB_9` [`n = 9`, Hurrian vs. Semitic `ΔLL = +4.109`], and `F2_CORE4_COMPOUNDS_26` [`n = 26`, Semitic vs. Hurrian `ΔLL = +11.550`, `10^5.02 : 1`].)*

---

## 4. Robustness Controls (`LODO`, Temperature `beta`, Protocol C Consonant-Only)

- **Leave-One-Domain-Out (`LODO`) on `F2_ALL_ULTRA_29` (`B = 2,000`):** Semitic wins **`7 / 8` domain drops** (`GRAIN, HIDE, LIVESTOCK, OLIVE, PERSONNEL, VESSEL, WINE`: `ΔLL = +8.07` to `+14.12`, `p_13 = 0.00050–0.01099`, `p_domain = 0.00650–0.02599` except `Drop GRAIN` `0.184`). **Honest boundary:** dropping `OIL` (`10/29` items, including `6/10` of original Test F) flips the winner to Hurrian (`ΔLL = +1.49`), though Semitic still passes `p_13 = 0.02499`.
- **Temperature Sensitivity (`beta ∈ {3.0, 4.5, 6.0}`, `B = 2,000`):** At sharp `beta = 6.0`, unmodeled ligatures (Minoan `*w-` retention on `VIN+WA/WI`, contents-adjunct `TI+*412VAS`, `OLE+U/TU`, and `GRA+QE` where `series.json` maps `q → K`) push `vs Unif-59` negative for all `5` languages at `n ≥ 29`. At moderate temperatures **`beta = 3.0`** and **`beta = 4.5`**, Semitic cleanly beats **both** all `4` linguistic rivals **and** `Uniform-59` on every full tier (`beta = 4.5` on `F2_ALL_ULTRA_29`: `ΔLL = +7.38` [`10^3.20 : 1`], **`vs Unif-59 = 10^+2.41`**, `6`-way posterior from a `1%` prior = **`91.8%`**, `p_13 = 0.00250`, `p_domain = 0.01999`; `LB_CAL_VERIFIED_18`: Greek `ΔLL = +14.80`, `vs Unif-59 = 10^+9.96`, `p_13 = 0.00050`).
- **Protocol C Consonant-Series-Only Control (zero vowel weight, removing Egyptian filler-`e` artifacts):** `LB_CAL_VERIFIED_18` passes Greek (`ΔLL = +15.70`, `Z_13 = +4.55`, `p_13 = 0.00050`, `p_domain = 0.00050`); Linear A ranks Semitic `#1` across `F2_BASE_10` (`ΔLL = +9.39`, `p_13 = 0.03848`), `F2_ALL_ULTRA_29` (`ΔLL = +1.61`, `p_13 = 0.02899`), and `F2_FULL_36` (`ΔLL = +1.00`, `p_13 = 0.03948`).

---

## 5. Honest Interpretation (Why Test F Remains an Auxiliary Channel)

1. **Zero-LB-Overlap hygiene strengthens Semitic (`+4.41` nats):** Removing the `5` ligatures with Linear B overlap (`OLE+A, OLE+RA, TELA+KU, TELA+TE`, plus partial-overlap `SUS+SI+RE`) lifts Semitic from `10^3.23 : 1` (`F2_FULL_36`) to `10^5.15 : 1` (`F2_ALL_ZERO_LB_31`), ruling out Linear B borrowing as the source of the Semitic signal.
2. **Where new ligatures genuinely add power:** Excluding Salgarella's (2020) fraction rivals (`OLE+E, VIN+SA, HIDE+SA`), **`F2_ALL_NO_FRAC_RIVAL_27`** rises from `F2_BASE_10`'s `ΔLL = +14.60` (`10^6.34 : 1`, `p_domain = 0.00750`) to **`ΔLL = +15.85` (`10^6.88 : 1` [`~7.6M : 1`], `~3.5×` higher odds, `p_13 = 0.00060`, `p_59 = 0.00010`, `p_domain = 0.00130`)**, reinforced by clean blind hits on **`GRA+DA`** (*daganu*, `+3.34`), **`VIR+KA`** (*kāhinu*, `+2.09`), `*404/*407+A` (*ʾagānu*, `+0.06`), and `VIN+KA` (*karānu*, `+0.03`).
3. **Why new non-Core-4 ligatures do NOT independently replicate Semitic:** Once `lexicon.json`-linked and circular terms (`*suppu`, `kāribu`, `ṣarīpu`, `šiʾru`, `kadu`, `šēšu`) are scrubbed from the synsets and Hurrian's `o.Ü.` placeholders are replaced with Richter *BGH* lemmas, the strictly held-out `F2_OOS_NEW_DOMAINS_10` and `F2_OOS_ALL_NEW_ULTRA_19` slices do not win `#1` for Semitic on their own (Hurrian edges Semitic by `+2.78–4.11` nats, and `LODO Drop OIL` flips to Hurrian). This confirms `kaphtor`'s original epistemic classification: single-syllable ligature acrophony is a **valid, Linear-B-calibrated auxiliary channel** anchored primarily by `OIL`, `GRAIN`, and `VIR+KA`, sitting cleanly behind multi-syllable anchors ([[models/language-id-kernel/kernels/d-anchors|Test D]] + [[models/language-id-kernel/kernels/j-auto-anchors|Test J]]).

---

### Partial acrophony

This analysis adapts the partial-acrophony model developed by [@Dionysus8535](https://github.com/Dionysus8535).

Run `python3 models/language-id-kernel/sensitivity_f_prime.py --mixture` for the retrospective comparison at β = 6. The command checks Linear B and prints JSON. It leaves the original scores and ledger intact.

For each language fit the share π between zero and one that maximizes the summed log gain over uniform. Each observation has probability π times its normalized model probability plus (1 − π) times the uniform probability. Two-sign observations use 1/3,481. The fit counts each commodity and rendered sequence once and repeats after removing each domain.

| Sample | Fixed Semitic gain | Fitted Semitic gain | Fitted lead over Hurrian | Lead without oil |
| --- | ---: | ---: | ---: | ---: |
| Original 10 | +7.759 | +7.973 | +7.219 | +0.052 |
| Primary 29 | −1.548 | +7.129 | +5.058 | +0.085 |
| Ligatures and adjacent signs, 31 | −4.159 | +6.454 | +3.718 | −1.174 |
| 19 additions alone | −9.307 | +1.424 | +0.093 | +0.069 |
| Full 36 | −6.734 | +5.755 | +2.649 | −0.554 |

Greek leads on the 18 Linear B examples by 20.780 nats and keeps a lead of at least three nats after every domain omission. None of the five Linear A samples meets that descriptive stability criterion. The fitted share of 0.505 for the primary 29 is a model parameter. It cannot establish how often scribes used acrophony.

### Two wine sequences from Zakros

[The expanded record](runs/acrophony-f-mixture.json) preserves the 29-item comparison. Its additional `F2_LIGATURES_AND_SIGNS_31` sample includes two sequences under the existing WINE category. Each contributes one prediction. Their placement next to VIN is visible. Their role as phonetic qualifiers remains a hypothesis.

| Transcription | Corpus record and token (one-based) | SigLA logogram and position | GORILA III |
| --- | --- | --- | --- |
| `ME-VIN` | ZA15a, 10 | A507, 14 | p. 183, line 3 |
| `VIN-SU` | ZA5a, 3 | A593, 3 | pp. 152–153, line 1 |

The drawings separate the signs. The broader score allows either order while preserving the original transcriptions. The two rows come from one site. ZA 15b also has `VIN+RA`, already represented on other objects. This addition does not constitute an independent replication. Omitting `VIN-SU` leaves a fitted Semitic lead of 5.214 nats. Omitting `ME-VIN` leaves 3.497. Omitting all wine reproduces the same result for both samples.

In the Hurrian wine list, `šuḫi` gives the exact initial SU. Richter, *Bibliographisches Glossar des Hurritischen* (2012), p. 403, s.v. šuḫi [Ug], gives “new” with Sumerian [GI]BIL and Akkadian eššu. **“New wine” is a proposed application.** That entry provides no wine phrase. The model gives the same weight to an initial from a proposed qualifier as to one from an attested commodity term. On the fixed distributions, Greek gives the highest probability to ME and Hurrian to SU. These are comparisons of initials. They cannot identify either sign’s meaning.

Two pairs in the original 29 reuse a rendered prediction from the 18-item Linear B calibration despite different written hosts. `*404/*407+A` shares VESSEL/A with `VAS+A` and `QI+SI` shares LIVESTOCK/SI with `SUS+SI`. Historical tier names refer to the earlier exclusions. Neither Zakros addition repeats a calibration key.

### Which candidates are documented for wine?

The [row-level audit](kernels/f-wine-attestation.md) applies the same rule to all five languages. Ugaritic `yn ṭb`, Greek `ἐρυθρός` with `οἶνος` and Egyptian `jrp nḏm` support three modifiers. Six other descriptions lack comparable support in the sources checked. Removing all six gives a Semitic lead of 4.228 nats overall and a Hurrian lead of 0.173 without oil. In the latter comparison, omitting `VIN+KA` reverses the order. Restricting the supplied words to names and documented modifiers leaves the Hurrian list empty.

The [audit ledger](runs/wine-attestation-f.json) includes all single wine omissions without oil, equal-size subsets, the original scores and separate encodings for a disputed Hurrian witness. These are retrospective diagnostics within F. No wine observation occurs in the 18-item Linear B control.

## 6. Run It Yourself

The scripts use the Python 3.10+ standard library only—no packages, API keys, or downloads beyond cloning the repo:

```bash
git clone https://github.com/plasma-ai/kaphtor.git
cd kaphtor

# 1. Frozen Test F (Linear B calibration + 10 Linear A ligatures, ~1 s)
python3 models/language-id-kernel/acrophony_f.py --calibrate --run-linear-a --n-perm 10000

# 2. Full Tests F′ & F″ ladder verified bit-for-bit against the SHA-256-pinned ledger (~45 s)
python3 models/language-id-kernel/sensitivity_f_prime.py --check models/language-id-kernel/runs/kernel-f-sensitivity-2026-12-08.json
```

Command 2 exits `0` with `OK: models/language-id-kernel/runs/kernel-f-sensitivity-2026-12-08.json reproduced bit-for-bit.` Omit `--check` to print the full tables directly, or swap `python3` for `uv run --no-sync python`.
