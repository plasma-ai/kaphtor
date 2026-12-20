# tools/linear_a/validation

Checks on the method and the data. Each is a command: run it from the repository root with `--help`. `--save` runs go
through `tools/core/run_saver.py`, so `ventris_runs.py` lists them.

| Script | Checks |
|---|---|
| `null_model_audit.py` | Permutation nulls for the skeleton matcher and its lenses |
| `root_match_phase0.py` | The Shoresh gold set and baselines; its `gold*` and `baseline*` commands write fixtures |
| `shoresh_v2_checks.py` | Shoresh v2 pre-gold validation: A8 Null-T calibration, A9 five-family planted power, and bounded-vs-exhaustive retrieval exactness (`docs/shoresh-v2-preregistration.md`) |
| `meaning_shuffle.py` | The meaning-shuffle test; refused without its signed pre-registration (`--prereg`) |
| `meaning_shuffle_power.py` | The meaning-shuffle test's calibration and power, on fabricated and planted words only; writes `--out` |
| `hattic_layer_null.py` | The chance rate of the classifier's Hattic layer (`ventris_propagate.py --hattic`): the words Hattic wins against the same keys with their consonants dealt out again; prints only |
| `d7_structural_controls.py` | D7's controls (`docs/d7-structural-preregistration.md`): S1 and S3 on the rival languages' own texts, none shipped; writes `--out` |
| `d7_s3_linear_a.py` | D7's S3 on Linear A (`docs/d7-structural-result.md`); writes `--out` |
| `paradigm_b.py` | The frozen paradigm B test, verified against its hashes, its numbers reproduced |
| `protocol_c.py` | Protocol C's C0 and C1 record, verified against its hashes, its C1 checks rerun |
| `blind_corpus_test.py` | Readings of untranslated inscriptions with the lexicon locked |
| `hapax_analysis.py` | The forms attested once |
| `db_composition_audit.py` | The make-up of the comparison databases |
| `guttural_audit.py`, `guttural_compression_analysis.py` | Whether guttural matches inflate the scores |
| `check_unread_words.py` | Drift between `unread_words.json` and the corpus; writes nothing |
| `check_scribes.py` | The corpus scribe fields (`scribe`, `scribe_doubt`, `scribe_part`, `scribe_also`, `scribe_gorila`) against `scribes.json`: a label without an entry, an entry no record carries, doubt written into a label, a second scribe that is malformed or repeats the first; writes nothing |
| `check_unread_signs.py` | Drift between `unread_signs.json` and the corpus; `--rank` lists the signs by the untranslated records each one alone leaves unread; writes nothing |
| `check_linear_b_onomasticon.py` | Integrity, MANIFEST SHA-256 pins, controlled vocabularies, override provenance, Linear A ↔ Linear B firewall rules, and the absence of the authority fields that would carry closed-source prose (glosses, summaries, classifications) on `data/share-alike/linear-b/linear_b_onomasticon.json`; writes nothing |
