#!/usr/bin/env python3
"""Read-only lookup CLI for the 583-sign Anatolian (Luwian) Hieroglyphs signary.

Reads data/ane/anatolian-hieroglyphs/signary.json via tools.paths.ANE_DATA.
Never reads or mutates Linear A data or language-identification kernels.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.paths import ANE_DATA, NotInCheckout, require


def fold_ascii(text: str) -> str:
    nfd = unicodedata.normalize("NFD", text)
    return "".join(ch for ch in nfd if unicodedata.category(ch) != "Mn").casefold()


def signary_path(base: Path | None = None) -> Path:
    root = base if base is not None else ANE_DATA
    return require(root / "anatolian-hieroglyphs" / "signary.json", "anatolian-hieroglyphs")


def load_signary(base: Path | None = None) -> dict:
    path = signary_path(base)
    return json.loads(path.read_text(encoding="utf-8"))


def build_lookup_maps(signs: list[dict]) -> dict[str, dict]:
    by_laroche: dict[str, dict] = {}
    by_unicode: dict[str, dict] = {}
    by_glyph: dict[str, dict] = {}
    for rec in signs:
        by_laroche[rec["laroche_number"].upper()] = rec
        by_unicode[rec["unicode"].upper()] = rec
        by_glyph[rec["glyph"]] = rec
    return {
        "by_laroche": by_laroche,
        "by_unicode": by_unicode,
        "by_glyph": by_glyph,
    }


def resolve_sign(query: str, signs: list[dict]) -> dict | None:
    maps = build_lookup_maps(signs)
    q = query.strip()
    if not q:
        return None
    if len(q) == 1 and q in maps["by_glyph"]:
        return maps["by_glyph"][q]
    m_hex = re.match(r"^(?:U\+|0x)?(14[456][0-9A-Fa-f]{2})$", q, re.IGNORECASE)
    if m_hex:
        return maps["by_unicode"].get(f"U+{m_hex.group(1).upper()}")
    m_id = re.match(r"^[Aa]0*(\d+[A-Za-z]?)$", q)
    if m_id:
        return maps["by_laroche"].get(m_id.group(1).upper())
    m_lar = re.match(r"^(?:\*|L\.?\s*)?0*(\d+[A-Za-z]?)$", q, re.IGNORECASE)
    if m_lar:
        return maps["by_laroche"].get(m_lar.group(1).upper())
    return None


def match_syllable(query: str, signs: list[dict]) -> list[dict]:
    q = query.strip().casefold()
    exact = [
        r for r in signs
        if any(v.casefold() == q for v in (
            r["syllabic_values"] + r["logosyllabic_values"] + r["pieoffice_aliases"]["syllabic"]
        ))
    ]
    if exact:
        return exact
    qf = fold_ascii(q)
    return [
        r for r in signs
        if any(fold_ascii(v) == qf for v in (
            r["syllabic_values"] + r["logosyllabic_values"] + r["pieoffice_aliases"]["syllabic"]
        ))
    ]


def match_logogram(query: str, signs: list[dict]) -> list[dict]:
    q = query.strip().upper()
    exact = [
        r for r in signs
        if any(v.upper() == q for v in (r["logograms"] + r["pieoffice_aliases"]["logographic"]))
    ]
    if exact:
        return exact
    return [
        r for r in signs
        if any(q in v.upper() for v in (r["logograms"] + r["pieoffice_aliases"]["logographic"]))
    ]


def format_sign(rec: dict) -> str:
    parts = [f"{rec['id']} ({rec['laroche_ref']}) {rec['glyph']} [{rec['unicode']}]"]
    parts.append(f"  Name:       {rec['unicode_name']}")
    parts.append(f"  Category:   {rec['category_code']}. {rec['category']}")
    parts.append(f"  Functions:  {', '.join(rec['functions'])}")
    if rec["syllabic_values"]:
        parts.append(f"  Syllabic:   {', '.join(rec['syllabic_values'])}")
    if rec["logosyllabic_values"]:
        parts.append(f"  Logosyll:   {', '.join(rec['logosyllabic_values'])}")
    if rec["logograms"]:
        parts.append(f"  Logograms:  {', '.join(rec['logograms'])}")
    if rec["numeral_values"]:
        parts.append(f"  Numerals:   {', '.join(rec['numeral_values'])}")
    po_flat = [f"{k}={','.join(v)}" for k, v in rec["pieoffice_aliases"].items() if v]
    if po_flat:
        parts.append(f"  pieoffice:  {'; '.join(po_flat)}")
    if rec["luwiantype_macros"]:
        parts.append(f"  LuwianType: {', '.join(rec['luwiantype_macros'])}")
    if rec["ucd_notes"]:
        parts.append(f"  UCD notes:  {'; '.join(rec['ucd_notes'])}")
    if rec["ucd_cross_refs"]:
        parts.append(f"  Cross-refs: {'; '.join(rec['ucd_cross_refs'])}")
    parts.append(f"  CHLI III:   {'verified' if rec['chli3_verified'] else 'unverified'} | Sources: {', '.join(rec['sources'])}")
    return "\n".join(parts)


def format_row(rec: dict) -> str:
    vals = []
    if rec["syllabic_values"]:
        vals.append("syl:" + ",".join(rec["syllabic_values"]))
    if rec["logosyllabic_values"]:
        vals.append("logosyl:" + ",".join(rec["logosyllabic_values"]))
    if rec["logograms"]:
        vals.append("logo:" + ",".join(rec["logograms"]))
    if rec["numeral_values"]:
        vals.append("num:" + ",".join(rec["numeral_values"]))
    desc = " | ".join(vals) if vals else "(unannotated)"
    return f"{rec['id']:5s} {rec['laroche_ref']:5s} {rec['glyph']}  {rec['unicode']}  [{rec['category_code']}]  {desc}"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sign", nargs="?", help="Sign ID (A001), Laroche number (*1, 19, 10A), Unicode (U+14400), or glyph (𔐀)")
    parser.add_argument("--syllable", help="Find signs with this syllabic or logosyllabic value")
    parser.add_argument("--logogram", help="Find signs matching a Latin logogram")
    parser.add_argument("--category", help="List signs in Laroche thematic category code (A–K, M)")
    parser.add_argument("--search", help="Case-insensitive substring search across sign metadata")
    parser.add_argument("--stats", action="store_true", help="Show signary summary statistics")
    parser.add_argument("--limit", type=int, default=50, help="Maximum rows to print (default 50)")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    args = parser.parse_args(argv)

    try:
        payload = load_signary()
    except NotInCheckout as exc:
        print(str(exc), file=sys.stderr)
        return 2

    signs = payload["signs"]

    if args.stats:
        out = {
            "script": payload["script"],
            "unicode_block": payload["unicode_block"],
            "unicode_version": payload["unicode_version"],
            "license": payload["license"],
            "upstream_licenses": payload["upstream_licenses"],
            "epistemic_boundary": payload["epistemic_boundary"],
            "summary": payload["summary"],
        }
        if args.json:
            print(json.dumps(out, ensure_ascii=False, indent=2))
        else:
            s = payload["summary"]
            print(f"Anatolian Hieroglyphs ({payload['unicode_version']}, {s['unicode_range']}): {s['total_signs']} signs")
            print(f"  Syllabic: {s['with_syllabic_value']} | Logosyllabic: {s['with_logosyllabic_value']} | Logogram: {s['with_logogram']} | Numeral: {s['with_numeral']} | Unannotated: {s['unannotated']}")
            print(f"  pieoffice-js: {s['with_pieoffice_alias']}/{s['total_signs']} | LuwianType: {s['with_luwiantype_macro']}/{s['total_signs']} | CHLI III verified: {s['chli3_verified']}/{s['total_signs']}")
        return 0

    if args.sign:
        rec = resolve_sign(args.sign, signs)
        if rec is None:
            print(f"Sign not found: {args.sign}", file=sys.stderr)
            return 1
        print(json.dumps(rec, ensure_ascii=False, indent=2) if args.json else format_sign(rec))
        return 0

    if args.syllable:
        matches = match_syllable(args.syllable, signs)
    elif args.logogram:
        matches = match_logogram(args.logogram, signs)
    elif args.category:
        code = args.category.strip().upper()
        matches = [r for r in signs if r["category_code"] == code]
    elif args.search:
        q = args.search.strip().casefold()
        matches = [r for r in signs if q in json.dumps(r, ensure_ascii=False).casefold()]
    else:
        parser.print_help()
        return 0

    shown = matches[: args.limit] if args.limit > 0 else matches
    if args.json:
        print(json.dumps({"count": len(matches), "shown": len(shown), "signs": shown}, ensure_ascii=False, indent=2))
    else:
        print(f"Matched {len(matches)} sign(s)" + (f" (showing {len(shown)})" if len(shown) < len(matches) else "") + ":")
        for rec in shown:
            print(" ", format_row(rec))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
