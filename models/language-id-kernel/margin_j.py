"""Test J. Exact, paired dictionary margins on existing word lists.

Only imported by --direct-margin. Reuse J's forms, gloss rules and COMMON8 group.
The normalized likelihood is D's single-form likelihood, averaged over distinct CV
forms. The earlier J, K, L and M code paths keep their historical scores.
"""

import math
from collections import Counter
from functools import lru_cache

import auto_anchors_j as j
import numpy as np

SOURCES = ("ba_sem_admin", "akkadian")
RIVALS = ("greek", "anatolian", "hurrian", "sumerian")
ARMS = SOURCES + RIVALS
LOAN_FLAGS = ("A-KA-NU", "KU-NI-SU", "KA-DI")
BETA = 6.0
TOL = 1e-10


@lru_cache(maxsize=12000)
def log_totals(form, alphabet, max_length, beta):
    """Exact log partition functions for target lengths 1..max_length.

    Count strings sharing an edit-distance row. Each extension uses the same
    recurrence as anchors_d.cv_distance, in units of 1/20. A sign class is
    identified by its substitution costs against all positions in the form.
    No enumeration of 59**5 strings and no sampling of the denominator.
    """
    m = len(form)
    if not m or not alphabet or not 1 <= max_length <= 5 or m > 100:
        raise ValueError("Unexpected form or anchor length in Test J")
    classes = Counter(tuple(round(20 * j.ad.cv_distance((x,), (y,))) for y in form) for x in alphabet)
    cost = np.array(list(classes), dtype=np.int16).T
    multiplicities = np.array(list(classes.values()), dtype=np.int64)
    states = np.arange(m + 1, dtype=np.int16)[None, :] * 15
    counts = np.ones(1, dtype=np.int64)
    logs = []
    for n in range(1, max_length + 1):
        mass = np.multiply.outer(counts, multiplicities).ravel()
        rows = np.empty((m + 1, len(states), len(classes)), dtype=np.int16)
        rows[0] = n * 15
        for k in range(1, m + 1):
            gap = np.minimum(rows[k - 1], states[:, k, None]) + 15
            rows[k] = np.minimum(gap, states[:, k - 1, None] + cost[k - 1])
        # All counts are integers <= 59**5, exactly representable as doubles.
        hist = np.bincount(rows[-1].ravel(), mass)
        if hist.sum() != len(alphabet) ** n:
            raise ArithmeticError("Incomplete Test J normalizer")
        total = math.fsum(c * math.exp(-beta * d / (20 * max(m, n))) for d, c in enumerate(hist) if c)
        logs.append(math.log(total))
        if n < max_length:
            # Merge identical rows by comparing their bytes. Column zero is constant.
            flat = rows.reshape(m + 1, -1).T
            packed = np.ascontiguousarray(flat[:, 1:], dtype=np.uint8 if 15 * (m + n) < 256 else np.uint16)
            keys = packed.view(np.dtype((np.void, packed.strides[0]))).ravel()
            _, first, inverse = np.unique(keys, return_index=True, return_inverse=True)
            states = flat[first]
            counts = np.bincount(inverse.ravel(), mass).astype(np.int64)
    return tuple(logs)


def score(word, candidates, alphabet, max_length, beta):
    """Log P(word | length, concept, dictionary). Empty cells use a uniform sensitivity."""
    if not candidates:
        return -len(word) * math.log(len(alphabet))
    terms = (
        math.exp(-beta * j.ad.cv_distance(word, c) - log_totals(c, alphabet, max_length, beta)[len(word) - 1])
        for c in candidates
    )
    return math.log(math.fsum(terms) / len(candidates))


def assignments(labels):
    """Enumerate each distinct meaning assignment once, original first."""
    counts = Counter(labels)
    names = sorted(counts)
    ids = {name: i for i, name in enumerate(names)}
    original = tuple(ids[name] for name in labels)
    out = [original]

    def visit(prefix):
        if len(prefix) == len(labels):
            if prefix != original:
                out.append(prefix)
            return
        for name in names:
            if counts[name]:
                counts[name] -= 1
                visit(prefix + (ids[name],))
                counts[name] += 1

    visit(())
    size = math.factorial(len(labels)) // math.prod(math.factorial(c) for c in counts.values())
    if len(out) != size:
        raise ArithmeticError("Incomplete concept null")
    return np.asarray(out, dtype=np.int16)


def common_rows(pairs, synsets, arms):
    return [i for i, (_, c) in enumerate(pairs) if all(synsets[c][lang] for lang in arms)]


def contrast(scores, focus, other):
    """Maximize each side at the panel level, again on each reassignment."""
    return scores[:, focus].max(axis=1) - scores[:, other].max(axis=1)


def tail(margins):
    """Exact one-sided upper tail, identity and ties included."""
    if not len(margins) or not np.isfinite(margins).all():
        raise ValueError("Invalid Test J null")
    count = int(np.count_nonzero(margins >= margins[0] - TOL))
    return {"extreme": count, "total": len(margins), "p": count / len(margins)}


def matrices(pairs, synsets, sign_table):
    """Precompute each word under the shared grid and all permitted meanings."""
    alphabet = j.ad._alphabet()
    concepts = sorted({c for _, c in pairs})
    order = j.COMMON8_SERIES
    perms = j._all_common8_perms()
    grid = np.empty((len(pairs), len(perms), len(ARMS)))
    slots = np.empty((len(pairs), len(concepts), len(ARMS)))
    lengths = []
    for i, (raw, label) in enumerate(pairs):
        w = tuple(j.a.keys(raw, sign_table))
        if not w or not set(w).issubset(alphabet):
            raise ValueError(f"Unknown target sign in {raw}")
        lengths.append(len(w))

        def log_probs(word, c):
            return [score(word, synsets[c][lang], alphabet, 5, BETA) for lang in ARMS]

        for col, c in enumerate(concepts):
            slots[i, col] = log_probs(w, c)
        # Many global permutations act identically on a single word.
        active = sorted({order.index(s) for s, _ in w if s in order})
        seen = {}
        for b, perm in enumerate(perms):
            key = tuple(perm[ix] for ix in active)
            if key not in seen:
                mapping = {order[ix]: order[perm[ix]] for ix in active}
                changed = j.ad.permute_word(w, mapping)
                if not set(changed).issubset(alphabet):
                    raise ValueError("Grid produced a sign outside the normalization alphabet")
                seen[key] = log_probs(changed, label)
            grid[i, b] = seen[key]
        if not np.allclose(grid[i, 0], slots[i, concepts.index(label)], atol=TOL, rtol=0):
            raise ArithmeticError("Identity mismatch")
    return grid, slots, concepts, lengths


def length_mask(assign, lengths):
    """Preserve the number of each meaning at every observed word length."""
    keep = np.ones(len(assign), dtype=bool)
    for n in set(lengths):
        block = np.sort(assign[:, np.asarray(lengths) == n], axis=1)
        keep &= (block == block[0]).all(axis=1)
    return keep


def summarize(grid, concepts, mask, names, focus, other):
    """Compare a whole dictionary against the best whole alternative."""
    if not np.allclose(grid[0], concepts[0], atol=TOL, rtol=0):
        raise ArithmeticError("Nulls disagree about the observed scores")
    g = contrast(grid, focus, other)
    c = contrast(concepts, focus, other)
    best = max(focus, key=lambda i: grid[0, i])
    rival = max(other, key=lambda i: grid[0, i])
    return {
        "source": names[best],
        "rival": names[rival],
        "margin_nats": round(float(g[0]), 9),
        "grid": tail(g),
        "concept": tail(c),
        "concept_within_length": tail(c[mask]),
    }


def borrowing(rows, rate):
    """A rival with a fixed chance of a Semitic loan per word, one donor per panel."""
    mixtures = [
        np.logaddexp(math.log1p(-rate) + rows[..., k], math.log(rate) + rows[..., d])
        for k in range(len(SOURCES), len(ARMS))
        for d in range(len(SOURCES))
    ]
    return np.concatenate((rows, np.stack(mixtures, axis=-1)), axis=-1)


def panel(pairs, matrices_, indices, *, linear_b=False, stress=False):
    """Subset rows before constructing the multiset orbit, including for omissions."""
    grid, slots, names, lengths = matrices_
    if not indices:
        raise ValueError("No shared words")
    labels = [pairs[i][1] for i in indices]
    vocabulary = sorted(set(labels))
    orders = assignments(labels)
    mask = length_mask(orders, [lengths[i] for i in indices])
    g = grid[indices]
    m = slots[indices][:, [names.index(c) for c in vocabulary]]

    # Keep the entire assignment together across all dictionaries.
    def totals(rows):
        return sum(rows[i, orders[:, i], :] for i in range(len(indices)))

    grids, concepts = g.sum(axis=0), totals(m)
    target = [ARMS.index("greek")] if linear_b else list(range(len(SOURCES)))
    rivals = [k for k in range(len(ARMS)) if k not in target]

    def compare(group):
        return summarize(grids, concepts, mask, ARMS, group, rivals)

    result = {
        "words": [pairs[i][0] for i in indices],
        "log_likelihood": {name: round(float(v), 9) for name, v in zip(ARMS, grids[0])},
        "direct": compare(target),
    }
    if not linear_b:
        result["individual"] = {ARMS[k]: compare([k]) for k in target}
    if stress:
        mixture_names = ARMS + tuple(f"{r}+{d}" for r in RIVALS for d in SOURCES)
        extended = list(range(len(SOURCES), len(mixture_names)))
        for rate in (0.25, 0.5):
            # Keep unmodified rivals available as well as their loan mixtures.
            result[f"loan_{int(rate * 100)}pct"] = summarize(
                borrowing(g, rate).sum(axis=0), totals(borrowing(m, rate)), mask, mixture_names, target, extended
            )
        # Each distinct concept gets the same total weight, also when shuffled.
        weights = np.array([1 / labels.count(c) for c in vocabulary])
        result["equal_concepts"] = summarize(
            (g * weights[orders[0], None, None]).sum(axis=0),
            totals(m * weights[None, :, None]),
            mask,
            ARMS,
            target,
            rivals,
        )
    return result


def passed(control):
    test = control["direct"]
    return test["margin_nats"] > 0 and all(
        20 * test[key]["extreme"] <= test[key]["total"] for key in ("grid", "concept")
    )


def analyze(pairs, synsets, sign_table, *, linear_b):
    """Use every original row. Show the common-support subset separately."""
    data = matrices(pairs, synsets, sign_table)
    common = common_rows(pairs, synsets, ARMS)
    indices = list(range(len(pairs)))
    out = {
        "rows": [
            {
                "word": w,
                "meaning": c,
                "length": data[3][i],
                "counts": {lang: len(synsets[c][lang]) for lang in ARMS},
                "log_likelihood": {lang: round(float(v), 9) for lang, v in zip(ARMS, data[0][i, 0])},
                "common": i in common,
            }
            for i, (w, c) in enumerate(pairs)
        ],
        "full_uniform": panel(pairs, data, indices, linear_b=linear_b),
        "common": panel(pairs, data, common, linear_b=linear_b, stress=not linear_b),
    }
    if not linear_b:
        for key, base in [("common", common), ("full_uniform", indices)]:
            for field, col in [("omit_word", 0), ("omit_meaning", 1)]:
                out[key][field] = {
                    x: panel(pairs, data, [i for i in base if pairs[i][col] != x])["direct"]
                    for x in sorted({pairs[i][col] for i in base})
                }
        out["common_minus_flagged"] = panel(pairs, data, [i for i in common if pairs[i][0] not in LOAN_FLAGS])
    return out


def evaluate_setting(synsets, sign_table, include_linear_a):
    control = analyze(j.LB_VESSEL_EXT9, synsets, sign_table, linear_b=True)
    calibrated = passed(control["full_uniform"])
    result = {"linear_b": control, "calibrated": calibrated, "target_performed": False}
    if not calibrated:
        result["reason"] = "Linear B full-panel calibration failed"
    elif not include_linear_a:
        result["reason"] = "Linear A disabled"
    else:
        result["linear_a"] = analyze(j.LA_VESSEL_CLEAN_8, synsets, sign_table, linear_b=False)
        result["target_performed"] = True
    return result


def run(*, include_linear_a):
    tables, signs, sign_table = j.r.load_tables(), j.lid.sign_keys(), j.a.load_signs()
    inputs = [
        j.BA_SEMITIC_LEX,
        j.CONTACT_DIR / "akkadian_lexicon.jsonl",
        j.LSJ_GLOSSES,
        j.SUMERIAN_LEX,
        j.STURTEVANT_LEX,
        j.TLHDIG_LEMMAS,
        j.IECOR_ANATOLIAN,
        j.ANATOLIAN_EMOTIONS,
        j.HURRO_URARTIAN_LEX,
    ]
    missing = [p.name for p in inputs if not p.is_file()]
    if missing:
        raise ValueError("Missing dictionary inputs: " + ", ".join(missing))
    if j.HUEHNERGARD_GLOSSARY is not None:
        raise ValueError("Unset KAPHTOR_HUEHNERGARD_GLOSSARY_JSONL for the shipped comparison")
    rows = j._iter_six_family_rows(tables, signs)
    if any(not rows.get(lang) for lang in ARMS):
        raise ValueError("Missing comparison language")
    cv = {lang: rows[lang] for lang in ARMS}
    all_synsets, counts = j.extract_six_family_synsets(
        tables, signs, max_per_concept=None, patterns=j.HARDENED_CONCEPT_PATTERNS, preloaded_rows=cv
    )
    out = {
        "test": "J",
        "scope": "Retrospective. Comparisons on previously inspected words. Historical correction unchanged.",
        "primary": "uncapped.linear_a.common.direct",
        "statistic": "Best whole Semitic source minus best whole CV rival. Both reselected on each draw.",
        "control": "Greek minus best other CV dictionary on LB_VESSEL_EXT9",
        "semitic": list(SOURCES),
        "rivals": list(RIVALS),
        "separate_scale": "Egyptian abjad stays in the six-family audit",
        "alphabet_size": len(j.ad._alphabet()),
        "beta": BETA,
        "grid": list(j.COMMON8_SERIES),
        "tie_tolerance": TOL,
        "loan_flags": list(LOAN_FLAGS),
        "missing": "Exclude a meaning from all arms for common. Uniform over legal outputs for full_uniform.",
        "uncapped_counts": counts,
    }
    for key, cap in [("uncapped", None), ("cap_40", 40)]:
        synsets = {c: {lang: forms[:cap] for lang, forms in cells.items()} for c, cells in all_synsets.items()}
        out[key] = evaluate_setting(synsets, sign_table, include_linear_a)
    return out


def display(report):
    print("J · Direct dictionary margins in nats (retrospective)")
    for key in ("uncapped", "cap_40"):
        block = report[key]
        for script in ("linear_b", "linear_a"):
            if script not in block:
                print(f"{key} {script}: {block['reason']}")
                continue
            for support, panel_ in block[script].items():
                if support == "rows":
                    continue
                d = panel_["direct"]
                tails = " ".join(
                    f"{k}={d[k]['extreme']}/{d[k]['total']}" for k in ("grid", "concept", "concept_within_length")
                )
                print(
                    f"{key} {script} {support} n={len(panel_['words'])} "
                    f"{d['source']} vs {d['rival']} {d['margin_nats']:+.4f}  {tails}"
                )
