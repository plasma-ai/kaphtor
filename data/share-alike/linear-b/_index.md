---
name: data/share-alike/linear-b
title: Linear B control corpus and onomasticon
desc: DAMOS Linear B inscription corpus (5,932 documents across 22 sites), Pylos and Knossos syllabic tokens, and the firewalled Linear B onomasticon control layer (3,430 entries, 2,426 curated overrides, 3,819 source-level comparisons), CC BY-NC-SA 4.0 / CC BY 4.0.
tags: [data, linear-b]
license: CC BY-NC-SA 4.0 AND CC BY 4.0
created: 2026-11-23T15:30:00Z
updated: 2027-01-02T00:29:27Z
---

# Linear B control corpus and onomasticon

[[data/share-alike/_index|..]]

[[data/share-alike/linear-b/MANIFEST.json|MANIFEST.json]]: Licence policy, closed-source pointer rules, works cited, counts, and SHA-256 pins.

[[data/share-alike/linear-b/linear_b_documents.jsonl|linear_b_documents.jsonl]]: Full DAMOS Linear B inscription corpus (5,932 documents across 22 Mycenaean sites: line-level transliterations, ideograms, scribal hands, findspots, chronology, Trismegistos IDs, and DAMOS permalinks; CC BY-NC-SA 4.0).

[[data/share-alike/linear-b/linear_b_name_etymologies.json|linear_b_name_etymologies.json]]: Hand-curated scholarly adjudications, rival etymologies, and source-level `compared_forms` for the Linear B onomasticon (2,426 overrides: 2,012 curate the entry itself, 1,994 of them its affiliation, and 414 add compared forms only; 3,819 compared forms in 1,392 entries; CC BY 4.0).

[[data/share-alike/linear-b/linear_b_onomasticon.json|linear_b_onomasticon.json]]: Firewalled Linear B onomasticon control layer (3,430 entries: 2,549 intact [2,541 active + 8 DMic Supl. 2020 suppressed], 881 fragmentary/editorial; citation pointers only, no closed-source prose).

[[data/share-alike/linear-b/linear_b_sign_values|linear_b_sign_values]]: The values proposed for the fifteen Linear B signs without a settled transliteration, each with its tier, grounds, rivals and the names read with it.

[[data/share-alike/linear-b/linear_b_sign_values.json|linear_b_sign_values.json]]: The fifteen signs, 14 of them with a value (8 PROBABLE, 2 CANDIDATE, 4 SPECULATIVE); datasheet `linear_b_sign_values.md`; CC BY 4.0.

[[data/share-alike/linear-b/linear_b_tokens.jsonl|linear_b_tokens.jsonl]]: One row per syllabic token of a Pylos or Knossos tablet, in tablet, line and token order (13,254).

***

## Linear B inscriptions (`linear_b_documents.jsonl`)

`linear_b_documents.jsonl` holds all **5,932** published Linear B documents from DAMOS (Database of Mycenaean at Oslo,
F. Aurora, University of Oslo; CC BY-NC-SA 4.0) across **22** Mycenaean sites: Knossos (4,228), Pylos (1,004), Thebes
(438), Mycenae (107), Tiryns (72), Khania (53), Midea (6), Hagios Vasileios (5), Malia (4), Dimini (2), Volos (2),
Armenoi, Eleusis, Gla, Iklaina, Kreusis, Mamelouko, Medeon, Orchomenos, Prinias, Sissi, and Sidon (1 each). **5,890**
records carry line-level transliterated text (`lines[]` and `transliteration`), **3,945** carry scribal hand attributions
(`hand`, `scribe`, `hand_doubt`), **2,981** carry parsed ideograms (`ideograms[]`), **5,931** carry
Trismegistos IDs, and all **5,932** carry `damos_permalink` URLs.

| Field | Content |
| --- | --- |
| `damos_id`, `document_id`, `heading` | unique DAMOS numeric ID, normalized siglum (`KN Fp(1) 1`), and full DAMOS heading with joins and scribe |
| `site`, `site_code`, `damos_site` | normalized site name (`Knossos`), standard site code (`KN`), and raw DAMOS site label |
| `series`, `tablet_number`, `period`, `support` | series/subseries/set (`Fp(1)`), primary number, chronology, and object class (`tablet`, `stirrup jar`, `nodule, sealed`) |
| `hand`, `scribe`, `hand_doubt` | normalized scribal hand (`H138`), raw DAMOS scribe string, and uncertainty flag |
| `findspot`, `museum`, `inventory`, `joins`, `lost` | archaeological find context, museum/inventory, joins, and lost flag |
| `trismegistos`, `damos_permalink`, `source_status` | Trismegistos ID, DAMOS URL, and canonical status (`DAMOS_CANONICAL`) |
| `lines`, `transliteration`, `tokens`, `ideograms` | face- and line-parsed transliteration with normalized token arrays and detected ideograms/logograms |

**Query:**

```bash
uv run --no-sync python tools/linear_a/linear_b_query.py status --pretty
uv run --no-sync python tools/linear_a/linear_b_query.py inscription "PY Tn 316"
uv run --no-sync python tools/linear_a/linear_b_query.py search po-ti-ni-ja --site KN --pretty
uv run --no-sync python tools/linear_a/linear_b_query.py context pa-si-te-o-i
uv run --no-sync python tools/linear_a/linear_b_query.py site TH --series Fq --docs
uv run --no-sync python tools/linear_a/linear_b_query.py scribe 103
uv run --no-sync python tools/linear_a/lq.py "SELECT site, count(*) AS docs FROM linear_b_documents GROUP BY 1 ORDER BY 2 DESC LIMIT 10"
```

## Linear B tokens (`linear_b_tokens.jsonl`)

`linear_b_tokens.jsonl` holds 13,254 rows from 3,677 tablets: 7,107 from Pylos and 6,147 from Knossos. The language
identification suite in `models/language-id-kernel/` reads it as its Linear B control: real tablets, whose language
is known, set under the same instruments as Linear A.

| Field | Content |
| --- | --- |
| `document_id` | the tablet's siglum (`PY An 657`, `KN Fp(1) 1`) |
| `line_id`, `token_index` | the line and the token's place in it |
| `token_type` | `syllabic` on every row; logograms, numerals and dividers are not in this file |
| `editorial_status` | `clean` (8,711), `damaged` (4,508), `normalized` (20), `restored` (14) or `uncertain` (1) |
| `source_status` | how the tablet's text stands against DAMOS or another check (below) |
| `token_normalized` | the token in transliteration (`ko-wa`); empty on the 1,302 rows whose tablet is not marked verified against DAMOS |

**Status.** The mark is given by tablet, not by token. `DAMOS_VERIFIED_EXACT` (10,160 rows): the tablet is found in
DAMOS under its number and at least 90% of its tokens match DAMOS's. `DAMOS_VERIFIED_VARIANTS` (1,792): at least
60% match, the rest editorial variants. The other marks are `PTT3_VERIFIED_PRINT` (895), `DAMOS_CONTENT_MISMATCH`
(160), `DAMOS_ONLY_IMPORT` (127), `ARIADNE_VERIFIED_AUTOPSY` (57), `DAMOS_NO_COUNTERPART` (49) and
`ARIADNE_VERIFIED_RTI` (14); those rows keep their place and their marks, and their text is left out. The suite uses
the 7,883 rows that are both `clean` and verified against DAMOS, and counts the rest as left out.

**Build.** `models/language-id-kernel/build_shipped_inputs.py --linear-b` cuts the file from the full token list;
with `--check` it compares the two and writes nothing.

## Linear B onomasticon (`linear_b_onomasticon.json` & `linear_b_name_etymologies.json`)

A strictly firewalled Mycenaean proper-name baseline ([[docs/linear-b-onomasticon|guide]]): 3,430 entries built from
the 5-authority union (DMic I–II, DMic Suplemento 2020, Killen 2024 Glossary, Ventris & Chadwick 1956, `linearb.xyz`),
joined to DAMOS occurrence counts, scribal hands, undeciphered signs (`*18`–`*89`), Nakassis (2013) Pylos
prosopography (861 entries across 17 social/economic roles), prosopographical strata (`kn_ap`, `kn_da_dg`, `kn_rct`,
`kn_collectors`, `kn_d_dual_role`, `py_an`, `py_cn`, `py_jn`), 17 morphological registries, human-readable
`name_categories` (`personal_name`, `place_name`, `theonym`, `ethnonym`, `patronymic`, `ox_name`, `uncertain_name`) and `gender`, and
read-only Linear A counterparts (`la_counterpart`).

No verbatim prose from closed scholarly works ships: DMic I–II, DMic Supl. 2020, Killen 2024, Nakassis 2013,
Ventris & Chadwick 1956, and `linearb.xyz` are represented strictly as structured pointers (work, lemma, printed page,
certainty grade, family tags, roles, places, provinces, and distinct-individual counts). Linear A readings never
auto-assign Linear B `language_affiliation`.

**Query and validate:**

```bash
uv run --no-sync python tools/linear_a/linear_b_query.py onomasticon --category theonym --intact-only
uv run --no-sync python tools/linear_a/linear_b_query.py onomasticon-analyze e-te-wo-ke-re-we-i-jo
uv run --no-sync python tools/linear_a/linear_b_query.py onomasticon-firth --kn-regions
uv run --no-sync python tools/linear_a/lq.py lb-overlap
uv run --no-sync python tools/linear_a/validation/check_linear_b_onomasticon.py
```

**Sources and licence.** DAMOS, the Database of Mycenaean at Oslo (Federico Aurora, University of Oslo;
https://damos.hf.uio.no), CC BY-NC-SA 4.0: cite Aurora, F. (2015), "DAMOS (Database of Mycenaean at Oslo).
Annotating a fragmentarily attested language", *Procedia - Social and Behavioral Sciences* 198, 21–31. The
transliterations in `linear_b_tokens.jsonl` were first taken from LiBER, Linear B Electronic Resources (Maurizio Del
Freo and Francesco Di Filippo, CNR; https://liber.cnr.it), which states no licence, and then checked tablet by tablet
against DAMOS. For non-commercial use; anything derived from `linear_b_documents.jsonl`, `linear_b_tokens.jsonl`, or from the DAMOS figures in
`linear_b_onomasticon.json` (site counts, tablet series, administrative domains, scribal hands, attestations,
`source_verified_count`), carries CC BY-NC-SA 4.0. The onomasticon schema, analytical tags, and
`linear_b_name_etymologies.json` are `di Mino`, CC BY 4.0. `linearb.xyz` states no licence; it is cited by
pointer only, like the closed handbooks.
