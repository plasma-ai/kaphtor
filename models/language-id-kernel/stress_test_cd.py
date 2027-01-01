"""Stress-test battery for Kernels D (Pre-Linguistic Anchors) and C (Liturgical Cohesion).

Requires SIGNATURE.txt (signed 2026-11-22).
Runs:
  1. Kernel D Leave-One-Anchor-Out (10,000 grid permutations each) + Trade-Loanword Drop ablation.
  2. Kernel C on IO Za 2 alone, Full 33-inscription Libation Formula Family (undamaged distinct types),
     and Formula Family excluding IO Za 2's 7 words (2,000 grid permutations each).

With --margins, print the retrospective Test D rival comparisons as JSON and leave the runs untouched.
Otherwise writes full JSON output to runs/stress-test-cd-2027-01-01.json. The signed run's output, from before kados and aganni
joined Test D's vessel words, is runs/stress-test-cd-2026-11-22.json.

Attribution: di Mino
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import math
import random
import sys
import time
from collections import Counter
from functools import cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
PC = HERE
sys.path.insert(0, str(HERE / "render"))

import anchors_d as ad  # noqa: E402
import c_align as a     # noqa: E402
import c_render as r    # noqa: E402
import liturgy_c as lc  # noqa: E402

SIGNATURE = HERE / "SIGNATURE.txt"


LANGUAGES = ("semitic", "greek", "anatolian", "hurrian")
SEED = 20261122
DRAWS = 10_000
EPS = 1e-12


def d_subsets():
    full = ad.LINEAR_A_ANCHORS_STRICT
    trade = {"A-KA-NU", "KU-NI-SU", "KA-DI"}
    return [
        ("FULL_8", full),
        *((f"DROP_{w}", full[:i] + full[i + 1:]) for i, (w, _) in enumerate(full)),
        ("DROP_3_TRADE_LOANS", [x for x in full if x[0] not in trade]),
        ("ARITHMETIC_ONLY_2", [x for x in full if x[1] in ("TOTAL", "DEFICIT")]),
    ]


def totals(rows):
    return tuple(map(math.fsum, zip(*rows, strict=True)))


def margins(scores, focal, rival):
    """Named pair, focal against the best remaining arm, and any winner against second."""
    first, second = sorted(scores, reverse=True)[:2]
    return (scores[focal] - scores[rival],
            scores[focal] - max(scores[:focal] + scores[focal + 1:]), first - second)


def tails(rows, focal, rival, cut):
    hits = [0, 0, 0]
    n = 0
    for scores in rows:
        n += 1
        for i, x in enumerate(margins(scores, focal, rival)):
            hits[i] += x >= cut[i] - EPS
    if not n:
        raise ValueError("Empty permutation space")
    return hits, n


def exact_grid(words, score, pool, focal, rival, cut):
    """Count injective assignments on used series. Every assignment has the same multiplicity.

    For a focal win, the lead cannot exceed the gap to the named rival. For any
    other win it cannot exceed the gap to the focal arm. Bound these gaps by
    summing wordwise maxima over all local completions of a partial assignment.
    Even incompatible completions give an upper bound. Only prune if every
    bound is strictly below the threshold. Leaves use the original statistic.
    """
    frequency = Counter(k for w, _ in words for k, _ in w if k in pool)
    order = sorted(frequency, key=lambda k: (-frequency[k], k))
    bounds = []
    for w, c in words:
        cols = [i for i, k in enumerate(order) if any(s == k for s, _ in w)]
        upper = {}
        for values in itertools.permutations(pool, len(cols)):
            mp = dict(zip((order[i] for i in cols), values))
            v = score(ad.permute_word(w, mp), c)
            gaps = [s - v[focal] for s in v]
            gaps[focal] = v[focal] - v[rival]
            for size in range(len(cols) + 1):
                key = values[:size]
                upper[key] = tuple(map(max, upper[key], gaps)) if key in upper else tuple(gaps)
        bounds.append((cols, upper))

    def visit(prefix):
        if len(prefix) == len(order):
            mp = dict(zip(order, prefix))
            yield totals(score(ad.permute_word(w, mp), c) for w, c in words)
            return
        limits = totals(u[tuple(prefix[i] for i in cols if i < len(prefix))] for cols, u in bounds)
        if max(limits) < min(cut) - 10 * EPS:
            return
        for k in pool:
            if k not in prefix:
                yield from visit(prefix + (k,))

    hits, _ = tails(visit(()), focal, rival, cut)
    return hits, math.perm(len(pool), len(order))


def sign_flips(deltas):
    """One-sided paired sensitivity under symmetric, independently swappable differences."""
    observed = math.fsum(deltas)
    hits = sum(math.fsum(x * s for x, s in zip(deltas, signs)) >= observed - EPS
               for signs in itertools.product((-1, 1), repeat=len(deltas)))
    return hits, 2 ** len(deltas)


def margin_report():
    """Retrospective checks within D. Keep the signed scores and calibration gate intact."""
    import kaphtor_kernel as kk

    if not SIGNATURE.is_file():
        raise ValueError("Missing signature")
    tables, st = r.load_tables(), a.load_signs()
    signs = {k for k in st.values() if isinstance(k, tuple)}
    cal = ad.run_battery(ad.LINEAR_B_ANCHORS, tables, st, signs, n_perm=DRAWS, seed=SEED)
    if not kk.linear_b_gate_passes(cal):
        raise ValueError("Linear B gate failed")
    spelled = ad.spell_synsets(tables, signs)

    @cache
    def score(w, c):
        return tuple(ad.score_anchors([(w, c)], spelled, lang)[0] for lang in LANGUAGES)

    def sample(pool):
        rng = random.Random(SEED)
        for _ in range(DRAWS):
            v = list(pool)
            rng.shuffle(v)
            yield v

    def grids(words, pool, exact):
        draws = itertools.permutations(pool) if exact else sample(pool)
        for values in draws:
            mp = dict(zip(pool, values))
            yield totals(score(ad.permute_word(w, mp), c) for w, c in words)

    def analyze(name, anchors, focal):
        words = [(a.keys(w, st), c) for w, c in anchors]
        if any(not w or any(k not in signs for k in w) for w, _ in words):
            raise ValueError("Unresolved sign in strict anchors")
        rows = [score(*x) for x in words]
        obs = totals(rows)
        rival = max((j for j in range(len(obs)) if j != focal), key=obs.__getitem__)
        cut = margins(obs, focal, rival)
        out = {"focal": LANGUAGES[focal], "best_rival": LANGUAGES[rival],
               "log_likelihood": dict(zip(LANGUAGES, obs)), "margin": cut[1],
               "anchors": [w for w, _ in anchors], "concepts": [c for _, c in anchors], "nulls": {}}

        def save(kind, counts, sampled=False):
            ks, n = counts
            if not 0 < n or (sampled and n != DRAWS) or any(not 0 <= k <= n for k in ks):
                raise ValueError("Invalid permutation count")
            counts = dict(zip(("pair", "best_rival", "any_winner"), ks, strict=True))
            offset = int(sampled)
            out["nulls"][kind] = {
                "performed": True, "trials": n, "seed": SEED if sampled else None,
                "exceedances": counts, "p": {k: (v + offset) / (n + offset) for k, v in counts.items()},
            }

        args = focal, rival, cut
        save("full12_sample", tails(grids(words, ad.CONSONANT_SERIES, False), *args), True)
        save("common8_exact", tails(grids(words, lc.COMMON8_SERIES, True), *args))
        if name in ("FULL_8", "LINEAR_B"):
            save("full12_exact", exact_grid(words, score, ad.CONSONANT_SERIES, *args))
        # Preserve repeated labels and count each distinct allocation once, including the identity.
        forms, labels = zip(*words)
        layout = sorted((len(w), c) for w, c in words)
        allocations = sorted(set(itertools.permutations(labels)))
        for matched in (False, True):
            values = (totals(score(w, c) for w, c in zip(forms, lab)) for lab in allocations
                      if not matched or sorted((len(w), c) for w, c in zip(forms, lab)) == layout)
            save("concept_by_length_exact" if matched else "concept_exact", tails(values, *args))

        paired = {}
        for j, lang in enumerate(LANGUAGES):
            if j == focal:
                continue
            diff = [v[focal] - v[j] for v in rows]
            blocks = [math.fsum(x for x, label in zip(diff, labels) if label == c) for c in sorted(set(labels))]
            paired[lang] = {"word_deltas": diff}
            for unit, xs in (("word", diff), ("concept", blocks)):
                k, n = sign_flips(xs)
                paired[lang][unit] = {"exceedances": k, "trials": n}
        out["paired_sign_flips_exact"] = paired
        return out

    control = analyze("LINEAR_B", ad.LINEAR_B_ANCHORS, 1)
    subsets = d_subsets()
    family = [name for name, _ in subsets]
    if len(family) != 11 or len(set(family)) != len(family):
        raise ValueError("Expected distinct D subsets")
    results = {name: analyze(name, anchors, 0) for name, anchors in subsets}
    for row in results.values():
        trial = row["nulls"]["full12_sample"]
        k = trial["exceedances"]["any_winner"]
        trial["below_bonferroni_05_any_winner"] = 20 * len(family) * (k + 1) < trial["trials"] + 1

    files = ("anchors_d.py", "stress_test_cd.py", "kaphtor_kernel.py", "liturgy_c.py", "SIGNATURE.txt",
             "render/c_align.py", "render/c_render.py", "render/series.json",
             "render/series-a5-proposed.json", "render/signs-a5-proposed.json")
    return {"mode": "retrospective", "promotion_allowed": False, "beta": 6.0,
            "formula_stripped": False, "carrier_stripped": False, "full_syllabary_pool": False,
            "grid_series": {"common8": lc.COMMON8_SERIES, "full12": ad.CONSONANT_SERIES},
            "input_sha256": {p: hashlib.sha256((HERE / p).read_bytes()).hexdigest() for p in files},
            "sample_family": {"statistic": "any_winner", "members": family, "m": len(family),
                              "registered": False, "draws": DRAWS, "seed": SEED},
            "linear_b": control, "linear_a": results}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--margins", action="store_true", help="Report paired Test D margins only, as JSON")
    args = parser.parse_args()
    if not SIGNATURE.is_file():
        print("REFUSED: SIGNATURE.txt missing.", file=sys.stderr)
        return 2

    if args.margins:
        print(json.dumps(margin_report(), ensure_ascii=False, indent=2, allow_nan=False))
        return 0

    t0 = time.time()
    tables = r.load_tables()
    sign_table = a.load_signs()
    signs = {k for k in sign_table.values() if isinstance(k, tuple)}

    # ---- 1. Kernel D Stress Tests (10,000 grid perms each) ----
    d_runs = {}
    subsets = d_subsets()

    print("=== Kernel D Stress Tests (B=10,000 consonant-grid permutations) ===", flush=True)
    for label, anc in subsets:
        res = ad.run_battery(anc, tables, sign_table, signs, n_perm=10000, seed=20261122)
        sem = res["languages"]["semitic"]
        runner_lang = max(("greek", "anatolian", "hurrian"), key=lambda l: res["languages"][l]["ll"])
        dll = sem["ll"] - res["languages"][runner_lang]["ll"]
        d_runs[label] = {
            "n_anchors": len(anc),
            "winner": res["winner"],
            "sem_ll": sem["ll"],
            "runner_up": runner_lang,
            "dLL": round(dll, 3),
            "sem_z": sem["z_perm"],
            "sem_p": sem["p_perm"],
        }
        print(
            f"  {label:20s} (n={len(anc)}) | winner={res['winner']:9s} | dLL={dll:+6.2f} (vs {runner_lang:9s}) "
            f"| Z_perm={sem['z_perm']:+6.2f} | p_perm={sem['p_perm']:.5f}",
            flush=True,
        )

    # ---- 2. Kernel C Stress Tests (2,000 grid perms each) ----
    all_fam = lc.FORMULA_FAMILY_39
    non_ioza2_fam = lc.FORMULA_FAMILY_EXCL_32
    lms_c, bg_c, def_bg_c = lc.build_inflected_models(k_types=3000, conv="plene")
    c_targets = [
        ("IO_ZA_2_7", lc.IO_ZA_2_STRICT),
        ("CORE_RECURRING_4", lc.CORE_RECURRING_4),
        ("FORMULA_FAMILY_ALL", all_fam),
        ("FORMULA_FAMILY_EXCL_IOZA2", non_ioza2_fam),
    ]
    c_runs = {}
    print(f"\n=== Kernel C Stress Tests (K={lms_c['semitic'].n_types} size-locked, B=2,000 grid perms) ===", flush=True)
    for label, forms in c_targets:
        res_s = lc.eval_slice(
            label, forms, lms_c, bg_c, def_bg_c, sign_table, n_perm=2000, perm_mode="full12", seed=20261218
        )
        c_runs[label] = res_s
        print(
            f"  {label:26s} (n={res_s['n_types']:2d}) | winner={res_s['winner']:9s} "
            f"| SemM={res_s['sem_margin_bits']:+6.2f}b Z={res_s['z_sem_margin']:+5.2f} "
            f"| pSemM={res_s['p_sem_margin']:.5f} pMaxM={res_s['p_max_margin']:.5f} pL1WO={res_s['p_l1wo_margin']:.5f}",
            flush=True,
        )

    out_path = HERE / "runs" / "stress-test-cd-2027-01-01.json"
    record = {
        "seconds": round(time.time() - t0, 1),
        "kernel_d_stress": d_runs,
        "kernel_c_stress": c_runs,
        "formula_family_types": all_fam,
    }
    out_path.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nWrote {out_path} in {record['seconds']}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
