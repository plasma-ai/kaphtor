# tools/linear_a

The Linear A command-line tools. Each reads its data from `data/linear-a/` (contact lexica from `data/contact/`,
roots from `data/semitic-roots/`) through `tools/paths.py`; a tool whose dataset is not in the checkout names the file
it looked for and exits 2. Outputs, caches and saved runs go to `--out` or the user cache,
`$XDG_CACHE_HOME/kaphtor/` (else `~/.cache/kaphtor/`), never into the repository.

## Lookups

| Script | Purpose | Reads |
|---|---|---|
| `aegean_unicode_lookup.py` | Linear A and Linear B signs by value, token, codepoint or glyph; Linear A signs with no codepoint | `sign-registry.json`, `sigla-sign-map.json`, `linear-b-sign-map.json`; `linear_b_unicode_token_overlay.json` when present (not shipped yet) |
| `cm_query.py` | DAMOS-style read-only query CLI across the shipped Cypro-Minoan analytical layers (`status`, `lexicon`, `onomasticon`, `translation`, `token`, `grammar`, `values`, `grid`, `search`; `--json`); `unread` stops with exit 2 on public checkouts because `unread_words.json` is T5-withheld | `data/ane/cypro-minoan/catalogue.json`, `translations.json`, `lexicon.json`, `onomasticon.json`, `grammar_hypotheses.json`, `grid.json` |
| `comparative_corpus.py` | The comparative Aegean and Near Eastern corpora: list, stats, search | `comparative_corpora/manifest.json` (not shipped yet) |
| `cretan_hieroglyphic_lookup.py` | Cretan Hieroglyphic signs, Linear A correspondences, Anatolian Hieroglyph (`AH_TARGET`) and Phaistos Disc/Egyptian comparanda, 52-value Linear A syllabary coverage (`--missing-sounds`), Civitillo 8-class support filter (`--support`), seal/clay role filter (`--seal-filter`), and INSCRIBE 3D metrology audit (`--3d-audit`) | `cretan-hieroglyphic/` (optional `cretan_hieroglyphic_objects.json` fallback) |
| `cypro_minoan_lookup.py` | The Cypro-Minoan catalogue: one text by siglum, ## number, museum or object number, with its date on Valério's chronology, the statements set against the lead, its script and subcorpus, and di Mino's reading word by word where the text is translated, the texts by site and object type codes with each text's period, and the counts; no transcription ships beyond the sign groups of the words read, and a statement in its source's own words shows as a pointer to the page | `data/ane/cypro-minoan/catalogue.json`, `translations.json` |
| `egyptian_lookup.py` | The Egyptian contact lexicon by transliteration, root, hieroglyph or Gardiner number | `egyptian_roots.json`; `data/contact/egyptian_lexicon.jsonl` (not shipped yet) |
| `eteocretan_lookup.py` | The Eteocretan inscriptions and words, with the forged Psychro stone kept apart, and the Linear A lexicon entries that share a word's root | `eteocretan_inscriptions.json`, `eteocretan_word_analysis.json`, `lexicon.json` |
| `eteocypriot_query.py` | Read-only query CLI over the Eteocypriot parts of *IG* XV 1 (`status`, `document`, `bilinguals`, `search`, `token`, `tokens --suffix`, `cm-links`; `--json`), with glued `<lb/>` boundary restoration and Cypro-Minoan comparanda cross-links | `data/ane/ig-xv-1-cypriot/records.jsonl`, `data/ane/cypro-minoan/lexicon.json`, `grammar_hypotheses.json` |
| `inscription_dating_lookup.py` | Inscription dates: by period, certainty, status or basis, or the inscriptions that write a given form | `inscription_dating_metadata.json` (not shipped yet), `corpus.json` |
| `linear_b_query.py` | Full DAMOS Linear B inscription query CLI (`status`, `inscription`, `document`, `search`, `context`, `site`, `series`, `scribe`/`hand`, `word`/`gloss`, `ideogram`, `token`, `tokens`, `domain`—with fuzzy ID resolution, subscript/underdot normalization, and filters) plus the firewalled Linear B onomasticon control layer (`onomasticon` incl. `--compared-form`, `onomasticon-analyze`, `onomasticon-firth` incl. `--kn-regions`; comparison validator in `linear_b_comparisons.py`) | `data/share-alike/linear-b/linear_b_documents.jsonl`, `linear_b_onomasticon.json`, `linear_b_tokens.jsonl`; `semitic_roots.json`, `data/contact/`, rival `*_roots.json`, `data/share-alike/greek/lsj_lb_keys.jsonl` + `lsj_glosses.jsonl`; optional `LINEAR_B_CORPUS_DIR` |
| `lq.py` | DuckDB SQL over the data: raw queries, and `word`, `root`, `inscription`, `site`, `xref`, `field`, `tier`, `stats`, `audit`, `unread`, `scribe` (the scribes with their record counts, or one scribe's records and the words they share), and `lb-overlap` (read-only Linear A ↔ Linear B onomasticon overlaps via `linear_b_onomasticon`, plus `linear_b_documents` and `linear_b_tokens` SQL views). A view whose file is not in the checkout is left out, and a query that uses it names the file. Needs the `sql` extra | `lexicon.json`, `onomasticon.json`, `corpus.json`, `translations.json`, `unread_words.json`, `sign_values.json`, `semitic_roots.json`, `data/contact/`, `data/share-alike/linear-b/` (`linear_b_onomasticon.json`, `linear_b_documents.jsonl`, `linear_b_tokens.jsonl`) |
| `onomasticon_lookup.py` | The corpus onomasticon: one token, or entries by affiliation, type or provenance, and its counts | `onomasticon.json` |
| `phaistos_disc_lookup.py` | The Phaistos Disc: signs, groups, sides, patterns, positions, neighbours | `phaistos_disc.json`, `phaistos_disc_sign_map.json` |
| `semitic_roots_lookup.py` | Whether a root is already in `semitic_roots.json`, or one close to it: give a root or headword (`ʔ-s-d`, `'*ʔasad-'`, `knš`) and get the records whose keys match it exactly, share its consonant classes (ś/š/s, ḳ/k/g, ḥ/ḫ/ʿ), or are one consonant off, each ranked by a distance over the actual radicals; `--meaning lion` adds the records whose meaning has the word (`--glosses`: the reflexes' glosses too), `--json` for the full rows. Build the index first (`build_root_index.py --allow-missing`) | the root index |
| `sign_lookup.py` | One sign by AB number, phonetic value or codepoint, with each reading's status, polyphony and evolution | `sign-registry.json` |

## Search and analysis

| Script | Purpose | Reads |
|---|---|---|
| `analyze.py` | One inscription or a batch through skeleton, lexicon and cognate analysis; `--mode unknowns` lists frequent words with no lexicon entry | as `cognate_search.py` |
| `ch_allograph_vector_test.py` | Cretan Hieroglyphic media-shift allograph vector auditor: Seal → Clay LOO paleographic shift validation, mandatory same-document co-occurrence veto, and exact Hong (2013) Poisson-binomial null (`--pair`, `--top`, `--min-count`, `--json`) | `cretan-hieroglyphic/cretan_hieroglyphic_inscriptions.json` (optional `cretan_hieroglyphic_objects.json`) |
| `ch_seal_sna.py` | Cretan Hieroglyphic seal SNA & semiotic tests: Santamaría (2025) multi-feature prism similarity network, Ferrara & Weingarten (2022) directional formula-implication matrix, and Civitillo (2023) all-formula personalizer-compensation Fisher exact test (`--min-weight`, `--json`) | `cretan-hieroglyphic/cretan_hieroglyphic_inscriptions.json` (optional `cretan_hieroglyphic_objects.json`) |
| `cognate_search.py` | Semitic and contact-language cognates for a word, a skeleton or a root (`--reverse`, which gives each corpus word's lexicon reading). A root header's alternates are read one by one; the forms in a root's language cells are matched through the root index (`build_root_index.py --allow-missing`; `--no-reflexes` leaves them out); a cache built from another roots file is not read | `corpus.json`, `lexicon.json`, `semitic_roots.json`, `data/contact/`, `luwian_roots.json`, `egyptian_roots.json`; when present, `compound_morphemes.json`, `verb_templates.json` and `data/ane/arabian_onomasticon.jsonl` (not shipped yet), else a lashon-ha-kretan checkout's corpus and roots (`LASHON_HA_KRETAN_DIR`) |
| `context_search.py` | Where a word, syllabic pattern or root occurs, with co-occurrence | as `cognate_search.py` |
| `hypothesis_test.py` | Cross-validated decode candidates tested against site, slot and neighbour evidence, with an optional null model | saved runs, `lexicon.json`, `corpus.json`, `linear-a-phrase-grammar/` |
| `logogram_analyzer.py` | Fifteen-section analysis of one logogram, or an audit of all | `sign_values.json`, `sign-registry.json`, `corpus.json`, `lexicon.json`; `site_language_profiles.json` when present (not shipped yet) |
| `build_root_index.py` | Builds, checks or diffs Shoresh's root index in the user cache (`CACHE/root_index.sqlite`). Five of the eleven contact lexica it reads ship, so build with `--allow-missing` | `semitic_roots.json`, `data/contact/` |
| `build_sigla_db.py` | Decodes SigLA's own database file into `sigla_db.json`, matching each document to its corpus.json record; `--dry-run` reports and writes nothing, and the old file is backed up to `tools.paths.BACKUPS` first | `sigla/database.js`, `sigla/corpus_key_overrides.json`, `corpus.json` |
| `build_sign_positions.py` | Builds the sign-position model in the user cache (`CACHE/linear-a/sign_positions.jsonl`, or `--out`): one row per sign, keyed record/token/sign, with its registry codes, damage, glyph and SigLA's reading of the same place with its match class; `--report` writes the corpus-against-SigLA disagreement report to a new file; `--dry-run` writes no data, and the old files are backed up to `tools.paths.BACKUPS` first | `corpus.json`, `sigla_db.json`, `sign-registry.json`, `sign_crosswalk_overrides.json` |
| `shoresh_v2.py` | Shoresh v2 (`docs/shoresh-v2-preregistration.md`): directional Aegean-CV scribal-convention scorer (`LA` and `CH`) reporting information gain `I_F` (bits), direct five-family margins `M_F`, Null G / T / V calibration, Viterbi scribal traces (`--explain`), and root-matched semantic gating. `--build-index` writes `CACHE/root_index_cv.v1.sqlite`. Refuses gold-set words before loading SQLite (exit 3) | `CACHE/root_index_cv.v1.sqlite` (built from `semitic_roots.json`, `data/contact/`, and the four competitor `*_roots.json`), `tests/fixtures/root_match_gold.v3.json`, `corpus.json` |
| `sign_audit.py` | Seven-plane zero-LLM sign auditor & unread-sign narrower (`calibrate`, `audit-proposed`, `narrow-unread`, `sign`): strict-LB LOSO Shoresh CV sweep + 4-rival margins + Family C null, Kernel I/B morphology delta, minimal-pair alternation frames, LB ROC ideogram score, Kernel K Corazza fractions, and optional ANE DuckDB corroboration; never reads `lexicon.json`, `translations.json`, or `onomasticon.json` during scoring | the root index, `corpus.json`, `sigla_db.json`, `sign-registry.json`, `sign_values.json`, `unread_signs.json`, `missing_sound_map.json`, 4 rival root files, shipped `data/ane/` and `data/share-alike/linear-b/`; optional `--skill-dir` and `--ane-dir`; writes to `--out` or `CACHE/linear-a/sign-audit/` |
| `sign_proposer.py` | Ranked candidate CV values for an undeciphered sign; `--reflexes` also scores against a root header's other alternates and the forms in every Semitic language cell (root index) | `sign-registry.json`, `sign_values.json`, `corpus.json`, `missing_sound_map.json` (`--polyvalent`); `sign-evolution-map.json`, `rejected_sign_values.json` (not shipped yet) |
| `ventris_decode.py` | The Ventris Engine: statistics, grid, propagation, paradigms, ideograms, toponyms | `sign_values.json`, `corpus.json`, `lexicon.json`, `semitic_roots.json`, `morphemes.json` |
| `ventris_propagate.py` | Constraint propagation of sign values across the corpus; `--hattic` scores Hattic as one more rival language, with the keys and sound table of the Shoresh competitor arm | as `ventris_decode.py`; `hattic_roots.json` with `--hattic` |
| `ventris_runs.py` | Saved Ventris Engine runs: list, show, compare two, export one | the run cache, `CACHE/linear-a/runs/` |

`analysis/` holds the engine's phases, each also a command: `ventris_stats.py`, `ventris_grid.py`,
`ventris_paradigms.py`, `ventris_ideograms.py`, `ventris_toponyms.py`, `ventris_morphology.py`, and
`affix_doublet_miner.py`. Beside them: sign and spelling statistics (`sign_analysis.py`, `slot_grammar.py`,
`orthographic_audit.py`, `series_minimal_pairs.py`, minimal pairs between consonant series against a slot-matched
permutation null), the fraction signs (`fraction_arithmetic.py`), language-layer sweeps
(`luwian_detector.py`, `wy_isogloss_sweep.py`, `branch_distribution.py`, `amorite_grammar_sweep.py`,
`amorite_template_match.py`, `gordon_morphology_overlay.py`, `morphology_sign_constraints.py`), the Linear B name
bridge (`lb_onomastic_bridge.py`), and `lb_roc_calibration.py`, which writes the thresholds
`logogram_analyzer.py --calibrated` reads (pass `--output data/linear-a/lb_calibration_thresholds.json` to
install a run; the file it replaces is backed up first). By default outputs go to the user cache, not `data/`.

`validation/` holds `null_model_audit.py` (permutation nulls for the skeleton matcher and its lenses),
`root_match_phase0.py` (the Shoresh gold set and baselines; its `gold*` and `baseline*` commands write fixtures),
`shoresh_v2_checks.py` (Shoresh v2 A8 calibration, A9 five-family planted power and bounded-vs-exhaustive retrieval exactness), the database and guttural audits (`db_composition_audit.py`,
`guttural_audit.py`, `guttural_compression_analysis.py`), `hapax_analysis.py`, `blind_corpus_test.py`,
`meaning_shuffle.py` (the meaning-shuffle test, refused without its signed pre-registration, `--prereg`),
`meaning_shuffle_power.py` (that test's calibration and power on fabricated and planted words; writes `--out`),
`hattic_layer_null.py` (the chance rate of the classifier's Hattic layer against scrambled keys; prints only),
`d7_structural_controls.py` and `d7_s3_linear_a.py` (D7's controls and its S3 on Linear A; each writes `--out`),
`paradigm_b.py` (verifies the frozen paradigm B test against its hashes and reproduces its numbers),
`protocol_c.py` (verifies Protocol C's C0 and C1 record against its hashes and reruns its C1 checks), and
`check_unread_words.py`, which reports drift between `unread_words.json` and the corpus and writes nothing,
`check_scribes.py`, which checks the corpus scribe fields against `scribes.json` and writes nothing, and
`check_linear_b_onomasticon.py`, which verifies `data/share-alike/linear-b/` integrity, MANIFEST SHA-256 pins, Linear A ↔ Linear B firewall rules, and the absence of the authority fields that would carry closed-source prose.
`--save` runs go through `tools/core/run_saver.py`, so `ventris_runs.py` lists them.

`review/` holds the human-review pages, built from a JSON spec into the user cache (`CACHE/review/`):
`break_check.py` (each attestation's edges against SigLA's drawing and word division) and `word_in_context.py`
(a word in every inscription that carries it), on the shared `review_core.py`; examples in `docs/human-review/`.

## What the tests show

Distance matches at d ≤ 0.3–0.5 are saturated: at budget 0.3 with guttural transparency the Semitic skeleton
database matches about 90% of any consonant sequence. A match count or match rate at those thresholds is evidence for
no language, and the ranking tools (`cognate_search.py`, `sign_proposer.py`, the Ventris Engine, `luwian_detector.py`,
`branch_distribution.py`, the Amorite sweeps) give rankings, not tests.

- `blind_corpus_test.py`: pre-registered 2026-07-06, and failed (z = −0.72 against the sign-value permutation null).
  Its threshold sweep is post hoc.
- `null_model_audit.py`: diagnostic only. Its p is a normal approximation, its `significant` and `bonferroni` flags
  ignore the saturation, and pooling consonants breaks real phonotactics, which favours any real word list.
- `lb_onomastic_bridge.py`: whether Linear A names, read with Linear B values, recur in the Linear B archives. It tests
  the values and the names Crete shared, not the language. The syllable-shuffle null is lenient: report the
  position-matched null and exact match first.
- `shoresh_v2.py` (Shoresh v2): pre-gold calibrated across all five families (`docs/shoresh-v2-preregistration.md`; no
  gold run). Per-word p-values are uncorrected across words, default readings include proposed values beyond Linear B
  (use `--conventional-values` for Linear B values alone), and `ba_attested` keeps vocalized Proto-Luwian
  (`reconstructed` provenance) beside attested Semitic/Hurrian/Hattic and abjad Egyptian.
- `meaning_shuffle.py`: the pre-registration is unsigned and the test has not run. The registered values include
  proposed sign values, so `--conventional-values` (Linear B values only) is the check that no proposed value carries
  the result.
- `logogram_analyzer.py`: complementary distribution is a left-tail Fisher test per full form, uncorrected. Tablets are
  not independent, and site and genre confound it.
- `paradigm_b.py`: verifies and reproduces the paradigm B test (`docs/paradigm-b-preregistration.md`). Its calibration
  gate failed, so it gives no probability for any language (`docs/paradigm-b-result.md`).
- `protocol_c.py`: verifies Protocol C's record (`docs/protocol-c-preregistration.md`) and reruns its C1 checks. The
  protocol is signed and its six blind inventories are built, but nothing has been rendered or scored, so it gives no
  result for any language.
- Rankings, not tests: `hypothesis_test.py` (a per-candidate p < 0.05 gate with no correction, and a neighbour axis
  that counts the project's own CONFIRMED and PROBABLE readings) and `analysis/wy_isogloss_sweep.py` (run in the
  saturated band, uncorrected across its cells).

## Images, fetches and renders

| Script | Purpose | Reads, writes |
|---|---|---|
| `fetch_lgpn.py` | Lexicon of Greek Personal Names lookups, cached | network; `CACHE/lgpn/` |
| `fetch_sedra.py` | Sedra's weekly release (CC BY-NC 4.0, not shipped), checked against its manifest, made into a Syriac lexicon and a data overlay for a root index of your own; rows carry Sedra's etymologies, and the lexemes ruled loans in `sedra_loans.json` have the domain `loan` | network; `CACHE/sedra/<release>/` |
| `fetch_sigla_drawings.py` | Mirrors the SigLA drawings named in the corpus. Needs the `fetch` extra | `corpus.json`; `CACHE/sigla/` |
| `inscription_image.py` | An inscription's photographs and facsimiles: list, open, copy, or a contact sheet, from a checkout of the image archive | `inscription_image_files.json`, `corpus.json`, `LASHON_HA_KRETAN_DIR`; `CACHE/linear-a/` |
| `render_sign_acrophony.py` | The CH → Linear A → Linear B → Semitic acrophony table | `sign-registry.json`, `cretan-hieroglyphic/`; `sign_acrophony_lineage.json` (not shipped yet); `--out` |
| `render_sign_chart.py` | Linear A glyph charts and the sign table. Needs the `render` extra | `sign_values.json`, `sign-registry.json`; `--out` |

Run one from the repository root, for example `uv run tools/linear_a/eteocretan_lookup.py --stats`.
