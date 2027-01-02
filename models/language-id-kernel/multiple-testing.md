---
name: models/language-id-kernel/multiple-testing
title: "Multiple Testing & Shared Data"
desc: "The p-values of the suite corrected together, and a table of the words, dictionaries and texts that the tests share."
tags: [linear-a, statistics, multiple-testing, limitations]
created: 2027-01-01T18:45:00Z
updated: 2027-01-02T16:05:04Z
---

# Multiple Testing & Shared Data

[[models/language-id-kernel/_index|..]]

***

Two questions stand behind a suite of thirteen tests: how many would pass by chance, and how many of them are separate evidence. This page answers the first with corrected p-values and the second with a table of what the tests share.

- **Script:** `models/language-id-kernel/multiple_testing.py` (unit test: `tests/test_multiple_testing.py`)
- **Command:** `uv run --no-sync python models/language-id-kernel/multiple_testing.py`

[Exploratory Test R](kernels/r-ebla-spellings.md) reuses Linear A spellings and compares archival collections. Its Holm adjustment covers its own 70 comparisons. It contributes no independent language-identification result to the A–M calculation below.

## 1. Across the Tests (`m = 11`)

One p-value stands for each test that scores rival languages and has a null, for Semitic on Linear A. A test which must clear several nulls enters with the largest of them. Test G scores no rival and its rules were written from its own pairs, and Test L reruns Tests D, I and J, so neither is counted.

`q_BH` is the Benjamini-Hochberg value, for tests that are independent or rise and fall together. `q_BY` is the Benjamini-Yekutieli value, which holds under any dependence and is the stricter.

| Test | p | Null | `q_BH` | `q_BY` | At 5% |
| --- | ---: | --- | ---: | ---: | --- |
| **D** Pre-linguistic anchors | `0.00010` | consonant grid | `0.0006` | `0.0017` | passes both |
| **F** Ligature acrophony | `0.00010` | consonant grid | `0.0006` | `0.0017` | passes both |
| **K** Accounting pair | `0.00720` | consonant grid, `KU-RO` and `KI-RO` | `0.0264` | `0.0797` | passes BH only |
| **J** Dictionary audit | `0.01190` | grid and concept, `CLEAN_8` | `0.0327` | `0.0988` | passes BH only |
| M Cross-domain transfer | `0.04286` | all four, `CLEAN_7` to `ULTRA_29` | `0.0943` | `0.2848` | fails |
| A Word shape | `0.09950` | consonant grid | `0.1824` | `0.5509` | fails |
| E Verbal frames | `0.20800` | consonant grid | `0.3269` | `0.9871` | fails |
| B Kober trios | `0.26970` | consonant grid, all legal reassignments | `0.3708` | `1.0000` | fails |
| C Libation formula | `0.67832` | maximum over families, `IO Za 2` | `0.8291` | `1.0000` | fails |
| H Onomastics | `0.90000` | `COMMON8` grid, names only | `0.9210` | `1.0000` | fails |
| I Bound affixes | `0.92100` | family-wise margin, `c12_v3` | `0.9210` | `1.0000` | fails |

[Test I](kernels/i-morphology.md) enters with its language-family margin to three decimals (replay .92108). Its five locality comparisons have a separate Holm adjustment. The smallest adjusted p is .065 for site sharing. The prediction scores reuse the same spellings and supply no additional suite p-value.

Tests A, B, C, E, H and I fail before any correction. The correction changes the standing of Test M, which passes its four nulls uncorrected and fails here, and it leaves K and J dependent on which procedure is used.

### Why M misses the threshold

The largest of M’s four p-values comes from refitting the training labels. Nine of 210 distinct assignments equal or exceed the original gain. M ranks fifth among eleven, giving BH = 0.0943. Even a perfect training rank would leave the original domain tail of 0.02536, which by itself gives BH = 0.0558 with the other entries fixed.

With four VESSEL labels and three singletons there are only 7!/4! = 210 assignments. Even if the other three tails were smaller, the best possible training p of 1/210 would give BH = 0.0175, BY = 0.0527 and Bonferroni = 0.0524 with this family. Repeating draws cannot improve that resolution. New, independently justified distinctions among anchors could change it. Resolution alone guarantees no effect.

The retrospective [predictive comparison in M](kernels/m-transfer.md) estimates a different quantity. Substituting its largest p of 34/210 in the same position gives BH = 0.2968 and BY = 0.8964. The table above uses the first calculation. Neither calculation adjusts for redesign after inspection.

The [arithmetic and direct comparisons of Test K](kernels/k-fractions.md) are outside this correction. Its `0.00720` tests the assigned accounting pair against shuffled consonants. The exact association between a marker and a sum tests an arithmetic role. The normalized language comparison failed its Linear B control.

## 2. Within Test J

The table uses the individual Akkadian score on `CLEAN_8` (`p = 0.01190`). [J’s retrospective comparison](kernels/j-auto-anchors.md) tests a different quantity, the normalized lead over the strongest rival on seven words with shared coverage. Its grid and meaning tails are 2,722/40,320 and 19/42. These results are outside the correction.

Test J scores several word lists against several languages. Each score enters with the larger of its `COMMON8` grid and concept p-values.

| Family of scores | `m` | Best Akkadian rows | `q_BH` | `q_BY` |
| --- | ---: | --- | --- | --- |
| Hardened, three tiers by four languages | `12` | `CLEAN_10` `0.00380`, `CLEAN_8` `0.01190`, `CLEAN_7` `0.01429` | `0.0456`, `0.0572`, `0.0572` | `0.1415`, `0.1774`, `0.1774` |
| Six families, uncapped, five tiers by seven arms | `35` | `DEDUP_12` `0.00247`, `CLEAN_10` `0.00556`, `DEDUP_9` `0.00685` | `0.0799` for each | `0.3312` for each |

Within the hardened run one tier of three stays below 5% under BH, and none does under BY. Across the thirty-five scores of the six-family run none does under either. The tiers are nested lists of the same words, so these counts are severe, but the claim that Akkadian passes both nulls on every tier holds for uncorrected p-values only.

## 3. What the Tests Share

| Tests | Shared | What follows |
| --- | --- | --- |
| **D** and **J** | Seven of the eight words: `KU-RO`, `KI-RO`, `A-KA-NU`, `SU-PU`, `PA-TA-QE`, `KA-DI`, `KU-NI-SU`. The edit costs are shared. J’s direct comparison uses D’s length normalization. Earlier J comparisons use unnormalized similarities. | J checks D's word lists. It is no second sample of Linear A. |
| **D**, **J** and **K** | `KU-RO` and `KI-RO`. K takes its dictionaries, concept patterns and original similarity scorer from J. | Stage K2 reuses these words. The predictions of amounts use quantities with the sign readings hidden. |
| **F** and **M** | The commodity ligatures. | M's target words are F″'s. |
| **J** and **M** | J's fitted consonant grid is M's starting point. | M is conditional on J and F″. |
| **A** and **B** | The same 505 word types and the same training corpora. | Their Z-scores are correlated. |
| **A**, **B**, **C** and **I** | Training corpora: Hebrew, Akkadian, Ugaritic, Hittite, Luwian, Hurrian, Greek. | A fault in one corpus reaches all four. |
| **L** | Reruns D, I and J on altered inputs. | L measures steadiness and adds no evidence. |

The lexica overlap as well. `data/contact/akkadian_lexicon.jsonl`, which Tests J, K and M read, has the same 6,233 ORACC entries as `data/ane/akkadian_literary.jsonl`: one source in two files.

Counted by their words, the anchor tests (D, J and K) are one body of evidence looked at in three ways, and the ligatures (F, with M resting on it) are a second.

## 4. The Joint `A + B + D` Score Is Descriptive

`kaphtor_kernel.py run` gives a Stouffer score of `+5.429` for A, B and D, or `+1.373` without D. These sums are descriptive. A and B share evidence, and standardizing a permutation score does not guarantee a normal distribution.

## 5. When Each Test Was Made

Tests A, B, C and D were specified and signed before they were first run on Linear A ([kernel-specs.md](kernel-specs.md), `SIGNATURE.txt`). Two of them have changed since: Test C was rebuilt with larger vocabularies, and Test D's word lists gained `kados` and `aganni` on the rival side, which lowered its margin, and its score was normalized into a likelihood, which raised it. Tests E to M were built after that first run, and several were changed after their first results. Their p-values are exploratory in that sense, and no correction on this page accounts for choices made along the way.
