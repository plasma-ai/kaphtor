---
name: data/linear-a/corpus
title: Linear A corpus
desc: One record per Linear A inscription or face, with its object, findspot, edition, Unicode text and transliteration.
tags: [data, linear-a, corpus]
license: CC BY-NC-SA 4.0 AND CC BY 4.0
created: 2026-10-22T18:14:10Z
updated: 2027-01-02T05:19:12Z
---

`corpus.json` is an object keyed by record id (`HT88`, `IOZa2`, `HT123+124a`). A record is one inscription, or one
face of an inscribed object; the census in [docs/corpus-census.md](../../docs/corpus-census.md) groups records into
documents. [census_classes.json](census_classes.json) holds the hand-curated sets the census counts by: the GORILA V
supplements, the RILA-S1 accepted, doubtful and uncounted texts, texts outside the area or published after 2023,
records under other editions, GORILA records without a label, unresolved and merged records.

| Field | Content |
| --- | --- |
| `name`, `names` | the record id, and every id the record is known by |
| `site`, `findspot`, `support`, `scribe` | where the object was found, what it is, and the scribe where one is assigned |
| `scribe_source`, `scribe_agrees`, `scribe_disputes` | the work the scribe's label is taken from, with the page where it has pages; on the first scribe, other scholars who put the record in the same hand, and those who divide, move or doubt it, each a list of citations |
| `scribe_doubt`, `scribe_part`, `scribe_also`, `scribe_gorila` | the scribe's label is one of [scribes.json](scribes.json): `true` where the edition prints the attribution with a question mark or another edition rejects it; where two scribes wrote the record, the part the first wrote and the others as `[{"scribe", "part"}]`; on Haghia Triada tablets, the cell GORILA V prints, whose numbering differs ([scribes.md](scribes.md)) |
| `context`, `period`, `date` | the archaeological date (`LMIB`, `MM III–LM I`); the pages print `context` as the period |
| `gorila_volume`, `source_provenance` | the GORILA volume, and the edition the record comes from (`GORILA`, `RILA-S1`, `SigLA`…) |
| `rila_s1`, `rila`, `rila_note` | the record's status in RILA-S1 and readings checked against it |
| `transcription`, `parsedInscription`, `words` | the text in Linear A Unicode: as written, by line and by word |
| `transliteratedWords` | the words in transliteration, aligned with `words`; `"\n"` marks a line break |
| `editorialTransliteration`, `epigraphic_transliteration`, `sigla_transliteration` | other transliterations, where recorded |
| `notes`, `condition_note`, `designation_note`, `support_note`, `epigraphic_annotation` | epigraphic notes: damage, line breaks, sigla, joins |
| `sigla`, `sigla_only`, `sigla_sides`, `sigla_vs_gorila`, `reconciliation_note` | the SigLA record from SigLA's older export, its per-face records, and where SigLA and GORILA differ; the export holds no word division and leaves out unread positions, which [sigla_db.json](sigla_db.json) gives |
| `merged_records` | second records of the same object, folded into this one, each kept as a snapshot |
| `source`, `status` | the edition of a text published after GORILA, and `incomplete` where the text is partial |
| `probable_restoration`, `restoration_basis` | on KN Zc 7: a word restored at the break, and the grounds for it |
| `imageRights` | the holder of the photographs, which are not reproduced here |
| `visual_evidence` | on the 84 records whose photograph or facsimile is missing from [inscription_image_files.json](inscription_image_files.json) or from the image archive: where one is published, each `{kind, source, locator}` (`photograph` or `drawing`, the edition, its page, plate or catalogue number) or a SigLA drawing's `url`; `[]` where none was found |

Readings and translations are in [lexicon.json](lexicon.json) and [translations.json](translations.json), keyed by
the same ids. A record's `notes` may discuss how a word is read, as epigraphic commentary.

Linear A divides words with a dot, `𐄁` in `words`, and sparingly: Schoep counted 277 dividers on the tablets, fewer
than one a tablet (Schoep 1996, 259–60, apud Salgarella 2020, 192 n. 62). A word may run across a line break, which
"happens quite often" in Linear A and never in Linear B (Salgarella 2023, 416); IO Za 16 writes JA-SA-SA-RA / ME.
Salgarella takes the divider for "likely to be an inherited device" in Linear B (2020, 192), and later calls Linear
B's, a short vertical stroke, "a new introduction in LB, not present in LA" (2023, 415).

## Fraction signs

Read fractions from `transcription`, `parsedInscription` or `words`, which keep the signs. Unicode gives the fractions
A 701–732 the codepoints U+10740–U+10755. The signs A 800–807, at U+10760–U+10767, are not fractions and are counted
apart, though the two sets share the range U+10740–U+10767.

| Field | Fractions, A 701–732 | A 800–807 | Both |
| --- | ---: | ---: | ---: |
| `transcription` | 482 | 12 | 494 in 190 records |
| `parsedInscription` | 484 | 6 | 490 in 186 records |
| `words` | 485 | 6 | 491 in 186 records |
| `transliteratedWords` | 118 | 0 | 118 in 59 records |

- **The first three differ in 24 records.** Most differ only in how a compound is written: `transcription` has J and E
  on `HT27a` where the other two have the ligature JE, and the ligatures DD, BB, ABB and EYYY where they have the parts.
- **Nine differ in the signs themselves.** `transcription` alone has the E of `HT61`, the D of `HTWc3017`, the L of
  `KH24`, the second E of `KH2`, the A 807 of `HTWa1021bis`, the three A 805 of `HTWa1623` and two of the three on
  `KHWc2054`. It lacks one J that the others have on `KH6`, and `parsedInscription` lacks the A of `HT123+124b`. Compare
  the fields before relying on one of these records.
- **`transliteratedWords` puts most fractions into numerals** and keeps the sign where it has no numeral for it, as in L2,
  W, DD and most sums of two signs. It is no count of fractions.
- **Its numerals follow older values:** B is ¹⁄₃, D ¹⁄₅ and K mostly ¹⁄₁₆, where Corazza et al. (2021) give ¹⁄₅, ¹⁄₆ and
  ¹⁄₁₀. For arithmetic, take the signs and set the values yourself, as
  [Test K](../../models/language-id-kernel/kernels/k-fractions.md) does.

## Sources and terms

The corpus builds on GORILA (Godart and Olivier) and RILA-S1, on [SigLA](https://sigla.phis.me) (Salgarella and
Castellan) and on [lineara.xyz](https://github.com/mwenge/lineara.xyz) (Hogan). Its readings were checked against
GORILA, Younger's *Linear A Texts* and the other primary editions, and many were corrected. SigLA's data is under
CC BY-NC-SA 4.0, and lineara.xyz states no licence. Our corrections and added layers, and `census_classes.json`, are CC BY 4.0. The underlying
texts keep their sources' terms.
