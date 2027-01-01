"""Optional Test E controls on known languages only. Report aggregate results without source text."""

import math
from collections import Counter, defaultdict

import numpy as np

from verbal_model_e import ROLES, Predictor, centered_adjustment, norm
from verbal_sources_e import CONVS, LANGS, load, part, sha
from verbs_e import EdgeFrameModel


def summarize(rows, key):
    if not rows:
        return {"performed": False, "tokens": 0, "groups": 0}
    grouped = defaultdict(list)
    for r in rows:
        grouped[r["group"]].append(r[key])
    means = [math.fsum(v) / len(v) for v in grouped.values()]
    total = math.fsum(means)
    n = len(means)
    return dict(
        performed=True,
        tokens=len(rows),
        groups=n,
        documents=len({r["doc"] for r in rows}),
        bits=total / n,
        wins=sum(x > 1e-10 for x in means),
        losses=sum(x < -1e-10 for x in means),
        ties=sum(abs(x) <= 1e-10 for x in means),
        omit_one_min=(total - max(means)) / (n - 1) if n > 1 else None,
        omit_one_max=(total - min(means)) / (n - 1) if n > 1 else None,
    )


def expected_reassignment(rows):
    """Exact mean log score over label permutations within each fold and length, with ties."""
    cells = defaultdict(Counter)
    for r in rows:
        cells[r["fold"], r["n"]][r["cue"]] += 1
    for r in rows:
        counts = cells[r["fold"], r["n"]]
        r["reassignment_variable"] = len(counts) > 1
        expected = math.fsum(r["pron_scores"][role] * count for role, count in counts.items()) / sum(counts.values())
        r["cue_minus_shuffle"] = r["pron_scores"][r["cue"]] - expected


def evaluate(lang, models, dev, fold, alphabet):
    x = [w.visible for w in dev]
    roles = [w.meta.role for w in dev]
    y = np.array([alphabet.index(w.signs[-1]) for w in dev])
    ix = np.arange(len(y))

    def get(lp):
        return lp[ix, y] / math.log(2)

    local, spell, grammar, freq = models[lang]
    masked = [None] * len(x)
    local_lp = local.forecast(x, masked)
    spell_lp = spell.forecast(x, masked)
    label_lp = grammar.forecast(x, roles)
    metrics = {
        "local_vs_frequency": get(local_lp) - np.log2(freq[y]),
        "spelling_vs_local": get(spell_lp) - get(local_lp),
        "label_vs_spelling": get(label_lp) - get(spell_lp),
    }
    reference = get(norm(spell_lp + centered_adjustment(grammar, x, roles)))
    for z in LANGS:
        if z == lang:
            continue
        other = models[z]
        metrics["spelling_vs_" + z] = get(spell_lp) - get(other[1].forecast(x, masked))
        metrics["label_transfer_vs_" + z] = reference - get(norm(spell_lp + centered_adjustment(other[2], x, roles)))
    records = []
    for i, w in enumerate(dev):
        a = w.meta
        rec = dict(
            lang=lang,
            fold=fold,
            id=a.loc,
            doc=a.doc,
            group=a.family,
            lemma=a.lemma,
            n=len(w.signs),
            role=a.role,
            cue=a.cue,
            cue_kind=a.cue_kind,
            suffix=a.suffix,
            visible=w.visible,
            answer=w.signs[-1],
            log2_spelling=float(get_row(spell_lp, i, y[i])),
            log2_local=float(get_row(local_lp, i, y[i])),
            log2_label=float(get_row(label_lp, i, y[i])),
        )
        rec.update({k: float(values[i]) for k, values in metrics.items()})
        records.append(rec)
    ids = [i for i, w in enumerate(dev) if w.meta.cue]
    if ids:
        v = [x[i] for i in ids]
        cues = [dev[i].meta.cue for i in ids]
        grid = {r: grammar.forecast(v, [r] * len(v)) for r in ROLES}
        adjusts = {z: norm(spell_lp[ids] + centered_adjustment(models[z][2], v, cues)) for z in LANGS}
        for j, i in enumerate(ids):
            rec = records[i]
            logs = {r: get_row(grid[r], j, y[i]) for r in ROLES}
            rec["pron_scores"] = logs
            rec["cue_vs_spelling"] = logs[cues[j]] - rec["log2_spelling"]
            rec["cue_vs_local"] = logs[cues[j]] - rec["log2_local"]
            for z in LANGS:
                if z != lang:
                    rec["cue_transfer_vs_" + z] = get_row(adjusts[lang], j, y[i]) - get_row(adjusts[z], j, y[i])
    return records


def get_row(lp, i, y):
    return float(lp[i, y] / math.log(2))


def fit(train, alphabet):
    counts = Counter(w.signs[-1] for w in train)
    freq = np.array([(counts[a] + 1) / (len(train) + len(alphabet)) for a in alphabet])
    return tuple(Predictor(train, alphabet, level) for level in ("local", "spelling", "role")) + (freq,)


def block(w):
    return int(sha("E-secondary-document|" + w.meta.doc)[:8], 16) % 2


def reliability(records):
    """Use one mean agreement per training root, with one prior win and one loss."""
    groups = defaultdict(list)
    for r in records:
        groups[r.family].append(float(r.cue == r.role))
    # Descriptive shrinkage with one agreement and one disagreement at the root level.
    avg = [math.fsum(g) / len(g) for g in groups.values()]
    return dict(roots=len(avg), tokens=len(records), weight=(math.fsum(avg) + 1) / (len(avg) + 2))


def mixture(logcue, logspell, weight):
    z = max(logcue, logspell)
    return z + math.log2(weight * 2 ** (logcue - z) + (1 - weight) * 2 ** (logspell - z))


def partition(pool, root_fold, doc_fold=None):
    """Hold out chapters, roots, lexical identities and the entire visible string."""

    def held(w):
        if doc_fold is None:
            return part(w.meta.doc) == "dev"
        return part(w.meta.doc) == "train" and block(w) == doc_fold

    evaluation = [w for w in pool if held(w) and w.fold == root_fold]
    forbidden = {w.visible for w in evaluation}
    lemmas = {w.meta.lemma for w in evaluation}
    train = {}
    for w in pool:
        if part(w.meta.doc) != "train" or held(w) or w.fold == root_fold:
            continue
        if w.meta.lemma not in lemmas and w.visible not in forbidden:
            train.setdefault((w.meta.family, w.signs, w.meta.role), w)
    for key in [
        lambda w: w.meta.doc,
        lambda w: w.meta.family,
        lambda w: w.meta.lemma,
        lambda w: w.visible,
        lambda w: w.meta.loc,
    ]:
        if {key(w) for w in train.values()} & {key(w) for w in evaluation}:
            raise ValueError("Test E training/evaluation overlap")
    ordered = sorted(train.values(), key=lambda w: (sha("E|" + w.meta.lang + "|" + w.meta.loc), w.meta.loc))
    if doc_fold is not None:
        evaluation = [w for w in evaluation if w.meta.cue]
    return ordered, evaluation


def add_comparisons(train, rows, alphabet):
    """Fit both the old model and the exploratory trust weights on the training panel."""
    model = EdgeFrameModel([w.signs for w in train], list(alphabet))
    profile = defaultdict(list)
    for w in train:
        if w.meta.cue:
            profile[w.meta.cue_kind].append(w.meta)
    weights = {kind: reliability(group) for kind, group in profile.items()}
    legacy = {}
    for row in rows:
        penult = row["visible"][-1]
        if penult not in legacy:
            # The two beginning terms are constant when normalizing over last signs.
            mass = {s: 2.0 ** model.log2((alphabet[0], alphabet[1], penult, s)) for s in alphabet}
            total = math.fsum(mass.values())
            legacy[penult] = {s: math.log2(p / total) for s, p in mass.items()}
        baseline = legacy[penult][row["answer"]]
        row["spelling_vs_E"] = row["log2_spelling"] - baseline
        row["label_vs_E"] = row["log2_label"] - baseline
        if not row["cue"]:
            continue
        kind = row["cue_kind"]
        weight = weights.setdefault(kind, reliability([]))["weight"]
        spelling = row["log2_spelling"]
        scores = {role: mixture(score, spelling, weight) for role, score in row["pron_scores"].items()}
        weighted = scores[row["cue"]]
        counts = Counter(t.cue for t in profile[kind])
        prior = math.fsum((counts[a] + 1) * 2.0 ** scores[a] for a in ROLES) / (sum(counts.values()) + len(ROLES))
        row.update(
            weighted_scores=scores,
            weighted_vs_E=weighted - baseline,
            weighted_vs_spelling=weighted - spelling,
            weighted_vs_local=weighted - row["log2_local"],
            weighted_vs_prior=weighted - math.log2(prior),
        )
    return weights


def summarize_panel(rows, lang):
    def gains(items, keys):
        return {k: summarize(items, k) for k in keys}

    other = [z for z in LANGS if z != lang]
    all_keys = ["local_vs_frequency", "spelling_vs_local", "label_vs_spelling", "spelling_vs_E", "label_vs_E"]
    all_keys += ["label_transfer_vs_" + z for z in other] + ["spelling_vs_" + z for z in other]
    report = {"all": gains(rows, all_keys)}
    cues = [r for r in rows if r["cue"]]
    expected_reassignment(cues)
    cells = defaultdict(Counter)
    for row in cues:
        cells[row["fold"], row["n"], row["cue_kind"]][row["cue"]] += 1
    for row in cues:
        c = cells[row["fold"], row["n"], row["cue_kind"]]
        scores = row["weighted_scores"]
        row["weighted_vs_matched_average"] = scores[row["cue"]] - math.log2(
            math.fsum(n * 2.0 ** scores[a] for a, n in c.items()) / sum(c.values())
        )
    direct = ["cue_vs_spelling", "cue_minus_shuffle", "label_vs_spelling"] + ["cue_transfer_vs_" + z for z in other]
    report["context"] = gains(cues, direct)
    report["agreements"] = sum(r["cue"] == r["role"] for r in cues)
    report.update(
        gains(
            cues,
            [
                "cue_vs_local",
                "weighted_vs_E",
                "weighted_vs_spelling",
                "weighted_vs_local",
                "weighted_vs_prior",
                "weighted_vs_matched_average",
            ],
        )
    )
    report["by_kind"] = {}
    for kind in sorted({r["cue_kind"] for r in cues}):
        subset = [r for r in cues if r["cue_kind"] == kind]
        report["by_kind"][kind] = dict(
            agreements=sum(r["cue"] == r["role"] for r in subset),
            **gains(subset, ["cue_vs_spelling", "weighted_vs_spelling"]),
        )
    report["without_trailing_segment"] = gains(
        [r for r in cues if not r["suffix"]], ["cue_vs_spelling", "weighted_vs_spelling"]
    )
    docs = sorted({r["doc"] for r in cues})
    if len(docs) > 1:
        values = [summarize([r for r in cues if r["doc"] != d], "weighted_vs_spelling")["bits"] for d in docs]
        report["weighted_vs_spelling"]["omit_document_range"] = [min(values), max(values)]
    return report


def failures(panels):
    """The post hoc mixture cannot override a failed direct comparison."""
    failed = []
    for c in CONVS:
        for lang in LANGS:
            info = panels[c]["development"][lang]
            keys = ["label_vs_spelling"] + [
                m + z for m in ("spelling_vs_", "label_transfer_vs_") for z in LANGS if z != lang
            ]
            tests = {k: info["all"][k] for k in keys}
            if lang != "latin":
                tests.update(info["context"])
            for name, row in tests.items():
                if not row["performed"] or not math.isfinite(row["bits"]) or row["bits"] <= 0:
                    failed.append("/".join((c, lang, name)))
    return sorted(failed)


def run(inputs):
    inv, alphabet, stats = load(inputs)
    panels = {}
    for c in CONVS:
        panel = panels[c] = {"fits": {}}
        for phase, doc_folds in [("development", [None]), ("training_check", [0, 1])]:
            held = defaultdict(list)
            fits = panel["fits"][phase] = []
            for d in doc_folds:
                for h in range(3):
                    fold = len(fits)
                    splits = {z: partition(inv[c][z], h, d) for z in LANGS}
                    budget = min(len(t) for t, _ in splits.values())
                    if budget == 0:
                        raise ValueError("Empty training arm")
                    models = {z: fit(t[:budget], alphabet) for z, (t, _) in splits.items()}
                    weights = {}
                    for z, (t, ev) in splits.items():
                        if ev:
                            records = evaluate(z, models, ev, fold, alphabet)
                            weights[z] = add_comparisons(t[:budget], records, alphabet)
                            held[z].extend(records)
                    fits.append(dict(fold=fold, budget=budget, weights=weights))
            summaries = panel[phase] = {}
            for z in LANGS if phase == "development" else ("hebrew", "arabic"):
                rows = held[z]
                eligible = {
                    w.meta.loc
                    for w in inv[c][z]
                    if (
                        part(w.meta.doc) == "dev"
                        if phase == "development"
                        else part(w.meta.doc) == "train" and w.meta.cue
                    )
                }
                if len(rows) != len(eligible) or {r["id"] for r in rows} != eligible:
                    raise ValueError("Missing or duplicate held-out observations")
                summaries[z] = summarize_panel(rows, z)
    failed = failures(panels)
    return dict(
        test="E",
        scope="Known-language controls. Weighting is retrospective.",
        target_performed=False,
        direct_control_passed=not failed,
        failed_or_unavailable=failed,
        inputs=stats,
        panels=panels,
    )
