"""Test J. Automated dictionary audit of contextually assigned meanings.

The original commands average edit similarities over automatically selected forms.
--direct-margin normalizes each candidate over legal outputs, compares dictionaries
on identical words and reselects the strongest competitor on each reassignment.
The labels, extraction rules and choice of lexica remain research decisions.

Attribution: di Mino
"""
from __future__ import annotations

import argparse
import bisect
import itertools
import json
import math
import os
import random
import re
import sys
import unicodedata
from collections import Counter
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))
sys.path.insert(0, str(HERE / "render"))
import anchors_d as ad  # noqa: E402
import c_align as a     # noqa: E402
import c_render as r    # noqa: E402
import lid              # noqa: E402

SIGNATURE = HERE / "SIGNATURE.txt"
CONTACT_DIR = Path(
    os.environ.get("KAPHTOR_CONTACT_DIR", str(REPO_ROOT / "data/contact"))
)
LSJ_GLOSSES = Path(
    os.environ.get("KAPHTOR_LSJ_GLOSSES_JSONL", str(REPO_ROOT / "data/share-alike/greek/lsj_glosses.jsonl"))
)
SUMERIAN_LEX = Path(
    os.environ.get(
        "KAPHTOR_SUMERIAN_LEXICON_JSONL",
        str(REPO_ROOT / "data/share-alike/cuneiform/sumerian_epsd2_lexicon.jsonl"),
    )
)
BA_SEMITIC_LEX = Path(
    os.environ.get(
        "KAPHTOR_BA_SEMITIC_LEXICON_JSONL",
        str(REPO_ROOT / "data/share-alike/oracc-ba-semitic/ba_semitic_admin_lexicon.jsonl"),
    )
)
HURRO_URARTIAN_LEX = Path(
    os.environ.get(
        "KAPHTOR_HURRO_URARTIAN_JSONL",
        str(REPO_ROOT / "data/share-alike/oracc-hurro-urartian/hurro_urartian_oracc_glossary.jsonl"),
    )
)
STURTEVANT_LEX = Path(
    os.environ.get(
        "KAPHTOR_STURTEVANT_JSONL",
        str(REPO_ROOT / "data/ane/hittite-open-lexicon/sturtevant_1936_glossary.jsonl"),
    )
)
TLHDIG_LEMMAS = Path(
    os.environ.get(
        "KAPHTOR_TLHDIG_LEMMAS_JSONL",
        str(REPO_ROOT / "data/ane/hittite-open-lexicon/tlhdig_lemmas.jsonl"),
    )
)
IECOR_ANATOLIAN = Path(
    os.environ.get(
        "KAPHTOR_IECOR_ANATOLIAN_JSON",
        str(REPO_ROOT / "data/ane/anatolian-lexica/iecor_anatolian.json"),
    )
)
ANATOLIAN_EMOTIONS = Path(
    os.environ.get(
        "KAPHTOR_ANATOLIAN_EMOTIONS_JSON",
        str(REPO_ROOT / "data/ane/anatolian-lexica/anatolian_emotions.json"),
    )
)
WIKTIONARY_EGYPTIAN = Path(
    os.environ.get(
        "KAPHTOR_WIKTIONARY_EGYPTIAN_JSONL",
        str(REPO_ROOT / "data/share-alike/wiktionary-egyptian/wiktionary_egyptian.jsonl"),
    )
)
# Optional non-shipped local sensitivity override: Huehnergard (2012) vocalized Ugaritic glossary JSONL
HUEHNERGARD_GLOSSARY = Path(_h) if (_h := os.environ.get("KAPHTOR_HUEHNERGARD_GLOSSARY_JSONL", "")) else None
CONSONANT_SERIES = ("D", "J", "K", "M", "N", "P", "Q", "R", "S", "T", "W", "Z")
# Frequency-matched core 8 consonant series (freezes sparse {J, W, Q, Z} to prevent
# uniform 12! markedness inflation when anchor lists omit rare series).
COMMON8_SERIES = ("D", "K", "M", "N", "P", "R", "S", "T")
Word = tuple[tuple[str, str], ...]

# Pure English (+ German for TLHdig Anatolian) concept regexes applied identically to every dictionary's `meaning` field.
CONCEPT_PATTERNS: dict[str, re.Pattern] = {
    "TOTAL": re.compile(r"\b(total|all|whole|entirety|sum|altogether|so much|so many|gesamt|summe|alle)\b", re.I),
    "DEFICIT": re.compile(r"\b(deficit|owe|owed|debt|missing|shortfall|lack|lacking|schuld|mangel|fehlbetrag)\b", re.I),
    "BOWL": re.compile(r"\b(bowl|basin|dish|cup|goblet|chalice|schale|becken|becher|napf)\b", re.I),
    "JAR": re.compile(r"\b(jar|pitcher|amphora|jug|flask|vessel|pot|urn|krug|gefäß|topf|flasche)\b", re.I),
    "WHEAT": re.compile(r"\b(wheat|emmer|grain|barley|corn|cereal|spelt|weizen|gerste|getreide|korn)\b", re.I),
    "TRIPOD": re.compile(r"\b(tripod|three-footed|cauldron|dreifuß|kessel)\b", re.I),
    "SWORD": re.compile(r"\b(sword|dagger|blade|schwert|dolch|klinge)\b", re.I),
    "WOOL": re.compile(r"\b(wool|fleece|cloth|linen|garment|textile|fabric|weave|wolle|tuch|leinen|gewand)\b", re.I),
    "OIL": re.compile(r"\b(oil|olive|fat|unguent|salve|grease|anoint|öl|salbe|fett)\b", re.I),
    "WINE": re.compile(r"\b(wine|must|vineyard|grape|raisin|vine|wein|most|traube)\b", re.I),
}

# Hardened concept regexes adding a single ship-free merged VESSEL concept (BOWL ∪ JAR without nautical 'vessel')
HARDENED_CONCEPT_PATTERNS: dict[str, re.Pattern] = {
    **CONCEPT_PATTERNS,
    "VESSEL": re.compile(
        r"\b(bowl|basin|dish|cup|goblet|chalice|jar|pitcher|amphora|jug|flask|pot|urn|"
        r"schale|becken|becher|napf|krug|gefäß|topf|flasche)\b",
        re.I,
    ),
}

# Zero-curation commodity-qualifier regexes for Kernel F ligature acrophony audit
LIGATURE_PATTERNS: dict[str, re.Pattern] = {
    "OIL": re.compile(r"\b(oil|olive|anoint|anointing|unguent|salve|fragrant|aromatic|scented|sage|rose|honey|libation|good|fine|pure|öl|salböl)\b", re.I),
    "GRAIN": re.compile(r"\b(grain|wheat|emmer|barley|flour|seed|meal|cereal|spelt|threshed|weizen|gerste|getreide|mehl)\b", re.I),
    "WINE": re.compile(r"\b(wine|must|spiced|fermented|sweet|vintage|wein|most)\b", re.I),
    "TEXTILE": re.compile(r"\b(cloth|linen|garment|wool|fabric|textile|tunic|robe|woven|folded|tuch|leinen|gewand|wolle)\b", re.I),
}

LB_LIGATURES: list[tuple[str, str]] = [
    ("PA", "OIL"), ("WE", "OIL"), ("A", "OIL"),
    ("PE", "GRAIN"), ("TE", "TEXTILE"), ("PU", "TEXTILE"),
]

LA_LIGATURES: list[tuple[str, str]] = [
    ("KU", "GRAIN"), ("PA", "GRAIN"), ("QE", "GRAIN"),
    ("KI", "OIL"), ("MI", "OIL"), ("DI", "OIL"), ("TA", "OIL"), ("NE", "OIL"), ("RI", "OIL"),
    ("RA", "WINE"),
]

# Linear B calibration anchors (strictly pre-linguistic meanings)
LB_ANCHORS: list[tuple[str, str]] = [
    ("TO-SO", "TOTAL"),
    ("O-PE-RO", "DEFICIT"),
    ("TI-RI-PO", "TRIPOD"),
    ("A-PI-PO-RE-WE", "JAR"),
    ("PA-KA-NA", "SWORD"),
    ("SI-TO", "WHEAT"),
]

# Expanded Linear B calibration anchors (n=9: adds DI-PA, WO-NO, E-RA-WO)
LB_ANCHORS_EXT9: list[tuple[str, str]] = LB_ANCHORS + [
    ("DI-PA", "BOWL"),
    ("WO-NO", "WINE"),
    ("E-RA-WO", "OIL"),
]

# Linear A post-registration baseline (n=8: 6 shared with signed Kernel D plus PO-TO-KU-RO and KA-PA;
# KA-PA has zero vessel pictograms and is quarantined from the hardened LA_VESSEL_CLEAN_* tiers below)
LA_ANCHORS: list[tuple[str, str]] = [
    ("KU-RO", "TOTAL"),
    ("KI-RO", "DEFICIT"),
    ("PO-TO-KU-RO", "TOTAL"),
    ("A-KA-NU", "BOWL"),
    ("KA-PA", "BOWL"),
    ("SU-PU", "JAR"),
    ("KA-DI", "JAR"),
    ("KU-NI-SU", "WHEAT"),
]

# Deduplicated baseline (n=7: drops PO-TO-KU-RO so KU-RO is never double-counted)
LA_DEDUP_7: list[tuple[str, str]] = [x for x in LA_ANCHORS if x[0] != "PO-TO-KU-RO"]

# Tier 1a — Purest strict-LB pictographic + arithmetic inventory (n=9, deduplicated):
# 100% strict signs-a5-proposed.json (zero PA3 folding, zero PA-RA header inference, zero MA+RU monogram);
# adds PA-TA-QE (HT 31 *402-VS drawing) and DA-RO-PA (HT 38 *403-VS drawing, UNTRANSLATED blind inclusion).
LA_DEDUP_9: list[tuple[str, str]] = LA_DEDUP_7 + [
    ("PA-TA-QE", "BOWL"),
    ("DA-RO-PA", "JAR"),
]

# Tier 1b — Strict-LB extended with Kernel D's PA-RA (HT 128a header) & MA+RU (A558/LANA wool monogram) (n=11):
# Note: MA+RU is a ligatured wool monogram (distinct from HT 117a syllabic PN MA-RU), and PA-RA is a tablet
# heading above GRA entries rather than a ligature; all four additions are K-series-free.
LA_DEDUP_11: list[tuple[str, str]] = LA_DEDUP_9 + [
    ("PA-RA", "WHEAT"),
    ("MA-RU", "WOOL"),
]

# Tier 2a — Full HT 31 + HT 38 literal vessel drawings + arithmetic + KU-NI-SU (n=12, deduplicated):
# Sensitivity tier folding GORILA doublet AB 56 (PA3 -> PA, kept opaque in signs-a5-proposed.json §15 ruling 3)
# on HT 31's three literal vessel drawings (QA-PA3, KA-RO-PA3, SU-PA3-RA); excludes PA-RA & MA+RU.
LA_DEDUP_12: list[tuple[str, str]] = LA_DEDUP_9 + [
    ("QA-PA₃", "BOWL"),
    ("KA-RO-PA₃", "JAR"),
    ("SU-PA₃-RA", "BOWL"),
]

# Tier 2b — Full extended sensitivity tier (n=14: Tier 1b + HT 31 PA3 doublet vessel drawings).
LA_DEDUP_14: list[tuple[str, str]] = LA_DEDUP_11 + [
    ("QA-PA₃", "BOWL"),
    ("KA-RO-PA₃", "JAR"),
    ("SU-PA₃-RA", "BOWL"),
]

# Strictly K-series-free subset of Tier 1b (n=5: tests consonant-grid p_perm survival without K-series signs)
LA_DROPK_5: list[tuple[str, str]] = [
    ("SU-PU", "JAR"),
    ("PA-TA-QE", "BOWL"),
    ("DA-RO-PA", "JAR"),
    ("PA-RA", "WHEAT"),
    ("MA-RU", "WOOL"),
]

# Hardened replication tiers (2026-12-17):
#   * Quarantine KA-PA (zero vessel pictograms; already excluded from clean tiers in Test D').
#   * Collapse BOWL/JAR into a single ship-free VESSEL concept (eliminating bowl-vs-jar sub-typing
#     and nautical 'vessel, ship' false positives).
LB_VESSEL_EXT9: list[tuple[str, str]] = [
    (w, "VESSEL" if c in ("BOWL", "JAR") else c) for w, c in LB_ANCHORS_EXT9
]
LA_VESSEL_CLEAN_8: list[tuple[str, str]] = [
    (w, "VESSEL" if c in ("BOWL", "JAR") else c) for w, c in LA_DEDUP_9 if w != "KA-PA"
]
LA_VESSEL_CLEAN_7: list[tuple[str, str]] = [
    (w, "VESSEL" if c in ("BOWL", "JAR") else c) for w, c in LA_DEDUP_9 if w not in ("KA-PA", "KA-DI")
]
LA_VESSEL_CLEAN_10: list[tuple[str, str]] = [
    (w, "VESSEL" if c in ("BOWL", "JAR") else c) for w, c in LA_DEDUP_12 if w not in ("KA-PA", "KA-DI")
]


def _normalize_doublet(word: str) -> str:
    """Fold GORILA doublet AB 56 (PA3 -> PA) for Tier 2 sensitivity runs only (opaque in signs-a5-proposed.json)."""
    return word.replace("₃", "")


def _vocalize_egyptian(raw: str) -> list[str] | None:
    """Map consonantal Middle Egyptian transliteration into CV segments via neutral schwa insertion."""
    s = raw.lower().strip()
    if not s or len(s) < 2:
        return None
    segs: list[str] = []
    for ch in s:
        if ch in ("a", "e", "i", "o", "u"):
            segs.append(ch)
        elif ch in ("ꜣ", "3", "ꜥ", "ʾ", "ʿ"):
            segs.append("a")
        elif ch in ("ỉ", "j", "y"):
            segs.append("i")
        elif ch == "w":
            segs.append("u")
        elif ch.isalpha():
            if segs and segs[-1] not in ("a", "e", "i", "o", "u"):
                segs.append("a")
            segs.append(ch)
    if segs and segs[-1] not in ("a", "e", "i", "o", "u"):
        segs.append("a")
    return segs if len(segs) >= 2 else None


def _word_to_cv_keys(
    rec: dict,
    lang: str,
    tables: r.Tables,
    signs: set,
) -> Word | None:
    """Render a dictionary headword to CV sign keys using only its dictionary form."""
    if lang == "greek":
        lb_key = rec.get("lb_key")
        if lb_key:
            w = lid.lsj_keys(lb_key)
            if w and len(w) >= 2:
                return w
        norm = rec.get("normalized") or ""
        segs = lid.norm_segments(norm)
    elif lang == "egyptian":
        raw = rec.get("transliteration_unicode") or rec.get("normalized") or ""
        parts = [p for p in re.split(r"[,;/(\s.]+", str(raw).strip()) if p]
        raw = parts[0] if parts else ""
        segs = _vocalize_egyptian(raw)
    else:
        raw = rec.get("vocalization") or rec.get("normalized") or rec.get("form_original") or ""
        s = str(raw).strip()
        if s.startswith("/") and "/" in s[1:]:
            s = s[1:].split("/", 1)[0].strip()
        # Strip parenthetical notes, keep primary single word
        parts = [p for p in re.split(r"[,;/(\s]+", s) if p]
        raw = parts[0] if parts else ""
        segs = lid.norm_segments(raw)

    if not segs or len(segs) < 2:
        return None
    arm_key = "luwian" if lang == "anatolian" else lang
    w = r.word(segs, arm_key, tables, "omission") or r.word(segs, arm_key, tables, "plene")
    if not w or len(w) < 2:
        return None
    if not all(k in signs for k in w):
        return None
    return tuple(w)


def _gloss_specificity(meaning: str, pat: re.Pattern) -> tuple[int, int]:
    """Rank shorter/more direct glosses first when capping synsets (purely length-based, language-blind)."""
    m = pat.search(meaning)
    pos = m.start() if m else 9999
    return (pos, len(meaning))


def extract_auto_synsets(
    tables: r.Tables,
    signs: set,
    max_per_concept: int | None = 40,
    patterns: dict[str, re.Pattern] | None = None,
    acrophone_only: bool = False,
    unpooled_semitic: bool = False,
    include_ba_semitic: bool = False,
) -> tuple[dict[str, dict[str, list[Word]]], dict[str, dict[str, int]]]:
    """Automatically extract concept synsets from independent JSONL lexica with zero human selection."""
    pats = patterns or CONCEPT_PATTERNS
    greek_path = CONTACT_DIR / "greek_lexicon.jsonl"
    if not greek_path.is_file():
        greek_path = LSJ_GLOSSES
    if unpooled_semitic:
        sources: dict[str, list[Path]] = {
            "akkadian": [CONTACT_DIR / "akkadian_lexicon.jsonl"],
            "ugaritic": [CONTACT_DIR / "ugaritic_lexicon.jsonl"],
            "hebrew": [CONTACT_DIR / "hebrew_lexicon.jsonl"],
            "greek": [greek_path],
            "sumerian": [SUMERIAN_LEX],
            "anatolian": [CONTACT_DIR / "anatolian_lexicon.jsonl"],
            "hurrian": [CONTACT_DIR / "hurrian_lexicon.jsonl"],
            "egyptian": [CONTACT_DIR / "egyptian_lexicon.jsonl"],
        }
    else:
        sources = {
            "semitic": [
                CONTACT_DIR / "akkadian_lexicon.jsonl",
                CONTACT_DIR / "ugaritic_lexicon.jsonl",
                CONTACT_DIR / "hebrew_lexicon.jsonl",
            ],
            "greek": [greek_path],
            "sumerian": [SUMERIAN_LEX],
            "anatolian": [CONTACT_DIR / "anatolian_lexicon.jsonl"],
            "hurrian": [CONTACT_DIR / "hurrian_lexicon.jsonl"],
            "egyptian": [CONTACT_DIR / "egyptian_lexicon.jsonl"],
        }
    if include_ba_semitic:
        sources["ba_sem_admin"] = [BA_SEMITIC_LEX]
    # Keep only languages that have at least one present lexicon file
    active_sources = {
        lang: [p for p in paths if p.is_file()]
        for lang, paths in sources.items()
    }
    active_sources = {lang: paths for lang, paths in active_sources.items() if paths}

    # Collect (specificity_key, cv_word) per (concept, lang)
    raw_hits: dict[str, dict[str, dict[Word, tuple[int, int]]]] = {
        c: {l: {} for l in active_sources} for c in pats
    }

    for lang, paths in active_sources.items():
        render_lang = "semitic" if lang in ("akkadian", "ba_sem_admin", "ugaritic", "hebrew") else lang
        for p in paths:
            with p.open("r", encoding="utf-8") as fh:
                for line in fh:
                    line = line.strip()
                    if not line:
                        continue
                    rec = json.loads(line)
                    meaning = str(rec.get("meaning") or "")
                    if not meaning:
                        continue
                    matched_concepts = [c for c, pat in pats.items() if pat.search(meaning)]
                    if not matched_concepts:
                        continue
                    w = _word_to_cv_keys(rec, render_lang, tables, signs)
                    if not w:
                        continue
                    key_w: Word = (w[0],) if acrophone_only else w
                    for c in matched_concepts:
                        spec = _gloss_specificity(meaning, pats[c])
                        prev = raw_hits[c][lang].get(key_w)
                        if prev is None or spec < prev:
                            raw_hits[c][lang][key_w] = spec

    synsets: dict[str, dict[str, list[Word]]] = {}
    counts: dict[str, dict[str, int]] = {}
    for c in pats:
        synsets[c] = {}
        counts[c] = {}
        for lang in active_sources:
            ordered = sorted(raw_hits[c][lang].items(), key=lambda kv: (kv[1], kv[0]))
            words = [w for w, _ in ordered]
            counts[c][lang] = len(words)
            if max_per_concept is not None:
                words = words[:max_per_concept]
            synsets[c][lang] = words
    return synsets, counts


def _score_one_anchor(w: Word, cands: list[Word], beta: float = 6.0) -> float:
    if not cands:
        return -beta
    dists = [ad.cv_distance(w, c) for c in cands]
    mx = max(-beta * d for d in dists)
    return mx + math.log(sum(math.exp(-beta * d - mx) for d in dists) / len(dists))


def score_anchors(
    anchors: list[tuple[Word, str]],
    synsets: dict[str, dict[str, list[Word]]],
    lang: str,
    beta: float = 6.0,
) -> float:
    return sum(_score_one_anchor(w, synsets[concept][lang], beta=beta) for w, concept in anchors)


def exact_concept_shuffle(
    parsed: list[tuple[Word, str]],
    synsets: dict[str, dict[str, list[Word]]],
    lang: str,
    beta: float = 6.0,
    n_mc: int = 10000,
    seed: int = 20261123,
) -> dict:
    """Permutation test over assignments of concept labels to anchor words.

    Tests semantic specificity independently of consonant-grid permutations: keeps real sign
    values fixed and shuffles which concept (TOTAL, DEFICIT, BOWL, JAR, WHEAT, WOOL, ...) maps
    to which word. Enumerates all distinct labelings exactly when len(parsed) <= 8; uses
    deterministic Monte Carlo (n_mc draws) when len(parsed) > 8. Skips subsets with < 12
    distinct labelings (e.g., ARITH_2 where 2! = 2).
    """
    concepts = [c for _, c in parsed]
    uniq_c = sorted(set(concepts))
    if len(uniq_c) < 2:
        return {"n_concept_perms": 1, "concept_null_mean": None, "concept_null_sd": None, "z_concept": None, "p_concept": None}

    # Pre-compute score matrix M[word_idx][concept]
    mat = [
        {c: _score_one_anchor(w, synsets[c][lang], beta=beta) for c in uniq_c}
        for w, _ in parsed
    ]
    obs = sum(mat[i][concepts[i]] for i in range(len(parsed)))

    if len(parsed) <= 8:
        distinct_perms = sorted(set(itertools.permutations(concepts)))
        n_cp = len(distinct_perms)
        if n_cp < 12:
            return {"n_concept_perms": n_cp, "concept_null_mean": None, "concept_null_sd": None, "z_concept": None, "p_concept": None}
        nulls = [sum(mat[i][perm[i]] for i in range(len(parsed))) for perm in distinct_perms]
        mu = sum(nulls) / n_cp
        sd = math.sqrt(sum((x - mu) ** 2 for x in nulls) / n_cp)
        z = (obs - mu) / sd if sd > 0 else 0.0
        ge = sum(1 for x in nulls if x >= obs - 1e-12)
        p = ge / n_cp
        return {
            "n_concept_perms": n_cp,
            "concept_null_mean": round(mu, 4),
            "concept_null_sd": round(sd, 4),
            "z_concept": round(z, 3),
            "p_concept": round(p, 5),
        }

    rng = random.Random(seed)
    buf = list(concepts)
    nulls = []
    for _ in range(n_mc):
        rng.shuffle(buf)
        nulls.append(sum(mat[i][buf[i]] for i in range(len(parsed))))
    mu = sum(nulls) / n_mc
    sd = math.sqrt(sum((x - mu) ** 2 for x in nulls) / n_mc)
    z = (obs - mu) / sd if sd > 0 else 0.0
    ge = sum(1 for x in nulls if x >= obs - 1e-12)
    p = (ge + 1) / (n_mc + 1)
    return {
        "n_concept_perms": n_mc,
        "concept_null_mean": round(mu, 4),
        "concept_null_sd": round(sd, 4),
        "z_concept": round(z, 3),
        "p_concept": round(p, 5),
    }


def run_battery(
    raw_anchors: list[tuple[str, str]],
    synsets: dict[str, dict[str, list[Word]]],
    sign_table: dict,
    n_perm: int = 5000,
    seed: int = 20261123,
    beta: float = 6.0,
) -> dict:
    parsed = [(tuple(a.keys(_normalize_doublet(w), sign_table)), c) for w, c in raw_anchors]
    first_c = next(iter(synsets))
    preferred = (
        "semitic",
        "akkadian",
        "ba_sem_admin",
        "ugaritic",
        "hebrew",
        "greek",
        "sumerian",
        "anatolian",
        "hurrian",
        "egyptian",
    )
    langs = tuple(l for l in preferred if l in synsets[first_c]) + tuple(
        l for l in sorted(synsets[first_c]) if l not in preferred
    )
    rng = random.Random(seed)
    perms: list[dict[str, str]] = []
    for _ in range(n_perm):
        shuf = list(CONSONANT_SERIES)
        rng.shuffle(shuf)
        perms.append(dict(zip(CONSONANT_SERIES, shuf)))

    rng8 = random.Random(seed)
    perms8: list[dict[str, str]] = []
    for _ in range(n_perm):
        shuf8 = list(COMMON8_SERIES)
        rng8.shuffle(shuf8)
        perms8.append(dict(zip(COMMON8_SERIES, shuf8)))

    def _perm_word(w: Word, pm: dict[str, str]) -> Word:
        return tuple((pm.get(c, c), v) for c, v in w)

    res: dict[str, dict] = {}
    for lang in langs:
        obs = score_anchors(parsed, synsets, lang, beta=beta)
        nulls = [
            score_anchors([(_perm_word(w, pm), c) for w, c in parsed], synsets, lang, beta=beta)
            for pm in perms
        ]
        mu = sum(nulls) / len(nulls)
        sd = math.sqrt(sum((x - mu) ** 2 for x in nulls) / len(nulls))
        z = (obs - mu) / sd if sd > 0 else 0.0
        ge = sum(1 for x in nulls if x >= obs - 1e-12)
        p = (ge + 1) / (n_perm + 1)

        nulls8 = [
            score_anchors([(_perm_word(w, pm), c) for w, c in parsed], synsets, lang, beta=beta)
            for pm in perms8
        ]
        mu8 = sum(nulls8) / len(nulls8)
        sd8 = math.sqrt(sum((x - mu8) ** 2 for x in nulls8) / len(nulls8))
        z8 = (obs - mu8) / sd8 if sd8 > 0 else 0.0
        ge8 = sum(1 for x in nulls8 if x >= obs - 1e-12)
        p8 = (ge8 + 1) / (n_perm + 1)

        c_res = exact_concept_shuffle(parsed, synsets, lang, beta=beta, n_mc=max(n_perm, 10000), seed=seed)
        res[lang] = {
            "ll": round(obs, 4),
            "null_mean": round(mu, 4),
            "null_sd": round(sd, 4),
            "z_perm": round(z, 3),
            "p_perm": round(p, 5),
            "z_perm_common8": round(z8, 3),
            "p_perm_common8": round(p8, 5),
            **c_res,
        }
    ranked = sorted(res.items(), key=lambda kv: -kv[1]["ll"])
    return {
        "n_anchors": len(raw_anchors),
        "winner": ranked[0][0],
        "runner_up": ranked[1][0],
        "delta_ll": round(ranked[0][1]["ll"] - ranked[1][1]["ll"], 4),
        "languages": res,
    }


_LONG_VOWEL_FOLD = str.maketrans("âêîôûāēīōūáéíóúàèìòù", "aeiouaeiouaeiouaeiou")
_EGYPTIAN_ABJAD_RE = re.compile(r"^[ꜣꜥꞽʾʿỉjybpwtfdṯḏkgqszšrlmnhḥḫẖ.\-]+$")
_SIX_FAMILY_ORDER = (
    "ba_sem_admin",
    "akkadian",
    "greek",
    "anatolian",
    "hurrian",
    "sumerian",
    "egyptian_abjad",
)
_ALL_COMMON8_PERMS: tuple[tuple[int, ...], ...] | None = None


def _all_common8_perms() -> tuple[tuple[int, ...], ...]:
    global _ALL_COMMON8_PERMS
    if _ALL_COMMON8_PERMS is None:
        _ALL_COMMON8_PERMS = tuple(itertools.permutations(range(len(COMMON8_SERIES))))
    return _ALL_COMMON8_PERMS


def _render_six_family_form(raw: str, lang: str, tables: r.Tables, signs: set) -> Word | None:
    """Normalize and project an open-dictionary headword onto the strict Linear B CV grid."""
    t = unicodedata.normalize("NFC", str(raw or "")).strip()
    if not t:
        return None
    if lang == "anatolian":
        t = re.sub(r"^[①-⑳]\s*", "", t)
        t = re.split(r"[/,;]", t)[0].strip().strip("-").replace("u̯", "w").replace("i̯", "y")
        if not t or not t.islower():
            return None
    if lang in ("ba_sem_admin", "akkadian", "hurrian"):
        t = t.replace("h", "ḫ")
    t = t.lower().translate(_LONG_VOWEL_FOLD).replace("ŋ", "g").replace("ĝ", "g").replace("=", "").replace("-", "")
    if not (t.isalpha() and (set(t) & set("aeiou"))):
        return None
    arm = "luwian" if lang == "anatolian" else ("semitic" if lang in ("ba_sem_admin", "akkadian") else lang)
    w = r.word(list(t), arm, tables, "omission") or r.word(list(t), arm, tables, "plene")
    if not w or len(w) < 2 or not all(k in signs for k in w):
        return None
    return tuple(w)


def _egyptian_abjad_skeleton(raw: str) -> str:
    """Extract a consonant-only Egyptian abjad skeleton via Shoresh v2 (zero invented vowels)."""
    from tools.core.shoresh_v2 import scribal as sh

    s = unicodedata.normalize("NFC", str(raw or "").strip()).replace("i̯", "ꞽ")
    if not s or not _EGYPTIAN_ABJAD_RE.fullmatch(s):
        return ""
    parsed = sh.tokenize_source_form(s, family="egyptian", force_abjad=True)
    if not parsed or parsed[1] != sh.PROV_ABJAD:
        return ""
    skel = "".join(c for c, is_v in parsed[0] if not is_v)
    return skel if len(skel) >= 2 else ""


@lru_cache(maxsize=64)
def _egyptian_modal_series(cons: str) -> str:
    from tools.core.shoresh_v2 import scribal as sh

    probs = sh.series_log_probs("egyptian", cons)
    return max(probs, key=probs.get) or "_"


@lru_cache(maxsize=8192)
def _egyptian_abjad_modal_word(skel: str) -> str:
    return "".join(_egyptian_modal_series(c) for c in skel)


@lru_cache(maxsize=8192)
def _egyptian_abjad_source(skel: str):
    from tools.core.shoresh_v2 import scribal as sh

    return sh.syllabify_source([(c, False) for c in skel], sh.PROV_ABJAD)


def _egyptian_abjad_score_one(obs_series: str, cands: tuple[str, ...]) -> tuple[float, int]:
    """Exact consonant-only Shoresh v2 abjad forward log-likelihood (zero vocalic gain)."""
    if not cands:
        return -5.6 * len(obs_series), 0
    from tools.core.shoresh_v2 import scribal as sh
    from tools.core.shoresh_v2.signs import SignReading

    seq = tuple(
        SignReading(
            None if c == "_" else c.lower(),
            "",
            "V" if c == "_" else "CV",
            "" if c == "_" else c,
            1.0,
        )
        for c in obs_series
    )
    vals = [
        sh.forward_align_log_prob(_egyptian_abjad_source(sk), seq, family="egyptian", provenance=sh.PROV_ABJAD)
        for sk in cands
    ]
    mx = max(vals)
    ll = mx + math.log(math.fsum(math.exp(v - mx) for v in vals) / len(vals))
    lit = int(any(_egyptian_abjad_modal_word(sk) == obs_series for sk in cands))
    return ll, lit


def _load_optional_huehnergard_rows(
    path: Path | None, tables: r.Tables, signs: set
) -> list[tuple[Word, str]]:
    """Load optional external Huehnergard (2012) syllabic/vocalized Ugaritic sensitivity entries (never shipped)."""
    if path is None or not path.is_file():
        return []
    rows: list[tuple[Word, str]] = []
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            rec = json.loads(line)
            meaning = str(rec.get("meaning") or "")
            if not meaning:
                continue
            for field in ("syllabic_transcription", "vocalization"):
                raw = rec.get(field)
                if not raw:
                    continue
                for part in re.split(r"[,;]", str(raw)):
                    s = re.sub(r"\([^)]*\)", "", part.strip().strip("/")).lower()
                    for src, dst in (
                        ("?", "ʾ"), ("’", "ʾ"), ("'", "ʾ"), ("`", "ʿ"),
                        ("á", "a"), ("í", "i"), ("ú", "u"), ("é", "e"), ("ó", "o"),
                        ("ā", "a"), ("ī", "i"), ("ū", "u"), ("ē", "e"), ("ō", "o"),
                        ("â", "a"), ("î", "i"), ("û", "u"), ("ê", "e"), ("ô", "o"),
                        ("-", ""),
                    ):
                        s = s.replace(src, dst)
                    segs = lid.norm_segments(s.strip())
                    if not segs:
                        continue
                    w = r.word(segs, "ugaritic", tables, "omission")
                    w = lid.glide(w, signs) if w else None
                    if w and lid.valid(w, signs):
                        rows.append((w, meaning))
    return rows


def _iter_six_family_rows(
    tables: r.Tables,
    signs: set,
    *,
    huehnergard_path: Path | None = None,
) -> dict[str, list[tuple[Word | str, str]]]:
    """Load all shipped open-licensed six-family lexical sources (plus opt-in local Huehnergard override when set)."""
    by_lang: dict[str, list[tuple[Word | str, str]]] = {lang: [] for lang in _SIX_FAMILY_ORDER}

    # 1. Bronze Age administrative Semitic (3,984 OB/MB/MA lemmas, CC BY-SA 3.0)
    if BA_SEMITIC_LEX.is_file():
        with BA_SEMITIC_LEX.open(encoding="utf-8") as fh:
            for line in fh:
                if not line.strip():
                    continue
                rec = json.loads(line)
                meaning = str(rec.get("meaning") or "")
                if meaning:
                    w = _word_to_cv_keys(rec, "semitic", tables, signs)
                    if w:
                        by_lang["ba_sem_admin"].append((w, meaning))

    # 2. ORACC CAMS/GKAB Akkadian (shipped baseline comparison)
    akk_path = CONTACT_DIR / "akkadian_lexicon.jsonl"
    if akk_path.is_file():
        with akk_path.open(encoding="utf-8") as fh:
            for line in fh:
                if not line.strip():
                    continue
                rec = json.loads(line)
                meaning = str(rec.get("meaning") or "")
                if meaning:
                    w = _word_to_cv_keys(rec, "semitic", tables, signs)
                    if w:
                        by_lang["akkadian"].append((w, meaning))

    # 3. LSJ Greek (101,410 glossed Linear B keys, CC BY-SA 4.0)
    if LSJ_GLOSSES.is_file():
        with LSJ_GLOSSES.open(encoding="utf-8") as fh:
            for line in fh:
                if not line.strip():
                    continue
                rec = json.loads(line)
                meaning = str(rec.get("meaning") or "")
                if meaning:
                    w = _word_to_cv_keys(rec, "greek", tables, signs)
                    if w:
                        by_lang["greek"].append((w, meaning))

    # 4. Sumerian ePSD2 (3,589 vocalized lemmas, CC0 1.0)
    if SUMERIAN_LEX.is_file():
        with SUMERIAN_LEX.open(encoding="utf-8") as fh:
            for line in fh:
                if not line.strip():
                    continue
                rec = json.loads(line)
                meaning = str(rec.get("meaning") or "")
                if meaning:
                    w = _word_to_cv_keys(rec, "sumerian", tables, signs)
                    if w:
                        by_lang["sumerian"].append((w, meaning))

    # 5. Anatolian (Hittite/Luwian: Sturtevant 1936 + TLHdig 0.4 + IE-CoR v1.1 + Molina–Uvarova 2026)
    if STURTEVANT_LEX.is_file():
        with STURTEVANT_LEX.open(encoding="utf-8") as fh:
            for line in fh:
                if not line.strip():
                    continue
                rec = json.loads(line)
                if rec.get("is_cross_ref"):
                    continue
                meaning = str(rec.get("meaning") or "")
                raw = rec.get("canonical_stem") or rec.get("headword") or ""
                if meaning and raw:
                    w = _render_six_family_form(raw, "anatolian", tables, signs)
                    if w:
                        by_lang["anatolian"].append((w, meaning))
    if TLHDIG_LEMMAS.is_file():
        with TLHDIG_LEMMAS.open(encoding="utf-8") as fh:
            for line in fh:
                if not line.strip():
                    continue
                rec = json.loads(line)
                if rec.get("language_code") not in ("Hit", "Luw", "CLuw", "HLuw", "Pal"):
                    continue
                glosses = [str(rec.get("gloss_de") or ""), *(str(x) for x in (rec.get("gloss_de_variants") or []))]
                meaning = " ".join(g for g in glosses if g)
                raw = rec.get("canonical_stem") or rec.get("lemma") or ""
                if meaning and raw:
                    w = _render_six_family_form(raw, "anatolian", tables, signs)
                    if w:
                        by_lang["anatolian"].append((w, meaning))
    if IECOR_ANATOLIAN.is_file():
        obj = json.loads(IECOR_ANATOLIAN.read_text(encoding="utf-8"))
        for rec in obj.get("forms") or []:
            meaning = " ".join(str(x) for x in (rec.get("concept"), rec.get("gloss")) if x)
            raw = rec.get("form") or rec.get("value") or ""
            if meaning and raw:
                w = _render_six_family_form(raw, "anatolian", tables, signs)
                if w:
                    by_lang["anatolian"].append((w, meaning))
    if ANATOLIAN_EMOTIONS.is_file():
        obj = json.loads(ANATOLIAN_EMOTIONS.read_text(encoding="utf-8"))
        for rec in obj.get("entries") or []:
            meaning = " ".join(str(x) for x in (rec.get("semantics"), rec.get("translation")) if x)
            raw = rec.get("lemma") or ""
            if meaning and raw:
                w = _render_six_family_form(raw, "anatolian", tables, signs)
                if w:
                    by_lang["anatolian"].append((w, meaning))

    # 6. Hurrian (154 unique ORACC xhu lemmas from data/share-alike/oracc-hurro-urartian/, CC BY-SA 3.0)
    if HURRO_URARTIAN_LEX.is_file():
        with HURRO_URARTIAN_LEX.open(encoding="utf-8") as fh:
            for line in fh:
                if not line.strip():
                    continue
                rec = json.loads(line)
                if rec.get("lang_code") != "xhu" or rec.get("project") == "dcclt/signlists":
                    continue
                senses = [str(s.get("mng") or "") for s in (rec.get("senses") or [])]
                meaning = " ".join(x for x in [str(rec.get("gw") or ""), *senses] if x)
                raw = rec.get("cf") or ""
                if meaning and raw:
                    w = _render_six_family_form(raw, "hurrian", tables, signs)
                    if w:
                        by_lang["hurrian"].append((w, meaning))

    # 7. Egyptian abjad (Wiktionary Ancient Egyptian consonant skeletons, zero invented vowels)
    if WIKTIONARY_EGYPTIAN.is_file():
        with WIKTIONARY_EGYPTIAN.open(encoding="utf-8") as fh:
            for line in fh:
                if not line.strip():
                    continue
                rec = json.loads(line)
                if rec.get("pos") in ("romanization", "name", "character"):
                    continue
                glosses = rec.get("glosses") or []
                if not glosses:
                    continue
                raw = str(rec.get("word") or "")
                skel = _egyptian_abjad_skeleton(raw)
                if not skel:
                    continue
                meaning = " ".join(str(g) for g in glosses if g)
                by_lang["egyptian_abjad"].append((skel, meaning))

    # Optional external sensitivity arm (never shipped; enabled only when KAPHTOR_HUEHNERGARD_GLOSSARY_JSONL is set)
    hpath = huehnergard_path if huehnergard_path is not None else HUEHNERGARD_GLOSSARY
    if hpath is not None and hpath.is_file():
        hueh_rows = _load_optional_huehnergard_rows(hpath, tables, signs)
        if hueh_rows:
            by_lang["ba_sem_plus_hueh"] = list(by_lang["ba_sem_admin"]) + hueh_rows

    return {lang: rows for lang, rows in by_lang.items() if rows}


def extract_six_family_synsets(
    tables: r.Tables,
    signs: set,
    max_per_concept: int | None = None,
    patterns: dict[str, re.Pattern] | None = None,
    preloaded_rows: dict[str, list[tuple[Word | str, str]]] | None = None,
) -> tuple[dict[str, dict[str, list[Word | str]]], dict[str, dict[str, int]]]:
    """Extract open-dictionary concept synsets across all six calibrated language families."""
    pats = patterns or HARDENED_CONCEPT_PATTERNS
    rows_by_lang = preloaded_rows if preloaded_rows is not None else _iter_six_family_rows(tables, signs)
    raw_hits: dict[str, dict[str, dict[Word | str, tuple[int, int]]]] = {
        c: {lang: {} for lang in rows_by_lang} for c in pats
    }
    for lang, items in rows_by_lang.items():
        for key_w, meaning in items:
            for c, pat in pats.items():
                if not pat.search(meaning):
                    continue
                spec = _gloss_specificity(meaning, pat)
                prev = raw_hits[c][lang].get(key_w)
                if prev is None or spec < prev:
                    raw_hits[c][lang][key_w] = spec

    synsets: dict[str, dict[str, list[Word | str]]] = {}
    counts: dict[str, dict[str, int]] = {}
    for c in pats:
        synsets[c] = {}
        counts[c] = {}
        for lang in rows_by_lang:
            ordered = sorted(raw_hits[c][lang].items(), key=lambda kv: (kv[1], kv[0]))
            words = [w for w, _ in ordered]
            counts[c][lang] = len(words)
            if max_per_concept is not None:
                words = words[:max_per_concept]
            synsets[c][lang] = words
    return synsets, counts


def _exact_concept_meet_in_the_middle(mat: list[list[float]], concepts: list[str]) -> dict:
    """Exact permutation null over all distinct multiset assignments of `concepts` (pure stdlib)."""
    n = len(concepts)
    uniq_c = sorted(set(concepts))
    if len(uniq_c) < 2:
        return {"n_concept_perms": 1, "concept_tail": 1, "concept_null_mean": None, "concept_null_sd": None, "z_concept": None, "p_concept": None}

    mult = math.prod(math.factorial(v) for v in Counter(concepts).values())
    total_raw = math.factorial(n)
    n_distinct = total_raw // mult
    if n_distinct < 12:
        return {"n_concept_perms": n_distinct, "concept_tail": None, "concept_null_mean": None, "concept_null_sd": None, "z_concept": None, "p_concept": None}

    obs = sum(mat[i][i] for i in range(n))
    h = n // 2
    left_perms = tuple(itertools.permutations(range(h)))
    right_perms = tuple(itertools.permutations(range(n - h)))
    n_l = len(left_perms)
    n_r = len(right_perms)

    ge_raw = 0
    sum_all = 0.0
    sum_sq = 0.0
    lo = float("inf")
    hi = -float("inf")
    thresh = obs - 1e-12

    for left_cols in itertools.combinations(range(n), h):
        left_set = set(left_cols)
        right_cols = tuple(j for j in range(n) if j not in left_set)
        xs = [sum(mat[r_i][left_cols[p[r_i]]] for r_i in range(h)) for p in left_perms]
        ys = [sum(mat[h + r_i][right_cols[p[r_i]]] for r_i in range(n - h)) for p in right_perms]
        ys.sort()

        s_x = math.fsum(xs)
        s_y = math.fsum(ys)
        s_x2 = math.fsum(x * x for x in xs)
        s_y2 = math.fsum(y * y for y in ys)
        sum_all += n_r * s_x + n_l * s_y
        sum_sq += n_r * s_x2 + 2.0 * s_x * s_y + n_l * s_y2

        min_x = min(xs)
        max_x = max(xs)
        if min_x + ys[0] < lo:
            lo = min_x + ys[0]
        if max_x + ys[-1] > hi:
            hi = max_x + ys[-1]

        for x in xs:
            ge_raw += n_r - bisect.bisect_left(ys, thresh - x)

    assert ge_raw % mult == 0, f"multiset symmetry violated: {ge_raw} % {mult} != 0"
    tail = ge_raw // mult
    mu = sum_all / total_raw
    var = max(0.0, (sum_sq / total_raw) - mu * mu)
    sd = math.sqrt(var)
    z = (obs - mu) / sd if sd > 1e-12 else 0.0
    p = (tail / n_distinct) if (hi - lo > 1e-12) else None
    return {
        "n_concept_perms": n_distinct,
        "concept_tail": tail,
        "concept_null_mean": round(mu, 4),
        "concept_null_sd": round(sd, 4),
        "z_concept": round(z, 3),
        "p_concept": round(p, 6) if p is not None else None,
    }


def run_six_family_battery(
    raw_anchors: list[tuple[str, str]],
    synsets: dict[str, dict[str, list[Word | str]]],
    sign_table: dict,
    beta: float = 6.0,
) -> dict:
    """Exact 40,320 COMMON8 grid + exact multiset concept-shuffle battery across all six families."""
    parsed = [(tuple(a.keys(_normalize_doublet(w), sign_table)), c) for w, c in raw_anchors]
    concepts = [c for _, c in parsed]
    uniq_concepts = sorted(set(concepts))
    first_c = next(iter(synsets))
    extra_langs = tuple(l for l in synsets[first_c] if l not in _SIX_FAMILY_ORDER)
    langs = tuple(l for l in _SIX_FAMILY_ORDER if l in synsets[first_c]) + extra_langs
    perms8 = _all_common8_perms()
    n_c8 = len(perms8)
    c8_index = {c: i for i, c in enumerate(COMMON8_SERIES)}

    res: dict[str, dict] = {}
    for lang in langs:
        is_abjad = lang == "egyptian_abjad"
        grid_ll = [0.0] * n_c8
        grid_lit = [0.0] * n_c8
        per_anchor: list[dict] = []
        mat_ll: list[list[float]] = []
        mat_lit: list[list[float]] = []
        covered_concepts = [c for c in uniq_concepts if synsets[c][lang]]

        for (raw_w, _), (w, c) in zip(raw_anchors, parsed):
            cands = synsets[c][lang]
            active = sorted({c8_index[s] for s, _ in w if s in c8_index})
            cache_eval: dict[tuple[int, ...], tuple[float, int]] = {}

            if is_abjad:
                cands_t = tuple(str(x) for x in cands)
                obs_series = "".join(s if s else "_" for s, _ in w)
                for p_idx, pm in enumerate(perms8):
                    sig = tuple(pm[i] for i in active)
                    val = cache_eval.get(sig)
                    if val is None:
                        remap = {COMMON8_SERIES[i]: COMMON8_SERIES[pm[i]] for i in active}
                        perm_s = "".join(remap.get(s, s) if s else "_" for s, _ in w)
                        val = _egyptian_abjad_score_one(perm_s, cands_t)
                        cache_eval[sig] = val
                    grid_ll[p_idx] += val[0]
                    grid_lit[p_idx] += val[1]
                obs_ll, obs_lit = _egyptian_abjad_score_one(obs_series, cands_t)
                row_ll = []
                row_lit = []
                for target_c in concepts:
                    tc = tuple(str(x) for x in synsets[target_c][lang])
                    t_ll, t_lit = _egyptian_abjad_score_one(obs_series, tc)
                    row_ll.append(t_ll)
                    row_lit.append(float(t_lit))
            else:
                cand_words: list[Word] = cands  # type: ignore[assignment]
                cand_set = set(cand_words)
                for p_idx, pm in enumerate(perms8):
                    sig = tuple(pm[i] for i in active)
                    val = cache_eval.get(sig)
                    if val is None:
                        remap = {COMMON8_SERIES[i]: COMMON8_SERIES[pm[i]] for i in active}
                        pw = tuple((remap.get(s, s), v) for s, v in w)
                        val = (_score_one_anchor(pw, cand_words, beta=beta), int(pw in cand_set))
                        cache_eval[sig] = val
                    grid_ll[p_idx] += val[0]
                    grid_lit[p_idx] += val[1]
                obs_ll = _score_one_anchor(w, cand_words, beta=beta)
                obs_lit = int(w in cand_set)
                row_ll = []
                row_lit = []
                for target_c in concepts:
                    tc_w: list[Word] = synsets[target_c][lang]  # type: ignore[assignment]
                    row_ll.append(_score_one_anchor(w, tc_w, beta=beta))
                    row_lit.append(float(w in tc_w))

            mat_ll.append(row_ll)
            mat_lit.append(row_lit)
            per_anchor.append(
                {
                    "word": raw_w,
                    "concept": c,
                    "n_candidates": len(cands),
                    "ll": round(obs_ll, 4),
                    "literal_match": bool(obs_lit),
                }
            )

        obs_total = grid_ll[0]
        mu8 = math.fsum(grid_ll) / n_c8
        sd8 = math.sqrt(max(0.0, math.fsum((x - mu8) ** 2 for x in grid_ll) / n_c8))
        z8 = (obs_total - mu8) / sd8 if sd8 > 1e-12 else 0.0
        ge8 = sum(1 for x in grid_ll if x >= obs_total - 1e-12)
        p8 = (ge8 / n_c8) if (max(grid_ll) - min(grid_ll) > 1e-12) else None

        obs_lit_total = int(grid_lit[0])
        ge8_lit = sum(1 for x in grid_lit if x >= obs_lit_total - 1e-12)
        p8_lit = (ge8_lit / n_c8) if (max(grid_lit) - min(grid_lit) > 1e-12) else None

        c_res = _exact_concept_meet_in_the_middle(mat_ll, concepts)
        c_lit = _exact_concept_meet_in_the_middle(mat_lit, concepts)

        lang_entry = {
            "ll": round(obs_total, 4),
            "separate_scale": is_abjad,
            "scale": "shoresh_v2_abjad_forward" if is_abjad else "cv_edit_marginal",
            "exact_c8_tail": ge8,
            "exact_c8_n": n_c8,
            "z_perm_common8": round(z8, 3),
            "p_perm_common8": round(p8, 6) if p8 is not None else None,
            **c_res,
            "concept_coverage": f"{len(covered_concepts)}/{len(uniq_concepts)}",
            "covered_concepts": covered_concepts,
            "literal_matches": obs_lit_total,
            "literal_words": [d["word"] for d in per_anchor if d["literal_match"]],
            "literal_p_c8": round(p8_lit, 6) if p8_lit is not None else None,
            "literal_p_concept": c_lit["p_concept"],
            "per_anchor": per_anchor,
        }
        if lang not in _SIX_FAMILY_ORDER:
            lang_entry["external_sensitivity"] = True
        res[lang] = lang_entry

    comparable = sorted(
        [(l, d) for l, d in res.items() if not d["separate_scale"] and not d.get("external_sensitivity")],
        key=lambda kv: -kv[1]["ll"],
    )
    non_sem = [kv for kv in comparable if kv[0] not in ("ba_sem_admin", "akkadian", "semitic", "hebrew", "ugaritic")]
    best_non_sem = non_sem[0] if non_sem else None
    out_bat: dict = {
        "n_anchors": len(raw_anchors),
        "n_concepts": len(uniq_concepts),
        "winner": comparable[0][0],
        "runner_up": comparable[1][0] if len(comparable) > 1 else None,
        "delta_ll": round(comparable[0][1]["ll"] - comparable[1][1]["ll"], 4) if len(comparable) > 1 else 0.0,
        "languages": res,
    }
    if best_non_sem is not None:
        out_bat["best_non_semitic"] = best_non_sem[0]
        out_bat["delta_ll_vs_best_non_semitic"] = round(comparable[0][1]["ll"] - best_non_sem[1]["ll"], 4)
    return out_bat


def run_six_family_audit(
    tables: r.Tables,
    signs: set,
    sign_table: dict,
    *,
    caps: tuple[int | None, ...] = (40, None),
    beta: float = 6.0,
    include_linear_a: bool = True,
) -> dict:
    """Run the full six-family exact-null audit across both capped and uncapped candidate pools."""
    preloaded = _iter_six_family_rows(tables, signs)
    tiers_hardened = [
        ("calibration_linear_b_vessel_ext9", LB_VESSEL_EXT9),
    ]
    tiers_legacy = []
    if include_linear_a:
        tiers_hardened.extend(
            [
                ("linear_a_vessel_clean_7", LA_VESSEL_CLEAN_7),
                ("linear_a_vessel_clean_8", LA_VESSEL_CLEAN_8),
                ("linear_a_vessel_clean_10", LA_VESSEL_CLEAN_10),
            ]
        )
        tiers_legacy.extend(
            [
                ("linear_a_dedup_9", LA_DEDUP_9),
                ("linear_a_dedup_12", LA_DEDUP_12),
            ]
        )

    runs_by_cap: dict[str, dict] = {}
    for cap in caps:
        cap_key = "uncapped" if cap is None else f"cap_{cap}"
        syn_h, counts_h = extract_six_family_synsets(
            tables, signs, max_per_concept=cap, patterns=HARDENED_CONCEPT_PATTERNS, preloaded_rows=preloaded
        )
        syn_l, counts_l = extract_six_family_synsets(
            tables, signs, max_per_concept=cap, patterns=CONCEPT_PATTERNS, preloaded_rows=preloaded
        )
        block: dict = {
            "cap": cap,
            "synset_raw_counts_hardened": counts_h,
            "synset_raw_counts_legacy": counts_l,
        }
        for name, anchors in tiers_hardened:
            block[name] = run_six_family_battery(anchors, syn_h, sign_table, beta=beta)
        for name, anchors in tiers_legacy:
            block[name] = run_six_family_battery(anchors, syn_l, sign_table, beta=beta)
        runs_by_cap[cap_key] = block

    return {
        "mode": "six_family_exact_null",
        "beta": beta,
        "exact_common8_perms": math.factorial(len(COMMON8_SERIES)),
        "families": list(preloaded.keys()),
        "egyptian_note": (
            "egyptian_abjad uses Shoresh v2 consonant-only forward alignment (PROV_ABJAD, zero vocalic gain); "
            "its raw log-likelihood is on a separate scale and excluded from CV-family winner/delta_ll ranking."
        ),
        "runs": runs_by_cap,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Kernel J: Zero-Curation Automated Dictionary Audit.")
    ap.add_argument("--cap", type=int, default=40, help="Max auto-extracted candidates per concept/lang (0=uncapped)")
    ap.add_argument("--n-perm", type=int, default=5000)
    ap.add_argument("--beta", type=float, default=6.0)
    ap.add_argument("--seed", type=int, default=20261123)
    ap.add_argument("--ligatures", action="store_true", help="Run zero-curation audit on Kernel F commodity ligatures")
    ap.add_argument("--unpooled", action="store_true", help="Score Akkadian and Hebrew as separate single-language arms")
    ap.add_argument("--hardened", action="store_true", help="Run hardened KA-PA-free, ship-free VESSEL-merged tiers")
    ap.add_argument(
        "--bronze-age",
        action="store_true",
        help="Include the 2nd-millennium Bronze Age administrative Semitic arm (ba_sem_admin) as a chronological sensitivity check",
    )
    ap.add_argument(
        "--six-family",
        action="store_true",
        help="Run the 6-family exact-null audit (BA Semitic, Akkadian, Greek, Anatolian, Hurrian, Sumerian, Egyptian abjad) with exact 40,320 COMMON8 and side-by-side cap-40 / uncapped ledgers",
    )
    ap.add_argument(
        "--leave-one-out",
        action="store_true",
        help="With --hardened: also score LA_VESSEL_CLEAN_8 with each of its eight words left out in turn",
    )
    ap.add_argument(
        "--direct-margin", action="store_true",
        help="Exact normalized best-rival comparison on CLEAN_8, including common coverage and controls",
    )
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    if args.direct_margin:
        if any(token not in ("--direct-margin", "--json") for token in sys.argv[1:]):
            ap.error("--direct-margin runs fixed exact settings. Only --json can be combined with it.")
        try:
            import margin_j
            audit = margin_j.run(include_linear_a=SIGNATURE.is_file())
        except (ImportError, ValueError) as exc:
            ap.error(str(exc))
        if args.json:
            print(json.dumps(audit, indent=2, ensure_ascii=False, allow_nan=False))
        else:
            margin_j.display(audit)
        return 0
    if args.leave_one_out and not args.hardened:
        ap.error("--leave-one-out needs --hardened")

    tables, signs = r.load_tables(), lid.sign_keys()
    sign_table = a.load_signs()
    cap = None if args.cap <= 0 else args.cap

    if args.six_family:
        if args.ligatures:
            ap.error("--six-family is not supported with --ligatures")
        caps: tuple[int | None, ...] = (40, None) if args.cap == 40 else (cap,)
        out_sf = run_six_family_audit(
            tables, signs, sign_table, caps=caps, beta=args.beta, include_linear_a=SIGNATURE.exists()
        )
        if args.json:
            print(json.dumps(out_sf, indent=2))
            return 0
        print(
            f"=== Kernel J (--six-family): Six-Family Exact-Null Audit "
            f"(exact COMMON8={out_sf['exact_common8_perms']}, beta={args.beta}) ==="
        )
        for cap_key, block in out_sf["runs"].items():
            print(f"\n================ {cap_key} ================")
            for label in (
                "calibration_linear_b_vessel_ext9",
                "linear_a_vessel_clean_7",
                "linear_a_vessel_clean_8",
                "linear_a_vessel_clean_10",
                "linear_a_dedup_9",
                "linear_a_dedup_12",
            ):
                if label not in block:
                    continue
                b = block[label]
                print(f"\n--- {label} (n={b['n_anchors']}, winner={b['winner']}, ΔLL={b['delta_ll']:+.3f}) ---")
                for lang, d in b["languages"].items():
                    p_c8 = f"{d['p_perm_common8']:.6f}" if d["p_perm_common8"] is not None else "   None "
                    p_con = f"{d['p_concept']:.6f}" if d["p_concept"] is not None else "   None "
                    tags = []
                    if d["separate_scale"]:
                        tags.append("[abjad]")
                    if d.get("external_sensitivity"):
                        tags.append("[external]")
                    scale_tag = f" {' '.join(tags)}" if tags else ""
                    print(
                        f"  {lang:<16} LL={d['ll']:+8.3f}  p_c8={p_c8} ({d['exact_c8_tail']}/{d['exact_c8_n']})  "
                        f"p_slot={p_con} ({d['concept_tail']}/{d['n_concept_perms']})  "
                        f"cov={d['concept_coverage']}  lit={d['literal_matches']}{scale_tag}"
                    )
        return 0

    if args.ligatures:
        if args.bronze_age:
            ap.error("--bronze-age is not supported with --ligatures")
        lig_syn, lig_counts = extract_auto_synsets(
            tables, signs, max_per_concept=cap, patterns=LIGATURE_PATTERNS, acrophone_only=True
        )
        cal_lb = run_battery(LB_LIGATURES, lig_syn, sign_table, n_perm=args.n_perm, seed=args.seed, beta=args.beta)
        out_l: dict = {
            "mode": "ligatures",
            "cap": cap,
            "beta": args.beta,
            "n_perm": args.n_perm,
            "synset_raw_counts": lig_counts,
            "calibration_linear_b": cal_lb,
        }
        if SIGNATURE.exists():
            out_l["linear_a_ligatures"] = run_battery(
                LA_LIGATURES, lig_syn, sign_table, n_perm=args.n_perm, seed=args.seed, beta=args.beta
            )
        if args.json:
            print(json.dumps(out_l, indent=2))
            return 0
        print(f"=== Kernel J (--ligatures): Zero-Curation Ligature Audit (cap={cap}, n_perm={args.n_perm}) ===")
        for c, by_l in lig_counts.items():
            print(f"  {c:<8} " + "  ".join(f"{l}={n}" for l, n in by_l.items()))
        for label in ("calibration_linear_b", "linear_a_ligatures"):
            if label not in out_l:
                continue
            b = out_l[label]
            print(f"\n--- {label} (n={b['n_anchors']}, winner={b['winner']}, ΔLL={b['delta_ll']:+.3f}) ---")
            for l, d in sorted(b["languages"].items(), key=lambda kv: -kv[1]["ll"]):
                c_str = (
                    f"  Z_concept={d['z_concept']:+6.2f} p_concept={d['p_concept']:.5f} (n={d['n_concept_perms']})"
                    if d["p_concept"] is not None
                    else ""
                )
                print(f"  {l:<12} LL={d['ll']:+8.3f}  null={d['null_mean']:+8.3f}±{d['null_sd']:.3f}  Z={d['z_perm']:+6.2f}  p={d['p_perm']:.5f}{c_str}")
        return 0

    synsets, counts = extract_auto_synsets(
        tables,
        signs,
        max_per_concept=cap,
        patterns=HARDENED_CONCEPT_PATTERNS if args.hardened else CONCEPT_PATTERNS,
        unpooled_semitic=args.unpooled or args.hardened,
        include_ba_semitic=args.bronze_age,
    )

    if args.hardened:
        cal_lb_v = run_battery(LB_VESSEL_EXT9, synsets, sign_table, n_perm=args.n_perm, seed=args.seed, beta=args.beta)
        out_h: dict = {
            "mode": "hardened_vessel_unpooled_ba" if args.bronze_age else "hardened_vessel_unpooled",
            "cap": cap,
            "beta": args.beta,
            "n_perm": args.n_perm,
            "seed": args.seed,
            "synset_raw_counts": counts,
            "calibration_linear_b_vessel_ext9": cal_lb_v,
        }
        if args.bronze_age:
            out_h["include_ba_semitic"] = True
        if SIGNATURE.exists():
            out_h["linear_a_vessel_clean_8"] = run_battery(
                LA_VESSEL_CLEAN_8, synsets, sign_table, n_perm=args.n_perm, seed=args.seed, beta=args.beta
            )
            out_h["linear_a_vessel_clean_7"] = run_battery(
                LA_VESSEL_CLEAN_7, synsets, sign_table, n_perm=args.n_perm, seed=args.seed, beta=args.beta
            )
            out_h["linear_a_vessel_clean_10"] = run_battery(
                LA_VESSEL_CLEAN_10, synsets, sign_table, n_perm=args.n_perm, seed=args.seed, beta=args.beta
            )
            if args.leave_one_out:
                out_h["linear_a_vessel_clean_8_leave_one_out"] = {
                    word: run_battery(
                        [x for x in LA_VESSEL_CLEAN_8 if x[0] != word],
                        synsets,
                        sign_table,
                        n_perm=args.n_perm,
                        seed=args.seed,
                        beta=args.beta,
                    )
                    for word, _ in LA_VESSEL_CLEAN_8
                }
        if args.json:
            print(json.dumps(out_h, indent=2))
            return 0
        ba_tag = " [+ba_sem_admin]" if args.bronze_age else ""
        print(
            f"=== Kernel J (--hardened{ba_tag}): KA-PA-Free, Ship-Free VESSEL, "
            f"Unpooled Single-Language Audit (cap={cap}, n_perm={args.n_perm}) ==="
        )
        for label in (
            "calibration_linear_b_vessel_ext9",
            "linear_a_vessel_clean_8",
            "linear_a_vessel_clean_7",
            "linear_a_vessel_clean_10",
        ):
            if label not in out_h:
                continue
            b = out_h[label]
            print(f"\n--- {label} (n={b['n_anchors']}, winner={b['winner']}, ΔLL={b['delta_ll']:+.3f}) ---")
            for l, d in sorted(b["languages"].items(), key=lambda kv: -kv[1]["ll"]):
                c_str = (
                    f"  Z_concept={d['z_concept']:+6.2f} p_concept={d['p_concept']:.5f} (n={d['n_concept_perms']})"
                    if d["p_concept"] is not None
                    else ""
                )
                print(
                    f"  {l:<12} LL={d['ll']:+8.3f}  p_perm={d['p_perm']:.5f}  "
                    f"p_c8={d['p_perm_common8']:.5f}{c_str}"
                )
        for word, b in out_h.get("linear_a_vessel_clean_8_leave_one_out", {}).items():
            d = b["languages"][b["winner"]]
            print(
                f"  without {word:<9} {b['winner']} ΔLL={b['delta_ll']:+.3f} vs {b['runner_up']:<9} "
                f"p_c8={d['p_perm_common8']:.5f}  p_concept={d['p_concept']:.5f} (n={d['n_concept_perms']})"
            )
        return 0

    cal_lb = run_battery(LB_ANCHORS, synsets, sign_table, n_perm=args.n_perm, seed=args.seed, beta=args.beta)
    cal_lb_ext9 = run_battery(LB_ANCHORS_EXT9, synsets, sign_table, n_perm=args.n_perm, seed=args.seed, beta=args.beta)
    out: dict = {
        "cap": cap,
        "beta": args.beta,
        "n_perm": args.n_perm,
        "seed": args.seed,
        "synset_raw_counts": counts,
        "calibration_linear_b": cal_lb,
        "calibration_linear_b_ext9": cal_lb_ext9,
    }
    if args.bronze_age:
        out["include_ba_semitic"] = True
    if SIGNATURE.exists():
        out["linear_a_full_8"] = run_battery(LA_ANCHORS, synsets, sign_table, n_perm=args.n_perm, seed=args.seed, beta=args.beta)
        out["linear_a_dedup_7"] = run_battery(LA_DEDUP_7, synsets, sign_table, n_perm=args.n_perm, seed=args.seed, beta=args.beta)
        out["linear_a_dedup_9"] = run_battery(LA_DEDUP_9, synsets, sign_table, n_perm=args.n_perm, seed=args.seed, beta=args.beta)
        out["linear_a_dedup_12"] = run_battery(LA_DEDUP_12, synsets, sign_table, n_perm=args.n_perm, seed=args.seed, beta=args.beta)
        out["linear_a_dedup_11"] = run_battery(LA_DEDUP_11, synsets, sign_table, n_perm=args.n_perm, seed=args.seed, beta=args.beta)
        out["linear_a_dedup_14"] = run_battery(LA_DEDUP_14, synsets, sign_table, n_perm=args.n_perm, seed=args.seed, beta=args.beta)
        out["linear_a_dropk_5"] = run_battery(LA_DROPK_5, synsets, sign_table, n_perm=args.n_perm, seed=args.seed, beta=args.beta)
        no_loans = [x for x in LA_ANCHORS if x[0] not in ("A-KA-NU", "KU-NI-SU", "KA-DI")]
        out["linear_a_no_loans_5"] = run_battery(no_loans, synsets, sign_table, n_perm=args.n_perm, seed=args.seed, beta=args.beta)
        arith = [x for x in LA_ANCHORS if x[0] in ("KU-RO", "KI-RO")]
        out["linear_a_arith_2"] = run_battery(arith, synsets, sign_table, n_perm=args.n_perm, seed=args.seed, beta=args.beta)

    if args.json:
        print(json.dumps(out, indent=2))
        return 0

    print(f"=== Kernel J: Zero-Curation Automated Dictionary Audit (cap={cap}, beta={args.beta}, n_perm={args.n_perm}) ===")
    print("Raw auto-extracted candidate counts per concept:")
    for c, by_l in counts.items():
        print(f"  {c:<8} " + "  ".join(f"{l}={n}" for l, n in by_l.items()))
    for label in (
        "calibration_linear_b",
        "calibration_linear_b_ext9",
        "linear_a_full_8",
        "linear_a_dedup_7",
        "linear_a_dedup_9",
        "linear_a_dedup_12",
        "linear_a_dedup_11",
        "linear_a_dedup_14",
        "linear_a_dropk_5",
        "linear_a_no_loans_5",
        "linear_a_arith_2",
    ):
        if label not in out:
            continue
        b = out[label]
        print(f"\n--- {label} (n={b['n_anchors']}, winner={b['winner']}, ΔLL={b['delta_ll']:+.3f}) ---")
        for l, d in sorted(b["languages"].items(), key=lambda kv: -kv[1]["ll"]):
            c_str = (
                f"  Z_concept={d['z_concept']:+6.2f} p_concept={d['p_concept']:.5f} (n={d['n_concept_perms']})"
                if d["p_concept"] is not None
                else ""
            )
            print(f"  {l:<12} LL={d['ll']:+8.3f}  null={d['null_mean']:+8.3f}±{d['null_sd']:.3f}  Z={d['z_perm']:+6.2f}  p={d['p_perm']:.5f}{c_str}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
