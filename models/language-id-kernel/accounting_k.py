"""Retrospective Test K. Predict quantities from intact tablet entries.

Only editorial status uses the parallel transliteration during extraction. A
marker is an opaque Unicode group. Names are for the report, never predictors.
"""

import math
import random
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction

import fractions_k as k
from tools.views.counts import doc_id

RULES = ("sum", "opening_balance", "pair_sum", "difference", "count", "repeat")
DRAW_COUNT = 19999
SEED = 20261124


@dataclass(frozen=True)
class Entry:
    face: str
    line: int
    offset: int
    marker: str
    display: str
    amount: Fraction
    site: str
    hand: str

    @property
    def document(self):
        return doc_id(self.face)


def _rules(total, opening, a, b, count, unit):
    return total, 2 * opening - total, a + b, a - b, count * unit, b


def forecasts(prefix):
    """Use only prior amounts. No rule chooses its starting point from the target."""
    if len(prefix) < 2:
        raise ValueError("Two preceding amounts required")
    return _rules(sum(prefix), prefix[0], prefix[-2], prefix[-1], len(prefix), 1)


def _lines(raw, parallel):
    row = []
    for index, (w, label) in enumerate(zip(raw, parallel, strict=True)):
        if w == "\n":
            yield row
            row = []
        else:
            row.append((index, w, label))
    if row:
        yield row


def _read_line(line, fmap, erasures):
    """Parse one entry with a trailing amount. Unknown signs cannot contribute partial values."""
    clean = []
    for i, raw, note in line:
        if note.startswith("[[") and note.endswith("]]"):
            if erasures == "break":
                return "erasure", None
            if erasures == "omit":
                continue
            note = note[2:-2]
        if any(c in note for c in "[]?…≈") or any(0x1076B <= ord(c) <= 0x1076E for c in raw):
            return "uncertain", None
        if raw in ("𐄁", "", " "):
            continue
        clean.append((i, raw, note))
    if not clean:
        return ("cancelled" if line and all(x[2].startswith("[[") for x in line) else "empty"), None
    amount = None
    markers = []
    for i, raw, note in clean:
        if all(0x10600 <= ord(c) <= 0x1073F for c in raw):
            if amount is not None:
                return "interrupted", None
            markers.append((i, raw, note))
        elif all(0x10107 <= ord(c) <= 0x1012A or ord(c) in fmap for c in raw):
            value = k.parse_aegean_quantity(raw, fmap)
            if value is None:
                return "unknown", None
            amount = (amount or Fraction(0)) + value
        else:
            return "separator_or_unknown", None
    if not markers:
        return "no_marker", None
    if amount is None:
        return "header", markers
    return "amount", (*markers[-1], amount)


def parse(records, fmap, erasures="omit"):
    """Return maximal runs of consecutive numeric entries and an exclusion ledger."""
    if erasures not in {"omit", "read", "break"}:
        raise ValueError("Unknown erasure handling")
    runs = []
    mismatches = {}
    exclusions = defaultdict(list)
    cancelled = []
    headers = {}
    supports = Counter()
    for face, record in sorted(records.items()):
        raw, parallel = record["words"], record["transliteratedWords"]
        support = record["support"]
        supports[support] += 1
        if len(raw) != len(parallel):
            mismatches[face] = [len(raw), len(parallel)]
            continue
        if support != "Tablet":
            continue
        run = []
        header = None
        for number, line in enumerate(_lines(raw, parallel), 1):
            address = f"{face}:{number}"
            if any("[[" in item[2] for item in line):
                cancelled.append(address)
            status, data = _read_line(line, fmap, erasures)
            if status != "amount":
                exclusions[status].append(address)
                if status == "cancelled":
                    continue
                run = []
                header = data if status == "header" else None
                continue
            if not run:
                runs.append(run)
                if header:
                    headers[address] = [x[2] for x in header]
            run.append(Entry(face, number, *data, record["site"], record.get("scribe") or "unassigned"))
    return runs, dict(
        records=len(records),
        supports=dict(sorted(supports.items())),
        unaligned=mismatches,
        interruptions=dict(exclusions),
        erasure_rows=cancelled,
        headers=headers,
        numeric_entries=sum(map(len, runs)),
        runs=len(runs),
        eligible_runs=sum(len(r) >= 3 for r in runs),
    )


def inspect_runs(runs):
    """Keep the forecasts even for errors or unseen markers."""
    rows = []
    for run in runs:
        prefix = []
        for x in run:
            if len(prefix) >= 2:
                estimates = dict(zip(RULES, forecasts(prefix), strict=True))
                rows.append(
                    dict(
                        face=x.face,
                        document=x.document,
                        site=x.site,
                        hand=x.hand,
                        first_row=run[0].line,
                        row=x.line,
                        word_index=x.offset,
                        marker=x.marker,
                        display=x.display,
                        prefix=[str(v) for v in prefix],
                        observed=str(x.amount),
                        predictions={r: str(v) for r, v in estimates.items()},
                        matches=[r for r, v in estimates.items() if v == x.amount],
                    )
                )
            prefix.append(x.amount)
    return rows


def _support(rows, skip=()):
    hits = defaultdict(set)
    for row in rows:
        if row["document"] in skip:
            continue
        for rule in row["matches"]:
            hits[row["marker"], rule].add(row["document"])
    return hits


def holdout(rows, group):
    """Select the rule on other objects only. Tied or absent positive support abstains."""
    members = defaultdict(set)
    for row in rows:
        members[row[group]].add(row["document"])
    support = {g: _support(rows, docs) for g, docs in members.items()}
    for row in rows:
        hits = support[row[group]]
        scores = {r: len(hits.get((row["marker"], r), ())) for r in RULES}
        high = max(scores.values())
        best = [r for r, v in scores.items() if v == high and v > 0]
        choice = best[0] if len(best) == 1 else None
        row["without_" + group] = dict(
            rule=choice,
            training_objects=high,
            predicted=row["predictions"][choice] if choice else None,
            correct=choice in row["matches"] if choice else None,
        )


def rank(rows):
    hits = _support(rows)
    markers = defaultdict(list)
    for row in rows:
        markers[row["marker"]].append(row)
    out = []
    for marker, items in sorted(markers.items()):
        summary = dict(
            marker=marker,
            display=sorted({r["display"] for r in items}),
            opportunities=len(items),
            documents=len({r["document"] for r in items}),
            hits={rule: len(hits[marker, rule]) for rule in RULES},
        )
        for by in ("document", "hand"):
            predictions = [r["without_" + by] for r in items]
            summary["without_" + by] = dict(
                predicted=sum(p["rule"] is not None for p in predictions),
                correct=sum(p["correct"] is True for p in predictions),
            )
        out.append(summary)
    return sorted(out, key=lambda x: (-max(x["hits"].values()), x["marker"]))


def analyze(records, fmap, erasures="omit"):
    runs, audit = parse(records, fmap, erasures)
    rows = inspect_runs(runs)
    holdout(rows, "document")
    holdout(rows, "hand")
    audit.update(
        opportunities=len(rows), documents=len({r["document"] for r in rows}), markers=len({r["marker"] for r in rows})
    )
    return runs, dict(audit=audit, ranked=rank(rows), trials=rows)


def maxima(groups):
    """Maximize over all markers and all equations, counting each document once.

    Use integer ticks, with a common denominator for every exact input fraction.
    The last statistic excludes prefixes consisting solely of unit entries.
    """
    hits = defaultdict(set)
    nonunit = defaultdict(set)
    for document, labels, values, unit in groups:
        total = values[0] + values[1]
        ones = values[0] == values[1] == unit
        for i in range(2, len(values)):
            actual = values[i]
            a, b = values[i - 2], values[i - 1]
            candidates = _rules(total, values[0], a, b, i, unit)
            for j, prediction in enumerate(candidates):
                if actual == prediction:
                    hits[labels[i], j].add(document)
                    if j == 0 and not ones:
                        nonunit[labels[i]].add(document)
            total += actual
            ones = ones and actual == unit
    return (
        max(map(len, hits.values()), default=0),
        max((len(v) for (_, rule), v in hits.items() if rule == 0), default=0),
        max(map(len, nonunit.values()), default=0),
    )


def scan_nulls(runs, draws=DRAW_COUNT, seed=SEED):
    """Two conditional nulls. Recompute the complete scan statistic on every draw."""
    eligible = [run for run in runs if len(run) >= 3]
    if not eligible or draws <= 0:
        raise ValueError("No eligible runs or draws")
    groups = []
    strata = defaultdict(list)
    for i, run in enumerate(eligible):
        ticks = math.lcm(*(x.amount.denominator for x in run))
        groups.append((run[0].document, tuple(x.marker for x in run), tuple(int(x.amount * ticks) for x in run), ticks))
        strata[run[0].site, len(run)].append(i)
    mobile = [block for block in strata.values() if len({groups[i][1] for i in block}) > 1]
    observed = maxima(groups)
    tests = ("all_rules", "sum", "sum_without_unit_lists")
    out = dict(
        seed=seed,
        draws=draws,
        runs=len(groups),
        exchangeable_label_runs=sum(map(len, mobile)),
        exchangeable_label_strata=len(mobile),
        variable_amount_runs=sum(len(set(x[2])) > 1 for x in groups),
    )
    for mode in ("amounts_within_run", "labels_by_site_length"):
        rng = random.Random(seed)
        counts = [Counter() for _ in tests]
        for _ in range(draws):
            if mode == "amounts_within_run":
                trial = []
                for doc, labels, numbers, ticks in groups:
                    shuffled = list(numbers)
                    rng.shuffle(shuffled)
                    trial.append((doc, labels, shuffled, ticks))
            else:
                trial = groups.copy()
                for block in mobile:
                    sources = block.copy()
                    rng.shuffle(sources)
                    for i, source in zip(block, sources, strict=True):
                        doc, _, numbers, ticks = groups[i]
                        trial[i] = (doc, groups[source][1], numbers, ticks)
            for hist, value in zip(counts, maxima(trial), strict=True):
                hist[value] += 1
        out[mode] = {}
        for name, score, hist in zip(tests, observed, counts, strict=True):
            extreme = sum(n for x, n in hist.items() if x >= score)
            out[mode][name] = dict(
                observed=score,
                extreme=extreme,
                p=(1 + extreme) / (1 + draws),
                histogram={str(x): hist[x] for x in sorted(hist)},
            )
    return out


def run(records):
    """The role analysis reads no dictionaries and looks up no proposed meanings."""
    runs, main = analyze(records, k.CORAZZA_2021)
    report = dict(
        test="K",
        scope="Retrospective amount prediction. No language inference.",
        rules=list(RULES),
        primary=main,
        scan=scan_nulls(runs),
        sensitivities={},
    )
    report["exact_sum"] = {
        "labels_by_site_length": exact_label_tail(runs),
        "without_unit_prefixes": exact_label_tail(runs, omit_units=True),
        "also_match_hand": exact_label_tail(runs, by_hand=True),
    }
    for key, table, erased in [
        ("break_at_erasure", k.CORAZZA_2021, "break"),
        ("reinstate_erased", k.CORAZZA_2021, "read"),
        ("bennett", k.BENNETT_LEGACY, "omit"),
    ]:
        _, out = analyze(records, table, erased)
        report["sensitivities"][key] = dict(
            opportunities=out["audit"]["opportunities"],
            documents=out["audit"]["documents"],
            ranked=out["ranked"],
            matches=[r for r in out["trials"] if r["matches"]],
        )
    return report


def display(report):
    print("K · Accounting roles from held-out amounts (retrospective)")
    a = report["primary"]["audit"]
    print(f"{a['opportunities']} target amounts on {a['documents']} objects, {a['markers']} markers")
    for entry in report["primary"]["ranked"]:
        if max(entry["hits"].values()) == 0:
            continue
        rules = ", ".join(f"{r}={v}" for r, v in entry["hits"].items() if v)
        cv = entry["without_document"]
        print(
            f"{'/'.join(entry['display'])}: {rules} objects. Held out: {cv['correct']}/{cv['predicted']} predictions, "
            f"{entry['opportunities'] - cv['predicted']} abstentions"
        )
    print("Exact totals by site and length:", report["exact_sum"]["labels_by_site_length"])
    for mode in ("amounts_within_run", "labels_by_site_length"):
        print(mode, report["scan"][mode]["all_rules"])


def exact_label_tail(runs, *, omit_units=False, by_hand=False):
    """Exact maximum sum count when entire label vectors move by site and length.

    Only destinations containing a true sum matter. Assign distinct source runs
    to those destinations without replacement. Every partial assignment has
    the same number of completions. Prune markers that cannot attain the
    observed maximum even with replacement. Combine sets of (label, object)
    across strata, so multiple faces still contribute at most one vote.
    """
    from itertools import permutations

    strata = defaultdict(list)
    actual = defaultdict(set)
    for run in runs:
        if len(run) >= 3:
            strata[run[0].site, len(run), run[0].hand if by_hand else None].append(run)
    potential = defaultdict(set)
    tasks = []
    for group in strata.values():
        targets = []
        for run in group:
            slots = []
            for i in range(2, len(run)):
                prefix = [x.amount for x in run[:i]]
                if sum(prefix) != run[i].amount or (omit_units and all(v == 1 for v in prefix)):
                    continue
                slots.append(i)
                actual[run[i].marker].add(run[i].document)
                for source in group:
                    potential[source[i].marker].add(run[i].document)
            if slots:
                targets.append((run[0].document, slots))
        if targets:
            tasks.append((group, targets))
    observed = max(map(len, actual.values()), default=0)
    feasible = {marker for marker, docs in potential.items() if len(docs) >= observed}
    states = Counter({frozenset(): 1})
    total = 1
    for group, targets in tasks:
        counts = Counter()
        total *= math.perm(len(group), len(targets))
        for draw in permutations(group, len(targets)):
            hits = frozenset(
                (source[pos].marker, doc)
                for source, (doc, slots) in zip(draw, targets, strict=True)
                for pos in slots
                if source[pos].marker in feasible
            )
            counts[hits] += 1
        updated = Counter()
        for a, n in states.items():
            for b, m in counts.items():
                updated[a | b] += n * m
        states = updated
    if sum(states.values()) != total:
        raise ArithmeticError("Incomplete label assignments")
    extreme = sum(
        n for hits, n in states.items() if max(Counter(label for label, _ in hits).values(), default=0) >= observed
    )
    return dict(observed=observed, extreme=extreme, total=total, p=extreme / total, possible_winners=sorted(feasible))


def pair_margin(pairs, synsets, focus):
    """J's normalized score on K's historical three dictionaries and two assigned meanings."""
    import itertools

    import margin_j as j

    labels = [c for _, c in pairs]
    words = [tuple(k.a.keys(raw, k.a.load_signs())) for raw, _ in pairs]
    alphabet = k.aj.ad._alphabet()
    if len(set(labels)) != 2 or len(pairs) != 2 or any(not w or not set(w) <= set(alphabet) for w in words):
        raise ValueError("Expected two unambiguous accounting words and two distinct labels")
    arms = ("semitic", "greek", "sumerian")
    if set(synsets[labels[0]]) != set(arms) or any(not synsets[c].get(lang) for lang in arms for c in labels):
        raise ValueError("Expected K's three covered dictionaries")
    cache = {}

    def scores(forms, concepts):
        out = {lang: 0.0 for lang in arms}
        for form, c in zip(forms, concepts, strict=True):
            if (form, c) not in cache:
                cache[form, c] = {arm: j.score(form, synsets[c][arm], alphabet, 3, 6.0) for arm in arms}
            for lang in arms:
                out[lang] += cache[form, c][lang]
        return out

    def gap(totals):
        return totals[focus] - max(v for arm, v in totals.items() if arm != focus)

    totals = scores(words, labels)
    observed = gap(totals)
    series = k.aj.COMMON8_SERIES
    grids = []
    for perm in itertools.permutations(series):
        mapping = dict(zip(series, perm, strict=True))
        forms = [k.aj.ad.permute_word(w, mapping) for w in words]
        grids.append(gap(scores(forms, labels)))
    swapped = gap(scores(words, labels[::-1]))

    def tail(values):
        extreme = sum(v >= observed - 1e-10 for v in values)
        return dict(extreme=extreme, total=len(values), p=extreme / len(values))

    return dict(
        pairs=pairs,
        focus=focus,
        rival=max((arm for arm in arms if arm != focus), key=totals.get),
        scores=totals,
        margin_nats=observed,
        grid=tail(grids),
        meaning=tail([observed, swapped]),
        swapped_nats=swapped,
    )


def direct_margin():
    """Report a failed Linear B control instead of unconditionally scoring Linear A."""
    required = (
        k.aj.CONTACT_DIR / "hebrew_lexicon.jsonl",
        k.aj.CONTACT_DIR / "akkadian_lexicon.jsonl",
        k.aj.LSJ_GLOSSES,
        k.aj.SUMERIAN_LEX,
    )
    if not all(p.is_file() for p in required):
        raise ValueError("Incomplete shipped dictionaries for the K2 pair")
    synsets, _ = k.aj.extract_auto_synsets(k.r.load_tables(), k.lid.sign_keys(), max_per_concept=40)
    control = pair_margin(k.LB_ACCOUNTING_PAIR, synsets, "greek")
    passed = control["margin_nats"] > 0 and 20 * control["grid"]["extreme"] <= control["grid"]["total"]
    result = dict(
        test="K",
        scope="Retrospective. Meanings supplied. The pair has only two assignments.",
        beta=6,
        cap=40,
        grid=list(k.aj.COMMON8_SERIES),
        control=control,
        calibrated=passed,
        target_performed=False,
    )
    if not passed:
        result["reason"] = "Linear B did not pass the direct grid comparison"
    elif not k.SIGNATURE.is_file():
        result["reason"] = "Linear A disabled"
    else:
        result["linear_a"] = pair_margin(k.LA_ACCOUNTING_PAIR, synsets, "semitic")
        result["target_performed"] = True
    return result
