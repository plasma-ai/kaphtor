# tools/core

Shared library for the Linear A tools: skeleton extraction, morphology, phonetic distance, null models, the Shoresh
root matcher and the data loaders. Every module imports from this repository alone. `frozen/` holds code kept byte
for byte at a pinned hash (see its README).

| Module | Purpose |
|---|---|
| `anatolian_morphology.py` | Conservative fuzzy Anatolian (Luwian/Hittite) morphology matching |
| `competitors.py` | Shared rival-language key/distance helper for `sign_audit_core.py` and `ventris_propagate.py` (Luwian, Egyptian, Hurrian, Hattic) |
| `contact_lexicon.py` | Contact-language lexicon loader, validator, normalizer and matcher |
| `corpus_utils.py` | Shared corpus word-extraction utilities |
| `data_cache.py` | Shared data cache and loaders, including `sign_value_entries` for sign values |
| `egyptian_morphology.py` | Conservative fuzzy Egyptian morphology matching via affix stripping |
| `greek_spelling.py` | Greek → Linear B CV spelling converter |
| `js_parser.py` | Parses the JavaScript `Map` declarations of `LinearAInscriptions.js` into Python dicts, and string-pair Maps (lashon-ha-kretan's `ideograms.js`) into ordered pairs |
| `linear_b_slots.py` | Linear B administrative slot model for cross-script validation |
| `morphology_dispatch.py` | Language-aware morphology dispatcher |
| `normalization.py` | Semitic lexicon normalization and lookup |
| `null_model.py` | Permutation null models for hypothesis tests |
| `phonetics.py` | Weighted Levenshtein distance with language-specific sound-shift costs |
| `phrase_grammar.py` | Phrase grammar loader |
| `pon4.py` | Reading rules for the texts of *Palace of Nestor* IV: brackets, erasures and damage dots read into the state of each word, word and commodity types, sigla; shared by `build_pon4_index.py` and `pon4_query.py` |
| `positional.py` | Token classes, anchors, line spans and quantities for a record's `transliteratedWords`, shared by every positional reader |
| `root_index.py` | Shared Semitic root index helper (`semitic_roots_lookup.py`, `cognate_search.py`, `sign_audit_core.py`, `shoresh_v2`) |
| `root_match.py` | Internal skeleton/alignment helper retained for `sign_audit_core.py`, `competitors.py`, and `build_sign_positions.py` (historical §/A ids glossed in [`SHORESH.md`](SHORESH.md); standalone v1 CLI retired in favour of `shoresh_v2/`) |
| `run_saver.py` | Run persistence, under the cache (`CACHE/linear-a/runs/`), never in the repository |
| `safe_write.py` | Backup into a folder outside the repository and atomic replace, for builders that rewrite a file |
| `sedra.py` | SEDRA III ASCII to Syriac script and Latin notation |
| `semantic_gate.py` | Shoresh semantic gate: a word's context domains against a root's senses |
| `semitic_morphology.py` | Conservative fuzzy Semitic skeleton matching via affix stripping |
| `semitic_notation.py` | Per-source transliteration normalisers for Semitic root comparison |
| `scribes.py` | The records under each scribe label of the corpus `scribe` and `scribe_also` fields, the part each scribe wrote, the source of an attribution and the scholars who agree or dispute it, label lookup and the words a scribe's records share |
| `semitic_root_schema.py` | Schema rules for `semitic_roots.json` |
| `shoresh_nulls.py` | Shared corpus-word loader and permutation helpers used by `shoresh_v2`, `semantic_gate.py`, `competitors.py`, and `sign_audit_core.py` |
| `shoresh_v2/` | Active Shoresh v2 directional Aegean-CV engine (`LA` and `CH`): lossless sign parsing, normalized forward DP (`Z ≤ 1.0`), exact abjad vowel marginalization, stratified five-family index (`root_index_cv.v1.sqlite`), coherent Null G / T / V calibration, and library-level fail-closed union gold guard (`docs/shoresh-v2-preregistration.md`) |
| `sign_crosswalk.py` | Resolves a sign label from any of the project's vocabularies (corpus, SigLA, SigLA crops, lineara sign boxes) to `sign-registry.json` codes, glyph first, reporting every label/glyph disagreement and never guessing |
| `site_profiles.py` | Loader and validator for per-site language prior profiles |
| `skeleton.py` | Consonantal skeleton extraction from Linear A transliterations. `SIGN_STATUS` gives the standing of every value beyond Linear B: only AU is resolved, and the rest are proposed or speculative values |
| `types.py` | Domain types for the Linear A pipeline |
| `verb_morphology.py` | Verb-morphology deparser: exposes Semitic roots inside inflected forms |
