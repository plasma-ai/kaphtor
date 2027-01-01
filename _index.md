---
name: kaphtor
title: kaphtor
desc: Tools and data for Linear A research and comparative Semitics.
tags: [root]
created: 2026-10-22T18:14:10Z
updated: 2026-12-08T01:17:50Z
---

# kaphtor

[[assets/_index|assets/]]: Noto Sans fonts for the Aegean scripts and Anatolian Hieroglyphs, the README banners, and the README badges with their font.

[[codemeta.json|codemeta.json]]: The software's CodeMeta record, for research-software indexes.

[[data/_index|data/]]: The datasets, each with a datasheet or manifest naming its licence, grouped by licence and subject.

[[docs/_index|docs/]]: The repository's rules and methods, and the guides to its corpora.

[[llms.txt|llms.txt]]: A map of the repository for language-model readers.

[[models/_index|models/]]: Replicable computational and probabilistic models for Linear A language identification, Cretan Hieroglyphic evaluation, and Cypro-Minoan statistical analysis.

[[wiki/_index|wiki/]]: The record, generated from the data: Linear A, Linear A and Linear B names, the Semitic roots, the Pre-Greek lexicon, the Aegean scripts, and comparative Anatolian hieroglyphs and monuments.

***

Code lives in `tools/` and `tests/`, and the two agent skills in `skills/`; each carries a
`README.md`. Code is Apache-2.0 (`LICENSE`); data and writing are CC BY 4.0 (`LICENSE-CC-BY-4.0`); third-party
material keeps its own terms, recorded in each datasheet and set out in `NOTICE`: the Linear A corpus builds on
SigLA's CC BY-NC-SA 4.0 data, and each set in `data/share-alike/` states its own share-alike licence. Cite as in
`CITATION.cff`.
`.github/` holds the issue and pull-request templates and the gate workflow; `.gitignore` keeps caches, a user's own
downloads and the indexes built from restricted sources out of the tree.
