---
name: wiki/linear-a/counts
title: "Counts"
desc: "Headline counts of the Linear A record, computed from the data files."
tags: ["linear-a", "ledger"]
kind: "ledger"
created: 2026-10-24T16:17:50Z
updated: 2026-12-07T03:27:58Z
---

# Counts

[[wiki/linear-a/_index|..]]

***

<!-- BEGIN kaphtor:record -->

Every number on this page is computed from the data files.

## Headline

| Measure | Count |
|---|---|
| Translated inscriptions (complete) | 591 |
| of which one-sign sealing labels | 300 |
| Translations incomplete | 125 |
| Corpus records | 1,719 |
| Documents | 1,603 |
| Lexicon entries | 797 |
| Resolved signs (syllabic + logogram) | 5 (2 + 3) |
| Fraction values resolved | 3 |
| Onomasticon entries | 395 |
| Unread words listed | 358 |

## Intact corpus coverage

Share of intact, unbracketed non-numeral tokens in `corpus.json` covered by `lexicon.json` alone and combined with `onomasticon.json` and `translations.json`. For the full stratification of the remaining intact backlog, bottlenecks, falsification gates and empirical ceiling, see `docs/linear-a-unread.md` (and [[wiki/linear-a/unread_signs|unread signs]] for the per-sign sole-blocker ledger).

| Unit | Lexicon only | Combined (lexicon + onomasticon + translations) |
|---|---|---|
| Intact syllabic word types (len >= 2) | 539 / 626 (86.1%) | 540 / 626 (86.3%) |
| Intact syllabic word tokens (len >= 2) | 823 / 912 (90.2%) | 824 / 912 (90.4%) |
| All intact non-numeral types | 702 / 840 (83.6%) | 707 / 840 (84.2%) |
| All intact non-numeral tokens | 2,449 / 2,615 (93.7%) | 2,455 / 2,615 (93.9%) |
| Records with >= 1 intact syllabic word (lexicon hit) | 323 / 371 (87.1%) | — |
| Translated corpus records (all / intact-bearing pool) | 715 / 1,719 (41.6%) | 715 / 761 (94.0%) |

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
| PROBABLE | 3 | 79 |
| CANDIDATE | 2 | 294 |
| SPECULATIVE | 1 | 405 |

## Signs by status

| Kind | Resolved | Proposed | Speculative | Conventional |
|---|---|---|---|---|
| syllabic | 2 | 16 | 10 | 58 |
| logograms | 3 | 21 | 15 | 0 |
| fractions | 3 | 11 | 3 | 0 |

## Onomasticon by type

| Type | Entries |
|---|---|
| personal name | 267 |
| title | 51 |
| theonym | 32 |
| toponym | 29 |
| gentilic | 12 |
| toponym gentilic | 4 |

## Onomasticon by language layer

| Layer | Entries | Share |
|---|---|---|
| Semitic | 316 | 80.0% |
| Hurrian | 37 | 9.4% |
| Unread | 19 | 4.8% |
| Egyptian | 11 | 2.8% |
| Aegean | 8 | 2.0% |
| Anatolian | 2 | 0.5% |
| Indo-European | 1 | 0.3% |
| Sumerian | 1 | 0.3% |

## Unread words by status

| Status | Words | Meaning |
|---|---|---|
| edge overlap | 18 | a lexicon word sits at one edge; often a chance 2-sign overlap |
| role only | 193 | classed by role only (onomasticon type or translation label), no reading |
| unread | 147 | nothing known |

## By site

Sites with ten or more records; every site is in [[wiki/linear-a/by_site|by site]].

| Site | Records | Documents | Translated (complete) | Lexicon words attested |
|---|---|---|---|---|
| Haghia Triada | 1,111 | 1,053 | 390 | 441 |
| Khania | 226 | 223 | 60 | 101 |
| Phaistos | 66 | 48 | 16 | 51 |
| Knossos | 57 | 51 | 21 | 64 |
| Zakros | 53 | 40 | 12 | 107 |
| Palaikastro | 25 | 25 | 11 | 40 |
| Malia | 22 | 11 | 9 | 24 |
| Thera | 19 | 18 | 5 | 10 |
| Iouktas | 16 | 16 | 11 | 18 |
| Arkhanes | 12 | 9 | 5 | 25 |
| Syme | 12 | 12 | 8 | 16 |
| Petras | 11 | 11 | 5 | 17 |

<!-- END kaphtor:record -->
