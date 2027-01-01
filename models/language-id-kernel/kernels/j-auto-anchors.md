---
name: models/language-id-kernel/kernels/j-auto-anchors
title: "Test J: Automated Dictionaries and the Strongest Rival"
desc: "Anchor words looked up by rule in open dictionaries, with the leading language compared directly with its strongest rival."
tags: [linear-a, kernel-j, anchors, dictionaries, retrospective]
created: 2026-11-23T19:35:00Z
updated: 2027-01-02T00:48:29Z
---

# Test J: Automated Dictionaries and the Strongest Rival

[[models/language-id-kernel/kernels/_index|..]]

**Does the best Semitic dictionary lead its strongest rival by more than we would expect after reassigning the signs or meanings?** On seven words covered by every comparable dictionary, the Bronze Age Semitic list leads Sumerian by **2.793 nats**. The lead survives every single-word omission. It ranks in the upper 6.75% of consonant grids, and **19 of 42** assignments of meanings give an equally large or larger lead. The ranking is stable. The proposed meanings do little to distinguish it from other assignments.

## Direct comparison

This retrospective extension of [Test D](d-anchors.md) uses J’s existing `LA_VESSEL_CLEAN_8` words, meanings and dictionary rules. [@Dionysus8535](https://github.com/Dionysus8535) developed the rival comparison adapted in D and here. No new inscriptions enter this analysis.

| Uncapped comparison | Words | Leader over strongest rival | Lead in nats | Consonant grids | Meaning assignments | Meanings within length |
|---|---:|---|---:|---:|---:|---:|
| Linear B control | 9 | Greek over Bronze Age Semitic | +4.620 | 27/40,320 | 1,120/181,440 | 17/576 |
| Linear B, shared coverage | 4 | Greek over Bronze Age Semitic | +1.506 | 234/40,320 | 1/12 | 1/6 |
| **Linear A, shared coverage** | **7** | **Bronze Age Semitic over Sumerian** | **+2.793** | **2,722/40,320** | **19/42** | **5/12** |
| Linear A, all eight | 8 | Bronze Age Semitic over Sumerian | +4.288 | 765/40,320 | 59/336 | 16/48 |
| Shared coverage minus three possible loans | 4 | Akkadian over Sumerian | +1.093 | 8,470/40,320 | 1/4 | 1/2 |

Each fraction counts assignments with at least the observed lead, including ties and the original assignment. For the seven-word comparison, **p = 0.0675** for the grid and **p = 0.4524** for meanings. Keeping word lengths fixed within each meaning gives **p = 0.4167**. These are exact conditional comparisons on previously inspected words. They do not measure how often a new inscription would favor Semitic.

### Dictionary coverage

The open Hurrian list supplies one rendering for TOTAL, one for VESSEL, two for WHEAT and none for DEFICIT. The main comparison therefore removes `KI-RO` for **all** languages. It retains `KA-DI`, which `CLEAN_7` drops. The full comparison keeps every word and assigns an empty entry a uniform distribution over legal strings of that length.

| Linear A form | Assigned meaning | Bronze Age Semitic minus Sumerian, nats |
|---|---|---:|
| `KU-RO` | TOTAL | −0.307 |
| `KI-RO` | DEFICIT, full comparison only | +1.495 |
| `A-KA-NU` | VESSEL | +1.275 |
| `SU-PU` | VESSEL | +0.898 |
| `KA-DI` | VESSEL | −0.143 |
| `KU-NI-SU` | WHEAT | +0.939 |
| `PA-TA-QE` | VESSEL | +0.173 |
| `DA-RO-PA` | VESSEL | −0.040 |

Sumerian covers all eight words. The extra 1.495 nats come from the comparison with Sumerian on `KI-RO`. Hurrian’s coverage gap determines whether that word enters the shared set. Under the full comparison the grid tail falls to 0.0190, while the meaning tail remains 0.1756.

### Scoring and calibration

1. **Normalize each candidate before averaging.** For a dictionary rendering `c`, assign each possible spelling `x` of length `n` weight `exp(−6 × d(x,c))` using D’s edit cost. Divide by the sum over all `59ⁿ` legal outputs. Average these probabilities over distinct renderings for the assigned meaning. Sum natural logs across words. The implementation counts equivalent edit-distance rows exactly. Candidate forms remain as rendered by the existing readers, including LSJ projections with `ZI` or `ZU`. Only the 59 agreed values can be outputs.
2. **Select one dictionary per side for the whole set.** The two overlapping Semitic sources are the Bronze Age administrative list and CAMS/GKAB Akkadian. Compare the larger total with the best Greek, Anatolian, Hurrian or Sumerian total. Egyptian’s consonant-only model has its own scale in `--six-family`. Choosing a different language on each word would answer a different question.
3. **Repeat both selections on each draw.** One `COMMON8` mapping applies to every word and every language together. A second comparison reassigns the observed meanings while keeping spelling fixed. The seven words include five vessels, so there are `7! / 5! = 42` distinct assignments. The additional within-length comparison retains twelve. Exactness concerns these assignment sets and assumes the respective exchanges are meaningful under each null.
4. **Check Linear B first.** For each dictionary cap, Greek must beat all five other syllabic lists on the nine control words, with grid and meaning tails each at most 0.05. Both settings pass. Just four Linear B words have complete dictionary coverage. On those, Greek still leads but the smallest attainable meaning tail is 1/12. A non-Greek control on independent evidence is still needed to assess error rates beyond this Greek sample.

### What changes the lead?

- **Dictionary choice.** Fixing the Bronze Age source gives a grid tail of 588/40,320 on the seven words. Letting either Semitic list win on every draw raises that count to 2,722. With Akkadian alone the lead is +1.772 nats and the counts are 10,099/40,320 and 16/42. The two dictionaries cannot count as independent replications.
- **Omissions and balance.** Single-word omissions leave +1.518 to +3.100 nats. Removing every vessel leaves +0.631 on two words. Giving each meaning equal total weight gives +1.064 with tails of 4,222/40,320 and 5/42. Capping every list at 40 leaves the original seven-word lead unchanged with tails of 2,776/40,320 and 20/42. Even uncapped, comparable coverage does not equalize dictionary depth or word frequency.
- **Borrowing.** Removing `A-KA-NU`, `KU-NI-SU` and `KA-DI` together leaves four words, three of them vessels. A separate check lets each rival mix its probability with a single Semitic donor’s on every word. The best rival is Sumerian with the Bronze Age donor. At fixed loan weights of 25% and 50%, the seven-word lead shrinks to +1.723 and +0.984 nats. These illustrative rates give no estimate of historical borrowing.
- **The individual dictionary test.** The hardened Akkadian meaning tail of 0.01190 tests how that dictionary scores under reassignment. It is the figure used in the [suite correction](../multiple-testing.md). The direct comparison measures the difference between competing sources. It is exploratory and stands outside the correction.

### Reproduce the direct comparison

From the repository root, use the project environment with NumPy (Python 3.12 or later). All dictionary inputs ship with Kaphtor. Run the first command without `--json` for a short table.

```sh
uv run --no-sync python models/language-id-kernel/auto_anchors_j.py --direct-margin --json
PYTHONPATH=models/language-id-kernel uv run --no-sync python -m pytest -q models/language-id-kernel/tests/test_margin_j.py
```

[Saved comparisons and omissions](../runs/auto-anchors-j-direct.json) · [Scoring code](../margin_j.py) · [Tests](../tests/test_margin_j.py)

## Individual dictionary tests

The tables below score each dictionary on its own. Their `LL` fields denote log similarity scores. Exponentiating their differences gives ratios of similarity scores, without the normalization needed for Bayes factors.

## 1. Role & Reproduction

- **Script:** `models/language-id-kernel/auto_anchors_j.py`
- **Unit Test:** `models/language-id-kernel/tests/test_auto_anchors_j.py`
- **Run Ledgers:** `runs/auto-anchors-j-hardened-2026-12-17.json` (`B = 10,000`, hardened `KA-PA`-free / ship-free `VESSEL` / unpooled single-language / `COMMON8` null), `runs/auto-anchors-j-ba-sensitivity-2026-12-19.json` (`B = 10,000`, 2nd-millennium Bronze Age Semitic chronological-sensitivity arm `--bronze-age`), `runs/auto-anchors-j-six-family-2026-12-20.json` (exact `40,320` `COMMON8` + exact multiset concept-shuffle six-family audit `--six-family`, running `cap = 40` and uncapped side-by-side by default, or uncapped alone with `--cap 0`), `runs/auto-anchors-j-standalone-2027-01-01.json` (`B = 10,000`, pooled tiers), `runs/auto-anchors-j-standalone-2026-11-25.json` (the same tiers as first run), `runs/auto-anchors-j-standalone-2026-11-23.json`, `runs/auto-anchors-j-2026-11-23.json`
- **Channel Classification:** **Primary anti-curation-bias audit** of [[models/language-id-kernel/kernels/d-anchors|Test D]] *(post-registration audit created `2026-11-23`; only Test D's `anchors_d.py` 8-anchor table was signed in `SIGNATURE.txt` on `2026-11-22`)*
- **Command (hardened unpooled):** `uv run --no-sync python models/language-id-kernel/auto_anchors_j.py --hardened --cap 40 --n-perm 10000 --seed 20261125`
- **Command (2nd-millennium Bronze Age sensitivity):** `uv run --no-sync python models/language-id-kernel/auto_anchors_j.py --hardened --bronze-age --cap 40 --n-perm 10000 --seed 20261125` *(and `--unpooled --bronze-age` for unmerged `LA_DEDUP_9`/`LA_DEDUP_12`)*
- **Command (six-family exact-null audit):** `uv run --no-sync python models/language-id-kernel/auto_anchors_j.py --six-family` *(enumerates all `40,320` `COMMON8` grid permutations and exact multiset concept shuffles side-by-side under `cap = 40` and uncapped)*
- **Command (pooled):** `uv run --no-sync python models/language-id-kernel/auto_anchors_j.py --cap 40 --n-perm 10000 --seed 20261125`

## 2. Method & Statistic

The runner applies fixed English and German gloss patterns and averages `exp(−βd)` over the matching forms. Synonyms enter automatically. The anchors, gloss rules and dictionary choices are specified by the researchers. Each dictionary receives two separate checks.

1. **10,000 consonant-series grid permutations** (`p_perm`)
2. **Concept-label shuffle** holding real sign values fixed and shuffling which concept maps to which word (exact enumeration for `n <= 8`: `720` on Linear B `n = 6`, `5,040` on `FULL_8`, `1,260` on `DEDUP_7`; `10,000`-draw Monte Carlo for `n > 8`, `p_concept`)

## 3. Data Called Upon (Shipped Defaults)

- **Linear A `FULL_8` (`LA_ANCHORS`, legacy post-registration baseline):** `KU-RO`, `KI-RO`, `PO-TO-KU-RO` (`TOTAL`/`DEFICIT`), `A-KA-NU`, `KA-PA` (`BOWL`), `SU-PU`, `KA-DI` (`JAR`), `KU-NI-SU` (`WHEAT`). *(Note: `KA-PA` has zero vessel pictograms and is quarantined from all hardened tiers below.)*
- **Linear A `LA_DEDUP_7` (deduplicated baseline):** drops `PO-TO-KU-RO` so `KU-RO` is never double-counted.
- **Linear A `LA_DEDUP_9` (Tier 1a—purest 100% strict `signs-a5-proposed.json` inventory):** adds `PA-TA-QE` (`HT 31 *402-VS` vessel drawing) and **`DA-RO-PA` (`HT 38 *403-VS` vessel drawing, untranslated blind inclusion absent from the project lexicon)**—zero `PA₃` doublet folding, zero `PA-RA` header inference, zero `MA+RU` monogram.
- **Linear A `LA_DEDUP_12` (Tier 2a—full `HT 31` + `HT 38` literal vessel drawings, sensitivity tier):** adds `HT 31`'s three literal vessel drawings (`QA-PA₃`, `KA-RO-PA₃`, `SU-PA₃-RA`) by folding GORILA doublet `AB 56` (`PA₃ → PA`, kept opaque in `signs-a5-proposed.json` §15 ruling 3 and Tier 1).
- **Linear A `LA_DEDUP_11` & `LA_DEDUP_14` (extended sensitivity tiers):** add Test D's `PA-RA` (`HT 128a` tablet heading above `GRA` entries—header inference rather than direct ligature) and the `MA+RU` (`A558`/`LANA`) wool monogram (distinct from the `HT 117a` syllabic personal name `MA-RU`); `LA_DEDUP_14` additionally folds `PA₃` on the three `HT 31` vessels.
- **Linear A `LA_DROPK_5` (`K`-series-free subset of `LA_DEDUP_11`):** `SU-PU`, `PA-TA-QE`, `DA-RO-PA`, `PA-RA`, `MA+RU`—tests consonant-grid `p_perm` survival without `K`-series signs (`p_concept` is underpowered at `n = 5` / `60` perms).
- **Linear B Calibration (`LB_ANCHORS` `n = 6` & `LB_ANCHORS_EXT9` `n = 9`):** `TO-SO`, `O-PE-RO`, `TI-RI-PO`, `A-PI-PO-RE-WE`, `PA-KA-NA`, `SI-TO`, extended with `DI-PA` (`BOWL`), `WO-NO` (`WINE`), and `E-RA-WO` (`OIL`).
- **Shipped lexica:**
  - `semitic`: `data/contact/akkadian_lexicon.jsonl` (CC0 1.0) + `data/contact/hebrew_lexicon.jsonl` (CC BY 4.0 / PD)
  - `greek`: `data/share-alike/greek/lsj_glosses.jsonl` (`101,410` glossed LSJ entries; CC BY-SA 4.0)
  - `sumerian` *(Bronze Age isolate control)*: `data/share-alike/cuneiform/sumerian_epsd2_lexicon.jsonl` (`3,589` clean vocalized ePSD2 lemmas; CC0 1.0)
  - `ba_sem_admin` *(optional `--bronze-age` chronological-sensitivity arm)*: `data/share-alike/oracc-ba-semitic/ba_semitic_admin_lexicon.jsonl` (`3,984` strictly 2nd-millennium Bronze Age administrative Semitic entries—`3,851` Akkadian and `133` Amarna Canaanite—from open ORACC OB, MB/Amarna, Ugarit Akkadian, and Middle Assyrian `tcma/*`, with `h → ḫ` restored and zero 1st-millennium texts; CC BY-SA 3.0)
  - *(Open Anatolian, Hurrian, and Egyptian abjad banks ship directly in `data/` for `--six-family`—see §6c; optional `KAPHTOR_CONTACT_DIR` may still override the baseline `data/contact/` folder with private Ugaritic/Anatolian/Hurrian/Egyptian JSONLs.)*

## 4. Calibration Gate (Linear B `n = 6` & `n = 9`, `B = 10,000`)

| Run | Greek | Sumerian (ePSD2) | Semitic |
| --- | --- | --- | --- |
| **Standalone `n = 6`** | **`LL = -22.00, ΔLL = +3.87, p_perm = 0.00010, p_concept = 0.01111`** *(only pass)* | `LL = -25.86, p_perm = 0.06119` *(fails grid)* | `LL = -27.97, p_perm = 0.18458, p_concept = 0.72083` |
| **Standalone `EXT9` (`n = 9`)** | **`LL = -34.19, ΔLL = +6.17 (~476:1), p_perm = 0.00010, p_concept = 0.00020`** *(only pass)* | `LL = -40.36, p_perm = 0.14799, p_concept = 0.10419` | `LL = -42.03, p_perm = 0.22708, p_concept = 0.44156` |
| **Pre-Sumerian 5-lang (`n = 6`)** | **`LL = -22.09, ΔLL = +6.59, p_perm = 0.00010, p_concept = 0.01250`** *(only pass)* | — | `LL = -28.68, p_perm = 0.23148, p_concept = 0.69306` |

## 5. Linear A Results (`runs/auto-anchors-j-standalone-2027-01-01.json`, `B = 10,000`)

These pooled tiers moved when `finished|complete|end` left the `DEFICIT` pattern (§6) and the shipped Akkadian and Hebrew lexica changed. Against the first run `ΔLL` is lower by `0.24` on each of the six larger tiers, and `FULL_8` `p_concept` rises from `0.01409` to `0.03353`.

| Tier | `n` | Sign / Inclusion Scope | Winner | `ΔLL` (score ratio) | Semitic `Z_perm / p_perm` | Semitic `Z_concept / p_concept` | Greek `p_concept` | Sumerian `p_concept` |
| --- | ---: | --- | --- | ---: | --- | --- | ---: | ---: |
| **`FULL_8`** | `8` | First baseline (strict LB) | **Semitic** | `+3.894` (`49.1:1`) | `+3.93 / 0.00020` | **`+1.81 / 0.03353`** *(5,040 exact)* | `0.55774` | `0.63651` |
| **`LA_DEDUP_7`** | `7` | Drops `PO-TO-KU-RO` (strict LB) | **Semitic** | `+4.067` (`58.4:1`) | `+4.02 / 0.00020` | **`+1.98 / 0.01508`** *(1,260 exact)* | `0.69841` | `0.57778` |
| **`LA_DEDUP_9`** | `9` | Purest strict LB (`+PA-TA-QE`, blind `DA-RO-PA`) | **Semitic** | **`+3.348` (`28.5:1`)** | **`+3.93 / 0.00010`** | **`+2.06 / 0.01050`** *(10k MC)* | `0.58204` | `0.66343` |
| **`LA_DEDUP_12`** | `12` | `LA_DEDUP_9` + `3` `HT 31` `PA₃→PA` doublet vessels | **Semitic** | **`+3.610` (`37.0:1`)** | **`+3.75 / 0.00030`** | **`+2.34 / 0.00520`** *(10k MC)* | `0.56924` | `0.85551` |
| **`LA_DEDUP_11`** | `11` | `LA_DEDUP_9` + `PA-RA` header + `MA+RU` monogram | **Semitic** | `+3.472` (`32.2:1`) | `+3.80 / 0.00010` | `+1.07 / 0.14559` *(10k MC)* | `0.74773` | `0.61954` |
| **`LA_DEDUP_14`** | `14` | `LA_DEDUP_11` + `3` `HT 31` `PA₃→PA` doublet vessels | **Semitic** | `+3.733` (`41.8:1`) | `+3.58 / 0.00030` | `+1.08 / 0.14259` *(10k MC)* | `0.74593` | `0.83422` |
| **`LA_DROPK_5`** | `5` | `K`-free subset of `LA_DEDUP_11` | **Semitic** | `+0.456` (`1.6:1`) | `+1.75 / 0.04200` *(`p_perm_common8 = 0.193`; Greek `0.02260`)* | `-1.28 / 0.90000` *(fails; 60 exact)* | `0.41667` | `0.66667` |

- **Additional ablations (standalone):** Semitic also wins `NO_LOANS_5` (`ΔLL = +2.201, p_perm = 0.00020`, `p_concept = 0.16667`) and `ARITH_2` (`KU-RO`/`KI-RO`, `ΔLL = +0.979, p_perm = 0.00680`; LSJ Greek falls just short at `0.05019`, and Sumerian passes at `0.02930`).
- **Pre-Sumerian 5-language full set (`runs/auto-anchors-j-2026-11-23.json`):** Semitic is again the **only dual-null pass** (`LL = -27.447`, `ΔLL = +2.34` vs Hurrian, `+5.83` vs Greek; `Z_perm = +4.85, p_perm = 0.00010`; `Z_concept = +2.51, p_concept = 0.00893`; Hurrian `p_concept = 0.103`, Greek `0.548`, Anatolian `0.635`, Egyptian `0.911`).

## 6. Hardened Audit (`2026-12-17`: `runs/auto-anchors-j-hardened-2026-12-17.json`, `B = 10,000`)

The hardened runner differs from the pooled one in four ways:

1. **Removed `finished|complete|end` antonyms from `CONCEPT_PATTERNS["DEFICIT"]`:** The original regex caused `KI-RO` to match Hebrew `/kalal/` *"complete, perfect"* and `/takhlit/` *"end, completeness"*. Removing those terms eliminates the false positives and improves `LA_DEDUP_9` `p_concept` (`0.01310 → 0.01050`).
2. **Quarantined `KA-PA` & merged `BOWL ∪ JAR → VESSEL` (ship-free):** `LA_VESSEL_CLEAN_8` drops `KA-PA` (zero vessel pictograms) and collapses `BOWL`/`JAR` into a single `VESSEL` concept (`HARDENED_CONCEPT_PATTERNS["VESSEL"]`, omitting generic `"vessel"` so nautical ships like Hebrew `/sephinah/` are excluded); `LA_VESSEL_CLEAN_7` additionally drops `KA-DI` (`ZA 15b` divider-separated before `VIN`); `LA_VESSEL_CLEAN_10` adds `HT 31`'s three `PA₃` vessel drawings.
3. **Added frequency-safe `COMMON8` grid null (`p_perm_common8`):** Uniform `12!` swaps over `{D, J, K, M, N, P, Q, R, S, T, W, Z}` inflate `p_perm` for *all* languages (including Greek `0.011` and Sumerian `0.010` on `LA_DEDUP_9`) whenever an anchor list omits sparse series `{J, W, Q, Z}`. Freezing `{J, W, Q, Z}` and permuting only `COMMON8 {D, K, M, N, P, R, S, T}` drops Greek (`0.093–0.169`) and Sumerian (`0.053–0.125`) to null while preserving both Linear B → Greek (`0.00010`) and Linear A → Akkadian (`0.00230–0.00960`).
4. **Scored unpooled single-language arms (`--unpooled` / `--hardened`):** Separating `akkadian` (ORACC CC0) and `hebrew` avoids multi-language pooling; single-language **Akkadian** passes both `p_perm_common8` and `p_concept` across every clean tier (while Biblical Hebrew alone fails `p_concept = 0.695–0.747`, disclosed transparently):

| Hardened Tier (`--hardened`, `cap = 40`, `B = 10,000`) | `n` | Winner | `ΔLL` (score ratio) | Winner `p_perm_common8` | Winner `p_concept` (`Z`) | Greek `p_c8 / p_con` | Sumerian `p_c8 / p_con` | Hebrew `p_c8 / p_con` |
| --- | ---: | --- | ---: | ---: | --- | --- | --- | --- |
| **`LB_VESSEL_EXT9`** *(Linear B gate)* | `9` | **Greek** | `+5.765` (`318.9:1`) | **`0.00010`** | **`0.00020`** (`+4.16`) | — | `0.284 / 0.065` | `0.431 / 0.465` *(Akk `0.344 / 0.251`)* |
| **`LA_VESSEL_CLEAN_8`** *(drop `KA-PA`)* | `8` | **Akkadian** | `+3.386` (`29.6:1`) | **`0.00960`** | **`0.01190`** (`+2.24`, 336 exact) | `0.157 / 0.991` | `0.053 / 0.539` | `0.032 / 0.747` |
| **`LA_VESSEL_CLEAN_7`** *(drop `KA-PA`, `KA-DI`)* | `7` | **Akkadian** | `+3.295` (`27.0:1`) | **`0.00300`** | **`0.01429`** (`+2.33`, 210 exact) | `0.169 / 1.000` | `0.084 / 0.605` | `0.034 / 0.695` |
| **`LA_VESSEL_CLEAN_10`** *(+ `3` `HT 31` `PA₃`)* | `10` | **Akkadian** | `+3.355` (`28.6:1`) | **`0.00230`** | **`0.00380`** (`+2.63`, 10k MC) | `0.093 / 0.988` | `0.125 / 0.723` | `0.020 / 0.735` |

#### Every Single-Word Drop from `LA_VESSEL_CLEAN_8` (`runs/auto-anchors-j-leave-one-out-2027-01-01.json`, `B = 10,000`)

Command: `uv run --no-sync python models/language-id-kernel/auto_anchors_j.py --hardened --leave-one-out --cap 40 --n-perm 10000 --seed 20261125`

| Dropped word | Winner | Runner-up | `ΔLL` | Akkadian `p_c8 / p_concept` | Both nulls |
| --- | --- | --- | ---: | --- | --- |
| `KU-RO` | **Akkadian** | Greek | `+2.797` | `0.02170 / 0.02381` | pass |
| `KI-RO` | **Akkadian** | Hebrew | `+1.130` | `0.01740 / 0.02381` | pass *(Sumerian also passes, `0.02070 / 0.02381`)* |
| `A-KA-NU` | **Akkadian** | Greek | `+2.718` | `0.00790 / 0.01905` | pass |
| `SU-PU` | **Akkadian** | Greek | `+2.223` | `0.02990 / 0.01429` | pass |
| `KA-DI` | **Akkadian** | Greek | `+3.295` | `0.00300 / 0.01429` | pass |
| `KU-NI-SU` | **Akkadian** | Greek | `+2.179` | `0.02100 / 0.07143` | **fails** on concept |
| `PA-TA-QE` | **Akkadian** | Sumerian | `+2.939` | `0.01030 / 0.01905` | pass |
| `DA-RO-PA` | **Akkadian** | Hebrew | `+3.525` | `0.00320 / 0.01905` | pass |

Akkadian leads in all eight and passes both nulls in seven. Without `KU-NI-SU` it fails the concept shuffle, and without `KI-RO` Sumerian passes both nulls beside it.

### 6b. 2nd-Millennium Bronze Age Chronological Sensitivity (`--bronze-age`, `B = 10,000`)

To test whether the Akkadian signal depends on 1st-millennium texts in `cams/gkab`, `--bronze-age` adds `ba_sem_admin` (`data/share-alike/oracc-ba-semitic/ba_semitic_admin_lexicon.jsonl`, `3,984` strictly 2nd-millennium OB/MB/Amarna/Ugarit/Middle Assyrian entries with zero 1st-millennium NA/NB/LB texts and `h → ḫ` restored; 2nd-millennium MB/MA tablets carrying `akk-x-stdbab` dialect tags are retained) alongside the unchanged baseline arms. The four hardened tiers are pinned in `runs/auto-anchors-j-ba-sensitivity-2026-12-19.json`; the two unmerged `LA_DEDUP_*` rows come from `--unpooled --bronze-age --cap 40 --n-perm 10000 --seed 20261125`.

| Tier (`cap = 40`, `B = 10,000`, `seed = 20261125`) | `n` | `ba_sem_admin` `LL` | `ΔLL` vs. Best Non-Sem (ratio) | `ba_sem_admin` `p_c8` / `p_perm` | `ba_sem_admin` `p_concept` | `akkadian` (`cams/gkab`) `LL` (`p_c8` / `p_con`) |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| **`LB_VESSEL_EXT9`** *(Linear B gate; Greek `-34.283`)* | `9` | `-39.693` | `-5.410` (`0.00`) | `0.05259` / `0.00960` | `0.02340` | `-41.547` (`0.34357` / `0.25057`) |
| **`LA_VESSEL_CLEAN_8`** *(hardened, drop `KA-PA`)* | `8` | **`-30.368`** | **`+4.038` (`56.7:1`)** | **`0.00160`** / `0.00010` | `0.13095` *(336 exact)* | `-31.019` (`0.00960` / `0.01190`) |
| **`LA_VESSEL_CLEAN_7`** *(hardened, drop `KA-PA`, `KA-DI`)* | `7` | **`-26.383`** | **`+3.857` (`47.3:1`)** | **`0.00020`** / `0.00010` | `0.10000` *(210 exact)* | `-26.945` (`0.00300` / `0.01429`) |
| **`LA_VESSEL_CLEAN_10`** *(hardened + `3` `HT 31` `PA₃`)* | `10` | **`-38.605`** | **`+4.342` (`76.8:1`)** | **`0.00020`** / `0.00010` | `0.13429` *(10k MC)* | `-39.332` (`0.00230` / `0.00380`) |
| **`LA_DEDUP_9`** *(unmerged `BOWL`/`JAR`, strict LB)* | `9` | **`-32.759`** | **`+4.990` (`146.9:1`)** | **`0.00010`** / `0.00010` | **`0.01950`** *(10k MC)* | `-34.029` (`0.00030` / `0.00610`) |
| **`LA_DEDUP_12`** *(unmerged + `3` `HT 31` `PA₃`)* | `12` | **`-45.189`** | **`+5.121` (`167.4:1`)** | **`0.00010`** / `0.00010` | **`0.04900`** *(10k MC)* | `-46.252` (`0.00020` / `0.00340`) |

Removing all 1st-millennium texts increases Semitic `LL` (`+0.56` to `+1.27` over `cams/gkab`), raises the similarity ratio across every Linear A tier (`47.3–76.8:1` hardened; `146.9–167.4:1` dual-null unmerged), tightens `p_c8` (`0.00020–0.00160`), and recovers exact `d = 0.000` **`agannu`** ("bowl") on `A-KA-NU` alongside 2nd-millennium `saplu`, `šappu`, `kunāšu`, and Hurrian-loaned `ḫuruppu` (`aemw/ugarit`, `aemw/myamarna`, `tcma/assur`). Two honest boundaries keep `cams/gkab` as the primary hardened dual-null arm: (1) on Linear B `LB_VESSEL_EXT9`, `ba_sem_admin` loses decisively to Greek (`-5.410` LL) and fails `p_c8 = 0.05259`, though shared Mediterranean/gloss hits (`yēni`, `ellu`, `diqāru`) produce marginal non-`COMMON8` pressure (`p_perm = 0.00960`, `p_concept = 0.02340`); and (2) on the merged `VESSEL` tiers, `ba_sem_admin`'s `p_concept` relaxes to `0.100–0.134` because genuine Bronze Age vessel homophones (`gullu` ~ `KU-RO`, `kirru` ~ `KI-RO`) sit inside merged `VESSEL` while ORACC glosses `kullatu`/`kiššatu` as `"totality"` (missing the `\btotal\b` regex). As with all zero-curation regex dictionaries, a few peripheral loanwords (`ḫuruppu`, `aḫḫarru`) and incidental English gloss hits (`rebû`, `šāqītu`, `ellu`) enter the raw synsets automatically.

### 6c. Six-Family Exact-Null & Uncapped Calibration Audit (`--six-family`)

To test whether any Bronze Age Aegean or Near Eastern rival family (`Anatolian`, `Egyptian`, `Hurrian`) can rival Semitic under the same zero-curation open-dictionary protocol, `--six-family` (`runs/auto-anchors-j-six-family-2026-12-20.json`) scores all six open-licensed families directly from shipped Kaphtor files with **exhaustive `40,320`-draw `COMMON8` grid enumeration**, **exact meet-in-the-middle multiset concept-label shuffles**, mandatory **concept-coverage** and **literal-match** ledgers, and side-by-side **`cap = 40` vs. uncapped (`cap = None`)** reporting:

- **Additional open shipped banks:**
  - `anatolian`: `data/ane/hittite-open-lexicon/{sturtevant_1936_glossary,tlhdig_lemmas}.jsonl` + `data/ane/anatolian-lexica/{iecor_anatolian,anatolian_emotions}.json` (PD / CC BY 4.0)
  - `hurrian`: `data/share-alike/oracc-hurro-urartian/hurro_urartian_oracc_glossary.jsonl` (`154` unique ORACC `xhu` lemmas, CC BY-SA 3.0)
  - `egyptian_abjad`: `data/share-alike/wiktionary-egyptian/wiktionary_egyptian.jsonl` (`5,459` entries, CC BY-SA 4.0), scored strictly via `tools/core/shoresh_v2/scribal.py` consonant-only forward alignment (`PROV_ABJAD`, exact zero vocalic gain; `separate_scale = true`, excluded from CV-distance `winner`/`ΔLL` comparisons)
- **Uncapped calibration finding:** Under `--cap 40`, three genuine Greek exact matches on `LB_VESSEL_EXT9` (`TO-SO`, `O-PE-RO`, `SI-TO`) were truncated by the specificity cap. Removing the cap restores all three literal matches and sharpens Linear B Greek's exact concept-shuffle null 11.5× (`23/181,440 = 0.000127` → **`2/181,440 = 0.000011`**, `p_c8 = 1/40,320 = 0.000025`) while all five rival families fail the Linear B gate.

| Tier (`--six-family`, uncapped, exact `40,320` `COMMON8` / exact multiset `p_slot`) | `ba_sem_admin` (`p_c8 / p_slot`, `LL`) | `akkadian` (`p_c8 / p_slot`, `LL`) | `greek` (`p_c8 / p_slot`) | `anatolian` (`p_c8 / p_slot`) | `hurrian` (`p_c8 / p_slot`, cov) | `sumerian` (`p_c8 / p_slot`) | `egyptian_abjad` (`p_c8 / p_slot`) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **`LB_VESSEL_EXT9`** *(Linear B gate)* | `0.053001 / 0.025413` (`-39.693`) | `0.342634 / 0.256123` (`-41.547`) | **`0.000025 / 0.000011`** (`-34.250`, `3` lit) | `0.030407 / 0.210913` (`8/8`) | `0.295536 / 0.306217` (`3/8`) | `0.284573 / 0.063470` | `0.258854 / 0.514142` |
| **`LA_VESSEL_CLEAN_7`** (`n = 7`) | **`0.000273` / `0.100000`** (`-26.383`) | **`0.003150 / 0.014286`** (`-26.945`) | `0.047321 / 0.985714` | `0.193006 / 0.666667` (`4/4`) | `0.645784 / 0.742857` (`3/4`) | `0.084425 / 0.604762` | `0.635268 / 0.580952` |
| **`LA_VESSEL_CLEAN_8`** (`n = 8`) | **`0.001538` / `0.130952`** (`-30.368`) | **`0.008557 / 0.011905`** (`-31.019`) | `0.047569 / 0.943452` | `0.326116 / 0.726190` (`4/4`) | `0.441964 / 0.642857` (`3/4`) | `0.051314 / 0.538690` | `0.646354 / 0.633929` |
| **`LA_VESSEL_CLEAN_10`** (`n = 10`) | **`0.000248` / `0.133333`** (`-38.605`) | **`0.002356 / 0.005556`** (`-39.332`) | `0.026811 / 0.977778` | `0.046305 / 0.575000` (`4/4`) | `0.581746 / 0.709722` (`3/4`) | `0.126736 / 0.722222` | `0.271900 / 0.579167` |
| **`LA_DEDUP_9`** (`n = 9`, strict LB) | **`0.000124 / 0.014484`** (`-32.861`, `2` lit) | **`0.000595 / 0.006845`** (`-34.029`) | `0.027927 / 0.712302` | `0.277034 / 0.689286` (`5/5`) | `0.764187 / 0.877381` (`3/5`) | `0.062971 / 0.655456` | `0.421776 / 0.525794` |
| **`LA_DEDUP_12`** (`n = 12`, `+ PA₃`) | **`0.000099 / 0.035847`** (`-45.279`, `2` lit) | **`0.000347 / 0.002465`** (`-46.252`) | `0.014807 / 0.657353` | `0.045982 / 0.497240` (`5/5`) | `0.812698 / 0.936839` (`3/5`) | `0.097545 / 0.847781` | `0.116220 / 0.352327` |

Across all five Linear A tiers, every non-Semitic rival (`Greek`, `Anatolian`, `Egyptian abjad`, `Hurrian`, `Sumerian`) fails semantic discrimination (`p_slot = 0.352–0.986`), while `akkadian` (`cams/gkab`) passes both individual checks on all five tiers (`p_c8 = 0.000347–0.008557`, `p_slot = 0.002465–0.014286`) and `ba_sem_admin` leads in log similarity on all five tiers (`+3.50` to `+4.95` score units over the best non-Semitic family), passing `p_c8` on `5/5` tiers (`0.000099–0.001538`) and both nulls on `LA_DEDUP_9` (`0.000124 / 0.014484`) and `LA_DEDUP_12` (`0.000099 / 0.035847`).

### 6d. Proto-Semitic Retention vs. Central Semitic Subgrouping & Optional Huehnergard (2012) Sensitivity

The project distinguishes family comparisons from subgrouping, following Huehnergard (2005, 2019). The explanation below is a philological hypothesis. J cannot identify a subgroup or decide which historical development caused a score difference.

- **A possible reason for the Akkadian advantage.** Among open vocalized lexica on record, 2nd-millennium Akkadian preserves the shared **Proto-Semitic retentions** (triptotic short case vowels `-u/-i/-a`, mimation, unshifted `/a, i, u/` vocalism) that 1st-millennium Masoretic Hebrew lost. Internal **Central Semitic subgrouping innovations** (`*yaqtulu`, `tG`, `*š > *h`, Barth–Ginsberg) belong to **Layer 2 (philological subgrouping)** and are kept separate from the family comparison.
- **Optional 2nd-millennium Northwest Semitic sensitivity (`KAPHTOR_HUEHNERGARD_GLOSSARY_JSONL`):** Because `ba_sem_admin` (`3,984` open ORACC lemmas) is `96.7%` East Semitic Akkadian, it lacks canonical Northwest Semitic headwords (`kl /kullu/` *"all, entire"*, `kd /kaddu/` *"pitcher"*). Setting the opt-in local override `KAPHTOR_HUEHNERGARD_GLOSSARY_JSONL` to a private copy of Huehnergard (2012) (*An Introduction to Ugaritic*, copyrighted and never shipped in `kaphtor`) appends an explicitly flagged external sensitivity arm (`ba_sem_plus_hueh`, excluded from shipped `winner`/`ΔLL` rankings). Under the exact same frozen regexes (`cap = 40` and uncapped), adding those `336` vocalized Ugaritic entries simultaneously weakens Semitic on Linear B (`LB_VESSEL_EXT9`: `p_c8` `0.0530 → 0.0754`, `p_slot` `0.0254 → 0.0354`) and flips `ba_sem_admin` to **`5/5` dual-null pass** across every Linear A tier (`LA_CLEAN_7`: `p_c8 = 0.000124`, `p_slot = 0.028571`; `LA_CLEAN_8`: `0.000198 / 0.020833`; `LA_CLEAN_10`: `0.000099 / 0.033333`; `LA_DEDUP_9`: `0.000099 / 0.002282`; `LA_DEDUP_12`: `0.000099 / 0.007480`).

## 7. What the evidence supports

The earlier runs show a Semitic preference under automated extraction of candidate words. The normalized comparison also favors the Bronze Age administrative list, with Sumerian the closest rival. This sample cannot distinguish the proposed meanings reliably from other assignments or establish the language of the inscriptions. Seven of the original eight words recur in D. A separate body of evidence would require independently grounded meanings on new material.

The earlier analyses have five further limitations. (1) On the merged `VESSEL` tiers, `ba_sem_admin`'s `p_slot` relaxes to `0.100–0.133` due to Bronze Age vessel homophones (`gullu`, `kirru`) and ORACC `"totality"` glossing; (2) Biblical Hebrew alone fails `p_concept` (`0.695–0.747`); (3) open ORACC Hurrian covers only `3/4` hardened and `3/5` dedup concepts, limiting exclusionary strength for Hurrian; (4) `LA_DEDUP_11/14` (`+PA-RA`, `MA+RU`) and `K`-free `LA_DROPK_5` remain underpowered on `p_concept`; and (5) running `--ligatures` on single-syllable adjuncts saturates open dictionaries (Linear B fails its Greek gate at `p = 0.348`), keeping multi-syllable anchors primary.
