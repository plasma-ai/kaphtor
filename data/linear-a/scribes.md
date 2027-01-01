---
name: data/linear-a/scribes
title: Linear A scribes
desc: One entry per scribe to whom an edition assigns Linear A documents, with the site, the class of document, whose numbering the label follows and its source.
tags: [data, linear-a, corpus, scribes]
license: CC BY 4.0
created: 2026-11-13T14:57:38Z
updated: 2027-01-01T00:14:52Z
---

`scribes.json` holds `schema_version`, `description`, `compiled_by` and `scribes`, an object keyed by the scribe's
label (`HT Scribe 9`, `KH Wc Scribe 54`, `ZA Scribe 1`). The label is the value of the `scribe` field of
[corpus.json](corpus.json), and of `scribe_also` where two scribes wrote one record. The file lists no records: a
scribe's documents are the corpus records that carry the label.

| Field | Content |
| --- | --- |
| `site` | the site whose documents the scribe wrote, as the corpus names it |
| `also_at` | the code of any other site with a document by the same scribe (`KO` for `IO Scribe A`) |
| `class` | `tablet`, or the series of the documents (`Wa` nodules, `Wc` roundels, `Za`, `Zd`, `Zf`) |
| `numbering` | whose numbers the label follows: `GORILA V` or `Militello 1989`; `none` where the source gives no number, and the label has a letter |
| `source` | where the attribution is printed, by siglum and page, or by author, year and page |
| `gorila_v` | on the Haghia Triada tablet scribes: the cells GORILA V prints for the same tablets (`14 HT`, `9 HT (?)`) |
| `note` | what the source says of a divided document, and where a page was not checked |

## Two numberings

GORILA V prints a scribe for each document in the column "Scribe" of its Concordance générale (pp. 82–113; the
identifications are L. Godart's). A scribe is numbered within one site and one class of document: `1 ZA` wrote
Zakros tablets, `54 KH Wc` Khania roundels. Outside the Haghia Triada tablets the labels here are GORILA V's, except
two with a letter in place of a number.

For the Haghia Triada tablets Younger 2023 gives the attributions "revised by Militello 1989", and that revision
renumbers some scribes: GORILA V's `14 HT` (HT 28) is `HT Scribe 13`, its `16 HT` (HT 91) is `HT Scribe 15`, and
scribes 19 to 24 are Militello's additions. The corpus keeps Militello's number in `scribe` and GORILA V's cell,
as printed, in `scribe_gorila`; Montecchi 2010 (Table 2) follows GORILA V's numbers. Five tablets to which GORILA V
assigns a scribe and Younger none (HT 15, 22, 23, 137, 146) carry `scribe_gorila` alone.

## Scribes without a number

Godart and Sacconi 2025, an abstract, compare the signs of inscriptions on stone, metal and clay vessels, and give
two groups to one scribe each without a number. They are lettered here. `KN Scribe A` wrote the gold ring KN Zf 13 and
the silver pin KN Zf 31. `IO Scribe A` wrote IO Za 2, 3 and 6 and KO Za 1, all four marked doubtful, since Karetsou,
Godart and Olivier 1985 (125–126) reject a common scribe for them. The pithos ZA Zb 3 joins `ZA Scribe 1`. The same
abstract gives ZA 10 and 15 to that scribe too, where the corpus keeps GORILA V's scribes 4 and 5.

## In the corpus

| Field | Content |
| --- | --- |
| `scribe` | the scribe's label, empty where no edition assigns one |
| `scribe_source` | the work the label is taken from, with the page where it has pages (`GORILA V, 90`), on every record with a scribe; where two scribes wrote the record it covers both |
| `scribe_agrees` | other scholars who put the record in the same hand, as citations, with any reserve of theirs in brackets (`Montecchi 2019, 68 (perhaps)`) |
| `scribe_disputes` | scholars who divide, move or doubt the attribution, with their hand or their objection in brackets (`Montecchi 2019, 68 (hand 2)`) |
| `scribe_doubt` | `true` where the edition prints the attribution with a question mark, or another edition rejects it; the label never carries the mark |
| `scribe_part`, `scribe_also` | where two scribes wrote one record: the part the first wrote (`lines 1–3`, `fragment a`), and the others as `[{"scribe": label, "part": "lines 4–6"}]` (HT 6b, PS Za 2) |
| `scribe_gorila` | on Haghia Triada tablets, the cell GORILA V prints |

`scribe_agrees` and `scribe_disputes` concern the record's first scribe. Twelve Haghia Triada records (HT 14, 27, 45,
47, 63, 89, 103, 106 and 130, counting faces) rest on Younger 2023 alone, which has no pages.

Montecchi 2019 (67–68) revises GORILA V's groups and keeps its numbers, with *bis*, *ter* and *quater* for the hands
it divides. Raison and Pope 1971, in Packard 1974 (65–66), have numbers of their own, before GORILA V. Agreement means
that the same tablets stand together, not that the numbers match. Montecchi 2010 (15 n. 16) does not accept
Militello's corrections. GORILA V itself groups some tablets otherwise than Militello: it gives HT 96 and 140 to a
scribe 12, apart from HT 13, 38, 58 and 115, HT 139 to scribe 2, and HT 18 and 116 to scribe 9. Those cells stand in
`scribe_gorila` and are not repeated in `scribe_disputes`. Each inscription page prints the source, GORILA V's cell,
and who agrees or disputes.

Eight nodules on p. 93 of GORILA V (HT Wa 1296, 1297, 1302, 1307–1310, 1313) were not checked against it and stand
as Younger 2023 gives them; the scribes concerned say so in `note`.

`uv run tools/linear_a/lq.py scribe` lists the scribes with their record counts, and with a label
(`lq.py scribe "HT 9"`) that scribe's records and the words they share. `tools/linear_a/validation/check_scribes.py`
checks the corpus fields against this file and writes nothing. The wiki's
[by_scribe](../../wiki/linear-a/by_scribe.md) ledger lists every scribe with the documents.
