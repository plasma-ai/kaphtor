"""Test F, retrospective WINE audit. Print a JSON ledger without editing the signed inputs."""

import json
import math
from collections import Counter
from itertools import combinations
from pathlib import Path

import sensitivity_f_prime as f

LANGS = f.LANGS_5
REFERENCE = f.HERE / "runs/acrophony-f-mixture.json"
CLASSES = {
    "wine": "Wine or must sense in a lexicon or a proposed wine name in context",
    "qualifier": "Modifier used with wine in a cited phrase",
    "related": "Vine, fruit, service, container or indirect reference",
    "generic": "General description without verified use for wine here",
    "other": "Other beverage or no specific grape wine identification",
    "unverified": "Supplied form or beverage sense unresolved",
}

# Judgments about usage, keyed to exact project labels. The legacy list sometimes
# uses different spellings. Preserve every membership and the supplied wording.
REVIEW = {
    "semitic": {
        "yaynu": ("wine", "DULAT³ 954, yn", "Wine. The entry does not establish the model vowels."),
        "karānu": ("wine", "CAD K 202, karānu 1", "Akkadian wine."),
        "ḥamru": ("wine", "DULAT³ 390, ḫmr, KTU 1.3 I 16 and 1.23:6",
                  "Wine. Sparkling is uncertain. Compare NW Semitic ḥmr. Ugaritic ḫ and project ḥ differ."),
        "tīrōšu": ("wine", "HALOT תירוש 10146, DULAT³ 867, trṯ",
                   "Hebrew must or new wine. The Ugaritic parallel is trṯ."),
        "ṭābu": ("qualifier", "DULAT³ 873, ṭb, KTU 4.213:1–2",
                 "Ugaritic yn ṭb contrasts with yn d l ṭb. The vowels are supplied."),
        "misku": ("wine", "DULAT³ 575, msk, KTU 1.19 IV 61",
                  "Mixed wine or drink parallel to yn. A vessel interpretation is also possible."),
        "raqḥu": ("qualifier", "OSHB Song 8:2, יין הרקח",
                  "Spiced wine. A nominal modifier in later Hebrew."),
        "kadu": ("related", "DULAT³ 424, kd I, KTU 1.91 I 27", "Jar in kd yn, a container."),
    },
    "greek": {
        "woinos": ("wine", "DMic II 443, wo-no, PY Vn 20.2", "Mycenaean wine."),
        "methu": ("wine", "LSJ μέθυ, Il. 9.469 and Od. 4.746", "Homeric wine."),
        "dereuko": ("wine", "DMic I, de-re-u-ko, KN Uc 160[+]8032.4",
                    "Damaged Mycenaean entry by VIN. Sweet new wine is an interpretation."),
        "eruthros": ("qualifier", "LSJ οἶνος, Od. 5.165 and 9.163",
                     "Homeric ἐρυθρός with wine. Mycenaean e-ru-ta-ra at MY Ge 603.1 concerns ka-na-ko."),
        "nektar": ("wine", "LSJ νέκταρ, Call. Fr. 115 and Nic. Al. 44",
                   "Later wine sense. The Homeric comparison in Od. 9.359 alone would be insufficient."),
        "oxos": ("wine", "LSJ ὄξος I, Ar. Ach. 35", "Classical poor wine. Also vinegar."),
        "gleukos": ("wine", "LSJ γλεῦκος, Arist. Mete. 380b32", "Classical must."),
        "deuka": ("unverified", "Compare DMic I, de-re-u-ko, KN Uc 160[+]8032.4",
                  "The supplied deuka is a compression of the same damaged witness cited for dereuko."),
    },
    "anatolian": {
        "wiyana": ("wine", "Kloekhorst EDHIL 1012, KBo 6.26 i 18",
                   "Hittite wine under u̯ii̯an-."),
        "maddu": ("wine", "Melchert CLL 144, KBo VII 68 ii 10", "Cuneiform Luwian wine."),
        "walḫi": ("other", "CHD L–N 193 §6′, KBo 13.114 ii 16–18",
                  "A drink listed separately from GEŠTIN and beer."),
        "tawal": ("other", "CHD L–N 193 §6′, KBo 13.114 ii 16–18",
                  "A drink listed separately from GEŠTIN and beer."),
        "mitgaima": ("generic", "Melchert CLL 148, mitgaima/i-, CHD L–N 305–306",
                     "Sweet. The syllabic evidence there concerns bread. The reading of GEŠTIN KU₇ is unresolved."),
        "išpanduzzi": ("related", "Puhvel HED 1–2, 437, KUB II 13 IV 9–11",
                       "Wine libation. The term concerns the offering or vessel."),
        "marnuwan": ("other", "Kloekhorst EDHIL 561, marnuu̯ant-", "A kind of beer."),
        "walhi": ("other", "CHD L–N 193 §6′, KBo 13.114 ii 16–18",
                  "Legacy spelling for walḫi. Listed separately from wine."),
    },
    "hurrian": {
        "tuli": ("related", "Richter BGH 467, (GIŠ.)tuli", "Grapevine or vineyard."),
        "ḥaluli": ("related", "Richter BGH 122, ḥaluli",
                   "Fruit, possibly grape. The wine comparison there is Urartian."),
        "šuḫi": ("generic", "Richter BGH 403, šuḫi [Ug]",
                 "New, compared with [GI]BIL and Akkadian eššu. Vintage is inferred."),
        "niri": ("generic", "Richter BGH 276, niri I", "Good. No wine phrase located."),
        "timeri": ("generic", "Richter BGH 459, tima/eri I", "Dark. No wine phrase located."),
        "šeḫali": ("generic", "Richter BGH 368–369, še/iḫali", "Pure, including ritual purity."),
        "taršu": ("unverified", "Legacy list, no locator. Richter BGH search inconclusive.",
                  "Beverage gloss unconfirmed."),
        "šiye": ("related", "Compare Richter BGH 366, šie/a, Campbell 2015, 58 ex. 4.40 n. 103",
                 "Water. Campbell interprets good water in a libation as a euphemism for wine."),
        "kuri": ("unverified", "Compare Richter BGH 227, kuri",
                 "A possible homonym means anger. The drink gloss lacks a locator."),
        "madi": ("unverified", "Compare Richter BGH 248, madi",
                 "A possible homonym concerns understanding. The drink gloss lacks a locator."),
    },
    "egyptian": {
        "jrp": ("wine", "TLA 29740, ORAEC oraec6-s27", "Wine."),
        "šdḥ": ("wine", "TLA 158910, ORAEC oraec9-s89", "Shedeh, glossed as wine. Color unresolved."),
        "wnšt": ("wine", "TLA 47060, wnš.t", "Wine lemma. No sentence in the local ORAEC sample."),
        "bnjt": ("other", "TLA 55990, bnr.t, ORAEC oraec2145-s5", "Date wine. Different fruit."),
        "nḏm": ("qualifier", "TLA 91410, ORAEC oraec569-s17 and oraec102-s20",
                "Sweet in jrp nḏm. The supplied 500020 identifies the verb. The parallel is counted once."),
        "dšr": ("generic", "TLA 180690, ORAEC oraec7-s129",
                "Be red. A translation of šdḥ as red wine would not attest this word with wine."),
    },
}

SCOPES = {
    "original": set(CLASSES),
    "omit_generic": set(CLASSES) - {"generic"},
    "related": {"wine", "qualifier", "related"},
    "documented": {"wine", "qualifier"},
    "names": {"wine"},
    "qualifiers": {"qualifier"},
}
# Independent of the historical inventories. A single contested witness,
# with mutually exclusive encodings. Never optimize its vowel against the data.
PROBES = {
    "campbell": ("šōvali", "šovali"),
    "spelling": ("[š]u-u-wa-li-iš", "šuwali"),
}


def inventory(synsets, tables):
    raw = synsets["domains"]["WINE"]["languages"]
    legacy = f.af.COMMODITY_SYNSETS["WINE"]
    initials = f.af.build_acrophones(tables)["WINE"]
    if set(raw) != set(LANGS) or set(legacy) != set(LANGS) - {"egyptian"}:
        raise ValueError("Check the WINE language inventories")
    rows = []

    def append(version, lang, index, word, sign, gloss, source):
        category, locator, note = REVIEW[lang][word]
        if category not in CLASSES or not locator or not note:
            raise ValueError(f"Incomplete review for {word}")
        rows.append({"id": f"{version}/WINE/{lang}/{index}", "list": version, "language": lang,
                     "headword": word, "initial": sign, "supplied_gloss": gloss, "supplied_source": source,
                     "class": category, "locator": locator, "assessment": note})

    for lang in LANGS:
        expected = {e["headword"] for e in raw[lang]} | {x[0] for x in legacy.get(lang, [])}
        if set(REVIEW[lang]) != expected:
            raise ValueError(f"Review inventory drift for {lang}")
        for i, e in enumerate(raw[lang], 1):
            sign = "".join(e["rendered_acrophone"]).upper()
            if sign != e["rendered_acrophone_sign"]:
                raise ValueError(f"Check initial for {e['headword']}")
            append("expanded", lang, i, e["headword"], sign, e["gloss"], e["source"])
        if lang in legacy:
            for i, ((word, _, note), key) in enumerate(zip(legacy[lang], initials[lang], strict=True), 1):
                append("legacy", lang, i, word, "".join(key).upper(), note, None)
    if Counter(r["list"] for r in rows) != {"expanded": 30, "legacy": 16}:
        raise ValueError("Check WINE list sizes")
    return rows

def samples(signs, reference):
    tiers = reference["linear_a"]
    items = (f.TIER_0_BASE_10 + f.TIER_1_CORE4_STRICT + f.TIER_2_CORE4_COMPOUND_NEW
             + f.TIER_3_NEW_DOMAINS_DEDUP_10 + f.adjacent_wine()[0])
    by_label = {item[2]: item for item in items}
    if len(items) != len(by_label):
        raise ValueError("Ambiguous F sample labels")
    parsed = {}
    for n, tier in ((29, "F2_ALL_ULTRA_29"), (31, "F2_LIGATURES_AND_SIGNS_31")):
        rows = [by_label[label] for label in tiers[tier]["items"]]
        group = [(tuple(f.parse_item_keys(a, signs)), d, label) for a, d, label in rows]
        if len(group) != n or len({(k, d) for k, d, _ in group}) != n:
            raise ValueError("Check the commodity and sign predictions")
        parsed[str(n)] = group
        parsed[f"{n}_no_oil"] = [r for r in group if r[1] != "OIL"]
        parsed[f"{n}_wine"] = [r for r in group if r[1] == "WINE"]
    if parsed["31"][:29] != parsed["29"] or [r[2] for r in parsed["31"][29:]] != ["ME-VIN", "VIN-SU"]:
        raise ValueError("Check the Zakros additions")
    for _, _, omit in parsed["31_wine"]:
        parsed[f"no_oil_drop_{omit}"] = [r for r in parsed["31_no_oil"] if r[2] != omit]
    return parsed


def compare(scores):
    """Fitted gains over uniform. Undefined five-way contrast when any list is empty."""
    if set(scores) != set(LANGS) or any(x is None for x in scores.values()):
        return None
    gains = {lang: s["gain"] for lang, s in scores.items()}
    first, second = sorted(LANGS, key=gains.get, reverse=True)[:2]
    gap = gains[first] - gains[second]
    return {"winner": first if gap > 1e-9 else None, "lead": gap,
            "best_rival": max((x for x in LANGS if x != "semitic"), key=gains.get),
            "semitic_margin": gains["semitic"] - max(gains[x] for x in LANGS if x != "semitic")}


def bounds(gains):
    """Sharp range across the product of all independent equal-size subset choices."""
    rivals = [gains[lang] for lang in LANGS if lang != "semitic"]
    return [min(gains["semitic"]) - max(map(max, rivals)),
            max(gains["semitic"]) - max(map(min, rivals))]


def balanced(initials, score, groups):
    k = min(map(len, initials.values()))
    if not k:
        return None
    choices = {lang: [score(lang, part) for part in combinations(values, k)]
               for lang, values in initials.items()}
    ranges = {}
    for group in groups:
        gains = {lang: [s[group]["gain"] for s in subsets] for lang, subsets in choices.items()}
        ranges[group] = bounds(gains)
    return {"initials_per_language": k, "combinations": math.prod(map(len, choices.values())),
            "semitic_margin_range": ranges}


def run(reference):
    if reference["mode"] != "retrospective" or reference["promotion_allowed"] is not False:
        raise ValueError("The WINE audit is retrospective only")
    if not f.SIGNATURE.is_file() or reference["beta"] != 6 or reference["linear_b"]["all"]["winner"] != "greek":
        raise ValueError("Check the F mixture controls")
    for name, digest in reference["input_sha256"].items():
        if f._sha256(f.HERE / name) != digest:
            raise ValueError(f"Changed mixture input {name}")
    synsets = json.loads(f.SYNSETS_PATH.read_text(encoding="utf-8"))
    lb = synsets["linear_b_calibration_gate"]["items"]
    if len(lb) != 18 or any(x["domain"] == "WINE" for x in lb):
        raise ValueError("Reassess wine calibration")
    tables, signs = f.cr.load_tables(), f.ca.load_signs()
    keys = sorted({k for k in signs.values() if isinstance(k, tuple) and len(k) == 2})
    if len(keys) != 59:
        raise ValueError("Check the CV inventory")
    st = f.build_steelman_tables(synsets, tables)
    rows = inventory(synsets, tables)
    beta = reference["beta"]
    lp, _, pairs = f.precompute_logp_tables(st, keys, beta=beta)
    groups = samples(signs, reference)

    def fit(lang, group, single):
        ratios = [f.score_items_fast([row], lang, single, pairs, beta=beta) + len(row[0]) * math.log(59)
                  for row in group]
        gain, share = f.fit_mixture(ratios)
        return {"fixed_gain": math.fsum(ratios), "gain": gain, "share": share}

    controls = {}
    for group in ("31", "31_no_oil"):
        kept = [row for row in groups[group] if row[1] != "WINE"]
        scores = {lang: fit(lang, kept, lp) for lang in LANGS}
        controls[group] = {"n": len(kept), "scores": scores, "comparison": compare(scores)}
    if controls["31"]["scores"] != reference["linear_a"]["F2_ALL_ULTRA_29"]["drop"]["WINE"]["scores"]:
        raise ValueError("Non-wine scores changed")

    # Predicted initials such as JU can lie outside the 59 observable keys.
    # Retain the renderer's actual tuple. Only observations pass through ca.keys.
    rendered = {"".join(c["acro"]).upper(): c["acro"] for arm in st["WINE"].values() for c in arm}
    cache = {}

    def score(lang, initials):
        key = (lang, initials)
        if key not in cache:
            # Only WINE probabilities change. All eight predictions have length one.
            candidates = [{"acro": rendered[sign]} for sign in initials]
            wine = {**st["WINE"], lang: candidates}
            partial, _, _ = f.precompute_logp_tables({"WINE": wine}, keys, beta=beta)
            single = {**lp, **partial}
            cache[key] = {name: fit(lang, group, single) for name, group in groups.items()}
            cache[key]["wine_probability"] = {
                label: math.exp(single["WINE"][lang][ks[0]]) for ks, _, label in groups["31_wine"]
            }
        return cache[key]

    def evaluate(classes, probe=None):
        initials = {}
        for lang in LANGS:
            selected = {r["initial"] for r in rows if r["list"] == "expanded" and
                        r["language"] == lang and r["class"] in classes}
            if probe is not None and lang == "hurrian":
                selected.add(probe)
            initials[lang] = sorted(selected)
        scores = {lang: score(lang, tuple(values)) if values else None for lang, values in initials.items()}
        return {"initials": initials, "missing": [lang for lang in LANGS if not initials[lang]],
                "scores": scores, "comparisons": {
                    name: compare({lang: s[name] if s else None for lang, s in scores.items()})
                    for name in groups},
                "matched": balanced(initials, score, groups)}

    results = {name: evaluate(classes) for name, classes in SCOPES.items()}
    for n, tier in (("29", "F2_ALL_ULTRA_29"), ("31", "F2_LIGATURES_AND_SIGNS_31")):
        baseline = reference["linear_a"][tier]
        for group, old in ((n, baseline["all"]), (n + "_no_oil", baseline["drop"]["OIL"])):
            if {lang: s[group] for lang, s in results["original"]["scores"].items()} != old["scores"]:
                raise ValueError(f"Failed to reproduce the original {group} fit")

    probes = {}
    for name, (form, segments) in PROBES.items():
        key = f.cr.word(tuple(segments), f.ARM_MAP["hurrian"], tables, "plene")[0]
        initial = "".join(key).upper()
        rendered[initial] = key
        probes[name] = {"source_form": form, "model_segments": list(segments), "initial": initial,
                        "result": evaluate(SCOPES["documented"], initial)}
    return {
        "mode": "retrospective", "promotion_allowed": False, "domain": "WINE",
        "source": "runs/acrophony-f-mixture.json", "reference_sha256": f._sha256(REFERENCE),
        "script_sha256": f._sha256(Path(__file__)), "linear_b_n": len(lb), "linear_b_wine": 0,
        "classes": CLASSES, "inventory": rows, "samples": {k: [r[2] for r in v] for k, v in groups.items()},
        "scopes": {k: sorted(v) for k, v in SCOPES.items()}, "results": results, "omit_wine": controls,
        "probe_source": "Campbell 2015 p. 142 ex. 6.72 nn. 148–149, ChS 1/4 7 ii 18′′. Compare Richter BGH 416.",
        "probe_policy": "One disputed witness outside both lists. Alternative encodings, never combined.",
        "probes": probes,
    }


if __name__ == "__main__":
    archived = json.loads(REFERENCE.read_text(encoding="utf-8"))
    if f.run_all(mixture_only=True) != archived:
        raise ValueError("First reconcile the live F calibration and archived mixture")
    print(json.dumps(run(archived), ensure_ascii=False, indent=2))
