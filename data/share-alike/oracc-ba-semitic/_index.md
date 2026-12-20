---
name: data/share-alike/oracc-ba-semitic
title: ORACC 2nd-Millennium Bronze Age Administrative Semitic Lexicon
desc: 3,984 unique vocalized 2nd-millennium Bronze Age administrative Semitic lemmas (3,851 Akkadian and 133 Amarna Canaanite) extracted from open ORACC archives (OB, MB/Amarna, Ugarit Akkadian, and Middle Assyrian TCMA) with zero 1st-millennium leakage, CC BY-SA 3.0.
tags: [data, akkadian, canaanite, cuneiform, oracc, bronze-age]
license: CC BY-SA 3.0
created: 2026-12-19T12:10:00Z
updated: 2026-12-19T12:36:00Z
---

# ORACC 2nd-Millennium Bronze Age Administrative Semitic Lexicon

[[data/share-alike/_index|..]]

[[data/share-alike/oracc-ba-semitic/MANIFEST.json|MANIFEST.json]]: Licence statement, project credits, included ORACC projects, chronological filtering rules, row counts, and SHA-256 checksum.

[[data/share-alike/oracc-ba-semitic/ba_semitic_admin_lexicon.jsonl|ba_semitic_admin_lexicon.jsonl]]: 3,984 unique `(normalized, meaning, pos)` vocalized 2nd-millennium Bronze Age Semitic entries (`3,851` Akkadian, `133` Amarna Canaanite) with `h → ḫ`, `’/' → ʾ`, unwrapped optional-letter parentheses, and deduplicated glosses.

***

Supplies the strictly 2nd-millennium chronological-sensitivity arm (`--bronze-age`) of `models/language-id-kernel/auto_anchors_j.py` (Test J), isolating contemporaneous Old Babylonian (`rimanum`, `obta`, Bronze Age `kish`), Middle Babylonian / Levantine (`aemw/amarna`, `aemw/myamarna` excluding scholarly genre, `aemw/ugarit` Akkadian, `ckst`, `csik`), and Middle Assyrian archival (`tcma/*`, excluding `tcma/laws` and 13 Neo-Assyrian documents outside `tcma/laws`) vocabulary with zero 1st-millennium Neo-Assyrian, Neo-Babylonian, or Late Babylonian texts (2nd-millennium MB/MA tablets tagged `akk-x-stdbab` are retained). Proper names, Sumerograms, `(meaning unknown)` rows, and unvocalized Ugaritic abjad tokens are excluded.

**Source.** Open Richly Annotated Cuneiform Corpus (ORACC, https://oracc.museum.upenn.edu/) archives (`CC0 1.0` JSON / `CC BY-SA 3.0` project pages; stricter `CC BY-SA 3.0` terms followed).

**Build.** `models/language-id-kernel/build_shipped_inputs.py --oracc-ba-semitic <oracc_derived_dir>` builds this cut; `--check` verifies it bit-for-bit without writing.
