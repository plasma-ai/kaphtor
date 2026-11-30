#!/usr/bin/env python3
"""Deterministic, zero-LLM Linear A sign-value auditor & unread-sign narrower.

Confirms/audits proposed sign values (phonemic, logograms, fractions) under strict Leave-One-Sign-Out
(LOSO) Linear B values, and narrows down remaining unread signs using Shoresh decoy nulls, 4-rival
competitors, Kernel I/B morphology, Kernel K Corazza-Ferrara arithmetic, LB ROC calibration,
minimal-pair alternation frames, and single-connection ANE DuckDB corroboration.

Outputs go to --out or $XDG_CACHE_HOME/kaphtor/linear-a/sign-audit/ (never inside data/).

Usage:
    uv run tools/linear_a/sign_audit.py calibrate [--n-perm 100] [--out DIR]
    uv run tools/linear_a/sign_audit.py audit-proposed [--class all|phonemic|logogram|fraction] [--ane-dir PATH]
    uv run tools/linear_a/sign_audit.py narrow-unread [--kind all|syllabogram|ligature|vessel|logogram|unlisted] [--top 30]
    uv run tools/linear_a/sign_audit.py sign "*314" [--candidates HA,ḤA,BU] [--n-perm 500] [--json]

Attribution: di Mino
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    __package__ = "tools.linear_a"

from ..core import sign_audit_core as sac
from ..core.skeleton import SIGN_DECOMPOSITION, SIGN_STATUS
from ..paths import DATA, NotInCheckout


def _write_outputs(out_dir: Path, stem: str, payload: dict[str, Any]) -> tuple[Path, Path]:
    resolved = out_dir.expanduser().resolve()
    if resolved.is_relative_to(DATA.resolve()):
        raise ValueError(f"refused: {resolved} is inside {DATA}; choose --out outside data/")
    resolved.mkdir(parents=True, exist_ok=True)
    json_path = resolved / f"{stem}.json"
    md_path = resolved / f"{stem}.md"
    json_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    md_path.write_text(sac.format_markdown_report(payload), encoding="utf-8")
    return json_path, md_path


def _cmd_calibrate(args: argparse.Namespace) -> int:
    ctx = sac.build_audit_context(skill_dir=args.skill_dir, ane_dir=args.ane_dir, enable_ane=not args.no_ane)
    cal = sac.run_calibration_gate(ctx, n_perm=args.n_perm, seed=args.seed)
    payload = {
        "mode": "calibrate",
        "seed": args.seed,
        "strict_lb_loso": True,
        "provenance": ctx.provenance,
        "ane_views": ctx.ane_corroborator.views if ctx.ane_corroborator else [],
        "calibration": cal,
    }
    if args.json:
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    else:
        jp, mp = _write_outputs(args.out or sac.default_cache_dir(), "calibration_report", payload)
        print(sac.format_markdown_report(payload))
        print(f"wrote: {jp}\nwrote: {mp}")
    return 0 if cal["overall_pass"] else 1


def _cmd_audit_proposed(args: argparse.Namespace) -> int:
    ctx = sac.build_audit_context(skill_dir=args.skill_dir, ane_dir=args.ane_dir, enable_ane=not args.no_ane)
    sv_doc = sac.load_sign_values_queue()
    res_sum = sv_doc.get("resolution_summary") or {}
    proposed = res_sum.get("proposed") or {}

    payload: dict[str, Any] = {
        "mode": "audit-proposed",
        "sign_class": args.sign_class,
        "seed": args.seed,
        "strict_lb_loso": True,
        "provenance": ctx.provenance,
        "ane_views": ctx.ane_corroborator.views if ctx.ane_corroborator else [],
    }

    if args.sign_class in ("all", "phonemic"):
        phon_rows: list[dict[str, Any]] = []
        # Include resolved + proposed phonemic entries, plus speculative signs (<0.5 in SIGN_STATUS) if requested
        items = list(proposed.get("phonemic") or [])
        if args.include_resolved:
            for raw_r in res_sum.get("phonemic") or []:
                items.insert(0, {"entry": raw_r.split("(")[0].strip(), "evidence": raw_r, "resolved": True})
        if args.include_speculative:
            for s_key, st in SIGN_STATUS.items():
                if st == "speculative":
                    dec = SIGN_DECOMPOSITION.get(s_key)
                    if dec:
                        val = f"{(dec[0] or '').upper()}{dec[1].upper()}"
                        items.append({"entry": f"{s_key}={val}", "evidence": "speculative in SIGN_STATUS"})

        for idx, item in enumerate(items, start=1):
            sign_k, val_k = sac.normalize_proposed_entry(item["entry"])
            print(f"[audit-proposed {idx}/{len(items)}] {sign_k} ({val_k})", file=sys.stderr, flush=True)
            dossier = sac.audit_single_sign(
                ctx, sign_k, proposed_value=val_k, file_metadata=item,
                n_perm=args.n_perm, top_k_deep=args.top_k, seed=args.seed,
            )
            phon_rows.append(dossier)
        payload["phonemic"] = phon_rows

    if args.sign_class in ("all", "logogram"):
        logo_rows: list[dict[str, Any]] = []
        for item in proposed.get("logograms") or []:
            sign_k, _ = sac.normalize_proposed_entry(item["entry"])
            logo_rows.append(sac.audit_non_phonemic_sign(ctx, sign_k, file_metadata=item))
        payload["logograms"] = logo_rows

    if args.sign_class in ("all", "fraction"):
        payload["fractions"] = sac.audit_fractions_plane(ctx, sv_doc)

    if args.json:
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    else:
        jp, mp = _write_outputs(args.out or sac.default_cache_dir(), "proposed_sign_audit", payload)
        print(sac.format_markdown_report(payload))
        print(f"wrote: {jp}\nwrote: {mp}")
    return 0


def _cmd_narrow_unread(args: argparse.Namespace) -> int:
    ctx = sac.build_audit_context(skill_dir=args.skill_dir, ane_dir=args.ane_dir, enable_ane=not args.no_ane)
    unread_doc = sac.load_unread_signs_queue()
    sv_doc = sac.load_sign_values_queue()
    sole_map = sac.compute_sole_blocker_priorities(unread_doc) if not args.no_sole_rank else {}

    queue: list[dict[str, Any]] = []
    seen: set[str] = set()

    # 1. Entries from unread_signs.json
    if args.kind != "unlisted":
        for entry in unread_doc.get("entries") or []:
            if args.kind != "all" and entry.get("kind") != args.kind:
                continue
            if int(entry.get("frequency", 0)) < args.min_freq:
                continue
            cs = sac.canon_sign(entry["sign"])
            if cs in seen:
                continue
            seen.add(cs)
            sb = sole_map.get(cs, 0)
            queue.append({
                "sign": cs,
                "queue_source": f"unread_signs:{entry.get('kind')}",
                "priority_score": sb * 10 + int(entry.get("frequency", 0)) + (3 if entry.get("cross_site") else 0),
                "sole_blocker_records": sb,
                "meta": entry,
            })

    # 2. Starred corpus signs completely absent from sign_values.json (often embedded inside unread words!)
    if args.kind in ("all", "unlisted", "syllabogram"):
        for row in sac.discover_unlisted_starred_signs(ctx, sv_doc):
            if row["total_tokens"] < args.min_freq:
                continue
            if args.kind == "syllabogram" and row["word_tokens"] == 0:
                continue
            cs = row["sign"]
            if cs in seen:
                continue
            seen.add(cs)
            queue.append({
                "sign": cs,
                "queue_source": "unlisted_starred",
                "priority_score": row["word_tokens"] * 5 + row["total_tokens"] + len(row["sites"]) * 2,
                "sole_blocker_records": sole_map.get(cs, 0),
                "meta": row,
            })

    queue.sort(key=lambda r: (-r["priority_score"], r["sign"]))
    selected = queue[: args.top]

    results: list[dict[str, Any]] = []
    for idx, item in enumerate(selected, start=1):
        print(f"[narrow-unread {idx}/{len(selected)}] {item['sign']}", file=sys.stderr, flush=True)
        # Standalone known-LB syllabograms in unread_signs.json (A, O, JA, PU, WI...) already have agreed
        # phonetic values; narrow their standalone logographic/abbreviation meaning instead of re-sweeping CV.
        is_known_lb_standalone = item["queue_source"] == "unread_signs:syllabogram"
        dossier = sac.audit_single_sign(
            ctx, item["sign"], file_metadata=item["meta"],
            n_perm=args.n_perm, top_k_deep=args.top_k, seed=args.seed,
            standalone_only=is_known_lb_standalone,
        )
        dossier["queue_source"] = item["queue_source"]
        dossier["sole_blocker_records"] = item["sole_blocker_records"]
        results.append(dossier)

    payload = {
        "mode": "narrow-unread",
        "kind_filter": args.kind,
        "min_freq": args.min_freq,
        "queue_total_matching": len(queue),
        "evaluated_count": len(results),
        "seed": args.seed,
        "strict_lb_loso": True,
        "provenance": ctx.provenance,
        "ane_views": ctx.ane_corroborator.views if ctx.ane_corroborator else [],
        "narrowed_unread": results,
    }
    if args.json:
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    else:
        jp, mp = _write_outputs(args.out or sac.default_cache_dir(), "unread_signs_narrowing", payload)
        print(sac.format_markdown_report(payload))
        print(f"wrote: {jp}\nwrote: {mp}")
    return 0


def _cmd_sign(args: argparse.Namespace) -> int:
    ctx = sac.build_audit_context(skill_dir=args.skill_dir, ane_dir=args.ane_dir, enable_ane=not args.no_ane)
    sv_doc = sac.load_sign_values_queue()
    target = sac.canon_sign(args.target)

    # Check if there is a proposed value on file (post-hoc comparison only)
    proposed_val = args.proposed
    file_meta: dict[str, Any] | None = None
    for grp in ("phonemic", "logograms"):
        for item in ((sv_doc.get("resolution_summary") or {}).get("proposed") or {}).get(grp, []):
            sk, vk = sac.normalize_proposed_entry(item["entry"])
            if sk == target:
                file_meta = item
                if proposed_val is None and grp == "phonemic":
                    proposed_val = vk
                break

    extras = [c.strip() for c in args.candidates.split(",") if c.strip()] if args.candidates else None
    dossier = sac.audit_single_sign(
        ctx, target, proposed_value=proposed_val, file_metadata=file_meta,
        extra_candidates=extras, n_perm=args.n_perm, top_k_deep=args.top_k, seed=args.seed,
    )
    payload = {
        "mode": f"sign:{target}",
        "seed": args.seed,
        "strict_lb_loso": True,
        "provenance": ctx.provenance,
        "ane_views": ctx.ane_corroborator.views if ctx.ane_corroborator else [],
        "dossier": dossier,
    }
    if args.json:
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    else:
        safe_name = target.replace("*", "star_").replace("+", "_plus_").replace("/", "_")
        jp, mp = _write_outputs(args.out or sac.default_cache_dir(), f"sign_{safe_name}", payload)
        print(json.dumps(dossier, indent=2, ensure_ascii=False))
        print(f"\nwrote: {jp}\nwrote: {mp}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--out", type=Path, default=None, help="Output directory (outside data/)")
    common.add_argument("--skill-dir", type=Path, default=None, help="Optional linear-a-decipherment skill directory")
    common.add_argument("--ane-dir", type=Path, default=None, help="Optional ancient-near-east-research directory")
    common.add_argument("--no-ane", action="store_true", help="Skip optional ANE DuckDB corroboration")
    common.add_argument("--n-perm", type=int, default=200, help="Family C permutations per word (default: 200)")
    common.add_argument("--top-k", type=int, default=5, help="Top CV cells given deep permutation nulls (default: 5)")
    common.add_argument("--seed", type=int, default=sac.DEFAULT_SEED, help="Deterministic RNG seed")
    common.add_argument("--json", action="store_true", help="Print JSON payload to stdout")

    sub = p.add_subparsers(dest="command", required=True)

    sp_cal = sub.add_parser("calibrate", parents=[common], help="Run Linear B, LB ROC, and Corazza calibration gates")
    sp_cal.set_defaults(func=_cmd_calibrate)

    sp_prop = sub.add_parser("audit-proposed", parents=[common], help="Audit proposed phonemic, logogram, and fraction values")
    sp_prop.add_argument("--class", dest="sign_class", choices=("all", "phonemic", "logogram", "fraction"), default="all")
    sp_prop.add_argument("--include-resolved", action="store_true", help="Also include resolved phonemic signs (AU, TA2)")
    sp_prop.add_argument("--include-speculative", action="store_true", help="Also audit speculative signs in SIGN_STATUS")
    sp_prop.set_defaults(func=_cmd_audit_proposed)

    sp_un = sub.add_parser("narrow-unread", parents=[common], help="Narrow remaining unread and unlisted corpus signs")
    sp_un.add_argument(
        "--kind",
        choices=("all", "syllabogram", "sign", "ligature", "vessel", "logogram", "compound", "unlisted"),
        default="all",
    )
    sp_un.add_argument("--min-freq", type=int, default=2, help="Minimum corpus frequency (default: 2)")
    sp_un.add_argument("--top", type=int, default=25, help="Maximum unread signs to evaluate (default: 25)")
    sp_un.add_argument("--no-sole-rank", action="store_true", help="Skip sole-blocker priority ranking")
    sp_un.set_defaults(func=_cmd_narrow_unread)

    sp_one = sub.add_parser("sign", parents=[common], help="Deep-dive 7-plane audit on one sign (e.g. '*314')")
    sp_one.add_argument("target", help="Sign code (e.g. '*314', 'PA3', '*321', '*301+*311')")
    sp_one.add_argument("--proposed", default=None, help="Override proposed CV value to compare (e.g. 'ḤA')")
    sp_one.add_argument("--candidates", default=None, help="Extra comma-separated CV cells to include")
    sp_one.set_defaults(func=_cmd_sign)
    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except NotInCheckout as exc:
        print(f"stopped: {exc}", file=sys.stderr)
        return 2
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
