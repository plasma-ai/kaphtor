"""Retrospective Test I. Predict which one-sign deletion leaves an attested spelling.

A label is an attestation fact. No morphological segmentation, linguistic root,
gloss or name reading enters the model. Attribution: di Mino.
"""

import json
import math
import random
from collections import Counter, defaultdict
from dataclasses import dataclass

import morphology_i as m
import onomastics_h

from tools.views.counts import doc_id

V3 = m.lid.three_vowels
N_KEYS = (1 + len(m.CONSONANT_SERIES)) * len(m.V3)
HT = "Haghia Triada"


def form(w):
    return "-".join((c + v).upper() for c, v in w)


@dataclass(frozen=True)
class Witness:
    face: str
    site: str
    register: str
    tablet: bool
    hand: str

    @property
    def document(self):
        return doc_id(self.face)


def provenance():
    corpus = json.loads(m.CORPUS_JSON.read_text(encoding="utf-8"))
    docs, _ = m.kk.load_linear_a_strict_words(m.CORPUS_JSON)
    words = defaultdict(set)
    for face, tokens in docs:
        rec = corpus[face]
        reg = "Z" if any(k in face for k in m._VOTIVE_CODES) else "other"
        site = rec["site"]
        if not site:
            raise ValueError(f"missing site on {face}")
        witness = Witness(face, site, reg, rec["support"].lower() == "tablet", rec["scribe"] or "")
        for w in tokens:
            words[w].add(witness)
    return dict(sorted(words.items()))


def documents(hits):
    return {h.document for h in hits}


def stratum(w, hits, match):
    # Each object counts once, even if the form occurs on several faces.
    by_doc = defaultdict(set)
    for h in hits:
        fields = (h.register, h.tablet)
        if match in ("site", "hand"):
            fields += (h.site,)
        if match == "hand":
            fields += (h.hand,)
        by_doc[h.document].add(fields)
    return len(w), tuple(sorted(tuple(sorted(v)) for v in by_doc.values()))


def single_deletions(types):
    """Distinguish edge and interior deletions. Never count a repeated-sign ambiguity twice."""
    types = set(types)
    for longer in sorted(types):
        locations = defaultdict(list)
        for i in range(len(longer)):
            shorter = longer[:i] + longer[i + 1 :]
            if shorter in types:
                locations[shorter].append(i)
        for shorter, positions in locations.items():
            kind = "edge" if positions[0] in (0, len(longer) - 1) else "interior"
            yield shorter, longer, kind if len(positions) == 1 else "ambiguous"


def shuffle_locality(words, match, n_perm, seed):
    """Shuffle whole type profiles, so edges sharing any endpoint remain coupled."""
    if n_perm < 1 or match not in ("context", "site", "hand", "contrast"):
        raise ValueError("Invalid locality design")
    keys = sorted(words)
    index = {w: i for i, w in enumerate(keys)}
    pairs = [(index[u], index[v]) for u, v in m.relation_pairs(keys)]
    site_test = match in ("context", "contrast")
    extra = {}
    if match == "contrast":
        groups_by_position = defaultdict(list)
        for u, v, kind in single_deletions(keys):
            groups_by_position[kind].append((index[u], index[v]))
        edge, interior = groups_by_position["edge"], groups_by_position["interior"]
        if not edge or not interior:
            return {"p_plus_one": None, "reason": "No contrast"}
        extra = {"edge": len(edge), "interior": len(interior), "ambiguous": len(groups_by_position["ambiguous"])}
    groups = defaultdict(list)
    sets = []
    for w in keys:
        hits = words[w]
        groups[stratum(w, hits, match)].append(index[w])
        sets.append({h.site for h in hits} if site_test else documents(hits))
    mobile = [g for g in groups.values() if len({frozenset(sets[i]) for i in g}) > 1]

    def matches(profile, links):
        return sum(not profile[i].isdisjoint(profile[j]) for i, j in links)

    def count(profile):
        if match == "contrast":
            return matches(profile, edge) * len(interior) - matches(profile, interior) * len(edge)
        return matches(profile, pairs)

    scale = 1
    if match == "contrast":
        scale = len(edge) * len(interior)
        pairs = edge + interior
        extra.update(edge_shared=matches(sets, edge), interior_shared=matches(sets, interior))

    obs = count(sets)
    rng = random.Random(seed)
    tail = total = 0
    profile = sets.copy()
    for _ in range(n_perm):
        for g in mobile:
            sample = [sets[i] for i in g]
            rng.shuffle(sample)
            for i, value in zip(g, sample):
                profile[i] = value
        value = count(profile)
        total += value
        tail += value >= obs
    return dict(
        types=len(keys),
        pairs=len(pairs),
        mobile_types=sum(map(len, mobile)),
        observed=obs / scale if scale != 1 else obs,
        expected=round(total / (n_perm * scale), 6),
        **extra,
        ge=tail,
        draws=n_perm,
        p_plus_one=(tail + 1) / (n_perm + 1) if pairs and mobile else None,
    )


def locality(words, seed, n_perm):
    other = {w: {h for h in hits if h.site != HT} for w, hits in words.items()}
    other = {w: h for w, h in other.items() if h}
    same_site = Counter()
    same_context = Counter()
    ledger = []
    for u, v in m.relation_pairs(words):
        sites = {h.site for h in words[u]} & {h.site for h in words[v]}
        same_site.update(sorted(sites))
        if len(v) == len(u) + 1:
            shared = {(h.site, h.register) for h in words[u]} & {(h.site, h.register) for h in words[v]}
            same_context.update(sorted({site for site, reg in shared}))
        ledger.append(
            {
                "a": form(u),
                "b": form(v),
                "sites": sorted(sites),
                "legacy_shared": bool(
                    {m._doc_site_and_tablet(h.face)[0] for h in words[u]}
                    & {m._doc_site_and_tablet(h.face)[0] for h in words[v]}
                ),
                "objects": sorted(documents(words[u]) & documents(words[v])),
            }
        )
    results = {
        "site": shuffle_locality(words, "context", n_perm, seed),
        "site_without_ht": shuffle_locality(other, "context", n_perm, seed),
        "object_given_site": shuffle_locality(words, "site", n_perm, seed),
        "object_given_hand": shuffle_locality(words, "hand", n_perm, seed),
        "edge_minus_interior": shuffle_locality(words, "contrast", n_perm, seed),
    }
    # Treat all five inspected contrasts as a family, even for unestimable strata.
    ranked = sorted([r for r in results.values() if r["p_plus_one"] is not None], key=lambda r: r["p_plus_one"])
    adjusted = 0
    for rank, row in enumerate(ranked):
        adjusted = max(adjusted, min(1.0, (len(results) - rank) * row["p_plus_one"]))
        row["holm"] = round(adjusted, 8)
    return dict(
        **results,
        deletions=[{"a": form(u), "b": form(v), "kind": k} for u, v, k in single_deletions(words)],
        pairs_by_site=dict(same_site),
        single_sign_same_register_by_site=dict(same_context),
        pairs=ledger,
    )


def choices(types):
    """Direction means remove left (1) or right (0). Preserve exact vowels here."""
    types = set(types)
    sides = {}
    counts = Counter()
    for w in sorted(types):
        if len(w) < 3:
            counts["short"] += 1
            continue
        left, right = w[1:] in types, w[:-1] in types
        if left == right:
            counts["both" if left else "neither"] += 1
        else:
            sides[w] = int(left)
    return sides, dict(counts)


def stubs(w):
    # Protect even the unattested choice and all e/i and o/u spelling twins.
    v = V3(w)
    return (v, v[1:], v[:-1]) if len(w) >= 3 else (v,)


def components(types):
    """Connect full forms to both trims, plus the longer and alternating pairs in I."""
    neighbors = defaultdict(set)
    for w in sorted(types):
        for key in stubs(w):
            neighbors[key].add(w)
    graph = defaultdict(set)
    for u, v in m.relation_pairs(types):
        graph[u].add(v)
        graph[v].add(u)
    result = {}
    for w in sorted(types):
        if w in result:
            continue
        stack = [w]
        group = set()
        while stack:
            u = stack.pop()
            if u in group:
                continue
            group.add(u)
            stack.extend(graph[u] - group)
            for key in stubs(u):
                stack.extend(neighbors[key] - group)
        frozen = frozenset(group)
        for u in group:
            result[u] = frozen
    return result


def base(w, left):
    return w[1:] if left else w[:-1]


def independent_choices(words):
    sides, counts = choices(words)
    out = {}
    for w, left in sides.items():
        if documents(words[w]) & documents(words[base(w, left)]):
            counts["shared_object"] = counts.get("shared_object", 0) + 1
        else:
            out[w] = left
    return out, counts


def retain(words, group, block):
    if block not in ("document", "site", "hand"):
        raise ValueError("unknown holdout")
    held = set().union(*(words[w] for w in group))
    docs = documents(held)
    sites = {h.site for h in held}
    hands = {h.hand for h in held if h.hand}

    def keep(h):
        if h.document in docs:
            return False
        if block == "site":
            return h.site not in sites
        if block == "hand":
            return not h.hand or h.hand not in hands
        return True

    train = {}
    for w, hits in words.items():
        if w not in group and (kept := {h for h in hits if keep(h)}):
            train[w] = kept
    return train


def edge_model(labels):
    """Jeffreys smoothing for each 39-way categorical predictor given the side."""
    counts = Counter(labels.values())
    seen = Counter()
    for w, left in labels.items():
        v = V3(w)
        for pos in (0, -1):
            seen[left, pos, v[pos]] += 1

    def predict(w):
        if not counts[0] or not counts[1]:
            return 0.0
        v = V3(w)

        def ll(left):
            return sum(math.log((seen[left, pos, v[pos]] + 0.5) / (counts[left] + 0.5 * N_KEYS)) for pos in (0, -1))

        return ll(1) - ll(0)

    return predict


def spelling_model(words):
    """Independently score both candidate bases under a type bigram model with boundaries."""
    pairs = Counter()
    prev = Counter()
    for w in words:
        v = V3(w)
        pairs.update(zip((None,) + v, v + (None,), strict=True))
        prev.update((None,) + v)

    def ll(v):
        return sum(
            math.log((pairs[a, b] + 0.5) / (prev[a] + 0.5 * (N_KEYS + 1)))
            for a, b in zip((None,) + v, v + (None,), strict=True)
        )

    def predict(w):
        v = V3(w)
        return ll(v[1:]) - ll(v[:-1])

    return predict


def log_score(odds, left):
    return -math.log1p(math.exp(-odds if left else odds))


def performance(rows):
    if not rows:
        return {}
    result = {}
    for name in rows[0]["odds"]:
        scores = [log_score(r["odds"][name], r["left"]) for r in rows]
        good = [(r["odds"][name] > 0) == r["left"] and r["odds"][name] != 0 for r in rows]
        result[name] = {
            "correct": sum(good),
            "ties": sum(r["odds"][name] == 0 for r in rows),
            "mean_log_score": round(math.fsum(scores) / len(rows), 6),
        }
    return result


def compare(rows, a, b):
    """Paired gains. Delete groups from the score, not a confidence interval or an iid test."""
    by_group = defaultdict(list)
    for r in rows:
        by_group[r["group"]].append(log_score(r["odds"][a], r["left"]) - log_score(r["odds"][b], r["left"]))
    if not rows:
        return None
    totals = {k: math.fsum(vals) for k, vals in by_group.items()}
    total = math.fsum(totals.values())
    omit = [(total - v) / (len(rows) - len(by_group[k])) for k, v in totals.items() if len(by_group) > 1]
    return {
        "model": a,
        "baseline": b,
        "mean_gain": round(total / len(rows), 6),
        "groups": len(by_group),
        "groups_positive": sum(v > 0 for v in totals.values()),
        "groups_negative": sum(v < 0 for v in totals.values()),
        "equal_group_gain": round(math.fsum(totals[k] / len(v) for k, v in by_group.items()) / len(by_group), 6),
        "drop_one_group_range": [round(min(omit), 6), round(max(omit), 6)] if omit else None,
    }


def internal(words, block="document", exclude=frozenset()):
    labels, exclusions = independent_choices(words)
    groups = components(words)
    rows = []
    for w, left in labels.items():
        stem = base(w, left)
        if w in exclude or stem in exclude:
            exclusions["flagged"] = exclusions.get("flagged", 0) + 1
            continue
        group = groups[w]
        train = retain(words, group, block)
        train_labels, _ = independent_choices(train)
        train_labels = {v: y for v, y in train_labels.items() if v not in exclude and base(v, y) not in exclude}
        left_count = sum(train_labels.values())
        prior = math.log((left_count + 0.5) / (len(train_labels) - left_count + 0.5))
        # Use only context of the query, never its correct shorter form.
        contexts = {(h.site, h.register) for h in words[w]}
        local = {v: y for v, y in train_labels.items() if any((h.site, h.register) in contexts for h in train[v])}
        spelling = spelling_model(train.keys() - exclude)(w)
        edge = edge_model(train_labels)(w)
        local_edge = edge_model(local)(w)
        odds = {
            "prior": prior,
            "spelling": prior + spelling,
            "edges": prior + edge,
            "spelling_edges": prior + spelling + edge,
            "spelling_local": prior + spelling + local_edge,
        }
        rows.append(
            {
                "word": form(w),
                "shorter": form(stem),
                "left": left,
                "group": form(min(group)),
                "training": len(train_labels),
                "left_training": left_count,
                "local_training": len(local),
                "odds": {k: round(v, 10) for k, v in odds.items()},
            }
        )
    return {
        "n": len(rows),
        "left": sum(r["left"] for r in rows),
        "excluded": exclusions,
        "folds_without_both_sides": sum(r["left_training"] in (0, r["training"]) for r in rows),
        "models": performance(rows),
        "edge_gain": compare(rows, "spelling_edges", "spelling"),
        "shared_vs_local": compare(rows, "spelling_edges", "spelling_local"),
        "rows": rows,
    }


def reference_data(mode, seed):
    """Keep actual TLHdig Hurrian separate, never pool Hebrew into the BA reference."""
    tables, signs = m.r.load_tables(), m.lid.sign_keys()

    def cap(words):
        return m._cap_types_stable(words, max_types=2500, seed=seed)

    def read(language):
        if language == "greek":
            docs, _ = m.lid.diodorus_docs(signs)
        else:
            docs, _ = m.lid.written_docs(m.lid.segment_docs(language), language, mode, tables, signs)
        return [m.pilot.flat(m.lid.select(docs, p)) for p in ("train", "dev")]

    train = {}
    dev = {}
    for lang in ("hebrew", "hurrian", "greek", "hattic", "hittite", "luwian", "latin"):
        tr, dv = read(lang)
        if lang in ("hittite", "luwian"):
            train.setdefault("anatolian", []).extend(tr)
        elif lang != "latin":
            train[lang] = tr
        if lang in ("hebrew", "hurrian", "latin"):
            dev[lang] = dv
    train["semitic_ba"], dev["semitic_ba"] = m.load_ba_semitic_splits(tables, signs, mode=mode)
    dev["linear_b"] = m.pilot.flat(m.lid.linear_b_docs(signs)[0])
    return ({k: cap(v) for k, v in train.items()}, {k: cap(v) for k, v in dev.items()})


class Reference:
    """Purge labels sharing either candidate spelling with the query, also under V3."""

    def __init__(self, words):
        labels, _ = choices(words)
        self.labels = labels
        self.containing = defaultdict(set)
        for w in labels:
            for key in stubs(w):
                self.containing[key].add(w)
        self.all = edge_model(labels)

    def score(self, w, protected):
        remove = set().union(*(self.containing.get(key, ()) for key in protected))
        if not remove:
            return self.all(w)
        return edge_model({u: y for u, y in self.labels.items() if u not in remove})(w)


def transfer(refs, labels, groups=None):
    """Same cases, neutral prior, sides weighted equally to remove prefix/suffix prevalence."""
    scores = {k: [[], []] for k in refs}
    rows = []
    for w, left in labels.items():
        group = groups[w] if groups else [w]
        protected = {key for u in group for key in stubs(u)}
        odds = {k: round(r.score(w, protected), 10) for k, r in refs.items()}
        for k, value in odds.items():
            scores[k][left].append(log_score(value, left))
        if groups:
            rows.append({"word": form(w), "left": left, "group": form(min(group)), "odds": odds})
    n_left = sum(labels.values())
    result = {"n": len(labels), "left": n_left}
    if not 0 < n_left < len(labels):
        return dict(**result, winner=None, balanced_gain={})
    gains = {
        k: round(math.log(2) + sum(math.fsum(s) / len(s) for s in by_side) / 2, 6) for k, by_side in scores.items()
    }
    best = [k for k, v in gains.items() if v == max(gains.values())]
    winner = best[0] if len(best) == 1 and gains[best[0]] > 0 else None
    return dict(**result, winner=winner, balanced_gain=gains, **({"rows": rows} if groups else {}))


def comparison(words, mode, seed):
    train, dev = reference_data(mode, seed)
    refs = {k: Reference(ws) for k, ws in train.items()}
    controls = {k: transfer(refs, choices(ws)[0]) for k, ws in dev.items()}
    expected = {
        "hebrew": "hebrew",
        "hurrian": "hurrian",
        "semitic_ba": "semitic_ba",
        "linear_b": "greek",
        "latin": None,
    }
    failures = [k for k, v in expected.items() if controls[k]["winner"] != v or not controls[k]["balanced_gain"]]
    return {
        "training": {
            k: {"types": len(train[k]), "labels": len(r.labels), "left": sum(r.labels.values())}
            for k, r in refs.items()
        },
        "controls": controls,
        "expected": expected,
        "failed_controls": failures,
        "interpretation": "uncalibrated" if failures else "exploratory",
        "descriptive_linear_a": transfer(refs, independent_choices(words)[0], components(words)),
    }


def run(mode, seed, n_perm):
    words = provenance()
    roster = set(onomastics_h.extract_structural_roster_names(m.CORPUS_JSON))
    outside = {w: {h for h in hits if h.site != HT} for w, hits in words.items()}
    outside = {w: h for w, h in outside.items() if h}
    groups = components(words)
    return {
        "test": "I",
        "scope": "Retrospective. Predicts attestation direction. Grammatical function and language remain open.",
        "mode": mode,
        "seed": seed,
        "n_perm": n_perm,
        "locality": locality(words, seed, n_perm),
        "predictions": {
            "document": internal(words),
            "hand": internal(words, "hand"),
            "site": internal(words, "site"),
            "without_roster": internal(words, exclude=roster),
            "without_ht": internal(outside),
        },
        "references": comparison(words, mode, seed),
        "types": {
            form(w): {
                "group": form(min(groups[w])),
                "roster": w in roster,
                "witnesses": [vars(h) for h in sorted(hits, key=lambda h: h.face)],
            }
            for w, hits in words.items()
        },
    }


def display(report):
    print(report["scope"])
    for key, row in report["locality"].items():
        if isinstance(row, dict) and "observed" in row:
            print(key, row["observed"], "vs", row["expected"], "p", row["p_plus_one"])
    for key, row in report["predictions"].items():
        print(key, row["n"], "cases, spelling + edge vs spelling alone", row["edge_gain"])
    refs = report["references"]
    print("Control failures", refs["failed_controls"])
    print("Descriptive gains only", refs["descriptive_linear_a"]["balanced_gain"])
