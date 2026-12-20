"""Shoresh v2 unified directional Aegean-CV scribal-convention scoring engine.

Computes four distinct, calibrated statistical quantities for any Linear A or Cretan Hieroglyphic
sign group across all five comparative language families (Semitic, Luwian, Egyptian, Hurrian, Hattic):

  1. Syllabic Fit & Scribal Trace: Viterbi best alignment (exact model parity with Forward DP).
  2. Absolute Information Gain I_F(w) (bits): log_2 [P_F(w | z) / P_0(w | z)].
  3. Direct Five-Family Margin M_F(w) (bits): I_F(w) - max_{G != F} I_G(w), calibrated on identical
     shared Null G / Null T / Null V draws (log P_0 cancels analytically in M_F!).
  4. Independent Root-Matched Semantic Support: gated over context-compatible clusters, with
     per-family domain caching and strictly monotonic verdict nesting.

Fail-Closed Library-Level Gold Guard:
  Enforced across query(), context_of, family_log_prob(), family_info_bits(), and top_hits().
  When enforce_gold_guard=True, a missing or malformed gold_path raises immediately instead of
  silently disabling the guard.

Report-only: writes nothing; every result enters at SPECULATIVE.

Pure Python standard library only.

Attribution: di Mino
"""
from __future__ import annotations

import math
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

try:
    from ..semantic_gate import Contexts, cluster_domains, fits
except ImportError:
    import sys

    sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
    from tools.core.semantic_gate import Contexts, cluster_domains, fits

try:
    from ...paths import LINEAR_A_DATA, REPO
    from ..corpus_utils import load_corpus
    from ..shoresh_nulls import load_corpus_words
except ImportError:
    import json as _json

    REPO = Path(__file__).resolve().parents[2]
    LINEAR_A_DATA = REPO / "data"

    def load_corpus() -> dict[str, Any]:
        return _json.loads((LINEAR_A_DATA / "corpus.json").read_text(encoding="utf-8"))

    def load_corpus_words() -> list[str]:
        corpus = load_corpus()
        words: set[str] = set()
        for ins in corpus.values():
            for w in ins.get("transliteratedWords", []):
                if isinstance(w, str) and "-" in w and not w.replace("-", "").isdigit():
                    words.add(w)
        return sorted(words)

from .lexicon import FAMILIES, CompiledFamilySpace, FormEntry
from .nulls import (
    PositionalModel,
    build_positional_model,
    empirical_p_ge,
    generate_null_g,
    generate_null_t,
    generate_null_v,
    grid_resolution_floor,
)
from .scribal import (
    SourceUnit,
    forward_align_log_prob,
    viterbi_align_trace,
)
from .signs import (
    GoldSetViolationError,
    SignAtom,
    SignReading,
    build_gold_guard,
    canonicalize_word,
    expand_word_readings,
    parse_word,
)

LN2 = math.log(2.0)
DEFAULT_SEED = 20261217
DEFAULT_N_NULL = 500
P_SIGNAL = 0.05
P_STRONG = 0.01
DEFAULT_GOLD_PATH = REPO / "tests" / "fixtures" / "root_match_gold.v3.json"
EXHAUSTIVE_PATTERN_CAP = 800


def _logsumexp(vals: Iterable[float]) -> float:
    arr = [v for v in vals if v > -math.inf]
    if not arr:
        return -math.inf
    m = max(arr)
    return m + math.log(sum(math.exp(v - m) for v in arr))


def _coarse_obs_signature(seq: tuple[SignReading, ...]) -> tuple[str, ...]:
    out: list[str] = []
    for r in seq:
        s = r.series
        if not s:
            continue
        coarse = "K" if s == "Q" else "T" if s == "D" else "S" if s == "Z" else s
        out.append(coarse)
    return tuple(out)


def _del1_sigs(sig: tuple[str, ...]) -> set[tuple[str, ...]]:
    return {sig[:i] + sig[i + 1:] for i in range(len(sig))} if len(sig) >= 2 else set()


@dataclass(frozen=True)
class CandidateHit:
    family: str
    stratum: str
    cluster_id: str
    branch: str
    form_raw: str
    meaning: str
    provenance: str
    morph_rule: str
    log_likelihood_bits: float
    posterior_share: float
    scribal_trace: tuple[str, ...]


@dataclass
class FamilyEvaluation:
    family: str
    n_clusters: int
    info_bits: float | None
    p_null_g: float | None = None
    p_null_t: float | None = None
    p_null_v: float | None = None
    null_t_mean_bits: float | None = None
    null_t_q95_bits: float | None = None
    top_hits: list[CandidateHit] = field(default_factory=list)


@dataclass
class SemanticEvaluation:
    context: list[str] | None
    attestations: int
    known_attestations: int
    fitting_clusters: int
    best_fitting_hit: CandidateHit | None
    info_bits_sem: float | None
    p_null_t_sem: float | None
    p_null_g_sem: float | None
    matches_top_phonological_cluster: bool | None


@dataclass
class ResultV2:
    word: str
    script: str
    stratum_scope: str
    n_signs: int
    n_consonants: int
    conventional: bool
    grid_assignments: int
    grid_p_floor: float
    focal_family: str
    winning_family: str | None
    focal_info_bits: float | None
    family_margin_bits: float | None
    best_rival_family: str | None
    p_margin_null_g: float | None
    p_margin_null_t: float | None
    p_margin_null_v: float | None
    p_vocalic_gain: float | None
    vocalic_gain_bits: float | None
    verdict: str
    families: dict[str, FamilyEvaluation]
    semantic: SemanticEvaluation | None = None
    notes: list[str] = field(default_factory=list)
    footer: str = "Shoresh v2 (report-only; enters at SPECULATIVE)."

    def to_json(self) -> dict[str, Any]:
        def _hit(h: CandidateHit | None) -> dict[str, Any] | None:
            if h is None:
                return None
            return {
                "family": h.family, "stratum": h.stratum, "cluster_id": h.cluster_id,
                "branch": h.branch, "form_raw": h.form_raw, "meaning": h.meaning,
                "provenance": h.provenance, "morph_rule": h.morph_rule,
                "syllabic_fit_bits": round(h.log_likelihood_bits, 4),
                "posterior_share": round(h.posterior_share, 4),
                "scribal_trace": list(h.scribal_trace),
            }

        fams_out = {}
        for k, fe in self.families.items():
            fams_out[k] = {
                "n_clusters": fe.n_clusters,
                "info_bits": None if fe.info_bits is None else round(fe.info_bits, 4),
                "p_null_g": None if fe.p_null_g is None else round(fe.p_null_g, 5),
                "p_null_t": None if fe.p_null_t is None else round(fe.p_null_t, 5),
                "p_null_v": None if fe.p_null_v is None else round(fe.p_null_v, 5),
                "null_t_mean_bits": None if fe.null_t_mean_bits is None else round(fe.null_t_mean_bits, 4),
                "null_t_q95_bits": None if fe.null_t_q95_bits is None else round(fe.null_t_q95_bits, 4),
                "top_hits": [_hit(h) for h in fe.top_hits],
            }

        sem_out = None
        if self.semantic is not None:
            sem_out = {
                "context": self.semantic.context,
                "attestations": self.semantic.attestations,
                "known_attestations": self.semantic.known_attestations,
                "fitting_clusters": self.semantic.fitting_clusters,
                "best_fitting_hit": _hit(self.semantic.best_fitting_hit),
                "info_bits_sem": None if self.semantic.info_bits_sem is None else round(self.semantic.info_bits_sem, 4),
                "p_null_t_sem": None if self.semantic.p_null_t_sem is None else round(self.semantic.p_null_t_sem, 5),
                "p_null_g_sem": None if self.semantic.p_null_g_sem is None else round(self.semantic.p_null_g_sem, 5),
                "matches_top_phonological_cluster": self.semantic.matches_top_phonological_cluster,
            }

        return {
            "word": self.word,
            "script": self.script,
            "stratum_scope": self.stratum_scope,
            "n_signs": self.n_signs,
            "n_consonants": self.n_consonants,
            "conventional": self.conventional,
            "grid_assignments": self.grid_assignments,
            "grid_p_floor": round(self.grid_p_floor, 6),
            "focal_family": self.focal_family,
            "winning_family": self.winning_family,
            "focal_info_bits": None if self.focal_info_bits is None else round(self.focal_info_bits, 4),
            "family_margin_bits": None if self.family_margin_bits is None else round(self.family_margin_bits, 4),
            "best_rival_family": self.best_rival_family,
            "p_margin_null_g": None if self.p_margin_null_g is None else round(self.p_margin_null_g, 5),
            "p_margin_null_t": None if self.p_margin_null_t is None else round(self.p_margin_null_t, 5),
            "p_margin_null_v": None if self.p_margin_null_v is None else round(self.p_margin_null_v, 5),
            "p_vocalic_gain": None if self.p_vocalic_gain is None else round(self.p_vocalic_gain, 5),
            "vocalic_gain_bits": None if self.vocalic_gain_bits is None else round(self.vocalic_gain_bits, 4),
            "verdict": self.verdict,
            "families": fams_out,
            "semantic": sem_out,
            "notes": self.notes,
            "footer": self.footer,
        }


class ShoreshV2:
    """Directional Aegean-CV probabilistic cognate & five-family discrimination engine."""

    def __init__(
        self,
        spaces: dict[str, CompiledFamilySpace],
        *,
        corpus_words: list[str] | None = None,
        pos_model: PositionalModel | None = None,
        contexts: Contexts | None = None,
        conventional: bool = False,
        gold_path: Path | None = DEFAULT_GOLD_PATH,
        enforce_gold_guard: bool = True,
    ):
        self.spaces = spaces
        self.conventional = conventional
        if pos_model is not None:
            self.pos_model = pos_model
        else:
            words = corpus_words if corpus_words is not None else load_corpus_words()
            self.pos_model = build_positional_model(words, conventional=conventional)
        self.vowel_bg = self.pos_model.vowel_bg
        self._contexts = contexts
        # Keyed by focal_family to prevent cross-family domain cache corruption!
        self._sem_domains: dict[str, dict[str, frozenset[str]]] = {}
        self._enforce_gold = enforce_gold_guard
        self._gold_word_guard: Callable[[str], bool] | None = None
        self._gold_atoms_guard: Callable[[tuple[SignAtom, ...]], bool] | None = None
        if enforce_gold_guard:
            # Fail closed: never silently disable the gold guard when gold_path is missing or None!
            if gold_path is None:
                raise GoldSetViolationError("enforce_gold_guard=True requires a valid gold_path (fail-closed)")
            try:
                self._gold_word_guard, self._gold_atoms_guard = build_gold_guard(gold_path, conventional=conventional)
            except (OSError, ValueError, UnicodeDecodeError) as e:
                raise GoldSetViolationError(f"gold set unreadable or malformed ({gold_path}): {e}") from e
        # Memo key includes consonant sub-series identity so PA3/RA2/A2/etc. never collide in cache
        self._ll_memo: dict[tuple[str, tuple[tuple[str, str, str, str], ...], bool], float] = {}

    def _check_gold_word(self, word: str, *, gold_run: bool) -> None:
        if self._enforce_gold and not gold_run and self._gold_word_guard is not None and self._gold_word_guard(word):
            raise GoldSetViolationError(
                f"refused gold-set word {word!r} in ShoreshV2 (pass gold_run=True only for authorized gold runs)"
            )

    def _check_gold_atoms(self, atoms: tuple[SignAtom, ...], *, gold_run: bool) -> None:
        if self._enforce_gold and not gold_run and self._gold_atoms_guard is not None and self._gold_atoms_guard(atoms):
            w = "-".join(a.canonical for a in atoms)
            raise GoldSetViolationError(
                f"refused gold-set sign sequence {w!r} in ShoreshV2 (pass gold_run=True only for authorized gold runs)"
            )

    def _candidate_patterns(
        self,
        space: CompiledFamilySpace,
        obs_sig: tuple[str, ...],
        obs_len: int,
        *,
        exhaustive: bool = False,
    ) -> tuple[list[tuple[tuple[SourceUnit, ...], str]], bool]:
        """Return (candidate_patterns, was_exhaustive)."""
        if exhaustive or len(obs_sig) <= 1 or len(space.pattern_priors) <= EXHAUSTIVE_PATTERN_CAP:
            return list(space.pattern_priors.keys()), True
        seen: set[tuple[tuple[SourceUnit, ...], str]] = set()
        for pk in space.pattern_by_sig.get(obs_sig, ()):
            seen.add(pk)
        for pk in space.pattern_by_del1.get(obs_sig, ()):
            seen.add(pk)
        # Include 1-deletion AND 1-substitution (del1->del1) for BOTH 2-cons and 3+-cons signatures!
        for d1 in _del1_sigs(obs_sig):
            for pk in space.pattern_by_sig.get(d1, ()):
                seen.add(pk)
            for pk in space.pattern_by_del1.get(d1, ()):
                seen.add(pk)
        max_u = obs_len + 3
        min_u = max(1, obs_len - 1)
        return [pk for pk in seen if min_u <= len(pk[0]) <= max_u], False

    def _candidate_entries(
        self,
        space: CompiledFamilySpace,
        obs_sig: tuple[str, ...],
        obs_len: int,
        *,
        exhaustive: bool = False,
    ) -> list[FormEntry]:
        if exhaustive or len(obs_sig) <= 1 or len(space.entries) <= EXHAUSTIVE_PATTERN_CAP:
            return list(space.entries)
        idxs: set[int] = set()
        idxs.update(space.by_sig.get(obs_sig, ()))
        idxs.update(space.by_sig_del1.get(obs_sig, ()))
        for d1 in _del1_sigs(obs_sig):
            idxs.update(space.by_sig.get(d1, ()))
            idxs.update(space.by_sig_del1.get(d1, ()))
        max_u = obs_len + 3
        min_u = max(1, obs_len - 1)
        return [space.entries[i] for i in sorted(idxs) if min_u <= len(space.entries[i].units) <= max_u]

    def _noise_floor_for_seq(self, seq: tuple[SignReading, ...]) -> float:
        """Unretrieved-tail noise floor scaling with seq's own empirical vowel background."""
        v_bg_sum = sum(math.log(self.vowel_bg.get(r.vowel, 0.20)) for r in seq if r.vowel)
        return -5.6 * len(seq) + v_bg_sum

    def _family_log_prob_unchecked(
        self,
        family: str,
        atoms: tuple[SignAtom, ...],
        *,
        exhaustive: bool = False,
    ) -> float | None:
        space = self.spaces.get(family)
        if space is None or space.n_clusters == 0:
            return None

        word_readings = expand_word_readings(atoms)
        reading_terms: list[float] = []
        L = len(atoms)

        for seq, r_prior in word_readings:
            r_key = tuple((r.series, r.vowel, r.kind, r.consonant or "") for r in seq)
            memo_key = (family, r_key, exhaustive)
            lp = self._ll_memo.get(memo_key)
            if lp is None:
                obs_sig = _coarse_obs_signature(seq)
                pats, is_exh = self._candidate_patterns(space, obs_sig, L, exhaustive=exhaustive)
                # Only add an unretrieved-tail floor when patterns were actually pruned!
                terms: list[float] = [] if is_exh else [self._noise_floor_for_seq(seq)]
                for units, prov in pats:
                    prior_lp = space.pattern_priors[(units, prov)]
                    align_lp = forward_align_log_prob(
                        units, seq, family=family, provenance=prov, vowel_bg=self.vowel_bg
                    )
                    terms.append(prior_lp + align_lp)
                lp = _logsumexp(terms) if terms else self._noise_floor_for_seq(seq)
                self._ll_memo[memo_key] = lp
            reading_terms.append(math.log(r_prior) + lp)
        return _logsumexp(reading_terms)

    def _family_info_bits_unchecked(
        self,
        family: str,
        atoms: tuple[SignAtom, ...],
        *,
        exhaustive: bool = False,
    ) -> float | None:
        lp = self._family_log_prob_unchecked(family, atoms, exhaustive=exhaustive)
        if lp is None:
            return None
        return (lp - self.pos_model.log_p0_word(atoms)) / LN2

    def family_log_prob(
        self,
        family: str,
        atoms: tuple[SignAtom, ...],
        *,
        exhaustive: bool = False,
        gold_run: bool = False,
    ) -> float | None:
        """Compute marginal log P_F(w | z) in nats (guarded against gold-set words)."""
        self._check_gold_atoms(atoms, gold_run=gold_run)
        return self._family_log_prob_unchecked(family, atoms, exhaustive=exhaustive)

    def family_info_bits(
        self,
        family: str,
        atoms: tuple[SignAtom, ...],
        *,
        exhaustive: bool = False,
        gold_run: bool = False,
    ) -> float | None:
        """Information gain I_F(w) = log2 [P_F(w | z) / P_0(w | z)] in bits (guarded)."""
        self._check_gold_atoms(atoms, gold_run=gold_run)
        return self._family_info_bits_unchecked(family, atoms, exhaustive=exhaustive)

    def _top_hits_unchecked(
        self,
        family: str,
        atoms: tuple[SignAtom, ...],
        *,
        top: int = 5,
        exhaustive: bool = False,
        allowed_clusters: frozenset[str] | None = None,
    ) -> tuple[list[CandidateHit], float | None, str | None]:
        """Return (top_k hits, marginal log P_F(w), top_cluster_id independent of `top` cap)."""
        space = self.spaces.get(family)
        if space is None or space.n_clusters == 0:
            return [], None, None

        log_p0 = self.pos_model.log_p0_word(atoms)
        word_readings = expand_word_readings(atoms)
        cluster_terms: dict[str, list[float]] = {}
        cluster_best: dict[str, tuple[float, float, FormEntry, tuple[SignReading, ...]]] = {}

        for seq, r_prior in word_readings:
            r_lp = math.log(r_prior)
            obs_sig = _coarse_obs_signature(seq)
            entries = self._candidate_entries(space, obs_sig, len(atoms), exhaustive=exhaustive)
            for e in entries:
                if allowed_clusters is not None and e.cluster_id not in allowed_clusters:
                    continue
                align_lp = forward_align_log_prob(
                    e.units, seq, family=family, provenance=e.provenance, vowel_bg=self.vowel_bg
                )
                joint_lp = r_lp + e.log_prior + align_lp
                cluster_terms.setdefault(e.cluster_id, []).append(joint_lp)
                prev = cluster_best.get(e.cluster_id)
                # Rank representative form by joint_lp (prior + alignment), never low-prior outlier
                if prev is None or joint_lp > prev[0]:
                    cluster_best[e.cluster_id] = (joint_lp, align_lp, e, seq)

        if not cluster_terms:
            return [], None, None

        cluster_post_lp = {cid: _logsumexp(lps) for cid, lps in cluster_terms.items()}
        full_lp = self._family_log_prob_unchecked(family, atoms, exhaustive=exhaustive) if allowed_clusters is None else None
        total_cluster_lp = _logsumexp(list(cluster_post_lp.values()))
        denom_lp = max(total_cluster_lp, full_lp) if full_lp is not None else total_cluster_lp
        ordered = sorted(cluster_post_lp.items(), key=lambda kv: (-kv[1], kv[0]))
        top_cid = ordered[0][0] if ordered else None
        ranked = ordered[:top] if top > 0 else []

        hits: list[CandidateHit] = []
        for cid, clp in ranked:
            _, align_lp, e, seq = cluster_best[cid]
            _, trace = viterbi_align_trace(
                e.units, seq, family=family, provenance=e.provenance, vowel_bg=self.vowel_bg
            )
            fit_bits = (align_lp - log_p0) / LN2
            post_share = min(1.0, math.exp(clp - denom_lp)) if denom_lp > -math.inf else 0.0
            hits.append(CandidateHit(
                family=e.family,
                stratum=e.stratum,
                cluster_id=e.cluster_id,
                branch=e.branch,
                form_raw=e.form_raw,
                meaning=e.meaning,
                provenance=e.provenance,
                morph_rule=e.morph_rule,
                log_likelihood_bits=fit_bits,
                posterior_share=post_share,
                scribal_trace=tuple(trace),
            ))
        return hits, denom_lp, top_cid

    def top_hits(
        self,
        family: str,
        atoms: tuple[SignAtom, ...],
        *,
        top: int = 5,
        exhaustive: bool = False,
        allowed_clusters: frozenset[str] | None = None,
        gold_run: bool = False,
    ) -> tuple[list[CandidateHit], float | None]:
        """Return (top_k CandidateHits with Viterbi scribal traces, marginal log P_F(w)) (guarded)."""
        self._check_gold_atoms(atoms, gold_run=gold_run)
        hits, denom_lp, _ = self._top_hits_unchecked(
            family, atoms, top=top, exhaustive=exhaustive, allowed_clusters=allowed_clusters
        )
        return hits, denom_lp

    def _ensure_semantic_domains(self, focal_family: str) -> dict[str, frozenset[str]]:
        cached = self._sem_domains.get(focal_family)
        if cached is None:
            space = self.spaces.get(focal_family)
            if space is None:
                cached = {}
            else:
                cached = cluster_domains(space.cluster_meanings, space.cluster_glosses)
            self._sem_domains[focal_family] = cached
        return cached

    def _semantic_eval(
        self,
        word: str,
        atoms: tuple[SignAtom, ...],
        focal_family: str,
        top_phon_cid: str | None,
        null_t_draws: list[tuple[SignAtom, ...]],
        null_g_draws: list[tuple[SignAtom, ...]],
        *,
        context_of: str | None = None,
    ) -> SemanticEvaluation | None:
        if self._contexts is None:
            try:
                self._contexts = Contexts(load_corpus())
            except (OSError, ValueError, KeyError, RuntimeError):
                return None
        source = context_of or word
        att, known = self._contexts.attestations(source)
        ctx = self._contexts.context(source)
        if ctx is None:
            return SemanticEvaluation(None, att, known, 0, None, None, None, None, None)

        domains = self._ensure_semantic_domains(focal_family)
        fit_cids = frozenset(cid for cid, doms in domains.items() if fits(doms, ctx))
        space = self.spaces.get(focal_family)
        if not fit_cids or space is None or space.n_clusters == 0:
            return SemanticEvaluation(sorted(ctx), att, known, len(fit_cids), None, None, None, None, False)

        log_fit_shift = math.log(space.n_clusters / len(fit_cids))

        def gated_log_prob(a_seq: tuple[SignAtom, ...]) -> float:
            w_reads = expand_word_readings(a_seq)
            r_terms: list[float] = []
            for seq, r_prior in w_reads:
                obs_sig = _coarse_obs_signature(seq)
                entries = self._candidate_entries(space, obs_sig, len(a_seq), exhaustive=False)
                terms = [self._noise_floor_for_seq(seq)]
                for e in entries:
                    if e.cluster_id in fit_cids:
                        alp = forward_align_log_prob(
                            e.units, seq, family=focal_family, provenance=e.provenance, vowel_bg=self.vowel_bg
                        )
                        terms.append(e.log_prior + log_fit_shift + alp)
                r_terms.append(math.log(r_prior) + _logsumexp(terms))
            return _logsumexp(r_terms)

        def gated_bits(a_seq: tuple[SignAtom, ...]) -> float:
            return (gated_log_prob(a_seq) - self.pos_model.log_p0_word(a_seq)) / LN2

        obs_lp_sem = gated_log_prob(atoms)
        obs_bits = (obs_lp_sem - self.pos_model.log_p0_word(atoms)) / LN2
        hits_sem, _, _ = self._top_hits_unchecked(focal_family, atoms, top=1, allowed_clusters=fit_cids)
        best_hit = hits_sem[0] if hits_sem else None

        p_t = None
        if null_t_draws:
            p_t, _, _ = empirical_p_ge(obs_bits, [gated_bits(d) for d in null_t_draws])
        p_g = None
        if null_g_draws:
            # Null G compares raw log P_F holding log_p0(w) fixed (no phantom-sign log_p0 boost!)
            p_g, _, _ = empirical_p_ge(obs_lp_sem, [gated_log_prob(d) for d in null_g_draws])

        same_root = (best_hit is not None and top_phon_cid is not None and best_hit.cluster_id == top_phon_cid)
        return SemanticEvaluation(
            context=sorted(ctx),
            attestations=att,
            known_attestations=known,
            fitting_clusters=len(fit_cids),
            best_fitting_hit=best_hit,
            info_bits_sem=obs_bits,
            p_null_t_sem=p_t,
            p_null_g_sem=p_g,
            matches_top_phonological_cluster=same_root,
        )

    @staticmethod
    def _margin_for(scores: dict[str, float | None], focal: str) -> tuple[float | None, str | None]:
        sf = scores.get(focal)
        if sf is None:
            return None, None
        rivals = [(f, v) for f, v in scores.items() if f != focal and v is not None]
        if not rivals:
            return None, None
        best_r, best_v = max(rivals, key=lambda kv: kv[1])
        return sf - best_v, best_r

    def query(
        self,
        word: str,
        *,
        focal_family: str = "semitic",
        script: str = "LA",
        n_null: int = DEFAULT_N_NULL,
        seed: int = DEFAULT_SEED,
        top: int = 5,
        run_semantic: bool = True,
        context_of: str | None = None,
        exhaustive: bool = False,
        gold_run: bool = False,
    ) -> ResultV2:
        """Score one Aegean word across all loaded families with coherent Null G, Null T, and Null V."""
        canon_w = canonicalize_word(word)
        self._check_gold_word(canon_w, gold_run=gold_run)
        if context_of:
            self._check_gold_word(canonicalize_word(context_of), gold_run=gold_run)
        atoms = parse_word(canon_w, conventional=self.conventional, script=script)
        self._check_gold_atoms(atoms, gold_run=gold_run)

        n_signs = len(atoms)
        n_cons = sum(1 for a in atoms if a.primary.series)
        grid_n, grid_floor = grid_resolution_floor(atoms)
        active_fams = [f for f in FAMILIES if f in self.spaces]
        stratum_scope = next((self.spaces[f].stratum_scope for f in active_fams), "unknown")

        # 1. Observed marginal log P_F(w), I_F(w), and exact vowel-normalized score (for Null V)
        obs_lp: dict[str, float | None] = {
            f: self._family_log_prob_unchecked(f, atoms, exhaustive=exhaustive) for f in active_fams
        }
        obs_log_p0 = self.pos_model.log_p0_word(atoms)
        obs_log_pv = self.pos_model.log_p0_vowels(atoms)
        obs_bits: dict[str, float | None] = {
            f: (None if obs_lp[f] is None else (obs_lp[f] - obs_log_p0) / LN2)  # type: ignore[operator]
            for f in active_fams
        }
        obs_vbits: dict[str, float | None] = {
            f: (None if obs_lp[f] is None else (obs_lp[f] - obs_log_pv) / LN2)  # type: ignore[operator]
            for f in active_fams
        }

        focal_bits = obs_bits.get(focal_family)
        margin_bits, best_rival = self._margin_for(obs_bits, focal_family)
        valid_obs = {f: v for f, v in obs_bits.items() if v is not None}
        winning_fam = max(valid_obs, key=valid_obs.__getitem__) if valid_obs else None

        # 2. Shared coherent null draws across ALL families
        null_g_draws = generate_null_g(atoms, n_null, seed, canon_w) if n_null > 0 else []
        null_t_draws, t_gaps = generate_null_t(atoms, self.pos_model, n_null, seed, canon_w) if n_null > 0 else ([], 0)
        null_v_draws = generate_null_v(atoms, self.pos_model, n_null, seed, canon_w) if n_null > 0 else []

        # Null T: full I_F(d) = (log P_F(d) - log P_0(d)) / ln 2
        t_fams: dict[str, list[float]] = {f: [] for f in active_fams}
        t_margins: list[float] = []
        for d_atoms in null_t_draws:
            d_p0 = self.pos_model.log_p0_word(d_atoms)
            d_bits: dict[str, float | None] = {}
            for f in active_fams:
                dlp = self._family_log_prob_unchecked(f, d_atoms, exhaustive=exhaustive)
                d_bits[f] = None if dlp is None else (dlp - d_p0) / LN2
                if d_bits[f] is not None:
                    t_fams[f].append(d_bits[f])  # type: ignore[arg-type]
            dm, _ = self._margin_for(d_bits, focal_family)
            if dm is not None:
                t_margins.append(dm)

        # Null G: hold original log_p0(w) constant for single-family score (no phantom-sign boost!),
        # and log_p0 cancels analytically in 5-family margin M_F = (log P_focal - max log P_rival) / ln 2!
        g_fams: dict[str, list[float]] = {f: [] for f in active_fams}
        g_margins: list[float] = []
        for d_atoms in null_g_draws:
            d_lp_bits: dict[str, float | None] = {}
            for f in active_fams:
                dlp = self._family_log_prob_unchecked(f, d_atoms, exhaustive=exhaustive)
                d_lp_bits[f] = None if dlp is None else dlp / LN2
                if d_lp_bits[f] is not None:
                    g_fams[f].append(d_lp_bits[f])  # type: ignore[arg-type]
            dm, _ = self._margin_for(d_lp_bits, focal_family)
            if dm is not None:
                g_margins.append(dm)

        # Null V: exact vowel-background normalized score (log P_F(d) - sum log P_0(v_i)) / ln 2
        # Guarantees EXACT 0.0000 vocalic bits on unvocalized abjad families (Middle Egyptian)!
        v_fams: dict[str, list[float]] = {f: [] for f in active_fams}
        v_margins: list[float] = []
        for d_atoms in null_v_draws:
            d_pv = self.pos_model.log_p0_vowels(d_atoms)
            d_vbits: dict[str, float | None] = {}
            for f in active_fams:
                dlp = self._family_log_prob_unchecked(f, d_atoms, exhaustive=exhaustive)
                d_vbits[f] = None if dlp is None else (dlp - d_pv) / LN2
                if d_vbits[f] is not None:
                    v_fams[f].append(d_vbits[f])  # type: ignore[arg-type]
            dm, _ = self._margin_for(d_vbits, focal_family)
            if dm is not None:
                v_margins.append(dm)

        # 3. Per-family evaluations & top Viterbi scribal traces
        fam_evals: dict[str, FamilyEvaluation] = {}
        top_phon_cid: str | None = None
        for f in active_fams:
            sc = obs_bits[f]
            obs_g = None if obs_lp[f] is None else (obs_lp[f] / LN2)  # type: ignore[operator]
            obs_v = obs_vbits[f]
            pg = empirical_p_ge(obs_g, g_fams[f])[0] if (obs_g is not None and g_fams[f]) else None
            pt = empirical_p_ge(sc, t_fams[f])[0] if (sc is not None and t_fams[f]) else None
            pv = empirical_p_ge(obs_v, v_fams[f])[0] if (obs_v is not None and v_fams[f]) else None
            t_mean = (sum(t_fams[f]) / len(t_fams[f])) if t_fams[f] else None
            t_q95 = sorted(t_fams[f])[int(0.95 * (len(t_fams[f]) - 1))] if t_fams[f] else None
            disp_top = top if f == focal_family else min(2, top)
            hits, _, cid_top = self._top_hits_unchecked(f, atoms, top=disp_top, exhaustive=exhaustive)
            if f == focal_family:
                top_phon_cid = cid_top
            fam_evals[f] = FamilyEvaluation(
                family=f,
                n_clusters=self.spaces[f].n_clusters,
                info_bits=sc,
                p_null_g=pg,
                p_null_t=pt,
                p_null_v=pv,
                null_t_mean_bits=t_mean,
                null_t_q95_bits=t_q95,
                top_hits=hits,
            )

        p_margin_g = empirical_p_ge(margin_bits, g_margins)[0] if (margin_bits is not None and g_margins) else None
        p_margin_t = empirical_p_ge(margin_bits, t_margins)[0] if (margin_bits is not None and t_margins) else None
        p_margin_v = empirical_p_ge(margin_bits, v_margins)[0] if (margin_bits is not None and v_margins) else None

        focal_eval = fam_evals.get(focal_family)
        p_voc = focal_eval.p_null_v if focal_eval else None
        focal_vbits = obs_vbits.get(focal_family)
        voc_gain = (
            (focal_vbits - (sum(v_fams[focal_family]) / len(v_fams[focal_family])))
            if (focal_vbits is not None and v_fams.get(focal_family))
            else None
        )

        # 4. Root-matched independent semantic evaluation
        sem_eval = (
            self._semantic_eval(canon_w, atoms, focal_family, top_phon_cid, null_t_draws, null_g_draws, context_of=context_of)
            if run_semantic
            else None
        )

        notes: list[str] = []
        if t_gaps:
            notes.append(f"Null T: {t_gaps} fabrication draws found no template-matched decoy")
        if grid_floor >= P_SIGNAL:
            notes.append(f"Null G resolution floor is {grid_floor:.4f} ({grid_n} distinct series assignments)")
        if n_null <= 0:
            notes.append("n_null=0: null calibration skipped; verdict set to INSUFFICIENT_DATA")

        verdict = self._classify_verdict(
            focal_eval=focal_eval,
            n_signs=n_signs,
            grid_floor=grid_floor,
            margin_bits=margin_bits,
            p_margin_t=p_margin_t,
            p_margin_g=p_margin_g,
            sem_eval=sem_eval,
        )
        if (
            verdict == "SYLLABIC_SIGNAL"
            and focal_eval is not None
            and focal_eval.info_bits is not None
            and focal_eval.info_bits <= 0.0
            and margin_bits is not None
            and margin_bits > 0.0
            and grid_floor < P_SIGNAL
            and p_margin_t is not None
            and p_margin_t < P_SIGNAL
            and p_margin_g is not None
            and p_margin_g < P_SIGNAL
        ):
            notes.append("Focal info_bits <= 0 (worse than P_0 background); capped below FAMILY_DISCRIMINATING")

        return ResultV2(
            word=canon_w,
            script=script,
            stratum_scope=stratum_scope,
            n_signs=n_signs,
            n_consonants=n_cons,
            conventional=self.conventional,
            grid_assignments=grid_n,
            grid_p_floor=grid_floor,
            focal_family=focal_family,
            winning_family=winning_fam,
            focal_info_bits=focal_bits,
            family_margin_bits=margin_bits,
            best_rival_family=best_rival,
            p_margin_null_g=p_margin_g,
            p_margin_null_t=p_margin_t,
            p_margin_null_v=p_margin_v,
            p_vocalic_gain=p_voc,
            vocalic_gain_bits=voc_gain,
            verdict=verdict,
            families=fam_evals,
            semantic=sem_eval,
            notes=notes,
        )

    @staticmethod
    def _classify_verdict(
        *,
        focal_eval: FamilyEvaluation | None,
        n_signs: int,
        grid_floor: float,
        margin_bits: float | None,
        p_margin_t: float | None,
        p_margin_g: float | None,
        sem_eval: SemanticEvaluation | None,
    ) -> str:
        """Strictly monotonic verdict hierarchy:
          INSUFFICIENT_DATA | LOW_POWER | NO_EXCESS_FIT
          SHORT_CONTEXT_RESCUE (short/underpowered word rescued strictly by semantic gate)
          SYLLABIC_SIGNAL ⊂ FAMILY_DISCRIMINATING ⊂ CONTEXT_SUPPORTED
        """
        if focal_eval is None or focal_eval.info_bits is None or focal_eval.n_clusters == 0:
            return "INSUFFICIENT_DATA"

        pt = focal_eval.p_null_t
        if pt is None:
            # Zero null replicates run (--n 0): cannot claim NO_EXCESS_FIT without a null!
            return "INSUFFICIENT_DATA"

        t_ok = pt < P_SIGNAL
        if not t_ok:
            # Dedicated lower rescue tier ONLY for genuinely short/underpowered words (never leaps above FAMILY_DISCRIMINATING!)
            is_short = n_signs <= 2 or grid_floor >= P_SIGNAL
            sem_g_ok = (
                sem_eval.p_null_g_sem is not None and sem_eval.p_null_g_sem < P_SIGNAL
            ) if (sem_eval is not None and grid_floor < P_SIGNAL) else True
            if (
                is_short
                and sem_eval is not None
                and sem_eval.p_null_t_sem is not None
                and sem_eval.p_null_t_sem < P_STRONG
                and sem_g_ok
                and sem_eval.best_fitting_hit is not None
            ):
                return "SHORT_CONTEXT_RESCUE"
            if grid_floor >= P_SIGNAL:
                return "LOW_POWER"
            return "NO_EXCESS_FIT"

        # Passes SYLLABIC_SIGNAL; FAMILY_DISCRIMINATING requires positive absolute info gain (I_F > 0),
        # testable Null G, and BOTH Null T and Null G five-family margin < 0.05.
        m_g_ok = grid_floor < P_SIGNAL and p_margin_g is not None and p_margin_g < P_SIGNAL
        m_t_ok = p_margin_t is not None and p_margin_t < P_SIGNAL
        discriminating = (
            focal_eval.info_bits > 0.0
            and margin_bits is not None
            and margin_bits > 0.0
            and m_t_ok
            and m_g_ok
        )

        sem_ok = (
            sem_eval is not None
            and sem_eval.p_null_t_sem is not None
            and sem_eval.p_null_t_sem < P_STRONG
            and sem_eval.p_null_g_sem is not None
            and sem_eval.p_null_g_sem < P_SIGNAL
            and sem_eval.matches_top_phonological_cluster is True
        )
        if discriminating and sem_ok:
            return "CONTEXT_SUPPORTED"
        if discriminating:
            return "FAMILY_DISCRIMINATING"
        return "SYLLABIC_SIGNAL"
