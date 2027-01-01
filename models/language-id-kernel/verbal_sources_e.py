"""Readers for known languages only. The input locations select three fixed source families."""

import csv
import hashlib
import itertools
import json
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

LANGS = ("hebrew", "arabic", "latin")
CONVS = ("plene", "omission")


def sha(s):
    return hashlib.sha256(s.encode("utf8")).hexdigest()


def part(doc):
    return ("reserved", "dev", "train", "train")[int(sha(doc)[:8], 16) % 4]


def paths(ane: Path, latina: Path):
    d = ane / "hebrew/derived"
    out = {
        "hebrew": d / "oshb_words.jsonl",
        "roots": d / "oshb_lemma_roots.jsonl",
        "arabic": ane / "quran/quran-morphology-mustafa0x.txt",
        "latin": latina / "LatInfLexi-forms.csv",
        "cells": latina / "LatInfLexi-cells.csv",
    }
    return out


def text_rows(path):
    with path.open(encoding="utf8") as stream:
        yield from stream


def he_role(s):
    m = re.fullmatch(r"([123])[mfc]([sp])", s)
    return m[1] + m[2] if m else ""


def ar_role(tags):
    opts = [x for x in tags if re.fullmatch("[123][MF]?[SP]", x)]
    return opts[0][0] + opts[0][-1].lower() if len(opts) == 1 else ""


@dataclass(frozen=True)
class Item:
    """A source analysis. family is used only for exclusions and weighting."""

    lang: str
    doc: str
    loc: str
    family: str
    lemma: str
    role: str
    cue: str
    cue_id: str
    suffix: bool
    form: str
    morph: str
    cue_kind: str = ""


def hebrew(p, tally):
    roots = {}
    for line in text_rows(p["roots"]):
        r = json.loads(line)
        if r["language"] == "heb" and r["root_consonantal"]:
            if r["lemma"] in roots and roots[r["lemma"]] != r["root_consonantal"]:
                raise ValueError("ambiguous Hebrew lemma " + r["lemma"])
            roots[r["lemma"]] = r["root_consonantal"]
    previous = None
    for line in text_rows(p["hebrew"]):
        row = json.loads(line)
        doc = row["reference"].rsplit(".", 1)[0]
        if part(doc) == "reserved":
            previous = None
            continue
        prev, previous = previous, row
        if not row["morphology"].startswith("H"):
            continue
        ms = row["morphology"][1:].split("/")
        verbs = [i for i, x in enumerate(ms) if x.startswith("V")]
        if not verbs:
            continue
        if len(verbs) != 1:
            tally["ambiguous_verb"] += 1
            continue
        i = verbs[0]
        code = ms[i]
        if len(code) < 3 or code[2] not in "pqiwhjv":
            tally["excluded_nonfinite_or_unknown"] += 1
            continue
        role = he_role(code[3:])
        if not role or len(ms) != len(row["surface_parts"]):
            tally["role_or_segment_unresolved"] += 1
            continue
        # OSHB commonly omits a lemma for the suffixed pronoun.
        ls = row["lemma_parts"]
        if i >= len(ls) or ls[i] not in roots:
            tally["no_indexed_root"] += 1
            continue
        cue = ""
        if prev and prev["reference"] == row["reference"] and prev["word_index"] + 1 == row["word_index"]:
            match = re.fullmatch("H(?:C/)?Pp([123][mfc][sp])", prev["morphology"])
            if match:
                cue = he_role(match[1])
        loc = row["id"] + "@" + row["reference"] + ":" + str(row["word_index"])
        yield Item(
            "hebrew",
            doc,
            loc,
            roots[ls[i]],
            ls[i],
            role,
            cue,
            prev["id"] if cue else "",
            i + 1 < len(ms),
            "".join(row["surface_parts"][i:]),
            row["morphology"],
            ("conjoined" if "/" in prev["morphology"] else "bare") if cue else "",
        )


def arabic(p, tally):
    def rows():
        for line in text_rows(p["arabic"]):
            if not line.strip() or line.startswith("#"):
                continue
            loc, s, pos, tags = line.rstrip().split("\t")
            if part("quran:" + loc.split(":")[0]) == "reserved":
                continue
            yield loc, s, pos, tags.split("|")

    last, cue, kind = "", "", ""
    for key, g in itertools.groupby(rows(), key=lambda x: x[0].rsplit(":", 1)[0]):
        chunks = list(g)
        chapter, verse, j = key.split(":")
        before = chapter + ":" + verse + ":" + str(int(j) - 1)
        prev = cue if before == last else ""
        prev_kind = kind if prev else ""
        last, cue, kind = key, "", ""
        end = chunks[-1][3]
        if "PRON" in end and "SUFF" not in end and all("PREF" in x[3] for x in chunks[:-1]):
            cue = ar_role(end)
            if cue:
                kind = (
                    "bare"
                    if len(chunks) == 1
                    else ("prepositional" if any(x[3][0] == "P" for x in chunks[:-1]) else "other_prefix")
                )
        idx = [i for i, r in enumerate(chunks) if r[2] == "V"]
        if not idx:
            continue
        if len(idx) != 1:
            tally["ambiguous_verb"] += 1
            continue
        i = idx[0]
        tags = chunks[i][3]
        root = [x[5:] for x in tags if x.startswith("ROOT:")]
        lemma = [x[4:] for x in tags if x.startswith("LEM:")]
        role = ar_role(tags)
        if (
            not role
            or len(root) != 1
            or not root[0]
            or len(lemma) != 1
            or not lemma[0]
            or not set(tags) & {"IMPV", "IMPF", "PERF"}
        ):
            tally["role_root_or_lemma_unresolved"] += 1
            continue
        yield Item(
            "arabic",
            "quran:" + chapter,
            chunks[i][0],
            root[0],
            lemma[0],
            role,
            prev,
            before if prev else "",
            i + 1 < len(chunks),
            "".join(x[1] for x in chunks[i:]),
            "|".join(tags),
            prev_kind,
        )


def latin(p, tally):
    with p["cells"].open(encoding="utf8", newline="") as f:
        cells = {}
        for r in csv.DictReader(f):
            vals = dict(x.split("=", 1) for x in r["ud"].split("|") if "=" in x)
            if (
                vals.get("VerbForm") == "Fin"
                and vals.get("Person") in ("1", "2", "3")
                and vals.get("Number") in ("Sing", "Plur")
            ):
                cells[r["cell_id"]] = vals["Person"] + vals["Number"][0].lower()
    with p["latin"].open(encoding="utf8", newline="") as f:
        for row in csv.DictReader(f):
            lemma = row["lexeme"]
            if part(lemma) == "reserved" or row["POS"] != "verb":
                continue
            if row["cell"] not in cells:
                tally["excluded_nonfinite_or_unknown"] += 1
                continue
            if not float(row["frequency"]) > 0:
                tally["no_positive_frequency"] += 1
                continue
            yield Item(
                "latin",
                lemma,
                row["form_id"],
                lemma,
                lemma,
                cells[row["cell"]],
                "",
                "",
                False,
                row["orth_form"],
                row["cell"],
            )


@dataclass(frozen=True)
class Word:
    meta: Item
    signs: tuple

    @property
    def fold(self):
        return int(sha("E-root|" + self.meta.lang + "|" + self.meta.family)[:8], 16) % 3

    @property
    def visible(self):
        return self.signs[:-1]


def load(p):
    import verbs_e as e

    signs, tables = e.lid.sign_keys(), e.r.load_tables()
    alphabet = tuple(sorted(s + v for s, v in signs))
    if len(set(alphabet)) != 59:
        raise ValueError("Unexpected secure alphabet")
    inventory = {c: {} for c in CONVS}
    tallies = {}
    for fn, reader in [(hebrew, e.ct.hebrew_segments), (arabic, e.lid.arabic_segments), (latin, e.lid.latin_segments)]:
        lang = fn.__name__
        counts = tallies[lang] = Counter()
        for c in CONVS:
            inventory[c][lang] = []
        seen = set()
        for t in fn(p, counts):
            if t.loc in seen or not t.family or part(t.doc) == "reserved" or t.lang != lang:
                raise ValueError("Duplicate or ineligible source ID " + t.loc)
            seen.add(t.loc)
            counts["finite_with_group"] += 1
            counts["with_trailing_segment"] += int(t.suffix)
            seg = reader(t.form)
            for c in CONVS:
                seq = e.r.word(seg, lang, tables, c) if seg else None
                w = e.lid.glide(seq, signs) if seq else None
                reason = (
                    "unrenderable" if not w or not e.lid.valid(w, signs) else ("short" if len(w) < 4 else "eligible")
                )
                counts[c + "_" + reason] += 1
                if reason == "eligible":
                    inventory[c][lang].append(Word(t, tuple(s + v for s, v in w)))

    return inventory, alphabet, tallies
