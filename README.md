<h1 align="center">
  <img src="assets/banner.png" width="100%"
       alt="kaphtor: an open record of Linear A, and a toolkit for comparative Semitics. Four Linear A tablets glow on a black ground beside the libation formula in Linear A script.">
</h1>

<p align="center">
<!-- BEGIN kaphtor:badges -->
  <a href="wiki/linear-a/inscriptions/_index.md"><img alt="corpus: 1,719 records" src="assets/badges/corpus.svg"></a>
  <a href="wiki/linear-a/inscriptions/_index.md"><img alt="translations: 592" src="assets/badges/translations.svg"></a>
  <a href="wiki/linear-a/words/_index.md"><img alt="lexicon: 805 entries" src="assets/badges/lexicon.svg"></a>
  <a href="wiki/linear-a/words/_index.md"><img alt="names: 398" src="assets/badges/names.svg"></a>
  <a href="wiki/semitic-roots/_index.md"><img alt="Semitic roots: 5,193" src="assets/badges/semitic-roots.svg"></a>
  <a href="wiki/linear-a/signs/_index.md"><img alt="sign values: 43" src="assets/badges/sign-values.svg"></a>
  <a href="wiki/aegean/cretan-hieroglyphic/lexicon_index.md"><img alt="CH lexicon: 309 entries" src="assets/badges/ch-lexicon.svg"></a>
  <br>
  <a href="https://github.com/plasma-ai/kaphtor/actions/workflows/gate.yml"><img alt="gate" src="https://github.com/plasma-ai/kaphtor/actions/workflows/gate.yml/badge.svg"></a>
  <a href="LICENSE"><img alt="code: Apache-2.0" src="assets/badges/code.svg"></a>
  <a href="LICENSE-CC-BY-4.0"><img alt="data: CC BY 4.0" src="assets/badges/data.svg"></a>
  <a href="https://doi.org/10.5281/zenodo.24375016"><img alt="DOI: 10.5281/zenodo.24375016" src="assets/badges/doi.svg"></a>
<!-- END kaphtor:badges -->
</p>

**An open record of Linear A, and a toolkit for comparative Semitics.** The name is Caphtor (כַּפְתּוֹר), the Hebrew
Bible's name for Crete.

kaphtor holds a reconciled record of the Linear A inscriptions, proposed readings for their words and signs, and tools
for testing those readings against the corpus. Beside it sit a database of Semitic roots and query tools for the
corpora of the ancient Near East.

Browse an inscription, trace a proposed reading to its evidence, or run the comparative tools on your own questions.
The datasets and tools work independently of the proposed decipherment.

**Explore it live at [linear-a.ai](https://linear-a.ai/):** the Linear A Lexicon, an interactive dictionary of Minoan
built from this repository, where every word, name and Semitic root opens with its cognates, citations, and commentary.
Design by [Maxim Kuznetsov](https://github.com/mkuznetsov_plasma) and
[Vittorio Retrivi](https://github.com/vretrivi_plasma).

Programmatic read-only access—18 REST endpoints at
`api.linear-a.ai/v1`, an MCP server at `mcp.linear-a.ai/mcp`, and live probabilistic language-ID endpoints—is documented in
[the Lexicon API](docs/lexicon-api.md).

The case for the readings is set out in [Opening Linear A](https://plasma.ai/research/linear-a) and in
[*Ya Diktu*](https://www.minoanmystery.org/linear-a/ya-diktu-grammar-tom-di-mino.pdf) (v2.7,
[10.5281/zenodo.24841119](https://doi.org/10.5281/zenodo.24841119); all versions
[10.5281/zenodo.21903481](https://doi.org/10.5281/zenodo.21903481)), the grammar of the peak
sanctuary libation formula.

**Statistical verification:** The shipped thirteen-test probabilistic suite
([models/language-id-kernel/README.md](models/language-id-kernel/README.md)) and five-command adversarial workbench
([ferrara-vetting-guide.md](models/language-id-kernel/ferrara-vetting-guide.md)) evaluate Linear A under strict agreed
Linear B sign values alone, calibrated on Mycenaean Linear B → Greek. Unanchored form-only matching—both bulk
consonant-skeleton lookup ([docs/shoresh-v2-preregistration.md](docs/shoresh-v2-preregistration.md) §1) and whole-corpus CV
word-shape models (Tests A & B)—is logged as null, and unsupervised bound-affix morphology (Test I) remains
inconclusive under Linear A's `409/505` (`81.0%`) strict-sample hapax rate. The case for Semitic rests mainly on the
meaning-locked anchors of Test D, with the dictionary, accounting and transfer comparisons (Tests J, K and M) in support;
Test L measures how well those results hold when sign values are corrupted or dropped.

> I opened this record so that anyone can test the decipherment, inscription by inscription and root by root. Every
> reading stands beside its evidence, its tier and its rivals.
>
> —Tom di Mino

## Start here: the libation formula

The fullest copy of the peak sanctuary prayer runs in two lines around the four faces of a stone libation table from
Mount Iouktas, IO Za 2. Brackets mark the signs GORILA restores from the parallel copies.

> A-TA-I-\*301-WA-JA · JA-DI-KI-TU · JA-SA-SA-RA-\[ME\] · \[U-NA-KA-NA\]-SI · I-PI-NA-MA · SI-RU-TE ·
> TA-NA-RA-TE-U-TI-NU · I-DA-\[?\]
>
> *I make myself a dwelling—O Diqqitu!—in righteousness. So, behold my gathering in the presence of sacred song. May
> you be favorable toward us.*

[Read it word by word](wiki/linear-a/inscriptions/IO/IOZa/IOZa2.md): each word links to its reading, its tier and
every inscription where it recurs.

## Getting started

- **Read an inscription:** [IO Za 2](wiki/linear-a/inscriptions/IO/IOZa/IOZa2.md), or browse
  [all inscriptions](wiki/linear-a/inscriptions/_index.md) by site and GORILA series.
- **Look up a word:** [KU-RO, "total"](wiki/linear-a/words/K/KU_RO.md), or browse [all words](wiki/linear-a/words/_index.md)
  by first sign. The forms that open with an unvalued sign are under `star/`.
- **Look up a Semitic root:** [\*kanVs- "to gather, assemble"](wiki/semitic-roots/k/2763_to_gather_assemble.md), or
  browse [all roots](wiki/semitic-roots/_index.md) by first radical.
- **Learn how the corpus is organized:** [docs/anatomy.md](docs/anatomy.md).
- **Run a query:** [Run your first query](#run-your-first-query).
- **Contribute a reading, a rival analysis, a source or a correction:** [CONTRIBUTING.md](CONTRIBUTING.md).

## What's inside

| Part | What it holds | Browse |
|---|---|---|
| Inscriptions | One page per corpus record, with its transliteration, its Unicode text, its translation and a table linking each word | [inscriptions](wiki/linear-a/inscriptions/_index.md) |
| Words | One page per form, joining the lexicon, the onomasticon, the unread words and the unread signs, with every inscription where the form appears | [words](wiki/linear-a/words/_index.md) |
| Signs | The syllabic signs, logograms and fractions, each with its value and the evidence for it | [signs](wiki/linear-a/signs/_index.md) |
| Reading status | Every reading with its tier and score | `wiki/linear-a/standing.md` |
| Signs left to read | The single and combined signs with no lexicon entry, by the untranslated inscriptions each one alone leaves unread | `wiki/linear-a/unread_signs.md` |
| Scribes | Every scribe to whom an edition assigns documents, with the records each wrote and the source of the attribution | `wiki/linear-a/by_scribe.md` |
| Names | Every name on the tablets (people, places, gods, titles, peoples), filed by the language it is read through, with the roots the names are built from and a guide across the layers | [names](wiki/names/_index.md) |
| Linear B names | Firewalled Mycenaean Linear B proper-name control layer (2,541 active intact names filed by language layer, with strata, morphology, undeciphered signs, compared forms, and read-only Linear A overlaps) | [Linear B names](wiki/linear-b-names/_index.md) |
| Semitic roots | One page per root, with its reconstruction and its reflexes across the Semitic languages, each with its sources | [roots](wiki/semitic-roots/_index.md) |
| Pre-Greek words | One page per Greek word classed as Pre-Greek or as an early Semitic loan, with the works that treat it, its Pre-Greek features and the Semitic comparisons proposed for it | [Pre-Greek](wiki/pre-greek/_index.md) |
| Aegean scripts | The Cretan Hieroglyphic reference layer (129 CHIC signs, 397 inscriptions, comparative sign-value proposals and picture-words), the Phaistos Disc corpus and sign map, the Eteocretan inscriptions and word analysis, and the Cypro-Minoan catalogue (one page per text with its site, object type, date, script, edition of record and sources, plus translated readings word by word, grammar hypotheses, read-word lexicon, onomasticon, and 72-sign grid) | [Aegean](wiki/aegean/_index.md) |
| Anatolian scripts | Complete 583-sign Unicode 18.0.0 Anatolian (Luwian) Hieroglyphs signary with open Luwian/Hittite lexical and corpus annotations, plus the Hittite Monuments catalogue | [Anatolian](wiki/anatolian/_index.md) |
| Corpus guides | What each ancient Near East corpus holds, its licence and its gaps, and how to query it | [guides](docs/corpora/_index.md) |

The pages are built from the [data](data/_index.md), where each dataset has a datasheet or manifest naming its
licence. [Repository guidance](docs/_index.md) covers how to read, contribute to and verify the record.

## Cretan Hieroglyphic

Beside Linear A, kaphtor maintains a structured **Cretan Hieroglyphic** reference layer
([browse wiki](wiki/aegean/cretan-hieroglyphic/_index.md), [data](data/linear-a/cretan-hieroglyphic/_index.md)):
129 signs numbered as in CHIC p. 17, with PUA codepoints, a logogram, the sign's real-world referent, proposed for 89 of the 96
syllabic signs, 397 inscriptions (331 CHIC + 64 post-CHIC finds, Archanes formula, and Arkalochori axe),
a [309-entry tiered lexicon](wiki/aegean/cretan-hieroglyphic/lexicon_index.md) (1 `PROBABLE`, 7
`CANDIDATE`, 292 `SPECULATIVE`, 9 `UNASSIGNED` controls), and [284 tiered readings](wiki/aegean/cretan-hieroglyphic/translations.md).
An isolated, zero-LLM evaluation suite ([`models/cretan-hieroglyphic-kernel/`](models/cretan-hieroglyphic-kernel/README.md))
benchmarks Cretan Hieroglyphic on the 7-family bound-affix ruler with `n = 222` power ceilings, anchor corruption curves,
and a `CHIC → Post-CHIC` holdout while keeping `merge_into_linear_a: false` and `promotion_allowed: false`.

## Run your first query

The query tools need Python 3.11 or later and nothing else. The datasets are stored with Git LFS, so install
[Git LFS](https://git-lfs.com/) before cloning:

```sh
git lfs install
git clone https://github.com/plasma-ai/kaphtor.git
cd kaphtor
python3 tools/ane/query_place_authorities.py Knossos --authority pleiades --limit 3
```

This searches the Pleiades gazetteer in `data/ane/place-authorities/` and prints one place per line: the authority,
the place's id, its name and its Pleiades URL.

```
pleiades	238779098	Minoan Palatial Center (Knossos)	https://pleiades.stoa.org/places/238779098
pleiades	589872	Knosos/Col. Iulia Nobilis Cnosos	https://pleiades.stoa.org/places/589872
pleiades	229296321	Neolithic Settlement at Knossos	https://pleiades.stoa.org/places/229296321
```

Leave out `--authority` to search every local authority (Pleiades and Trismegistos; iDAI, which does not ship, is
named on stderr), and add `--json` for the full records.
iDAI.gazetteer publishes no licence for its data, so it is queried live, one page at a time.
[tools/ane/README.md](tools/ane/README.md) lists the other query tools.

## How readings are graded

Every proposed reading carries a confidence tier, and moves up a tier only by passing that tier's test:

- **4, CONFIRMED:** passes all four corpus tests and is staked by the project's author, recorded on the reading's
  page as its reviewer. Where a scholar outside the project published the same reading first, most often Cyrus H.
  Gordon in *Evidence for the Minoan Language* (1966), the page also names that work and its sections.
- **3, PROBABLE:** passes the crossword and inscription tests, or shows complementary distribution between a full
  spelling and its abbreviation.
- **2, CANDIDATE:** attested in two or more independent contexts.
- **1, SPECULATIVE:** a proposal on record that has not yet met the CANDIDATE test.

No reading skips a tier. A rejected reading leaves the record for the archive, with the reason it was rejected.

> [!NOTE]
> These tiers describe support under this project's evaluation criteria. They do not imply scholarly consensus on the
> decipherment.

A sign value counts as resolved only on support independent of a Semitic match: a Linear B value, balancing arithmetic,
or a spelling variant of the same word. All other `CANDIDATE`-and-above readings are listed as proposed with their
evidence where given, while speculative values remain in their individual sign records. The summary holds 43 sign
values: 5 resolved (2 phonemic, 3 logograms) and 38 proposed (17 phonemic, 21 logograms). The 14 metrological fraction
signs are counted apart: 3 resolved (`J`, `E`, `F`) and 11 proposed. The probabilistic language-identification suite
below never reads these 38 proposed sign values and scores Linear A strictly on agreed Linear B values.

Linear A has no deductive proof kernel. Instead, [`models/language-id-kernel/`](#probabilistic-language-identification)
ships a deterministic, zero-LLM thirteen-test probabilistic suite (`Tests A–M`) that runs end-to-end from a fresh clone
under strict Linear B values, Linear B Greek calibration gates, consonant-grid and concept-label permutation nulls,
Corazza–Ferrara (2021) fraction arithmetic, and backward-projection corruption stress-tests.
Counts, distributions, arithmetic and reproducibility are checked mechanically, while individual segmentations, sound
correspondences and meanings stay graded and open to revision. In Shoresh v2 (`tools/linear_a/shoresh_v2.py`), every
word is scored across all five comparative families (Semitic alongside Luwian, Egyptian, Hurrian and Hattic roots)
under the same Aegean scribal channel, requiring a positive calibrated five-family margin to reach
`FAMILY_DISCRIMINATING` or `CONTEXT_SUPPORTED`. [Confidence](docs/confidence.md) gives the tiers and the rule for a
resolved sign value.

## Using the skills

The two skills in `skills/`, Linear A research and ancient Near East research, run the research from an agent session
in Claude Code or Codex. [skills/README.md](skills/README.md) describes what each skill does and the commands it runs.

In Claude Code, add this repository as a plugin marketplace, then install the plugin:

```
/plugin marketplace add plasma-ai/kaphtor
/plugin install kaphtor@plasma
```

The skills load when a request fits them. To call one by name, prefix it with the plugin:

```
/kaphtor:linear-a-decipherment Read IO Za 2 and list the rival readings of each word.
```

The same marketplace holds a second plugin, the connector to the Linear A Lexicon's public MCP server, which needs no
clone ([docs/lexicon-plugin.md](docs/lexicon-plugin.md)):

```
/plugin install linear-a-lexicon@plasma
```

In Codex, link the two skill folders into `~/.agents/skills/` from your clone:

```sh
mkdir -p ~/.agents/skills
ln -s "$PWD/skills/linear-a-decipherment" "$PWD/skills/ancient-near-east-research" ~/.agents/skills/
```

Then mention a skill with `$`:

```
$linear-a-decipherment Read IO Za 2 and list the rival readings of each word.
```

## Development

<details>
<summary>Set up the environment, run the gate, and find your way around the repository.</summary>

The tooling requires [uv](https://docs.astral.sh/uv/) and Python 3.11 or later; the CI gate runs uv 0.13.15. All
PDFs, every `.jsonl` data file and the JSON data files over 1 MB are stored with Git LFS (the rules are in
`.gitattributes`): in a clone made before Git LFS was installed, run `git lfs install`, then `git lfs pull`.

From the repository root, set up the environment and the pre-commit hooks, then run the repository gate:

```sh
uv sync --all-groups
uv run --no-sync pre-commit install
uv run --no-sync kaphtor gate
```

The gate runs the tests, the pre-commit hooks, the index and licence checks, and the structure checks, and rebuilds
the generated pages, failing if they differ from what is committed. It only checks and changes no tracked file: it
runs the hooks' manual stage, where the whitespace fixers and `ruff --fix` that run at commit are replaced by checks.
GitHub Actions runs the same gate on every push and pull request.

The `ane` tools read local corpora. A corpus that cannot be redistributed is not in the repository, and its tool says
so and names the path it looked for; its corpus guide says where the corpus comes from. Set `KAPHTOR_DATA` to read
the data from another folder.

[AGENTS.md](AGENTS.md) gives the full check sequence and the conventions for agents.

## Probabilistic Language Identification

Using strict Linear B sign values alone, zero LLMs, and zero project-lexicon inputs, the thirteen-test suite
(`models/language-id-kernel/`) finds consonant-specific matches to Semitic in words and ligatures whose meanings are
fixed before any language is named: standalone arithmetic/vessel/grain anchors at a **~237,000 : 1 Bayes Factor** (`ΔLL = +12.37`,
`Z_perm = +7.46`, `p = 0.00010`, 0/10,000 consonant-grid permutations—holding across all eight leave-one-out
ablations, after dropping the three trade-loan suspects at `~2,720 : 1`, and on pure arithmetic `KU-RO`/`KI-RO` alone
at `16.5 : 1`, `p = 0.00640`), blind accounting-only discovery from Corazza–Ferrara (2021) fractions (`KU-RO` #1 with
`9` exact sums; `KU-RO`/`KI-RO` rank Semitic #1 at `Z = +3.31, p = 0.00720`, by a small `ΔLL = +0.979`),
backward-projection stress-testing (`8/8` Test D and `7/7` Test J leave-one-series-out drops pass `p_perm <= 0.05`;
`100%` Semitic rank-1 win rate at 20% random consonant-series corruption on Test D),
and commodity ligature acrophony (`Z_perm = +5.53`, `p = 0.00010`). The same anchor, accounting, morphology, and
ligature instruments first identify Linear B as Greek (`Z = +8.00`, `+2.35`, `p_m = 0.0080`, and `+4.31`) and reject
Semitic (`p = 0.10`, `0.42`, `-0.34σ`, and `0.36`). Corpus-wide word-shape, unsupervised Kober-trio, and votive
verbal-frame models also rank Semitic first, without passing the consonant grid (`p = 0.0995`, `0.270`, `0.208`).
Compared directly with its strongest rival, the Bronze Age Semitic dictionary of Test J leads Sumerian by `2.793` nats,
which is inconclusive (`p = 0.0675` over consonants, `0.4524` over meanings). `KU-RO` predicts the totals of seven
tablets, and the language of the accounting words stays open. Corrected for eleven tests, the anchors and ligatures pass at 5% under any dependence, and the accounting and
dictionary tests under Benjamini-Hochberg only; the anchor, dictionary and accounting tests share words
([multiple testing and shared data](models/language-id-kernel/multiple-testing.md)).

The repository ships two complementary, zero-LLM, deterministic frameworks:

- **`models/language-id-kernel/`** ([executive summary](models/language-id-kernel/README.md),
  [2026-11-24 findings](models/language-id-kernel/results-significance-2026-11-24.md),
  [adversarial vetting guide](models/language-id-kernel/ferrara-vetting-guide.md),
  [2026-11-23 baseline report](models/language-id-kernel/results-significance-2026-11-23.md),
  [per-test specs](models/language-id-kernel/kernels/_index.md),
  [multiple testing and shared data](models/language-id-kernel/multiple-testing.md),
  [reference](models/language-id-kernel/reference.md),
  [replication guide](models/language-id-kernel/replication-guide.md)): self-contained thirteen-test suite (`Tests A–M`)
  under strict Linear B sign values with consonant-grid and concept-label permutation nulls, backward-projection
  stress-tests, and known-language calibration gates:
  - **A (Word-Shape LID)** & **B (Unsupervised Kober Trios):** rank Semitic first across 505 undamaged Linear A types
    (`M = +0.922` bits/sign; `M = +2.534` bits/pair), capturing `/a, i, u/` vowel-core typology.
  - **C (Liturgical Cohesion):** size-locked (`K = 3,000`) inflected running-text CV phrase-segmentation DP on `IO Za 2`
    and the 33-vessel libation formula (`0.0%` non-Semitic FP on 101 shipped controls; Semitic ranks `#1`, exploratory
    under `p_max_margin` and `L1WO` nulls).
  - **D (Pre-Linguistic Anchors):** 8 arithmetic/logogram anchors (`Z = +7.46`, `p = 0.00010`; Linear B gate: Greek
    `Z = +8.00`).
  - **E (Verbal Edge-Frames):** Semitic verbs first on 46 votive `>=4`-sign words (`M = +1.056`, `Z = +0.85`; 5/5 dev
    calibration). On known languages, a second comparison asks whether a preceding pronoun helps predict a hidden ending.
  - **F (Ligature Acrophony):** 10 `GRA/OLE/VIN` commodity ligatures (`Z = +5.53`, `p = 0.00010`; Linear B gate: Greek
    `Z = +4.31`).
  - **G (Formula Variants):** 4 sign substitutions with Northwest Semitic parallels describe 5 variant spellings of the
    libation formula (a description: the rules were written from the pairs).
  - **H (Roster Onomastics & Continuity):** zero-renderer Knossos-vs-Pylos overlap establishes Minoan-to-Knossian
    continuity (`16/824` KN vs `1/640` PY personal names, Fisher `p = 0.000768`; `5/114` vs `0/231` place names,
    `p = 0.003711`); in `V3` names-only comparisons calibrated on disjoint Pylos Greek PNs (`p = 0.00200` on both
    grids), shipped ORACC Levant LBA Semitic personal names rank `#1` on the 57 structurally-gated `WORD 1` slots
    (`5.14` vs Greek `5.47`, `p_full12 = 0.018–0.090`, `p_common8 = 0.83–0.90`).
  - **I (Bound Affix Morphology):** five Bronze Age families in cuneiform-safe `V3` (`e→i, o→u`, cleanly omitting
    `{J, W, Q, Z}` under `c8_v3`) with stable-hash capping (`PASS:greek` on Linear B and `PASS:semitic_ba` on Bronze
    Age Semitic dev in both `c8_v3` and `c12_v3`; `0/20` Semitic FP on exact length-histogram Markov controls). Across
    Linear A's `409/505 = 81.0%` strict-sample hapax corpus (`101` distinct relations; `91` `c8_v3` / `107` `c12_v3`
    obs), `48` relations share a site (`38.16` under shuffle, `p = 0.013`, Holm `0.065`), `40` of them at Haghia Triada
    and as often inside the word as at its edge; edge signs do not improve the prediction of held-out forms (`-0.241`
    nats per decision), and `semitic_ba` ranks `#1` on `c12_v3` All (`+3.06σ` opaque) and votive splits, yet ANE
    arms cluster tightly (`p_m = 0.131–0.999`, `10%–25%` dual-gate power at `n = 505`, `semitic_ba` `97.3%` Akkadian;
    exploratory/inconclusive).
  - **J (Zero-Curation Dictionary Audit):** automated regex extraction over shipped open dictionaries (ORACC Akkadian,
    Hebrew, LSJ Greek, and CC0 ePSD2 Sumerian) under `COMMON8` consonant-grid swaps and exact/MC concept-label
    shuffles; Linear B calibrates as **Greek** (`LB_VESSEL_EXT9`: `318.9:1`, `0.00010 / 0.00020`), and single-language
    **ORACC Akkadian** is the sole dual-null pass on Linear A across `LA_VESSEL_CLEAN_7` (`27.0:1`,
    `0.00300 / 0.01429`), `LA_VESSEL_CLEAN_8` (`29.6:1`, `0.00960 / 0.01190`), and `LA_VESSEL_CLEAN_10` (`+ PA₃`,
    `28.6:1`, `0.00230 / 0.00380`), while Greek (`0.093–0.169 / 0.988–1.000`) and Sumerian
    (`0.053–0.125 / 0.539–0.723`) fail both nulls; an optional `--bronze-age` chronological-sensitivity arm
    (`data/share-alike/oracc-ba-semitic/`, `3,984` strictly 2nd-millennium Akkadian and Amarna Canaanite lemmas)
    strengthens the Semitic log-likelihood lead on all five Linear A tiers (`CLEAN_7` `47.3:1`, `CLEAN_8` `56.7:1`,
    `CLEAN_10` `76.8:1`, `p_c8 = 0.0002–0.0016`, passing both nulls on unmerged `LA_DEDUP_9/12` at `p_slot = 0.0145/0.0358`
    uncapped; `0.100–0.133` on merged `VESSEL`), and `--six-family` extends the exact `40,320` `COMMON8` + exact multiset
    concept-shuffle audit across all six open families (`BA Semitic`, `Akkadian`, `Greek`, `Anatolian`, `Egyptian abjad`,
    `Hurrian`, `Sumerian`) side-by-side at `cap = 40` and uncapped (restoring `TO-SO`/`O-PE-RO`/`SI-TO` on Linear B to
    tighten Greek `p_slot` to `2/181,440 = 0.000011`, while all five non-Semitic rivals fail Linear A at
    `p_slot = 0.352–0.986`). `--direct-margin` compares the best Semitic list with its strongest rival on the seven words
    every list covers: `+2.793` nats over Sumerian, grid `p = 0.0675`, meanings `p = 0.4524`.
  - **K (Corazza–Ferrara Fractions & Blind Accounting):** applies Corazza et al. (2021, *JAS* 125: 105214) `A700`
    fraction values to raw Aegean Unicode numerals (`data/linear-a/corpus.json`): verifies `0` strict `> 1`
    compound-fraction violations across `55` compound fractions (resolving `HT 27a` `JE+B = 19/20`, vs Bennett legacy
    `13/12 > 1`), emits a 5-item language-free 3D/RTI epigraphic conflict ledger (including `HT 123+124a` `*308`-column
    `H = A + 1/4`), blindly discovers `KU-RO` at rank #1 (`9` exact integer sums vs `<= 1` for any other token), and
    scores *only* accounting words against open dictionaries (Linear B `TO-SO`/`O-PE-RO` → Greek `Z = +2.35, p = 0.02200`;
    Linear A deduplicated `KU-RO`/`KI-RO` → Semitic #1 `Z = +3.31, p = 0.00720, ΔLL = +0.979`, with LSJ Greek at
    `p = 0.05439`; full triad `KU-RO`/`PO-TO-KU-RO`/`KI-RO` → Semitic #1 `Z = +3.06, p = 0.00540, ΔLL = +0.456`).
    With whole tablets held out, `KU-RO` predicts `7` of `18` amounts and `KI-RO` none of four. The direct comparison of
    languages fails its Linear B control (`p = 0.5321`) and is not run on Linear A.
  - **L (Backward-Projection Stress-Testing & Negative Controls):** operationalizes Steele & Meißner (2017), Salgarella
    (2020), and Valério & Ferrara (2020): `8/8` Test D and `7/7` Test J L1SO drops pass `p_perm <= 0.05` (Test J
    `p_concept` `3/7`); under 20% / 30% random consonant-series corruption, Test D holds `100%` / `98.67%` Semitic
    rank-1 (`92%` / `83%` `p_perm <= 0.05`); and Stage L4 logs calibrated nulls (Tests A/B `p_perm > 0.05`, CH→LA
    acrophony `3/20, p ≈ 0.31`, and Linear B single-sign ligature saturation `p = 0.39521`).
  - **M (Cross-Domain Posterior Transfer & Dictionary-Free QAP):** conditional supporting evidence transferring Test J's
    exact `40,320`-permutation `COMMON8` posterior (`LA_VESSEL_CLEAN_7`/`8`) onto Test F″'s equal-capacity ligatures
    (`ULTRA_29`, `STRICT_26`, `FULL_36`): calibrated on Linear B (`greek → greek` `p_dom = 0.00032`, `p_train = 0.00050`),
    Linear A `akkadian → semitic` clears all four nulls (`p_left = 0.0017–0.0020`, `p_right = 0.0018–0.0066`,
    `p_dom = 0.016–0.043`, exact `p_train = 0.033–0.048`) and `ba_sem_admin → semitic` clears `p_left`/`p_right`/`p_dom`
    (`0.021–0.047`; `p_train = 0.107–0.238`, `drop_OIL = 0.246–0.256`), while Greek, Anatolian, and Hurrian fail
    (`p_dom = 0.65–0.89`). Companion `--qap` (zero dictionaries, zero anchors, `perm_then_res`, `0/482` Semitic FP,
    Linear B → Greek `p_maxM = 0.0089–0.0205`) ranks `ba_semitic` `#1` across all five Linear A slices (exploratory,
    `p_maxM = 0.042` HT / `0.129–0.141` All).
- **[Test R · Ebla spellings](models/language-id-kernel/kernels/r-ebla-spellings.md)** is exploratory. With vowels fixed,
  17 of 225 three-sign Linear A forms match the Ebla collection against 9.23 expected (Holm `p = .0389` across 70
  comparisons). The direct lead over Linear B is inconclusive.
- **Shoresh v2 (`tools/core/shoresh_v2/`, `tools/linear_a/shoresh_v2.py`):** directional Aegean-CV cognate matcher for
  Linear A and Cretan Hieroglyphic (`--script CH`), scoring five comparative families (`Semitic`, `Luwian`, `Egyptian`,
  `Hurrian`, `Hattic`) with normalized Forward/Viterbi DP (`Z ≤ 1.0`), Null G / T / V calibration, and a fail-closed
  union gold guard ([docs/shoresh-v2-preregistration.md](docs/shoresh-v2-preregistration.md)).
- **`models/cypro-minoan-kernel/`** ([executive summary](models/cypro-minoan-kernel/README.md)): strictly Linear A-isolated
  (T3), T5-compliant six-test Cypro-Minoan suite (`CM-G` subcorpus continuity, `CM-E` 3-regime `013`/`008` *IG XV 1*
  Amathus Eteocypriot alignment, `CM-O` glide/bare-vowel laws, `CM-B` position-preserving stem-extension productivity,
  `CM-I` 7-family bound-affix exclusion & 8-way size-matched Amathus EC discriminative morphology calibrated on *IG XV 1*
  Cypriot Syllabic Greek, and `CM-H` clay-ball roster onomastics & acrophony) running directly on shipped `kaphtor` datasets.

```bash
PYTHONPATH=models/language-id-kernel pytest -q models/language-id-kernel/tests/
python3 models/language-id-kernel/kaphtor_kernel.py calibrate --n-perm 10000
```

### Repository layout

- `wiki/`: the record, generated from the data. Nothing in it is written by hand.
  - `linear-a/`: `inscriptions/<site>/<series>/`, `words/<initial>/` and `signs/{syllabic,logograms,fractions}/`,
    with the generated ledgers (`standing.md`, `counts.md`, `by_site.md`, `by_root.md`, `by_sign.md`,
    `unread_signs.md`, `by_scribe.md`)
  - `names/`: one page per name, `<layer>/names/<name>.md`, and per root, `<layer>/roots/<root>.md`, with the
    guide (`guide/ledger.md`, `guide/kinds/`, `guide/how_to.md`, `guide/map.md` with its map of Crete, `guide/crete.svg`)
  - `semitic-roots/`: one page per root, `<radical>/<id>_<slug>.md`
  - `pre-greek/`: one page per word, `<initial>/<key>.md`, with the ledgers `by_feature.md` and `semitic.md`
  - `aegean/`: `cretan-hieroglyphic/`, `phaistos_disc/`, `eteocretan/`, and `cypro-minoan/<site code>/<siglum>.md` with `by_site.md`, `by_type.md`,
    `translated.md`, `grammar.md`, `lexicon.md`, `onomasticon.md` and `grid.md`
  - `anatolian/`: `hieroglyphs/` (583 Unicode 18.0.0 Anatolian Hieroglyphs sign pages by Laroche category) and `monuments/`
- `data/`: the datasets, each with a datasheet or manifest giving its licence and sources
  - `linear-a/`: the corpus, sign values, lexicon, onomasticon, translations, unread words, the Cretan Hieroglyphic reference layer, the Phaistos Disc corpus and sign map, the Eteocretan sets and
    the rival-language root keys
  - `semitic-roots/`: the root database
  - `pre-greek/`: the Pre-Greek lexicon, Beekes's Pre-Greek features and a sidecar of Wiktionary glosses
  - `contact/`: the open contact lexica the root index links to the roots (Hebrew, Aramaic, Amarna Canaanite,
    Syriac, Akkadian)
  - `ane/`: open-licence and public-domain ancient Near East datasets, such as the ORACC Akkadian literary glossary,
    PNM v6, Prosopographia Memphitica, Gauthier's DNG, the Kassite name concordances, the Ugarit Texts Database's
    catalogue, the ELiSiR Eblaite lexicon, CDLI's transliterations of Ebla, Old Akkadian and Mari texts, the 583-sign Anatolian Hieroglyphs signary and open lexical layer, the
    open Egyptian and Coptic reference sets (Unikemet 18.0.0 hieroglyphs, JSesh descriptions, Hieratic Palaeography
    Database, Egyptology databases, DRAT ritual/alchemical recipes, Kilani group writing, ORAEC Coptic etymologies),
    the Cypriot syllabic inscriptions of IG XV 1, a catalogue of the
    Cypro-Minoan texts with di Mino's readings and read-word analytical layers—grammar hypotheses, lexicon,
    onomasticon and 72-sign grid (no transcription beyond the sign groups of the words read), I.Sicily's
    Semitic inscriptions, the public inscriptions of Palmyra
    (catalogue rows and names), Marcato's Hatra names and Al-Jallad's DIANA, Safaitic and Taymanitic
    (non-commercial)
  - `share-alike/`: open-licensed reference datasets kept apart by terms—ORAEC/TLA Egyptian, TLA v18 names,
    TLA Late Egyptian v19, TLA Demotic v18, Coptic Lexicon v1.2, UD Egyptian-PC, SAE Egyptian medical/botanical
    glossary, Amarna cuneiform Egyptian glosses, Wiktionary Egyptian (with dated IPA), Trismegistos Geo, LSJ
    headwords and glosses, Perseus Diodorus Books 1–5, EUPT Ugaritic and LiLa LatInfLexi Latin
    (CC BY-SA 4.0 / CC BY 4.0 / CC0 1.0); ORACC Ugarit, Amarna, Idrimi, 2nd-millennium Bronze Age administrative
    Semitic (3,984 entries), Hurro-Urartian glossary (1,029 entries) and Ebla lexical (109 texts) sets (CC BY-SA 3.0); OSHB Hebrew and TLHdig 0.3
    Anatolian/Hurrian/Hattic (CC BY 4.0); ORACC Akkadian/Sumerian and ePSD2 Sumerian lexicon (CC0 1.0); and the DAMOS
    Linear B inscription corpus (5,932 documents across 22 sites), Pylos/Knossos syllabic tokens, and firewalled
    Linear B onomasticon control layer (3,430 entries, 2,426 curated overrides, 3,819 source-level comparisons), with
    the values proposed for fifteen unsettled Linear B signs (CC BY-NC-SA 4.0 DAMOS corpus and telemetry / CC BY 4.0
    schema, overrides and sign values, non-commercial)
- `docs/`: the repository's rules and methods, and the corpus guides, starting with [docs/anatomy.md](docs/anatomy.md)
- `models/`: replicable probabilistic and statistical models, starting with [models/language-id-kernel/_index.md](models/language-id-kernel/_index.md), [models/cypro-minoan-kernel/_index.md](models/cypro-minoan-kernel/_index.md), and [models/cretan-hieroglyphic-kernel/_index.md](models/cretan-hieroglyphic-kernel/_index.md)
- `assets/`: Noto Sans fonts for the Aegean scripts (OFL 1.1) and the README banner
- `tools/`: the Python package (`import tools`) behind the `kaphtor` command, described in
  [tools/README.md](tools/README.md)
  - `core/`: skeletons, morphology, phonetics, null models, and the Shoresh v2 Aegean-CV engine (`shoresh_v2/`)
  - `linear_a/`: the Linear A tools (search, paradigms, accounting, sign tests)
  - `ane/`: query clients for the ancient Near East corpora
  - `views/`: the builder that writes `wiki/` from `data/`
- `skills/`: two agent skills, Linear A research and ancient Near East research, whose commands call `kaphtor`
- `tests/`: the tests for the tools, the data and the generated views

</details>

## Contributing

Readings, rival analyses, falsifications, sources, corrections and tools are welcome, from people or agents. Report a
misread sign or a failed reading as an issue: the templates cover a reading, a falsification, a rival hypothesis and a
rights concern. To submit a rival analysis or an addition, open a pull request following
[CONTRIBUTING.md](CONTRIBUTING.md), which covers copyright, page structure and the checks to run. A new reading enters
at tier 1 and rises only by passing the tests above.

## Citing

To cite this record, use [CITATION.cff](CITATION.cff). GitHub's "Cite this repository" button reads it.

Zenodo archives each release. [10.5281/zenodo.24375016](https://doi.org/10.5281/zenodo.24375016) cites the record in
all its versions, and each release has a DOI of its own, listed on the record (1.0.0:
[10.5281/zenodo.24375017](https://doi.org/10.5281/zenodo.24375017)).

## Acknowledgments

The corpus builds on Louis Godart and Jean-Pierre Olivier's *Recueil des inscriptions en linéaire A* (GORILA) and its
supplement RILA-S1, on [SigLA](https://sigla.phis.me), built by Ester Salgarella and Simon Castellan, and on Rob
Hogan's [lineara.xyz](https://github.com/mwenge/lineara.xyz). Its readings were checked against GORILA, John Younger's
*Linear A Texts* and the other primary editions, and some were corrected. GORILA's photographs and drawings are ©
École française d'Athènes and are not reproduced here.

The root database builds on the standard dictionaries of the Semitic languages, cited by siglum and page on every
cell, and the corpus guides credit each digital corpus the `ane` tools read.

[CONTRIBUTORS.md](CONTRIBUTORS.md) names the scholars whose work this record rests on, and the people who have
contributed to it.

## License

The code (`tools/`, `tests/` and `skills/`) is licensed under the [Apache License 2.0](LICENSE). Unless otherwise
noted, our original data and writing (`data/`, `wiki/`, `docs/` and the other documentation) are licensed under
[Creative Commons Attribution 4.0 International](LICENSE-CC-BY-4.0). Third-party material keeps its own terms, set
out below and in the `license` key of each datasheet:

- **Protected dictionaries.** The root database gives the cited form, the source's siglum and the page, so a reader
  can find the entry in the original. A reflex quotes a gloss only when its cited source is in the public domain or
  under an open licence. The reconstructions of 2,647 records and the English meanings of 2,644 come from the Semitic
  Etymological Dictionary (SEDonline, SED I and SED II), a closed source, and each record cites its SED entry. The Pre-Greek lexicon
  takes from Beekes, Rosół and Furnée only headwords, the Semitic forms they cite with their dictionary references,
  pages, sections and verdicts recast as our codes, none of their text.
- **The Linear A corpus.** `data/linear-a/corpus.json` builds on SigLA, whose data is under CC BY-NC-SA 4.0, and on
  lineara.xyz, which states no licence. Our corrections and added layers are CC BY 4.0. The underlying texts keep
  their sources' terms. `data/linear-a/sigla-sign-map.json` is SigLA's sign list and stays under CC BY-NC-SA 4.0.
  `data/linear-a/sigla/database.js` is SigLA's database file, unchanged, and `data/linear-a/sigla_db.json` decodes
  it; both stay under CC BY-NC-SA 4.0, apart from the `corpus_key` and `corpus_match` fields and
  `sigla/corpus_key_overrides.json`, which are CC BY 4.0. The screenshots in `docs/human-review/` show SigLA's
  drawings and sign crops and carry its CC BY-NC-SA 4.0 terms.
- **Share-alike and open reference data.** Most files in `data/share-alike/` remain under CC BY-SA 4.0 (`oracc-levant/`,
  `oracc-ba-semitic/`, `oracc-dcclt-ebla/` and `oracc-hurro-urartian/` under CC BY-SA 3.0, and `linear-b/` under CC BY-NC-SA 4.0, for non-commercial use), and anything derived from them
  carries the same terms; alongside them sit `hebrew/` and `anatolian/` under CC BY 4.0 and `cuneiform/` under CC0 1.0. Five more share-alike files sit outside that folder, where the tools read them:
  `data/linear-a/egyptian_roots.json` and `luwian_roots.json` (CC BY-SA 4.0, Wiktionary entries),
  `data/linear-a/hurrian_roots.json` (CC BY-SA 3.0 for its 117 ORACC `xhu` entries in `#948–1065`; selection and citations CC BY 4.0),
  `data/contact/syriac_lexicon.jsonl`, drawn from Wiktionary's Classical Syriac entries (CC BY-SA 4.0), and
  `data/pre-greek/pregreek_wiktionary_glosses.json`, short glosses from Wiktionary's Pre-Greek category (CC BY-SA 4.0). A Pre-Greek
  word page that shows one of those glosses names its licence beside it.
- **Rival-language keys and contact lexica.** The Egyptian, Luwian, Hurrian and Hattic root files give each form, its
  key and its source labels, with no meaning; the Hattic forms and page numbers come from Soysal 2004 (Brill), none
  of its text. Most Luwian forms come from the Annotated Corpus of Luwian Texts and The
  Indo-European Database, which state no licence; `data/linear-a/rival-roots.md` sets out their terms. The contact
  lexica in `data/contact/` hold only rows and fields from open sources, among them ORACC's Amarna and CAMS/GKAB
  glossaries, which its open-data download releases under CC0; their datasheets name what the private build adds, why it is not here,
  and the known limits of each source.
- **Non-commercial data.** `data/ane/diana-safaitic/` and `data/ane/diana2-taymanitic/` hold the entries of
  Al-Jallad's *Dictionary of the Inscriptions of Ancient North Arabia*, Volume I: Safaitic (CC BY-NC-ND 4.0) and
  Volume II: Taymanitic (CC BY-NC 4.0), both 2026. Neither may be used commercially. Each entry's text is as the
  book prints it, in another format, with an index (`forms`, `match_keys`) beside it; Volume I's entries may not be
  shared in adapted form. The Semitic roots cite both volumes by page, without their glosses.
- **Public-domain sources.** `data/ane/gauthier-dng/` (Gauthier's *Dictionnaire des noms géographiques*, 1925–1929)
  and `data/ane/kassite-concordances/` (seven name indexes, 1906–1912) are read from the OCR of public-domain books;
  the OCR and the files add no rights. The transliterations in `data/ane/cdli-ebla-oakk/` are public domain under
  CDLI's terms of use.
- **The fonts.** The fonts in `assets/fonts/` are under the SIL Open Font License 1.1.
- **Withheld material.** Sources that cannot be redistributed are not shipped; the tools that read them name the path
  they looked for. Scanned books are not included.

Copyright © Tom di Mino. Published by Plasma AI.
