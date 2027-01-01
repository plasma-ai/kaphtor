#!/usr/bin/env python3
"""Shoresh v2 pre-gold validation harness: A8 calibration, A9 five-family planted-signal power,
and bounded-vs-exhaustive retrieval exactness audit.

Strictly read-only against corpus and gold fixtures (enforces the library-level gold guard on
every single planted or sampled word).

Usage:
  uv run tools/linear_a/validation/shoresh_v2_checks.py a8 --stratum ba_attested --draws 300 --n-null 100
  uv run tools/linear_a/validation/shoresh_v2_checks.py a9 --stratum ba_attested --per-family 25 --n-null 100
  uv run tools/linear_a/validation/shoresh_v2_checks.py retrieval --stratum ba_attested --n-words 30

Attribution: di Mino
"""
from __future__ import annotations

import argparse
import json
import math
import random
import sys
import time
from collections import Counter
from pathlib import Path
from typing import Any

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
    __package__ = "tools.linear_a.validation"

from ...core.shoresh_v2 import (
    DEFAULT_CV_INDEX,
    FAMILIES,
    PROV_ABJAD,
    GoldSetViolationError,
    ShoreshV2,
    SignAtom,
    UnmappedSignError,
    generate_null_t,
    load_cv_spaces,
    parse_word,
    randomized_p_ge,
)
from ...core.shoresh_v2.scribal import SourceUnit, series_log_probs
from .root_match_phase0 import GOLD_V3_PATH


def ks_uniform_stat(ps: list[float]) -> tuple[float, float]:
    """One-sample Kolmogorov-Smirnov D statistic against U(0,1) and asymptotic p-value."""
    n = len(ps)
    if n == 0:
        return 0.0, 1.0
    xs = sorted(ps)
    d = max(max((i + 1) / n - x, x - i / n) for i, x in enumerate(xs))
    # Asymptotic Kolmogorov distribution survival approximation
    lam = (math.sqrt(n) + 0.12 + 0.11 / math.sqrt(n)) * d
    if lam <= 0.0:
        return d, 1.0
    p = 2.0 * sum(((-1) ** (k - 1)) * math.exp(-2.0 * (k * lam) ** 2) for k in range(1, 30))
    return round(d, 5), round(max(0.0, min(1.0, p)), 5)


def _is_gold(eng: ShoreshV2, atoms: tuple[SignAtom, ...]) -> bool:
    """True when the engine's gold guard refuses this sign sequence."""
    try:
        eng._check_gold_atoms(atoms, gold_run=False)
    except GoldSetViolationError:
        return True
    return False


def run_a8(args: argparse.Namespace) -> dict[str, Any]:
    """A8 calibration gate: check randomized Null-T p-values on held-out synthetic draws across lengths."""
    t0 = time.perf_counter()
    spaces, _ = load_cv_spaces(Path(args.index), stratum_scope=args.stratum)
    eng = ShoreshV2(spaces, gold_path=GOLD_V3_PATH)

    # Synthetic template seeds for 2-sign, 3-sign, and 4-sign CV words
    templates = {
        2: parse_word("KA-SU"),
        3: parse_word("KA-RA-MU"),
        4: parse_word("TA-NI-SI-KA"),
    }
    rng = random.Random(args.seed)
    by_len: dict[str, Any] = {}
    all_ps: dict[str, list[float]] = {f: [] for f in FAMILIES}
    all_margin_ps: list[float] = []

    for L, tmpl in templates.items():
        # Draw held-out Null-T test words + one shared reference pool of Null-T decoys of the same template!
        # Wait: for exact exchangeability, each held-out word is scored against its OWN independent Null-T draws.
        test_draws, _ = generate_null_t(tmpl, eng.pos_model, args.draws, args.seed + L * 1000, f"A8_TEST_L{L}")
        fam_ps: dict[str, list[float]] = {f: [] for f in FAMILIES}
        margin_ps: list[float] = []

        for idx, w_atoms in enumerate(test_draws):
            if _is_gold(eng, w_atoms):
                continue
            w_str = "-".join(a.canonical for a in w_atoms)
            ref_draws, _ = generate_null_t(w_atoms, eng.pos_model, args.n_null, args.seed + L * 10000 + idx, w_str)
            obs_scores = {f: eng._family_info_bits_unchecked(f, w_atoms) for f in FAMILIES}
            obs_m, _ = eng._margin_for(obs_scores, "semitic")

            ref_fams: dict[str, list[float]] = {f: [] for f in FAMILIES}
            ref_margins: list[float] = []
            for d_atoms in ref_draws:
                if _is_gold(eng, d_atoms):
                    continue
                ds = {f: eng._family_info_bits_unchecked(f, d_atoms) for f in FAMILIES}
                for f in FAMILIES:
                    if ds[f] is not None:
                        ref_fams[f].append(ds[f])  # type: ignore[arg-type]
                dm, _ = eng._margin_for(ds, "semitic")
                if dm is not None:
                    ref_margins.append(dm)

            for f in FAMILIES:
                if obs_scores[f] is not None and ref_fams[f]:
                    rp = randomized_p_ge(obs_scores[f], ref_fams[f], rng.random())  # type: ignore[arg-type]
                    fam_ps[f].append(rp)
                    all_ps[f].append(rp)
            if obs_m is not None and ref_margins:
                rmp = randomized_p_ge(obs_m, ref_margins, rng.random())
                margin_ps.append(rmp)
                all_margin_ps.append(rmp)

        by_len[str(L)] = {
            "n_draws": len(test_draws),
            "families": {
                f: {
                    "ks_d": ks_uniform_stat(ps)[0],
                    "ks_p": ks_uniform_stat(ps)[1],
                    "share_lt_005": round(sum(p < 0.05 for p in ps) / max(1, len(ps)), 4),
                }
                for f, ps in fam_ps.items()
            },
            "semitic_margin": {
                "ks_d": ks_uniform_stat(margin_ps)[0],
                "ks_p": ks_uniform_stat(margin_ps)[1],
                "share_lt_005": round(sum(p < 0.05 for p in margin_ps) / max(1, len(margin_ps)), 4),
            },
        }

    pooled = {
        f: {
            "n": len(ps),
            "ks_d": ks_uniform_stat(ps)[0],
            "ks_p": ks_uniform_stat(ps)[1],
            "share_lt_005": round(sum(p < 0.05 for p in ps) / max(1, len(ps)), 4),
            "passes_a8": ks_uniform_stat(ps)[1] >= 0.01 and 0.025 <= (sum(p < 0.05 for p in ps) / max(1, len(ps))) <= 0.075,
        }
        for f, ps in all_ps.items()
    }
    mp_d, mp_p = ks_uniform_stat(all_margin_ps)
    mp_rate = sum(p < 0.05 for p in all_margin_ps) / max(1, len(all_margin_ps))

    return {
        "check": "A8_v2",
        "stratum": args.stratum,
        "draws_per_length": args.draws,
        "n_null": args.n_null,
        "seconds": round(time.perf_counter() - t0, 2),
        "by_length": by_len,
        "pooled_families": pooled,
        "pooled_semitic_margin": {
            "n": len(all_margin_ps),
            "ks_d": mp_d,
            "ks_p": mp_p,
            "share_lt_005": round(mp_rate, 4),
        },
    }


def _spell_units_aegean(units: tuple[SourceUnit, ...], family: str, rng: random.Random) -> str | None:
    """Spell a candidate source form into a valid Linear A CV sign group using Aegean scribal conventions."""
    signs: list[str] = []
    # Series -> available Linear B grid vowels
    avail = {
        "": "aeiou", "D": "aeiou", "K": "aeiou", "M": "aeiou", "N": "aeiou",
        "P": "aeiou", "R": "aeiou", "S": "aeiou", "T": "aeiou",
        "J": "ae", "Q": "ae", "W": "aei", "Z": "ae",
    }
    for u in units:
        if u.role == "coda_guttural":
            continue
        if u.role == "coda_omissible":
            # 50% omit coda, 50% write plene with echo vowel
            if rng.random() < 0.50 or not u.echo_vowels:
                continue
            v = rng.choice(u.echo_vowels)
        elif u.role == "coda_stop":
            if rng.random() < 0.20 or not u.echo_vowels:
                continue
            v = rng.choice(u.echo_vowels)
        elif u.role == "abjad_c":
            v = rng.choice("aiu")
        else:
            v = u.vowel or rng.choice("aiu")

        probs = series_log_probs(family, u.consonant)
        best_s = max(probs, key=probs.__getitem__)
        if best_s == "" and u.role in ("coda_omissible", "coda_stop", "abjad_c"):
            continue
        # Map vowel to an available sign in that series
        if v not in avail[best_s]:
            v = avail[best_s][0]
        signs.append(f"{best_s}{v.upper()}")
    if not (2 <= len(signs) <= 5):
        return None
    return "-".join(signs)


def run_a9(args: argparse.Namespace) -> dict[str, Any]:
    """A9 five-family planted-signal power & 5x5 confusion matrix gate."""
    t0 = time.perf_counter()
    spaces, _ = load_cv_spaces(Path(args.index), stratum_scope=args.stratum)
    eng = ShoreshV2(spaces, gold_path=GOLD_V3_PATH)
    rng = random.Random(args.seed)

    confusion: dict[str, Counter] = {f: Counter() for f in FAMILIES}
    power_by_fam: dict[str, dict[str, Any]] = {}
    power_by_len: dict[str, Counter] = {}

    for fam in FAMILIES:
        sp = spaces[fam]
        # Prefer vocalized surface entries (or abjad for Egyptian) with 2..4 syllables
        pool = [
            e for e in sp.entries
            if e.morph_rule in ("surface", "abjad_surface")
            and (fam == "egyptian" or e.provenance != PROV_ABJAD)
            and 2 <= len(e.units) <= 4
        ]
        # Deduplicate by cluster_id so we plant distinct roots
        seen_c: set[str] = set()
        uniq_pool = []
        rng.shuffle(pool)
        for e in pool:
            if e.cluster_id not in seen_c:
                seen_c.add(e.cluster_id)
                uniq_pool.append(e)

        tested = det_t = det_both = rec_top5 = disc_win = 0
        for e in uniq_pool:
            if tested >= args.per_family:
                break
            spelled = _spell_units_aegean(e.units, fam, rng)
            if not spelled:
                continue
            try:
                res = eng.query(spelled, focal_family=fam, n_null=args.n_null, seed=args.seed + tested, run_semantic=False)
            except (GoldSetViolationError, UnmappedSignError):
                continue
            tested += 1
            fe = res.families[fam]
            t_ok = fe.p_null_t is not None and fe.p_null_t < 0.05
            g_ok = (fe.p_null_g is not None and fe.p_null_g < 0.05) if res.grid_p_floor < 0.05 else True
            if t_ok:
                det_t += 1
            if t_ok and g_ok:
                det_both += 1
            if any(h.cluster_id == e.cluster_id for h in fe.top_hits):
                rec_top5 += 1
            if res.winning_family == fam:
                disc_win += 1
            confusion[fam][res.winning_family or "NONE"] += 1
            if fam == "semitic":
                bk = power_by_len.setdefault(str(res.n_signs), Counter())
                bk["n"] += 1
                bk["det_t"] += int(t_ok)
                bk["det_both"] += int(t_ok and g_ok)
                bk["win_sem"] += int(res.winning_family == "semitic")

        power_by_fam[fam] = {
            "planted": tested,
            "power_null_t": round(det_t / max(1, tested), 4),
            "power_null_t_and_g": round(det_both / max(1, tested), 4),
            "root_hit_at_5": round(rec_top5 / max(1, tested), 4),
            "family_win_rate": round(disc_win / max(1, tested), 4),
        }

    return {
        "check": "A9_v2_5family",
        "stratum": args.stratum,
        "per_family": args.per_family,
        "n_null": args.n_null,
        "seconds": round(time.perf_counter() - t0, 2),
        "power_by_family": power_by_fam,
        "semitic_by_sign_count": {k: dict(v) for k, v in sorted(power_by_len.items())},
        "confusion_matrix": {f: dict(c) for f, c in confusion.items()},
    }


def run_retrieval(args: argparse.Namespace) -> dict[str, Any]:
    """Compare bounded signature retrieval against exact exhaustive forward summation."""
    t0 = time.perf_counter()
    spaces, _ = load_cv_spaces(Path(args.index), stratum_scope=args.stratum)
    eng = ShoreshV2(spaces, gold_path=GOLD_V3_PATH)

    # Sample non-gold corpus words
    rng = random.Random(args.seed)
    cands = sorted(eng.pos_model.real_words)
    rng.shuffle(cands)
    diffs: dict[str, list[float]] = {f: [] for f in FAMILIES}
    checked = 0
    for w in cands:
        if checked >= args.n_words:
            break
        try:
            eng._check_gold_word(w, gold_run=False)
            atoms = parse_word(w)
        except (GoldSetViolationError, UnmappedSignError):
            continue
        checked += 1
        for f in FAMILIES:
            b_idx = eng.family_info_bits(f, atoms, exhaustive=False)
            b_exh = eng.family_info_bits(f, atoms, exhaustive=True)
            if b_idx is not None and b_exh is not None:
                diffs[f].append(abs(b_idx - b_exh))

    return {
        "check": "retrieval_exactness_v2",
        "stratum": args.stratum,
        "words_checked": checked,
        "seconds": round(time.perf_counter() - t0, 2),
        "error_bits_by_family": {
            f: {
                "mean_abs_err": round(sum(arr) / max(1, len(arr)), 4),
                "max_abs_err": round(max(arr, default=0.0), 4),
                "share_under_010": round(sum(x < 0.10 for x in arr) / max(1, len(arr)), 4),
            }
            for f, arr in diffs.items()
        },
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Shoresh v2 validation checks (A8, A9, retrieval)")
    sub = parser.add_subparsers(dest="cmd", required=True)

    for name in ("a8", "a9", "retrieval"):
        p = sub.add_parser(name)
        p.add_argument("--index", default=str(DEFAULT_CV_INDEX))
        p.add_argument("--stratum", default="ba_attested",
                       choices=["ba_attested", "ba_reconstructible", "diachronic", "all"])
        p.add_argument("--seed", type=int, default=20261217)
        if name == "a8":
            p.add_argument("--draws", type=int, default=120)
            p.add_argument("--n-null", type=int, default=100)
        elif name == "a9":
            p.add_argument("--per-family", type=int, default=25)
            p.add_argument("--n-null", type=int, default=100)
        elif name == "retrieval":
            p.add_argument("--n-words", type=int, default=20)

    args = parser.parse_args(argv)
    if args.cmd == "a8":
        out = run_a8(args)
    elif args.cmd == "a9":
        out = run_a9(args)
    else:
        out = run_retrieval(args)
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
