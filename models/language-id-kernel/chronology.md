---
name: models/language-id-kernel/chronology
title: "Chronological Breakdown of Cretan Inscriptions (Linear A, Libation Formulas, & Cretan Hieroglyphic)"
desc: "Statistical audit of Cretan inscription dates across corpus.json, sigla_db.json, and cretan_hieroglyphic_inscriptions.json, separating administrative LM IB archives (87.6–90.2% of dated texts) from earlier MM III–LM IA prayers, inked cups, and libation formulas (including IO Za 2) and Protopalatial MM II Cretan Hieroglyphic (77.1%)."
tags: [linear-a, chronology, cretan-hieroglyphic, libation-formula, io-za-2, statistical-audit]
created: 2026-12-02T20:15:00Z
updated: 2026-12-03T12:28:49Z
---

# Chronological Breakdown of Cretan Inscriptions (Linear A, Libation Formulas, & Cretan Hieroglyphic)

[[models/language-id-kernel/_index|..]]

This reference document records the verified chronological distribution of pre-Linear B inscriptions on Crete directly from the shipped `kaphtor` data files—`data/linear-a/corpus.json` (`1,719` Linear A records; `1,675` Cretan, `44` off-island), `data/linear-a/sigla_db.json` (`784` Cretan documents in Salgarella & Castellan's independent SigLA database), and `data/linear-a/cretan-hieroglyphic/cretan_hieroglyphic_inscriptions.json` (`387` Cretan Hieroglyphic records). All percentages use explicit denominators (`dated` vs. `all`) with 95% Wilson confidence intervals, and undated/unstratified contexts are preserved rather than imputed.

---

## 1. Headline Statistical Summary

1. **Administrative Linear A is overwhelmingly a Late Neopalatial (`LM IB`, c. 1480–1425 BCE) fire-destruction snapshot:**
   - **All Cretan supports (`1,521` dated / `1,675` total):** **`1,372` (`90.2%` of dated, 95% CI `[88.6%, 91.6%]`; `81.9%` of all)** date to `LM IB`, and **`1,461` (`96.1%` of dated, `[95.0%, 96.9%]`)** fall within the Neopalatial era (`MM III–LM IB`, c. 1700–1425 BCE).
   - **Not a nodule artifact:** Removing Haghia Triada's `862` nodules from Portico 11 / Room 13 leaves `LM IB` at **`87.6%`** of dated Cretan tablets (`352/402`, `[84.0%, 90.4%]`), **`77.5%`** of dated non-nodule documents (`496/640`, `[74.1%, 80.6%]`), **`90.1%`** of dated Cretan word tokens (`7,080/7,859`, `[89.4%, 90.7%]`), and **`84.0%`** in SigLA independently (`640/762`, `[81.2%, 86.4%]`).
2. **Prayers, inked incantations, and libation-formula inscriptions peak *earlier* (`MM III–LM IA`) and persist *longer* (`LM IIIA`):**
   - Across `38` non-tablet libation-formula bearers (`22` dated, `16` undated), **`18/22` (`81.8%` of dated)** belong to `MM III–LM IA` / general `LM I` (including **`IO Za 2`** at `MM III–LM I` and the earliest libation tables **`SY Za 1`** and **`SY Za 3`** at `MM IIIB`).
   - Only **`2/22` (`9.1%`)** dated formula bearers are `LM IB` (`KO Za 1`, `ZA Zb 3`)—a highly significant divergence from dated Cretan tablets (`352/402 = 87.6%`, one-sided Fisher's exact $p = 3.16 \times 10^{-15}$).
   - The two inked ritual cups **`KN Zc 6`** and **`KN Zc 7`** date to **`MM IIIA`** (c. 1700–1650 BCE), ~200 years before the `LM IB` archives; conversely, **`KH Zc 106`** (`LM IIIA1`) and **`PO Zc 1`** (`LM IIIA1–2`) show the `(J)A-SA-SA-RA-ME` formula surviving into Mycenaean-period Crete (c. 1400–1300 BCE).
3. **Cretan Hieroglyphic (`N = 387`, `214` dated) forms the mirror-image Protopalatial horizon:**
   - **`165/214` (`77.1%` of dated, `[71.0%, 82.2%]`)** date to **`MM II`** (c. 1800–1700 BCE), and **`176/214` (`82.2%`)** fall in `EM II–MM II/II–III`, with `29/214` (`13.6%`) in `MM III` and `5/214` (`2.3%`) in `LM I / MR I`.

---

## 2. Linear A on Crete by Support Class & Horizon

| Cretan Linear A Slice | Total $N$ | Dated $N$ | Undated | **Protopalatial** (`MM I–II`) | **Early Neopalatial** (`MM III` / `MM III–LM I`) | **Mid-Neopalatial** (`LM IA` / `LM I`) | **Late Neopalatial** (`LM IB`) | `LM IB` 95% Wilson CI (of dated) | **Post-LM IB** (`LM II–IIIA+`) |
|---|---:|---:|---:|---:|---:|---:|---:|---|---:|
| **All Cretan supports** | 1,675 | 1,521 | 154 (9.2%) | 54 (3.6%) | 42 (2.8%) | 47 (3.1%) | **1,372 (90.2%)** | `[88.6%, 91.6%]` | 6 (0.4%) |
| **Tablets only** | 425 | 402 | 23 (5.4%) | 22 (5.5%) | 12 (3.0%) | 16 (4.0%) | **352 (87.6%)** | `[84.0%, 90.4%]` | 0 (0.0%) |
| **Non-nodule documents** | 786 | 640 | 146 (18.6%) | 52 (8.1%) | 41 (6.4%) | 45 (7.0%) | **496 (77.5%)** | `[74.1%, 80.6%]` | 6 (0.9%) |
| **Word tokens (Crete)** | 8,388 | 7,859 | 529 (6.3%) | 188 (2.4%) | 261 (3.3%) | 319 (4.1%) | **7,080 (90.1%)** | `[89.4%, 90.7%]` | 11 (0.1%) |
| **SigLA Crete (independent)** | 784 | 762 | 22 (2.8%) | 54 (7.1%) | 35 (4.6%) | 31 (4.1%) | **640 (84.0%)** | `[81.2%, 86.4%]` | 2 (0.3%) |
| **Stone & metal votives** | 76 | 36 | 40 (52.6%) | 1 (2.8%) | 5 (13.9%) | **18 (50.0%)** | 12 (33.3%) | `[20.2%, 49.7%]` | 0 (0.0%) |

*(All percentages in the horizon columns are shares of **dated** records. Outside Crete, `corpus.json` holds `44` off-island inscriptions: Thera `19`, Kea `8`, Miletos `4`, Milos `3`, Kythera `2`, Mycenae `2`, Samothrace `2`, Haghios Stephanos `1`, Lachish `1`, Tel Haror `1`, Tiryns `1`.)*

### Major Cretan Sites by Chronological Anchor (`corpus.json`)

| Cretan Site | Total Docs | Dominant Chronological Context(s) |
|---|---:|---|
| **Haghia Triada** | 1,111 | `1,111` `LM IB` (incl. `862` Portico 11 / Room 13 nodules) |
| **Khania** | 226 | `193` `LM IB`, `28` Undated, `2` `LM IIIA`, `1` `LM I`, `1` Geometric |
| **Phaistos** | 66 | **`50` `MM IIB`**, `8` Undated, `5` `MM IIIB`, `2` `MM III`, `1` `MM II` |
| **Knossos** | 57 | `34` Undated, `13` `LM IA`, `5` `MM IIIB`, `2` `MM IIIA`, `1` `MM IIA` |
| **Zakros** | 53 | `50` `LM IB`, `2` Undated, `1` `LM IA` |
| **Palaikastro** | 25 | `22` Undated (Petsophas mixed sanctuary deposit), `1` `LM IB`, `2` Neopalatial / `MM III–LM I` |
| **Malia** | 22 | **`18` `MM IIIB`**, `3` Undated, `1` `LM IA` |
| **Iouktas** | 16 | `9` Undated, `4` `LM I`, `2` `MM III–LM I` (`IO Za 2`, `IO Za 16`), `1` `LM IA` (`IO Za 6`) |
| **Arkhanes** | 12 | `11` `LM I`, `1` `MM IA` (`ARKH Zc 8`) |
| **Syme** | 12 | `6` `LM IA`, `2` `MM IIIB`, `2` Undated, `1` `LM I`, `1` `MM IIIA` (`SY Za 6`) |
| **Petras** | 11 | `6` Undated, `5` `LM IB` |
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
| **Undated / unstratified cult deposits** | 16 | 42.1% | — | `PK Za 4, 8, 10, 11, 12, 14, 15`, `IO Za 3, 11, 14, 15`, `AP Za 1`, `TL Za 1`, `VRY Za 1`, `AR Zf 1–2`, `KY Za 2` |

### Key Dated Prayers, Incantations, & Ritual Objects

| Inscription | Site | Support | `corpus.json` Date | Formula / Ritual Feature |
|---|---|---|---|---|
| **`ARKH Zc 8`** | Arkhanes | Inked vessel | `MM IA` | Earliest dated inked Linear A text |
| **`KN Zc 6`**, **`KN Zc 7`** | Knossos | Inked clay cups | **`MM IIIA`** | Longest continuous inked ritual/incantation cup inscriptions |
| **`SY Za 6`** | Syme | Stone vessel | `MM IIIA` | `DA-SE-RA-TE` |
| **`SY Za 1`**, **`SY Za 3`** | Syme | Stone libation tables | **`MM IIIB`** (`SY Za 3` *tpq*) | Earliest dated `A-TA-I-*301-WA-JA` & `SI-RU-TE` attestations |
| **`IO Za 2`** | Iouktas | Stone libation table | **`MM III – LM I`** | Complete 7-word central libation prayer (`A-TA-I-*301-WA-JA` … `TA-NA-RA-TE-U-TI-NU`) |
| **`IO Za 16`** | Iouktas | Serpentine libation table | `MM IIIB–LM I` | `JA-SA-SA-RA-ME · U-NA-RU-KA[` |
| **`AP Za 2`**, **`PS Za 2`** | Apodoulou, Psykhro | Stone vessels | `MM III–LM I` | `I-PI-NA-MA`; `TA-NA-I-*301-... · JA-SA-SA-RA-ME` |
| **`IO Za 6`**, **`KN Za 10`**, **`PR Za 1`**, **`SY Za 4`**, **`SY Za 8`** | Iouktas, Knossos, Prassa, Syme | Stone libation tables | **`LM IA`** | Peak libation-formula horizon (`A-TA-I-*301-WA-JA`, `JA-SA-SA-RA-ME/MA`, `TA-NA-I-*301-U-TI-NU`) |
| **`KN Zf 13`**, **`CR Zf 1`** | Knossos (Mavro Spelio), Crete | Gold ring; metal axe/pin | **`LM IA`** | Spiral gold-ring inscription (`A-RE-NE-SI-DI-*301-...`); `CR Zf 1` formulaic metal votive |
| **`IO Za 7, 8, 12`**, **`IO Zb 10`**, **`SY Za 2`**, **`PL Zf 1`** | Iouktas, Syme, Platanos | Stone/clay vessels; silver pin | `LM I` | Full Neopalatial spread across peak sanctuary & personal silver pin |
| **`KO Za 1`**, **`ZA Zb 3`** | Kophinas, Zakros | Stone table; wine pithos | **`LM IB`** | `A-TA-I-*301-WA-JA … U-NA-KA-NA-SI … I-PI-NA-MA · SI-RU-TE`; `A-TA-I-*301-DE-KA` |
| **`HT Zf 163–169`**, **`HT Zf (HM 767)`** | Haghia Triada | Metal objects | `LM IB` | Late Neopalatial metal inscriptions |
| **`KH Zc 106`** | Khania | Painted cup | **`LM IIIA1`** | `]-SA-SA-RA-MI` (post-LM IB survival) |
| **`PO Zc 1`** | Poros Herakleiou | Terracotta statuette | **`LM IIIA1–2`** | `RI-QE-TI-A-SA-SA-RA-[·]` (latest dated formula survival) |

*Archaeological note on undated cult deposits:* `PK Za 4–28` (including `PK Za 11`, scored in Test G) derive mostly from unstratified or mixed Petsophas peak-sanctuary deposits (conventionally attributed to Neopalatial `MM III–LM I`, with `PK Za 27` explicitly tagged `Neopalatial`). Similarly, the inscribed bronze/gold axes **`AR Zf 1–2`** (`I-DA-MA-TE`) come from the unstratified `MM III–LM IA` Arkalochori cave votive hoard. They remain counted under `Undated` in the strict `corpus.json` table above so stratified and unstratified dates are never conflated.

---

## 4. Cretan Hieroglyphic Comparison (`N = 387`)

From `data/linear-a/cretan-hieroglyphic/cretan_hieroglyphic_inscriptions.json` (`387` records: `214` dated, `173` undated stray seals):

| Horizon (Cretan Hieroglyphic) | Count | % of All (`387`) | % of Dated (`214`) | 95% Wilson CI (of dated) |
|---|---:|---:|---:|---|
| **Prepalatial / Early Protopalatial (`EM II–MM IA`)** | 7 | 1.8% | 3.3% | `[1.6%, 6.6%]` |
| **Protopalatial `MM II`** (`MM II`, `[MM II]`, `MM II ?`) | **165** | 42.6% | **77.1%** | `[71.0%, 82.2%]` |
| **Transitional `MM II–III`** | 4 | 1.0% | 1.9% | `[0.7%, 4.7%]` |
| **Early Neopalatial `MM III`** (`MM III`, `[MM III]`, `MM III–LM IA`) | 30 | 7.8% | 14.0% | `[10.0%, 19.3%]` |
| **Late Neopalatial `LM I / MR I`** | 5 | 1.3% | 2.3% | `[1.0%, 5.4%]` |
| **Other / later (`[MR]`, `Géom.`)** | 3 | 0.8% | 1.4% | `[0.5%, 4.0%]` |
| **Undated** (predominantly unstratified seals) | 173 | 44.7% | — | — |

---

## 5. Synchronism with Ancient Near Eastern & Egyptian Reference Corpora

Because **90% of dated Linear A administrative tokens fall in `LM IB` (c. 1480–1425 BCE)** while **libation formulas peak in `MM III–LM IA` (c. 1700–1480 BCE)** and **Cretan Hieroglyphic peaks in `MM II` (c. 1800–1700 BCE)**, the comparative chronological alignment for the `kaphtor` test suite is:

| Cretan Horizon | Dominant Script / Genre | Synchronous ANE & Egyptian Corpora |
|---|---|---|
| **Protopalatial `MM II` (c. 1800–1700 BCE)** | Cretan Hieroglyphic (`77.1%`), Phaistos Linear A (`50` docs) | Old Babylonian Mari (`ARM 26`, `FM`), Alalakh VII, Amorite (Buck/de Boer), Middle Kingdom Egypt (`PNM v6`) |
| **Early–Mid Neopalatial `MM III–LM IA` (c. 1700–1480 BCE)** | Linear A libation formulas (`IO Za 2`, `SY Za`, `KN Zc 6–7`, `KN Zf 13`) | Second Intermediate Period / Early 18th Dynasty Egypt (`PNM v6`, Hyksos/Levantine contact), Early Alalakh IV / Mittani expansion |
| **Late Neopalatial `LM IB` (c. 1480–1425 BCE)** | Linear A administrative archives (`87.6%` tablets, `90.1%` word tokens) | 18th Dynasty Egypt (Hatshepsut–Thutmose III–Amenhotep II, Rekhmire Keftiu tombs, `ProM`), Alalakh IV (Niedorf), early Ugarit, pre-Amarna Levant |
| **Final Palatial `LM II–IIIA` (c. 1425–1300 BCE)** | Knossos Linear B; late Linear A formula survivals (`KH Zc 106`, `PO Zc 1`) | Amarna Letters (Hess), Ugarit (Kinlaw/Watson/ORACC), Middle Assyria, Hittite Empire (`LAMAN`/`HPN`) |
