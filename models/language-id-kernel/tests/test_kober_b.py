"""Unit tests for Kernel B (kober_b.py). Pure synthetic words; touches no corpus or Linear A data."""
from __future__ import annotations

import itertools
import math
import os
import subprocess
import sys

import kober_b as kb


def _w(*sylls: str) -> tuple:
    out = []
    for s in sylls:
        if len(s) == 1:
            out.append(("", s.lower()))
        else:
            out.append((s[:-1].upper(), s[-1].lower()))
    return tuple(out)


def test_extracts_kober_trio_suffix_and_stem_vowel():
    words = [
        _w("SA", "RU"),
        _w("SA", "RO"),
        _w("SA", "RA"),
        _w("JA", "SA", "RA"),
        _w("JA", "SA", "RA", "ME"),
        _w("JA", "SA", "RA", "MA", "NA"),
    ]
    trs = kb.extract_transitions(words)
    assert len(trs) >= 4
    # SA-RU ~ SA-RO ~ SA-RA should yield stem-final boundary vowel alternations
    pols = {tr[0] for tr in trs}
    assert (False, True, False) in pols
    # JA-SA-RA ~ JA-SA-RA-ME should yield suffix-only alternation
    assert (False, False, True) in pols


def test_transition_order_does_not_depend_on_the_hash_seed():
    """Test B samples the transitions by position, so their order must be the same in every process."""
    script = (
        "import itertools, kober_b as kb\n"
        "signs = [(c, v) for c in 'KMNRST' for v in 'ai']\n"
        "words = [w for w in itertools.product(signs, repeat=3)][::7]\n"
        "print(kb.extract_transitions(words))\n"
    )
    outputs = {
        subprocess.run(
            [sys.executable, "-c", script],
            env={**os.environ, "PYTHONPATH": os.pathsep.join(sys.path), "PYTHONHASHSEED": seed},
            capture_output=True,
            text=True,
            check=True,
        ).stdout
        for seed in ("1", "2", "3")
    }
    assert len(outputs) == 1


def test_extracts_prefix_and_circumfix():
    words = [
        _w("TA", "KA", "NA"),
        _w("JA", "KA", "NA"),
        _w("A", "KA", "NA", "TI"),
    ]
    trs = kb.extract_transitions(words)
    pols = {tr[0] for tr in trs}
    assert (True, False, False) in pols
    assert (True, False, True) in pols


def test_clusters_find_trios():
    words = [
        _w("SA", "RU"),
        _w("SA", "RO"),
        _w("SA", "RA"),
        _w("PI", "TO"),
    ]
    clusters = kb.extract_clusters(words)
    assert len(clusters) == 1
    assert len(clusters[0]) == 3


def test_model_prefers_own_polarity_and_edges():
    alphabet = [(c, v) for c in ("", "K", "N", "T", "J", "M", "S", "R") for v in "aeiou"]
    prefix_lang = [
        _w("JA", "KA", "NA"), _w("TA", "KA", "NA"),
        _w("JA", "SA", "RA"), _w("TA", "SA", "RA"),
        _w("JA", "MA", "NA"), _w("TA", "MA", "NA"),
    ]
    suffix_lang = [
        _w("KA", "NA"), _w("KA", "NA", "TI"),
        _w("SA", "RA"), _w("SA", "RA", "TI"),
        _w("MA", "NA"), _w("MA", "NA", "TI"),
    ]
    m_pre = kb.KoberModel(kb.extract_transitions(prefix_lang), alphabet)
    m_suf = kb.KoberModel(kb.extract_transitions(suffix_lang), alphabet)

    test_pre = kb.extract_transitions([_w("JA", "RA", "NA"), _w("TA", "RA", "NA")])
    test_suf = kb.extract_transitions([_w("RA", "NA"), _w("RA", "NA", "TI")])

    assert kb.bits_per_transition([m_pre], test_pre) < kb.bits_per_transition([m_suf], test_pre)
    assert kb.bits_per_transition([m_suf], test_suf) < kb.bits_per_transition([m_pre], test_suf)

def test_degree_cap_is_undirected():
    stem = _w("MA", "TA")
    words = [stem] + [stem + _w(c + "A") for c in "DKMNPRSTJZQW"] + [stem + _w("KI")]
    assert len(kb.extract_transitions(words, max_partners=1)) <= len(words) // 2
    pairs = kb.extract_pairs(words, max_partners=1)
    assert len({w for x, y, _ in pairs for w in (x, y)}) == 2 * len(pairs)
    assert pairs == kb.extract_pairs(list(reversed(words)), max_partners=1)


def test_distinct_witnesses_before_capping():
    x, y, z = _w("SA", "RA"), _w("SA", "RO"), _w("SA", "RU")
    docs = {x: {"a"}, y: {"a"}, z: {"a", "b"}}
    assert kb.extract_transitions([x, y], sources=docs) == []
    assert len(kb.extract_transitions([x, y, z], sources=docs)) == 2
    assert len(kb.extract_transitions([x, y, z], sources=docs, max_partners=1)) == 1
    assert kb.extract_clusters([x, y], sources=docs) == []
    assert kb.extract_clusters([x, y, z], sources=docs) == [[x, y, z]]


def test_probability_support_and_mass_by_exhaustion():
    # Enumerate independently of the fast normalizer, including internal affix signs.
    alphabet = _w("KA", "KI", "A")
    affixes = [w for n in range(3) for w in itertools.product(alphabet, repeat=n)]
    edges = [(p, v, s) for p in affixes for s in affixes if len(p) + len(s) <= 3
             for v in [None, *"aeiou"]]
    train = kb.extract_transitions([_w("KA", "KA"), _w("KA", "KA", "KI"),
                                    _w("KI", "KA", "KA"), _w("KA", "KI")])
    for sample in ([], train * 3):
        model = kb.KoberModel(sample, alphabet)
        mass = {pol: 0.0 for pol in kb.POLARITIES}
        for x, y in itertools.combinations_with_replacement(edges, 2):
            p, v, s = x
            q, u, t = y
            pol = kb._polarity(x, y)
            if (v is None) != (u is None) or (v and v == u) or x == y or (
                p and q and p[-1] == q[-1]) or (
                v is None and s and t and (s[0] == t[0] or s[0][0] and s[0][0] == t[0][0])
            ):
                assert model.prob((pol, x, y)) == 0
                continue
            a, b = sorted((x, y))
            assert model.prob((pol, b, a)) == 0
            assert model.prob(((False, False, False), a, b)) == 0
            mass[pol] += model.prob((pol, a, b))
        assert math.isclose(sum(mass.values()), 1, abs_tol=1e-11)
        for pol, value in mass.items():
            n = len(model.pol_counts) or 1
            expected = (model.pol_counts[pol] + n / 7) / (len(sample) + n)
            assert math.isclose(value, expected, abs_tol=1e-11)


def test_only_inventory_preserving_grids_and_exact_tail():
    signs = _w("KA", "TA", "JA", "JE", "A")
    assert kb.grid_groups(signs) == [("J",), ("K", "T")]
    left = kb.extract_transitions([_w("A", "A"), _w("A", "A", "KA")])
    right = kb.extract_transitions([_w("A", "A"), _w("A", "A", "TA")])
    m, n = (kb.KoberModel(ts, signs) for ts in (left, right))
    models = {("x", "a"): [m], ("y", "a"): [n]}
    result = kb.exact_grid(left, models, "x", signs)
    assert result["ge"] == 1 and result["grids"] == 2 and result["p_perm"] == 0.5
    models["x", "b"] = [n]
    models["z", "a"] = [m]
    ties = kb.exact_grid(left, models, "x", signs)
    assert ties["p_perm"] == 1 and ties["margin"] == 0


def test_full_inventory_grid_count_and_sparse_rows():
    alphabet = [(c, v) for c in ("", *"DKMNPRST") for v in "aeiou"]
    alphabet.extend((c, v) for c in "JZ" for v in "aeo")
    alphabet.extend((c, v) for c in "QW" for v in "aeio")
    groups = kb.grid_groups(alphabet)
    assert len(alphabet) == 59
    assert groups == [tuple("DKMNPRST"), tuple("JZ"), tuple("QW")]
    assert math.prod(math.factorial(len(g)) for g in groups) == 161280
    for group in groups:
        for x, y in itertools.combinations(group, 2):
            swap = {x: y, y: x}
            assert {(swap.get(c, c), v) for c, v in alphabet} == set(alphabet)
