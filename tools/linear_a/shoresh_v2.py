#!/usr/bin/env python3
"""Shoresh v2 CLI: directional Aegean-CV scribal-convention cognate & five-family discrimination engine.

Supports Linear A (`LA`) and Cretan Hieroglyphic (`CH`). Report-only: every result enters at
SPECULATIVE. Enforces the fail-closed gold-set guard BEFORE loading SQLite unless `--gold-run`.

Exit status:
  0  ok
  1  one or more words had an unmapped sign
  2  index missing, stale, unreadable, or --file unreadable
  3  gold-set word refused or gold file unreadable/malformed

Usage:
  uv run tools/linear_a/shoresh_v2.py --build-index
  uv run tools/linear_a/shoresh_v2.py SA-RA-PU MA-RA-KU --stratum ba_attested --explain
  uv run tools/linear_a/shoresh_v2.py KA-RA-MU --script CH --stratum ba_reconstructible

Attribution: di Mino
"""
from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from pathlib import Path
from typing import Any

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    __package__ = "tools.linear_a"

from ..core.shoresh_v2 import (
    DEFAULT_CV_INDEX,
    FAMILIES,
    GoldSetViolationError,
    IndexStaleError,
    ShoreshV2,
    UnmappedSignError,
    build_cv_index,
    build_gold_guard,
    canonicalize_word,
    load_cv_spaces,
)
from .validation.root_match_phase0 import GOLD_V3_PATH, frozen_index_exclusions


def _fmt(x: float | None, digits: int = 3) -> str:
    return "—" if x is None else f"{x:.{digits}f}"


def _fmt_signed(x: float | None, digits: int = 2) -> str:
    return "—" if x is None else f"{x:+.{digits}f}"


def render_text(results: list[dict[str, Any]], *, explain: bool = False) -> str:
    lines: list[str] = []
    for r in results:
        if "error" in r:
            lines.append(f"{r['word']}: ERROR {r['error']}")
            continue
        lines.append("")
        lines.append(
            f"{r['word']}  [{r['script']}, {r['stratum_scope']}]  "
            f"{r['n_signs']} signs / {r['n_consonants']}C  verdict={r['verdict']}  "
            f"winner={r['winning_family'] or '—'}"
        )
        lines.append(
            f"  focal ({r['focal_family']}): I={_fmt_signed(r['focal_info_bits'], 2)} bits  "
            f"margin vs {r['best_rival_family'] or '—'}={_fmt_signed(r['family_margin_bits'], 2)} bits  "
            f"(p_M_T={_fmt(r['p_margin_null_t'], 4)}, p_M_G={_fmt(r['p_margin_null_g'], 4)})"
        )
        lines.append(
            f"  vocalic gain (Null V): {_fmt_signed(r['vocalic_gain_bits'], 2)} bits  "
            f"p_V={_fmt(r['p_vocalic_gain'], 4)}  "
            f"grid_floor={_fmt(r['grid_p_floor'], 4)} ({r['grid_assignments']} assigns)"
        )
        for fam, fe in r["families"].items():
            lines.append(
                f"  family {fam:<9s} ({fe['n_clusters']:>5d} cl): "
                f"I={_fmt(fe['info_bits'], 2):>6s} b  "
                f"p_T={_fmt(fe['p_null_t'], 4):>6s}  "
                f"p_G={_fmt(fe['p_null_g'], 4):>6s}  "
                f"p_V={_fmt(fe['p_null_v'], 4):>6s}  "
                f"nullT_q95={_fmt(fe['null_t_q95_bits'], 2):>6s}"
            )
            if fam == r["focal_family"] or explain:
                for h in fe["top_hits"]:
                    trace = " + ".join(h["scribal_trace"])
                    lines.append(
                        f"      #{h['cluster_id']:<12s} [{h['stratum']}/{h['provenance']}] "
                        f"{h['form_raw']} ({h['branch']}; {h['morph_rule']})  "
                        f"fit={h['syllabic_fit_bits']:+.2f}b  post={h['posterior_share']:.2f}  "
                        f"'{h['meaning'][:48]}'"
                    )
                    lines.append(f"        scribal: {trace}")
        sem = r.get("semantic")
        if sem is not None:
            if sem["context"] is None:
                lines.append(f"  semantic: no attested context ({sem['known_attestations']}/{sem['attestations']})")
            else:
                bh = sem["best_fitting_hit"]
                bh_str = (
                    f"#{bh['cluster_id']} {bh['form_raw']} '{bh['meaning'][:36]}'"
                    if bh
                    else "none"
                )
                lines.append(
                    f"  semantic ({','.join(sem['context'])}; {sem['fitting_clusters']} fit): "
                    f"I_sem={_fmt_signed(sem['info_bits_sem'], 2)}b  p_T_sem={_fmt(sem['p_null_t_sem'], 4)}  "
                    f"p_G_sem={_fmt(sem['p_null_g_sem'], 4)}  same_root={sem['matches_top_phonological_cluster']}  "
                    f"best={bh_str}"
                )
        for note in r.get("notes", ()):
            lines.append(f"  note: {note}")
        lines.append(f"  {r['footer']}")
    return "\n".join(lines).lstrip("\n")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Shoresh v2 directional Aegean-CV scribal scorer")
    parser.add_argument("words", nargs="*", help="Hyphenated Aegean sign groups (e.g. KA-RA-MU)")
    parser.add_argument("--file", help="One sign group per line")
    parser.add_argument("--index", default=str(DEFAULT_CV_INDEX), help="Path to root_index_cv.v1.sqlite")
    parser.add_argument("--build-index", action="store_true", help="Build/rebuild root_index_cv.v1.sqlite")
    parser.add_argument("--allow-stale", action="store_true", help="Load a stale index (marked unchecked)")
    parser.add_argument("--full-index", action="store_true", help="Disable frozen A4 exclusions when building")
    parser.add_argument("--names", action="store_true", help="Include onomastic entries when building")
    parser.add_argument("--stratum", default="ba_reconstructible",
                        choices=["ba_attested", "ba_reconstructible", "diachronic", "all"])
    parser.add_argument("--focal", default="semitic", choices=list(FAMILIES))
    parser.add_argument("--script", default="LA", choices=["LA", "CH"])
    parser.add_argument("--n", type=int, default=500, help="Null replicates per channel (Null G, T, V)")
    parser.add_argument("--seed", type=int, default=20261217)
    parser.add_argument("--top", type=int, default=5)
    parser.add_argument("--conventional-values", action="store_true", help="Linear B values only")
    parser.add_argument("--no-semantic", action="store_true", help="Skip semantic gate")
    parser.add_argument("--exhaustive", action="store_true", help="Disable signature retrieval (exact brute force)")
    parser.add_argument("--explain", action="store_true", help="Show top scribal traces for all five families")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--gold-run", action="store_true", help="Lift gold-set guard (authorized gold runs only)")
    args = parser.parse_args(argv)

    if args.n < 0:
        parser.error("--n must be >= 0")
    if args.top < 1:
        parser.error("--top must be >= 1")

    index_path = Path(args.index)
    if args.build_index:
        try:
            excl = frozenset() if args.full_index else frozenset(frozen_index_exclusions(GOLD_V3_PATH))
            prov = build_cv_index(index_path, exclude_numbers=excl, names=args.names, overwrite=True)
        except (OSError, ValueError, IndexStaleError) as e:
            print(f"build failed: {e}", file=sys.stderr)
            return 2
        print(json.dumps(prov, ensure_ascii=False, indent=2, allow_nan=False))
        if not args.words and not args.file:
            return 0

    words = list(args.words)
    if args.file:
        try:
            words.extend(ln.strip() for ln in Path(args.file).read_text(encoding="utf-8").splitlines() if ln.strip())
        except OSError as e:
            print(f"cannot read --file {args.file}: {e}", file=sys.stderr)
            return 2
    if not words:
        parser.error("provide one or more sign groups, --file, or --build-index")

    # Fail-fast gold-set check BEFORE loading SQLite (matches v1 §6 exit 3 behavior)
    if not args.gold_run:
        try:
            is_gold_word, _ = build_gold_guard(GOLD_V3_PATH, conventional=args.conventional_values)
        except (OSError, ValueError, UnicodeDecodeError) as e:
            print(f"gold set unreadable or malformed: {e}", file=sys.stderr)
            return 3
        blocked = [w for w in words if is_gold_word(canonicalize_word(w))]
        if blocked:
            print(
                f"refused gold-set word(s) before loading index: {', '.join(blocked)} "
                "(--gold-run is for authorized gold runs only)",
                file=sys.stderr,
            )
            return 3

    if not index_path.exists():
        print(f"index not found: {index_path.name} (run with --build-index first)", file=sys.stderr)
        return 2

    try:
        spaces, prov = load_cv_spaces(
            index_path,
            stratum_scope=args.stratum,
            check_inputs=not args.allow_stale,
        )
    except (IndexStaleError, OSError, sqlite3.DatabaseError, ValueError) as e:
        print(str(e), file=sys.stderr)
        return 2

    try:
        engine = ShoreshV2(
            spaces,
            conventional=args.conventional_values,
            gold_path=GOLD_V3_PATH,
            enforce_gold_guard=not args.gold_run,
        )
    except GoldSetViolationError as e:
        print(str(e), file=sys.stderr)
        return 3

    results: list[dict[str, Any]] = []
    exit_code = 0
    for w in words:
        try:
            res = engine.query(
                w,
                focal_family=args.focal,
                script=args.script,
                n_null=args.n,
                seed=args.seed,
                top=args.top,
                run_semantic=not args.no_semantic,
                exhaustive=args.exhaustive,
                gold_run=args.gold_run,
            )
            results.append(res.to_json())
        except GoldSetViolationError as e:
            print(str(e), file=sys.stderr)
            return 3
        except UnmappedSignError as e:
            results.append({"word": w, "error": f"unmapped sign: {e}"})
            exit_code = 1

    if args.json:
        print(
            json.dumps(
                {"index": index_path.name, "provenance": prov, "results": results},
                ensure_ascii=False,
                indent=1,
                allow_nan=False,
            )
        )
    else:
        print(render_text(results, explain=args.explain))
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
