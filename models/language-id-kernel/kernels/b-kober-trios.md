---
name: models/language-id-kernel/kernels/b-kober-trios
title: "Test B: Unsupervised Kober Trios"
desc: "Pairs of word forms that share a stem, drawn from different documents and scored by their affix changes in six language families against every legal reassignment of the consonants."
tags: [linear-a, kernel-b, kober-trios, typology]
created: 2026-11-23T19:35:00Z
updated: 2027-01-02T04:06:00Z
---

# Test B: Unsupervised Kober Trios

[[models/language-id-kernel/kernels/_index|..]]

***

**Semitic ranks first on Linear A.** Its lead over the closest rival is common under legal consonant reassignments. Test B remains inconclusive for language identification.

## Scope

Test B compares pairs of word forms that share a stem. The two forms must occur in different documents, and no form enters more than twelve pairs. The design was settled after earlier results on the same corpus were known, so the comparison is retrospective. The [ledger](../runs/kober-b-2027-01-01.json) holds the full record.

## Which forms enter

The strict spellings in `data/linear-a/corpus.json` supply 505 distinct types. A pair needs two distinct forms that can be witnessed on different objects. Faces of one object share its identifier under `tools.views.counts.doc_id`. A form occurring on both objects can qualify. Each unordered pair contributes once.

1. Align the longest common run of at least two signs with `render/c_align.py`. Also admit forms with the same stem of at least one sign and the same final consonant with a different vowel. Retain at most two signs on either side and three in total per form, apart from the boundary vowel.
2. Consider all indexed candidates in descending order of shared length, breaking ties by sorted word type. Admit a pair only while both endpoints have fewer than twelve partners. Of 613 candidate pairs, ten have only same-object witnesses and four more exceed the cap. The final 599 pairs involve 401 types.
3. Use the same constraints within each reference language and spelling convention, after sampling up to 2,500 training types per source. The source units follow `lid.py`, including sections of Diodorus and Latin lexemes. The unwitnessed LSJ headword list remains available to Test A. B uses Diodorus for Greek. Differences in genre and source units limit comparability.

## What the model scores

Each edge consists of a prefix, an optional boundary vowel and a suffix. Its polarity records which of the three features appear across the pair. The Witten–Bell fallback multiplies the two edge weights and divides by their sum of products over **compatible unordered pairs of that polarity**. The lengths also respect the three-sign limit. Identical edges, reversed duplicates, incompatible vowel boundaries and residues that would extend the shared stem receive zero probability.

Each of six arms uses five draws of 2,500 transitions per convention. Average the negative log₂ probabilities across pairs and draws. Choose each arm’s lowest mean across conventions. Subtract the Semitic mean from the best rival’s mean. A positive difference favors Semitic. The implementation scores pairs equally, including in larger clusters. It does not apply the additional trio bonus proposed in `kernel-specs.md` section 3. The pairs share forms and are dependent.

| Arm | Linear A bits per pair | Linear B development bits per pair |
| --- | ---: | ---: |
| Semitic | **20.0633** | 28.5396 |
| Anatolian | 22.5977 | 35.3316 |
| Greek | 22.7561 | **26.7392** |
| Hurrian | 22.7713 | 35.4106 |
| Latin | 23.1384 | 28.6992 |
| Hattic | 23.6337 | 36.3935 |

## Exact comparison and control

Hold the selected pairs, positions and vowels fixed. Permute whole consonant rows within identical vowel inventories (`DKMNPRST`, `JZ` and `QW`). These 8! × 2! × 2! assignments preserve all 59 sign values. Choose the best spelling convention for each arm and the closest rival on every grid. Including the observed assignment and all ties, 43,498 of 161,280 margins meet or exceed +2.5344. The mean under reassignment is +2.2212 and the standardized difference is +0.707.

The p-value is conditional on this fixed graph and row-exchangeability assumption. It tests the extra information in the consonant assignments. It cannot isolate which other features explain the raw ranking. Test A shares words and much of the training material with B. Their combined score with D is descriptive.

Greek ranks first on 2,116 pairs from 956 Linear B development types. This is one pooled check. The earlier development pilot used different inputs and code. Among samples with a represented family it ranked the correct arm first in 93/94 plene and 94/94 omission comparisons, with one plene miss on Boğazköy Akkadian. Sumerian lacked its own arm. Those counts do not estimate the accuracy of the present model.

## Reproduction

Run from the repository root. The normal calibration gate remains in force. `--json` prints the combined record without writing a timestamped file. `--n-perm-ab` controls Test A alone.

```bash
uv run --no-sync python models/language-id-kernel/kaphtor_kernel.py run --strict-lb-only --json
PYTHONPATH=models/language-id-kernel uv run --no-sync python -m pytest -q models/language-id-kernel/tests/test_kober_b.py
```

The [regression tests](../tests/test_kober_b.py) check both endpoints, document witnesses, probability mass by exhaustive enumeration on a small alphabet and exact grid tails. [Test A](a-word-shape.md) describes the shared training data. [Multiple testing](../multiple-testing.md) gives the correction for the whole suite.
