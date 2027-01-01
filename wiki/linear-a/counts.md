---
name: wiki/linear-a/counts
title: "Counts"
desc: "Headline counts of the Linear A record, computed from the data files."
tags: ["linear-a", "ledger"]
kind: "ledger"
created: 2026-10-24T16:17:50Z
updated: 2027-01-02T15:42:36Z
---

# Counts

[[wiki/linear-a/_index|..]]

***

<!-- BEGIN kaphtor:record -->

Every number on this page is computed from the data files.

## Headline

| Measure | Count |
|---|---|
| Translated inscriptions (complete) | 592 |
| of which one-sign sealing labels | 300 |
| Translations incomplete | 124 |
| Corpus records | 1,719 |
| Documents | 1,603 |
| Lexicon entries | 805 |
| Resolved signs (syllabic + logogram) | 5 (2 + 3) |
| Fraction values resolved | 3 |
| Onomasticon entries | 398 |
| Unread words listed | 350 |

## Intact corpus coverage

Share of intact, unbracketed non-numeral tokens in `corpus.json` covered by `lexicon.json` alone and combined with `onomasticon.json` and `translations.json`. For the full stratification of the remaining intact backlog, bottlenecks, falsification gates and empirical ceiling, see `docs/linear-a-unread.md` (and [[wiki/linear-a/unread_signs|unread signs]] for the per-sign sole-blocker ledger).

| Unit | Lexicon only | Combined (lexicon + onomasticon + translations) |
|---|---|---|
| Intact syllabic word types (len >= 2) | 549 / 627 (87.6%) | 549 / 627 (87.6%) |
| Intact syllabic word tokens (len >= 2) | 834 / 914 (91.2%) | 834 / 914 (91.2%) |
| All intact non-numeral types | 705 / 834 (84.5%) | 709 / 834 (85.0%) |
| All intact non-numeral tokens | 2,460 / 2,617 (94.0%) | 2,465 / 2,617 (94.2%) |
| Records with >= 1 intact syllabic word (lexicon hit) | 327 / 373 (87.7%) | — |
| Translated corpus records (all / intact-bearing pool) | 715 / 1,719 (41.6%) | 715 / 762 (93.8%) |

## Documents against the published census

GORILA 1,427 and RILA-S1 107 documents are published to the end of 2023 (1,534 in all). Each document of the corpus falls in one class:

| Class | Documents |
|---|---|
| outside the Linear A area | 3 |
| RILA-S1 accepted | 110 |
| RILA-S1 doubtful | 24 |
| RILA-S1 listed, not counted | 4 |
| published after 2023 | 2 |
| outside both editions | 37 |
| GORILA, labelled | 1,370 |
| GORILA, unlabelled | 50 |
| unresolved | 3 |

## Lexicon by tier

| Confidence | Tier | Entries |
|---|---|---|
| CONFIRMED | 4 | 19 |
| PROBABLE | 3 | 80 |
| CANDIDATE | 2 | 294 |
| SPECULATIVE | 1 | 412 |

## Signs by status

| Kind | Resolved | Proposed | Speculative | Conventional |
|---|---|---|---|---|
| syllabic | 2 | 17 | 10 | 58 |
| logograms | 3 | 21 | 15 | 0 |
| fractions | 3 | 11 | 3 | 0 |

## Onomasticon by type

| Type | Entries |
|---|---|
| personal name | 266 |
| title | 51 |
| theonym | 36 |
| toponym | 28 |
| gentilic | 13 |
| toponym gentilic | 4 |

## Onomasticon by language layer

| Layer | Entries | Share |
|---|---|---|
| Semitic | 328 | 82.4% |
| Hurrian | 36 | 9.0% |
| Egyptian | 12 | 3.0% |
| Unread | 11 | 2.8% |
| Aegean | 6 | 1.5% |
| Indo-European | 2 | 0.5% |
| Language unknown | 2 | 0.5% |
| Sumerian | 1 | 0.3% |

## Unread words by status

| Status | Words | Meaning |
|---|---|---|
| edge overlap | 17 | a lexicon word sits at one edge; often a chance 2-sign overlap |
| role only | 187 | classed by role only (onomasticon type or translation label), no reading |
| unread | 146 | nothing known |

## By site

Sites with ten or more records; every site is in [[wiki/linear-a/by_site|by site]].

| Site | Records | Documents | Translated (complete) | Lexicon words attested |
|---|---|---|---|---|
| Haghia Triada | 1,111 | 1,053 | 390 | 446 |
| Khania | 226 | 223 | 60 | 101 |
| Phaistos | 66 | 48 | 16 | 51 |
| Knossos | 57 | 51 | 21 | 66 |
| Zakros | 53 | 40 | 13 | 109 |
| Palaikastro | 25 | 25 | 11 | 41 |
| Malia | 22 | 11 | 9 | 24 |
| Thera | 19 | 18 | 5 | 10 |
| Iouktas | 16 | 16 | 11 | 18 |
| Arkhanes | 12 | 9 | 5 | 25 |
| Syme | 12 | 12 | 8 | 16 |
| Petras | 11 | 11 | 5 | 17 |

<!-- END kaphtor:record -->
