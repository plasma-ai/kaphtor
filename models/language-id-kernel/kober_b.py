"""Kernel B: Unsupervised Kober-Trio / Paradigm-Delta Forward Model (KERNEL-SPECS.md §3).

Automatically extracts stem-sharing word pairs and Kober clusters (pairs, trios, n-tuples) from any
corpus of CV sign-key words using Protocol C's c_align.align, without hand-picking any paradigm.
Trains a hierarchical Witten-Bell generative model over (polarity, affix_edge_1 <-> affix_edge_2)
transitions and scores any test corpus in mean bits per extracted transition.

Nothing here reads a Linear A form or the gate split.

Attribution: di Mino
"""
from __future__ import annotations

import collections
import itertools
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "render"))
import c_align as a

Word = tuple
Edge = tuple[tuple, str | None, tuple]  # (prefix_keys, boundary_vowel, suffix_keys)
Polarity = tuple[bool, bool, bool]      # (has_prefix, has_boundary_vowel, has_suffix)
Transition = tuple[Polarity, Edge, Edge]

POLARITIES = (
    (True, False, False),
    (False, True, False),
    (False, False, True),
    (True, True, False),
    (True, False, True),
    (False, True, True),
    (True, True, True),
)


def _edge(side: a.Side) -> Edge:
    bv = side.boundary[1] if side.boundary is not None else None
    return (side.prefix, bv, side.suffix)


def _valid_affix(side: a.Side, max_side: int = 2, max_total: int = 3) -> bool:
    n_pre = len(side.prefix)
    n_suf = len(side.suffix)
    return n_pre <= max_side and n_suf <= max_side and (n_pre + n_suf) <= max_total


def _polarity(e1: Edge, e2: Edge) -> Polarity:
    return (
        bool(e1[0] or e2[0]),
        (e1[1] is not None) or (e2[1] is not None),
        bool(e1[2] or e2[2]),
    )


def extract_pairs(
    words: list[Word],
    min_run: int = 2,
    max_side: int = 2,
    max_total: int = 3,
    max_partners: int = 12,
    *,
    sources: dict[Word, set] | None = None,
) -> list[tuple[Word, Word, Transition]]:
    """Unsupervised extraction of stem-sharing morphological transitions from distinct word types.

    Finds:
      1. Pairs sharing a contiguous run of >= min_run signs (via c_align.align), with affix-sized residues.
      2. 2+-sign stem-final vowel alternations sharing w[:-1] and final consonant series (e.g. SA-RU ~ SA-RO ~ SA-RA2).

    Each word keeps at most `max_partners` partners (longest shared runs first) to prevent noisy hubs.
    Return both types with the canonical transition. Corpus callers supply source IDs.
    Without sources, this is a type-only operation for synthetic examples.
    """
    types = sorted(set(words))
    if sources is not None and any(not sources.get(w) for w in types):
        raise ValueError("Every type needs at least one source")
    if len(types) < 2:
        return []

    by_bigram: dict[tuple, list[int]] = collections.defaultdict(list)
    by_stem_cons: dict[tuple, list[int]] = collections.defaultdict(list)

    for idx, w in enumerate(types):
        if len(w) >= min_run:
            for bg in dict.fromkeys(itertools.pairwise(w)):  # in word order: a set's order varies with the hash seed
                by_bigram[bg].append(idx)
        if len(w) >= 2 and isinstance(w[-1], tuple) and w[-1][0]:
            by_stem_cons[(w[:-1], w[-1][0])].append(idx)

    # One hit per unordered pair, keeping its longest run
    hits: dict[tuple[int, int], tuple[int, Transition]] = {}

    def _register(i: int, j: int, run_len: int, e1: Edge, e2: Edge) -> None:
        if sources is not None:
            left, right = sources[types[i]], sources[types[j]]
            if len(left) == 1 and left == right:
                return
        if e1 == e2:
            return
        pair = (e1, e2) if e1 < e2 else (e2, e1)
        pol = _polarity(pair[0], pair[1])
        if not any(pol):
            return
        tr: Transition = (pol, pair[0], pair[1])
        prev = hits.get((i, j))
        if prev is None or run_len > prev[0]:
            hits[i, j] = (run_len, tr)

    # 1. Bigram-indexed alignments (run >= min_run)
    seen_pairs: set[tuple[int, int]] = set()
    for idxs in by_bigram.values():
        for p in range(len(idxs)):
            i = idxs[p]
            wi = types[i]
            for q in range(p + 1, len(idxs)):
                j = idxs[q]
                key = (i, j) if i < j else (j, i)
                if key in seen_pairs:
                    continue
                seen_pairs.add(key)
                wj = types[j]
                al = a.align(wi, wj, m=min_run)
                if al is None:
                    continue
                if _valid_affix(al.f, max_side, max_total) and _valid_affix(al.g, max_side, max_total):
                    _register(i, j, al.run_len, _edge(al.f), _edge(al.g))

    # 2. Stem-final consonant-series vowel alternations (catches 2-sign Kober trios like SA-RU ~ SA-RO ~ SA-RA)
    for idxs in by_stem_cons.values():
        if len(idxs) < 2:
            continue
        for p in range(len(idxs)):
            i = idxs[p]
            wi = types[i]
            for q in range(p + 1, len(idxs)):
                j = idxs[q]
                wj = types[j]
                if wi[-1][1] == wj[-1][1]:
                    continue
                e1: Edge = ((), wi[-1][1], ())
                e2: Edge = ((), wj[-1][1], ())
                _register(i, j, len(wi) - 1, e1, e2)

    # Select once on the unpermuted graph. Break ties in sorted type order.
    degrees = collections.Counter()
    pairs = []
    for i, j in sorted(hits, key=lambda ij: (-hits[ij][0], ij)):
        if degrees[i] < max_partners and degrees[j] < max_partners:
            pairs.append((types[i], types[j], hits[i, j][1]))
            degrees[i] += 1
            degrees[j] += 1
    return pairs


def extract_transitions(
    words: list[Word], min_run: int = 2, max_side: int = 2, max_total: int = 3,
    max_partners: int = 12, *, sources: dict[Word, set] | None = None,
) -> list[Transition]:
    return [tr for _, _, tr in extract_pairs(words, min_run, max_side, max_total, max_partners, sources=sources)]


def extract_clusters(words: list[Word], min_run: int = 2, *, sources=None, max_partners=12) -> list[list[Word]]:
    """Connected components of exactly the graph used to score the transitions."""
    adj = collections.defaultdict(set)
    for x, y, _ in extract_pairs(words, min_run, max_partners=max_partners, sources=sources):
        adj[x].add(y)
        adj[y].add(x)

    visited: set[Word] = set()
    clusters: list[list[Word]] = []
    for i in sorted(adj):
        if i in visited:
            continue
        comp, stack = [], [i]
        visited.add(i)
        while stack:
            u = stack.pop()
            comp.append(u)
            for v in adj[u]:
                if v not in visited:
                    visited.add(v)
                    stack.append(v)
        clusters.append(sorted(comp))
    clusters.sort(key=lambda c: (-len(c), c[0]))
    return clusters


def _suffix_class(suffix):
    if not suffix:
        return None
    c, v = suffix[0]
    return c or ("", v)


def _state(edge):
    # Only signs adjacent to the shared run can extend it. A boundary vowel
    # already accounts for the following sign, so the suffix then cannot clash.
    p, v, s = edge
    return (bool(p), v is not None, bool(s)), p[-1] if p else None, v or _suffix_class(s)


class KoberModel:
    """Hierarchical Witten-Bell model over extracted morphological transitions (polarity, edge1, edge2).

    P(pol, e1, e2) = P(pol) * P(e1, e2 | pol)
    The edge product is conditioned on polarity and compatible, distinct unordered edges.
    """

    def __init__(self, transitions: list[Transition], alphabet: list):
        self.alphabet = frozenset(alphabet)
        if not self.alphabet:
            raise ValueError("Empty sign inventory")
        self.v_signs = len(self.alphabet)
        self.v_vowels = 5
        self.pol_counts: collections.Counter = collections.Counter()
        self.pair_by_pol: dict[Polarity, collections.Counter] = collections.defaultdict(collections.Counter)
        self.pair_totals: dict[Polarity, int] = collections.defaultdict(int)
        self.edge_counts: collections.Counter = collections.Counter()
        self.sign_counts: collections.Counter = collections.Counter()
        self.pre_len_counts: collections.Counter = collections.Counter()
        self.suf_len_counts: collections.Counter = collections.Counter()
        self.bv_counts: collections.Counter = collections.Counter()

        for pol, e1, e2 in transitions:
            if not self._valid(pol, e1, e2):
                raise ValueError(f"Unsupported transition: {(pol, e1, e2)}")
            self.pol_counts[pol] += 1
            self.pair_by_pol[pol][(e1, e2)] += 1
            self.pair_totals[pol] += 1
            for e in (e1, e2):
                self.edge_counts[e] += 1
                self.pre_len_counts[len(e[0])] += 1
                self.suf_len_counts[len(e[2])] += 1
                self.bv_counts[e[1]] += 1
                for sk in e[0]:
                    self.sign_counts[sk] += 1
                for sk in e[2]:
                    self.sign_counts[sk] += 1

        self.total_tr = sum(self.pol_counts.values())
        self.total_edges = sum(self.edge_counts.values())
        self.total_signs = sum(self.sign_counts.values())

        self.normalizers = self._normalizers()

    def _valid(self, pol, x, y):
        if not any(pol) or pol != _polarity(x, y) or (x[1] is None) != (y[1] is None):
            return False
        for pre, v, suf in (x, y):
            if len(pre) > 2 or len(suf) > 2 or len(pre) + len(suf) > 3:
                return False
            if v not in (None, "a", "e", "i", "o", "u") or any(k not in self.alphabet for k in pre + suf):
                return False
        if x >= y:
            return False
        _, a1, b1 = _state(x)
        _, a2, b2 = _state(y)
        return (a1 is None or a1 != a2) and (b1 is None or b1 != b2)

    def _normalizers(self):
        """Sum edge products by polarity without enumerating every affix pair.

        For each shape retain only the two possible conflicts. Internal signs
        integrate to one. Subtract mass sharing either end, add back the joint
        conflict, and halve the ordered sum. The all-empty pair is excluded.
        """
        mass = collections.Counter()
        t = len(self.edge_counts) or 1
        for e, count in self.edge_counts.items():
            mass[_state(e)] += count / (self.total_edges + t)
        prefixes = {k: self._p_sign(k) for k in sorted(self.alphabet)}
        suffixes = collections.Counter()
        for sign, weight in prefixes.items():
            suffixes[_suffix_class((sign,))] += weight
        for lp, ls in itertools.product(range(3), repeat=2):
            if lp + ls > 3:
                continue
            for v in (None, *"aeiou"):
                flags = (bool(lp), v is not None, bool(ls))
                base = t / (self.total_edges + t) * self._shape(lp, v, ls)
                for p, wp in (prefixes if lp else {None: 1}).items():
                    for end, we in (suffixes if ls and v is None else {v: 1}).items():
                        mass[flags, p, end] += base * wp * we

        totals, left, right = (collections.Counter() for _ in range(3))
        for (f, p, end), w in mass.items():
            totals[f] += w
            left[f, p] += w
            right[f, end] += w
        z = collections.Counter()
        for (f, p, end), w in mass.items():
            for g, total in totals.items():
                if f[1] != g[1]:
                    continue
                pol = (f[0] or g[0], f[1], f[2] or g[2])
                if not any(pol):
                    continue
                if p is not None:
                    total -= left[g, p]
                if end is not None:
                    total -= right[g, end]
                if p is not None and end is not None:
                    total += mass[g, p, end]
                z[pol] += 0.5 * w * total
        return z

    def _p_sign(self, sk) -> float:
        p0 = 1.0 / self.v_signs
        if not self.total_signs:
            return p0
        t = len(self.sign_counts)
        return (self.sign_counts.get(sk, 0) + t * p0) / (self.total_signs + t)

    def _shape(self, lp, bv, ls):
        # Independent smoothed lengths conditioned on lp + ls <= 3.
        denom = (self.total_edges + 3) ** 2 - (self.pre_len_counts[2] + 1) * (self.suf_len_counts[2] + 1)
        lengths = (self.pre_len_counts[lp] + 1) * (self.suf_len_counts[ls] + 1) / denom
        return lengths * (self.bv_counts[bv] + 1) / (self.total_edges + self.v_vowels + 1)

    def _p_edge_backoff(self, edge: Edge) -> float:
        pre, bv, suf = edge
        p = self._shape(len(pre), bv, len(suf))
        for sk in pre:
            p *= self._p_sign(sk)
        for sk in suf:
            p *= self._p_sign(sk)
        return p

    def _p_edge(self, edge: Edge) -> float:
        p_bo = self._p_edge_backoff(edge)
        if not self.total_edges:
            return p_bo
        t = len(self.edge_counts)
        return (self.edge_counts.get(edge, 0) + t * p_bo) / (self.total_edges + t)

    def prob(self, tr: Transition) -> float:
        pol, e1, e2 = tr
        if not self._valid(pol, e1, e2):
            return 0.0
        # Polarity probability
        p0_pol = 1.0 / len(POLARITIES)
        if self.total_tr:
            t_pol = len(self.pol_counts)
            p_pol = (self.pol_counts.get(pol, 0) + t_pol * p0_pol) / (self.total_tr + t_pol)
        else:
            p_pol = p0_pol

        # Pair probability given polarity, backing off to independent edges
        p_indep = self._p_edge(e1) * self._p_edge(e2) / self.normalizers[pol]
        seen = self.pair_by_pol.get(pol)
        if seen:
            t_pair = len(seen)
            n_pair = self.pair_totals[pol]
            p_pair = (seen.get((e1, e2), 0) + t_pair * p_indep) / (n_pair + t_pair)
        else:
            p_pair = p_indep
        return p_pol * p_pair

    def log2(self, tr: Transition) -> float:
        return math.log2(self.prob(tr))


def bits_per_transition(models: list[KoberModel], transitions: list[Transition]) -> float:
    """Mean bits per transition across `models`. Returns 0.0 if `transitions` is empty."""
    if not transitions:
        return 0.0
    n = len(transitions)
    return sum(-sum(m.log2(tr) for tr in transitions) / n for m in models) / len(models)


def draw_transitions(member_transitions: dict[str, list[Transition]], total: int, seed: int) -> list[Transition]:
    """Sample `total` transitions in equal shares across arm members (mirroring lid.draw)."""
    out: list[Transition] = []
    left, waiting = total, len(member_transitions)
    for name in sorted(member_transitions, key=lambda n: (len(member_transitions[n]), n)):
        pool = member_transitions[name]
        take = min(len(pool), left // waiting)
        if take > 0:
            out.extend(random.Random(f"{seed}:kober:{name}").sample(pool, take))
        left -= take
        waiting -= 1
    return out


def grid_groups(alphabet):
    """Consonant rows can exchange places exactly when their vowel inventories agree."""
    vowels = collections.defaultdict(set)
    for c, v in alphabet:
        if c:
            vowels[c].add(v)
    groups = collections.defaultdict(list)
    for c in sorted(vowels):
        groups[frozenset(vowels[c])].append(c)
    return sorted(tuple(g) for g in groups.values())


def _relabel(tr, mapping):
    def word(w):
        return tuple((mapping[c] if c else c, v) for c, v in w)

    x, y = sorted((word(p), v, word(s)) for p, v, s in tr[1:])
    return tr[0], x, y


def exact_grid(transitions, models, target, alphabet):
    """Exact right tail on a fixed graph. Refit neither the graph nor the models.

    Cache each partial assignment of rows actually read by an edge pair.
    The identity is first. Re-select the best convention and rival for every grid.
    """
    if not transitions or target not in {arm for arm, _ in models}:
        raise ValueError("Need observed pairs and a target arm")
    groups = grid_groups(alphabet)
    rows = sum(groups, ())
    grids = [sum(gs, ()) for gs in itertools.product(*(itertools.permutations(g) for g in groups))]
    buckets = collections.defaultdict(collections.Counter)
    for tr in transitions:
        used = {c for p, _, s in tr[1:] for c, _ in p + s if c}
        buckets[tuple(i for i, c in enumerate(rows) if c in used)][tr] += 1

    totals = [[0.0] * len(grids) for _ in models]
    for indices, counts in buckets.items():
        keys = tuple(rows[i] for i in indices)
        lookup = {}
        # Every restricted assignment extends to a full legal permutation.
        choices = [itertools.permutations(g, len(set(keys).intersection(g))) for g in groups]
        for parts in itertools.product(*choices):
            values = sum(parts, ())
            mapping = dict(zip(keys, values, strict=True))
            relabeled = [(_relabel(tr, mapping), n) for tr, n in counts.items()]
            lookup[values] = [sum(n * bits_per_transition(ms, [t]) for t, n in relabeled)
                              for ms in models.values()]
        for j, grid in enumerate(grids):
            costs = lookup[tuple(grid[i] for i in indices)]
            for series, cost in zip(totals, costs):
                series[j] += cost

    margins = []
    for j in range(len(grids)):
        scores = {}
        for (arm, _), series in zip(models, totals):
            scores[arm] = min(scores.get(arm, math.inf), series[j] / len(transitions))
        if j == 0:
            observed = scores
        margins.append(min(s for a, s in scores.items() if a != target) - scores[target])
    mean = math.fsum(margins) / len(grids)
    sd = math.sqrt(math.fsum((m - mean) ** 2 for m in margins) / len(grids))
    ge = sum(m >= margins[0] - 1e-12 for m in margins)
    return {
        "bits": {a: round(s, 4) for a, s in observed.items()},
        "winner": min(observed, key=observed.get),
        "margin": round(margins[0], 4),
        "perm_mean": round(mean, 4),
        "z_perm": round((margins[0] - mean) / sd, 3) if sd > 1e-12 else 0.0,
        "p_perm": round(ge / len(grids), 8),
        "method": "exact legal row permutations including identity on fixed pairs",
        "groups": ["".join(g) for g in groups],
        "ge": ge,
        "grids": len(grids),
    }
