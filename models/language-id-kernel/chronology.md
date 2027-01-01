---
name: models/language-id-kernel/chronology
title: "Chronological Breakdown of Cretan Inscriptions (Linear A, Libation Formulas, & Cretan Hieroglyphic)"
desc: "Dates of the Cretan inscriptions in Linear A and Cretan Hieroglyphic, counted by period, with the administrative archives set apart from the prayers, inked cups and libation formulas."
tags: [linear-a, chronology, cretan-hieroglyphic, libation-formula, io-za-2, statistical-audit]
created: 2026-12-02T20:15:00Z
updated: 2027-01-02T15:16:43Z
---

# Chronological Breakdown of Cretan Inscriptions (Linear A, Libation Formulas, & Cretan Hieroglyphic)

[[models/language-id-kernel/_index|..]]

This reference document records the verified chronological distribution of pre-Linear B inscriptions on Crete directly from the shipped `kaphtor` data files—`data/linear-a/corpus.json` (`1,719` Linear A records; `1,670` Cretan, `49` off-island), `data/linear-a/sigla_db.json` (`784` Cretan documents in Salgarella & Castellan's independent SigLA database), and `data/linear-a/cretan-hieroglyphic/cretan_hieroglyphic_inscriptions.json` (`397` Cretan Hieroglyphic records). All percentages use explicit denominators (`dated` vs. `all`) with 95% Wilson confidence intervals, and undated/unstratified contexts are preserved rather than imputed.

---

## 1. Headline Statistical Summary

1. **Administrative Linear A is overwhelmingly a Late Neopalatial (`LM IB`, c. 1480–1425 BCE) fire-destruction snapshot:**
   - **All Cretan supports (`1,549` dated / `1,670` total):** **`1,388` (`89.6%` of dated, 95% CI `[88.0%, 91.0%]`; `83.1%` of all)** date to `LM IB`, and **`1,487` (`96.0%` of dated, `[94.9%, 96.9%]`)** fall within the Neopalatial era (`MM III–LM IB`, c. 1700–1425 BCE).
   - **Not a nodule artifact:** Without the nodules, `861` of them from Haghia Triada's Portico 11 / Room 13, `LM IB` stands at **`86.4%`** of dated Cretan tablets (`356/412`, `[82.8%, 89.4%]`) and **`76.5%`** of dated non-nodule documents (`507/663`, `[73.1%, 79.5%]`). It has **`89.5%`** of the dated transcription tokens of Crete (`7,125/7,965`, `[88.8%, 90.1%]`), and **`84.0%`** in SigLA independently (`640/762`, `[81.2%, 86.4%]`).
2. **Prayers, inked incantations, and libation-formula inscriptions peak *earlier* (`MM III–LM IA`) and persist *longer* (`LM IIIA`):**
   - Across `38` non-tablet libation-formula bearers (`22` dated, `16` undated), **`18/22` (`81.8%` of dated)** belong to `MM III–LM IA` / general `LM I` (including **`IO Za 2`** at `MM III–LM I` and the earliest libation tables **`SY Za 1`** and **`SY Za 3`** at `MM IIIB`).
   - Only **`2/22` (`9.1%`)** dated formula bearers are `LM IB` (`KO Za 1`, `ZA Zb 3`)—a highly significant divergence from dated Cretan tablets (`356/412 = 86.4%`, one-sided Fisher's exact $p = 1.29 \times 10^{-14}$).
   - The two inked ritual cups **`KN Zc 6`** and **`KN Zc 7`** date to **`MM IIIB`** (c. 1650–1600 BCE), more than a century before the `LM IB` archives; conversely, **`KH Zc 106`** (`LM IIIA1`) and **`PO Zc 1`** (`LM IIIA1–2`) show the `(J)A-SA-SA-RA-ME` formula surviving into Mycenaean-period Crete (c. 1400–1300 BCE).
3. **Cretan Hieroglyphic (`N = 397`, `254` dated) forms the mirror-image Protopalatial horizon:**
   - **`206/254` (`81.1%` of dated, `[75.8%, 85.4%]`)** date to **`MM II`** (c. 1800–1700 BCE), and **`216/254` (`85.0%`)** fall in `EM III–MM II/II–III`, with `29/254` (`11.4%`) in `MM III` and `6/254` (`2.4%`) in `LM I / MR I`.

---

## 2. Linear A on Crete by Support Class & Horizon

| Cretan Linear A Slice | Total $N$ | Dated $N$ | Undated | **Protopalatial** (`MM I–II`) | **Early Neopalatial** (`MM III` / `MM III–LM I`) | **Mid-Neopalatial** (`LM IA` / `LM I`) | **Late Neopalatial** (`LM IB`) | `LM IB` 95% Wilson CI (of dated) | **Post-LM IB** (`LM II–IIIA+`) |
|---|---:|---:|---:|---:|---:|---:|---:|---|---:|
| **All Cretan supports** | 1,670 | 1,549 | 121 (7.2%) | 56 (3.6%) | 46 (3.0%) | 53 (3.4%) | **1,388 (89.6%)** | `[88.0%, 91.0%]` | 6 (0.4%) |
| **Tablets only** | 425 | 412 | 13 (3.1%) | 22 (5.3%) | 14 (3.4%) | 20 (4.9%) | **356 (86.4%)** | `[82.8%, 89.4%]` | 0 (0.0%) |
| **Non-nodule documents** | 782 | 663 | 119 (15.2%) | 54 (8.1%) | 45 (6.8%) | 51 (7.7%) | **507 (76.5%)** | `[73.1%, 79.5%]` | 6 (0.9%) |
| **Transcription tokens** (words, logograms, numerals, dividers, line breaks) | 8,384 | 7,965 | 419 (5.0%) | 192 (2.4%) | 277 (3.5%) | 360 (4.5%) | **7,125 (89.5%)** | `[88.8%, 90.1%]` | 11 (0.1%) |
| **SigLA Crete (independent)** | 784 | 762 | 22 (2.8%) | 54 (7.1%) | 35 (4.6%) | 31 (4.1%) | **640 (84.0%)** | `[81.2%, 86.4%]` | 2 (0.3%) |
| **Stone & metal votives** | 76 | 38 | 38 (50.0%) | 3 (7.9%) | 6 (15.8%) | **17 (44.7%)** | 12 (31.6%) | `[19.1%, 47.5%]` | 0 (0.0%) |

*(All percentages in the horizon columns are shares of **dated** records. Outside Crete, `corpus.json` holds `49` off-island inscriptions: Thera `19`, Kea `8`, Miletos `4`, Milos `3`, Kythera `2`, Mycenae `2`, Samothrace `2`, Troy `2`, Argos `1`, Drama in Bulgaria `1`, Haghios Stephanos `1`, Lachish `1`, Margiana `1`, Tel Haror `1`, Tiryns `1`.)*

### Major Cretan Sites by Chronological Anchor (`corpus.json`)

| Cretan Site | Total Docs | Dominant Chronological Context(s) |
|---|---:|---|
| **Haghia Triada** | 1,111 | `1,111` `LM IB` (incl. `861` Portico 11 / Room 13 nodules) |
| **Khania** | 226 | `208` `LM IB`, `11` Undated, `3` `LM I`, `2` `LM IIIA`, `1` `MM III`, `1` Geometric |
| **Phaistos** | 66 | **`50` `MM IIB`**, `7` Undated, `5` `MM IIIB`, `2` `MM III`, `1` `MM IIIA`, `1` `MM II` |
| **Knossos** | 57 | `28` Undated, `16` `LM IA`, `8` `MM IIIB`, `2` `LM II`, `1` `MM III`, `1` `MM II–III` (`KN Zg 55`), `1` `MM IIA` |
| **Zakros** | 53 | `48` `LM IB`, `2` `LM I`, `2` Undated, `1` `LM IA` |
| **Palaikastro** | 25 | `22` Undated (Petsophas mixed sanctuary deposit), `1` `LM IB`, `2` Neopalatial / `MM III–LM I` |
| **Malia** | 22 | **`18` `MM IIIB`**, `3` Undated, `1` `LM IA` |
| **Iouktas** | 16 | `9` Undated, `4` `LM I`, `2` `MM III–LM I` (`IO Za 2`, `IO Za 16`), `1` `LM IA` (`IO Za 6`) |
| **Arkhanes** | 12 | `11` `LM I`, `1` `MM IA` (`ARKH Zc 8`) |
| **Syme** | 12 | `6` `LM IA`, `2` `MM IIIB`, `2` Undated, `1` `LM I`, `1` `MM IIIA` (`SY Za 6`) |
| **Petras** | 11 | `7` `LM IB`, `3` Undated, `1` `MM III` |
| **Tylissos / Gournia / Pyrgos** | 15 | Predominantly `LM IB` (`8`) and Undated (`5`) |

---

## 3. Prayers, Spells, Inked Cups, & Libation Formula Attestations

Non-administrative ritual and votive inscriptions follow a markedly different chronological curve from the clay archives. Detecting all non-tablet inscriptions carrying canonical libation-formula stems (`A-TA-I-*301-WA-JA` / `JA-TA-I-*301-U-JA` / `TA-NA-I-*301`, `(J)A-SA-SA-RA-ME/MA`, `U-NA-KA-NA-SI` / `U-NA-RU-KA-NA-TI`, `I-PI-NA-MA` / `I-PI-NA-MI-NA`, `SI-RU-TE`, `JA-DI-KI-TU` / `DI-KI-TE`, `TA-NA-RA-TE-U-TI-NU`, `DA-MA-TE`) yields **`38` inscriptions (`22` dated, `16` undated)**:

| Horizon (Libation Formula Bearers, `N = 38`, `22` dated) | Count | % of All | % of Dated | Representative Inscriptions |
|---|---:|---:|---:|---|
| **Early Neopalatial (`MM IIIB` / `MM III–LM I` / Neopalatial)** | 7 | 18.4% | **31.8%** | `SY Za 1`, `SY Za 3`, **`IO Za 2`**, `IO Za 16`, `AP Za 2`, `PS Za 2`, `PK Za 27` |
| **Mid-Neopalatial (`LM IA` / general `LM I`)** | 11 | 28.9% | **50.0%** | `IO Za 6`, `KN Za 10`, `PR Za 1`, `SY Za 4`, `SY Za 8`, `IO Za 7/8/12`, `IO Zb 10`, `SY Za 2`, `PL Zf 1` |
| **Late Neopalatial (`LM IB`)** | 2 | 5.3% | **9.1%** | `KO Za 1`, `ZA Zb 3` |
| **Post-LM IB / Mycenaean Crete (`LM IIIA1`–`LM IIIA2`)** | 2 | 5.3% | **9.1%** | **`KH Zc 106`**, **`PO Zc 1`** |
| **Undated / unstratified cult deposits** | 16 | 42.1% | — | `PK Za 4, 8, 10, 11, 12, 14, 15`, `IO Za 3, 11, 14, 15`, `AP Za 1`, `TL Za 1`, `VRY Za 1`, `AR Zf 1–2` |

### Key Dated Prayers, Incantations, & Ritual Objects

| Inscription | Site | Support | `corpus.json` Date | Formula / Ritual Feature |
|---|---|---|---|---|
| **`ARKH Zc 8`** | Arkhanes | Inked vessel | `MM IA` | Earliest dated inked Linear A text |
| **`KN Zc 6`**, **`KN Zc 7`** | Knossos | Inked clay cups | **`MM IIIB`** | Longest continuous inked ritual/incantation cup inscriptions |
| **`SY Za 6`** | Syme | Stone vessel | `MM IIIA` | `DA-SE-RA-TE` |
| **`SY Za 1`**, **`SY Za 3`** | Syme | Stone libation tables | **`MM IIIB`** (`SY Za 3` *tpq*) | Earliest dated `A-TA-I-*301-WA-JA` & `SI-RU-TE` attestations |
| **`IO Za 2`** | Iouktas | Stone libation table | **`MM III – LM I`** | Complete 7-word central libation prayer (`A-TA-I-*301-WA-JA` … `TA-NA-RA-TE-U-TI-NU`) |
| **`IO Za 16`** | Iouktas | Serpentine libation table | `MM IIIB–LM I` | `JA-SA-SA-RA-ME · U-NA-RU-KA[` |
| **`AP Za 2`**, **`PS Za 2`** | Apodoulou, Psykhro | Stone vessels | `MM III–LM I` | `I-PI-NA-MA`; `TA-NA-I-*301-... · JA-SA-SA-RA-ME` |
| **`IO Za 6`**, **`KN Za 10`**, **`PR Za 1`**, **`SY Za 4`**, **`SY Za 8`** | Iouktas, Knossos, Prassa, Syme | Stone libation tables | **`LM IA`** | Peak libation-formula horizon (`A-TA-I-*301-WA-JA`, `JA-SA-SA-RA-ME/MA`, `TA-NA-I-*301-U-TI-NU`) |
| **`KN Zf 13`**, **`CR Zf 1`** | Knossos (Mavro Spelio), Crete | Gold ring; metal axe/pin | **`MM IIIB`**; **`LM IA`** | Spiral gold-ring inscription (`A-RE-NE-SI-DI-*301-...`); `CR Zf 1` formulaic metal votive |
| **`IO Za 7, 8, 12`**, **`IO Zb 10`**, **`SY Za 2`**, **`PL Zf 1`** | Iouktas, Syme, Platanos | Stone/clay vessels; silver pin | `LM I` | Full Neopalatial spread across peak sanctuary & personal silver pin |
| **`KO Za 1`**, **`ZA Zb 3`** | Kophinas, Zakros | Stone table; wine pithos | **`LM IB`** | `A-TA-I-*301-WA-JA … U-NA-KA-NA-SI … I-PI-NA-MA · SI-RU-TE`; `A-TA-I-*301-DE-KA` |
| **`HT Zf 163–169`**, **`HT Zf (HM 767)`** | Haghia Triada | Metal objects | `LM IB` | Late Neopalatial metal inscriptions |
| **`KH Zc 106`** | Khania | Painted cup | **`LM IIIA1`** | `]-SA-SA-RA-MI` (post-LM IB survival) |
| **`PO Zc 1`** | Poros Herakleiou | Terracotta statuette | **`LM IIIA1–2`** | `RI-QE-TI-A-SA-SA-RA-[·]` (latest dated formula survival) |

*Archaeological note on undated cult deposits:* `PK Za 4–28` (including `PK Za 11`, scored in Test G) derive mostly from unstratified or mixed Petsophas peak-sanctuary deposits (conventionally attributed to Neopalatial `MM III–LM I`, with `PK Za 27` explicitly tagged `Neopalatial`). Similarly, the inscribed bronze/gold axes **`AR Zf 1–2`** (`I-DA-MA-TE`) come from the unstratified `MM III–LM IA` Arkalochori cave votive hoard. They remain counted under `Undated` in the strict `corpus.json` table above so stratified and unstratified dates are never conflated.

---

## 4. Cretan Hieroglyphic Comparison (`N = 397`)

From the `date` field of `data/linear-a/cretan-hieroglyphic/cretan_hieroglyphic_inscriptions.json` (`397` records: `254` dated, `143` undated, most of them stray seals; the dates by style in `attested` are not counted):

| Horizon (Cretan Hieroglyphic) | Count | % of All (`397`) | % of Dated (`254`) | 95% Wilson CI (of dated) |
|---|---:|---:|---:|---|
| **Prepalatial / Early Protopalatial** (`MM IA`, `EM III–MM IA`, `MM IB–II`) | 5 | 1.3% | 2.0% | `[0.8%, 4.5%]` |
| **Protopalatial `MM II`** (`MM II`, `[MM II]`, `MM II ?`, `MM IIA`, `MM IIA–IIB`, `MM IIB`) | **206** | 51.9% | **81.1%** | `[75.8%, 85.4%]` |
| **Transitional `MM II–III`** | 5 | 1.3% | 2.0% | `[0.8%, 4.5%]` |
| **Early Neopalatial `MM III`** (`MM III`, `[MM III]`, `MM III–LM IA`) | 29 | 7.3% | 11.4% | `[8.1%, 15.9%]` |
| **Late Neopalatial `LM I / MR I`** | 6 | 1.5% | 2.4% | `[1.1%, 5.1%]` |
| **Other / later (`[MR]`, `Géom.`)** | 3 | 0.8% | 1.2% | `[0.4%, 3.4%]` |
| **Undated** (predominantly unstratified seals) | 143 | 36.0% | — | — |

**The Knossos Hieroglyphic Deposit.** Of the `206` `MM II` records, `92` are Knossos documents and sealings, most of them from the Deposit, that CHIC dates `[MM II]` by style or type. Schoep (2001, 147) finds "archaeological indications" that the date of their deposition "might be MM III rather than MM IIB", from the MM III sherds beneath the staircase. The documents "may therefore be situated in time" between those of Petras and those of the Malia palace, a date that "must remain conjectural as it lacks stratigraphical evidence" (2001, 157). The table keeps CHIC's date. With all `92` in `MM III`, `MM II` would hold `114/254` (`44.9%`) and `MM III` `121/254` (`47.6%`).

**The Petras archive.** Its documents lay in an "otherwise undisturbed MM IIB layer" (Tsipopoulou and Hallager 2010, 26) and are dated `MM IIB`. The medallion `PE He 001`, from the corridor of the northern magazines, stays undated.

---

## 5. Synchronism with Ancient Near Eastern & Egyptian Reference Corpora

Because **89% of dated Linear A transcription tokens fall in `LM IB` (c. 1480–1425 BCE)** while **libation formulas peak in `MM III–LM IA` (c. 1700–1480 BCE)** and **Cretan Hieroglyphic peaks in `MM II` (c. 1800–1700 BCE)**, the comparative chronological alignment for the `kaphtor` test suite is:

| Cretan Horizon | Dominant Script / Genre | Synchronous ANE & Egyptian Corpora |
|---|---|---|
| **Protopalatial `MM II` (c. 1800–1700 BCE)** | Cretan Hieroglyphic (`81.1%`), Phaistos Linear A (`50` docs) | Old Babylonian Mari (`ARM 26`, `FM`), Alalakh VII, Amorite (Buck/de Boer), Middle Kingdom Egypt (`PNM v6`) |
| **Early–Mid Neopalatial `MM III–LM IA` (c. 1700–1480 BCE)** | Linear A libation formulas (`IO Za 2`, `SY Za`, `KN Zc 6–7`, `KN Zf 13`) | Second Intermediate Period / Early 18th Dynasty Egypt (`PNM v6`, Hyksos/Levantine contact), Early Alalakh IV / Mittani expansion |
| **Late Neopalatial `LM IB` (c. 1480–1425 BCE)** | Linear A administrative archives (`86.4%` tablets, `89.5%` transcription tokens) | 18th Dynasty Egypt (Hatshepsut–Thutmose III–Amenhotep II, Rekhmire Keftiu tombs, `ProM`), Alalakh IV (Niedorf), early Ugarit, pre-Amarna Levant |
| **Final Palatial `LM II–IIIA` (c. 1425–1300 BCE)** | Knossos Linear B; late Linear A formula survivals (`KH Zc 106`, `PO Zc 1`) | Amarna Letters (Hess), Ugarit (Kinlaw/Watson/ORACC), Middle Assyria, Hittite Empire (`LAMAN`/`HPN`) |
