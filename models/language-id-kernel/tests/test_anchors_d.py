"""Unit tests for Kernel D (anchors_d.py): distance metric, permutation invariance, and Linear B calibration."""
from __future__ import annotations

import functools
import itertools
import math

import anchors_d as ad
import c_align as a
import c_render as r
import pytest
import stress_test_cd as sc


def test_cv_distance_properties():
    w1 = (("K", "u"), ("R", "o"))
    w2 = (("K", "u"), ("R", "u"))
    w3 = (("P", "a"), ("T", "i"))
    assert ad.cv_distance(w1, w1) == 0.0
    assert 0.0 < ad.cv_distance(w1, w2) < ad.cv_distance(w1, w3)


def test_each_entry_is_a_probability_over_the_words_of_one_length():
    """Summed over every word of n signs, an entry's likelihood is 1, by brute force and not by the sign classes."""
    signs = sorted({k for k in a.load_signs().values() if isinstance(k, tuple)})
    assert len(signs) == 59
    ku_ro, ku_ru, a_ka_nu = (("K", "u"), ("R", "o")), (("K", "u"), ("R", "u")), (("", "a"), ("K", "a"), ("N", "u"))
    for forms in ([ku_ro], [ku_ro, ku_ru], [a_ka_nu], [(("K", "a"),)]):
        for n in (1, 2):
            total = sum(
                math.exp(-6.0 * min(ad.cv_distance(x, f) for f in forms)) for x in itertools.product(signs, repeat=n)
            )
            assert math.isclose(ad.log_total(tuple(forms), n, 6.0), math.log(total), abs_tol=1e-9)


def test_score_is_the_normalized_likelihood():
    ku_ro, sal = (("K", "u"), ("R", "o")), (("S", "a"), ("R", "a"))
    spelled = {"TOTAL": {"semitic": [("kull", [ku_ro]), ("other", [sal])]}}
    terms = [math.exp(-6.0 * ad.cv_distance(ku_ro, f) - ad.log_total((f,), 2, 6.0)) for f in (ku_ro, sal)]
    assert math.isclose(ad.score_anchors([(ku_ro, "TOTAL")], spelled, "semitic")[0], math.log(sum(terms) / 2))


def test_linear_b_calibration_identifies_greek():
    tables = r.load_tables()
    sign_table = a.load_signs()
    signs = {k for k in sign_table.values() if isinstance(k, tuple)}
    res = ad.run_battery(ad.LINEAR_B_ANCHORS, tables, sign_table, signs, n_perm=500, seed=42)
    assert res["winner"] == "greek"
    assert res["languages"]["greek"]["p_perm"] <= 0.01
    runner_up_ll = max(res["languages"][l]["ll"] for l in ("semitic", "anatolian", "hurrian"))
    runner_up_z = max(res["languages"][l]["z_perm"] for l in ("semitic", "anatolian", "hurrian"))
    assert res["languages"]["greek"]["ll"] - runner_up_ll >= 5.0
    assert res["languages"]["greek"]["z_perm"] - runner_up_z >= 2.0
    assert res["languages"]["semitic"]["p_perm"] > 0.05
    assert res["languages"]["hurrian"]["p_perm"] > 0.05


@pytest.mark.parametrize(("anchors", "focal"), [(ad.LINEAR_A_ANCHORS_STRICT, 0), (ad.LINEAR_B_ANCHORS, 1)])
def test_exact_grid_matches_brute_force_on_seven_series(anchors, focal):
    """The pruned search and a full enumeration give the same share, at the observed lead and at looser cuts."""
    tables, sign_table = r.load_tables(), a.load_signs()
    spelled = ad.spell_synsets(tables, {k for k in sign_table.values() if isinstance(k, tuple)})
    pool = ("K", "M", "N", "P", "R", "S", "T")
    words = [(a.keys(w, sign_table), c) for w, c in anchors]
    words = [(w, c) for w, c in words if all(k in ("", *pool) for k, _ in w)]
    assert len(words) >= 4

    @functools.cache
    def score(w, c):
        return tuple(ad.score_anchors([(w, c)], spelled, lang)[0] for lang in sc.LANGUAGES)

    observed = sc.totals(score(*x) for x in words)
    rival = max((j for j in range(4) if j != focal), key=observed.__getitem__)
    rows = []
    for values in itertools.permutations(pool):
        mapping = dict(zip(pool, values))
        rows.append(sc.totals(score(ad.permute_word(w, mapping), c) for w, c in words))
    for share in (1.0, 0.5, 0.2):
        cut = tuple(x * share for x in sc.margins(observed, focal, rival))
        hits, trials = sc.exact_grid(words, score, pool, focal, rival, cut)
        brute = [sum(sc.margins(row, focal, rival)[i] >= cut[i] - 1e-12 for row in rows) for i in range(3)]
        assert min(hits) >= 1
        assert [h * len(rows) for h in hits] == [b * trials for b in brute]
