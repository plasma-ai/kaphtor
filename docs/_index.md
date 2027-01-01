---
name: docs
title: Docs
desc: The repository's rules and methods, and the guides to its corpora.
tags: [docs]
created: 2026-10-22T18:14:10Z
updated: 2027-01-02T05:19:15Z
---

# Docs

[[_index|..]]

[[docs/anatomy|anatomy]]: How the repository is laid out, how its pages are named, and which pages are generated.

[[docs/bibliography|bibliography]]: The full references for the works the Linear A and Cretan Hieroglyphic data, the Semitic roots, the Pre-Greek lexicon and the Linear B onomasticon cite, under the author–year keys and sigla the data uses.

[[docs/confidence|confidence]]: The confidence tiers, the tests a reading passes to rise a tier, and what counts as a resolved sign value.

[[docs/corpora/_index|corpora/]]: What each local ancient Near East corpus holds, its rights and gaps, and how to query it.

[[docs/corpus-census|corpus-census]]: How many Linear A documents GORILA and RILA-S1 publish, which of them corpus.json holds and under which keys, and why the corpus holds more.

[[docs/cretan-hieroglyphic-guide|cretan-hieroglyphic-guide]]: How the Cretan Hieroglyphic reference layer (129 signs, 397 inscriptions, 92 sign values, 309-entry lexicon, 284 tiered translations) is structured, which data files to study and update, and the anti-circularity, hub-control, Ventris C-grid, and tiering rules enforced by kaphtor gate.

[[docs/cretan-hieroglyphic-statistics|cretan-hieroglyphic-statistics]]: Quantitative evidence ledger for Cretan Hieroglyphic (397 records (331 CHIC + 64 post-CHIC + 2 reference), 92 sign values (the coverage map gives 91.4% of Linear A tokens), 309 lexicon entries, 284 translations): phonotactic holdouts, Minoan 3-vowel triangle & imāla placebo controls, 7-family morphology benchmarks, pan-Cretan replication, seal combinatorial grammar, FMV graphic-replacement proofs, logo-syllabic dual-use & binary fraction laws, and hard empirical negative controls.

[[docs/human-review/_index|human-review/]]: The kinds of artifact that serve a person making the final call on a Linear A reading, what question each settles, and the two review pages with their templates, worked examples and screenshots.

[[docs/lexicon-api|lexicon-api]]: Reference for the read-only Linear A Lexicon REST API (api.linear-a.ai), MCP server (mcp.linear-a.ai/mcp), and Markdown/llms.txt endpoints exported from kaphtor, including live probabilistic language-ID endpoints.

[[docs/lexicon-plugin|lexicon-plugin]]: The plugin that connects Claude and ChatGPT to the Linear A Lexicon's public MCP server, the repository it lives in, how to install it, what it sends, and how it differs from the kaphtor plugin.

[[docs/linear-a-unread|linear-a-unread]]: Forensic breakdown of the remaining intact Linear A corpus (113 canonical kaphtor / 112 skill syllabic types, 131 signs and ligatures, 114 untranslated intact-bearing records, and 951 non-intact/single-sign records), high-leverage sign and seal-network bottlenecks, seven empirically calibrated falsification gates, and a three-scenario coverage ceiling model.

[[docs/linear-b-onomasticon|linear-b-onomasticon]]: How the firewalled Linear B onomasticon control layer is compiled: its five authorities, prosopographical strata, schema, scholarly baselines, Firth regional diagnostic, firewall rules, and what ships and what is withheld.

[[docs/pre-greek-lexicon|pre-greek-lexicon]]: How the Pre-Greek lexicon is compiled: its sources, the folding of headwords, the identity rule, each work's verdict codes, and what ships and what is withheld.

[[docs/reproduce|reproduce]]: The planned `kaphtor reproduce` command, and where to rerun the language identification suite until it is built.

[[docs/semitic-roots-scan|semitic-roots-scan]]: How the Semitic roots grow from the dictionaries they cite, entry by entry: the units and the coverage measure, the seven verdicts, the rules for joining a row or adding one, the cell form, and the gold sets that test a reader before a full scan.

[[docs/shoresh-v2-preregistration|shoresh-v2-preregistration]]: Pre-registered specification, chronological strata, five-family symmetry, null battery, verdicts, and A8/A9 calibration results for Shoresh v2 (Linear A and Cretan Hieroglyphic).

***

The tiers and their tests are in `confidence.md`; the layout and naming of the record are in `anatomy.md`.
