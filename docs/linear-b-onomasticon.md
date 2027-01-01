---
name: docs/linear-b-onomasticon
title: "The Linear B Onomasticon"
desc: "How the firewalled Linear B onomasticon control layer is compiled: its five authorities, prosopographical strata, schema, scholarly baselines, Firth regional diagnostic, firewall rules, and what ships and what is withheld."
tags: [docs, linear-b, onomasticon]
authors: "di Mino"
created: 2026-12-11T18:15:00Z
updated: 2027-01-02T05:19:15Z
---

# The Linear B Onomasticon

[[docs/_index|..]]

`linear_b_onomasticon.json` ([[data/share-alike/linear-b/_index|data/share-alike/linear-b/]]) is a strictly firewalled control layer of Mycenaean Linear B proper names: **3,430** total entries (**2,549** intact [2,541 active + 8 DMic Supl. 2020 suppressed], **881** fragmentary/editorial; **33** true DMic Supl. 2020 suppressions flagged and excluded from intact denominators; **171** active intact entries flagged `damos_edge_broken_only`). It is built deterministically from the **five-authority union** (DMic I–II ∪ DMic Suplemento 2020 [1,199 matched] ∪ Killen 2024 *New Documents* Glossary [2,419 matched] ∪ Ventris & Chadwick 1956 ∪ `linearb.xyz`) and joined to DAMOS/PTT3 occurrence counts, scribal hands, undeciphered signs (`*18`–`*89`), Nakassis (2013) Pylos prosopography (861 matched across 17 social/economic roles), prosopographical strata, 17 vetted morphological registries, human-readable `name_categories` + `gender`, and read-only Linear A counterparts. Hand-curated scholarly adjudications, rival analyses, and attributable source-level `compared_forms` sit in `linear_b_name_etymologies.json` (**2,426** overrides—**2,012** curate the entry itself, **1,994** of them its affiliation, and **1,392** entries carry **3,819** source-level compared forms, `di Mino`, CC BY 4.0). Twenty-six entries carry `reading_corrections`, where *The Palace of Nestor* IV (Bennett et al. 2025) changes the reading of a tablet. Beside the onomasticon in the same folder sits the full **5,932**-document DAMOS Linear B inscription corpus (`linear_b_documents.jsonl`, 22 Mycenaean sites, CC BY-NC-SA 4.0) for direct tablet, KWIC context, site, series, scribal-hand, and SQL querying.

## Purpose as a Firewalled Control Layer

The Linear B onomasticon serves as a comparative baseline for Aegean Bronze Age naming, not as a translation oracle for Linear A:

- Quantifies the sharp Knossos vs. Mainland non-Greek substrate split across tablet series, scribal hands, and Wilson (1977) Cretan geographical groups.
- Tracks the **92** active intact Linear B names containing undeciphered signs (`*18`–`*89`), heavily concentrated at Knossos (**63/92 = 68.5%**).
- Links exact and stem-level Linear A ↔ Linear B onomastic overlaps read-only while enforcing a hard methodological firewall between the two scripts (`merge_into_linear_a: false`).

## Authority Hierarchy & Enrichment Layers

1. **DMic I–II + DMic Suplemento (2020)**—authority of record for Mycenaean Greek lexical classification, full-body Greek certainty, and non-Greek apparatus tags. DMic Supl. 2020 `Nueva redacción:` rewrites supersede DMic I–II for both classification and `greek_certainty`. When DMic I–II or Supl. 2020 classifies a lemma strictly as a non-name (substantive, verb, or non-onomastic adjective), DMic overrides lower layers (propagating across cross-referenced inflected forms); patronymic and ethnic adjectives are explicitly admitted (`e-te-wo-ke-re-we-i-jo`, `ku-sa-me-ni-jo`, `di-ka-ta-jo`, `a-mi-ni-si-jo`).
2. **DMic Editorial Body vs. Footnote Policy**—only DMic / DMic Supl. editorial **body** family tags auto-seed `language_affiliation` at `CANDIDATE` (two stand without a curated override, `a-pa-ri-ka-na-we-ja` and `qi-zo`, both `aegean`). **Footnote-only** multilingual apparatus mentions (negated citations and cult-parallel noise filtered) remain `language_affiliation: "unknown"` until manually adjudicated (`aegean`: 17, `anatolian`: 6, `egyptian`: 2, `semitic`: 1), while queryable via `--dmic-tag`.
3. **Killen (2024) *New Documents* Glossary (`pp. 921–1056`)**—covers complete Mycenaean words up to 2018 (post-1993 Thebes, Khania, Iklaina, Hagios Vasileios; 2,419 matched). Bare morphological endings (`*-ēwei*`, `*-tāo*`) never trigger Greek certainty, and explicit non-name grammatical glosses block spurious V&C/`linearb.xyz` name tags.
4. **Nakassis (2013) Pylos Prosopography (`pp. 187–414`, 964 entries)**—strict read-only enrichment overlay (`861` Pylos personal-name/patronymic tokens matched), adding certainty grades, `min/max/probable` distinct-individual counts, 17 deterministic social/economic roles (strictly guarded against Knossos collector comparanda), and Hither/Further Province places. Never overrides `greek_certainty` (Nakassis p. 187 n. 3 notes his Greek renderings are secondary from DMic/LGPN), preserving Pylos zero-Greek independence.
5. **Ventris & Chadwick (1956) & `linearb.xyz`**—secondary pedigree and additions-only delta; pre-Wingspread `pa2`/`ai`/`*85` spellings normalize to `qa`/`a3`/`au`. Because Ventris & Chadwick (1956, p. 93) warn that their 666-name index is curated toward Greek-interpretable names, V&C-only Greek proposals never exceed `greek_certainty: "hedged"`.

## Schema

Each record in `entries[]` is uniquely keyed by canonical hyphenated lowercase `token` (ASCII subscripts `₀–₉ → 0–9`):

| Field | Type | Description |
| --- | --- | --- |
| `token`, `normalized` | string | Canonical hyphenated Linear B form and punctuation-stripped join key |
| `consonantal_skeleton` | string | Hyphenated consonantal skeleton via strict Linear B values; undeciphered `*NN` signs retained verbatim |
| `lb_key` | string | Greek-spelling lookup key for LSJ comparison (`""` if fragmentary, undeciphered, or unmappable) |
| `unicode` | string | Linear B Unicode sequence |
| `intact` | boolean | `true` iff every sign is a valid modern ASCII LB syllabogram or `*NN`, free of brackets/editorial markers, and not flagged as a partial word-beginning |
| `damos_edge_broken_only` | boolean | `true` iff every DAMOS occurrence of the token opens with `]` or closes with `[`; `intact` and its denominators stay as they are |
| `suppressed_in_dmic_supl_2020` | boolean | `true` iff DMic Supl. 2020 issues a true `Suprímase el artículo` replacement to a different lemma (33 entries: 8 intact, 25 fragmentary); excluded from intact benchmark denominators |
| `name_type` | array | Non-empty Mycenological codes (`MN`, `WN`, `PN`, `TN`, `ethn`, `DN`, `patronymic`, `oxen`, `uncertain_name`) |
| `name_categories` | array | Non-empty human-readable tags (`personal_name`, `place_name`, `theonym`, `ethnonym`, `patronymic`, `ox_name`, `uncertain_name`) |
| `gender` | string \| null | Personal-name gender derived deterministically from `name_type` (`male`, `female`, `mixed`, `unspecified`, or `null` for non-personal names) |
| `sites`, `site_counts` | array / object | Site codes sorted by descending DAMOS occurrence count (`KN`, `PY`, `TH`, `MY`, `TI`, `KH`, `MI`, `EL`, `MA`, `IK`, `VOL`, `HV`, `ARM`) |
| `tablet_series`, `administrative_domains` | array | Tablet series codes and administrative domains from DAMOS |
| `prosopographical_slices` | array | Deterministic stratum tags: `kn_rct`, `kn_da_dg`, `kn_ap`, `kn_ak`, `kn_collectors`, `kn_d_dual_role`, `py_an`, `py_cn`, `py_jn` |
| `morphological_tags` | array | 17 scholarship-vetted morphological/comparative registries (`aegean_to_anthroponym`, `aegean_ssos_sa_suffix`, `greek_poetic_compound`, `foreign_ethnic_immigrant`, `aegean_mo_series`, `graeco_anatolian_interchange`, `aegean_to_so_alternation`, `aegean_to_toponym`, `aegean_u_stem`, `aegean_ta_anthroponym`, `la_u_to_lb_o_thematization`, `minoan_disyllabic_i_stem`, `pastoral_occupational_name`, `aegean_zo_za_suffix`, `aegean_daro_maro`, `aegean_ntho_toponym`, `minoan_reduplicated_name`) |
| `scribal_hands`, `attestations` | array | Sorted scribal hands and up to 50 unique `document_id.line_id` locators |
| `frequency`, `source_verified_count` | integer | DAMOS occurrence count and `DAMOS_VERIFIED_*` / `PTT3_VERIFIED_*` subset |
| `undeciphered_signs` | array | Undeciphered signs (`*18`–`*89`) present in `token`; the values proposed for them are in [[data/share-alike/linear-b/linear_b_sign_values\|linear_b_sign_values.json]] |
| `greek_certainty`, `greek_candidates` | string / array | `unhedged`, `hedged`, `footnote_only`, or `none`, plus deduplicated Greek headword candidates |
| `language_affiliation`, `affiliation_evidence` | string | Controlled family (`mycenaean_greek`, `aegean`, `anatolian`, `semitic`, `egyptian`, `cypriot`, `hurrian`, `unknown`) and provenance code |
| `confidence_tier` | string | `CONFIRMED`, `PROBABLE`, `CANDIDATE`, `SPECULATIVE`, or `UNANALYZED` |
| `la_counterpart` | object \| null | Read-only Linear A match (`exact`, `exact_lexicon`, or `stem_variant`, intact tokens only) |
| `etymology` | object | `{primary_proposal, root, meaning, rivals[], notes}` (`"Rival:"` prefix enforced on all `rivals[]`) |
| `compared_forms` | array | Attributable source-level comparisons `{form, language, source, attribution, status, note, project_reading?}` (`status` in `candidate`, `speculative`, `weak`, `rejected`, `held`, `control`), independent of `language_affiliation` |
| `authority_citations` | object | Structured citation pointers for `dmic`, `dmic_supl_2020`, `killen_2024`, `nakassis_2013`, `vc1956`, `linearb_xyz`, and `literature[]` |
| `reading_corrections` | array | On the entries whose tablet a later edition reads otherwise: `{tablet, reading, former_reading, source, note}` |
| `provenance` | string | `auto_seeded`, `override_curated`, or `adjudicated` |

## What Ships and What Is Withheld

No verbatim prose from closed scholarly works ships in Kaphtor. Closed handbooks are represented strictly by work, lemma, printed page, and structured analytical codes:

| Ships | Withheld |
| --- | --- |
| Canonical `token`, `normalized`, `consonantal_skeleton`, `lb_key`, `unicode`, `intact`, `suppressed_in_dmic_supl_2020`, `name_type`, `name_categories`, `gender` | `dmic.classification` and `dmic.non_greek_excerpts` (DMic I–II Spanish body and footnote prose) |
| DAMOS site counts, tablet series, administrative domains, scribal hands, attestations, and `source_verified_count` (CC BY-NC-SA 4.0) | `dmic_supl_2020.classification` and `dmic_supl_2020.non_greek_excerpts` (DMic Suplemento 2020 Spanish prose) |
| `dmic` and `dmic_supl_2020` lemma, volume, printed page, action, rewrite/status flags, `suppressed_to`, and structured family tag codes | `killen_2024.gloss` (Killen 2024 *New Documents* Glossary English prose) |
| `killen_2024` printed page (`921–1056`) | `nakassis_2013.summary` and `nakassis_2013.identification` (Nakassis 2013 prosopographical prose) |
| `nakassis_2013` entry number, headword, extrapolated nominative, printed page (`187–414`), Greek rendering, certainty grade, distinct-individual counts, roles, places, provinces, and attested forms | `vc1956.interpretation` (Ventris & Chadwick 1956 index prose) |
| `greek_certainty`, deduplicated `greek_candidates`, `prosopographical_slices`, `morphological_tags`, read-only `la_counterpart`, and `di Mino` CC BY 4.0 adjudications in `linear_b_name_etymologies.json` | `linearb_xyz.gloss` (third-party web glosses without explicit licence) and private build paths/source IDs |

## Live Distribution & Scholarly Baseline Convergence

- **Totals:** **3,430** entries (**2,549** intact [2,541 active + 8 DMic Supl. suppressed], **881** fragmentary/editorial).
- **By `name_categories` (intact):** `personal_name` **1,999** active (**2,007** intact; `gender`: `male` 1,714, `female` 166, `mixed` 19, `unspecified` 108), `place_name` **432**, `ethnonym` **158**, `theonym` **64**, `patronymic` **13**, `ox_name` **7** (`a3-wa`, `a3-wo-ro`, `ke-ra-no`, `po-da-ko`, `to-ma-ko`, `wo-no-qo-so`, `wo-no-qo-so-qe`), `uncertain_name` **56** (`*34-ke-te-si`, `*47-ta-qo`, `*83-re-te`, `a-mi-ke-te-to`, `a-ra-ka-te-ja`, `a-ro-wo`, `a2-te-po`, `da-i-ja-ke-re-u`, `e-ke-ja`, `e-ke-si-qe`, `e-ra-wo`, `e-re-u-te-ri`, `e-sa-re-u`, `i-e-re-u`, `i-jo`, `i-qo-qe`, `ka-pa`, `ke-do-si-ja`, `ki-ra-qe`, `ko-i-no`, `ko-ro-qe`, `ku-ne`, `ku-no`, `ma-ka`, `o-da-a2`, `o-ka`, `o-na`, `o-pe-ro`, `o-pi-e-de-i`, `o-pi-me-ne`, `pa-da-je-u`, `pa-ko-we`, `pa-zo-jo`, `pe-qo-ta`, `pe-re-ku`, `pe-re-ku-ta`, `po-ro`, `po-ti-ni-ja-we`, `po-ti-ro`, `po-ti-ni-ja-we-jo-jo`, `qa-si-re-u`, `qe-to`, `qo-we`, `ro-zo`, `sa-pa-ka-te-ri-ja`, `te-i-ja`, `te-o`, `te-u-ta-ra-ko-ro`, `ti-ta-ma-i`, `to-ko-so-ta`, `wa-na-ka`, `wa-na-so`, `wa-na-so-i`, `we-a-re-pe`, `we-ke-i-ja`, `wo-zo-me-na`).
- **By `language_affiliation` (intact / total):** `unknown` 596 / 1,448; `mycenaean_greek` 1,367 / 1,395; `aegean` 236 / 236; `semitic` 247 / 248; `hurrian` 56 / 56; `anatolian` 39 / 39; `cypriot` 3 / 3; `egyptian` 5 / 5.
- **By `confidence_tier` (total):** `CONFIRMED` 65, `PROBABLE` 458, `CANDIDATE` 895, `SPECULATIVE` 587, `UNANALYZED` 1,425.
- **Source-level comparisons (`compared_forms`):** **3,819** attributable comparisons across **1,392** entries (**416** of them keep `provenance: "auto_seeded"`, so comparisons never force premature `language_affiliation` changes).
- **KN vs. PY zero-Greek floor (active intact PNs):** KN **39.2%** (`419/1,068`) vs. PY **17.3%** (`146/843`)—**2.26×** ratio (`kn_ap`: 60, `kn_ak`: 14, `kn_da_dg`: 279, `kn_rct`: 243, `kn_collectors`: 30, `kn_d_dual_role`: 4; active undeciphered signs: 92 intact, **63/92 = 68.5%** at KN).

| Metric / Stratum | Published Scholarship | Shipped Onomasticon (Active `intact: true`) |
| --- | --- | --- |
| Total Linear B onomastika | Bartoněk (2003, pp. 400–402): ~2,450; Meissner (2019a): ~1,930 PNs | **2,541** active intact (2,549 intact / 3,430 total) |
| Corpus-wide interpretable vs. opaque | Bartoněk (2003): 28.6% interpretable (~12.2% exact Greek), ~71.4% opaque | `unhedged` 367 (14.4%) + `hedged` 852 (33.5%); `footnote_only` 529 (20.8%) + `none` 793 (31.2%) = **52.0%** without body Greek |
| Knossos (`KN`) intact PNs | Firth (2016, pp. 383–384, 400): **43–44% non-Greek** (57% A / 56% B, RS 13/4); Morpurgo Davies (1999): 59% overall | **39.2%** zero-Greek floor (`419/1,068`); **61.0%** `none`+`fn`; live `onomasticon-firth`: **42.7% A / 41.3% B** non-Greek |
| Pylos (`PY`) intact PNs | Firth (2016, pp. 383–384, 400): **12–16% non-Greek** (88% A / 84% B, RS 8/4) | **17.3%** zero-Greek floor (`146/843`); **KN/PY = 2.26×**; live `onomasticon-firth`: **10.3% A / 13.3% B** non-Greek |
| Knossos `Ap` textile women | Baumbach: 82% non-Greek; Firth (2016, pp. 382, 399): **70% A / 63% B non-Greek** | `kn_ap` (*n* = 60): **50.0%** `none`, **78.3%** `none`+`fn` |
| Knossos `Da–Dg` shepherds | Ilievski (1992): 56% non-Greek; Firth (2016): **65% A / 63% B non-Greek**; Civitillo (2025, pp. 4–5, 9): 57–59% unidentified/hapax | `kn_da_dg` (*n* = 279): **33.0%** `none`, **55.9%** `none`+`fn` |
| Knossos RCT & collectors | Firth (2016): KN `Sc+Vc(1)` **10–11% non-Greek**; KN 2-sign **95–96% non-Greek**; KN `-i` stems **94% non-Greek** | `kn_rct` (*n* = 243): **32.1%** `none`; `kn_collectors` (*n* = 30): **10.0%** `none` (36.7% `none`+`fn`) |
| Toponyms (`TN`) | Bartoněk (2003): ~82% opaque/non-Greek; Firth (2016, p. 399): KN toponyms **99.5% non-Greek** | Active intact `place_name` (*n* = 432): **32.6%** `none`, **53.7%** `none`+`fn` |
| Undeciphered signs (`*18`–`*89`) | Judson (2020): KN holds 54.8% of attestations, 87.1% in proper names vs. 2.1% in appellatives | **92** active intact entries; **63/92 (68.5%)** attested at KN |
| Astour (1965) KN Semitic/Hurrian list | Firth (2016, pp. 382, 398–399): **48% Greek (Method A) / 70% Greek (Method B)**—indistinguishable from baseline KN men's names | — |

## Regional Cretan Variation & Prothetic-`a` Diagnostic (Firth 2016)

Firth's (2016, pp. 388–395) 13-bucket sign-frequency analysis across **Wilson (1977)** toponym groups (excluding `kn_collectors` and self-matching toponyms per Firth pp. 385, 388, 398) exposes an intra-Cretan free-vowel cleavage mirrored in Linear A:

- **Wilson Group I (Phaistos / Mesara, incl. Haghia Triada: `da-wo`, `da-*22-to`, `e-ko-so`, `e-ra`, `pa-i-to`, `ku-ta-to`):** Firth 10.2% free vowels (Method C 40% Gk / 60% HT / 0% non-HT).
- **Wilson Group III (Tylisos / central-north Knossos: `a-ka`, `pu-so`, `qa-mo`, `qa-ra`, `ru-ki-to`, `su-ri-mo`, `ti-ri-to`, `tu-ri-so`, `u-ta-no`):** Firth 10.7% free vowels (Method C 39% Gk / 51% HT / 10% non-HT).
- **Wilson Group II (`pu-na-so`, `ra-ja`, `ra-su-to`, `ra-to`, `ri-jo-no`, `tu-ni-ja`, `do-ti-ja`):** Firth 15.9% free vowels (Method C 40% Gk / 13% HT / 47% non-HT).
- **Linear A parallel (Firth Tables 14, 16–17):** Haghia Triada Linear A shows 7.84% free vowels (7.2% initial `a-`) vs. non-Haghia Triada Linear A 15.63% (23.7% initial `a-`), while consonant profiles remain close—pointing to a regional Minoan prothetic-`a` convention carried into Mycenaean Knossos. Run `tools/linear_a/linear_b_query.py onomasticon-firth --kn-regions` to compute live directly against `linear_b_tokens.jsonl`.

## Methodological Guardrails & Firewall Rules

1. **Civitillo (2025, pp. 7–14) on Knossos naming:** Never equate `greek_certainty == "none"` or `kn_da_dg` with ethnic Minoan identity or servile status. Linear B spelling neutralization leaves ~59% of Knossos `D`-series names ambiguous, lower-rank individuals adopt prestige Greek names, elites adopt local names, and Knossos `D`-series "shepherds" were largely flock supervisors/contractors (including dual-role collector+shepherds `wi-jo-qo-ta`, `a-no-qo-ta`, `ka-to`/`ka-to-ro`).
2. **Anatolian contact gate (Merlin & Obrador-Cursach 2025, pp. 319–337; Gális 2026, pp. 45–90, 119–127, 175–177):** Enforce Hajnal's three-part gate (explicit phonological adaptation + source-language traces, semantic match, and absence of a third-language rival), separate Bronze Age from Iron Age contact, track bidirectional **Greek → Anatolian** name interchange (`graeco_anatolian_interchange`, 14 tokens: `a-re-ka-sa-da-ra ~ Alaksandus`, `a-ka-wi-ja-de ~ Aḫḫiyawā`, `a-te-re-wi-ja ~ Attarissiyas`, `e-te-wo-ke-re-we-i-jo ~ Tawagalawas`, `mo-qo-so ~ Mukšuš`), and do not collapse Semitic loans or Near Eastern *Wanderwörter* into Anatolian.
3. **Linear A ↔ Linear B firewall:** `la_counterpart` is a read-only overlay (**31** intact [**30** active]: **16** `exact`, **1** `exact_lexicon`, **14** `stem_variant` [13 active + 1 suppressed `ma-di-jo`]). Linear A readings never auto-assign Linear B `language_affiliation`. A curated override may enter a name as `semitic` when the lexicon reads the matching Linear A word as Semitic, with `affiliation_evidence: "la_exact_counterpart_semitic"`, a tier of `SPECULATIVE` at most and at least one `"Rival:"`, Aegean or Greek. The match is sign for sign (`da-i-pi-ta`) or differs only in the ending (`ta-na-to` beside TA-NA-TE, `su-ki-ri-to` beside SU-KI-RI-TA). A place keeps the tier of its identification, so `se-to-i-ja` and `su-ki-ri-ta` are `CONFIRMED` as places, not as etymologies. These entries, and the `semitic` ones with `la_thematization_parallel`, rest on the decipherment of Linear A and never count as independent evidence for it. A twin that Linear A leaves Aegean stays `aegean` (`pa-i-to`). Any other Cretan name, `pa-de` with its exact twin PA-DE included, is `semitic` only by a curated override that states its own evidence, with its rivals where there are any (`ko-no-so`, k-n-s 'to gather'; `da-pu2-ri-to-jo`, *duburīt* 'she of the sanctuary'; `pa-de`, the god's name *Padī*).
4. **Toponyms, their inflected forms and their ethnics:** an inflected form of a toponym (`-de`, `-qe`, `-pi`, `-i`, genitives) takes the toponym's `language_affiliation`. A curated ethnic with a Greek suffix (`-ios`, `-iā`, `-eios`, `-aios`, `-eus`) also takes the toponym's layer, since the suffix is Greek and the base is the place name, and its tier is no higher than the toponym's. So `pa-i-ti-jo`, `qa-mi-jo` and `tu-ri-si-jo` are `aegean`, and `ko-no-si-jo`, `di-ka-ta-jo` and `su-ki-ri-ta-jo` are `semitic`. The same holds for a place outside Crete whose layer is known (`a3-ku-pi-ti-jo`, `ku-pi-ri-jo`, `mi-ra-ti-ja`, `u-ru-pi-ja-jo`). Where the toponym's layer is unknown, a curated ethnic is `mycenaean_greek` for its suffix (`a-pu2-ka`). Ethnics not yet adjudicated stay `unknown`.

## CLI, SQL & Validation

```bash
# Inscription corpus lookup, KWIC context, site/series/scribe & SQL (5,932 DAMOS documents)
uv run --no-sync python tools/linear_a/linear_b_query.py status --pretty
uv run --no-sync python tools/linear_a/linear_b_query.py inscription "PY Tn 316"
uv run --no-sync python tools/linear_a/linear_b_query.py search po-ti-ni-ja --site KN --pretty
uv run --no-sync python tools/linear_a/linear_b_query.py context pa-si-te-o-i
uv run --no-sync python tools/linear_a/linear_b_query.py site TH --series Fq --docs
uv run --no-sync python tools/linear_a/linear_b_query.py scribe 103
uv run --no-sync python tools/linear_a/linear_b_query.py word pa-de --exact

# Onomasticon lookup & filter via linear_b_query.py
uv run --no-sync python tools/linear_a/linear_b_query.py onomasticon --token da-i-pi-ta
uv run --no-sync python tools/linear_a/linear_b_query.py onomasticon --category theonym --intact-only
uv run --no-sync python tools/linear_a/linear_b_query.py onomasticon --category personal_name --gender female --site KN --stats
uv run --no-sync python tools/linear_a/linear_b_query.py onomasticon --site PY --role collector --intact-only
uv run --no-sync python tools/linear_a/linear_b_query.py onomasticon --dmic-tag anatolian
uv run --no-sync python tools/linear_a/linear_b_query.py onomasticon --morph-tag graeco_anatolian_interchange
uv run --no-sync python tools/linear_a/linear_b_query.py onomasticon --la-overlap
uv run --no-sync python tools/linear_a/linear_b_query.py onomasticon --compared-form A-KI-RU-UM

# Full comparative dossier (DMic/Supl./Killen/Nakassis pointers, LSJ lb_key, multi-family skeletons, LA counterpart)
uv run --no-sync python tools/linear_a/linear_b_query.py onomasticon-analyze e-te-wo-ke-re-we-i-jo
uv run --no-sync python tools/linear_a/linear_b_query.py onomasticon-analyze da-i-pi-ta --emit-override

# Firth (2016) 13-bucket Greekness & Wilson (1977) Cretan regional free-vowel diagnostic
uv run --no-sync python tools/linear_a/linear_b_query.py onomasticon-firth --site KN --category personal_name
uv run --no-sync python tools/linear_a/linear_b_query.py onomasticon-firth --kn-regions

# Cross-script LA <-> LB overlap & SQL via DuckDB (lq.py)
uv run --no-sync python tools/linear_a/lq.py lb-overlap
uv run --no-sync python tools/linear_a/lq.py sql "SELECT site, COUNT(*) AS docs FROM linear_b_documents GROUP BY 1 ORDER BY 2 DESC LIMIT 10"
uv run --no-sync python tools/linear_a/lq.py sql "SELECT cat AS category, COUNT(*) AS n FROM linear_b_onomasticon, UNNEST(name_categories) AS t(cat) WHERE intact AND NOT suppressed_in_dmic_supl_2020 GROUP BY 1 ORDER BY 2 DESC"

# Integrity, firewall, MANIFEST pin & closed-source prose-leak validator
uv run --no-sync python tools/linear_a/validation/check_linear_b_onomasticon.py
```

The dataset's datasheet [[data/share-alike/linear-b/_index|data/share-alike/linear-b/_index.md]] and `MANIFEST.json` give the exact SHA-256 pins and dual-licence terms, and [[docs/bibliography|bibliography]] lists the cited works.
