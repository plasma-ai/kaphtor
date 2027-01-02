---
name: models/language-id-kernel/kernels/r-ebla-spellings
title: "Test R · Three-sign spelling overlap with Ebla"
desc: "Three-sign Linear A spellings compared with the Ebla texts and 13 other collections, against an exact count of the spellings that keep the same neighboring signs."
tags: [linear-a, kernel-r, ebla, syllabaries, statistics]
status: exploratory
confirmatory_trials: 0
created: 2027-01-02T16:00:00Z
updated: 2027-01-02T16:05:04Z
---

# Test R · Three-sign spelling overlap with Ebla

[[models/language-id-kernel/kernels/_index|..]]

***

[Calculation](../spelling_r.py) · [Table inputs](../runs/r-spelling-blocks.json) · [Exact distributions](../runs/r-spelling-results.json) · [Tests](../tests/test_spelling_r.py)

## Finding

**Exploratory.** Of **225** three-sign Linear A spellings, **17** align with the expanded Ebla collection with all vowels fixed. A model preserving every first–middle and middle–last sign-pair count expects **9.23**. The central 95% of its distribution runs from **5 to 14**. The upper tail is **.000608**, with Holm **.0183** for the 30 collection comparisons and **.0389** across Test R’s 70 comparisons. The reference interval describes rearranged spellings, without estimating uncertainty in readings or selection.

The lead over Linear B is inconclusive (paired `p = .307`). Requiring whole project tokens after both reading filters gives 13 matches against 7.41 expected (Holm `p = .0633` across the 12 reading comparisons).

Seven of the 17 align after removing index and accent notation alone. Ten require a consonant-series correspondence. These numbers count written types. Different objects, source variants, and parallel editions cannot add votes to a spelling. Distinct spellings can share a root. The search assesses neither the meanings of the Linear A words nor the probability that their language was Semitic.

## Reproduction

Run from `models/language-id-kernel` with standard Python 3.10+.

```sh
python3 -I -B spelling_r.py --check
python3 -I -B -m unittest discover -s tests -p 'test_spelling_r.py' -v
```

The program reads the derived block tables and optionally the stored result for verification. `--json` prints full results. To compare the CDLI vocabulary fingerprint against the local catalogue export, append `--cdli ../../data/ane/cdli-ebla-oakk/ebla_atf.jsonl` to the first command in a populated Kaphtor checkout. This option verifies the vocabulary separately. Reconstructing its cell assignments requires access to the original readings.

## Why three signs?

With two signs, fixing both neighboring signs would fix the complete spelling. A third sign allows a constrained comparison. For instance, if DA-RI-DA and KA-RI-NA occupied two cells, the alternative DA-RI-NA and KA-RI-DA would preserve the four adjacent pairs. This is a schematic example. Actual rearrangements use the complete observed margins.

For each middle sign Y, put the initial signs X in rows and endings Z in columns. Every observed X-Y-Z fills one cell. Separate bare final vowels and hold those spellings fixed. For other endings, condition on both observed margins. All binary tables satisfying them receive equal probability. This is an explicit exchangeability assumption. Real writing can also constrain nonadjacent signs, repeated syllables, root structures and document-specific usage.

For each possible cell let its score be 1 for collection membership and 0 otherwise. Within a block the enumerator selects each allowed subset of columns for the next row, subtracts those column counts and caches the resulting score histogram. This visits every feasible binary table exactly once. Convolution combines the independent block counts. Fixed cells enter every draw. Only 112 of the 225 types belong to blocks where the fixed Ebla **total** can vary. The remaining blocks still contribute to the observed and expected counts.

For a histogram with count H(s) at score s, the one-sided p-value is the sum of H(s) for s at least the observed score divided by the sum over all scores. The expectation is the corresponding weighted mean. Ties count in full. All counts are integers and all tail comparisons use rational arithmetic. No simulation seed or large-sample approximation enters these results.

[Kessler (2007), pp. 6–14](https://aclanthology.org/W07-1302/) evaluates permutation comparisons with independently aligned meanings. R has no comparable alignment. Its narrower question concerns the arrangement of written signs. [Holm's step-down correction](https://stat.ethz.ch/R-manual/R-devel/RHOME/library/stats/html/p.adjust.html) adjusts the reported families for multiple comparisons, including dependent comparisons.

## What counts as a spelling?

The pilot takes whole words from SigLA with both word flags clear. It requires readable, certain syllabograms with certain roles and no erased or hidden member signs. The expanded frame adds complete project transcription tokens. Cross-face joins at KN Za 10 and IO Za 16 are resolved before selection. The test keeps exactly three V or CV signs with the project's ordinary syllabic values. An isolated occurrence can qualify. Proposed meanings, name labels, confidence grades, dictionary comparisons and phonetic costs do not select the test words.

The source search uses written syllables with full vowels. It removes sign indices, length and accent marks. Its consonant series include P (p b f), T (t ṭ ṯ θ), D (d ḏ ḍ), K (k g ḫ x ġ γ ʁ), Q (q kʷ), S (s š ś ṣ), Z (z ẓ), R (r l), M, N, W and J (y j). A one-sign ia, ie, io or iu enters the J series. The parser accepts at most two characters after removing indices and marks, so multi-character onsets such as kʷ cannot qualify here. No unexpressed consonant is supplied. The bare-vowel rule requires a one-character slot. No edit distance or semantic rescue can turn a failed comparison into a hit.

The second rule collapses only a final CV vowel on both sides, retaining the consonant. Thus a final DA or DE can share a group. A final bare vowel stays distinct. Grouping precedes the calculation of margins. This produces 220 types and 33 hits against 25.39 expected (Holm .3034 in the screen). The larger hit count follows a more permissive rule.

## Witness register

The first five rows add to the earlier EbDA-only set of 12. Each lists one or more source locators. “Same” allows removal of numeric sign indices and accents. “Series” also requires the consonant mapping. The Linear A column identifies witnesses for the fixed spelling only.

| Linear A type | Cretan witness | Comparison | Rule | Locator |
|---|---|---|---|---|
| DA-RI-DA | HT 10a, 85a, 93a, 122a | da₅-rí-da | Same | GlOS 1 p. 153, Pagan 1507 |
| KI-KI-NA | HT 88 | Gi-gi-na | Series | ProsE *nar* p. 2, Pagan 2034 |
| I-DA-A | KO Za 1 | i-da-a | Same | GlOS 2 pp. 27, 371 |
| I-DA-DA | CR Zg 4 | i-da-da | Same | GlOS 2 p. 371 |
| PA-DA-RU | TY 2, disputed | ba-da-ru₁₂ or ba-da-lu | Series | GlOS 2 p. 142, 1 p. 130 |
| A-DA-RA | KN Zf 31 | a-da-ra | Same | ARET 15 0043 v.2,15 |
| A-KA-RU | HT 2, 86a, 86b | a-ga-lu | Series | ARET 15 0036 v.9,14' |
| A-RI-SU | HT 118 | a-ri₂-šu | Series | ARET 04 0001 v.3,11 |
| A-TI-KA | ZA Wc 2 | a-ti-ga | Series | ARET 20 0014 v.7,9 |
| A-TI-RU | ZA 4a | a-ti-lu | Series | ARET 04 0001 v.2,10 |
| KA-NU-TI | HT 97a | ga-nu-ti | Series | ARET 20 0015 r.3,11 |
| KU-PA-ZU | KH 5 | gu₂-ba-zu₂ | Series | ARET 15 0048 r.11,11 |
| KU-RU-MA | HT 115b | gu₂-lu-ma | Series | ARET 16 0019 v.2,11 |
| KU-ZU-NA | HT 64 | gu₂-zu-na | Series | ARET 08 0542 v.8,17' |
| MA-SI-DU | HT 43 | ma₂-si-du | Same | ARET 03 0971 r?.2',3' |
| SA-MA-TI | HT 39 | sa-ma-ti | Same | ARET 02 0034 v.3,1 |
| U-NA-NA | MA 2c | u₉-na-na | Same | ARET 04 0006 v.3,14 |

**DA-RI-DA.** [Pagan's name database, no. 1507](https://laa.cyb-mes.net/ebla_pns/1998/db_names.html) gives da5(*DAB6)-ri2-da. EbDA transcribes the first sign as dab₆ in ARET 08 0527 r.7,15 and 0542 v.2,27. The alternate value accounts for the extra match. The four Cretan witnesses provide repeated evidence of the written form. The Ebla gloss does not identify the Cretan referent.

**KI-KI-NA.** The [Florence ProsE list, p. 2](https://www.sagas.unifi.it/upload/sub/eblaweb/list_of_pn/nar.pdf#page=2) groups Gi-gi-na with people from Mari. [Pagan 2034](https://laa.cyb-mes.net/ebla_pns/1998/db_names.html) has gi-gi na. Archive location, personal origin and language need separate treatment.

**I-DA-A and I-DA-DA.** The two spellings share a source entry in Sanmartín's *A Glossary of Old Syrian* (GlOS 2 p. 371). Their source context concerns a hand. No shared Cretan meaning has been established. The check dropping all middle-DA types removes both together.

**PA-DA-RU.** At [TY 2, lines 2–3](https://linear-a.ai/texts/TY2/), SigLA positions 17–19 give the three-sign sequence. The project transcription reads PA-DA followed by *309-RU-JU-KI. Compare GORILA I pp. 324–325. Excluding this single reading leaves 16 matches. Requiring a whole project token everywhere after filtering removes additional words as well.

## Comparison sets

`EbDA` here denotes the expanded collection. EbDA spellings require a recorded occurrence. The additional sources are Sanmartín, *A Glossary of Old Syrian*, volumes 1 (2019) and 2 (2024), sections explicitly marked EB, [Pagan, ARES III](https://laa.cyb-mes.net/ebla_pns.html) and the [Florence ProsE collections](https://www.ereditaculturali.sagas.unifi.it/vp-70-prose-the-prosopography-of-ebla.html). Pagan's parenthetical sign labels are removed while keeping the printed reading. Morpheme bars are removed and spaces delimit syllables. Editorial notes and uncertain spellings are excluded. ProsE forms with private glyphs are excluded. These collections can index the same tablets. The combined index has 1,170 distinct three-sign projections.

| Label | Three-sign types | Source scope |
|---|---:|---|
| AkkLex, AkkNames | 717, 81 | ORACC Levant, undamaged Akkadian lexical items and named entities |
| AlalakhNames, NuziNames, HPN | 33, 438, 1 | Alalakh VII, Nuzi and Hittite name spellings |
| CAD_OCR | 7,503 | Chicago Assyrian Dictionary OCR, sensitive to recognition errors |
| CDLI_Akk | 1,125 | CDLI Mari and Old Akkadian exports, Akkadian-tagged documents |
| LinearB | 990 | Clean DAMOS- or PTT3-verified syllabic occurrences |
| TLH_Akk, TLH_Hat, TLH_Hit, TLH_Hur, TLH_Luw | 658, 115, 706, 443, 59 | TLHdig Beta 04 by line language, with 23 XML parse failures among the source files |
| all | union | One vote per target with any of the 14 collections |

These collections vary in date, size, genre, writing conventions and mixture of languages. They are imperfect comparators. Zero attainable matches in a sparse collection provide no discrimination.

## Sensitivity to reading choices

The pilot has 163 three-sign types. The project transcription adds 62. The boundary filter drops additions when every project witness has a same-object, same-spelling SigLA counterpart and all counterparts have a boundary flag. AB79 is aligned to ZU for this audit. A missing counterpart remains unresolved. The ZU filter drops additions using ZU. The whole-token row also requires an explicit project token.

| Fixed vowels | Types | Hits | Expected | Raw p | Holm within 12 | Holm across 70 |
|---|---:|---:|---:|---:|---:|---:|
| Full | 225 | 17 | 9.23 | .000608 | .0073 | .0389 |
| Boundary filter | 209 | 15 | 8.85 | .00513 | .0462 | .2513 |
| Exclude added ZU | 217 | 15 | 7.85 | .00112 | .0123 | .0673 |
| Both filters | 202 | 14 | 7.80 | .00386 | .0386 | .1969 |
| Both and whole project token | 188 | 13 | 7.41 | .00791 | .0633 | .3718 |
| Pilot | 163 | 11 | 6.67 | .02130 | .0879 | .7670 |

Four further checks probe how specific decisions affect the estimate. Recompute all margins after each exclusion.

| Fixed vowels | Types | Hits | Expected | Raw p | Holm within 4 | Holm across 70 |
|---|---:|---:|---:|---:|---:|---:|
| Omit disputed TY 2 spelling only | 224 | 16 | 8.65 | .00097 | .0039 | .0590 |
| Omit every middle DA | 206 | 13 | 6.65 | .00225 | .0068 | .1238 |
| No consonant substitutions | 225 | 7 | 3.51 | .01848 | .0370 | .7021 |
| CDLI Ebla export alone | 225 | 7 | 4.11 | .07579 | .0758 | 1.000 |

The last row uses 1,359 documents with Ebla provenance and `qeb` language code. Conservative ATF parsing yields 559 distinct three-sign projections. Six matches recur in the expanded set. The seventh is KU-RA-MU on HT 117a versus hu-la-mu in [CDLI P241355](https://cdli.earth/artifacts/P241355), ARET 02, 05. This needs ḫ/K and l/R. It receives no credit in the main score. The editions overlap, so the CDLI result measures sensitivity to coverage.

## Direct comparisons and multiplicity

For each rival, score every cell as Ebla membership minus rival membership. Shared matches cancel. The same table supplies both counts, preserving their covariance. The observed difference is compared with its own null distribution. A positive excess is the difference beyond the expected gap.

| Fixed-vowel difference | Observed | Expected | Excess | Raw p | Holm within 26 | Holm across 70 |
|---|---:|---:|---:|---:|---:|---:|
| Ebla minus Linear B | +7 | +5.15 | +1.85 | .3071 | .6142 | 1.000 |
| Ebla minus TLH Hurrian | +15 | +7.57 | +7.43 | .00258 | .0413 | .1393 |

These are paired collection contrasts under the same randomization model. They do not test equal quality of two languages as decipherments. An overall lead over every competitor is unsupported.

These comparisons are separate from the [A–M adjustment](../multiple-testing.md). Four Holm families contain 30 screen results (14 collections plus their union, two rules), 12 Ebla reading results (six samples, two rules), 26 paired differences (13 rivals, two rules) and four additional checks. The joint family has 70 entries because the two full-sample Ebla scores occur in both the screen and the reading family. Remove only those two repeated specifications. Similar outcomes from distinct comparisons remain. Family adjustments describe the named questions. The joint adjustment includes every specification in Test R. It cannot account for every decision in the earlier exploratory work.

## File format and limits of reproduction

The input lists bit positions from least significant to most significant. In each block, `cells[i][j]` is the bit mask of comparison collections for a possible initial and final sign. `edges` stores observed triples `[i, j, sample_mask]`. The axis numbers are local to that block. A true `fixed` field holds the bare-vowel block stationary under either spelling rule. Each sample recomputes its margins using only its observed edges. Only the 14 screen collections enter the union. The result includes frequency histograms and exact counts as decimal strings, protecting large integers when viewed in JavaScript.

The included tables reproduce the statistical calculation from the encoded evidence. The underlying dictionaries, transcription exports and private collation notes are outside the calculation. Rechecking the philology requires consulting those sources. The next independent evidence would be a previously unscored prediction of a word's role and inflection, with names and formula families held together and an explicit borrowing model.
