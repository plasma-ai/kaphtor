"""Test R. Exact spelling enrichment under fixed adjacent-pair counts. Python 3.10+."""

import argparse
import hashlib
import json
import re
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import combinations
from pathlib import Path

RUNS = Path(__file__).resolve().parent / "runs"
INPUT = RUNS / "r-spelling-blocks.json"
RESULT = RUNS / "r-spelling-results.json"
SAMPLES = ("all", "boundary", "no_new_ZU", "both", "whole", "pilot", "no_TY2")
RULES = ("fixed", "variable")
PANELS = (
    "AkkLex",
    "AkkNames",
    "AlalakhNames",
    "CAD_OCR",
    "CDLI_Akk",
    "EbDA",
    "HPN",
    "LinearB",
    "NuziNames",
    "TLH_Akk",
    "TLH_Hat",
    "TLH_Hit",
    "TLH_Hur",
    "TLH_Luw",
)
SOURCES = PANELS + ("no_mergers", "CDLI_Ebla")
BITS = {name: 1 << i for i, name in enumerate(SOURCES)}
BITS["all"] = (1 << len(PANELS)) - 1


def atf_word(token):
    """Conservative CDLI subset. No damaged signs, switches or restorations."""
    if not re.fullmatch("[a-z0-9,-]+", token):
        return None
    token = token.replace("sz", "š").replace("s,", "ṣ").replace("t,", "ṭ").replace("h", "ḫ")
    series = {
        "P": "pbf",
        "T": "tṭ",
        "D": "d",
        "K": "kgḫx",
        "Q": "q",
        "S": "sšṣ",
        "Z": "z",
        "R": "rl",
        "M": "m",
        "N": "n",
        "W": "w",
        "J": "yj",
    }
    signs = []
    for raw in token.split("-"):
        slot = re.sub("[0-9]+$", "", raw)
        if slot in ("ia", "ie", "io", "iu"):
            slot = "y" + slot[-1]
        if len(slot) not in (1, 2) or slot[-1] not in "aeiou":
            return None
        c = slot[:-1]
        if c:
            c = next((k for k, s in series.items() if c in s), None)
            if not c:
                return None
        signs.append(c + slot[-1].upper())
    return "-".join(signs) if len(signs) == 3 else None


def cdli_forms(text):
    for line in text.splitlines():
        if "%" in line:
            continue
        # Mask paired foreign spans without joining the text on either side.
        for token in re.sub(r"_[^_]*_", "X", line).split()[1:]:
            word = atf_word(token)
            if word:
                yield word


def cdli(path):
    docs = set()
    forms = set()
    with path.open(encoding="utf-8") as source:
        for line in source:
            doc = json.loads(line)
            if (
                doc["provenience"] != "Ebla (mod. Tell Mardikh)"
                or doc["atf_language_code"] != "qeb"
            ):
                continue
            if doc["canonical_id"] in docs:
                raise ValueError("Repeated CDLI ID")
            docs.add(doc["canonical_id"])
            forms.update(cdli_forms(doc["transliteration"]))
    digest = hashlib.sha256("\n".join(sorted(forms)).encode()).hexdigest()
    return forms, {"documents": len(docs), "types": len(forms), "sha256": digest}


def histogram(edges, scores, fixed=False):
    """Count each binary table with the observed row and column sums once."""
    if len(set(edges)) != len(edges):
        raise ValueError("Duplicate observed type")
    if fixed:
        return {sum(scores[i][j] for i, j in edges): 1}
    rows = Counter(i for i, j in edges)
    cols = Counter(j for i, j in edges)
    order = sorted(rows, key=lambda i: (-rows[i], i))

    @lru_cache(None)
    def visit(index, left):
        if index == len(order):
            return {0: 1} if not any(left) else {}
        i = order[index]
        out = Counter()
        for sub in combinations([j for j, n in enumerate(left) if n], rows[i]):
            rest = list(left)
            for j in sub:
                rest[j] -= 1
            if max(rest, default=0) > len(order) - index - 1:
                continue
            added = sum(scores[i][j] for j in sub)
            for k, n in visit(index + 1, tuple(rest)).items():
                out[k + added] += n
        return out

    result = visit(0, tuple(cols[j] for j in range(len(scores[0]))))
    visit.cache_clear()
    return result


def tail(observed, hist):
    if hist.get(observed, 0) < 1:
        raise ValueError("Observation absent from null")
    return Fraction(sum(n for k, n in hist.items() if k >= observed), sum(hist.values()))


def holm(p):
    out = [None] * len(p)
    high = Fraction(0)
    for j, i in enumerate(sorted(range(len(p)), key=p.__getitem__)):
        high = max(high, min(Fraction(1), p[i] * (len(p) - j)))
        out[i] = high
    return out


def validate(data):
    if (
        data["version"] != 1
        or tuple(data["bits"]) != SOURCES
        or tuple(data["samples"]) != SAMPLES
        or set(data["blocks"]) != set(RULES)
    ):
        raise ValueError("Unexpected input format")
    for blocks in data["blocks"].values():
        seen = set()
        for b in blocks:
            key = b["middle"], b["fixed"]
            if key in seen or type(key[1]) is not bool:
                raise ValueError("Invalid block")
            seen.add(key)
            cells = b["cells"]
            w = len(cells[0])
            if (
                not w
                or any(len(row) != w for row in cells)
                or any(
                    type(m) is not int or not 0 <= m < 1 << len(SOURCES)
                    for row in cells
                    for m in row
                )
            ):
                raise ValueError("Invalid membership mask")
            observed = set()
            for i, j, s in b["edges"]:
                if (
                    not 0 <= i < len(cells)
                    or not 0 <= j < w
                    or (i, j) in observed
                    or not 0 < s < 1 << len(SAMPLES)
                    or not s & 1
                ):
                    raise ValueError("Invalid edge")
                observed.add((i, j))
            if {i for i, j in observed} != set(range(len(cells))) or {
                j for i, j in observed
            } != set(range(w)):
                raise ValueError("Unused axis")


def score(blocks, source, sample="all", against=None, omit=None):
    bit = 1 << SAMPLES.index(sample)
    a = BITS[source]
    b = BITS[against] if against else 0
    hist = {0: 1}
    observed = count = variable = 0
    for block in blocks:
        if block["middle"] == omit:
            continue
        edges = [(i, j) for i, j, m in block["edges"] if m & bit]
        if not edges:
            continue
        values = [[int(bool(x & a)) - int(bool(x & b)) for x in row] for row in block["cells"]]
        obs = sum(values[i][j] for i, j in edges)
        part = histogram(edges, values, block["fixed"])
        updated = Counter()
        for k, n in hist.items():
            for t, v in part.items():
                updated[k + t] += n * v
        hist = updated
        count += len(edges)
        observed += obs
        if len(part) > 1:
            variable += len(edges)
    p = tail(observed, hist)
    total = sum(hist.values())
    mean = Fraction(sum(k * v for k, v in hist.items()), total)
    return {
        "n": count,
        "in_score_varying_blocks": variable,
        "observed": observed,
        "expected": float(mean),
        "excess": float(observed - mean),
        "p": float(p),
        "tail_count": str(p * total),
        "tables": str(total),
        "histogram": {str(k): str(v) for k, v in sorted(hist.items())},
    }


def adjust(rows):
    keys = sorted(rows)
    ps = [Fraction(int(rows[k]["tail_count"]), int(rows[k]["tables"])) for k in keys]
    return {k: float(p) for k, p in zip(keys, holm(ps))}


def calculate(data):
    validate(data)
    screen, readings, paired = {}, {}, {}
    for rule, blocks in data["blocks"].items():
        for name in (*PANELS, "all"):
            screen[f"{rule}/{name}"] = score(blocks, name)
        for sample in SAMPLES[:-1]:
            readings[f"{rule}/{sample}"] = score(blocks, "EbDA", sample)
        for rival in PANELS:
            if rival != "EbDA":
                paired[f"{rule}/{rival}"] = score(blocks, "EbDA", against=rival)
    fixed = data["blocks"]["fixed"]
    checks = {
        "fixed/no_TY2": score(fixed, "EbDA", "no_TY2"),
        "fixed/no_DA": score(fixed, "EbDA", omit="DA"),
        "fixed/no_mergers": score(fixed, "no_mergers"),
        "fixed/CDLI_Ebla": score(fixed, "CDLI_Ebla"),
    }
    families = {"screen": screen, "readings": readings, "paired": paired, "checks": checks}
    combined = {}
    for family, results in families.items():
        for key, p in adjust(results).items():
            results[key]["adjusted"] = p
            if family != "readings" or not key.endswith("/all"):
                combined[f"{family}/{key}"] = results[key]
    return dict(**families, joint=adjust(combined))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check", action="store_true", help="verify every saved count, tail and correction"
    )
    parser.add_argument("--json", action="store_true", help="print the complete result JSON")
    parser.add_argument(
        "--cdli",
        type=Path,
        help="optionally check the CDLI projected vocabulary against an Ebla ATF JSONL export",
    )
    args = parser.parse_args()
    data = json.loads(INPUT.read_text(encoding="utf-8"))
    if args.cdli and cdli(args.cdli)[1] != data["cdli"]:
        parser.error("CDLI vocabulary differs from this edition")
    out = calculate(data)
    if args.check and out != json.loads(RESULT.read_text(encoding="utf-8")):
        parser.error("Results differ from the reference run")
    if args.json:
        print(json.dumps(out, sort_keys=True, indent=2))
        return
    for family in ("screen", "readings", "paired", "checks"):
        print(f"\n{family}   |   n    observed  expected   excess       p      Holm")
        for name, row in out[family].items():
            print(
                f"{name:24} {row['n']:3} {row['observed']:5} {row['expected']:9.3f} "
                f"{row['excess']:+8.3f} {row['p']:9.6f} {row['adjusted']:9.6f}"
            )
    print("\nJoint Holm, fixed Ebla", format(out["joint"]["screen/fixed/EbDA"], ".6f"))
    if args.check:
        print("All reference results verified.")


if __name__ == "__main__":
    main()
