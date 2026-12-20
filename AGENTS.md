# kaphtor: agent guide

kaphtor is an open record of Linear A (corpus, signs, lexicon, translations) with a Semitic root database and
query tools for the ancient Near East corpora. Python 3.11+, managed with uv; the query tools run on the standard
library, with optional extras in `pyproject.toml` (`sql`, `fetch`, `render`, `paradigm`, `protocol-c`). The README says
what the record holds; [docs/anatomy.md](docs/anatomy.md) says how it is laid out and named.

## Commands

Run from the repository root.

- Set up: `uv sync --all-groups`, then `uv run --no-sync pre-commit install`
- Gate (everything): `uv run --no-sync kaphtor gate`; `kaphtor gate --list` names each step and whether it is built
- Tests: `PYTHONDONTWRITEBYTECODE=1 uv run --no-sync python -m pytest` (`-m unit` for inline-input tests only)
- Model tests (outside default `testpaths = ["tests"]`):
  - Linear A (`Tests A–M`): `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=models/language-id-kernel uv run --no-sync python -m pytest -q models/language-id-kernel/tests/`
  - Cypro-Minoan (`CM-G/E/O/B/I/H`): `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=models/cypro-minoan-kernel uv run --no-sync python -m pytest -q models/cypro-minoan-kernel/tests/`
  - Cretan Hieroglyphic (`CH-I/L`): `PYTHONDONTWRITEBYTECODE=1 uv run --no-sync python -m pytest -q tests/linear_a/test_cretan_hieroglyphic_kernel.py`
- Check the generated pages: `uv run --no-sync python -m tools.views.build --data data/linear-a --out wiki`
  (`--write` writes them, after a backup)
- Check the census blocks: `uv run --no-sync python -m tools.views.census_doc --data data/linear-a`
- Check the headline counts file: `uv run --no-sync python -m tools.views.stats --data data/linear-a` (`--write`
  rewrites `data/linear-a/stats.json` after any change to the counts)
- Check the README badges: `uv run --no-sync python -m tools.views.badges --data data/linear-a` (`--write` redraws
  `assets/badges/*.svg` and the README's badge block from `stats.json`; run it after `stats --write`)
- Lint the wiki: `uv run --no-sync wiki lint`
- Refresh an index after changing any page's `desc` or adding a file: `uv run --no-sync wiki update <folder>`, for
  the folder and each parent up to the root. Never write an `_index.md` link line by hand: the line is the child
  page's `desc`, and wiki lint fails on any other wording.
- Query an ANE corpus: `python3 tools/ane/<client>.py --help` (the clients are listed in `tools/ane/README.md`)
- Live diff & scratchpad companion (vetting revisions beside the terminal): `uv run --no-sync python -m tools.scratchpad` (auto-tails active transcripts; push notes with `note "Title" "Body"`, append to `scratchpad.md` with `pad --append "..."`, or snapshot uncommitted repo diffs with `git-diff .`)

## Structure

- `data/`: the datasets, each with a datasheet `<name>.md` or a manifest giving its licence (the gate checks it)
- `wiki/`: pages generated from `data/` by `tools/views/`
- `docs/`: rules, methods and corpus guides
- `models/`: deterministic, zero-LLM probabilistic suites (`models/language-id-kernel/` thirteen-test Linear A suite `Tests A–M`; `models/cypro-minoan-kernel/` six-test T3-isolated Cypro-Minoan suite `CM-G/E/O/B/I/H`; `models/cretan-hieroglyphic-kernel/` isolated Cretan Hieroglyphic evaluation suite)
- `tools/`: the `tools` package behind `kaphtor`: `tools/core/` (the shared library), `tools/linear_a/`
  (the Linear A tools and validation scripts), `tools/ane/` (the query clients), `tools/views/` (the page builder),
  `tools/scratchpad/` (the live diff feed and two-way Markdown scratchpad companion), `tools/cli/` (the command); data
  paths in `tools/paths.py`
- `assets/`: Noto Sans Aegean fonts and README artwork
- `skills/`: the two agent skills; `.claude-plugin/`: their Claude Code plugin manifests
- `tests/`: `tests/linear_a/`, `tests/ane/`, `tests/pre_greek/`, `tests/views/`, `tests/fixtures/`, and the repository checks at the top level

## Conventions

- Readings carry their tier and their rivals; the tiers and promotion tests are in
  [docs/confidence.md](docs/confidence.md).
- Cretan Hieroglyphic sign analysis, missing sound-value tracking (`cretan_hieroglyphic_missing_sound_values.json`),
  and tiered readings (`cretan_hieroglyphic_translations.json`) follow
  [docs/cretan-hieroglyphic-guide.md](docs/cretan-hieroglyphic-guide.md) (keep `MANIFEST.json` SHA-256 pins and
  `_index.md` synced after every edit).
- Corpus prose is timeless: no as-of dates, change logs or run logs.
- The project's own readings and notes are attributed to "di Mino".
- Cite a closed source by siglum and page, in your own words.
- A note (`note`, `notes`) breaks into paragraphs at a blank line (`\n\n`); a single newline reads as a space. The
  wiki (`tools/views/markdown.py` `paragraphs`) and linear-a.ai render each paragraph as its own. A long entry
  runs the tablet, the reading, then the scholarship.

## Sign values and lexicon entries

For the Phaistos Disc (`phaistos_disc.json`, `phaistos_disc_sign_map.json`) and Cretan Hieroglyphic
(`cretan_hieroglyphic_sign_values.json`, `cretan_hieroglyphic_lexicon.json`):

- A sign opens with its value (`la_value`, `la_phonetic_value`, `value`), or `unassigned` when none is supported, and
  its `alternates` and `rejected` values follow. A rejected value leaves the count.
- Evidence (`evidence`, `bridge_basis`, `alternates`, `rejected`, `note`) says in words what supports or sinks a value:
  no p-values, ranks out of N, signed scores, L1 or PMI, and no test, gate or model names. Keep the citations (Davis
  2026, Table 9.2, trio 17), the attested words with their counts (ku-re 6x) and plain counts of a script's own signs
  (19 of 19 group-initial).
- The project's own tests are cited as `di Mino (corpus evaluation)` and called "the corpus test" in prose.
- Evidence says what the evidence is, never where in the project's work a value turned up: no audit, lead, probe,
  sweep, battery or campaign, no phase, goal or wave number, and no dated stamp (`P3.2`, `2026-12-12`). A sign,
  lexicon, translation or inscription record of either script that breaks this fails
  `tests/views/test_hieroglyph_wikis.py`.
- No audit fields (`*_audit_*`), extraction provenance, goal blocks or generation stamps, and no file names or tool
  flags in prose: write "not readable" or "not a word", never `unread_words.json` or `role_only`.
- In the CH lexicon `language_family` names one family (`Semitic`, `Hurro-Urartian`, `Egyptian`, `Pre-Greek`, `Sumerian`, `Aegean (Cycladic)`, `Unassigned`).
  Rivals go in `symmetric_rivals`, one key per language, or on the note's `Rival:` line, never in `language_family`
  or a catch-all key such as `Other`.
- CH inscription sequences keep CHIC's sign numbers and its sub-faces as separate faces (`eta1`, `eta2`). A
  non-script motif stands in the sequence as `{!}`, where CHIC's drawing or a later reading places it (`XX 044-{!}-005`
  after Ferrara, Weingarten and Cadogan 2016); `epigraphic_note` says what the motif is, cited to the page.
- `models/cretan-hieroglyphic-kernel/runs/ch-kernel-ledger.json` pins the CH inscriptions and sign values: after
  editing either, rerun the kernel and show its results unchanged before re-pinning.

## Method: compound names

To find names in `data/linear-a/onomasticon.json` that split like DA-MI-NU (ḏā "he of" + MI-NU):

1. Take names of 3+ signs with no reading or no root; split each at every sign boundary and count each part alone
   and inside other words in `corpus.json`.
2. Keep a split when both parts recur, or one part is a known morpheme: DA/DU/DI ḏā/ḏū/ḏī "he of", JA-/I- prefix,
   A- 1cs, -JA hypocoristic, -TE/-TI feminine, or a theonym (A-DU, NA-SI, MI-NU).
3. Rank by the tablet's company (the same list or heading slot as a read compound), twin spellings, and a
   sign-for-sign match in a name catalogue (Gelb AS 21 by name number, Huffmon, NPN, DULAT, Pagan's Ebla names),
   for each part or for the whole name word for word (Ebla i-du na-sa yidu-naḥša for I-DU-NE-SI).
4. Give each part its root and meaning under every parse. The lexicon entry carries the root, its
   `semitic_roots.json` id, one to three spelling analogs and the rivals, never the full reflex set.
5. Read a tail as a title when a source writes name + title (Minaean lwʾtn S¹lmy "the priestess Salmay" for
   TI-MA-RU-WI-TE Tīmar-l(e)wīt). A coda may go unwritten at the join: the r of Tīmar before the l of l(e)wīt.
6. A catalogue's own spelling licenses a sign value: Gelb writes ṭaybatum DA-BA-TUM, so DA writes ṭ in DA-I-PI-TA.
7. Vocalize the reading as spoken, gemination and length restored: Ṭayyibat, not Ṭaybat.
8. Confirm every cited form against its catalogue row or page image, an agent's citations included, before it
   enters the data.

## Boundaries

- **Always:** run the gate before opening a pull request; start a bug fix with a test that reproduces it, and show a
  new test failing before the change that makes it pass.
- **Always gate the tree you commit:** stage new files first (the hooks see only tracked files), and run the gate
  in the checkout the commit comes from. In a worktree, give it its own `.venv` (`uv sync --all-groups`): a `.venv`
  linked from another checkout gates that checkout instead.
- **Never tag or publish a release before CI passes on that commit:** push, wait for the `gate` run on the exact
  sha, then tag it.
- **A folder's datasheet describes every file in it:** when a dataset joins a folder, its `title`, `desc` and body
  change in the same commit.
- **Ask the maintainer first:** before adding a dataset or a dependency, changing a reading's tier, changing an
  expected count or generated page in a test (name the cause), or touching `tools/core/frozen/` (pinned by sha256).
- **Never edit `wiki/` by hand:** change the data or the builder, and rebuild.
- **Never copy copyrighted text:** cite it by siglum and page; a dataset enters `data/` only under a licence that
  allows it, named in its datasheet's `license` key.
- **Never write into `data/` from a test:** use `tmp_path`; `tests/conftest.py` fails the run on any change there.
- **Never weaken a test to pass a run:** fix the code, or show that the expectation is wrong.
- **Never put an absolute or home-folder path in the tree:** use `tools/paths.py`, or `KAPHTOR_DATA` for data kept
  elsewhere (a pre-commit hook rejects such paths).
- **Never break the T3 anti-circularity firewall:** Linear A tests never read `lexicon.json`, `translations.json`,
  `onomasticon.json`, or Cypro-Minoan datasets; Cypro-Minoan tests never read `data/linear-a/` or
  `models/language-id-kernel/`.
- **Never let a reading skip a tier:** it rises one tier at a time, by that tier's test.

## Troubleshooting

- A command prints `stopped: <file> is not in this checkout` and exits 2: that dataset is not shipped or not yet
  added; its corpus guide in `docs/corpora/` says where it comes from, and `KAPHTOR_DATA` points the tools at
  another folder.
- A data file begins `version https://git-lfs`: it is a Git LFS pointer. Install Git LFS, then `git lfs pull`.
- `wiki` is not found: run `uv sync --all-groups` (it comes with the `lint` group) and call it through `uv run`.
- The `maintainer` tests skip: they need data that is not shipped.
