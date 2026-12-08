---
name: docs/cretan-hieroglyphic-guide
title: "Cretan Hieroglyphic Research & Maintenance Guide"
desc: "How the Cretan Hieroglyphic reference layer (129 signs, 397 inscriptions, 47 sign values, 165-entry lexicon, 93 tiered translations) is structured, which data files to study and update, and the anti-circularity, hub-control, Ventris C-grid, and tiering rules enforced by kaphtor gate."
tags: [docs, cretan-hieroglyphic, linear-a, aegean, methodology]
authors: "di Mino"
created: 2026-12-02T20:30:00Z
updated: 2026-12-16T17:26:27Z
---

# Cretan Hieroglyphic Research & Maintenance Guide

[[docs/_index|..]]

The Cretan Hieroglyphic reference layer lives in [[data/linear-a/cretan-hieroglyphic/_index|data/linear-a/cretan-hieroglyphic/]] under CC BY 4.0 (with quantitative benchmarks and negative controls documented in [[docs/cretan-hieroglyphic-statistics|docs/cretan-hieroglyphic-statistics]]). It operationalizes the Bronze Age Cretan scribal continuum (~96 CH syllabograms + ~33 logograms/fractions = 129 working signs refined into ~75–85 active Linear A syllabograms) while maintaining a strict anti-circularity firewall (`merge_into_linear_a: false`, `promotion_allowed: false`): Cretan Hieroglyphic hypotheses never mutate Linear A corpus readings or language-identification tests.

## 1. Files to Study and Update

When analyzing Cretan Hieroglyphic signs, word sequences, sound-value gaps, or inscription readings, inspect and synchronize these files in lockstep:

| File (`data/linear-a/cretan-hieroglyphic/`) | Role | When to update |
| --- | --- | --- |
| `cretan_hieroglyphic_signs.json` | 129 CHIC sign records (`CH_001`–`CH_309`), CHIC 1996 *Planches des signes* verified visual labels (`36/36` active signs audited), `G`-series PUA codepoints, corpus frequencies, positional stats, and cross-script comparanda. | When refining sign metadata, visual identifications, or corpus frequencies. |
| `cretan_hieroglyphic_inscriptions.json` | Full 397-record corpus (331 CHIC + 64 post-CHIC incl. Petras archive & cemetery seals, Mt. Vrysinas prism, Mt. Juktas cushion seal, Katalimata Chamaizi vase, Knossos Bougada Metochi, & Palaikastro Seal 484 + Archanes formula & Arkalochori axe). | When adding verified post-CHIC editions, transcription corrections, or apparatus notes. |
| `cretan_hieroglyphic_sign_values.json` | `47` tiered phonetic/logographic sign values (`7` PROBABLE incl. `031=re`, `038=ja`, `077=ru`, `10` CANDIDATE incl. two-valued `005=ṯ/z`, `013=ra`, `034=su`, `039=di`, `047=ka`, `054=ma`, `073=ku`, `30` SPECULATIVE incl. `025=a₂ (ḥa)`, `058=tu`, `041=nu`, `002=pu`, `006=qa`, `021=pu₂`, `063=ko`, `032=ṣu`, `069=ke`, `010=ro`, `072=pa`, `012=u`, `028=u`, `053=se`, `009=i`, `070=na`, and `061=ta₂`), each sign opening with its value or `unassigned`, its alternate and rejected values below, adversarial caveats, and quarantine registry. | Only when a sign passes formal cross-media, hub-control, or crossword criteria (never skip a tier). |
| `cretan_hieroglyphic_lexicon.json` | Word-level Cretan Hieroglyphic lexicon (`165` entries: `1` tier 3 `PROBABLE`, `6` tier 2 `CANDIDATE`, `114` tier 1 `SPECULATIVE`, `44` tier 0 `UNASSIGNED` controls) modeled directly after Linear A `lexicon.json`, with corpus attestations, `DULAT`/ANE cognates, Linear A parallels, and explicit symmetric multi-family rivals. | Whenever a new CH sign-group achieves a verified or exploratory reading, or an unassigned negative control is documented. |
| `cretan_hieroglyphic_missing_sound_values.json` | 52-value Linear A syllabary coverage map weighted by Linear A corpus frequency (`39/52` values = `92.8%` of Linear A token mass covered/hypothesized; `13` missing = `11` polyvalency-underspecified `/e/`/`/o/`/homorganic slots + `2` core-3-vowel targets `wi, mu`), tracking full-syllabary hub stress-tests, 5-vowel and 3-vowel archiphonemic calibrations, Ventris consonant-skeleton locks, falsifications, and seal stratigraphy. | **Every research pass** that yields a statistically tested lead (`p_MC < 0.05` / `p_C_grid < 0.05`), falsifies a value, or uncovers a structural/phonemic split. Keep counts aligned with `sign_values.json`. |
| `cretan_hieroglyphic_translations.json` | Strictly tiered CH inscription reading and translation ledger (`93` entries: `1` tier 3 `PROBABLE`, `10` tier 2 `CANDIDATE`, `82` tier 1 `SPECULATIVE`, matching [[docs/confidence|docs/confidence]]). | Whenever a CHIC or post-CHIC inscription achieves a primary-source-verified reading with symmetric rival checks, or an exploratory template is added/falsified. |
| `cretan_hieroglyphic_ch_la_correspondences.json` | 59 scholarly CH→Linear A sign chains with Linear B controls. | When updating graphic descent attributions or correspondence confidence. |
| `cretan_regional_sign_matrix.json` | `105`-row zero-redundancy foreign-key matrix tracking CH↔LA sign presence and media stratigraphy across `10` regional corpora (`Melchert 2027 Table 2.4` local-repertoire taxonomy + `Marazzi 2027 §2.3 / Plate 3.VIII` synchronic ductus classes). | Whenever regional corpus records, CH↔LA links, or active CH sign values change. |
| `cretan_syllabogram_semitic_egyptian_words.json` & `phaistos_cretan_egyptian_anatolian_sign_bridge.json` | Semitic, Unikemet 18.0.0 Egyptian, and Kilani (2019) vocalized picture-words for all 96 CH syllabograms + 56 Phaistos–CH–Egyptian bridges, each with an `anatolian` field for the Anatolian Hieroglyphic signs that depict its subject (a striding man, an ox head, a bee, a hafted axe, a ship). | When refining pictographic identifications or primary Semitic/Egyptian acrophonic entries. |
| `MANIFEST.json` & `_index.md` | License policy, summary counts, and exact `bytes` + `sha256` pins for every file in the folder. | **Mandatory after every change** to any JSON file in this folder. |

## 2. Analytical Protocol & Evidence Standards

1. **Emblem Isolation & Seal Prestige Stratigraphy:** Distinguish frozen glyptic/palatial emblems (`CH 044` trowel 88.4% emblem-locked; `CH 005` lashed eye 80.0% emblem-locked) from open phonetic syllabograms, and separate wheel-engraved hard-stone elite seals (`044-005` `p = 0.0020`, `036-092[-031]` `p = 0.0108`, `046-044` & `CH 011` `p = 0.0319`) from soft-stone steatite/ivory workshops (`CH 095 = ra` Archanes horizon `p = 0.0430`).
2. **Full-Syllabary Hub Stress-Test, Cross-Media Hold-Outs & Word-Level Permutation Controls:** Score candidate CH sign values against the intact non-`*Za*` Linear A bigram-PMI + positional-L1 benchmark using `2,000`-trial anchor-shuffle nulls (`p_MC`) across both the full syllabary pool (catching `ra`/`ta` hub inflation) and split clay-vs-seal hold-outs, then validate word-level Linear A hits against `2,000` random draws (e.g., the 5-sign speculative domino bundle returns `0/22` valid Linear A word matches once unreadable tokens are excluded, `p_word = 1.0`, so those signs remain `SPECULATIVE` on bigram evidence alone).
3. **Internal Philological Methods Beyond Bigram PMI:** Use Kober-style minimal-pair commutation grids (`33` `≥ 3`-sign sets), Ventris `1`-slot & `2,000`-shuffle consonant-skeleton crosswords (which blindly recovered `CH 029 = te` `4/4` per-sign uncorrected `p_C_grid = 0.0475` matching `AB 04 = te`, and locked `CH 049` in the `t`-series `6/11` per-sign uncorrected `p_C_grid = 0.0425` with exact `ta` fills `ZA 10b A-MI-TA` & `KH 41 KA-TA-RE`), and clay-bar economic-regime clustering (`FIN_061` `5/5` `BULK 100+`, `CH 057=da` `8/10`).
4. **Expect CH→LA Phonemic Collapse & Distinct Allomorphs:** Co-occurring CH signs can project onto one Linear A CV series (e.g., `013`/`031 → rV`, `036`/`057 → da`, `020`/`050 → pi`, and `CH 049` vs. `CH 050` co-occurring on `12` CHIC documents including direct adjacency `049-050`, proving they are distinct phonemes—`ta`/`ti`—not allographs).
5. **Symmetric Multi-Family Rival Testing:** Every proposed CH word reading must be tested against Northwest Semitic (`DULAT`, `CUC`), East Semitic (`CAD`, Eblaite), Anatolian (Luwian/Hittite), Hurrian, Middle Egyptian, and Pre-Greek (`Beekes`). Unassigned controls (`JA-KA-KA`, `[044]-TA*`) remain visible in `cretan_hieroglyphic_lexicon.json` at `tier 0 UNASSIGNED`. A sign group that recurs in Linear A with no reading on record stays in the lexicon as a term of the Aegean layer (`RA-TI*`).
6. **Out-of-Sample Post-CHIC Validation & Unified Ascending Tier Scale:** Test CHIC hypotheses against post-CHIC archives (Petras MM IIB archive & cemetery seals, Mt. Vrysinas Peak Sanctuary, Palaikastro Seal 484) and enforce Linear A's ascending scale (`tier 0 UNASSIGNED`, `tier 1 SPECULATIVE`, `tier 2 CANDIDATE`, `tier 3 PROBABLE`, `tier 4 CONFIRMED`). Never let a reading using `SPECULATIVE` signs exceed `tier 1 SPECULATIVE`.
7. **Intact-Only Positional-Doublet Gate (`Melchert 2027, Tables 2.1–2.3`):** Before claiming any minimal-pair lexical doublet or vowel/glide/allograph split in CH or Linear A, strip all bracketed (`[...]`), queried (`?`), surface-damaged (`𐝫`), and ligatured tokens and verify positional independence (`χ²`, `L1`), same-word contrast, and exact intact document provenance.
8. **Phonotactic Reduction Before Morphological Splitting (`Schirru 2027, §§3–5`):** Before positing unrelated suffixal morphemes or foreign loan endings across CH and Linear A, test candidate alternants for regular stem-final vowel conditioning on intact tokens (e.g., Linear A `-RE` `0/22` after front `{e,i}`, Fisher `p = 0.00004`, replicated on CH `-031` `9/10` back/low; Linear A `-NA` vs. `-NE`, `p = 0.04834`) and prioritize shared bound-affix paradigms over isolated lexical lookalikes.
9. **Onomastic Firewall & Contact-Stratum Ablation (`Kerr 2027, p. 159`; `Maras 2027, p. 203`; `Persig 2027`):** Evaluate matrix-language affiliation strictly after separating the onomastic firewall (`personal_name`, `toponym`, `theonym`, `gentilic`, `epithet`), technical commodity loans, ritual/court register, and unintegrated hapaxes—personal names alone never prove or falsify the matrix administrative language.
10. **Functional Institutional Glosses & Syntax-Gate Discipline (`Maras 2027, §§6–7`; `Tronci 2027`):** Validate ritual dedications against Maras's 4-slot `'Sacred Coefficient'` while keeping restored brackets (`[...]`) visible; render administrative/court offices by functional institutional equivalence (`Pyrgi` rule) rather than 1:1 constitutional labels; and disqualify bookkeeping lists/tallies as free narrative word-order evidence while auditing explicit finite verbal-stem claims against intact signs.

## 3. CLI Queries & Verification Gate

```bash
uv run --no-sync tools/linear_a/cretan_hieroglyphic_lookup.py --list
uv run --no-sync tools/linear_a/cretan_hieroglyphic_lookup.py CH_042
uv run --no-sync tools/linear_a/cretan_hieroglyphic_lookup.py --missing-sounds missing
uv run --no-sync tools/linear_a/cretan_hieroglyphic_lookup.py --completion-audit
uv run --no-sync pytest -q tests/linear_a/test_cretan_hieroglyphic_lookup.py
uv run --no-sync kaphtor gate
```

After editing any file under `data/linear-a/cretan-hieroglyphic/`, always recompute exact `bytes` and `sha256` entries in `MANIFEST.json`, update `_index.md` if counts or files changed, rebuild generated Fractal Wiki pages (`python3 -m tools.views.build --data data/linear-a --out wiki --write` and `wiki update`), verify zero forbidden private paths or internal run labels exist, and run `kaphtor gate`.

## 4. Fractal Wiki Views & Companion Sign Browser

- **Fractal Wiki tree (`[[wiki/aegean/cretan-hieroglyphic/_index|wiki/aegean/cretan-hieroglyphic/]]`):** Generated idempotently by `tools/views/aegean.py` with recursive `_index.md` spines, `<!-- BEGIN/END kaphtor:record -->` fences, and bidirectional wikilinks across `signs/` (`129` sign pages), `inscriptions/` (`397` inscription pages, embedding tiered translations and attested lexicon entries), `lexicon/` (`146` word pages cross-linked to component CH signs, CHIC/post-CHIC attestations, primary ANE sources, symmetric rivals, and verified `wiki/linear-a/` parallels), plus top-level indexes `sign_index.md`, `lexicon_index.md`, `translations.md`, `by_site.md`, and `by_category.md`.
- **Companion interactive sign browser:** A standalone visual HTML browser (`hieroglyph-sign-browser.html`, covering Cretan Hieroglyphic, Phaistos Disc, Anatolian Hieroglyphic, and Egyptian Hieroglyphic signs with live tier/crossword notes) is maintained as a local resource of Tom di Mino outside this repository.
