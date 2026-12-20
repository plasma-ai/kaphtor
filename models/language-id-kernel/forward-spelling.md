---
name: models/language-id-kernel/forward-spelling
title: "Forward Spelling: How Ancient Languages Are Converted Into Linear B Sign Keys"
desc: "Step-by-step specification and 25 worked examples across all seven candidate families (Latin, Greek, Hebrew, Ugaritic, Akkadian, Hittite, Luwian, Hurrian, Hattic, Sumerian) showing how the thirteen-test suite converts each language's orthography into strict Linear B CV sign keys."
tags: [linear-a, linear-b, forward-spelling, phonology, syllabary, documentation]
created: 2026-12-02T09:10:00Z
updated: 2026-12-02T18:25:00Z
---

# Forward Spelling: How Ancient Languages Are Converted Into Linear B Sign Keys

[[models/language-id-kernel/_index|..]]

***

Every language-comparing test in this suite works **forward**: instead of guessing backward from a Linear A word to a dictionary, each known ancient language (Latin, Greek, Hebrew, Ugaritic, Akkadian, Hittite, Luwian, Hurrian, Hattic, Sumerian—plus optional Arabic, Aramaic, Syriac, and Geʿez) is passed through one deterministic spelling pipeline into the **strict Linear B CV syllabary** before any model is trained or scored. Real Mycenaean Linear B tablets and Linear A inscriptions are never re-spelled; they enter as written.

## 1. The Four-Stage Pipeline

```text
Raw corpus token (e.g. Latin "imperium", Hebrew "מֶלֶךְ", Ugaritic "malku")
  │
  ▼  Stage 1: Language pre-tokenizer (lid.py, render/c_texts.py, render/pointed.py)
Phonemic segments (diacritics/length marks stripped; script quirks normalized)
  │
  ▼  Stage 2: Articulatory mapping (render/c_render.py + series.json / series-a5-proposed.json)
Series + vowels (digraphs joined, geminates collapsed, laryngeals dropped as ZERO)
  │
  ▼  Stage 3: CV syllabification (render/c_render.spell: "omission" vs. "plene")
Open CV sign keys (series, vowel)
  │
  ▼  Stage 4: Glide rule & strict Linear B filter (lid.glide + lid.valid)
Valid ≥2-sign Linear B key tuple—or dropped if <2 signs or hitting a missing grid cell
```

---

## 2. Stage 1—Per-Language Orthographic Pre-Tokenizers

Each corpus enters in its source orthography and is split into plain consonant/vowel segments before touching the shared renderer:

| Language(s) | Source Format | Pre-Tokenizer | Key Normalization Rules |
| --- | --- | --- | --- |
| **Latin** | LiLa LatInfLexi inflected forms (`latinf_forms.jsonl`) | `lid.latin_segments()` | NFD-strips vowel length/combining marks; `c`/`q → k`; `qu → k + w` (joins to labiovelar `Q` in Stage 2); `x → k + s`; `v → w`; `y → i`. Any other character drops the word. |
| **Hebrew / Aramaic** | Pointed OSHB/WLC (`oshb_words.jsonl`) | `c_texts.hebrew_segments()` via `render/pointed.py` | Strips cantillation accents and morpheme slashes `/`; reads Masoretic vowel points into `a, e, i, o, u`; resolves silent vs. vocal *shewa*, *dagesh*, and *sin*/*shin*. |
| **Ugaritic** | EUPT vocalized poetic editions (`eupt_tokens.jsonl`) | `c_texts.ugaritic_segments()` | Normalizes `ˀ → ʾ` and `ˁ → ʿ`, strips vowel length marks (`ā → a`, etc.) and hyphens (`-`), and keeps vocalized segments (`ʾ ʿ b g d h w z ḥ ṭ y k l m n s ṣ p q r š t ṯ ḏ ẓ ġ ḫ` + `a e i o u`); drops tokens containing editorial brackets or any character outside that set. |
| **Akkadian / Sumerian** | ORACC normalized forms (`oracc_akkadian.jsonl`, `oracc_sumerian.jsonl`) | `lid.norm_segments()` | Strips vowel macrons/circumflexes (`ā/â → a`), hyphens, and `=`; maps `ŋ`/`ĝ → g`; drops capitalized logograms and proper names. |
| **Hittite, Luwian, Hurrian, Hattic** | TLHdig 0.3 bound transcriptions (`tlhdig_docs.jsonl`) | `c_texts.cuneiform_segments()` | Drops damaged/logographic tokens and strips length marks; keeps bound phonetic segments. |
| **Greek (LSJ & Diodorus)** | Polytonic Greek (`diodorus_1_5.jsonl`) and pre-spelled LSJ (`lsj_lb_keys.jsonl`) | `lid.greek_keys()` → `tools/core/greek_spelling.greek_to_lb()` | Drops accents, breathings, and iota subscripts; maps `η → e`, `ω → o`, `θ → th`, `φ → ph`, `χ → kh`, `ξ → x`, `ψ → ps`; applies standard Linear B Mycenaean spelling rules (`omission` convention), followed by the same `lid.glide()` and `lid.valid()` filter. |
| **Arabic, Syriac, Geʿez** *(optional local corpora)* | Vocalized Quran, West Syriac, TraCES Geʿez | `lid.arabic_segments()`, `lid.syriac_segments()`, `lid.geez_segments()` | Extracts short vowels from diacritics; drops *matres lectionis* / silent marks; maps Geʿez sixth-order `ǝ → e` and labiovelars `qʷ/ḫʷ → kʷ`. |

---

## 3. Stage 2—Articulatory Series & Vowel Mapping

Defined once for all arms in [render/series.json](render/series.json) and extended by [render/series-a5-proposed.json](render/series-a5-proposed.json) (both frozen behind `SIGNATURE.txt`), then executed by `c_render.phonemes()` and `c_render.symbols()`:

1. **Geminate collapse & digraph joining:** Doubled adjacent consonants (`rr`, `ll`, `ss`, `tt`, `šš`, etc.) collapse first to a single consonant—Linear B does not write gemination. Otherwise, adjacent segments matching a multi-letter table key (`kw`, `gw`, `ph`, `th`, `kh`, `bh`, `ts`, `dz`, `dž`, `tš`) are joined before lookup.
2. **Articulatory series reduction (12 Linear B consonant series + `ZERO`):**

| Linear B Series | Consonants Mapped | Articulatory Basis |
| --- | --- | --- |
| `P` | `p, b, f, v, ph, bh` | Labial stops and fricatives (Linear B writes Greek `ph` with `P`) |
| `T` | `t, ṭ, ṯ, ḏ, ẓ, ṯ̣, θ, th, t’, T` | Voiceless/emphatic dentals and interdentals |
| `D` | `d` | Plain voiced dental stop (the sole voiced stop Linear B distinguishes) |
| `K` | `k, g, q, ḳ, kh, ḫ, ġ, ẖ, x` | Velar/uvular stops and fricatives |
| `Q` | `kʷ, gʷ, kʷh, kw, gw` | Labiovelars (including Latin `qu → kw`) |
| `S` | `s, š, ś, ṣ, ž, ʃ, S` | Sibilants |
| `Z` | `z, ts, ʦ, dz, dž, tš` | Affricates / `z`-series |
| `R` | `r, l` | Liquids (Linear B merges `/r/` and `/l/`) |
| `M` | `m, m̥` | Labial nasal |
| `N` | `n, n̥, N` | Dental nasal |
| `J` | `y, j` | Palatal glide |
| `W` | `w` | Labiovelar glide (including Latin `v`) |
| `ZERO` *(dropped)* | `ʾ, ʿ, ʔ, ʕ, ꜣ, ꜥ, h, ḥ, ḫḫ` | Laryngeals and pharyngeals → bare vowel sign |

3. **Vowels:** Long and short vowels collapse to `a, e, i, o, u`; `ə`/`ǝ`/`ɨ`/`ɛ → e`; `ä`/`α → a`.
4. **Arm overrides:** `luwian` overrides `ḫ, h, hh, ḫḫ → ZERO`; `hurrian` overrides `ḫ, h, hh → K`; `egyptian` sets `ḫ, ẖ → K`, `ṯ, ḏ → T`, `h, ḥ → ZERO`. *(Implementation note: [render/series.json](render/series.json) `_meta` notes Hittite `ḫ → ZERO` alongside Luwian, but `arm_overrides` keys only `"luwian"`, while `lid.py` passes `language="hittite"`; Hittite `ḫ` therefore uses the default `K` row under the frozen pre-registered tables.)*

---

## 4. Stage 3—CV Syllabification (`omission` vs. `plene`)

Implemented as a small finite-state machine (`START`, `feed`, `finish`, `spell`) in [render/c_render.py](render/c_render.py). Consonants buffer until the next vowel (or end of word) decides how they are written:

- **`omission` (Linear B rule):**
  - Inside a consonant cluster before a vowel, any consonant in `FIRST_OMITTED = {S, R, M, N}` immediately preceding a stop in `STOPS = {P, T, D, K, Q}` is **unwritten** (e.g. `nt → T`, `mp → P`, `lk → K`). Any remaining cluster consonant takes the following vowel (e.g. `ks` before `i` → `KI-SI`).
  - Word-final consonants (codas) are **unwritten** (`finish` returns `()`).
- **`plene` (Cypriot-style echo vowels):**
  - Every consonant in an internal cluster is written with the **following vowel** (`nt` before `u` → `NU-TU`, `lk` before `u` → `RU-KU`).
  - Word-final consonants are written by **echoing the preceding vowel** (final `s` after `u` → `SU`, final `k` after `e` → `KE`).

Both conventions are tested because Linear A's coda rule is not proven independently of Linear B.

---

## 5. Stage 4—Glide Rule & Strict Linear B Grid Filter

Applied identically to every rule-spelled language in [lid.py](lid.py):

1. **Glide rule (`lid.glide`):** In vowel hiatus, a bare vowel sign immediately after `i` is rewritten with series `J` (`i+a → JA`, `i+e → JE`, `i+o → JO`), and after `u` with series `W` (`u+a → WA`, `u+e → WE`, `u+i → WI`, `u+o → WO`)—**only where that sign exists** in the strict Linear B grid. Thus `i+u` stays `U` because `JU` is not in the primary grid.
2. **Strict Linear B validity (`lid.valid` + [render/signs-a5-proposed.json](render/signs-a5-proposed.json)):**
   - Every kept word must have **at least 2 signs**.
   - Every sign key must belong to the **59-cell secure Linear B CV grid**: `A E I O U` plus `D, K, M, N, P, R, S, T` (all 5 vowels), `Q, W` (`a, e, i, o`—no `QU` or `WU`), and `J, Z` (`a, e, o`—no `JI`, `JU`, `ZI`, or `ZU`).
   - Any rendered word containing a missing cell (`JI`, `JU`, `WU`, `ZI`, `ZU`, `QU`) or shrinking below 2 signs under `omission` is **left out and counted**—the exact same filter applied to Linear A.

---

## 6. Worked Examples Across Languages

Every row below was generated directly by `lid.py` and `render/c_render.py` on the shipped tables:

| Language | Raw Word | Stage 1: Segments | Stage 2: Series+Vowels | `omission` (after glide) | `plene` (after glide) | What It Illustrates |
| --- | --- | --- | --- | --- | --- | --- |
| Latin | `aqua` | `a-k-w-a` | `a-Q-a` | `A-QA` | `A-QA` | `qu → kw` joins into labiovelar `Q` |
| Latin | `filia` | `f-i-l-i-a` | `P-i-R-i-a` | `PI-RI-JA` | `PI-RI-JA` | `f → P`, `l → R`, and glide `i+a → JA` |
| Latin | `cantus` | `k-a-n-t-u-s` | `K-a-N-T-u-S` | `KA-TU` | `KA-NU-TU-SU` | `c → k`; `N` omitted before stop `T`; final `S` dropped vs. echoed |
| Latin | `imperium` | `i-m-p-e-r-i-u-m` | `i-M-P-e-R-i-u-M` | `I-PE-RI-U` | `I-ME-PE-RI-U-MU` | `M` omitted before `P`; `i+u` stays `U` (`JU` is opaque) |
| Latin | `civitas` | `k-i-w-i-t-a-s` | `K-i-W-i-T-a-S` | `KI-WI-TA` | `KI-WI-TA-SA` | `c → k`, `v → w`, final `S` drop vs. echo |
| Latin | `rex` | `r-e-k-s` | `R-e-K-S` | `RE` *(dropped: `<2`)* | `RE-KE-SE` | `x → ks`; short `omission` word filtered out |
| Latin | `rexit` | `r-e-k-s-i-t` | `R-e-K-S-i-T` | `RE-KI-SI` | `RE-KI-SI-TI` | Non-`SRMN` cluster `KS` is spelled out even in `omission` |
| Latin | `vulpes` | `w-u-l-p-e-s` | `W-u-R-P-e-S` | `WU-PE` *(dropped)* | `WU-RE-PE-SE` *(dropped)* | Missing Linear B cell `WU` drops word in both modes |
| Hebrew | `מֶלֶךְ` | `m-e-l-e-k` | `M-e-R-e-K` | `ME-RE` | `ME-RE-KE` | Masoretic points → `l → R`, final `K` drop vs. echo |
| Hebrew | `כֹּל` | `k-o-l` | `K-o-R` | `KO` *(dropped: `<2`)* | `KO-RO` | Monosyllabic CVC root enters `plene` (`KO-RO`), dropped in `omission` |
| Hebrew | `יִתֵּן` | `y-i-t-e-n` | `J-i-T-e-N` | `JI-TE` *(dropped)* | `JI-TE-NE` *(dropped)* | Missing Linear B cell `JI` drops `yi-` forms in both modes |
| Ugaritic | `malku` | `m-a-l-k-u` | `M-a-R-K-u` | `MA-KU` | `MA-RU-KU` | Liquid `R` omitted before stop `K` vs. echo `RU` |
| Akkadian | `šarrum` | `š-a-r-r-u-m` | `S-a-R-u-M` | `SA-RU` | `SA-RU-MU` | Geminate `rr → R`; mimation `-m` drop vs. echo |
| Hittite | `arḫa` | `a-r-ḫ-a` | `a-R-K-a` | `A-KA` | `A-RA-KA` | Frozen default `ḫ → K`; liquid `R` omitted before `K` vs. echo `RA` |
| Hittite | `kuit` | `k-u-i-t` | `K-u-i-T` | `KU-WI` | `KU-WI-TI` | Glide `u+i → WI`; final `T` drop vs. echo |
| Luwian | `ḫaššuš` | `ḫ-a-š-š-u-š` | `a-S-u-S` | `A-SU` | `A-SU-SU` | Luwian override `ḫ → ZERO`; geminate `šš → S` (vs. Hittite/Hurrian `ḫ → K: KA-SU`) |
| Hurrian | `ḫepat` | `ḫ-e-p-a-t` | `K-e-P-a-T` | `KE-PA` | `KE-PA-TA` | Hurrian override `ḫ → K`; `p → P`; final `T` drop vs. echo |
| Hurrian | `šiena` | `š-i-e-n-a` | `S-i-e-N-a` | `SI-JE-NA` | `SI-JE-NA` | `š → S`; glide `i+e → JE` |
| Hattic | `kattaḫ` | `k-a-t-t-a-ḫ` | `K-a-T-a-K` | `KA-TA` | `KA-TA-KA` | Geminate `tt → T`; final `ḫ → K` drop vs. echo |
| Hattic | `taparna` | `t-a-p-a-r-n-a` | `T-a-P-a-R-N-a` | `TA-PA-RA-NA` | `TA-PA-RA-NA` | Non-stop cluster `RN` spelled out in both `omission` and `plene` |
| Sumerian | `dug` | `d-u-g` | `D-u-K` | `DU` *(dropped: `<2`)* | `DU-KU` | Voicing collapse `g → K`; monosyllabic CVC dropped in `omission`, kept in `plene` |
| Sumerian | `diŋir` | `d-i-g-i-r` | `D-i-K-i-R` | `DI-KI` | `DI-KI-RI` | Velar nasal `ŋ → g → K`; final `R` drop vs. echo |
| Sumerian | `lugal` | `l-u-g-a-l` | `R-u-K-a-R` | `RU-KA` | `RU-KA-RA` | `l → R`, `g → K`; final `R` drop vs. echo |
| Greek | `χρυσός` | `khrusos` | *(via `greek_to_lb`)* | `KU-RU-SO` | — | Matches attested Linear B `ku-ru-so` |
| Greek | `βασιλεύς` | `basileus` | *(via `greek_to_lb`)* | `PA-SI-RE-U` | — | `b → P`, `l → R`, final `s` omitted (`qa-si-re-u` without labiovelar) |

---

## 7. Try Any Word Yourself

Run the exact live renderer from the repository root:

```bash
PYTHONPATH=models/language-id-kernel uv run --no-sync python -c '
import lid
from render import c_render as r
t, signs = r.load_tables(), lid.sign_keys()
for w in ["aqua", "filia", "cantus", "imperium"]:
    segs = lid.latin_segments(w)
    for conv in ("omission", "plene"):
        k = lid.glide(r.word(segs, "latin", t, conv), signs)
        print(w, conv, "-".join((s + v).upper() for s, v in k), lid.valid(k, signs))
'
```
