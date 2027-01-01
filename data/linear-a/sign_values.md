---
name: data/linear-a/sign_values
title: Linear A sign values
desc: The phonetic values of the Linear A syllabograms, the logograms and the fraction signs, with the resolved and proposed values listed apart.
tags: [data, linear-a, signs]
license: CC BY 4.0
created: 2026-10-22T18:19:34Z
updated: 2026-12-30T22:00:00Z
---

`sign_values.json` holds `schema_version` (2), `description`, `neutralization_classes`, `linear_b_notes`,
`resolution_summary`, `signs` (87 syllabograms), `logograms` (39, and a `_note`) and `fractions` (17 signs, 11 attested
composites). Values beyond Linear B are di Mino's unless a record names another scholar.

| Key | Content |
| --- | --- |
| `neutralization_classes` | the consonant classes the script does not distinguish (K, P, R, S, T): the phonemes each sign series writes |
| `linear_b_notes` | how Linear A signs take their Linear B values (the shared AB numbers), and the signs Linear B lacks |
| `resolution_summary` | the resolved values (`phonemic`, `logograms`, `fractions`, with their counts and `total`) and `proposed` |
| `signs` | one record per syllabogram, keyed by its transliteration |
| `logograms` | one record per logogram, keyed by its sign number |
| `fractions` | the A700-series fraction signs: `signs`, `composites_attested`, `source` |

A value is **resolved** only on support that does not depend on a Semitic match: a Linear B value, a scribe's
arithmetic, or a spelling variant of the same word. `resolution_summary.proposed` lists the proposed values, each
`{entry, evidence}`, with the evidence where given. A **speculative** value sits in its sign's record only, whatever
its tier. The resolved total counts phonemic values and logograms; fractions are counted apart. The file holds 43 values:
5 resolved (2 phonemic, 3 logograms) and 38 proposed (17 phonemic, 21 logograms), plus 3 resolved and 11 proposed
fraction values.

Each syllabogram record:

| Field | Content |
| --- | --- |
| `first_attestation` | the earliest dated inscription with the sign, where one is known: `record` (its key in `corpus.json`) and `period`; `range` where the date is given only within limits, and `earlier_possible` for an older inscription whose sign or date is in doubt. Logogram records carry the same field |
| `ab_number`, `sign_number` | the sign's AB number, and its number in the sign list |
| `linear_b` | the Linear B value of the same sign, where there is one |
| `primary` | the value read: `consonant`, `vowel`, `confidence` |
| `alternates` | other values on record, each with its confidence |
| `neutralization_class` | the consonant class the sign belongs to, or null |
| `confirmed_by` | the grounds for the value: the Linear B value, attestations, words it reads |
| `logographic_value`, `note` | a logographic use of the sign, and further evidence, where given |

Two records (PA₃ and AU) carry `reading`, `ipa`, `consonant`, `vowel`, `confidence` and `notes` (AU also
`sign_type`) in place of `ab_number` and `primary`. ZU carries those fields beside its `ab_number`, `primary` and
`alternates`, and *310 and *325 carry `reading` and `ipa` beside theirs.

Each logogram record gives its `commodity` and `gloss` (GRA, VIN, OLE, OLIV, A341, A646 and A559 give only a
`logographic_value`, and *21F gives one beside them for the word it stands for); a tiered logogram has its `tier`, `status` and `confidence`
(as in the lexicon: CONFIRMED, PROBABLE, CANDIDATE, SPECULATIVE), the proposed `root` and `semitic_term` (*123 gives a `cognates` table by language instead), `standalone_count` and
`embedded_count` (uses with a numeral and inside words), `sites` and a `note`. Each fraction sign gives its
`a_number`, `value`, `status`, `tier`, `confidence` and `note`.

`tools/core/skeleton.py` labels the values as this file does, and `tests/linear_a/test_skeleton_status.py` checks
that the two agree.
