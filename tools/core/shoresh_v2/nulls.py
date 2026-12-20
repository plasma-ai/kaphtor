"""Shoresh v2 coherent three-null calibration battery (Null G, Null T, Null V) + Kober cluster null.

  1. Null G (Coherent Grid Permutation):
       Draws ONE global permutation of the 12 Aegean consonant series per replicate, applies it
       coherently to every occurrence of every sign (KA/KI/KU move together), preserves vowels,
       SIGN_ALIASES, and polyphonic dependencies, and shares the identical replicate across all
       five language families. Reports the exact attainable resolution floor (1/12, 1/132, ...).
  2. Null T (Position- & Template-Matched Fabrication):
       Draws corpus-weighted non-real sign sequences matching exact sign count, exact slot template
       (V / CV / VC / C), polyphonic multiplicity (matching monophonic vs polyphonic sign slots),
       and OCP / adjacent-repeat pattern.
  3. Null V (Consonant-Fixed Vowel-Resampling Null):
       Holds consonant series fixed and resamples ONLY vowels from empirical positional distributions
       (preserving VC/C signs without mangling canonical names). Scored against exact `log_p0_vowels`
       so 100% unvocalized abjads (Middle Egyptian) yield exact 0.0000 vocalic bits (< 1e-12).
  4. Cluster-level permutation test for Kober paradigms (fixing A25's correlated Stouffer Z).

Pure Python standard library only.

Attribution: di Mino
"""
from __future__ import annotations

import hashlib
import itertools
import math
import random
from collections import Counter
from collections.abc import Callable, Iterable
from dataclasses import dataclass

from .signs import (
    CONSONANT_SERIES,
    SignAtom,
    SignReading,
    UnmappedSignError,
    parse_word,
    permute_atoms_grid,
)


def deterministic_rng(seed: int, word: str, channel: str) -> random.Random:
    """Per-word, per-channel deterministic PRNG independent of batch order."""
    digest = hashlib.sha256(f"{seed}\x00{word}\x00{channel}".encode()).digest()
    return random.Random(int.from_bytes(digest[:8], "big"))


@dataclass
class PositionalModel:
    """Empirical corpus sign & vowel distributions by position (initial, medial, final) and slot kind."""
    # pos -> (kind, is_poly) -> (tuple_of_SignAtoms, tuple_of_counts)
    by_pos_kind_poly: dict[str, dict[tuple[str, bool], tuple[tuple[SignAtom, ...], tuple[int, ...]]]]
    # pos -> kind -> (tuple_of_SignAtoms, tuple_of_counts) (backoff pool)
    by_pos_kind: dict[str, dict[str, tuple[tuple[SignAtom, ...], tuple[int, ...]]]]
    # pos -> (tuple_of_vowels, tuple_of_probs)
    vowel_by_pos: dict[str, tuple[tuple[str, ...], tuple[float, ...]]]
    # Global vowel background P_0(v)
    vowel_bg: dict[str, float]
    # Position-conditioned sign log P_0(series, vowel, kind | pos)
    sign_log_p0: dict[str, dict[tuple[str, str, str], float]]
    default_log_p0: dict[str, float]
    real_words: frozenset[str]

    def log_p0_word(self, atoms: tuple[SignAtom, ...]) -> float:
        """Background log-probability log P_0(w | length, position) in nats."""
        n = len(atoms)
        total = 0.0
        for i, a in enumerate(atoms):
            pos = "initial" if i == 0 else ("final" if i == n - 1 else "medial")
            key = (a.primary.series, a.primary.vowel, a.primary.kind)
            total += self.sign_log_p0[pos].get(key, self.default_log_p0[pos])
        return total

    def log_p0_vowels(self, atoms: tuple[SignAtom, ...]) -> float:
        """Global vowel background log-probability sum_i log P_0(v_i) matching scribal.py's abjad denominator."""
        return sum(math.log(self.vowel_bg.get(a.primary.vowel, 0.20)) for a in atoms if a.primary.vowel)


def build_positional_model(
    corpus_words: Iterable[str],
    *,
    conventional: bool = False,
) -> PositionalModel:
    """Build empirical positional sign & vowel distributions from corpus multi-sign words."""
    pos_kind_counts: dict[str, dict[str, Counter]] = {
        p: {"V": Counter(), "CV": Counter(), "VC": Counter(), "C": Counter()} for p in ("initial", "medial", "final")
    }
    pos_kp_counts: dict[str, dict[tuple[str, bool], Counter]] = {
        p: {(k, poly): Counter() for k in ("V", "CV", "VC", "C") for poly in (False, True)}
        for p in ("initial", "medial", "final")
    }
    vowel_pos_counts: dict[str, Counter] = {p: Counter() for p in ("initial", "medial", "final")}
    global_v: Counter = Counter()
    sign_key_counts: dict[str, Counter] = {p: Counter() for p in ("initial", "medial", "final")}
    real: set[str] = set()
    atom_cache: dict[str, SignAtom] = {}

    for w in corpus_words:
        if "-" not in w:
            continue
        try:
            atoms = parse_word(w, conventional=conventional)
        except UnmappedSignError:
            continue
        real.add("-".join(a.canonical for a in atoms))
        n = len(atoms)
        for i, a in enumerate(atoms):
            pos = "initial" if i == 0 else ("final" if i == n - 1 else "medial")
            atom_cache[a.canonical] = a
            pos_kind_counts[pos][a.kind][a.canonical] += 1
            pos_kp_counts[pos][(a.kind, a.is_polyphonic)][a.canonical] += 1
            if a.vowel:
                vowel_pos_counts[pos][a.vowel] += 1
                global_v[a.vowel] += 1
            sign_key_counts[pos][(a.primary.series, a.primary.vowel, a.primary.kind)] += 1

    by_pos_kind: dict[str, dict[str, tuple[tuple[SignAtom, ...], tuple[int, ...]]]] = {}
    by_pos_kind_poly: dict[str, dict[tuple[str, bool], tuple[tuple[SignAtom, ...], tuple[int, ...]]]] = {}
    for pos in ("initial", "medial", "final"):
        by_pos_kind[pos] = {}
        for kind in ("V", "CV", "VC", "C"):
            c = pos_kind_counts[pos][kind]
            if c:
                items = sorted(c.items())
                by_pos_kind[pos][kind] = (tuple(atom_cache[k] for k, _ in items), tuple(v for _, v in items))
            else:
                by_pos_kind[pos][kind] = ((), ())
        by_pos_kind_poly[pos] = {}
        for kp, c in pos_kp_counts[pos].items():
            if c:
                items = sorted(c.items())
                by_pos_kind_poly[pos][kp] = (tuple(atom_cache[k] for k, _ in items), tuple(v for _, v in items))
            else:
                by_pos_kind_poly[pos][kp] = ((), ())

    v_order = ("a", "e", "i", "o", "u")
    tot_gv = sum(global_v.values()) + 5.0
    vowel_bg = {v: (global_v[v] + 1.0) / tot_gv for v in v_order}

    vowel_by_pos: dict[str, tuple[tuple[str, ...], tuple[float, ...]]] = {}
    for pos in ("initial", "medial", "final"):
        tot = sum(vowel_pos_counts[pos].values()) + 5.0
        vowel_by_pos[pos] = (v_order, tuple((vowel_pos_counts[pos][v] + 1.0) / tot for v in v_order))

    sign_log_p0: dict[str, dict[tuple[str, str, str], float]] = {}
    default_log_p0: dict[str, float] = {}
    vocab_size = 65.0
    for pos in ("initial", "medial", "final"):
        c = sign_key_counts[pos]
        tot = sum(c.values()) + vocab_size
        sign_log_p0[pos] = {k: math.log((cnt + 1.0) / tot) for k, cnt in c.items()}
        default_log_p0[pos] = math.log(1.0 / tot)

    return PositionalModel(
        by_pos_kind_poly=by_pos_kind_poly,
        by_pos_kind=by_pos_kind,
        vowel_by_pos=vowel_by_pos,
        vowel_bg=vowel_bg,
        sign_log_p0=sign_log_p0,
        default_log_p0=default_log_p0,
        real_words=frozenset(real),
    )


def grid_resolution_floor(atoms: tuple[SignAtom, ...]) -> tuple[int, float]:
    """Return (n_distinct_assignments, attainable_p_floor) under global 12-series permutation."""
    uniq_series = {a.primary.series for a in atoms if a.primary.series in CONSONANT_SERIES}
    k = len(uniq_series)
    if k == 0:
        return 1, 1.0
    n_assign = 1
    for i in range(k):
        n_assign *= (len(CONSONANT_SERIES) - i)
    return n_assign, 1.0 / n_assign


def generate_null_g(
    atoms: tuple[SignAtom, ...],
    n: int,
    seed: int,
    word_key: str,
) -> list[tuple[SignAtom, ...]]:
    """Generate N coherent global consonant-series permutations (shared across all 5 families)."""
    rng = deterministic_rng(seed, word_key, "NULL_G")
    out: list[tuple[SignAtom, ...]] = []
    base = list(CONSONANT_SERIES)
    for _ in range(n):
        shuf = base[:]
        rng.shuffle(shuf)
        perm = dict(zip(base, shuf))
        out.append(permute_atoms_grid(atoms, perm))
    return out


def _has_adj_repeat(atoms: tuple[SignAtom, ...]) -> bool:
    cons = [a.primary.series for a in atoms if a.primary.series]
    return any(x == y for x, y in itertools.pairwise(cons))


def generate_null_t(
    atoms: tuple[SignAtom, ...],
    pos_model: PositionalModel,
    n: int,
    seed: int,
    word_key: str,
    *,
    max_tries_per_draw: int = 40,
) -> tuple[list[tuple[SignAtom, ...]], int]:
    """Generate up to N position-, template-, and polyphony-matched fabricated sign sequences."""
    rng = deterministic_rng(seed, word_key, "NULL_T")
    L = len(atoms)
    ocp = not _has_adj_repeat(atoms)
    pools: list[tuple[tuple[SignAtom, ...], tuple[int, ...]]] = []

    for i, a in enumerate(atoms):
        pos = "initial" if i == 0 else ("final" if i == L - 1 else "medial")
        # 1. Exact (pos, kind, is_polyphonic) pool
        cands, weights = pos_model.by_pos_kind_poly[pos].get((a.kind, a.is_polyphonic), ((), ()))
        # 2. Backoff: same (kind, is_polyphonic) across all positions
        if not cands:
            mc, mw = [], []
            for p2 in ("initial", "medial", "final"):
                c2, w2 = pos_model.by_pos_kind_poly[p2].get((a.kind, a.is_polyphonic), ((), ()))
                mc.extend(c2)
                mw.extend(w2)
            cands, weights = tuple(mc), tuple(mw)
        # 3. Backoff: same (pos, kind) ignoring polyphony
        if not cands:
            cands, weights = pos_model.by_pos_kind[pos].get(a.kind, ((), ()))
        # 4. Backoff: same kind across all positions
        if not cands:
            mc, mw = [], []
            for p2 in ("initial", "medial", "final"):
                c2, w2 = pos_model.by_pos_kind[p2].get(a.kind, ((), ()))
                mc.extend(c2)
                mw.extend(w2)
            cands, weights = tuple(mc), tuple(mw)
        # 5. Ultimate backoff: keep observed sign atom (rare VC/C slot)
        if not cands:
            cands, weights = (a,), (1,)
        pools.append((cands, weights))

    out: list[tuple[SignAtom, ...]] = []
    gaps = 0
    for _ in range(n):
        found = None
        for _ in range(max_tries_per_draw):
            draw = tuple(rng.choices(cands, weights=weights, k=1)[0] for cands, weights in pools)
            if ocp and _has_adj_repeat(draw):
                continue
            wstr = "-".join(a.canonical for a in draw)
            if wstr in pos_model.real_words or wstr == word_key:
                continue
            found = draw
            break
        if found is not None:
            out.append(found)
        else:
            gaps += 1
    return out, gaps


def generate_null_v(
    atoms: tuple[SignAtom, ...],
    pos_model: PositionalModel,
    n: int,
    seed: int,
    word_key: str,
) -> list[tuple[SignAtom, ...]]:
    """Hold consonant series fixed and resample ONLY vowels from empirical positional distributions.

    Preserves VC/C signs without mangling canonical names.
    """
    rng = deterministic_rng(seed, word_key, "NULL_V")
    L = len(atoms)
    out: list[tuple[SignAtom, ...]] = []
    for _ in range(n):
        seq: list[SignAtom] = []
        for i, a in enumerate(atoms):
            if a.kind in ("VC", "C") or not a.vowel:
                seq.append(a)
                continue
            pos = "initial" if i == 0 else ("final" if i == L - 1 else "medial")
            vs, probs = pos_model.vowel_by_pos[pos]
            new_v = rng.choices(vs, weights=probs, k=1)[0]
            new_readings = tuple(
                SignReading(r.consonant, new_v, r.kind, r.series, r.prior, r.is_primary)
                for r in a.readings
            )
            new_canon = a.canonical if a.canonical.startswith("*") or a.canonical in ("A2", "RA2", "PA3") else f"{a.series}{new_v.upper()}"
            seq.append(SignAtom(a.raw, new_canon, new_readings, a.script))
        out.append(tuple(seq))
    return out


def empirical_p_ge(obs: float, null_vals: list[float]) -> tuple[float, int, int]:
    """Conservative upper-tail empirical p = (1 + #{null >= obs}) / (N + 1)."""
    if not null_vals:
        return 1.0, 0, 0
    eps = 1e-9
    above = sum(1 for x in null_vals if x > obs + eps)
    tied = sum(1 for x in null_vals if abs(x - obs) <= eps)
    return (1 + above + tied) / (len(null_vals) + 1), above, tied


def randomized_p_ge(obs: float, null_vals: list[float], u: float) -> float:
    """A8 calibration helper: (#{null > obs} + u * (#{null == obs} + 1)) / (N + 1)."""
    if not null_vals:
        return u
    eps = 1e-9
    above = sum(1 for x in null_vals if x > obs + eps)
    tied = sum(1 for x in null_vals if abs(x - obs) <= eps)
    return (above + u * (tied + 1)) / (len(null_vals) + 1)


def kober_cluster_permutation_p(
    cluster_words: list[tuple[SignAtom, ...]],
    score_word_fn: Callable[[tuple[SignAtom, ...]], float],
    *,
    n_perm: int = 500,
    seed: int = 20261217,
) -> dict[str, float]:
    """Cluster-level coherent grid-permutation test for Kober paradigm members.

    Applies ONE shared global consonant-series permutation across all inflected forms in the
    cluster per replicate (fixing A25's correlated Stouffer Z inflation).
    Pass a raw log-likelihood or 5-family margin scorer (avoiding unpermuted log_p0 distortion).
    """
    obs_scores = [score_word_fn(w) for w in cluster_words]
    obs_sum = sum(obs_scores)
    rng = deterministic_rng(seed, "|".join("-".join(a.canonical for a in w) for w in cluster_words), "KOBER_CLUSTER")
    base = list(CONSONANT_SERIES)
    null_sums: list[float] = []
    for _ in range(n_perm):
        shuf = base[:]
        rng.shuffle(shuf)
        perm = dict(zip(base, shuf))
        null_sums.append(sum(score_word_fn(permute_atoms_grid(w, perm)) for w in cluster_words))
    p, _, _ = empirical_p_ge(obs_sum, null_sums)
    mean = sum(null_sums) / len(null_sums) if null_sums else 0.0
    var = sum((x - mean) ** 2 for x in null_sums) / len(null_sums) if null_sums else 1.0
    sd = math.sqrt(var) if var > 1e-12 else 1e-9
    return {
        "n_members": len(cluster_words),
        "obs_sum_bits": round(obs_sum, 4),
        "null_mean_bits": round(mean, 4),
        "z_cluster": round((obs_sum - mean) / sd, 3),
        "p_cluster": round(p, 5),
        "n_perm": n_perm,
    }
