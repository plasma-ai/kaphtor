---
name: models/language-id-kernel/kernels/e-verbal-frames
title: "Test E: Verb Endings and Grammatical Context"
desc: "Word edges of the longer votive words compared with five languages, and controls on known languages that hide a verb's last sign and measure how much a preceding pronoun helps to predict it."
tags: [linear-a, kernel-e, morphology, votive, controls]
created: 2026-11-23T19:35:00Z
updated: 2027-01-02T00:28:51Z
---

# Test E: Verb Endings and Grammatical Context

[[models/language-id-kernel/kernels/_index|..]]

**Can the preceding word help predict how a verb ends?** Test E hides the final sign of a verb on a root absent from training. The model sees the rest of the spelling. A second prediction also uses the person and number of an immediately preceding pronoun. The difference measures the information the pronoun adds.

The contextual comparison has been run on **known languages only**. The 46 Linear A votive words have no independently established verb and subject labels for this purpose. Their existing word-edge result remains exploratory. [See the original comparison](#linear-a-word-edges).

## Why a second comparison

The word-edge model scores the first two signs separately from the last two. Exchanging endings among words of the same length leaves its total unchanged, so it cannot show whether a particular beginning predicts a particular ending.

The second comparison uses finite verbs, holds out documents and roots, and compares three kinds of information on the same words.

- **Spelling alone.** Predict the last sign from length, nearby signs and the visible remainder. Also fit a simpler model using only length and the nearest two visible signs.
- **The verb’s own analysis.** Supply the person and number from the source annotation. These features may be read from the ending itself. This comparison checks what information survives rendering.
- **A preceding pronoun.** Supply person and number from the previous word, leaving the verb’s annotation hidden at prediction time. Keep disagreements and compare the real cues with reassignments within each fold and length.

## Results on known languages

Values are gains over the full spelling model in **bits per ending**. We average within roots and then give each root equal weight. Positive values favor adding the cue. Plene uses echo vowels. Omission applies the alternative spelling rules to overlapping material.

| Development sample | Verbs | Roots | Pronoun agrees with verb | Direct cue | Reliability-weighted cue |
|---|---:|---:|---:|---:|---:|
| Hebrew, plene | 81 | 62 | 78/81 | +0.401 | +0.446 |
| Arabic, plene | 30 | 23 | 21/30 | −0.191 | +0.319 |
| Hebrew, omission | 40 | 35 | 37/40 | +0.465 | +0.574 |
| Arabic, omission | 29 | 22 | 21/29 | −0.088 | +0.422 |

**The direct comparison failed.** In both Arabic samples, using every preceding pronoun as the subject did worse than spelling alone. In Hebrew under plene, the Arabic adjustment for grammatical role also beat the Hebrew adjustment by 0.068 bits when applied to the same Hebrew spelling model. Supplying the verb’s own labels improved prediction in all three languages, including Latin. A general effect of inflection cannot identify a language family.

### Why the pronoun matters

All nine disagreements in the Arabic plene sample involved pronouns attached to prepositions. At Qurʾān 25:60:3 the pronominal complement means ‘them’. The next verb, at 25:60:4, is second-person plural. The adjacent word does not identify the subject. Only ten Arabic cases remain if the preceding word must be a standalone pronoun. In Hebrew that restriction loses to the simpler local spelling baseline under both conventions.

The **exploratory follow-up** keeps every case. Within each training fold, group cues by their form, such as standalone or prepositional. For each group, compute the fraction of pronoun–verb agreements on each training root. For *g* roots, the weight is the sum of these fractions plus one, divided by *g* plus two. This shrinks an uncertain estimate toward one half. Mix the two probabilities before taking the logarithm.

```text
P(ending) = weight × P(ending | spelling, cue) + (1 − weight) × P(ending | spelling)
```

The weighting rule was introduced after examining the errors. To check it again, split the original training material into two document blocks crossed with three root folds. Withhold the case’s document block and root fold, refit, and score all its pronoun cases.

| Internal check | Verbs | Roots | Direct cue vs spelling | Weighted cue vs spelling | Weighted cue vs original E¹ |
|---|---:|---:|---:|---:|---:|
| Hebrew, plene | 161 | 98 | +0.149 | +0.203 | +0.625 |
| Arabic, plene | 145 | 95 | −0.141 | +0.110 | +0.327 |
| Hebrew, omission | 76 | 62 | +0.138 | +0.246 | +0.262 |
| Arabic, omission | 124 | 83 | −0.256 | +0.092 | +0.335 |

¹ The original edge model was refitted on the same examples and normalized over all 59 possible last signs. Its Linear A score is in bits per word.

### How much comes from the pronoun?

In the plene development sample, the weighted model improved on spelling for **44 of 62 Hebrew roots** and **13 of 23 Arabic roots**. The mean gain stayed positive after dropping any one root or document from the saved predictions. Against a forecast that averages possible pronouns within the same fold, length and cue category, the gain was +0.645 bits in Hebrew and just +0.053 in Arabic.

**The last sign can belong to an attached segment.** Restricting the comparison to verbs without trailing segments leaves only four Arabic development examples from three roots under either convention. In the internal check, that restriction reverses the Arabic gain to −0.11 bits for plene (23 verbs) and −0.03 for omission (15 verbs). Hebrew retains a positive gain under both conventions. The evidence for predicting the verb’s own ending is stronger in Hebrew.

Across all six development samples, adding the rest of the spelling to the local model alone yielded no average gain. Both sets of control comparisons use existing material. The [aggregate results](../runs/verbal-context-e.json) retain the direct failures separately from the follow-up. Neither comparison provides a new Linear A p-value.

## Sources and controls

- **Hebrew.** Open Scriptures Hebrew Bible word and lemma-to-root indexes. The reader requires a [finite conjugation code](https://hb.openscriptures.org/parsing/HebrewMorphologyCodes.html), explicit person and singular or plural number. It excludes participles and infinitives. The chapter is the document.
- **Arabic.** The [Quranic Arabic Corpus](https://corpus.quran.com/documentation/morphologicalfeatures.jsp) supplies segmented verbs, pronouns, roots and locations. The sura is the document. Both Semitic readers drop preposed segments and retain following ones, which can include object pronouns. The aggregate records separate cases without trailing segments.
- **Latin.** LiLa LatInfLexi forms with positive frequency and cells marked finite supply a comparison of annotated inflection. A lexeme serves as both group and document. This paradigm source has no running pronoun contexts.

The same renderer and secure sign inventory apply throughout. The comparison requires at least four signs. The development split holds out one set of documents and rotates through three root folds. A separate group of documents (roughly one quarter) stays outside both checks. Each fold matches training counts across languages. It excludes shared roots or Latin lexemes, lemmas, documents and identical visible sign strings. The models use regularized multinomial regression to assign probabilities to the 59 signs. The comparison across languages centers each language’s grammatical adjustment over the six possible person–number combinations, then applies it to the same spelling forecast.

To apply this to Linear A, a reader would need to mark a recurring grammatical relation from layout or adjacent text while the final sign is hidden. The comparison would have to include ambiguous cases, check that the ending is visible, and test formula copying and borrowing alongside historical language rivals. The known-language controls alone cannot supply these labels.

## Linear A word edges

The original comparison uses 46 distinct, undamaged words of at least four signs from non-administrative supports (`Za`, `Zb`, `Zc`, `Zf`, `Zg`). It draws 1,986 types per arm. The Hebrew arm accepts every `HV`-initial analysis, including nonfinite forms. Its rivals are long words from Diodorus, Hittite and Hurrian texts, and Latin paradigms. The five development samples each ranked their own arm first. The runner stops before reading Linear A if a calibration sample is empty or its arm fails to win outright.

| Arm | Bits per word, lower is better |
|---|---:|
| Hebrew verb forms (`semitic_verbs`) | 25.059 |
| Hurrian | 26.115 |
| Anatolian | 26.536 |
| Greek | 29.117 |
| Latin | 29.657 |

The Hebrew lead over Hurrian is +1.0561 bits per word. Each permutation reassigns the consonant series and recomputes the lead over the best rival. The mean scrambled-grid margin is +0.1620. With 500 permutations, Z = +0.85 and **p = 0.20758**. The [suite correction](../multiple-testing.md) retains the rounded value 0.208. The comparison does not identify these words as verbs.

The [Luwian sensitivity check](../luwian-steelman-sensitivity.md) also shows how the training budget matters. With 266 types per arm, Hurrian leads Hebrew by 0.13 bits per word. Hebrew ranks first again with the expanded 449-type sample.

The original comparison reads `data/linear-a/corpus.json` (CC BY-NC-SA 4.0) and the shipped [training sources](../replication-guide.md#shipped-inputs--optional-override-environment-variables) under `data/share-alike/`. [Test I](i-morphology.md) examines bound affixes across the corpus.

## Reproduction

From the repository root, display the saved controls or reproduce the original Linear A comparison using shipped inputs.

```sh
uv run --no-sync python models/language-id-kernel/verbs_e.py --context
uv run --no-sync python models/language-id-kernel/verbs_e.py --n-perm 500
uv run --no-sync python -m pytest -q models/language-id-kernel/tests/test_verbs_e.py
```

For a full control refit, use the existing NumPy and SciPy environment with Python 3.12 or later. Set `INGEST` to a local source directory with `hebrew/derived/oshb_words.jsonl`, `hebrew/derived/oshb_lemma_roots.jsonl` and `quran/quran-morphology-mustafa0x.txt`. Set `LATINFLEXI` to the folder containing `LatInfLexi-forms.csv` and `LatInfLexi-cells.csv`. These enriched source files are external. The refit prints aggregate JSON and does not open a Linear A corpus.

```sh
uv run --no-sync python models/language-id-kernel/verbs_e.py --context \
  --ingest "$INGEST" --latin-dir "$LATINFLEXI"
```

[Runner](../verbs_e.py) · [Readers](../verbal_sources_e.py) · [Predictors](../verbal_model_e.py) · [Comparisons](../verbal_context_e.py) · [Regression checks](../tests/test_verbs_e.py)
