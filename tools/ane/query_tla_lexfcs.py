#!/usr/bin/env python3
"""Bounded single-query client for the Thesaurus Linguae Aegyptiae (TLA) Text+ LexFCS SRU 2.0 endpoint.

Queries https://textplus.thesaurus-linguae-aegyptiae.de/sru/ (PID 21.11101/0000-0007-FE3A-B) for live
TLA v20 lemmata (Earlier Egyptian, Late Egyptian, Demotic, Coptic) with German and English translations,
POS/UPOS, gender, and canonical lemma URLs.

Safeguards:
- Requires a substantive filter (--lemma, --translation, or --pos).
- Issues at most one bounded SRU request (1..50 records, default 15); never bulk-paginates.
- Caches parsed JSON under $XDG_CACHE_HOME/kaphtor/tla-lexfcs/ (never inside the repository).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.parse
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
from query_portal_common import (
    cache_path,
    load_cache,
    now,
    request_bytes,
    save_cache,
)

ENDPOINT = "https://textplus.thesaurus-linguae-aegyptiae.de/sru/"
DEFAULT_DELAY = 1.5
MAX_LIMIT = 50


def _cache_dir() -> Path:
    xdg = os.environ.get("XDG_CACHE_HOME")
    if xdg:
        return Path(xdg) / "kaphtor" / "tla-lexfcs"
    return Path.home() / ".cache" / "kaphtor" / "tla-lexfcs"


def _escape_cql(value: str) -> str:
    return value.replace("\\", "\\\\").replace('"', '\\"')


def build_lex_query(*, lemma: str = "", translation: str = "", pos: str = "") -> str:
    clauses: list[str] = []
    if lemma.strip():
        clauses.append(f'lemma="{_escape_cql(lemma.strip())}"')
    if translation.strip():
        clauses.append(f'translation="{_escape_cql(translation.strip())}"')
    if pos.strip():
        clauses.append(f'pos="{_escape_cql(pos.strip().upper())}"')
    if not clauses:
        raise ValueError("Provide at least one filter: --lemma, --translation, or --pos")
    return " AND ".join(clauses)


def parse_lexfcs_xml(xml_bytes: bytes) -> dict[str, Any]:
    """Parse an SRU 2.0 LexFCS searchRetrieveResponse payload into structured lemma records."""
    root = ET.fromstring(xml_bytes)
    ns = {
        "sru": "http://docs.oasis-open.org/ns/search-ws/sruResponse",
        "diag": "http://docs.oasis-open.org/ns/search-ws/diagnostic",
        "fcs": "http://clarin.eu/fcs/resource",
        "lex": "http://clarin.eu/fcs/dataview/lex",
    }
    XML_LANG = "{http://www.w3.org/XML/1998/namespace}lang"

    diagnostics: list[dict[str, str | None]] = []
    for diag in root.findall(".//diag:diagnostic", ns):
        uri = diag.findtext("diag:uri", default=None, namespaces=ns)
        msg = diag.findtext("diag:message", default=None, namespaces=ns)
        det = diag.findtext("diag:details", default=None, namespaces=ns)
        diagnostics.append({"uri": uri, "message": msg, "details": det})

    total_el = root.find("sru:numberOfRecords", ns)
    total = int(total_el.text) if total_el is not None and (total_el.text or "").isdigit() else 0

    entries: list[dict[str, Any]] = []
    for frag in root.findall(".//fcs:ResourceFragment", ns):
        ref_url = frag.attrib.get("ref")
        lex_entry = frag.find(".//lex:Entry", ns)
        if lex_entry is None:
            continue
        lang = lex_entry.attrib.get(XML_LANG)
        entry_id = None
        lemmas: list[str] = []
        trans_en: list[str] = []
        trans_de: list[str] = []
        pos_vals: list[str] = []
        genders: list[str] = []
        refs: list[str] = [ref_url] if ref_url else []

        for field in lex_entry.findall("lex:Field", ns):
            ftype = field.attrib.get("type")
            for val in field.findall("lex:Value", ns):
                txt = (val.text or "").strip()
                if not txt:
                    continue
                vlang = val.attrib.get(XML_LANG, "")
                if ftype == "entryId":
                    entry_id = txt
                elif ftype == "lemma":
                    if txt not in lemmas:
                        lemmas.append(txt)
                elif ftype == "translation":
                    if vlang == "eng":
                        if txt not in trans_en:
                            trans_en.append(txt)
                    elif vlang == "deu" and txt not in trans_de:
                        trans_de.append(txt)
                elif ftype == "pos":
                    if txt not in pos_vals:
                        pos_vals.append(txt)
                elif ftype == "gender":
                    if txt not in genders:
                        genders.append(txt)
                elif ftype == "ref" and txt not in refs:
                    refs.append(txt)

        entries.append({
            "entry_id": entry_id,
            "lang": lang,
            "lemma": lemmas[0] if lemmas else None,
            "lemmas": lemmas,
            "en": trans_en,
            "de": trans_de,
            "pos": pos_vals,
            "gender": genders,
            "ref": refs[0] if refs else None,
        })

    return {
        "number_of_records": total,
        "returned": len(entries),
        "diagnostics": diagnostics,
        "entries": entries,
    }


def query_live(*, lemma: str = "", translation: str = "", pos: str = "", limit: int = 15, refresh: bool = False) -> dict[str, Any]:
    limit = max(1, min(MAX_LIMIT, int(limit)))
    lex_q = build_lex_query(lemma=lemma, translation=translation, pos=pos)
    params = {
        "version": "2.0",
        "operation": "searchRetrieve",
        "queryType": "lex",
        "query": lex_q,
        "maximumRecords": str(limit),
    }
    cdir = _cache_dir()
    cpath = cache_path(cdir, "lexfcs", params)
    cached = load_cache(cpath, refresh=refresh)
    if cached is not None:
        return cached

    url = f"{ENDPOINT}?{urllib.parse.urlencode(params)}"
    payload = request_bytes(
        "tla-lexfcs",
        url,
        rate_state=cdir / ".last-live-request",
        delay=DEFAULT_DELAY,
        accept="application/xml,text/xml;q=0.9",
    )
    parsed = parse_lexfcs_xml(payload)
    wrapper = {
        "source": "TLA Text+ LexFCS SRU 2.0",
        "pid": "21.11101/0000-0007-FE3A-B",
        "url": url,
        "query": lex_q,
        "fetched_at": now(),
        "cache_hit": False,
        "source_request_count": 1,
        "network_request_count": 1,
        **parsed,
    }
    save_cache(cpath, wrapper)
    return wrapper


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Bounded single-query lookup against the TLA Text+ LexFCS SRU API.")
    ap.add_argument("--lemma", default="", help="TLA lemma transliteration (wildcards * and ? supported, e.g. pr or ꞽmn*).")
    ap.add_argument("--translation", default="", help="Translation substring (English or German, e.g. house).")
    ap.add_argument("--pos", default="", help="UPOS filter (e.g. NOUN, VERB, ADJ, PROPN).")
    ap.add_argument("--limit", type=int, default=15, help="Maximum records (1..50, default 15).")
    ap.add_argument("--refresh", action="store_true", help="Bypass local cache.")
    ap.add_argument("--json", action="store_true", help="Emit full JSON.")
    args = ap.parse_args(argv)
    try:
        res = query_live(
            lemma=args.lemma,
            translation=args.translation,
            pos=args.pos,
            limit=args.limit,
            refresh=args.refresh,
        )
    except (ValueError, RuntimeError, ET.ParseError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        print(f"TLA LexFCS ({res['query']}): {res['number_of_records']} total, showing {res['returned']} (cache_hit={res.get('cache_hit')})")
        for diag in res.get("diagnostics") or []:
            print(f"  diagnostic: {diag.get('message')} ({diag.get('details') or diag.get('uri')})")
        for e in res["entries"]:
            en = "; ".join(e["en"]) or "—"
            de = "; ".join(e["de"]) or "—"
            pos = ",".join(e["pos"])
            print(f"  {e['entry_id']}  [{e['lang']}]  {e['lemma']}  ({pos})  en={en}  |  de={de}  {e['ref']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
