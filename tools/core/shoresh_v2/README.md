# tools/core/shoresh_v2

Directional Aegean-CV scribal-convention cognate and five-family discrimination engine (`LA` and `CH`). Pure Python standard library only; every module imports from this repository alone.

| Module | Purpose |
|---|---|
| `signs.py` | Lossless Aegean sign parser (`LA` and `CH`, incl. `A₂`, `RA₂`, `PA₃`, `ZU`, `AU`, `*310`, CH `005=Ṯ`), `SIGN_ALIASES`, reading priors, and fail-closed union gold guard |
| `scribal.py` | Directional scribal channel (`P_script ∘ P_adapt`): strictly normalized forward DP (`Z ≤ 1.0`), Viterbi trace parity, lossless Aegean script mergers, coda omission/echo vowels, branch-restricted morphology, Masoretic pointed Hebrew & Coptic parsers, and exact abjad vowel marginalization |
| `lexicon.py` | Chronologically stratified (`ba_attested`, `ba_reconstructible`, `diachronic`), duplicate-invariant five-family index (`root_index_cv.v1.sqlite`, `SCHEMA_VERSION = 2`) with portable provenance, atomic rebuilds, and staleness checks (`IndexStaleError`) |
| `nulls.py` | Coherent Null G (global 12-series grid permutation), Null T (position- and template-matched fabrication), Null V (consonant-fixed vowel resampling), and cluster-level Kober permutation |
| `engine.py` | `ShoreshV2` scorer computing information gain `I_F` (bits), direct five-family margins `M_F`, monotonic verdicts, and root-matched semantic gating |

Specification, strata, verdicts, exit codes, and pre-gold A8/A9 results: [`docs/shoresh-v2-preregistration.md`](../../../docs/shoresh-v2-preregistration.md).
