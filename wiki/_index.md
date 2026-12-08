---
name: wiki
title: Wiki
desc: "The record, generated from the data: Linear A, Linear A and Linear B names, the Semitic roots, the Pre-Greek lexicon, the Aegean scripts, and comparative Anatolian hieroglyphs and monuments."
created: 2026-10-22T18:14:10Z
updated: 2026-12-13T14:02:20Z
---

# Wiki

[[_index|..]]

[[wiki/aegean/_index|aegean/]]: The Cretan Hieroglyphic reference layer, the Cypro-Minoan catalogue, the Eteocretan inscriptions, and the Phaistos Disc.

[[wiki/anatolian/_index|anatolian/]]: Comparative Anatolian script and epigraphic records: Unicode 18.0.0 Anatolian (Luwian) Hieroglyphic signs and HMSI Hittite/Luwian monuments.

[[wiki/linear-a/_index|linear-a/]]: Inscriptions, words and signs, with the generated ledgers.

[[wiki/linear-b-names/_index|linear-b-names/]]: Firewalled control layer of Mycenaean Linear B proper names (people, places, peoples, gods, patronymics, ox names, and uncertain names), filed by language layer with prosopographical strata and comparative guides.

[[wiki/names/_index|names/]]: The names of the Linear A tablets (people, places, gods, titles, peoples), filed by language layer, with the roots beneath them.

[[wiki/pre-greek/_index|pre-greek/]]: Greek words classed as Pre-Greek or as early Semitic loans: one generated page per word, filed by initial, with the feature and Semitic comparison ledgers.

[[wiki/semitic-roots/_index|semitic-roots/]]: One generated page per root, filed by first radical.

***

Every page is generated from `data/` by `tools/views/` (`python -m tools.views.build --write`): change the data or
the builder, and rebuild. The folder indexes belong to `wiki update`.
