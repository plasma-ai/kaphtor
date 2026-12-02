---
name: models/language-id-kernel/render
title: render
desc: Frozen Linear B syllabary tables and the forward-spelling and alignment helpers the tests read.
created: 2026-11-22T00:00:00Z
updated: 2026-11-23T16:56:39Z
---

# render

[[models/language-id-kernel/_index|..]]

[[models/language-id-kernel/render/c_align.py|c_align.py]]: Linear B sign-key loader (`load_signs`, shared across the suite) and maximal contiguous stem-run aligner (`align`, `longest_run`, used by Test B).

[[models/language-id-kernel/render/c_pseudo.py|c_pseudo.py]]: Pseudo-corpus cutter (`cut`) matching Linear A's document-size profile for calibration gates.

[[models/language-id-kernel/render/c_render.py|c_render.py]]: Shared forward-spelling engine (`phonemes`, `symbols`, `word`, `spell`) implementing `omission` and `plene` CV syllabification.

[[models/language-id-kernel/render/c_texts.py|c_texts.py]]: Corpus loaders and segmentizers for OSHB Hebrew, EUPT Ugaritic, TLHdig Luwian/Hurrian, DAMOS Linear B, and ORAEC Egyptian.

[[models/language-id-kernel/render/null_r.py|null_r.py]]: Protocol C Null R structure null (`redraw`, `redraw_same_core`, `run_fixed`, `run`), holding each test word's shared stem core fixed and redrawing non-core slots from training sign unigrams.

[[models/language-id-kernel/render/pointed.py|pointed.py]]: Masoretic Hebrew vocalization reader (`strip_accents`, `segments`) extracting consonants and short vowels from pointed OSHB text.

[[models/language-id-kernel/render/series-a5-proposed.json|series-a5-proposed.json]]: Amendment A5 articulatory extensions (IPA glottals/pharyngeals, Hurrian `h`/`hh → K`, additional vowels) frozen with `series.json`.

[[models/language-id-kernel/render/series.json|series.json]]: Primary articulatory map sending each language's phonemes to the 12 Linear B consonant series (`P T D K Q S Z R M N J W`) or `ZERO`.

[[models/language-id-kernel/render/signs-a5-proposed.json|signs-a5-proposed.json]]: Strict 59-cell Linear B CV sign grid and opaque/identity doublet list (`PA3`, `JU`, `ZU` held opaque in primary runs).

***

Frozen Linear B syllabary tables (`series.json`, `series-a5-proposed.json`, `signs-a5-proposed.json`) and forward-spelling/alignment helpers (`c_align.py`, `c_render.py`, `c_texts.py`, `c_pseudo.py`, `pointed.py`, `null_r.py`). For a step-by-step walkthrough with worked Latin, Greek, Semitic, Anatolian, and Hurrian examples, see [[models/language-id-kernel/forward-spelling|forward-spelling.md]].
