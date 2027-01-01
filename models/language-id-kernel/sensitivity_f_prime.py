"""Exploratory Post-Registration Ligature Sensitivity & Multi-Domain Models (Tests F' & F'').

Evaluates expanded pre-linguistic Linear A commodity/entity ligature tiers (n = 10 -> 36,
plus an explicitly disclosed MA+RU WOOL monogram tier at n = 37) without altering signed
acrophony_f.py or SIGNATURE.txt.

Part 1 (Test F'): Frozen-Synset Sensitivity Study (exact mirror of sensitivity_d_prime.py).
  Evaluates Core-4 single-adjunct and compound tiers (n = 10 -> 26, plus strictly held-out
  new-only tiers) using acrophony_f.py's 100% FROZEN COMMODITY_SYNSETS and 12-series grid null.

Part 2 (Test F''): Equal-Capacity 5-Language Steelman Multi-Domain + Multi-Syllable Model.
  Evaluates semitic, greek, anatolian, hurrian, and egyptian across 10 pictographically fixed
  domains (380 primary-source-verified Bronze Age entries, strictly equal capacity K per domain)
  with:
    - Unique-acrophone deduplication + exact partition-function normalization (log Z_59 for
      1-syllable acrophones; log Z_3481 for 2-syllable ligatures SUS+SI+RE and MA+RU),
      eliminating multiplicity (+log m) and breadth-offset biases.
    - Expanded Linear B -> Greek calibration gates (n = 6 original, n = 16 rock-solid,
      n = 18 verified across 6 domains).
    - Four independent nulls (B = 10,000): 13-series grid permutation (including ZERO),
      full 59-sign CV permutation, domain-assignment permutation, and a 6th Uniform-59
      random substrate baseline.
    - Deduplicated (A, VESSEL) (*404+A / *407+A -> single pair), Zero-LB-Overlap, Undotted,
      No-Fraction-Rival (-VIN+SA, -HIDE+SA, -OLE+E), Strict-Vessel (-TI+*412VAS), LODO,
      temperature (beta in {3.0, 4.5, 6.0}), and Protocol C consonant-series-only controls.

NEVER alters acrophony_f.py or SIGNATURE.txt. Runs self-contained on a fresh clone.

Attribution: di Mino
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
for _p in (str(HERE), str(HERE / "render")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import acrophony_f as af  # noqa: E402
import anchors_d as ad    # noqa: E402
import c_align as ca      # noqa: E402
import c_render as cr     # noqa: E402

SIGNATURE = HERE / "SIGNATURE.txt"
ACROPHONY_F_PATH = HERE / "acrophony_f.py"
SYNSETS_PATH = HERE / "steelman_ligature_synsets.json"
DEFAULT_LEDGER = HERE / "runs" / "kernel-f-sensitivity-2026-12-08.json"

CONSONANT_SERIES_12 = af.CONSONANT_SERIES
SERIES_13 = af.CONSONANT_SERIES + ("",)
LANGS_4 = ("semitic", "greek", "anatolian", "hurrian")
LANGS_5 = ("semitic", "greek", "anatolian", "hurrian", "egyptian")
ARM_MAP = {
    "semitic": "semitic",
    "greek": "greek",
    "anatolian": "luwian",
    "hurrian": "hurrian",
    "egyptian": "egyptian",
}

Key = tuple[str, str]
Item = tuple[list[str], str, str]

# ---------------------------------------------------------------------------
# Embedded Pre-Linguistic Linear A Ligature Tiers (T3-clean: corpus + pictograph only)
# ---------------------------------------------------------------------------

# Tier 0: Exact frozen acrophony_f.py baseline (n = 10; 0/10 DAMOS Linear B overlap)
TIER_0_BASE_10: list[Item] = [
    (["KU"], "GRAIN", "GRA+KU"),
    (["PA"], "GRAIN", "GRA+PA"),
    (["QE"], "GRAIN", "GRA+QE"),
    (["KI"], "OIL", "OLE+KI"),
    (["MI"], "OIL", "OLE+MI"),
    (["DI"], "OIL", "OLE+DI"),
    (["TA"], "OIL", "OLE+TA"),
    (["NE"], "OIL", "OLE+NE"),
    (["RI"], "OIL", "OLE+RI"),
    (["RA"], "WINE", "VIN+RA"),
]

# Tier 1: New intact strict-LB single-adjunct ligatures on the original 4 domains (n = 14)
TIER_1_CORE4_STRICT: list[Item] = [
    (["DA"], "GRAIN", "GRA+DA"),
    (["A"], "OIL", "OLE+A"),
    (["E"], "OIL", "OLE+E"),
    (["RA"], "OIL", "OLE+RA"),
    (["TU"], "OIL", "OLE+TU"),
    (["U"], "OIL", "OLE+U"),
    (["KU"], "TEXTILE", "TELA+KU"),
    (["SE"], "TEXTILE", "TELA+SE"),
    (["TE"], "TEXTILE", "TELA+TE"),
    (["KA"], "WINE", "VIN+KA"),
    (["SA"], "WINE", "VIN+SA"),
    (["TE"], "WINE", "VIN+TE"),
    (["WA"], "WINE", "VIN+WA"),
    (["WI"], "WINE", "VINb+WI"),
]

# Tier 2: Deduplicated new unique (adjunct, domain) pairs from Core-4 double-adjunct compounds (n = 2)
# From OLE+KI+ME (ME new; KI already in Tier 0) and OLE+QE+DI (QE new; DI already in Tier 0)
TIER_2_CORE4_COMPOUND_NEW: list[Item] = [
    (["ME"], "OIL", "OLE+KI+ME[ME]"),
    (["QE"], "OIL", "OLE+QE+DI[QE]"),
]

# Tier 3: Deduplicated clean pictographic-domain ligatures (n = 10; *404+A / *407+A deduplicated
# to single (A, VESSEL) and HIDE+SA+B / HIDE+SA+L deduplicated to single (SA, HIDE))
TIER_3_NEW_DOMAINS_DEDUP_10: list[Item] = [
    (["A"], "VESSEL", "*404/*407+A"),
    (["KE"], "VESSEL", "*406VAS+KE"),
    (["SU"], "VESSEL", "*413+SU"),
    (["TI"], "VESSEL", "TI+*412VAS"),
    (["TU"], "OLIVE", "*OLIV+TU"),
    (["KU"], "LIVESTOCK", "CAPm+KU"),
    (["SA"], "HIDE", "HIDE+SA[B/L]"),
    (["SI"], "LIVESTOCK", "QI+SI"),
    (["SI", "RE"], "LIVESTOCK", "SUS+SI+RE"),
    (["KA"], "PERSONNEL", "VIR+KA"),
]

# Disclosed 2-syllable full-word monogram (LB LANA ancestor; kept separate from F2_FULL_36)
MARU_ITEM: Item = (["MA", "RU"], "WOOL", "MA+RU")

# Epigraphic & DAMOS Linear B overlap hygiene flags
LB_OVERLAP_T1 = frozenset({"OLE+A", "OLE+RA", "TELA+KU", "TELA+TE"})
LB_OVERLAP_T3 = frozenset({"SUS+SI+RE"})
DOTTED_T1 = frozenset({"TELA+SE"})
FRAC_HOMOGRAPH_T1 = frozenset({"OLE+E"})
FRAC_RIVAL_SALGARELLA = frozenset({"OLE+E", "VIN+SA", "HIDE+SA[B/L]"})
CONTENTS_AMBIGUOUS_VESSEL = frozenset({"TI+*412VAS"})


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def parse_item_keys(adjuncts: list[str], sign_table: dict) -> list[Key]:
    out: list[Key] = []
    for adj in adjuncts:
        ks = ca.keys(adj, sign_table)
        if len(ks) != 1 or not isinstance(ks[0], tuple) or len(ks[0]) != 2:
            raise ValueError(f"Non-CV adjunct key {adj!r} -> {ks!r}")
        out.append(ks[0])
    return out


def build_steelman_tables(synsets_json: dict, tables: cr.Tables) -> dict:
    """Load and live-verify all synset entries against render/c_render.py."""
    out: dict[str, dict[str, list[dict]]] = {}
    for dom, dinfo in synsets_json["domains"].items():
        cap = dinfo["capacity_k"]
        out[dom] = {}
        for lang in LANGS_5:
            raw_list = dinfo["languages"][lang]
            if len(raw_list) != cap:
                raise ValueError(f"Unequal capacity in {dom}/{lang}: {len(raw_list)} != {cap}")
            arm = ARM_MAP[lang]
            entries = []
            for e in raw_list:
                segs = tuple(e["segments"])
                w_plene = cr.word(segs, arm, tables, "plene")
                w_omit = cr.word(segs, arm, tables, "omission")
                if not w_plene or not w_omit:
                    raise ValueError(f"c_render returned empty for {dom}/{lang}/{e['headword']}")
                if [list(k) for k in w_plene] != e["rendered_plene"]:
                    raise ValueError(f"Plene render drift on {dom}/{lang}/{e['headword']}")
                if [list(k) for k in w_omit] != e["rendered_omission"]:
                    raise ValueError(f"Omission render drift on {dom}/{lang}/{e['headword']}")
                if list(w_plene[0]) != e["rendered_acrophone"]:
                    raise ValueError(f"Acrophone render drift on {dom}/{lang}/{e['headword']}")
                entries.append({
                    "headword": e["headword"],
                    "gloss": e["gloss"],
                    "acro": tuple(w_plene[0]),
                    "plene": tuple(w_plene),
                    "omit": tuple(w_omit),
                })
            out[dom][lang] = entries
    return out


def syll_distance(x: Key, y: Key, consonant_only: bool = False) -> float:
    if consonant_only:
        return 0.0 if x[0] == y[0] else 1.0
    return af.syll_distance(x, y)


def word_distance(obs: tuple[Key, ...], plene: tuple[Key, ...], omit: tuple[Key, ...], consonant_only: bool = False) -> float:
    if not consonant_only:
        return min(ad.cv_distance(list(obs), list(plene)), ad.cv_distance(list(obs), list(omit)))
    # Consonant-series-only alignment (zero vowel weight, matching Protocol C)
    def c_dist(w1: tuple[Key, ...], w2: tuple[Key, ...]) -> float:
        m = max(len(w1), len(w2))
        if m == 0:
            return 1.0
        cost = 0.0
        for i in range(min(len(w1), len(w2))):
            if w1[i][0] != w2[i][0]:
                cost += 1.0
        cost += abs(len(w1) - len(w2))
        return cost / m
    return min(c_dist(obs, plene), c_dist(obs, omit))


def precompute_logp_tables(
    st_tables: dict,
    all_keys: list[Key],
    beta: float = 6.0,
    consonant_only: bool = False,
) -> tuple[dict, dict, dict]:
    """Precompute exact normalized log P(k | dom, lang) over all 59 CV keys (and 3,481 2-syl pairs
    for domains with 2-syllable ligatures), using deduplicated unique acrophones/words.

    Returns (logp_1syl, raw_1syl, logp_2syl) where:
      - logp_1syl[dom][lang][k] = log P(k | dom, lang) summing to 1.0 over all_keys (n=59)
      - raw_1syl[dom][lang][k]  = unnormalized log-mean-exp over deduplicated acrophones
      - logp_2syl[dom][lang]    = {"log_z": float, "unique_words": list[tuple[plene, omit]]}
    """
    logp_1syl: dict[str, dict[str, dict[Key, float]]] = {}
    raw_1syl: dict[str, dict[str, dict[Key, float]]] = {}
    logp_2syl: dict[str, dict[str, dict]] = {}
    two_syl_doms = {"LIVESTOCK", "WOOL"}

    for dom, by_lang in st_tables.items():
        logp_1syl[dom] = {}
        raw_1syl[dom] = {}
        if dom in two_syl_doms:
            logp_2syl[dom] = {}
        for lang in LANGS_5:
            cands = by_lang[lang]
            uniq_acros = sorted(set(c["acro"] for c in cands))
            raw_map: dict[Key, float] = {}
            for k in all_keys:
                dists = [syll_distance(k, c, consonant_only=consonant_only) for c in uniq_acros]
                mx = max(-beta * d for d in dists)
                raw_map[k] = mx + math.log(sum(math.exp(-beta * d - mx) for d in dists) / len(dists))
            mx_z = max(raw_map.values())
            log_z = mx_z + math.log(sum(math.exp(v - mx_z) for v in raw_map.values()))
            raw_1syl[dom][lang] = raw_map
            logp_1syl[dom][lang] = {k: v - log_z for k, v in raw_map.items()}

            if dom in two_syl_doms:
                uniq_words = sorted(set((c["plene"], c["omit"]) for c in cands))
                # Exact partition function over all 59 x 59 = 3,481 ordered 2-sign sequences
                vals = []
                for k1 in all_keys:
                    for k2 in all_keys:
                        obs = (k1, k2)
                        ds = [word_distance(obs, p, o, consonant_only=consonant_only) for p, o in uniq_words]
                        mx_w = max(-beta * d for d in ds)
                        vals.append(mx_w + math.log(sum(math.exp(-beta * d - mx_w) for d in ds) / len(ds)))
                mx_z2 = max(vals)
                log_z2 = mx_z2 + math.log(sum(math.exp(v - mx_z2) for v in vals))
                logp_2syl[dom][lang] = {"log_z": log_z2, "unique_words": uniq_words}

    return logp_1syl, raw_1syl, logp_2syl


def score_2syl_norm(
    obs: tuple[Key, ...],
    dom: str,
    lang: str,
    logp_2syl: dict,
    beta: float = 6.0,
    consonant_only: bool = False,
) -> tuple[float, float]:
    info = logp_2syl[dom][lang]
    uniq_words = info["unique_words"]
    ds = [word_distance(obs, p, o, consonant_only=consonant_only) for p, o in uniq_words]
    mx = max(-beta * d for d in ds)
    raw = mx + math.log(sum(math.exp(-beta * d - mx) for d in ds) / len(ds))
    return raw - info["log_z"], raw


def score_items_fast(
    parsed: list[tuple[tuple[Key, ...], str, str]],
    lang: str,
    logp_1syl: dict,
    logp_2syl: dict,
    beta: float = 6.0,
    consonant_only: bool = False,
) -> float:
    tot = 0.0
    for ks, dom, _ in parsed:
        if len(ks) == 1:
            tot += logp_1syl[dom][lang][ks[0]]
        else:
            lp, _ = score_2syl_norm(ks, dom, lang, logp_2syl, beta=beta, consonant_only=consonant_only)
            tot += lp
    return tot


def permute_item_series(ks: tuple[Key, ...], mp: dict[str, str], valid_keys: set[Key], fallback_keys: dict[str, list[Key]]) -> tuple[Key, ...]:
    """Permute consonant series (including ZERO). If a mapped (C', V) pair is absent from the
    59-key Linear A syllabary (e.g., ('Q', 'u') or ('J', 'i')), map deterministically to the
    same-consonant nearest vowel inside valid_keys so logp lookup stays exact over valid_keys."""
    out = []
    for c, v in ks:
        nc = mp.get(c, c)
        cand = (nc, v)
        if cand in valid_keys:
            out.append(cand)
        else:
            # Nearest valid vowel in that series (a/e/i/o/u order preference matching vowel proximity)
            cands = fallback_keys[nc]
            v_pref = {"a": "aeiou", "e": "eiaou", "i": "ieaou", "o": "ouaei", "u": "uoaei"}.get(v, "aeiou")
            chosen = min(cands, key=lambda kv: v_pref.index(kv[1]) if kv[1] in v_pref else 9)
            out.append(chosen)
    return tuple(out)


# ---------------------------------------------------------------------------
# PART 1: FROZEN TEST F' SENSITIVITY STUDY (100% UNMODIFIED acrophony_f.py SYNSETS)
# ---------------------------------------------------------------------------

def run_frozen_f_prime(
    tables: cr.Tables,
    sign_table: dict,
    n_perm: int = 10000,
    seed: int = 20261122,
    beta: float = 6.0,
) -> dict:
    acros = af.build_acrophones(tables)

    t0 = [(x[0][0], x[1], x[2]) for x in TIER_0_BASE_10]
    t1_all = [(x[0][0], x[1], x[2]) for x in TIER_1_CORE4_STRICT]
    t1_ultra = [x for x in t1_all if x[2] not in (LB_OVERLAP_T1 | DOTTED_T1 | FRAC_HOMOGRAPH_T1)]
    t1_zero_lb = [x for x in t1_all if x[2] not in LB_OVERLAP_T1]
    t2_new = [(x[0][0], x[1], x[2]) for x in TIER_2_CORE4_COMPOUND_NEW]

    tiers = [
        ("F_BASE_10", t0, "Signed Test F baseline (n=10; bit-for-bit parity with acrophony_f.py)"),
        ("F_NEW_ULTRA_8", t1_ultra, "STRICT OOS HELD-OUT: 8 new Zero-LB, Undotted, Non-OLE+E Core-4 only"),
        ("F_NEW_ONLY_14", t1_all, "STRICT OOS HELD-OUT: all 14 new Tier-1 Core-4 ligatures only"),
        ("F_CORE4_ULTRA_18", t0 + t1_ultra, "Base 10 + 8 Ultra-strict new Core-4 (Zero-LB, Undotted, Non-OLE+E)"),
        ("F_CORE4_ZERO_LB_20", t0 + t1_zero_lb, "Base 10 + 10 Zero-LB Core-4"),
        ("F_CORE4_ALL_24", t0 + t1_all, "Base 10 + all 14 Tier-1 Core-4 single adjuncts"),
        ("F_CORE4_COMPOUNDS_26", t0 + t1_all + t2_new, "Core-4 All 24 + 2 new unique compound adjuncts (ME, QE on OIL)"),
    ]

    results = {}
    for name, items, scope in tiers:
        parsed = [(ca.keys(adj, sign_table)[0], dom, tok) for adj, dom, tok in items]
        obs = {l: af.score_ligatures([(k, d) for k, d, _ in parsed], acros, l, beta=beta) for l in LANGS_4}

        # Exact 12-series consonant-grid permutation (bit-for-bit parity with acrophony_f.py)
        rng = random.Random(seed)
        ps = {l: [] for l in LANGS_4}
        ge = {l: 0 for l in LANGS_4}
        for _ in range(n_perm):
            shuf = list(CONSONANT_SERIES_12)
            rng.shuffle(shuf)
            mp = dict(zip(CONSONANT_SERIES_12, shuf))
            pligs = [((mp.get(k[0], k[0]), k[1]), d) for k, d, _ in parsed]
            for l in LANGS_4:
                ll = af.score_ligatures(pligs, acros, l, beta=beta)
                ps[l].append(ll)
                if ll >= obs[l] - 1e-12:
                    ge[l] += 1

        # Domain-assignment permutation null
        rng_d = random.Random(seed + 1)
        doms = [d for _, d, _ in parsed]
        ks_only = [k for k, _, _ in parsed]
        ge_d = {l: 0 for l in LANGS_4}
        for _ in range(n_perm):
            d_shuf = list(doms)
            rng_d.shuffle(d_shuf)
            dligs = list(zip(ks_only, d_shuf))
            for l in LANGS_4:
                ll = af.score_ligatures(dligs, acros, l, beta=beta)
                if ll >= obs[l] - 1e-12:
                    ge_d[l] += 1

        lang_out = {}
        for l in LANGS_4:
            arr = ps[l]
            mu = sum(arr) / len(arr)
            sd = math.sqrt(sum((x - mu) ** 2 for x in arr) / len(arr)) or 1e-9
            lang_out[l] = {
                "ll": round(obs[l], 4),
                "z_perm": round((obs[l] - mu) / sd, 3),
                "p_perm": round((1 + ge[l]) / (n_perm + 1), 5),
                "p_domain": round((1 + ge_d[l]) / (n_perm + 1), 5),
            }
        ranked = sorted(LANGS_4, key=lambda l: -obs[l])
        dll = obs[ranked[0]] - obs[ranked[1]]
        results[name] = {
            "tier": name,
            "scope": scope,
            "n": len(items),
            "winner": ranked[0],
            "runner_up": ranked[1],
            "delta_ll": round(dll, 4),
            "log10_bf": round(dll / math.log(10), 2),
            "languages": lang_out,
        }
    return results


# ---------------------------------------------------------------------------
# PART 2: NORMALIZED 5-LANGUAGE STEELMAN MODEL (TEST F'')
# ---------------------------------------------------------------------------

def eval_f2_tier(
    name: str,
    scope: str,
    raw_items: list[Item],
    st_tables: dict,
    sign_table: dict,
    all_keys: list[Key],
    logp_1syl: dict,
    raw_1syl: dict,
    logp_2syl: dict,
    n_perm: int = 10000,
    seed: int = 20261122,
    beta: float = 6.0,
    consonant_only: bool = False,
    want_details: bool = False,
) -> dict:
    valid_keys = set(all_keys)
    fallback_keys: dict[str, list[Key]] = {}
    for k in all_keys:
        fallback_keys.setdefault(k[0], []).append(k)

    parsed = [(tuple(parse_item_keys(adjs, sign_table)), dom, tok) for adjs, dom, tok in raw_items]
    obs = {l: score_items_fast(parsed, l, logp_1syl, logp_2syl, beta=beta, consonant_only=consonant_only) for l in LANGS_5}

    # Exact Uniform-59 (and Uniform-3481 for 2-syl) 6th random substrate baseline
    n_keys = len(all_keys)
    ll_unif = -sum(len(ks) * math.log(n_keys) for ks, _, _ in parsed)

    # Also compute unnormalized dedup raw LL for reference
    raw_obs = {}
    for l in LANGS_5:
        tot_r = 0.0
        for ks, dom, _ in parsed:
            if len(ks) == 1:
                tot_r += raw_1syl[dom][l][ks[0]]
            else:
                _, r2 = score_2syl_norm(ks, dom, l, logp_2syl, beta=beta, consonant_only=consonant_only)
                tot_r += r2
        raw_obs[l] = tot_r

    # Null 1: 13-Series Grid Permutation (including ZERO vowel-initial series!)
    rng13 = random.Random(seed)
    ps13 = {l: [] for l in LANGS_5}
    ge13 = {l: 0 for l in LANGS_5}
    for _ in range(n_perm):
        shuf = list(SERIES_13)
        rng13.shuffle(shuf)
        mp = dict(zip(SERIES_13, shuf))
        pitems = [(permute_item_series(ks, mp, valid_keys, fallback_keys), dom, tok) for ks, dom, tok in parsed]
        for l in LANGS_5:
            ll = score_items_fast(pitems, l, logp_1syl, logp_2syl, beta=beta, consonant_only=consonant_only)
            ps13[l].append(ll)
            if ll >= obs[l] - 1e-12:
                ge13[l] += 1

    # Null 2: Full 59-Sign CV Syllabary Bijection Permutation
    rng59 = random.Random(seed + 19)
    ps59 = {l: [] for l in LANGS_5}
    ge59 = {l: 0 for l in LANGS_5}
    for _ in range(n_perm):
        shuf_k = list(all_keys)
        rng59.shuffle(shuf_k)
        kmp = dict(zip(all_keys, shuf_k))
        pitems59 = [(tuple(kmp[k] for k in ks), dom, tok) for ks, dom, tok in parsed]
        for l in LANGS_5:
            ll = score_items_fast(pitems59, l, logp_1syl, logp_2syl, beta=beta, consonant_only=consonant_only)
            ps59[l].append(ll)
            if ll >= obs[l] - 1e-12:
                ge59[l] += 1

    # Null 3: Domain-Assignment Permutation (shuffling domain labels across 1-syllable items;
    # 2-syllable items stay in place so domain-shuffle never crosses 1-syl/2-syl dimension)
    rng_d = random.Random(seed + 7)
    idx_1syl = [i for i, (ks, _, _) in enumerate(parsed) if len(ks) == 1]
    doms_1syl = [parsed[i][1] for i in idx_1syl]
    n_unique_doms = len(set(dom for _, dom, _ in parsed))
    n_unique_1syl_doms = len(set(doms_1syl))
    ps_d = {l: [] for l in LANGS_5}
    ge_d = {l: 0 for l in LANGS_5}
    if n_unique_1syl_doms >= 2:
        for _ in range(n_perm):
            d_shuf = list(doms_1syl)
            rng_d.shuffle(d_shuf)
            ditems = list(parsed)
            for pos, new_d in zip(idx_1syl, d_shuf):
                ks, _, tok = parsed[pos]
                ditems[pos] = (ks, new_d, tok)
            for l in LANGS_5:
                ll = score_items_fast(ditems, l, logp_1syl, logp_2syl, beta=beta, consonant_only=consonant_only)
                ps_d[l].append(ll)
                if ll >= obs[l] - 1e-12:
                    ge_d[l] += 1

    lang_out = {}
    for l in LANGS_5:
        mu13 = sum(ps13[l]) / len(ps13[l])
        sd13 = math.sqrt(sum((x - mu13) ** 2 for x in ps13[l]) / len(ps13[l])) or 1e-9
        mu59 = sum(ps59[l]) / len(ps59[l])
        sd59 = math.sqrt(sum((x - mu59) ** 2 for x in ps59[l]) / len(ps59[l])) or 1e-9
        if n_unique_1syl_doms >= 2:
            mu_d = sum(ps_d[l]) / len(ps_d[l])
            sd_d = math.sqrt(sum((x - mu_d) ** 2 for x in ps_d[l]) / len(ps_d[l])) or 1e-9
            z_dom = round((obs[l] - mu_d) / sd_d, 3)
            p_dom = round((1 + ge_d[l]) / (n_perm + 1), 5)
        else:
            z_dom, p_dom = None, None
        lang_out[l] = {
            "ll": round(obs[l], 4),
            "raw_ll": round(raw_obs[l], 4),
            "z_perm_13": round((obs[l] - mu13) / sd13, 3),
            "p_perm_13": round((1 + ge13[l]) / (n_perm + 1), 5),
            "z_perm_59": round((obs[l] - mu59) / sd59, 3),
            "p_perm_59": round((1 + ge59[l]) / (n_perm + 1), 5),
            "z_domain": z_dom,
            "p_domain": p_dom,
        }

    ranked = sorted(LANGS_5, key=lambda l: -obs[l])
    dll = obs[ranked[0]] - obs[ranked[1]]
    dll_unif = obs[ranked[0]] - ll_unif

    # 6-way posterior for winner assuming conservative 1% prior on winner & 99% split equally over 5 rivals (incl. Unif-59)
    all6 = list(obs.values()) + [ll_unif]
    mx6 = max(all6)
    win_l = obs[ranked[0]]
    p_prior = 0.01
    r_prior = (1.0 - p_prior) / 5.0
    num = p_prior * math.exp(win_l - mx6)
    den = num + sum(r_prior * math.exp(v - mx6) for l_k, v in list(obs.items()) + [("unif59", ll_unif)] if l_k != ranked[0])
    post_6way_1pct = num / den

    out = {
        "tier": name,
        "scope": scope,
        "n": len(raw_items),
        "n_domains": n_unique_doms,
        "winner": ranked[0],
        "runner_up": ranked[1],
        "delta_ll": round(dll, 4),
        "log10_bf": round(dll / math.log(10), 2),
        "ll_unif59": round(ll_unif, 4),
        "delta_ll_vs_unif59": round(dll_unif, 4),
        "log10_bf_vs_unif59": round(dll_unif / math.log(10), 2),
        "posterior_6way_1pct_prior": round(post_6way_1pct, 5),
        "languages": lang_out,
    }
    if want_details:
        details = []
        for ks, dom, tok in parsed:
            row: dict = {"token": tok, "domain": dom, "n_syl": len(ks)}
            lls = {}
            for l in LANGS_5:
                cands = st_tables[dom][l]
                if len(ks) == 1:
                    lp = logp_1syl[dom][l][ks[0]]
                    best = min(cands, key=lambda c: syll_distance(ks[0], c["acro"], consonant_only=consonant_only))
                    bd = syll_distance(ks[0], best["acro"], consonant_only=consonant_only)
                else:
                    lp, _ = score_2syl_norm(ks, dom, l, logp_2syl, beta=beta, consonant_only=consonant_only)
                    best = min(cands, key=lambda c: word_distance(ks, c["plene"], c["omit"], consonant_only=consonant_only))
                    bd = word_distance(ks, best["plene"], best["omit"], consonant_only=consonant_only)
                lls[l] = lp
                row[l] = {"best_d": round(bd, 3), "best_word": best["headword"], "ll": round(lp, 4)}
            best_rival = max((l for l in LANGS_5 if l != "semitic"), key=lambda l: lls[l])
            row["sem_vs_best_rival_dll"] = round(lls["semitic"] - lls[best_rival], 4)
            row["best_rival"] = best_rival
            details.append(row)
        out["per_item"] = details
    return out


def fit_mixture(log_ratios: list[float]) -> tuple[float, float]:
    """Maximize sum log(1 + pi * (P_model/P_uniform - 1)) on the closed unit interval."""
    if not log_ratios or not all(map(math.isfinite, log_ratios)):
        raise ValueError("Expected finite per-item log ratios")
    slopes = [math.expm1(x) for x in log_ratios]
    if math.fsum(slopes) <= 0:
        return 0.0, 0.0
    if math.fsum(-math.expm1(-x) for x in log_ratios) >= 0:
        return math.fsum(log_ratios), 1.0
    # Concave log-likelihood. The derivative is monotone and changes sign inside (0, 1).
    lo, hi = 0.0, 1.0
    for _ in range(52):
        mid = (lo + hi) / 2
        if math.fsum(x / (1 + mid * x) for x in slopes) > 0:
            lo = mid
        else:
            hi = mid
    share = (lo + hi) / 2
    return math.fsum(math.log1p(share * x) for x in slopes), share


def mixture_slice(items, sign_table, logp_1, logp_2, beta):
    """One observation per domain and rendered sequence. Refit all arms after each deletion."""
    parsed = [(tuple(parse_item_keys(a, sign_table)), d, label) for a, d, label in items]
    if len({(ks, d) for ks, d, _ in parsed}) != len(parsed):
        raise ValueError("Repeated commodity and sign prediction")
    ratios = {
        lang: [score_items_fast([row], lang, logp_1, logp_2, beta=beta) + len(row[0]) * math.log(59)
               for row in parsed]
        for lang in LANGS_5
    }

    def compare(drop):
        keep = [i for i, (_, dom, _) in enumerate(parsed) if dom != drop]
        scores = {}
        for lang, values in ratios.items():
            selected = [values[i] for i in keep]
            gain, share = fit_mixture(selected)
            scores[lang] = {"fixed_gain": math.fsum(selected), "gain": gain, "share": share}
        first, second = sorted(LANGS_5, key=lambda lang: scores[lang]["gain"], reverse=True)[:2]
        gap = scores[first]["gain"] - scores[second]["gain"]
        return {"n": len(keep), "scores": scores, "winner": first if gap > 1e-9 else None,
                "runner_up": second if gap > 1e-9 else None, "margin": gap}

    full = compare(None)
    drops = {d: compare(d) for d in sorted({d for _, d, _ in parsed})}
    unstable = [d for d, row in drops.items() if row["winner"] != full["winner"] or row["margin"] < 3]
    return {"items": [label for _, _, label in parsed], "all": full, "drop": drops,
            "stable_at_3_nats": full["margin"] >= 3 and not unstable, "failed_drops": unstable}


# Broader sensitivity sample only. Preserve the order and separators in the edition.
WINE_CORPUS = HERE.parents[1] / "data/linear-a/corpus.json"
WINE_SIGLA = WINE_CORPUS.with_name("sigla_db.json")
WINE_ROWS = (
    ("ZA15a", 10, "ME-VIN", "ME", "ZA 15a", 14, "A507", "GORILA III p. 183, line 3"),
    ("ZA5a", 3, "VIN-SU", "SU", "ZA 5a", 3, "A593", "GORILA III pp. 152–153, line 1"),
)


def adjacent_wine(*, corpus=None, documents=None):
    """Verify the two observed sequences. Their function as qualifiers is a hypothesis."""
    if corpus is None:
        corpus = json.loads(WINE_CORPUS.read_text(encoding="utf-8"))
    if documents is None:
        documents = json.loads(WINE_SIGLA.read_text(encoding="utf-8"))["documents"]
    items, sources = [], []
    for key, index, form, adjunct, doc, pos, code, plate in WINE_ROWS:
        tokens = corpus.get(key, {}).get("transliteratedWords") or []
        entry = documents.get(doc, {})
        positions = [p for p in entry.get("positions", []) if p["position"] == pos]
        if tokens[index - 1:index] != [form] or sorted(form.split("-")) != sorted(["VIN", adjunct]):
            raise ValueError(f"Check the wine sequence on {key}")
        if entry.get("corpus_key") != key or len(positions) != 1:
            raise ValueError(f"Check the SigLA position on {key}")
        p = positions[0]
        if ([s["code"] for s in p["signs"]] != [code] or p["role"] != "logogram"
                or not (p["read"] and p["certain"] and p["role_certain"]) or p["hidden"] or p["erased"]):
            raise ValueError(f"Check the SigLA reading on {key}")
        items.append(([adjunct], "WINE", form))
        sources.append({"record": key, "token_1based": index, "form": form, "adjunct": adjunct,
                        "sigla_document": doc, "sigla_position": pos, "sigla_code": code, "plate": plate})
    return items, sources


def wine_comparison(primary, lb_items, sign_table, logp_1, logp_2, beta):
    additions, sources = adjacent_wine()

    def key(item):
        return item[1], tuple(parse_item_keys(item[0], sign_table))

    if set(map(key, additions)).intersection(map(key, lb_items)):
        raise ValueError("Wine prediction overlaps calibration")

    def fit(rows):
        return mixture_slice(rows, sign_table, logp_1, logp_2, beta)

    both = fit(primary + additions)
    if len(both["items"]) != 31 or both["drop"]["OIL"]["n"] != 21:
        raise ValueError("Review the membership of the expanded wine comparison")
    return {
        "sources": sources, "basis": "adjacent signs, either order, one prediction per commodity and adjunct",
        "omit_one": {item[2]: fit(primary + [other])["all"]
                     for item, other in (additions, additions[::-1])},
        "added_log_probabilities": {
            form: {lang: logp_1[domain][lang][parse_item_keys(ks, sign_table)[0]]
                   for lang in LANGS_5} for ks, domain, form in additions
        },
        "combined": both,
    }


def mixture_report(lb_items, specs, sign_table, logp_1, logp_2, beta, gates):
    """Descriptive sensitivity only. No new p-value or independent replication."""
    control = mixture_slice(lb_items, sign_table, logp_1, logp_2, beta)
    if control["all"]["winner"] != "greek":
        raise ValueError("The Linear B mixture failed to recover Greek")
    names = {"F2_BASE_10", "F2_ALL_ULTRA_29", "F2_OOS_ALL_NEW_ULTRA_19", "F2_FULL_36"}
    tiers = {name: mixture_slice(items, sign_table, logp_1, logp_2, beta)
             for name, items, _, _ in specs if name in names}
    if set(tiers) != names:
        raise ValueError("Incomplete mixture comparison")
    primary = next(rows for name, rows, _, _ in specs if name == "F2_ALL_ULTRA_29")
    wine = wine_comparison(primary, lb_items, sign_table, logp_1, logp_2, beta)
    if wine["combined"]["drop"]["WINE"] != tiers["F2_ALL_ULTRA_29"]["drop"]["WINE"]:
        raise ValueError("Only the wine domain may change")
    tiers["F2_LIGATURES_AND_SIGNS_31"] = wine.pop("combined")
    files = ("../../data/linear-a/corpus.json", "../../data/linear-a/sigla_db.json",
             "acrophony_f.py", "sensitivity_f_prime.py", "steelman_ligature_synsets.json",
             "SIGNATURE.txt", "render/c_align.py", "render/c_render.py", "render/series.json",
             "render/series-a5-proposed.json", "render/signs-a5-proposed.json")
    return {"mode": "retrospective", "promotion_allowed": False, "beta": beta,
            "input_sha256": {p: _sha256(HERE / p) for p in files},
            "stable_margin_nats": 3, "linear_b_fixed_gates": gates,
            "linear_b": control, "linear_a": tiers, "wine_signs": wine}


def run_all(
    n_perm: int = 10000,
    n_perm_ablation: int = 2000,
    seed: int = 20261122,
    beta: float = 6.0,
    *, mixture_only: bool = False,
) -> dict:
    if mixture_only and (not SIGNATURE.is_file() or (n_perm, seed, beta) != (10000, 20261122, 6.0)):
        raise ValueError("The mixture requires the signature and the default calibration")
    synsets = json.loads(SYNSETS_PATH.read_text(encoding="utf-8"))
    tables = cr.load_tables()
    sign_table = ca.load_signs()
    all_keys = sorted({k for k in sign_table.values() if isinstance(k, tuple) and len(k) == 2})
    st_tables = build_steelman_tables(synsets, tables)

    logp_1, raw_1, logp_2 = precompute_logp_tables(st_tables, all_keys, beta=beta, consonant_only=False)

    # Part 1: Frozen Test F' sensitivity ladder
    if not mixture_only:
        f_prime = run_frozen_f_prime(tables, sign_table, n_perm=n_perm, seed=seed, beta=beta)

    # Part 2A: Linear B -> Greek calibration gates (n=6 original, n=16 rock-solid, n=18 verified)
    lb_base_6: list[Item] = [([adj], dom, f"{dom}+{adj}") for adj, dom in af.LINEAR_B_LIGATURES]
    lb_all_18: list[Item] = [([x["adjunct"]], x["domain"], x["ligature"]) for x in synsets["linear_b_calibration_gate"]["items"]]
    lb_rock_16: list[Item] = [
        ([x["adjunct"]], x["domain"], x["ligature"])
        for x in synsets["linear_b_calibration_gate"]["items"]
        if x.get("certainty") == "rock_solid"
    ]

    cal_gates = {
        "LB_CAL_BASE_6": eval_f2_tier("LB_CAL_BASE_6", "Original 6 Linear B ligatures (3 domains)", lb_base_6, st_tables, sign_table, all_keys, logp_1, raw_1, logp_2, n_perm=n_perm, seed=seed, beta=beta),
        "LB_CAL_ROCK_SOLID_16": eval_f2_tier("LB_CAL_ROCK_SOLID_16", "16 rock-solid Greek Linear B ligatures (6 domains)", lb_rock_16, st_tables, sign_table, all_keys, logp_1, raw_1, logp_2, n_perm=n_perm, seed=seed, beta=beta),
        "LB_CAL_VERIFIED_18": eval_f2_tier("LB_CAL_VERIFIED_18", "18 verified Greek Linear B ligatures (6 domains; 16 rock-solid + 2 probable)", lb_all_18, st_tables, sign_table, all_keys, logp_1, raw_1, logp_2, n_perm=n_perm, seed=seed, beta=beta),
    }

    # Part 2B: Linear A deduplicated multi-domain & multi-syllable ladder
    t0 = TIER_0_BASE_10
    t1_all = TIER_1_CORE4_STRICT
    t1_ultra = [x for x in t1_all if x[2] not in (LB_OVERLAP_T1 | DOTTED_T1 | FRAC_HOMOGRAPH_T1)]
    t1_zero_lb = [x for x in t1_all if x[2] not in LB_OVERLAP_T1]
    t2_new = TIER_2_CORE4_COMPOUND_NEW
    t3_dedup_10 = TIER_3_NEW_DOMAINS_DEDUP_10
    t3_zero_lb_9 = [x for x in t3_dedup_10 if x[2] not in LB_OVERLAP_T3]

    ultra_29 = t0 + t1_ultra + t2_new + t3_zero_lb_9
    no_frac_27 = [x for x in ultra_29 if x[2] not in FRAC_RIVAL_SALGARELLA]
    strict_ves_28 = [x for x in ultra_29 if x[2] not in CONTENTS_AMBIGUOUS_VESSEL]
    zero_lb_31 = t0 + t1_zero_lb + t2_new + t3_zero_lb_9
    full_36 = t0 + t1_all + t2_new + t3_dedup_10
    full_37_maru = full_36 + [MARU_ITEM]
    oos_all_new_19 = t1_ultra + t2_new + t3_zero_lb_9

    f2_specs = [
        ("F2_BASE_10", t0, "Original 10 Test F ligatures on P0-clean 5-lang Steelman synsets (3 domains)", False),
        ("F2_OOS_NEW_CORE4_ULTRA_8", t1_ultra, "STRICT OOS HELD-OUT: 8 Zero-LB, Undotted, Non-OLE+E new Core-4 only", False),
        ("F2_OOS_NEW_CORE4_14", t1_all, "STRICT OOS HELD-OUT: all 14 new Tier-1 Core-4 ligatures only", False),
        ("F2_OOS_NEW_DOMAINS_10", t3_dedup_10, "STRICT OOS HELD-OUT: 10 deduplicated new-domain ligatures only (incl. 2-syl SUS+SI+RE)", False),
        ("F2_OOS_NEW_DOMAINS_ZERO_LB_9", t3_zero_lb_9, "STRICT OOS HELD-OUT: 9 deduplicated Zero-LB new-domain ligatures only", False),
        ("F2_OOS_ALL_NEW_ULTRA_19", oos_all_new_19, "STRICT OOS HELD-OUT: all 19 brand-new Zero-LB Undotted Non-OLE+E ligatures (0/10 Base-10)", False),
        ("F2_CORE4_ULTRA_18", t0 + t1_ultra, "Base 10 + 8 Ultra-strict new Core-4 (Zero-LB, Undotted, Non-OLE+E)", False),
        ("F2_CORE4_ZERO_LB_20", t0 + t1_zero_lb, "Base 10 + 10 Zero-LB Core-4", False),
        ("F2_CORE4_COMPOUNDS_26", t0 + t1_all + t2_new, "Core-4 All 24 + 2 new unique compound adjuncts (ME, QE on OIL)", False),
        ("F2_ALL_ULTRA_29", ultra_29, "PRIMARY CLEAN TIER: 29 Zero-LB, Undotted, Non-OLE+E, (A,VESSEL)-dedup across 8 domains", True),
        ("F2_ALL_NO_FRAC_RIVAL_27", no_frac_27, "Ultra-29 minus Salgarella (2020) fraction rivals VIN+SA & HIDE+SA (n=27)", False),
        ("F2_ALL_STRICT_VESSEL_28", strict_ves_28, "Ultra-29 minus contents-ambiguous TI+*412VAS (n=28)", False),
        ("F2_ALL_ZERO_LB_31", zero_lb_31, "All 31 Zero-LB deduplicated ligatures across 9 domains", False),
        ("F2_FULL_36", full_36, "All 36 clean deduplicated pre-linguistic ligatures across 9 domains (incl. LB overlaps)", False),
        ("F2_FULL_37_WITH_MARU", full_37_maru, "All 37 incl. 2-syl MA+RU (WOOL monogram; anti-circularity disclosure)", True),
    ]

    if mixture_only:
        if len(all_keys) != 59 or any(
            g["winner"] != "greek" or max(g["languages"]["greek"][p] for p in ("p_perm_13", "p_perm_59", "p_domain")) >= 0.05
            for g in cal_gates.values()
        ):
            raise ValueError("The 59-key Linear B calibration must identify Greek")
        return mixture_report(lb_all_18, f2_specs, sign_table, logp_1, logp_2, beta, cal_gates)

    f2_ladder = {}
    for name, items, scope, want_det in f2_specs:
        f2_ladder[name] = eval_f2_tier(
            name, scope, items, st_tables, sign_table, all_keys,
            logp_1, raw_1, logp_2, n_perm=n_perm, seed=seed, beta=beta, want_details=want_det,
        )

    # Part 3A: LODO on Primary F2_ALL_ULTRA_29 (8 domains)
    lodo_ultra29 = {}
    for drop_dom in sorted({d for _, d, _ in ultra_29}):
        sub = [x for x in ultra_29 if x[1] != drop_dom]
        lodo_ultra29[drop_dom] = eval_f2_tier(
            f"LODO_drop_{drop_dom}", f"F2_ALL_ULTRA_29 minus {drop_dom}", sub,
            st_tables, sign_table, all_keys, logp_1, raw_1, logp_2,
            n_perm=n_perm_ablation, seed=seed, beta=beta,
        )

    # Part 3B: Temperature Sensitivity (beta in {3.0, 4.5, 6.0})
    beta_sweep = {}
    for b_val in (3.0, 4.5, 6.0):
        lp1_b, r1_b, lp2_b = precompute_logp_tables(st_tables, all_keys, beta=b_val, consonant_only=False)
        b_key = f"beta_{b_val}"
        beta_sweep[b_key] = {}
        for tname, titems in [
            ("LB_CAL_VERIFIED_18", lb_all_18),
            ("F2_BASE_10", t0),
            ("F2_ALL_ULTRA_29", ultra_29),
            ("F2_ALL_ZERO_LB_31", zero_lb_31),
            ("F2_FULL_36", full_36),
        ]:
            beta_sweep[b_key][tname] = eval_f2_tier(
                tname, f"beta={b_val}", titems, st_tables, sign_table, all_keys,
                lp1_b, r1_b, lp2_b, n_perm=n_perm_ablation, seed=seed, beta=b_val,
            )

    # Part 3C: Protocol C Consonant-Series-Only Control (eliminates Egyptian filler-e vocalization artifacts)
    lp1_c, r1_c, lp2_c = precompute_logp_tables(st_tables, all_keys, beta=beta, consonant_only=True)
    consonant_only_ctrl = {}
    for tname, titems in [
        ("LB_CAL_VERIFIED_18", lb_all_18),
        ("F2_BASE_10", t0),
        ("F2_ALL_ULTRA_29", ultra_29),
        ("F2_FULL_36", full_36),
    ]:
        consonant_only_ctrl[tname] = eval_f2_tier(
            f"{tname}_CONSONANT_ONLY", f"Protocol C consonant-series-only (beta={beta})", titems,
            st_tables, sign_table, all_keys, lp1_c, r1_c, lp2_c,
            n_perm=n_perm_ablation, seed=seed, beta=beta, consonant_only=True,
        )

    return {
        "_meta": {
            "study": "Hypothetical Tests F' & F'': Post-Registration Ligature Sensitivity & Multi-Domain Model",
            "date": "2026-12-08",
            "status": "exploratory_post_registration",
            "attribution": "di Mino",
            "frozen_baselines_unchanged": True,
            "n_perm": n_perm,
            "n_perm_ablation": n_perm_ablation,
            "seed": seed,
            "beta": beta,
            "scoring_f2": "unique_acrophone_dedup + exact_partition_normalization (log Z_59 / log Z_3481)",
            "primary_nulls_f2": "13-series grid (+ZERO), 59-sign CV bijection, domain-assignment shuffle, Uniform-59 substrate",
            "acrophony_f_sha256": _sha256(ACROPHONY_F_PATH),
            "signature_sha256": _sha256(SIGNATURE) if SIGNATURE.is_file() else None,
            "synsets_sha256": _sha256(SYNSETS_PATH),
        },
        "part1_frozen_f_prime": f_prime,
        "part2_calibration_gates": cal_gates,
        "part2_f_double_prime_ladder": f2_ladder,
        "part3a_lodo_ultra29": lodo_ultra29,
        "part3b_beta_sensitivity": beta_sweep,
        "part3c_consonant_only_control": consonant_only_ctrl,
    }


def _print_summary(res: dict) -> None:
    m = res["_meta"]
    print(f"=== PART 1: TEST F' — 100% FROZEN acrophony_f.py SYNSETS (B={m['n_perm']}, beta={m['beta']}) ===")
    for name, r in res["part1_frozen_f_prime"].items():
        s = r["languages"]["semitic"]
        print(
            f"  {name:24s} n={r['n']:2d} | {r['winner']:9s} vs {r['runner_up']:9s} | "
            f"dLL={r['delta_ll']:+7.3f} (10^{r['log10_bf']:5.2f}:1) | Sem Z={s['z_perm']:+5.2f} p={s['p_perm']:.5f} p_dom={s['p_domain']:.5f}"
        )

    print(f"\n=== PART 2A: TEST F'' — LINEAR B -> GREEK CALIBRATION GATES (Normalized 5-Lang Steelman, B={m['n_perm']}) ===")
    for name, r in res["part2_calibration_gates"].items():
        g = r["languages"]["greek"]
        s = r["languages"]["semitic"]
        print(
            f"  {name:24s} n={r['n']:2d} ({r['n_domains']}d) | {r['winner']:9s} vs {r['runner_up']:9s} | "
            f"dLL={r['delta_ll']:+7.3f} (10^{r['log10_bf']:5.2f}:1) | vsUnif=10^{r['log10_bf_vs_unif59']:+5.2f} | "
            f"Gk Z13={g['z_perm_13']:+5.2f} p13={g['p_perm_13']:.5f} p59={g['p_perm_59']:.5f} pD={g['p_domain']:.5f} | Sem Z13={s['z_perm_13']:+5.2f}"
        )

    print(f"\n=== PART 2B: TEST F'' — LINEAR A MULTI-DOMAIN EXPANSION LADDER (Normalized, B={m['n_perm']}, beta={m['beta']}) ===")
    for name, r in res["part2_f_double_prime_ladder"].items():
        s = r["languages"]["semitic"]
        pdom = f"{s['p_domain']:.5f}" if s["p_domain"] is not None else "  n/a  "
        zdom = f"{s['z_domain']:+5.2f}" if s["z_domain"] is not None else " n/a "
        print(
            f"  {name:28s} n={r['n']:2d} ({r['n_domains']:2d}d) | {r['winner']:9s} vs {r['runner_up']:9s} | "
            f"dLL={r['delta_ll']:+7.3f} (10^{r['log10_bf']:5.2f}:1) | vsUnif=10^{r['log10_bf_vs_unif59']:+5.2f} | "
            f"Sem Z13={s['z_perm_13']:+5.2f} p13={s['p_perm_13']:.5f} p59={s['p_perm_59']:.5f} Zd={zdom} pD={pdom}"
        )

    print(f"\n=== PART 3A: LODO ON PRIMARY F2_ALL_ULTRA_29 (B={m['n_perm_ablation']}) ===")
    for dom, r in res["part3a_lodo_ultra29"].items():
        s = r["languages"]["semitic"]
        print(
            f"  Drop {dom:10s} (n={r['n']:2d}) | {r['winner']:9s} vs {r['runner_up']:9s} | "
            f"dLL={r['delta_ll']:+7.3f} (10^{r['log10_bf']:5.2f}:1) | Sem Z13={s['z_perm_13']:+5.2f} p13={s['p_perm_13']:.5f} pD={s['p_domain']:.5f}"
        )

    print(f"\n=== PART 3B: BETA TEMPERATURE SENSITIVITY (B={m['n_perm_ablation']}) ===")
    for bk, tmap in res["part3b_beta_sensitivity"].items():
        for tname, r in tmap.items():
            w = r["languages"][r["winner"]]
            print(
                f"  {bk:8s} | {tname:18s} n={r['n']:2d} | {r['winner']:7s} vs {r['runner_up']:9s} | "
                f"dLL={r['delta_ll']:+7.3f} (10^{r['log10_bf']:5.2f}:1) | vsUnif=10^{r['log10_bf_vs_unif59']:+5.2f} | "
                f"P6(1%)={r['posterior_6way_1pct_prior']:.5f} | Z13={w['z_perm_13']:+5.2f} p13={w['p_perm_13']:.5f} pD={w['p_domain']:.5f}"
            )

    print(f"\n=== PART 3C: PROTOCOL C CONSONANT-SERIES-ONLY CONTROL (B={m['n_perm_ablation']}) ===")
    for tname, r in res["part3c_consonant_only_control"].items():
        w = r["languages"][r["winner"]]
        print(
            f"  {tname:18s} n={r['n']:2d} | {r['winner']:7s} vs {r['runner_up']:9s} | "
            f"dLL={r['delta_ll']:+7.3f} (10^{r['log10_bf']:5.2f}:1) | Z13={w['z_perm_13']:+5.2f} p13={w['p_perm_13']:.5f} pD={w['p_domain']:.5f}"
        )


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Exploratory Tests F' & F'' post-registration ligature sensitivity suite.")
    ap.add_argument("--n-perm", type=int, default=10000)
    ap.add_argument("--n-perm-ablation", type=int, default=2000)
    ap.add_argument("--seed", type=int, default=20261122)
    ap.add_argument("--beta", type=float, default=6.0)
    ap.add_argument("--mixture", action="store_true", help="Print partial acrophony fits including the two adjacent wine signs")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--write-ledger", "--out", dest="write_ledger", nargs="?", const=str(DEFAULT_LEDGER))
    ap.add_argument("--check", nargs="?", const=str(DEFAULT_LEDGER))
    args = ap.parse_args(argv)

    if not SIGNATURE.is_file():
        print("REFUSED: SIGNATURE.txt not found beside pre-registration.", file=sys.stderr)
        return 2

    if args.mixture:
        settings = (args.n_perm, args.n_perm_ablation, args.seed, args.beta)
        if args.check or args.write_ledger or settings != (10000, 2000, 20261122, 6.0):
            ap.error("--mixture uses the fixed settings and writes only to stdout")
        print(json.dumps(run_all(mixture_only=True), indent=2, ensure_ascii=False, allow_nan=False))
        return 0

    res = run_all(n_perm=args.n_perm, n_perm_ablation=args.n_perm_ablation, seed=args.seed, beta=args.beta)
    payload = json.dumps(res, indent=2, ensure_ascii=False) + "\n"

    if args.check:
        target = Path(args.check)
        if not target.is_file():
            print(f"DRIFT: ledger not found: {target}", file=sys.stderr)
            return 1
        if target.read_text(encoding="utf-8") == payload:
            print(f"OK: {target} reproduced bit-for-bit.")
            return 0
        print(f"DRIFT: {target} differs from live recomputation.", file=sys.stderr)
        return 1

    if args.write_ledger:
        target = Path(args.write_ledger)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(payload, encoding="utf-8")
        print(f"Wrote ledger: {target} ({len(payload.encode()) / 1024:.1f} KB)")
        _print_summary(res)
        return 0

    if args.json:
        print(payload, end="")
        return 0

    _print_summary(res)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
