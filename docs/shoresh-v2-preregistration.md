---
name: docs/shoresh-v2-preregistration
title: "Shoresh v2: Directional Aegean-CV Scribal-Convention Engine"
desc: Pre-registered specification, chronological strata, five-family symmetry, null battery, verdicts, and A8/A9 calibration results for Shoresh v2 (Linear A and Cretan Hieroglyphic).
tags: [docs, shoresh]
authors: "di Mino"
status: "CALIBRATED (A8 & A9 passed; no gold run)"
created: 2026-12-17T20:20:00Z
updated: 2026-12-18T12:35:00Z
---

# Shoresh v2: Directional Aegean-CV Scribal-Convention Engine

Shoresh v2 (`tools/core/shoresh_v2/`, CLI `tools/linear_a/shoresh_v2.py`, index `CACHE/root_index_cv.v1.sqlite`) is the repo's directional Aegean-CV cognate and five-family discrimination engine for Linear A (`LA`) and Cretan Hieroglyphic (`CH`), superseding the retired skeleton-only v1 CLI (`root_match.py`). Every Shoresh v2 result is report-only and enters at `SPECULATIVE`.

## 1. Why a directional Aegean-CV engine

Read-only audits of bare consonantal Levenshtein (the retired v1 skeleton matcher) showed that skeleton-only distance saturates at 2–3 consonants:

- **94.98%** (`1,778 / 1,872`) of uniform 3-consonant OCP sequences reach `d* ≤ 0.3` before morphological variants.
- **96.53%–96.62%** of position-weighted 3-sign Family-B decoys reach `d* ≤ 0.3` (`63.6%–63.8%` exact `d* = 0.0`), sending **80.5%** (`525 / 652` mapped corpus words) to `UNINFORMATIVE`.
- Mandatory Aegean script mergers (`p/b → P`, `r/l → R`, `s/š/ś → S`, `k/g → K`) incurred `0.10–0.30` penalties in `SEMITIC_DISTANCES`, allowing late/modern reflexes (`Mandaic`, `Harari`, `Tigre`, `Jibbali`) to outscore Bronze Age forms.
- Stripping modern reflexes alone leaves bare-skeleton 3-sign saturation at `92.8%–96.2%`; preserving syllabic and vocalic scribal structure is required to break saturation.

## 2. Generative model ($P_{\text{script}} \circ P_{\text{adapt}}$)

Shoresh v2 scores a sign group $w$ against all **five comparative families** (`semitic`, `luwian`, `egyptian`, `hurrian`, `hattic`) under one shared directional forward channel:

$$I_F(w) = \log_2 \frac{\sum_{r \in F} \pi_r \sum_{b} \pi_{b \mid r} \sum_{f,m} \pi_{f,m \mid b,r} \sum_{a} P_{\text{script}}(w, a \mid f, m, F, s)}{P_0(w \mid z)}$$

1. **Lossless sign parsing (`signs.py`):** Preserves `A₂`, `RA₂`, `PA₃`, `ZU` (single unified interdental sign), `JU`, VC/diphthong order (`AU = /aw/`, `*310 = /in/`, `A₃ = /ai/`), `SIGN_ALIASES` (`*364 → *324`), Linear A (`LA`) vs. Cretan Hieroglyphic (`CH`, incl. `005 = Ṯ`), and normalized reading priors (`0.80` primary / `0.20` split across alternates).
2. **Strictly normalized scribal channel (`scribal.py`):**
   - **Zero penalty for mandatory Aegean script mergers** (`p/b → P`, `r/l → R`, `s/š/ś → S`, `k/g → K`), while preserving observable contrasts (`T/D`, `K/Q`, `S/Z`, `A/A₂`) via normalized emission rows (with family overrides matching `models/language-id-kernel/render/series.json`).
   - **Exact probability normalization (`Z ≤ 1.0`):** Every source state enforces $p_{\text{emit}} + p_{\text{skip}} + p_{\text{ins}} = 1.0$, terminal stop mass $(1 - p_{\text{ins}})$, disjoint VC emission split (`0.30 / 0.70`), and shared `ins_steps` between Forward and Viterbi (guaranteeing $\text{Viterbi} \le \text{Forward}$).
   - **Syllable-positional & source-format fidelity:** Attested vowel (`0.72`) vs. reconstructed vowel (`0.58`) vs. cluster-breaking echo vowel (`0.64`); omissible coda (`0.51`), guttural coda (`0.835`), stop coda (`0.235`), expensive onset deletion (`0.025`); lossless geminate collapse; branch-restricted Semitic mimation strip (Akkadian/Amorite/Eblaite/Emar `≥ 3C` only); Proto-Semitic `V` placeholders tokenized as open `cv_any_v` (never `f`); family-gated digraphs; full Masoretic pointed Hebrew decoding; Coptic Unicode decoding; Luwian logogram stripping; Hattic `[...]` preservation.
   - **Exact abjad vowel marginalization:** Unvocalized forms (`Middle_Egyptian`, unvocalized Ugaritic/Phoenician) marginalize over empirical $P_0(v)$, yielding exact `0.0000` vocalic gain (`p_V = 1.0000`).
3. **Hierarchical prior conservation & strata (`lexicon.py`, `SCHEMA_VERSION = 2`):**
   - Uniform cluster prior $\pi_r = 1/|F|$, branch prior $\pi_{b|r}$, and deduplicated realization prior $\pi_{f,m|b,r}$ enforce strict duplicate invariance (`< 1e-12` bits) and regularize inventory size across families.
   - **Three explicit strata:** `ba_attested` (2nd-millennium attested Semitic + Hurrian + Hattic + Middle Egyptian abjad + vocalized Proto-Luwian tagged `reconstructed`), `ba_reconstructible` (adds Proto-Semitic + pointed Hebrew + early NWS), and `diachronic` (exploratory later/modern reflexes + Coptic). `non_semitic` rows, dialect sigla, Sumerograms, raw Egyptological `EG SYLL` (`=`) group-writing (retaining only the reconstructed Semitic `/.../` or `[*...]` forms), and proper names (incl. `semantic_domain` and unflagged Aramaic/Akkadian PNs) are excluded.
   - Portable repo-relative provenance paths, atomic temp-file writes, and full staleness checks (`IndexStaleError`) hashing key-logic modules (`signs.py`, `scribal.py`, `lexicon.py`) and every read data file.
4. **Direct five-family margins, semantic gate & verdicts (`engine.py`):**
   - Direct margin $M_F(w) = I_F(w) - \max_{G \neq F} I_G(w)$ calibrated on identical shared null draws.
   - Semantic gate caches domains per family, uses both cluster meanings and joined glosses, and reports `matches_top_phonological_cluster` separately.
   - **Monotonic verdict hierarchy:** `INSUFFICIENT_DATA` (`n_null == 0` or missing focal score) → `LOW_POWER` / `NO_EXCESS_FIT` → `SHORT_CONTEXT_RESCUE` (short/underpowered word rescued strictly by semantic gate) → `SYLLABIC_SIGNAL` (`p_null_t < 0.05`) → `FAMILY_DISCRIMINATING` (requires positive absolute information gain $I_F(w) > 0$, $M_F(w) > 0$, grid floor `< 0.05`, and both `p_margin_null_t` and `p_margin_null_g < 0.05`) → `CONTEXT_SUPPORTED` (`FAMILY_DISCRIMINATING` plus root-matched semantic gate `p_null_t_sem < 0.01` and `p_null_g_sem < 0.05`).
   - **Fail-closed gold guard:** Enforced directly in `ShoreshV2` (`query`, `family_log_prob`, `family_info_bits`, `top_hits`, and `context_of`) and in the CLI before SQLite loads (exit `3`), checking the union of default and `--conventional-values` readings plus vowel-sign aliases (`A₂`, `*306`, `*314`).

## 3. Coherent null battery (`nulls.py`)

- **Null G (Coherent Grid Permutation):** One global permutation of the 12 consonant series per draw across all occurrences and all 5 families, holding vowels fixed and preserving the observed word's `log_p0` denominator; reports exact grid resolution floor (`1/12` for 1 series, `1/132` for 2).
- **Null T (Position- & Template-Matched Fabrication):** Preserves sign count, exact `V/CV/VC/C` template, positional frequencies, polyphony profile, OCP, and real-word exclusion.
- **Null V (Consonant-Fixed Vowel Resampling):** Holds consonants fixed and resamples vowels from empirical positional distributions (`log_p0_vowels`), isolating vocalic gain.
- **Kober Cluster Permutation:** Applies one shared grid permutation across all paradigm members.

## 4. Measured pre-gold validation (`ba_attested`, `SCHEMA_VERSION = 2`)

Index composition (`kaphtor` open checkout): `semitic` `4,035` clusters (`10,292` raw rows / `9,326` compiled entries `ba_attested`; `8,406` cumulative clusters `ba_reconstructible`), `luwian` `1,509` (`2,783`), `egyptian` `2,868` (`2,868`), `hurrian` `217` (`292`, expanded with `117` open ORACC `xhu` entries), `hattic` `286` (`286`); `0` sigla leaks, `0` PS `V → f` corruptions (`5,799` open `cv_any_v` rows). (A8/A9 tables below record the `2026-12-18` pre-expansion calibration snapshot.)

### A8 calibration (`360` held-out Null-T draws across lengths `2, 3, 4`; `N_null = 100`)

| Channel | `n` | KS `D` | KS `p` | Share `< 0.05` | Status |
|---|---:|---:|---:|---:|---|
| Semitic | 360 | `0.0350` | `0.7636` | `4.72%` | **PASS** |
| Luwian | 360 | `0.0628` | `0.1126` | `4.44%` | **PASS** |
| Egyptian | 360 | `0.0407` | `0.5805` | `7.22%` | **PASS** |
| Hurrian | 360 | `0.0641` | `0.0996` | `5.56%` | **PASS** |
| Hattic | 360 | `0.0751` | `0.0328` | `3.33%` | **PASS** |
| **Direct 5-Family Semitic Margin ($M_{\text{sem}}$)** | **360** | **`0.0329`** | **`0.8247`** | **`7.78%`** | **KS PASS** *(tail `0.28%` above `7.5%` band)* |

### A9 five-family planted-signal power (`25` plants/family = `125` total; `N_null = 100`)

| Planted Family | Null-T Power | Null-T & G Power | Root `hit@5` | Family Win Rate | Misclassified as Semitic |
|---|---:|---:|---:|---:|---:|
| **Semitic** (`2`: `6/10`, `3`: `8/13`, `4`: `2/2`) | `64.0%` | `28.0%` | `76.0%` | `76.0%` (`19/25`) | — |
| **Luwian** | `72.0%` | `60.0%` | `92.0%` | `84.0%` (`21/25`) | **`0 / 25` (`0%`)** |
| **Egyptian** (unvocalized abjad) | `52.0%` | `20.0%` | `96.0%` | `72.0%` (`18/25`) | `3 / 25` (`12%`) |
| **Hurrian** | `88.0%` | `88.0%` | `100.0%` | `88.0%` (`22/25`) | **`0 / 25` (`0%`)** |
| **Hattic** | `76.0%` | `52.0%` | `100.0%` | `84.0%` (`21/25`) | **`0 / 25` (`0%`)** |

Non-Semitic false-positive rate as Semitic across all `100` rival plants: **`3.0%`** (`3/100`).

### Bounded retrieval vs. exhaustive forward summation (`20` non-gold corpus words)

- **Hurrian / Hattic:** `0.0000` mean / `0.0000` max error (`100%` exact).
- **Luwian / Semitic / Egyptian:** `0.072` / `0.093` / `0.117` bits mean error.

## 5. Usage and exit codes

Exit status: `0` ok; `1` unmapped sign; `2` index missing, stale (`--allow-stale` bypasses), unreadable, or `--file` unreadable; `3` gold-set word refused or gold file unreadable/malformed.

```bash
uv run tools/linear_a/shoresh_v2.py --build-index
uv run tools/linear_a/shoresh_v2.py SA-RA-PU MA-RA-KU --stratum ba_attested --explain
uv run tools/linear_a/shoresh_v2.py DU-Ṯ --script CH --stratum ba_reconstructible
uv run tools/linear_a/validation/shoresh_v2_checks.py a8 --stratum ba_attested
uv run tools/linear_a/validation/shoresh_v2_checks.py a9 --stratum ba_attested
```
