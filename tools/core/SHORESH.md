# Shoresh: active v2 engine & shared internal helper ids

The active Shoresh engine is **Shoresh v2** (`tools/core/shoresh_v2/`, CLI `tools/linear_a/shoresh_v2.py`, checks `tools/linear_a/validation/shoresh_v2_checks.py`, spec [docs/shoresh-v2-preregistration.md](../../docs/shoresh-v2-preregistration.md)), supporting both Linear A (`LA`) and Cretan Hieroglyphic (`CH`).

The standalone v1 CLI (`tools/linear_a/root_match.py`), its validation script (`root_match_checks.py`), and addenda (`shoresh_cv.py`, `shoresh_kernel_bridge.py`) have been retired. Internal library modules (`root_match.py`, `root_index.py`, `competitors.py`, `semantic_gate.py`, `shoresh_nulls.py`) remain in `tools/core/` strictly as shared helpers for `sign_audit_core.py`, `semitic_roots_lookup.py`, `cognate_search.py`, `ventris_propagate.py`, and `shoresh_v2`. The table below glosses the historical § and A ids still cited in comments inside those shared helper modules.

## Sections

| Id | Fixes |
|---|---|
| §0 | Why the engine reports calibrated p-values rather than raw distances |
| §1 | The statistic d\*(w): the minimum over root clusters, skeleton variants and keys of `weighted_levenshtein` (guttural-transparent, `SEMITIC_DISTANCES`) plus the variant's penalty. The verb and historical lenses stay out of d\*; onomastic clusters are out unless `--names` |
| §2 | Three decoy families per word, N = 1,000 each, seeded per word: A, sign shuffle; B, matched fabrication; C, sign-value permutation. p\_F = (1 + #{decoys with d\* ≤ d\*(w)}) / (1 + N\_F); the verdict uses p\_max over the families. Also the competitor null (Luwian, Egyptian, Hurrian, Hattic) |
| §3 | Verdicts, first rule that applies: `UNINFORMATIVE` (≤ 2 consonants, or more than 90% of family-B decoys at d\* ≤ 0.3), `NO_SIGNAL` (p\_max ≥ 0.05), `CONVERGENT` (p\_max < 0.01, semantic fit, POS where a verbal parse is used, every competitor p\_max ≥ 0.05), else `PHONOLOGICAL_ONLY`. Report-only |
| §3.1 | The semantic gate fails closed: an unknown context is "no semantic evidence" and can never be `CONVERGENT` |
| §3.2 | A verbal-template parse counts only if the matched lexeme is a verb or participle |
| §4 | Success criteria on the gold set (positives, negatives, controls): recovery, discrimination, control false positives, calibration, real minus shuffled, speed |
| §5 | The baseline of the earlier matcher, measured before Shoresh |
| §6 | The amendments below |
| §7.1 | What goes stale on a data change; every report stamped with the sha256 of the inputs it read (word list, index, corpus) |
| §7.3 | `build_root_index.py --diff`, read-only: record diff, key diff, the impact set (words whose d\* can change) and an impact preview |
| §7.4 | Recalibration after a rebuild: the gold run, `--calibrate`, not built |
| §7.7 | Long runs read a frozen copy of the data, not the live files |
| §8 | What the index holds, and how a lexeme joins a cluster: by `fk`, or by an exact sound link with gloss overlap |

## Amendments

| Id | Fixes |
|---|---|
| A1 | A word with fewer than 100 distinct sign orders reports family A as an order check, outside p\_max |
| A2 | The primary result is Linear A real-minus-shuffled minus Linear B real-minus-shuffled, with a bootstrap 95% lower bound above 0 |
| A3 | Family B is position-matched: initial, medial and final signs drawn from their own distributions, same sign count and skeleton length, OCP kept, never a corpus word |
| A4 | The primary key set leaves out a fixed list of index records (roots added to fit the corpus, and records with no Semitic-branch reflex); the full index is the secondary result |
| A5 | The gold set uses informative rows only (≥ 3 consonants); a word with an undecomposed sign is excluded with its reason, never shortened |
| A6 | Ranks are expected ranks under random tie-breaking; hit@5 and MRR are non-inferiority tests against the baseline |
| A7 | Discrimination is a paired bootstrap of the AUC difference against the baseline |
| A8 | Calibration is checked on 1,000 held-out family-B draws with randomised tie-breaking: KS at α = 0.01, share below 0.05 in [0.035, 0.065] |
| A9 | Planted-signal power: 200 Semitic roots spelled in Linear A orthography and queried like corpus words; a length bucket below 0.5 power is labelled underpowered |
| A10 | The semantic gate is part of the statistic: d\*\_sem over clusters whose meaning fits the context, computed the same way for every decoy |
| A11 | Shoresh's own distance table (`SEMITIC_DISTANCES` plus k ↔ ḫ at 0.3); every reading of a polyphonic sign is queried; the lenses stay out of d\* |
| A12 | d\* is taken over keys retrieved within one class edit, checked against an exhaustive search; branch breadth is reported, never scored |
| A13 | The gold set and baseline in use, with lexicon spellings aliased to corpus signs: `tests/fixtures/root_match_gold.v3.json` and `root_match_baseline.v3.json`, shipped as deposited |
| A14 | How planted words are spelled and chosen for A9; how A12 breadth is counted; gold-set words are never queried outside the gold run |
| A15 | The competitor null's keys, name exclusions, tables and statistic, and competitor power both ways |
| A16 | Tokenisation one letter at a time; ties compared on a 1e-9 grid; family A and C edge cases; the gold guard by name or reading |
| A17 | The OCP kept only if the real word keeps it; the A4 list read, never recomputed; an empty family enters p\_max at 1; at most 8 readings, primary first; root clusters only |
| A18 | The semantic gate's context (adjacent logogram by its conventional identification, then document type), the logogram and document maps, and the frozen domain tagger |
| A19 | Adjacency skips line breaks and dividers; spelling variants and fused logograms; controls scored under their positive's context |
| A20 | ZU reads ṯ, z, ḏ or ẓ, primary first (A11 polyphony); family B keeps a word's number of readings, not of polyphonic slots; over A17's cap of 8, the readings fewest steps down the signs' options are kept, ties broken by sign and never by place; `--conventional-values` is a report-only sensitivity run on Linear B values, outside the statistic, whose gold guard also holds back a spelling that reads as a gold word by Linear B values |
| A21 | ZU writes ṯ, ḏ and ẓ before every vowel (`FULL_SERIES`): A9's speller and the power study's Semitic plants write them with ZU; a competitor's plants are spelled without those rows (`competitor_series`); the sound laws' inventory is the Linear B grid's 13 consonants with ṯ, ḏ and ẓ |
| A23 | Hattic, a fourth competitor on A15's terms (`hattic_roots.json`, `HATTIC_DISTANCES`); divine epithets and ethnics count as names for every competitor; `CONVERGENT` needs all four at p\_max ≥ 0.05, and A9 reports the share of Semitic plants any competitor rejects |

## Other ids

| Id | Fixes |
|---|---|
| D14 | Shared helper k ↔ ḫ at 0.3 (A11), added to each competitor's table on the letters its file writes the velar fricative with: ḫ for Egyptian and Hattic, ḫ and h for Luwian and Hurrian (`competitors.table`) |
| L6 | The earlier competing-language test (`null_model_audit.py`), whose key extraction, defaults and guttural transparency the competitor helper keeps |
| v2 | Active Shoresh v2 directional Aegean-CV scribal-convention engine (`tools/core/shoresh_v2/`, CLI `tools/linear_a/shoresh_v2.py`, checks `tools/linear_a/validation/shoresh_v2_checks.py`, spec [shoresh-v2-preregistration.md](../../docs/shoresh-v2-preregistration.md)): lossless `LA`/`CH` sign parsing, normalized forward DP (`Z ≤ 1.0`), exact abjad vowel marginalization, `SCHEMA_VERSION = 2` stratified five-family index (`root_index_cv.v1.sqlite`), direct five-family margins, coherent Null G / T / V calibration, monotonic verdicts (`CONTEXT_SUPPORTED`, `FAMILY_DISCRIMINATING`, `SYLLABIC_SIGNAL`, `SHORT_CONTEXT_RESCUE`, `LOW_POWER`, `NO_EXCESS_FIT`, `INSUFFICIENT_DATA`), and fail-closed union gold guard |
