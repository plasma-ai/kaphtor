---
name: data/ane/egyptian-hieroglyphs
title: Egyptian Hieroglyphs signary (Unikemet 18.0.0)
desc: "Complete 5,067-sign Unicode 18.0.0 Egyptian Hieroglyphs database (UAX #57 Unikemet, U+13000–U+143FF) with Gardiner/JSesh/Hieroglyphica/IFAO catalog indices, 4,395 visual descriptions, functional classifier roles, and 4,218 Gardiner phonetic values; CC BY 4.0 / Unicode License v3."
tags: [data, ane, egyptian, hieroglyphs, epigraphy]
license: CC BY 4.0
created: 2026-12-01T16:25:00Z
updated: 2026-12-01T16:25:00Z
---

# Egyptian Hieroglyphs signary (Unikemet 18.0.0)

[[data/ane/_index|..]]

[[data/ane/egyptian-hieroglyphs/MANIFEST.json|MANIFEST.json]]: Upstream open-license provenance (`Unicode License v3` for UCD `Unikemet-18.0.0.txt`; compilation `CC BY 4.0`), anti-circularity policy (`merge_into_linear_a: false`), counts, and SHA-256 pin.

[[data/ane/egyptian-hieroglyphs/unikemet_signs.jsonl|unikemet_signs.jsonl]]: All `5,067` Unicode 18.0.0 Egyptian Hieroglyph code points (`1,072` basic block + `3,995` Extended-A), each with `codepoint`, `char`, `kEH_UniK`, `kEH_JSesh`, `kEH_HG`, `kEH_IFAO`, `kEH_Cat`, `kEH_Core` (`4,402` Core `C`), `kEH_Desc` (`4,395`), `kEH_Func` (`4,384`), `kEH_FVal` (`4,218`), `kEH_AltSeq`, `kEH_NoMirror`, and `kEH_NoRotate`.

***

Parsed deterministically from the normative Unicode Character Database file `Unikemet-18.0.0.txt` (Unicode Standard Annex #57, Unicode License v3). Used as a comparative epigraphic and acrophonic reference alongside Aegean and Anatolian signaries.

```bash
uv run --no-sync python tools/ane/query_egyptian_open.py sign N35
uv run --no-sync python tools/ane/query_egyptian_open.py sign --fval pr
uv run --no-sync python tools/ane/query_egyptian_open.py sign --desc owl
```

Nothing here enters the Linear A corpus, lexicon, or language-identification kernels. The compilation is CC BY 4.0; upstream UCD data carries the Unicode License v3.
