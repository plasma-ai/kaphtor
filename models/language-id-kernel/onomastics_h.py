"""Kernel H: Structurally-Gated Personnel Roster Onomastics (Zero Dictionary Peeking).

Extracts putative personal names purely by tablet syntax: undamaged >=3-sign syllabic words
immediately followed by the numeral "1" on Linear A administrative tablets (e.g. HT 117a, HT 85a,
HT 29, HT 103).

Compares those structurally-identified name slots against size-equalized, forward-spelled
Bronze Age onomastica (Amorite/Mari Gelb vs. Mycenaean Linear B Knossos/Pylos names vs.
Hittite/Hurrian TLHdig) under strict Linear B sign values + 1,000 consonant-series permutations.

Attribution: di Mino
"""
from __future__ import annotations

import argparse
import json
import math
import os
import random
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "render"))
import anchors_d as ad  # noqa: E402
import c_align as a     # noqa: E402
import c_render as r    # noqa: E402
import lid              # noqa: E402

SIGNATURE = HERE / "SIGNATURE.txt"
CORPUS_PATH = Path(
    os.environ.get("KAPHTOR_CORPUS_JSON", str(HERE.parents[1] / "data/linear-a/corpus.json"))
)
ORACC_LEVANT_NAMES = Path(
    os.environ.get(
        "KAPHTOR_ORACC_LEVANT_NAMES",
        str(HERE.parents[1] / "data/share-alike/oracc-levant/name_occurrences.jsonl"),
    )
)
KASSITE_NAMES = Path(
    os.environ.get(
        "KAPHTOR_KASSITE_NAMES",
        str(HERE.parents[1] / "data/ane/kassite-concordances/entries.jsonl"),
    )
)
LINEAR_B_ONOMASTICON = Path(
    os.environ.get(
        "KAPHTOR_LINEAR_B_ONOMASTICON",
        str(HERE.parents[1] / "data/share-alike/linear-b/linear_b_onomasticon.json"),
    )
)
BONUS_SCRIBA_SEALS = Path(
    os.environ.get(
        "KAPHTOR_BONUS_SCRIBA_JSON",
        str(HERE.parents[1] / "data/share-alike/bonus-scriba/names_in_seals.json"),
    )
)
# Optional override: private Amorite/Mari name list (used when set and present)
AMORITE_PATH = Path(_a) if (_a := os.environ.get("KAPHTOR_AMORITE_ONOMASTICON", "")) else None
Word = tuple[tuple[str, str], ...]
COMMON8_SERIES = ("D", "K", "M", "N", "P", "R", "S", "T")
V3_MAP = {"a": "a", "e": "i", "i": "i", "o": "u", "u": "u"}


def extract_structural_roster_names(corpus_path: Path = CORPUS_PATH) -> list[Word]:
    """Undamaged >=3-sign words immediately followed by numeral '1' on administrative tablets."""
    raw = json.loads(corpus_path.read_text(encoding="utf-8"))
    sign_table = a.load_signs()
    valid_signs = {k for k in sign_table.values() if isinstance(k, tuple)}
    out: list[Word] = []
    seen: set[Word] = set()
    for doc_id, rec in sorted(raw.items()):
        if any(tag in doc_id for tag in ("Za", "Zb", "Zc", "Zf", "Zg")):
            continue
        tw = rec.get("transliteratedWords") or []
        for i in range(len(tw) - 1):
            tok, nxt = tw[i], tw[i + 1]
            if str(nxt).strip() != "1":
                continue
            if not isinstance(tok, str) or any(ch in tok for ch in "[]?*+0123456789/\\· "):
                continue
            w = a.keys(tok, sign_table)
            if len(w) >= 3 and lid.valid(w, valid_signs) and w not in seen:
                seen.add(w)
                out.append(w)
    return out


def load_oracc_levant_names(tables: r.Tables, signs: set, max_n: int = 1500) -> list[Word]:
    """Shipped LBA Levant Semitic personal/royal names (Ugarit, Amarna, Alalakh; CC BY-SA 3.0)."""
    out: list[Word] = []
    seen: set[Word] = set()
    with open(ORACC_LEVANT_NAMES, encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            row = json.loads(line)
            if row.get("damaged") or row.get("qpn_pos") not in ("PN", "RN"):
                continue
            form = str(row.get("normalized_form") or row.get("name") or "")
            if not form or "OR" in form:
                continue
            segs = lid.norm_segments(form.lower())
            if not segs:
                continue
            w = r.word(segs, "akkadian", tables, "plene")
            w = lid.glide(w, signs) if w else None
            if w and len(w) >= 3 and lid.valid(w, signs) and w not in seen:
                seen.add(w)
                out.append(w)
                if len(out) >= max_n:
                    break
    return out


def load_kassite_names(tables: r.Tables, signs: set, max_n: int = 1500) -> list[Word]:
    """Shipped Kassite-period personal names (Clay/Hinke/Radau/King concordances; Public Domain)."""
    out: list[Word] = []
    seen: set[Word] = set()
    with open(KASSITE_NAMES, encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            row = json.loads(line)
            if row.get("kind") != "person":
                continue
            form = str(row.get("normalized_key") or row.get("headword") or "")
            if not form or "(" in form or "?" in form:
                continue
            segs = lid.norm_segments(form.lower())
            if not segs:
                continue
            w = r.word(segs, "akkadian", tables, "plene")
            w = lid.glide(w, signs) if w else None
            if w and len(w) >= 3 and lid.valid(w, signs) and w not in seen:
                seen.add(w)
                out.append(w)
                if len(out) >= max_n:
                    break
    return out


def load_amorite_names(tables: r.Tables, signs: set, max_n: int = 1200) -> list[Word]:
    if not AMORITE_PATH or not AMORITE_PATH.is_file():
        return []
    out: list[Word] = []
    seen: set[Word] = set()
    with open(AMORITE_PATH, encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            row = json.loads(line)
            form = row.get("normalized") or row.get("name") or row.get("headword") or ""
            segs = lid.norm_segments(str(form).lower())
            if not segs:
                continue
            w = r.word(segs, "akkadian", tables, "plene")
            w = lid.glide(w, signs) if w else None
            if w and len(w) >= 3 and lid.valid(w, signs) and w not in seen:
                seen.add(w)
                out.append(w)
                if len(out) >= max_n:
                    break
    return out


def _to_v3(w: Word) -> Word:
    return tuple((c, V3_MAP[v]) for c, v in w)


def _fix_initial_glide(segs: list[str]) -> list[str]:
    """Normalize word-initial prevocalic iV- -> yV- so all corpora render initial glides symmetrically."""
    if len(segs) >= 2 and segs[0] == "i" and segs[1] in ("a", "e", "i", "o", "u"):
        return ["y", *segs[1:]]
    return segs


def fisher_exact_greater(a_hit: int, a_miss: int, b_hit: int, b_miss: int) -> float:
    """Exact one-sided Fisher's exact test P(X >= a_hit) for 2x2 table [[a_hit, a_miss], [b_hit, b_miss]]."""
    row1 = a_hit + a_miss
    row2 = b_hit + b_miss
    col1 = a_hit + b_hit
    tot = row1 + row2
    denom = math.comb(tot, col1)
    hi = min(row1, col1)
    num = sum(math.comb(row1, k) * math.comb(row2, col1 - k) for k in range(a_hit, hi + 1))
    return num / denom if denom else 1.0


def evaluate_intra_aegean_continuity(
    corpus_path: Path = CORPUS_PATH,
    lb_onom_path: Path = LINEAR_B_ONOMASTICON,
) -> dict:
    """Zero-renderer intra-Aegean prosopographic & toponymic continuity (Knossos vs. Pylos overlap with Linear A)."""
    raw = json.loads(corpus_path.read_text(encoding="utf-8"))
    sign_table = a.load_signs()
    valid_signs = {k for k in sign_table.values() if isinstance(k, tuple)}
    la_all_words: set[Word] = set()
    for rec in raw.values():
        for tok in rec.get("transliteratedWords") or []:
            if not isinstance(tok, str) or any(ch in tok for ch in "[]?*+0123456789/\\· "):
                continue
            w = a.keys(tok, sign_table)
            if len(w) >= 2 and lid.valid(w, valid_signs):
                la_all_words.add(w)
    roster_set = set(extract_structural_roster_names(corpus_path))

    lb_entries = json.loads(lb_onom_path.read_text(encoding="utf-8"))["entries"]
    buckets: dict[str, dict[str, set[Word]]] = {
        "personal_name": {"KN": set(), "PY": set()},
        "place_name": {"KN": set(), "PY": set()},
    }
    for entry in lb_entries:
        if not entry.get("intact") or entry.get("suppressed_in_dmic_supl_2020"):
            continue
        tok = str(entry.get("token") or "").upper()
        if not tok or "*" in tok:
            continue
        w = a.keys(tok, sign_table)
        if not w or len(w) < 2 or not lid.valid(w, valid_signs):
            continue
        sites = entry.get("sites") or []
        cats = set(entry.get("name_categories") or [])
        for cat in ("personal_name", "place_name"):
            if cat not in cats:
                continue
            if sites == ["KN"]:
                buckets[cat]["KN"].add(w)
            elif sites == ["PY"]:
                buckets[cat]["PY"].add(w)

    out: dict = {
        "method": "zero_renderer_exact_syllabic_continuity",
        "n_la_strict_types": len(la_all_words),
        "n_la_roster_names": len(roster_set),
    }
    for cat in ("personal_name", "place_name"):
        shared = buckets[cat]["KN"] & buckets[cat]["PY"]
        kn_pool = buckets[cat]["KN"] - shared
        py_pool = buckets[cat]["PY"] - shared
        kn_hits = sorted(kn_pool & la_all_words)
        py_hits = sorted(py_pool & la_all_words)
        kn_roster = sorted(kn_pool & roster_set)
        py_roster = sorted(py_pool & roster_set)
        p_val = fisher_exact_greater(
            len(kn_hits), len(kn_pool) - len(kn_hits), len(py_hits), len(py_pool) - len(py_hits)
        )
        out[cat] = {
            "kn_only_total": len(kn_pool),
            "kn_only_la_hits": len(kn_hits),
            "kn_only_roster_hits": len(kn_roster),
            "py_only_total": len(py_pool),
            "py_only_la_hits": len(py_hits),
            "py_only_roster_hits": len(py_roster),
            "fisher_p_kn_gt_py": round(p_val, 6),
        }
    return out


def load_greek_lb_personal_names(
    signs: set,
    lb_onom_path: Path = LINEAR_B_ONOMASTICON,
    *,
    site_mode: str = "all",
) -> list[Word]:
    """Active intact Mycenaean Greek personal names (>=3 signs, strict LB) from linear_b_onomasticon.json."""
    sign_table = a.load_signs()
    entries = json.loads(lb_onom_path.read_text(encoding="utf-8"))["entries"]
    out: set[Word] = set()
    for entry in entries:
        if not entry.get("intact") or entry.get("suppressed_in_dmic_supl_2020"):
            continue
        if entry.get("language_affiliation") != "mycenaean_greek":
            continue
        if "personal_name" not in (entry.get("name_categories") or []):
            continue
        sites = entry.get("sites") or []
        if site_mode == "py_only" and sites != ["PY"]:
            continue
        if site_mode == "non_py" and "PY" in sites:
            continue
        tok = str(entry.get("token") or "").upper()
        if not tok or "*" in tok:
            continue
        w = a.keys(tok, sign_table)
        if w and len(w) >= 3 and lid.valid(w, signs):
            out.add(w)
    return sorted(out)


def load_oracc_levant_names_mode(
    tables: r.Tables,
    signs: set,
    *,
    mode: str = "omission",
    max_n: int = 2000,
) -> list[Word]:
    """LBA Levant Semitic PN/RN rendered in omission or plene with initial iV- -> yV- glide parity."""
    out: list[Word] = []
    seen: set[Word] = set()
    with open(ORACC_LEVANT_NAMES, encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            row = json.loads(line)
            if row.get("damaged") or row.get("qpn_pos") not in ("PN", "RN"):
                continue
            form = str(row.get("normalized_form") or row.get("name") or "")
            if not form or "OR" in form:
                continue
            segs = lid.norm_segments(form.lower())
            if not segs:
                continue
            segs = _fix_initial_glide(segs)
            w = r.word(segs, "akkadian", tables, mode)
            w = lid.glide(w, signs) if w else None
            if w and len(w) >= 3 and lid.valid(w, signs) and w not in seen:
                seen.add(w)
                out.append(w)
                if len(out) >= max_n:
                    break
    return out


def load_bonus_scriba_names(
    tables: r.Tables,
    signs: set,
    *,
    mode: str = "omission",
    path: Path = BONUS_SCRIBA_SEALS,
) -> list[Word]:
    """Opt-in external Hittite/Luwian seal owners (BONUS_SCRIBA; MANIFEST promotion_allowed=false)."""
    if not path.is_file():
        return []
    recs = json.loads(path.read_text(encoding="utf-8")).get("attestations") or []
    out: set[Word] = set()
    for row in recs:
        if row.get("is_formula_not_personal_name") or row.get("upstream_duplicate_of"):
            continue
        name = str(row.get("owner_name") or "").strip()
        if not name or "?" in name or "(" in name or "[" in name:
            continue
        segs = lid.norm_segments(name.lower())
        if not segs:
            continue
        segs = _fix_initial_glide(segs)
        w = r.word(segs, "luwian", tables, mode)
        w = lid.glide(w, signs) if w else None
        if w and len(w) >= 3 and lid.valid(w, signs):
            out.add(w)
    return sorted(out)


def evaluate_names_only(
    tables: r.Tables,
    signs: set,
    *,
    mode: str = "omission",
    n_perm: int = 1000,
    seed: int = 20261218,
    n_draws: int = 8,
    include_bonus_scriba: bool = False,
) -> dict:
    """Apples-to-apples V3 personal-name comparison with disjoint Pylos calibration and full12 vs COMMON8 sensitivity.

    Note: Kassite-period Babylonian names (data/ane/kassite-concordances/entries.jsonl) contain mixed
    Akkadian/Semitic and Kassite names and are excluded from pure non-Semitic arms here.
    """
    v3_alpha = sorted({(c, V3_MAP[v]) for c, v in signs})
    roster_v3 = [_to_v3(w) for w in extract_structural_roster_names()]
    levant_v3 = sorted({_to_v3(w) for w in load_oracc_levant_names_mode(tables, signs, mode=mode, max_n=2500)})
    greek_all_v3 = sorted({_to_v3(w) for w in load_greek_lb_personal_names(signs, site_mode="all")})
    greek_non_py_v3 = sorted({_to_v3(w) for w in load_greek_lb_personal_names(signs, site_mode="non_py")})
    pylos_holdout_v3 = sorted({_to_v3(w) for w in load_greek_lb_personal_names(signs, site_mode="py_only")})
    # Ensure disjoint Pylos holdout has zero overlap with non-PY training
    pylos_holdout_v3 = sorted(set(pylos_holdout_v3) - set(greek_non_py_v3))

    pools_la: dict[str, list[Word]] = {
        "levant_semitic_pn": levant_v3,
        "mycenaean_greek_pn": greek_all_v3,
    }
    pools_cal: dict[str, list[Word]] = {
        "levant_semitic_pn": levant_v3,
        "mycenaean_greek_pn": greek_non_py_v3,
    }
    if include_bonus_scriba:
        anat_v3 = sorted({_to_v3(w) for w in load_bonus_scriba_names(tables, signs, mode=mode)})
        if anat_v3:
            pools_la["anatolian_seal_pn"] = anat_v3
            pools_cal["anatolian_seal_pn"] = anat_v3

    def _run_target(target_words: list[Word], pools: dict[str, list[Word]], target_arm: str) -> dict:
        budget = min(len(v) for v in pools.values())
        rng = random.Random(seed)
        models_by_arm: dict[str, list[lid.Model]] = {
            k: [lid.Model(rng.sample(v, budget), 3, v3_alpha) for _ in range(n_draws)]
            for k, v in pools.items()
        }
        obs = {
            k: sum(lid.bits_per_sign([m], target_words) for m in ms) / len(ms)
            for k, ms in models_by_arm.items()
        }
        winner = min(obs, key=obs.get)
        obs_margin = min(v for k, v in obs.items() if k != target_arm) - obs[target_arm]

        perm_results: dict[str, dict] = {}
        for pname, series in (("full12", ad.CONSONANT_SERIES), ("common8", COMMON8_SERIES)):
            prng = random.Random(seed + (0 if pname == "full12" else 777))
            ge = 0
            pmargins: list[float] = []
            for _ in range(n_perm):
                shuf = list(series)
                prng.shuffle(shuf)
                mp = dict(zip(series, shuf))
                pw = [ad.permute_word(w, mp) for w in target_words]
                pf = {
                    k: sum(lid.bits_per_sign([m], pw) for m in ms) / len(ms)
                    for k, ms in models_by_arm.items()
                }
                pm = min(v for k, v in pf.items() if k != target_arm) - pf[target_arm]
                pmargins.append(pm)
                if pm >= obs_margin - 1e-12:
                    ge += 1
            mu = sum(pmargins) / len(pmargins)
            sd = math.sqrt(sum((x - mu) ** 2 for x in pmargins) / len(pmargins)) or 1e-9
            perm_results[pname] = {
                "p_perm": round((1 + ge) / (n_perm + 1), 5),
                "z_perm": round((obs_margin - mu) / sd, 3),
                "perm_mean": round(mu, 4),
            }
        return {
            "n_target": len(target_words),
            "budget_per_arm": budget,
            "target_arm": target_arm,
            "winner": winner,
            "bits": {k: round(v, 4) for k, v in obs.items()},
            "margin_obs": round(obs_margin, 4),
            "permutations": perm_results,
        }

    return {
        "mode": mode,
        "vowel_grid": "V3",
        "n_draws": n_draws,
        "n_perm": n_perm,
        "seed": seed,
        "include_bonus_scriba_external": include_bonus_scriba,
        "kassite_note": (
            "Kassite-period Babylonian concordance (entries.jsonl) mixes Akkadian/Semitic and Kassite "
            "anthroponyms and is excluded from pure non-Semitic arms in --names-only."
        ),
        "calibration_pylos_greek_pn": _run_target(pylos_holdout_v3, pools_cal, "mycenaean_greek_pn"),
        "linear_a_roster_57": _run_target(roster_v3, pools_la, "levant_semitic_pn"),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n-perm", type=int, default=500)
    ap.add_argument("--seed", type=int, default=20261218)
    ap.add_argument("--mode", choices=("omission", "plene"), default="omission")
    ap.add_argument("--intra-aegean", action="store_true", help="Zero-renderer KN vs PY prosopographic/toponymic continuity")
    ap.add_argument("--names-only", action="store_true", help="Apples-to-apples V3 personal-name cultural diagnostic with Pylos calibration")
    ap.add_argument(
        "--include-bonus-scriba",
        action="store_true",
        help="Include external BONUS_SCRIBA Anatolian seal owners in --names-only (MANIFEST promotion_allowed=false)",
    )
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    if not SIGNATURE.is_file():
        print("REFUSED: SIGNATURE.txt missing.", file=sys.stderr)
        return 2

    t0 = time.time()
    tables, signs = r.load_tables(), lid.sign_keys()

    if args.intra_aegean or args.names_only:
        rec_ext: dict = {}
        if args.intra_aegean:
            rec_ext["intra_aegean_continuity"] = evaluate_intra_aegean_continuity()
        if args.names_only:
            rec_ext["names_only_v3"] = evaluate_names_only(
                tables,
                signs,
                mode=args.mode,
                n_perm=args.n_perm,
                seed=args.seed,
                include_bonus_scriba=args.include_bonus_scriba,
            )
        rec_ext["seconds"] = round(time.time() - t0, 1)
        if args.json:
            print(json.dumps(rec_ext, indent=2))
            return 0
        if "intra_aegean_continuity" in rec_ext:
            ia = rec_ext["intra_aegean_continuity"]
            print(f"=== Kernel H (--intra-aegean): Zero-Renderer KN vs PY Continuity ({rec_ext['seconds']}s) ===")
            for cat in ("personal_name", "place_name"):
                c = ia[cat]
                print(
                    f"  {cat:<14}: KN-only={c['kn_only_la_hits']}/{c['kn_only_total']} "
                    f"(roster={c['kn_only_roster_hits']}) vs PY-only={c['py_only_la_hits']}/{c['py_only_total']} "
                    f"(roster={c['py_only_roster_hits']}) | Fisher p={c['fisher_p_kn_gt_py']:.6f}"
                )
        if "names_only_v3" in rec_ext:
            no = rec_ext["names_only_v3"]
            print(f"=== Kernel H (--names-only, {no['mode']} V3, B={no['n_perm']}, draws={no['n_draws']}) ===")
            for lbl in ("calibration_pylos_greek_pn", "linear_a_roster_57"):
                b = no[lbl]
                p12 = b["permutations"]["full12"]["p_perm"]
                p8 = b["permutations"]["common8"]["p_perm"]
                print(
                    f"  {lbl:<27}: n={b['n_target']:3d} budget={b['budget_per_arm']:3d} winner={b['winner']} "
                    f"M={b['margin_obs']:+.4f} p_full12={p12:.5f} p_common8={p8:.5f} bits={b['bits']}"
                )
        return 0

    alphabet = sorted(signs)

    roster_names = extract_structural_roster_names()
    levant_sem = load_oracc_levant_names(tables, signs, max_n=1500)
    kassite = load_kassite_names(tables, signs, max_n=1500)
    amorite = load_amorite_names(tables, signs, max_n=1200)

    # Rival >=3-sign lexical/onomastic pools (equalized to same type count)
    lb_docs, _ = lid.linear_b_docs(signs)
    mycenaean = sorted({w for _, ws in lb_docs for w in ws if len(w) >= 3})
    hur_docs, _ = lid.written_docs(lid.segment_docs("hurrian"), "hurrian", "plene", tables, signs)
    hurrian = sorted({w for _, ws in hur_docs for w in ws if len(w) >= 3})
    hit_docs, _ = lid.written_docs(lid.segment_docs("hittite"), "hittite", "plene", tables, signs)
    anatolian = sorted({w for _, ws in hit_docs for w in ws if len(w) >= 3})

    pools: dict[str, list[Word]] = {
        "levant_semitic": levant_sem,
        "kassite": kassite,
        "mycenaean_lb": mycenaean,
        "hurrian": hurrian,
        "anatolian": anatolian,
    }
    target_arm = "levant_semitic"
    if amorite:
        pools["amorite_semitic"] = amorite
        target_arm = "amorite_semitic"

    budget = min(len(v) for v in pools.values())
    rng = random.Random(20261122)
    models = {k: lid.Model(rng.sample(v, budget), 3, alphabet) for k, v in pools.items()}

    obs = {k: lid.bits_per_sign([m], roster_names) for k, m in models.items()}
    winner = min(obs, key=obs.get)
    obs_margin = min(v for k, v in obs.items() if k != target_arm) - obs[target_arm]

    prng = random.Random(20261122)
    pmargins = []
    ge = 0
    for _ in range(args.n_perm):
        shuf = list(ad.CONSONANT_SERIES)
        prng.shuffle(shuf)
        mp = dict(zip(ad.CONSONANT_SERIES, shuf))
        pw = [ad.permute_word(w, mp) for w in roster_names]
        pf = {k: lid.bits_per_sign([m], pw) for k, m in models.items()}
        pm = min(v for k, v in pf.items() if k != target_arm) - pf[target_arm]
        pmargins.append(pm)
        if pm >= obs_margin - 1e-12:
            ge += 1
    mean = sum(pmargins) / len(pmargins)
    sd = math.sqrt(sum((x - mean) ** 2 for x in pmargins) / len(pmargins)) or 1e-9
    z = (obs_margin - mean) / sd
    p = (1 + ge) / (args.n_perm + 1)

    rec = {
        "n_roster_names": len(roster_names),
        "budget_per_arm": budget,
        "n_perm": args.n_perm,
        "target_arm": target_arm,
        "winner": winner,
        "bits": {k: round(v, 4) for k, v in obs.items()},
        "margin_obs": round(obs_margin, 4),
        "perm_mean": round(mean, 4),
        "z_perm": round(z, 3),
        "p_perm": round(p, 5),
        "seconds": round(time.time() - t0, 1),
    }
    if args.json:
        print(json.dumps(rec, indent=2))
        return 0

    print(f"=== Kernel H: Structurally-Gated Roster Onomastics (n={len(roster_names)} roster names, budget={budget}/arm, B={args.n_perm}, {rec['seconds']}s) ===")
    print(f"  winner={winner} | bits={{ {', '.join(f'{k}: {v:.4f}' for k,v in obs.items())} }}")
    print(f"  M({target_arm})={obs_margin:+.4f} | perm_mean={mean:+.4f} | Z_perm={z:+.2f} | p_perm={p:.5f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
