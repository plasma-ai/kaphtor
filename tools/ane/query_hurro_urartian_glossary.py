#!/usr/bin/env python3
"""Query the shipped Hurrian (xhu) and Urartian (xur) ORACC glossary layer.

Reads `data/share-alike/oracc-hurro-urartian/hurro_urartian_oracc_glossary.jsonl`
(1,029 rows across ORACC `dcclt`, `dcclt/signlists`, `ecut`, `aemw/amarna`, and
`aemw/ugarit`; CC BY-SA 3.0 / ORACC CC0 JSON).

    python3 tools/ane/query_hurro_urartian_glossary.py ewr
    python3 tools/ane/query_hurro_urartian_glossary.py --lang xhu --gloss king
    python3 tools/ane/query_hurro_urartian_glossary.py --lang xur ebani
    python3 tools/ane/query_hurro_urartian_glossary.py --stats
"""
from __future__ import annotations

import argparse
import json
import sys
import unicodedata
from pathlib import Path

_REPO = Path(__file__).resolve().parents[2]
if str(_REPO) not in sys.path:
    sys.path.insert(0, str(_REPO))

from tools.paths import SHARE_ALIKE, NotInCheckout, require

DATASET = "ORACC Hurro-Urartian glossary (data/share-alike/oracc-hurro-urartian/)"
DATA_DIR = SHARE_ALIKE / "oracc-hurro-urartian"
DATA = DATA_DIR / "hurro_urartian_oracc_glossary.jsonl"
MANIFEST = DATA_DIR / "MANIFEST.json"
REL_DATA = "data/share-alike/oracc-hurro-urartian/hurro_urartian_oracc_glossary.jsonl"


def fold(text: str) -> str:
    s = unicodedata.normalize("NFKD", text.lower())
    s = "".join(ch for ch in s if unicodedata.category(ch) not in ("Mn", "Lm"))
    return "".join(ch for ch in s if ch.isalnum())


def fold_gloss(text: str) -> str:
    """Fold diacritics while preserving word boundaries for English gloss substring matching."""
    s = unicodedata.normalize("NFKD", text.lower())
    return "".join(ch for ch in s if unicodedata.category(ch) not in ("Mn", "Lm"))


def load_rows(data_path: Path = DATA) -> list[dict]:
    require(data_path, DATASET)
    with data_path.open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def match_row(row: dict, query: str, gloss_only: bool) -> int | None:
    q_raw = query.strip().lower()
    if not q_raw:
        return None
    q_fold = fold(query)
    norms = row.get("norms") or []
    forms = row.get("forms") or []
    if not gloss_only:
        if (
            row["cf"].lower() == q_raw
            or any(fm.lower() == q_raw for fm in forms)
            or any(nm.lower() == q_raw for nm in norms)
        ):
            return 0
        if q_fold and (
            row["fold_cf"] == q_fold
            or any(fold(fm) == q_fold for fm in forms)
            or any(fold(nm) == q_fold for nm in norms)
        ):
            return 2
        if q_fold and (
            q_fold in row["fold_cf"]
            or any(q_fold in fold(fm) for fm in forms)
            or any(q_fold in fold(nm) for nm in norms)
        ):
            return 4
    gloss_raw = " ".join([row["gw"], *(s["mng"] for s in row["senses"])]).lower()
    if q_raw in gloss_raw or fold_gloss(q_raw) in fold_gloss(gloss_raw):
        return 5
    return None


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Query Hurrian (xhu) and Urartian (xur) ORACC glossaries.")
    ap.add_argument("query", nargs="?", help="Form, lemma, or gloss substring")
    ap.add_argument("--lang", default="all", help="Filter by lang_code prefix: xhu, xur, or all (default: all)")
    ap.add_argument("--project", default="", help="Filter by ORACC project substring (e.g. dcclt, ecut, ugarit, amarna)")
    ap.add_argument("--gloss", action="store_true", help="Search English glosses/senses only")
    ap.add_argument(
        "--all-projects",
        action="store_true",
        help="Include dcclt/signlists subproject rows that duplicate parent dcclt entries",
    )
    ap.add_argument("--limit", type=int, default=25, help="Max hits to display (default: 25)")
    ap.add_argument("--json", action="store_true", dest="as_json", help="Emit JSON with provenance")
    ap.add_argument("--stats", action="store_true", help="Print manifest counts and exit")
    args = ap.parse_args(argv)

    try:
        if args.stats:
            require(MANIFEST, DATASET)
            print(MANIFEST.read_text(encoding="utf-8"))
            return 0
        if not args.query or not args.query.strip():
            ap.error("provide a non-empty query or --stats")

        rows = load_rows()
    except NotInCheckout as exc:
        print(str(exc), file=sys.stderr)
        return 2

    dcclt_xhu_keys = {r["id"].split(":", 2)[2] for r in rows if r["project"] == "dcclt" and r["lang_code"] == "xhu"}
    hits: list[tuple[int, int, dict]] = []
    for row in rows:
        if args.lang != "all" and not row["lang_code"].startswith(args.lang):
            continue
        if args.project and args.project.lower() not in row["project"].lower():
            continue
        if (
            not args.all_projects
            and not args.project
            and row["project"] == "dcclt/signlists"
            and row["lang_code"] == "xhu"
            and row["id"].split(":", 2)[2] in dcclt_xhu_keys
        ):
            continue
        basis = match_row(row, args.query, args.gloss)
        if basis is not None:
            hits.append((basis, -row["icount"], row))

    hits.sort(key=lambda t: (t[0], t[1], t[2]["cf"]))
    shown = hits[: args.limit]

    if args.as_json:
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        out = {
            "query": args.query,
            "total_hits": len(hits),
            "showing": len(shown),
            "provenance": {
                "file": REL_DATA,
                "sha256": manifest["files"]["hurro_urartian_oracc_glossary.jsonl"]["sha256"],
                "license": manifest["license"],
            },
            "results": [{**r, "match_basis": b} for b, _, r in shown],
        }
        print(json.dumps(out, indent=2, ensure_ascii=False))
        return 0

    for basis, _, r in shown:
        forms = ", ".join(r["forms"][:5])
        senses = "; ".join(s["mng"] for s in r["senses"][:3]) or r["gw"]
        print(f"[{r['lang_code']} | {r['project']} | basis {basis} | n={r['icount']}] {r['cf']} ({r['pos']}) \"{senses}\"")
        if forms:
            print(f"    forms: {forms}")
    if len(hits) > len(shown):
        print(f"showing {len(shown)} of {len(hits)}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
