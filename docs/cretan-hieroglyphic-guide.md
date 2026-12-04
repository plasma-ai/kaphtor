---
name: docs/cretan-hieroglyphic-guide
title: "Cretan Hieroglyphic Research & Maintenance Guide"
desc: "How the Cretan Hieroglyphic reference layer (129 signs, 387 inscriptions, 48 sign values, 58-entry lexicon, 27 tiered translations) is structured, which data files to study and update, and the anti-circularity, hub-control, Ventris C-grid, and tiering rules enforced by kaphtor gate."
tags: [docs, cretan-hieroglyphic, linear-a, aegean, methodology]
authors: "di Mino"
created: 2026-12-02T20:30:00Z
updated: 2026-12-04T15:30:01Z
---

# Cretan Hieroglyphic Research & Maintenance Guide

[[docs/_index|..]]

The Cretan Hieroglyphic reference layer lives in [[data/linear-a/cretan-hieroglyphic/_index|data/linear-a/cretan-hieroglyphic/]] under CC BY 4.0. It operationalizes the Bronze Age Cretan scribal continuum (~96 CH syllabograms + ~33 logograms/fractions = 129 working signs refined into ~75–85 active Linear A syllabograms) while maintaining a strict anti-circularity firewall (`merge_into_linear_a: false`, `promotion_allowed: false`): Cretan Hieroglyphic hypotheses never mutate Linear A corpus readings or language-identification tests.

## 1. Files to Study and Update

When analyzing Cretan Hieroglyphic signs, word sequences, sound-value gaps, or inscription readings, inspect and synchronize these files in lockstep:

| File (`data/linear-a/cretan-hieroglyphic/`) | Role | When to update |
| --- | --- | --- |
| `cretan_hieroglyphic_signs.json` & `.index.json` | 129 CHIC sign records (`CH_001`–`CH_309`), CHIC p. 17 visual labels, `G`-series PUA codepoints, corpus frequencies, positional stats, and cross-script comparanda. | When refining sign metadata, visual identifications, or corpus frequencies. |
| `cretan_hieroglyphic_inscriptions.json` | Full 387-record corpus (331 CHIC + 54 post-CHIC incl. Petras archive & Vrysinas prism + Archanes formula + Arkalochori axe). | When adding verified post-CHIC editions, transcription corrections, or apparatus notes. |
| `cretan_hieroglyphic_sign_values.json` | `48` tiered phonetic/logographic sign-value proposals (`4` PROBABLE, `10` CANDIDATE, `24` SPECULATIVE, `10` REJECTED; `38` active; `070=na` and word-final `061=-t` are entered on readings, against the distributional tests), Expanded-14 core, cross-media hub-proof & Ventris C-grid leads, adversarial caveats, and quarantine registry. | Only when a sign passes formal cross-media, hub-control, or crossword criteria (never skip a tier). |
| `cretan_hieroglyphic_lexicon.json` | Word-level Cretan Hieroglyphic lexicon (`58` entries: `1` tier 3 `PROBABLE`, `7` tier 2 `CANDIDATE`, `44` tier 1 `SPECULATIVE`, `6` tier 0 `UNASSIGNED` controls) modeled directly after Linear A `lexicon.json`, with auto-populated attestations, `DULAT`/ANE cognates, Linear A parallels, and explicit symmetric 5-family rivals. | Whenever a new CH sign-group achieves a verified or exploratory reading, or an unassigned negative control is documented. |
| `cretan_hieroglyphic_missing_sound_values.json` | 52-value Linear A syllabary coverage map weighted by Linear A corpus frequency, tracking Full-48 hub stress-tests, `Exp18` domino breaks, Ventris consonant-skeleton locks, falsifications, and seal stratigraphy. | **Every research pass** that yields a statistically tested lead (`p_MC < 0.05` / `p_C_grid < 0.05`), falsifies a value, or uncovers a structural/phonemic split. Keep counts aligned with `sign_values.json`. |
| `cretan_hieroglyphic_translations.json` | Strictly tiered CH inscription reading and translation ledger (`27` entries: `1` tier 3 `PROBABLE`, `10` tier 2 `CANDIDATE`, `16` tier 1 `SPECULATIVE`, matching [[docs/confidence|docs/confidence]]). | Whenever a CHIC or post-CHIC inscription achieves a primary-source-verified reading with symmetric rival checks, or an exploratory template is added/falsified. |
| `cretan_hieroglyphic_ch_la_correspondences.json` | 40 scholarly CH→Linear A sign chains with Linear B controls. | When updating graphic descent attributions or correspondence confidence. |
| `cretan_syllabogram_semitic_egyptian_words.json` & `phaistos_cretan_egyptian_sign_bridge.json` | Semitic, Unikemet 18.0.0 Egyptian, and Kilani (2019) vocalized picture-words for all 96 CH syllabograms + 56 Phaistos–CH–Egyptian bridges. | When refining pictographic identifications or primary Semitic/Egyptian acrophonic entries. |
| `MANIFEST.json` & `_index.md` | License policy, summary counts, and exact `bytes` + `sha256` pins for every file in the folder. | **Mandatory after every change** to any JSON file in this folder. |

## 2. Analytical Protocol & Evidence Standards

1. **Emblem Isolation & Seal Prestige Stratigraphy:** Distinguish frozen glyptic/palatial emblems (`CH 044` trowel 88.4% emblem-locked; `CH 005` eye/leaf 80.0% emblem-locked) from open phonetic syllabograms, and separate wheel-engraved hard-stone elite seals (`044-005` `p = 0.0020`, `036-092[-031]` `p = 0.0108`, `046-044` & `CH 011` `p = 0.0319`) from soft-stone steatite/ivory workshops (`CH 095 = ra` Archanes horizon `p = 0.0430`).
2. **Full-48 Hub Stress-Test, Cross-Media Hold-Outs & Word-Level Permutation Controls:** Score candidate CH sign values against the intact non-`*Za*` Linear A bigram-PMI + positional-L1 benchmark using `2,000`-trial anchor-shuffle nulls (`p_MC`) across BOTH the full 48-syllable pool (catching `ra`/`ta` hub inflation) and split clay-vs-seal hold-outs, then validate word-level Linear A hits against `2,000` random draws (e.g., `Exp18` 5-sign domino bundle: `4/22` exact LA hits vs. null `1.28`, `p_word = 0.0320`; honest caveat: all `4` hits are `2`-syllable words, `0/11` `≥ 3`-syllable, so `p_word` is not fully independent of bigram selection). Stop bigram dominoes once `Free-27` saturates (`0` sharp winners beyond `Exp23`).
3. **Internal Philological Methods Beyond Bigram PMI:** Use Kober-style minimal-pair commutation grids (`33` `≥ 3`-sign sets), Ventris `1`-slot & `2,000`-shuffle consonant-skeleton crosswords (which blindly recovered `CH 029 = te` `4/4` per-sign uncorrected `p_C_grid = 0.0475` matching `AB 04 = te`, and locked `CH 049` in the `t`-series `6/11` per-sign uncorrected `p_C_grid = 0.0425` with exact `ta` fills `ZA 10b A-MI-TA` & `KH 41 KA-TA-RE`), and clay-bar economic-regime clustering (`FIN_061` `5/5` `BULK 100+`, `CH 057=da` `8/10`).
4. **Expect CH→LA Phonemic Collapse & Distinct Allomorphs:** Co-occurring CH signs can project onto one Linear A CV series (e.g., `013`/`031 → re`, `036`/`057 → da`, `020`/`050 → pi`, and `CH 049` vs. `CH 050` co-occurring on `12` CHIC documents including direct adjacency `049-050`, proving they are distinct phonemes—e.g. `ta`/`ti`—not allographs).
5. **Symmetric Multi-Family Rival Testing:** Every proposed CH word reading must be tested against Northwest Semitic (`DULAT`, `CUC`), East Semitic (`CAD`, Eblaite), Anatolian (Luwian/Hittite), Hurrian, Middle Egyptian, and Pre-Greek (`Beekes`). Unassigned controls (`JA-KA-KA`, `[044]-TA*/TI*`) remain visible in `cretan_hieroglyphic_lexicon.json` at `tier 0 UNASSIGNED`. A sign group that recurs in Linear A with no reading on record stays in the lexicon as a term of the Aegean layer (`RE-TI*`).
6. **Out-of-Sample Post-CHIC Validation & Unified Ascending Tier Scale:** Test CHIC hypotheses against post-CHIC archives (Petras MM IIB, Mt. Vrysinas Peak Sanctuary) and enforce Linear A's ascending scale (`tier 0 UNASSIGNED`, `tier 1 SPECULATIVE`, `tier 2 CANDIDATE`, `tier 3 PROBABLE`, `tier 4 CONFIRMED`). Never let a reading using `SPECULATIVE` signs exceed `tier 1 SPECULATIVE`.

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

- **Fractal Wiki tree (`[[wiki/aegean/cretan-hieroglyphic/_index|wiki/aegean/cretan-hieroglyphic/]]`):** Generated idempotently by `tools/views/aegean.py` with recursive `_index.md` spines, `<!-- BEGIN/END kaphtor:record -->` fences, and bidirectional wikilinks across `signs/` (`129` sign pages), `inscriptions/` (`387` inscription pages, embedding tiered translations and attested lexicon entries), `lexicon/` (`58` word pages cross-linked to component CH signs, CHIC/post-CHIC attestations, primary ANE sources, symmetric rivals, and verified `wiki/linear-a/` parallels), plus top-level indexes `sign_index.md`, `lexicon_index.md`, `translations.md`, `by_site.md`, and `by_category.md`.
- **Companion interactive sign browser:** A standalone visual HTML browser (`hieroglyph-sign-browser.html`, covering Cretan Hieroglyphic, Phaistos Disc, and Anatolian Hieroglyphic signs with live tier/crossword notes) is maintained as a local resource of Tom di Mino outside this repository.
