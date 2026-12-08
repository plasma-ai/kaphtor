#!/usr/bin/env python3
"""Query the Eteocypriot inscriptions in IG XV 1 and their Cypro-Minoan comparanda links.

Read-only CLI modeled on tools/linear_a/linear_b_query.py. Reads strictly from shipped CC BY 4.0
data/ane/ig-xv-1-cypriot/records.jsonl and data/ane/cypro-minoan/{lexicon,grammar_hypotheses}.json
(never touches data/linear-a/ or models/language-id-kernel/).

Attribution: di Mino
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path
from typing import Any

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    __package__ = "tools.linear_a"

from ..paths import ANE_DATA, NotInCheckout, require

IG_RECORDS_PATH = ANE_DATA / "ig-xv-1-cypriot" / "records.jsonl"
CM_LEXICON_PATH = ANE_DATA / "cypro-minoan" / "lexicon.json"
CM_GRAMMAR_PATH = ANE_DATA / "cypro-minoan" / "grammar_hypotheses.json"

# Standard factual bibliographic cross-reference: IG XV 1 number -> O. Masson ICS number (1983).
IG_TO_ICS: dict[int, str] = {
    1: "ICS 196d",
    2: "ICS 196e",
    3: "ICS 192",
    4: "ICS 193",
    5: "ICS 194",
    6: "ICS 195",
    7: "ICS 196",
    9: "ICS 196b",
    10: "ICS 191",
    11: "ICS 190",
    14: "ICS 196a",
    15: "ICS 196c",
    16: "ICS 196f",
    110: "ICS 187",
    246: "ICS 171",
}

_PUNCT_RE = re.compile(r"[\[\]\(\)⟨⟩\{\}⸢⸣\?\!\,\;\:\+\/\.]+")
_TOKEN_RE = re.compile(r"[a-z]+(?:-[a-z]+)*")
_BROKEN_EDGE_RE = re.compile(r"(?:\]-|-\[|-\.\.|\.\.-)")


def _fold(text: str | None) -> str:
    if not text:
        return ""
    norm = unicodedata.normalize("NFD", unicodedata.normalize("NFKC", str(text)))
    stripped = "".join(ch for ch in norm if unicodedata.category(ch) != "Mn")
    return stripped.lower().strip()


def _split_glued_linebreaks(text: str) -> str:
    """Restore word boundaries where IG XV 1 EpiDoc <lb/> tags were stripped without spaces.

    Preserves explicit word dividers '|' and joins hyphenated wraps ('a- pi-ma', 'ko-to-u', 'mu-no-ti').
    """
    t = unicodedata.normalize("NFD", text)
    t = re.sub(r"vacat\b[^←→|]*", " ", t)
    t = re.sub(r"vac\.[^←→|]*", " ", t)
    t = re.sub(r"-\s*[←→↔]+\s*", "-", t)
    t = re.sub(r"-\s+(?=[a-z])", "-", t)
    t = re.sub(r"[←→↔\u2003\u2002\u2009\xa0]+", " ", t)
    t = re.sub(r"([a-z]\u0323?)(\.\.)", r"\1 \2", t)
    t = re.sub(r"(\.\.)([a-z])", r"\1 \2", t)
    t = re.sub(r"([aeiou]\u0323?)(?=[a-z])", r"\1 ", t)
    return unicodedata.normalize("NFC", t)


def _clean_chunk(raw: str) -> str | None:
    if raw == "|" or ".." in raw or "vacat" in raw or _BROKEN_EDGE_RE.search(raw):
        return None
    piece = _PUNCT_RE.sub("", raw).strip("-")
    if not piece or piece.isdigit():
        return None
    if not _TOKEN_RE.fullmatch(piece):
        return None
    return piece


def parse_text_tokens(text: str) -> list[str]:
    """Parse intact syllabic Eteocypriot word tokens from an IG XV 1 edition text."""
    restored = _split_glued_linebreaks(text)
    cleaned = _fold(restored).replace("|", " | ")
    tokens: list[str] = []
    for raw in cleaned.split():
        tok = _clean_chunk(raw)
        if tok:
            tokens.append(tok)
    return tokens


def _project_ig_witness(raw_rec: dict[str, Any]) -> list[dict[str, Any]]:
    """Project an IG XV 1 JSONL row into normalized Eteocypriot part records (or pass through pre-projected rows)."""
    if "source_transcription" in raw_rec and "editions" not in raw_rec:
        return [raw_rec]

    editions = raw_rec.get("editions") or []
    ec_eds = [ed for ed in editions if "eteocypriot" in (ed.get("language_label") or "").lower()]
    if not ec_eds:
        return []

    non_ec_eds = [ed for ed in editions if ed not in ec_eds]
    wit_id = str(raw_rec.get("record_id") or "")
    ig_num_int = raw_rec.get("number")
    ics_num = IG_TO_ICS.get(ig_num_int) if isinstance(ig_num_int, int) else None

    # Map translations by part
    tr_by_part: dict[str | None, dict[str, list[dict[str, str]]]] = {}
    for tr in raw_rec.get("translations") or []:
        lang = str(tr.get("language") or "DE")
        for p in tr.get("parts") or []:
            pt = p.get("part")
            tr_by_part.setdefault(pt, {}).setdefault(lang, []).append({"text": str(p.get("text") or "")})

    # True digraphic bilingual: Greek alphabetic part beside an Eteocypriot syllabic part (IG XV 1, 1, 2, 7).
    has_greek_alpha = any("greek alphabetic" in (ed.get("script_label") or "").lower() for ed in non_ec_eds)

    sibling_ids = [f"ec:{wit_id}" + (f":{ed['part']}" if ed.get("part") else "") for ed in ec_eds]
    out: list[dict[str, Any]] = []
    for idx, ed in enumerate(ec_eds):
        part = ed.get("part")
        rec_id = sibling_ids[idx]
        basis = ed.get("language_label_basis") or "source_label"
        attr_status = "tentative" if basis == "tentative" else "labelled"

        other_parts = []
        for oed in non_ec_eds:
            opart = oed.get("part")
            other_parts.append(
                {
                    "part_id": opart,
                    "language": oed.get("language_label"),
                    "script": oed.get("script_label"),
                    "text": oed.get("text") or "",
                    "translations": tr_by_part.get(opart, {}),
                }
            )

        out.append(
            {
                "record_id": rec_id,
                "witness_id": wit_id,
                "ig_number": raw_rec.get("designation"),
                "number": ig_num_int,
                "ics_number": ics_num,
                "part": part,
                "site": raw_rec.get("place"),
                "provenance": raw_rec.get("provenance"),
                "date": raw_rec.get("date"),
                "object": raw_rec.get("support"),
                "title": raw_rec.get("title"),
                "attribution_status": attr_status,
                "script_relation": "bilingual" if has_greek_alpha else None,
                "sibling_ec_parts": [s for s in sibling_ids if s != rec_id],
                "text": ed.get("text") or "",
                "other_parts": other_parts,
                "source_url": raw_rec.get("source_url"),
                "license": raw_rec.get("license"),
            }
        )
    return out


def _load_ec_records() -> list[dict[str, Any]]:
    path = require(IG_RECORDS_PATH, "ig-xv-1-cypriot/records.jsonl")
    projected: list[dict[str, Any]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        projected.extend(_project_ig_witness(json.loads(line)))
    return projected


def _load_cm_links() -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    lex_links: list[dict[str, Any]] = []
    if CM_LEXICON_PATH.exists():
        lex = json.loads(CM_LEXICON_PATH.read_text(encoding="utf-8"))
        lex_links = [e for e in lex.get("entries", []) if e.get("eteocypriot_comparanda")]
    gram_links: list[dict[str, Any]] = []
    if CM_GRAMMAR_PATH.exists():
        gram = json.loads(CM_GRAMMAR_PATH.read_text(encoding="utf-8"))
        gram_links = [h for h in gram.get("hypotheses", []) if h.get("eteocypriot_parallels")]
    return lex_links, gram_links


def _is_true_bilingual(rec: dict[str, Any]) -> bool:
    return rec.get("script_relation") == "bilingual"


def extract_record_tokens(rec: dict[str, Any]) -> list[dict[str, Any]]:
    """Extract intact syllabic tokens from a projected Eteocypriot record."""
    if "source_transcription" in rec and not rec.get("text"):
        joined = " ".join(str(line.get("text") or "") for line in (rec.get("source_transcription") or []))
        return [{"token": tok, "text": joined} for tok in parse_text_tokens(joined)]
    raw_text = str(rec.get("text") or "")
    return [{"token": tok, "text": raw_text} for tok in parse_text_tokens(raw_text)]


def _print_json(obj: Any) -> None:
    print(json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True))


def _slice_limit(items: list[Any], limit: int | None) -> list[Any]:
    return items[:limit] if limit and limit > 0 else items


def _find_record(records: list[dict[str, Any]], query: str) -> tuple[dict[str, Any] | None, list[dict[str, Any]]]:
    q = _fold(query)
    if not q:
        return None, []

    exact_hits: list[dict[str, Any]] = []
    for r in records:
        ig = _fold(r.get("ig_number"))
        ics = _fold(r.get("ics_number"))
        ig_num = ig.split(",")[-1].strip() if "," in ig else ""
        ics_num = ics.replace("ics", "").strip() if ics else ""
        id_set = {x for x in (_fold(r.get("record_id")), _fold(r.get("witness_id")), ig, ics, ig_num, ics_num) if x}
        if q in id_set:
            exact_hits.append(r)

    if len(exact_hits) == 1:
        return exact_hits[0], []
    if len(exact_hits) > 1:
        return None, exact_hits

    hits = [
        r
        for r in records
        if any(q in _fold(r.get(k)) for k in ("record_id", "witness_id", "ig_number", "ics_number", "site"))
    ]
    if len(hits) == 1:
        return hits[0], []
    return None, hits


def cmd_status(args: argparse.Namespace) -> int:
    records = _load_ec_records()
    lex_links, gram_links = _load_cm_links()
    sites = Counter(r.get("site") or "unknown" for r in records)
    attr = Counter(r.get("attribution_status") or "unknown" for r in records)
    bilinguals = sum(1 for r in records if _is_true_bilingual(r))
    with_other_parts = sum(1 for r in records if r.get("other_parts"))
    all_toks = [t["token"] for r in records for t in extract_record_tokens(r)]
    payload = {
        "parts_total": len(records),
        "witnesses_total": len({r.get("witness_id") for r in records}),
        "bilingual_parts": bilinguals,
        "records_with_other_parts": with_other_parts,
        "sites": dict(sites.most_common()),
        "attribution_status": dict(attr),
        "parsed_token_occurrences": len(all_toks),
        "parsed_token_types": len(set(all_toks)),
        "cm_lexicon_comparanda_entries": len(lex_links),
        "cm_grammar_comparanda_hypotheses": len(gram_links),
    }
    if args.json:
        _print_json(payload)
        return 0

    print("Eteocypriot (IG XV 1) Corpus Status")
    print(
        f"  Records           : {payload['parts_total']} parts across {payload['witnesses_total']} witnesses "
        f"({bilinguals} bilingual, {with_other_parts} with parallel/other parts)"
    )
    print(f"  Sites             : {payload['sites']}")
    print(f"  Attribution       : {payload['attribution_status']}")
    print(f"  Parsed tokens     : {payload['parsed_token_occurrences']} occurrences / {payload['parsed_token_types']} distinct types")
    print(
        f"  CM comparanda     : {payload['cm_lexicon_comparanda_entries']} CM lexicon entries, "
        f"{payload['cm_grammar_comparanda_hypotheses']} CM grammar hypotheses"
    )
    return 0


def cmd_document(args: argparse.Namespace) -> int:
    records = _load_ec_records()
    rec, amb = _find_record(records, args.id)
    if rec is None:
        if amb:
            ids = [f"{r.get('record_id')} ({r.get('ig_number')} / {r.get('ics_number') or '—'})" for r in amb]
            if args.json:
                _print_json({"error": "ambiguous_id", "query": args.id, "matches": ids})
            else:
                print(f"Ambiguous ID {args.id!r}; matches: {', '.join(ids)}")
            return 2
        if args.json:
            _print_json({"error": "not_found", "query": args.id})
        else:
            print(f"No Eteocypriot record found for {args.id!r}.", file=sys.stderr)
        return 1

    toks = extract_record_tokens(rec)
    tok_set = {t["token"] for t in toks}
    lex_links, _ = _load_cm_links()
    matched_cm = []
    for e in lex_links:
        forms = [f for c in (e.get("eteocypriot_comparanda") or []) for f in (c.get("forms") or [])]
        if any(_fold(f) in tok_set for f in forms):
            matched_cm.append({"entry_id": e.get("entry_id"), "values": e.get("values"), "gloss": e.get("gloss"), "forms": forms})

    out = {"record": rec, "parsed_tokens": [t["token"] for t in toks], "cm_comparanda_matches": matched_cm}
    if args.json:
        _print_json(out)
        return 0

    print(f"=== {rec.get('record_id')} | {rec.get('ig_number') or '—'} | {rec.get('ics_number') or '—'} ===")
    print(
        f"  site={rec.get('site') or '—'} | date={rec.get('date') or '—'} | "
        f"object={rec.get('object') or '—'} | status={rec.get('attribution_status') or '—'}"
        + (f" | relation={rec.get('script_relation')}" if rec.get("script_relation") else "")
    )
    if rec.get("sibling_ec_parts"):
        print(f"  sibling_ec_parts: {', '.join(rec['sibling_ec_parts'])}")
    print(f"  Eteocypriot text: {rec.get('text') or '—'}")
    print(f"  Parsed intact tokens ({len(toks)}): {', '.join(t['token'] for t in toks) or '—'}")
    if rec.get("other_parts"):
        print("  Parallel / other parts:")
        for part in rec["other_parts"]:
            print(f"    [{part.get('part_id') or '—'}] {part.get('language')} ({part.get('script')}):")
            if part.get("text"):
                print(f"      {part['text']}")
            for lang, tlines in (part.get("translations") or {}).items():
                joined = " ".join(str(x.get("text") or "") for x in tlines)
                print(f"      [{lang}] {joined}")
    if matched_cm:
        print(f"  Linked CM lexicon comparanda ({len(matched_cm)}):")
        for m in matched_cm:
            print(f"    {m['values']} ({m['entry_id']}) <-> {m['forms']} | gloss={m['gloss'] or '—'}")
    return 0


def cmd_bilinguals(args: argparse.Namespace) -> int:
    records = [
        r
        for r in _load_ec_records()
        if (_is_true_bilingual(r) or (args.include_other_parts and r.get("other_parts")))
    ]
    if args.json:
        _print_json({"total": len(records), "include_other_parts": args.include_other_parts, "bilinguals": records})
        return 0

    label = "Eteocypriot Bilingual & Multi-Part Inscriptions" if args.include_other_parts else "Eteocypriot Bilingual Inscriptions"
    print(f"{label} ({len(records)}):")
    for r in records:
        rel = r.get("script_relation") or "other_part"
        print(
            f"  {r.get('record_id') or '—'!s:16s} | {r.get('ig_number') or '—'!s:12s} | "
            f"{r.get('ics_number') or '—'!s:10s} | {r.get('site') or '—'} | {r.get('date') or '—'} [{rel}]"
        )
        print(f"    EC: {r.get('text') or '—'}")
        for part in r.get("other_parts") or []:
            print(f"    {part.get('language')}: {part.get('text') or '—'}")
    return 0


def cmd_search(args: argparse.Namespace) -> int:
    records = _load_ec_records()
    q = _fold(args.query)
    q_nodash = q.replace("-", "")
    matched = []
    for r in records:
        if args.site and _fold(r.get("site")) != _fold(args.site):
            continue
        if args.attribution and _fold(r.get("attribution_status")) != _fold(args.attribution):
            continue
        if args.bilingual_only and not _is_true_bilingual(r):
            continue
        blob = _fold(json.dumps(r, ensure_ascii=False))
        if q in blob or (q_nodash and q_nodash in blob.replace("-", "")):
            matched.append(r)

    total = len(matched)
    shown = _slice_limit(matched, args.limit)
    if args.json:
        _print_json({"query": args.query, "total": total, "shown": len(shown), "records": shown})
        return 0

    print(f"Eteocypriot Search for {args.query!r}: showing {len(shown)} of {total}")
    for r in shown:
        preview = str(r.get("text") or "")
        if len(preview) > 95:
            preview = preview[:92] + "..."
        tag = " [BILINGUAL]" if _is_true_bilingual(r) else (" [+OTHER_PART]" if r.get("other_parts") else "")
        print(
            f"  {r.get('record_id') or '—'!s:16s} | {r.get('ig_number') or '—'!s:12s} | "
            f"{r.get('ics_number') or '—'!s:10s} | {r.get('site') or '—'}{tag}"
        )
        print(f"    {preview}")
    return 0


def cmd_token(args: argparse.Namespace) -> int:
    records = _load_ec_records()
    q = _fold(args.token)
    occs = []
    for r in records:
        if args.site and _fold(r.get("site")) != _fold(args.site):
            continue
        if args.attribution and _fold(r.get("attribution_status")) != _fold(args.attribution):
            continue
        for item in extract_record_tokens(r):
            tok = item["token"]
            hit = (tok == q) if args.exact else (q in tok or q.replace("-", "") in tok.replace("-", ""))
            if hit:
                occs.append(
                    {
                        "token": tok,
                        "record_id": r.get("record_id"),
                        "ig_number": r.get("ig_number"),
                        "ics_number": r.get("ics_number"),
                        "site": r.get("site"),
                        "attribution_status": r.get("attribution_status"),
                        "text": item["text"],
                    }
                )

    occs.sort(key=lambda o: (0 if o["token"] == q else 1, o["record_id"] or ""))

    lex_links, gram_links = _load_cm_links()
    cm_lex_hits = [
        {"entry_id": e.get("entry_id"), "values": e.get("values"), "tier": e.get("tier") or "—", "comparanda": e.get("eteocypriot_comparanda")}
        for e in lex_links
        if any(q in _fold(f) for c in (e.get("eteocypriot_comparanda") or []) for f in (c.get("forms") or []))
    ]
    cm_gram_hits = [
        {"id": h.get("id"), "tier": h.get("tier") or "—", "label": h.get("label")}
        for h in gram_links
        if q in _fold(json.dumps(h.get("eteocypriot_parallels"), ensure_ascii=False))
    ]

    payload = {
        "query": args.token,
        "occurrences_count": len(occs),
        "occurrences": occs,
        "cm_lexicon_links": cm_lex_hits,
        "cm_grammar_links": cm_gram_hits,
    }
    if args.json:
        _print_json(payload)
        return 0

    print(f"Eteocypriot Token Concordance for {args.token!r}: {len(occs)} occurrences")
    for o in occs:
        preview = o["text"][:85] + ("..." if len(o["text"]) > 85 else "")
        print(f"  {o['token']:22s} | {o.get('ig_number') or '—'!s:12s} ({o.get('ics_number') or '—'!s:8s}) | {preview}")
    if cm_lex_hits:
        print(f"  Linked CM Lexicon Entries ({len(cm_lex_hits)}):")
        for h in cm_lex_hits:
            print(f"    {h['values']} ({h['entry_id']}, {h['tier']})")
    if cm_gram_hits:
        print(f"  Linked CM Grammar Hypotheses ({len(cm_gram_hits)}):")
        for h in cm_gram_hits:
            print(f"    {h['id']} ({h['tier']}): {h['label']}")
    return 0


def _matches_suffix(token: str, suf: str) -> bool:
    if not suf:
        return True
    if suf[0] in "aeiou" and "-" in suf:
        return token.endswith(suf)
    return token == suf or token.endswith("-" + suf)


def cmd_tokens(args: argparse.Namespace) -> int:
    records = _load_ec_records()
    counts: Counter[str] = Counter()
    docs_by_tok: dict[str, set[str]] = {}

    suf = ""
    if args.suffix is not None:
        suf = _fold(args.suffix).lstrip("-")
        if not suf:
            if args.json:
                _print_json({"error": "invalid_suffix", "suffix": args.suffix})
            else:
                print(f"Invalid empty suffix {args.suffix!r}.", file=sys.stderr)
            return 2

    for r in records:
        if args.site and _fold(r.get("site")) != _fold(args.site):
            continue
        if args.attribution and _fold(r.get("attribution_status")) != _fold(args.attribution):
            continue
        for item in extract_record_tokens(r):
            tok = item["token"]
            if suf and not _matches_suffix(tok, suf):
                continue
            counts[tok] += 1
            docs_by_tok.setdefault(tok, set()).add(str(r.get("ig_number") or r.get("record_id")))

    rows = [
        {"token": tok, "count": cnt, "docs": sorted(docs_by_tok[tok])}
        for tok, cnt in counts.most_common()
        if cnt >= args.min_count
    ]
    total = len(rows)
    shown = _slice_limit(rows, args.top)
    if args.json:
        _print_json({"suffix": args.suffix, "site": args.site, "total": total, "shown": len(shown), "tokens": shown})
        return 0

    print(f"Eteocypriot Tokens: showing {len(shown)} of {total} (min_count={args.min_count}, suffix={args.suffix or 'any'})")
    for row in shown:
        print(f"  {row['token']:26s} | n={row['count']:2d} | {', '.join(row['docs'][:5])}")
    return 0


def cmd_cm_links(args: argparse.Namespace) -> int:
    lex_links, gram_links = _load_cm_links()
    q = _fold(args.query) if args.query else ""
    if q:
        lex_links = [e for e in lex_links if q in _fold(json.dumps(e, ensure_ascii=False))]
        gram_links = [h for h in gram_links if q in _fold(json.dumps(h, ensure_ascii=False))]

    shown_lex = _slice_limit(lex_links, args.limit)
    payload = {
        "query": args.query,
        "cm_lexicon_total": len(lex_links),
        "cm_lexicon": shown_lex,
        "cm_grammar_total": len(gram_links),
        "cm_grammar": [
            {
                "id": h.get("id"),
                "tier": h.get("tier"),
                "label": h.get("label"),
                "eteocypriot_parallels": h.get("eteocypriot_parallels"),
            }
            for h in gram_links
        ],
    }
    if args.json:
        _print_json(payload)
        return 0

    print(f"Cypro-Minoan <-> Eteocypriot Comparanda: {len(shown_lex)}/{len(lex_links)} lexicon, {len(gram_links)} grammar")
    for e in shown_lex:
        forms = [f for c in (e.get("eteocypriot_comparanda") or []) for f in (c.get("forms") or [])]
        print(f"  CM {e.get('values') or '—'!s:20s} ({e.get('tier') or '—'!s:11s}) <-> EC {', '.join(forms)}")
    if gram_links:
        print("  Grammar hypotheses w/ EC parallels:")
        for h in gram_links:
            print(f"    {h.get('id') or '—'!s:28s} ({h.get('tier') or '—'!s:11s}): {h.get('label') or '—'}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Query the IG XV 1 Eteocypriot inscriptions and their Cypro-Minoan comparanda links."
    )
    sub = p.add_subparsers(dest="command", required=True)

    s_st = sub.add_parser("status", help="Show Eteocypriot corpus counts and CM link totals")
    s_st.add_argument("--json", action="store_true")
    s_st.set_defaults(func=cmd_status)

    s_doc = sub.add_parser("document", help="Show one Eteocypriot inscription by record_id, IG number, or ICS number")
    s_doc.add_argument("id", help="e.g. 'ec:ig-xv-1:7:I', 'IG XV 1, 7', 'ICS 195', or '7'")
    s_doc.add_argument("--json", action="store_true")
    s_doc.set_defaults(func=cmd_document)

    s_bi = sub.add_parser("bilinguals", help="List digraphic Eteocypriot-Greek bilingual inscriptions")
    s_bi.add_argument(
        "--include-other-parts",
        action="store_true",
        help="Also include non-bilingual multi-part objects (e.g. IG XV 1, 150)",
    )
    s_bi.add_argument("--json", action="store_true")
    s_bi.set_defaults(func=cmd_bilinguals)

    s_se = sub.add_parser("search", help="Search Eteocypriot transcriptions, parallel Greek parts, and metadata")
    s_se.add_argument("query")
    s_se.add_argument("--site", help="Filter site (e.g. Amathus, Kurion, Marion)")
    s_se.add_argument("--attribution", help="Filter attribution_status (labelled, tentative)")
    s_se.add_argument("--bilingual-only", action="store_true", help="Only true bilinguals (script_relation=bilingual)")
    s_se.add_argument("--limit", type=int, default=25, help="Max results (0 = unlimited)")
    s_se.add_argument("--json", action="store_true")
    s_se.set_defaults(func=cmd_search)

    s_tk = sub.add_parser("token", help="Token concordance across intact Eteocypriot words + CM comparanda")
    s_tk.add_argument("token", help="Syllabic token or substring (e.g. 'a-na', 'o-ti', 'a-li-o-ti')")
    s_tk.add_argument("--exact", action="store_true", help="Exact whole-token match only")
    s_tk.add_argument("--site", help="Filter site")
    s_tk.add_argument("--attribution", help="Filter attribution_status (labelled, tentative)")
    s_tk.add_argument("--json", action="store_true")
    s_tk.set_defaults(func=cmd_token)

    s_tks = sub.add_parser("tokens", help="Frequency-ranked intact Eteocypriot token list with optional suffix filter")
    s_tks.add_argument("--site", help="Filter site")
    s_tks.add_argument("--attribution", help="Filter attribution_status (labelled, tentative)")
    s_tks.add_argument(
        "--suffix",
        help="Filter suffix: vowel-initial multi-syllable (o-ti) matches -CV- vowel-carry; consonant-initial (na, no-ti) matches syllable boundary",
    )
    s_tks.add_argument("--min-count", type=int, default=1)
    s_tks.add_argument("--top", type=int, default=30, help="Max tokens (0 = unlimited)")
    s_tks.add_argument("--json", action="store_true")
    s_tks.set_defaults(func=cmd_tokens)

    s_cm = sub.add_parser("cm-links", help="List Cypro-Minoan lexicon entries and grammar hypotheses linked to Eteocypriot")
    s_cm.add_argument("query", nargs="?", default=None)
    s_cm.add_argument("--limit", type=int, default=25, help="Max lexicon entries (0 = unlimited)")
    s_cm.add_argument("--json", action="store_true")
    s_cm.set_defaults(func=cmd_cm_links)

    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return int(args.func(args))
    except NotInCheckout as exc:
        print(f"stopped: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
