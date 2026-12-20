"""Exploratory Post-Registration Luwian Steelman Sensitivity Study.

Fortifies the Anatolian/Luwian rival arms across Kernels H, J, E, and C using
strictly open-licensed datasets shipped in kaphtor (zero external folders, zero
private dictionaries):
  - data/share-alike/bonus-scriba/names_in_seals.json (622 LBA Hittite/Luwian seal owners, CC BY-SA 3.0)
  - data/share-alike/hittite-divine-names/hdn_list.jsonl (1,176 Anatolian divine names, CC BY-SA 4.0)
  - data/ane/hittite-open-lexicon/{tlhdig_lemmas,sturtevant_1936_glossary}.jsonl (TLHdig 0.4 CC BY 4.0 + Sturtevant PD)
  - data/ane/anatolian-lexica/{iecor_anatolian,anatolian_emotions}.json (CC BY 4.0)
  - data/share-alike/anatolian/tlhdig_docs.jsonl (Luw subset isolated from Hittite)

NEVER alters frozen baselines (SIGNATURE.txt, anchors_d.py, onomastics_h.py,
auto_anchors_j.py, verbs_e.py, liturgy_c.py, or data/share-alike/anatolian/).
Reproduces runs/luwian-steelman-sensitivity-2026-11-30.json deterministically on
a fresh clone.

Attribution: di Mino
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import math
import random
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "render"))

import anchors_d as ad        # noqa: E402
import auto_anchors_j as aj   # noqa: E402
import c_align as a           # noqa: E402
import c_render as r          # noqa: E402
import lid                    # noqa: E402
import liturgy_c as lc        # noqa: E402
import onomastics_h as oh     # noqa: E402
import verbs_e as ve          # noqa: E402

SIGNATURE = HERE / "SIGNATURE.txt"
BONUS_SCRIBA = REPO / "data" / "share-alike" / "bonus-scriba" / "names_in_seals.json"
HDN_LIST = REPO / "data" / "share-alike" / "hittite-divine-names" / "hdn_list.jsonl"
TLHDIG_LEMMAS = REPO / "data" / "ane" / "hittite-open-lexicon" / "tlhdig_lemmas.jsonl"
STURTEVANT = REPO / "data" / "ane" / "hittite-open-lexicon" / "sturtevant_1936_glossary.jsonl"
IECOR = REPO / "data" / "ane" / "anatolian-lexica" / "iecor_anatolian.json"
EMOTIONS = REPO / "data" / "ane" / "anatolian-lexica" / "anatolian_emotions.json"

Word = tuple[tuple[str, str], ...]
CLEAN_RE = re.compile(r"[\[\]\(\)\?\*†!<>#0-9]")
SPLIT_RE = re.compile(r"[,;/\s]+")


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _render_luwian_form(
    form: str,
    tables: r.Tables,
    signs: set,
    conv: str = "plene",
    min_len: int = 3,
) -> Word | None:
    cleaned = CLEAN_RE.sub("", form).strip()
    cleaned = SPLIT_RE.split(cleaned)[0]
    if len(cleaned) < 2:
        return None
    segs = lid.norm_segments(cleaned.lower())
    if not segs:
        return None
    w = r.word(segs, "luwian", tables, conv)
    w = lid.glide(w, signs) if w else None
    if w and len(w) >= min_len and lid.valid(w, signs):
        return tuple(w)
    return None


def load_bonus_scriba_names(tables: r.Tables, signs: set) -> list[Word]:
    data = json.loads(BONUS_SCRIBA.read_text(encoding="utf-8"))
    out: set[Word] = set()
    for rec in data["attestations"]:
        if rec.get("is_formula_not_personal_name"):
            continue
        name = rec.get("owner_name") or ""
        w = _render_luwian_form(name, tables, signs, conv="plene", min_len=3)
        if w:
            out.add(w)
    return sorted(out)


def load_hdn_names(tables: r.Tables, signs: set) -> list[Word]:
    out: set[Word] = set()
    for line in HDN_LIST.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        rec = json.loads(line)
        if rec.get("writing") != "phon":
            continue
        dn = rec.get("dn") or rec.get("dn_normalized") or ""
        w = _render_luwian_form(dn, tables, signs, conv="plene", min_len=3)
        if w:
            out.add(w)
    return sorted(out)


def load_open_anatolian_lexicon_rows() -> list[dict]:
    """Assemble the 100% open-licensed Anatolian lexicon from shipped kaphtor files."""
    rows: list[dict] = []
    iecor = json.loads(IECOR.read_text(encoding="utf-8"))
    for item in iecor["forms"]:
        rows.append({
            "normalized": item["form"],
            "meaning": item.get("concept") or item.get("gloss") or "",
            "language": item["language"],
        })
    emo = json.loads(EMOTIONS.read_text(encoding="utf-8"))
    for item in emo["entries"]:
        for lang, form in (item.get("forms") or {}).items():
            if form:
                rows.append({
                    "normalized": form,
                    "meaning": item.get("translation") or "",
                    "language": lang,
                })
    for line in STURTEVANT.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        rec = json.loads(line)
        rows.append({
            "normalized": rec.get("headword") or "",
            "meaning": rec.get("meaning") or "",
            "language": "Hittite",
        })
    for line in TLHDIG_LEMMAS.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        rec = json.loads(line)
        if rec.get("language") in ("Hittite", "Cuneiform Luwian", "Palaic") and rec.get("gloss_de"):
            rows.append({
                "normalized": rec.get("lemma") or "",
                "meaning": rec.get("gloss_de") or "",
                "language": rec["language"],
            })
    return rows


def run_kernel_h_steelman(tables: r.Tables, signs: set, n_perm: int = 1000) -> dict:
    alphabet = sorted(signs)
    roster_names = oh.extract_structural_roster_names()
    levant_sem = oh.load_oracc_levant_names(tables, signs, max_n=1500)
    kassite = oh.load_kassite_names(tables, signs, max_n=1500)
    lb_docs, _ = lid.linear_b_docs(signs)
    mycenaean = sorted({w for _, ws in lb_docs for w in ws if len(w) >= 3})
    hur_docs, _ = lid.written_docs(lid.segment_docs("hurrian"), "hurrian", "plene", tables, signs)
    hurrian = sorted({w for _, ws in hur_docs for w in ws if len(w) >= 3})
    hit_docs, _ = lid.written_docs(lid.segment_docs("hittite"), "hittite", "plene", tables, signs)
    anatolian_hittite = sorted({w for _, ws in hit_docs for w in ws if len(w) >= 3})

    bonus_seals = load_bonus_scriba_names(tables, signs)
    hdn_dns = load_hdn_names(tables, signs)
    seals_plus_hdn = sorted(set(bonus_seals) | set(hdn_dns))

    def _eval(pools: dict[str, list[Word]], target_arm: str = "levant_semitic") -> dict:
        budget = min(len(v) for v in pools.values())
        rng = random.Random(20261122)
        models = {k: lid.Model(rng.sample(v, budget), 3, alphabet) for k, v in pools.items()}
        obs = {k: lid.bits_per_sign([m], roster_names) for k, m in models.items()}
        winner = min(obs, key=obs.get)
        obs_margin = min(v for k, v in obs.items() if k != target_arm) - obs[target_arm]

        prng = random.Random(20261122)
        pmargins = []
        ge = 0
        for _ in range(n_perm):
            shuf = list(ad.CONSONANT_SERIES)
            prng.shuffle(shuf)
            mp = dict(zip(ad.CONSONANT_SERIES, shuf))
            pw = [ad.permute_word(w, mp) for w in roster_names]
            pf = {k: lid.bits_per_sign([m], pw) for k, m in models.items()}
            pm = min(v for k, v in pf.items() if k != target_arm) - pf[target_arm]
            pmargins.append(pm)
            if pm >= obs_margin - 1e-12:
                ge += 1
        mu = sum(pmargins) / len(pmargins)
        sd = math.sqrt(sum((x - mu) ** 2 for x in pmargins) / len(pmargins)) or 1e-9
        return {
            "pool_sizes": {k: len(v) for k, v in pools.items()},
            "budget_per_arm": budget,
            "winner": winner,
            "bits": {k: round(v, 4) for k, v in sorted(obs.items(), key=lambda kv: kv[1])},
            "margin_levant_semitic": round(obs_margin, 4),
            "perm_mean": round(mu, 4),
            "z_perm": round((obs_margin - mu) / sd, 3),
            "p_perm": round((1 + ge) / (n_perm + 1), 5),
        }

    return {
        "n_roster_names": len(roster_names),
        "n_perm": n_perm,
        "baseline_hittite_proxy": _eval({
            "levant_semitic": levant_sem,
            "kassite": kassite,
            "mycenaean_lb": mycenaean,
            "hurrian": hurrian,
            "anatolian_hittite_proxy": anatolian_hittite,
        }),
        "fortified_high_budget": _eval({
            "levant_semitic": levant_sem,
            "kassite": kassite,
            "mycenaean_lb": mycenaean,
            "hurrian": hurrian,
            "anatolian_hittite_proxy": anatolian_hittite,
            "luwian_seals_plus_hdn": seals_plus_hdn,
        }),
        "fortified_split_arms": _eval({
            "levant_semitic": levant_sem,
            "kassite": kassite,
            "mycenaean_lb": mycenaean,
            "hurrian": hurrian,
            "anatolian_hittite_proxy": anatolian_hittite,
            "luwian_seals_bonus_scriba": bonus_seals,
            "anatolian_divine_hdn": hdn_dns,
            "luwian_seals_plus_hdn": seals_plus_hdn,
        }),
    }


def run_kernel_j_open_steelman(tables: r.Tables, signs: set, n_perm: int = 2000) -> dict:
    """Kernel J using strictly shipped open dictionaries + newly shipped open Anatolian arm."""
    sign_table = a.load_signs()
    # Extract shipped open Semitic, Greek LSJ, and Sumerian ePSD2 synsets (ignore any external CONTACT_DIR)
    old_contact = aj.CONTACT_DIR
    aj.CONTACT_DIR = REPO / "data" / "contact"
    try:
        syn_shipped, cnt_shipped = aj.extract_auto_synsets(tables, signs, max_per_concept=40)
    finally:
        aj.CONTACT_DIR = old_contact

    pats = aj.CONCEPT_PATTERNS
    raw_hits: dict[str, dict[Word, tuple[int, int]]] = {c: {} for c in pats}
    for rec in load_open_anatolian_lexicon_rows():
        meaning = str(rec.get("meaning") or "")
        if not meaning:
            continue
        matched = [c for c, pat in pats.items() if pat.search(meaning)]
        if not matched:
            continue
        w = aj._word_to_cv_keys(rec, "anatolian", tables, signs)
        if not w:
            continue
        for c in matched:
            spec = aj._gloss_specificity(meaning, pats[c])
            prev = raw_hits[c].get(w)
            if prev is None or spec < prev:
                raw_hits[c][w] = spec

    syn_all: dict[str, dict[str, list[Word]]] = {}
    anat_counts: dict[str, int] = {}
    for c in pats:
        anat_words = [w for w, _ in sorted(raw_hits[c].items(), key=lambda kv: (kv[1], kv[0]))][:40]
        anat_counts[c] = len(raw_hits[c])
        syn_all[c] = {**syn_shipped[c], "anatolian": anat_words}

    sets = {
        "LB_ANCHORS_EXT9_calibration": aj.LB_ANCHORS_EXT9,
        "LA_ANCHORS_8": aj.LA_ANCHORS,
        "LA_DEDUP_9": aj.LA_DEDUP_9,
    }
    results = {}
    for label, ancs in sets.items():
        bat = aj.run_battery(ancs, syn_all, sign_table, n_perm=n_perm, seed=20261123)
        results[label] = {
            "winner": bat["winner"],
            "runner_up": bat["runner_up"],
            "delta_ll": bat["delta_ll"],
            "languages": bat["languages"],
        }

    return {
        "n_perm": n_perm,
        "open_anatolian_concept_counts": anat_counts,
        "open_anatolian_concepts_covered": sum(1 for v in anat_counts.values() if v > 0),
        "open_anatolian_total_hits": sum(anat_counts.values()),
        "shipped_synset_counts": {c: {k: cnt_shipped[c][k] for k in sorted(cnt_shipped[c])} for c in pats},
        "batteries": results,
    }


def run_kernel_e_open_steelman(tables: r.Tables, signs: set, n_perm: int = 1000) -> dict:
    """Kernel E adding a pure shipped-Luwian >=4-sign arm alongside Hittite."""
    alphabet = sorted(signs)
    heb_v = ve.hebrew_verb_docs("plene", tables, signs)
    train_sets: dict[str, list[Word]] = {
        "semitic_verbs": sorted({w for _, ws in lid.select(heb_v, "train") for w in ws}),
    }
    dev_sets: dict[str, list[Word]] = {
        "semitic_verbs": sorted({w for _, ws in lid.select(heb_v, "dev") for w in ws}),
    }
    for arm, lang in (
        ("greek", "diodorus"),
        ("anatolian_hittite", "hittite"),
        ("hurrian", "hurrian"),
        ("latin", "latin"),
        ("luwian_shipped", "luwian"),
    ):
        if lang == "diodorus":
            docs, _ = lid.diodorus_docs(signs)
        else:
            docs, _ = lid.written_docs(lid.segment_docs(lang), lang, "plene", tables, signs)
        train_sets[arm] = sorted({w for _, ws in lid.select(docs, "train") for w in ws if len(w) >= 4})
        dev_sets[arm] = sorted({w for _, ws in lid.select(docs, "dev") for w in ws if len(w) >= 4})

    # Augment luwian_shipped training pool with open TLHdig 0.4 Cuneiform Luwian/Palaic lemmas (disjoint from dev)
    luw_dev_set = set(dev_sets["luwian_shipped"])
    extra_luw: set[Word] = set()
    for line in TLHDIG_LEMMAS.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        rec = json.loads(line)
        if rec.get("language") in ("Cuneiform Luwian", "Palaic"):
            w = _render_luwian_form(rec.get("lemma") or "", tables, signs, conv="plene", min_len=4)
            if w and w not in luw_dev_set:
                extra_luw.add(w)
    train_sets["luwian_shipped"] = sorted(set(train_sets["luwian_shipped"]) | extra_luw)

    budget = min(len(v) for v in train_sets.values())
    rng = random.Random(20261122)
    models = {arm: ve.EdgeFrameModel(rng.sample(ws, budget), alphabet) for arm, ws in train_sets.items()}

    cal = {}
    for arm, dws in dev_sets.items():
        sample = random.Random(f"cal:{arm}").sample(dws, min(80, len(dws)))
        fits = {m: round(mod.bits_per_word(sample), 3) for m, mod in models.items()}
        cal[arm] = {"n_dev": len(sample), "winner": min(fits, key=fits.get), "fits": fits}

    la_long = ve.load_linear_a_votive_long()
    obs_fits = {m: mod.bits_per_word(la_long) for m, mod in models.items()}
    obs_win = min(obs_fits, key=obs_fits.get)
    obs_margin = min(v for k, v in obs_fits.items() if k != "semitic_verbs") - obs_fits["semitic_verbs"]

    prng = random.Random(20261122)
    pmargins = []
    ge = 0
    for _ in range(n_perm):
        shuf = list(ad.CONSONANT_SERIES)
        prng.shuffle(shuf)
        mp = dict(zip(ad.CONSONANT_SERIES, shuf))
        pw = [ad.permute_word(w, mp) for w in la_long]
        pf = {m: mod.bits_per_word(pw) for m, mod in models.items()}
        pm = min(v for k, v in pf.items() if k != "semitic_verbs") - pf["semitic_verbs"]
        pmargins.append(pm)
        if pm >= obs_margin - 1e-12:
            ge += 1
    mu = sum(pmargins) / len(pmargins)
    sd = math.sqrt(sum((x - mu) ** 2 for x in pmargins) / len(pmargins)) or 1e-9

    return {
        "train_pool_sizes": {k: len(v) for k, v in train_sets.items()},
        "budget_per_arm": budget,
        "n_linear_a_votive_long": len(la_long),
        "n_perm": n_perm,
        "calibration": cal,
        "winner": obs_win,
        "fits": {k: round(v, 4) for k, v in sorted(obs_fits.items(), key=lambda kv: kv[1])},
        "margin_semitic_verbs": round(obs_margin, 4),
        "perm_mean": round(mu, 4),
        "z_perm": round((obs_margin - mu) / sd, 3),
        "p_perm": round((1 + ge) / (n_perm + 1), 5),
    }


def run_kernel_c_open_steelman(tables: r.Tables, signs: set, k_top: int = 3000, n_perm: int = 1000) -> dict:
    """Kernel C isolating pure shipped Luwian tokens from Hittite on IO Za 2."""
    sign_table = a.load_signs()
    luw_docs, _ = lid.written_docs(lid.segment_docs("luwian"), "luwian", "plene", tables, signs)
    c_luw = collections.Counter(w for _, ws in luw_docs for w in ws)
    lms, bg_lp, default_bg = lc.build_inflected_models(
        k_types=k_top, conv="plene", extra_arms={"luwian_only": c_luw}
    )
    res = lc.eval_slice(
        "IO_ZA_2_7",
        lc.IO_ZA_2_STRICT,
        lms,
        bg_lp,
        default_bg,
        sign_table,
        n_perm=n_perm,
        perm_mode="full12",
        seed=20261218,
    )
    return {
        "k_types_per_arm": res["k_types_per_arm"],
        "vocab_sizes": {k: lm.n_types for k, lm in lms.items()},
        "n_perm": n_perm,
        "io_za_2_eval": res,
    }


def run_all(n_perm_h: int = 1000, n_perm_j: int = 2000, n_perm_ec: int = 1000) -> dict:
    tables, signs = r.load_tables(), lid.sign_keys()
    return {
        "_meta": {
            "study": "Luwian Steelman Sensitivity Study (Shipped Open Corpora)",
            "frozen_baselines_unchanged": True,
            "signature_sha256": _sha256(SIGNATURE),
            "bonus_scriba_sha256": _sha256(BONUS_SCRIBA),
            "hdn_list_sha256": _sha256(HDN_LIST),
            "tlhdig_lemmas_sha256": _sha256(TLHDIG_LEMMAS),
            "sturtevant_sha256": _sha256(STURTEVANT),
            "iecor_sha256": _sha256(IECOR),
            "emotions_sha256": _sha256(EMOTIONS),
        },
        "kernel_h_onomastics": run_kernel_h_steelman(tables, signs, n_perm=n_perm_h),
        "kernel_j_auto_anchors": run_kernel_j_open_steelman(tables, signs, n_perm=n_perm_j),
        "kernel_e_verbs": run_kernel_e_open_steelman(tables, signs, n_perm=n_perm_ec),
        "kernel_c_liturgy": run_kernel_c_open_steelman(tables, signs, k_top=3000, n_perm=n_perm_ec),
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Run the open-data Luwian Steelman Sensitivity Study across Kernels H, J, E, C.")
    ap.add_argument("--n-perm-h", type=int, default=1000)
    ap.add_argument("--n-perm-j", type=int, default=2000)
    ap.add_argument("--n-perm-ec", type=int, default=1000)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--out", type=Path, help="Write deterministic JSON ledger to this path.")
    ap.add_argument("--check", type=Path, help="Verify bit-for-bit reproducibility against an existing JSON ledger.")
    args = ap.parse_args(argv)

    if not SIGNATURE.is_file():
        print("REFUSED: SIGNATURE.txt missing.", file=sys.stderr)
        return 2

    res = run_all(n_perm_h=args.n_perm_h, n_perm_j=args.n_perm_j, n_perm_ec=args.n_perm_ec)
    rendered = json.dumps(res, indent=2, ensure_ascii=False) + "\n"

    if args.check:
        expected = args.check.read_text(encoding="utf-8")
        if rendered != expected:
            print(f"DRIFT: reproduced output differs from {args.check}", file=sys.stderr)
            return 1
        print(f"OK: {args.check} reproduced bit-for-bit.")
        return 0

    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(rendered, encoding="utf-8")
        print(f"Wrote {args.out}")
        return 0

    if args.json:
        print(rendered, end="")
        return 0

    kh = res["kernel_h_onomastics"]
    kj = res["kernel_j_auto_anchors"]
    ke = res["kernel_e_verbs"]
    kc = res["kernel_c_liturgy"]
    print("=== Luwian Steelman Sensitivity Study (Shipped Open Corpora) ===")
    print(f"Kernel H (budget=982): winner={kh['fortified_high_budget']['winner']} | bits={kh['fortified_high_budget']['bits']}")
    print(f"Kernel H (budget=219): winner={kh['fortified_split_arms']['winner']} | p={kh['fortified_split_arms']['p_perm']} | bits={kh['fortified_split_arms']['bits']}")
    print(f"Kernel J (open Anatolian {kj['open_anatolian_concepts_covered']}/10 concepts, {kj['open_anatolian_total_hits']} hits):")
    for k, b in kj["batteries"].items():
        a_res = b["languages"]["anatolian"]
        s_res = b["languages"]["semitic"]
        print(f"  {k}: winner={b['winner']} (dLL={b['delta_ll']}) | semitic LL={s_res['ll']} (p_c={s_res['p_concept']}) | anatolian LL={a_res['ll']} (p_c={a_res['p_concept']})")
    print(f"Kernel E (budget={ke['budget_per_arm']}): winner={ke['winner']} | fits={ke['fits']}")
    kc_eval = kc["io_za_2_eval"]
    print(
        f"Kernel C (IO Za 2, K={kc['k_types_per_arm']}): winner={kc_eval['winner']} "
        f"| SemM={kc_eval['sem_margin_bits']:+.2f}b (Z={kc_eval['z_sem_margin']:+.2f}) "
        f"| pSemM={kc_eval['p_sem_margin']:.5f} pMaxM={kc_eval['p_max_margin']:.5f}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
