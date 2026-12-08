#!/usr/bin/env python3
"""Query the shipped Cypro-Minoan analytical layers (lexicon, onomasticon, translations, grammar, grid, sign values).

Read-only CLI modeled on tools/linear_a/linear_b_query.py. Reads strictly from data/ane/cypro-minoan/
(never touches data/linear-a/ or models/language-id-kernel/). Unread-word lists (unread_words.json) are
T5-withheld from public checkouts; `unread` stops with exit 2 unless provided via KAPHTOR_DATA.

Attribution: di Mino
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path
from typing import Any

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    __package__ = "tools.linear_a"

from ..paths import ANE_DATA, NotInCheckout, require

CM_DIR = ANE_DATA / "cypro-minoan"
CATALOGUE_PATH = CM_DIR / "catalogue.json"
TRANSLATIONS_PATH = CM_DIR / "translations.json"
SIGN_VALUES_PATH = CM_DIR / "sign_values.json"
LEXICON_PATH = CM_DIR / "lexicon.json"
ONOMASTICON_PATH = CM_DIR / "onomasticon.json"
GRAMMAR_PATH = CM_DIR / "grammar_hypotheses.json"
GRID_PATH = CM_DIR / "grid.json"
UNREAD_PATH = CM_DIR / "unread_words.json"

UNREAD_GROUP_LABEL = "[group not reproduced]"


def _load(path: Path, dataset: str) -> dict[str, Any]:
    return json.loads(require(path, dataset).read_text(encoding="utf-8"))


def _load_optional(path: Path) -> dict[str, Any] | None:
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def _load_sign_values() -> dict[str, dict[str, Any]]:
    """Load ruled sign values from shipped translations.json['sign_values'], with sign_values.json fallback."""
    if TRANSLATIONS_PATH.exists():
        trans = json.loads(TRANSLATIONS_PATH.read_text(encoding="utf-8"))
        if isinstance(trans.get("sign_values"), dict):
            return trans["sign_values"]
    if SIGN_VALUES_PATH.exists():
        sv = json.loads(SIGN_VALUES_PATH.read_text(encoding="utf-8"))
        if isinstance(sv.get("values"), dict):
            return sv["values"]
    raise NotInCheckout(f"cypro-minoan/translations.json (sign_values) is not in this checkout (looked for {CM_DIR})")


def _fold(text: str | None) -> str:
    if not text:
        return ""
    norm = unicodedata.normalize("NFD", unicodedata.normalize("NFKC", str(text)))
    stripped = "".join(ch for ch in norm if unicodedata.category(ch) != "Mn")
    return stripped.lower().strip()


def _strip_digits(text: str) -> str:
    return text.translate(str.maketrans("", "", "0123456789"))


def _norm_sign_code(raw: str) -> str:
    s = re.sub(r"^cm\s*", "", _fold(raw))
    return re.sub(r"^(\d+)", lambda m: m.group(1).zfill(3), s)


def _format_word_values(w: dict[str, Any]) -> str:
    vals = w.get("values")
    if isinstance(vals, list):
        if not vals:
            return "—"
        cm_parts = str(w.get("cypro_minoan") or "").split("-")
        out = []
        for idx, v in enumerate(vals):
            if v is not None:
                out.append(str(v))
            elif idx < len(cm_parts) and cm_parts[idx]:
                out.append(f"[{cm_parts[idx]}]")
            else:
                out.append("[?]")
        return "-".join(out)
    return str(vals or "—")


def _matches_query(query: str | None, *fields: Any) -> bool:
    if not query:
        return True
    q = _fold(query)
    if not q:
        return True
    q_nodash = q.replace("-", "")
    for field in fields:
        if field is None:
            continue
        blob = json.dumps(field, ensure_ascii=False) if isinstance(field, (dict, list)) else str(field)
        fb = _fold(blob)
        if q in fb or (q_nodash and q_nodash in fb.replace("-", "")):
            return True
    return False


def _slice_limit(items: list[Any], limit: int | None) -> list[Any]:
    return items[:limit] if limit and limit > 0 else items


def _print_json(obj: Any) -> None:
    print(json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True))


def _catalogue_meta(cat_rec: dict[str, Any] | None) -> dict[str, Any]:
    if not isinstance(cat_rec, dict):
        return {}
    return {
        "site": cat_rec.get("site") or cat_rec.get("site_code"),
        "subcorpus": cat_rec.get("subcorpus") or cat_rec.get("traditional_subcorpus"),
        "script": cat_rec.get("script"),
        "period": cat_rec.get("period_code") or cat_rec.get("period"),
        "type": cat_rec.get("type_code") or cat_rec.get("type"),
    }


def _extract_site_from_siglum(siglum: str) -> str:
    return siglum.split()[0].strip() if siglum else ""


def cmd_status(args: argparse.Namespace) -> int:
    cat = _load_optional(CATALOGUE_PATH)
    trans = _load_optional(TRANSLATIONS_PATH) or {}
    lex = _load_optional(LEXICON_PATH) or {}
    onom = _load_optional(ONOMASTICON_PATH) or {}
    gram = _load_optional(GRAMMAR_PATH) or {}
    grid = _load_optional(GRID_PATH)
    unread = _load_optional(UNREAD_PATH)

    try:
        sv_map = _load_sign_values()
    except NotInCheckout:
        sv_map = {}

    t_map = trans.get("translations", {})
    status_counts: dict[str, int] = {}
    for rec in t_map.values():
        st = str(rec.get("status") or "unknown")
        status_counts[st] = status_counts.get(st, 0) + 1

    tier_counts: dict[str, int] = {}
    for info in sv_map.values():
        t = str(info.get("tier") or "unknown")
        tier_counts[t] = tier_counts.get(t, 0) + 1

    lex_stats = lex.get("stats", {"total_entries": len(lex.get("entries", []))})
    onom_stats = onom.get("stats", {"total_names": len(onom.get("entries", []))})
    unread_stats = (
        unread.get("stats", {"listed": len(unread.get("entries", []))}) if isinstance(unread, dict) else None
    )
    gram_hyps = gram.get("hypotheses", [])
    unvalued_count = grid.get("unvalued_sign_count") if isinstance(grid, dict) else None

    payload = {
        "catalogue_texts": len(cat) if isinstance(cat, dict) else None,
        "ruled_sign_values": len(sv_map),
        "ruled_sign_tiers": tier_counts,
        "unvalued_signs": unvalued_count,
        "translations_total": len(t_map),
        "translations_by_status": status_counts,
        "lexicon": lex_stats,
        "onomasticon": onom_stats,
        "unread": unread_stats,
        "grammar_hypotheses": len(gram_hyps),
        "grid_empty_cells": len(grid.get("global_empty_cells", [])) if isinstance(grid, dict) else None,
        "grid_allograph_pairs": len(grid.get("allograph_pairs", [])) if isinstance(grid, dict) else None,
    }
    if args.json:
        _print_json(payload)
        return 0

    print("Cypro-Minoan Shipped Layers Status")
    if payload["catalogue_texts"] is not None:
        print(f"  Catalogue texts   : {payload['catalogue_texts']} texts")
    unval_part = f" | {unvalued_count} unvalued (grid.json)" if unvalued_count is not None else ""
    print(f"  Sign grid         : {payload['ruled_sign_values']} ruled ({tier_counts}){unval_part}")
    print(f"  Translations      : {payload['translations_total']} texts ({status_counts})")
    print(
        f"  Lexicon           : {lex_stats.get('total_entries')} entries "
        f"({lex_stats.get('by_kind')}) | EC comparanda: {lex_stats.get('with_eteocypriot_comparanda')}"
    )
    print(
        f"  Onomasticon       : {onom_stats.get('total_names')} names "
        f"({onom_stats.get('by_name_type')}) | cross-site: {onom_stats.get('cross_site')}"
    )
    if unread_stats is not None:
        print(f"  Unread words      : {unread_stats.get('listed')} groups ({unread_stats.get('by_status')})")
    else:
        print("  Unread words      : not shipped (T5 withheld)")
    print(f"  Grammar hypotheses: {payload['grammar_hypotheses']}")
    if payload["grid_empty_cells"] is not None:
        print(
            f"  Syllabary grid    : {payload['grid_empty_cells']} global empty cells, "
            f"{payload['grid_allograph_pairs']} regional allograph pairs"
        )
    return 0


def cmd_lexicon(args: argparse.Namespace) -> int:
    lex = _load(LEXICON_PATH, "cypro-minoan/lexicon.json")
    matched = []
    for e in lex.get("entries", []):
        if args.kind and _fold(e.get("entry_kind")) != _fold(args.kind):
            continue
        if args.tier and _fold(e.get("tier")) != _fold(args.tier):
            continue
        if args.affiliation and _fold(e.get("language_affiliation")) != _fold(args.affiliation):
            continue
        if args.subcorpus:
            subs = [_fold(s) for s in (e.get("subcorpora") or [])]
            if _fold(args.subcorpus) not in subs:
                continue
        if args.site:
            att_sites = {
                _fold(_extract_site_from_siglum(a.get("siglum", "")))
                for a in (e.get("attestations") or [])
                if isinstance(a, dict) and a.get("siglum")
            }
            if _fold(args.site) not in att_sites:
                continue
        if args.eteocypriot and not e.get("eteocypriot_comparanda"):
            continue
        if not _matches_query(
            args.query,
            e.get("entry_id"),
            e.get("cypro_minoan"),
            e.get("values"),
            e.get("reading"),
            e.get("gloss"),
            e.get("note"),
            e.get("attestations"),
            e.get("eteocypriot_comparanda"),
            e.get("rivals"),
        ):
            continue
        matched.append(e)

    total = len(matched)
    shown = _slice_limit(matched, args.limit)
    if args.json:
        _print_json({"query": args.query, "total": total, "shown": len(shown), "entries": shown})
        return 0

    if not shown:
        print(f"No Cypro-Minoan lexicon entries matched query={args.query!r}.")
        return 0

    print(f"Cypro-Minoan Lexicon: showing {len(shown)} of {total}")
    for e in shown:
        subs = ",".join(e.get("subcorpora") or [])
        atts = [a.get("siglum") for a in (e.get("attestations") or []) if isinstance(a, dict) and a.get("siglum")]
        uniq_atts = list(dict.fromkeys(atts))
        att_s = ", ".join(uniq_atts[:4]) + ("..." if len(uniq_atts) > 4 else "")
        ec_n = len(e.get("eteocypriot_comparanda") or [])
        ec_tag = f" [EC:{ec_n}]" if ec_n else ""
        gloss = e.get("gloss") or "—"
        print(
            f"  {e.get('values') or e.get('reading') or e.get('cypro_minoan') or '—'!s:22s} | "
            f"{e.get('cypro_minoan') or '—'!s:22s} | {e.get('entry_kind') or '—'!s:14s} | "
            f"{e.get('tier') or '—'!s:11s} | {e.get('language_affiliation') or '—'!s:17s} | {gloss}{ec_tag}"
        )
        if args.detail or len(shown) <= 5:
            print(f"    id={e.get('entry_id') or '—'} | sub={subs or '—'} | atts={att_s or '—'}")
            if e.get("note"):
                print(f"    note: {e['note']}")
            if e.get("eteocypriot_comparanda"):
                for c in e["eteocypriot_comparanda"]:
                    print(f"    EC: {c.get('forms')} — {c.get('note')}")
    return 0


def cmd_onomasticon(args: argparse.Namespace) -> int:
    onom = _load(ONOMASTICON_PATH, "cypro-minoan/onomasticon.json")
    lex = _load_optional(LEXICON_PATH) or {}
    lex_by_id = {e.get("entry_id"): e for e in lex.get("entries", [])}

    matched = []
    for e in onom.get("entries", []):
        if args.type and _fold(e.get("name_type")) != _fold(args.type):
            continue
        if args.affiliation and _fold(e.get("language_affiliation")) != _fold(args.affiliation):
            continue
        if args.site:
            sites = [_fold(s) for s in (e.get("attestation_sites") or [])]
            if _fold(args.site) not in sites:
                continue
        if args.cross_site and not e.get("cross_site"):
            continue
        linked = lex_by_id.get(e.get("lexicon_ref"), {})
        if not _matches_query(
            args.query,
            e.get("onom_id"),
            e.get("normalized_name"),
            e.get("syntax_context"),
            e.get("attestation_sites"),
            e.get("external_parallels"),
            e.get("caveats"),
            linked.get("values"),
            linked.get("cypro_minoan"),
        ):
            continue
        row = dict(e)
        if linked:
            row["cypro_minoan"] = linked.get("cypro_minoan")
            row["values"] = linked.get("values")
            row["tier"] = linked.get("tier")
        matched.append(row)

    total = len(matched)
    shown = _slice_limit(matched, args.limit)
    if args.json:
        _print_json({"query": args.query, "total": total, "shown": len(shown), "entries": shown})
        return 0

    if not shown:
        print(f"No Cypro-Minoan onomasticon entries matched query={args.query!r}.")
        return 0

    print(f"Cypro-Minoan Onomasticon: showing {len(shown)} of {total}")
    for e in shown:
        sites = ",".join(e.get("attestation_sites") or [])
        print(
            f"  {e.get('normalized_name') or '—'!s:20s} | {e.get('values') or '—'!s:22s} | "
            f"{e.get('name_type') or '—'!s:14s} | {e.get('language_affiliation') or '—'!s:17s} | sites={sites or '—'}"
        )
        if args.detail or len(shown) <= 5:
            print(f"    ctx: {e.get('syntax_context') or '—'} | ref={e.get('lexicon_ref') or '—'}")
            if e.get("caveats"):
                print(f"    caveats: {e['caveats']}")
    return 0


def cmd_translation(args: argparse.Namespace) -> int:
    trans = _load(TRANSLATIONS_PATH, "cypro-minoan/translations.json")
    cat = _load_optional(CATALOGUE_PATH) or {}
    t_map: dict[str, dict[str, Any]] = trans.get("translations", {})

    if args.siglum:
        q = _fold(args.siglum)
        if not q:
            if args.json:
                _print_json({"error": "not_found", "query": args.siglum})
            else:
                print("Empty siglum query.", file=sys.stderr)
            return 1
        exact_key = None
        candidates = []
        for sig, rec in t_map.items():
            if _fold(sig) == q or _fold(rec.get("record_id")) == q:
                exact_key = sig
                break
            if q in _fold(sig) or q in _fold(rec.get("record_id")):
                candidates.append(sig)
        if not exact_key:
            if len(candidates) == 1:
                exact_key = candidates[0]
            elif len(candidates) > 1:
                if args.json:
                    _print_json({"error": "ambiguous_siglum", "query": args.siglum, "matches": candidates})
                else:
                    print(f"Ambiguous siglum {args.siglum!r}; matches: {', '.join(candidates[:15])}")
                return 2
            else:
                if args.json:
                    _print_json({"error": "not_found", "query": args.siglum})
                else:
                    print(f"No Cypro-Minoan translation found for {args.siglum!r}.", file=sys.stderr)
                return 1

        rec = t_map[exact_key]
        meta = _catalogue_meta(cat.get(exact_key))
        out = {"siglum": exact_key, **({"catalogue_meta": meta} if meta else {}), **rec}
        if args.json:
            _print_json(out)
            return 0

        print(f"=== {exact_key} ({rec.get('record_id') or '—'}) ===")
        meta_parts = [f"{k}={v}" for k, v in meta.items() if v]
        if meta_parts:
            print(f"  {' | '.join(meta_parts)}")
        print(
            f"  status={rec.get('status') or '—'} | confidence={rec.get('confidence') or '—'} | "
            f"source={rec.get('source') or '—'}"
        )
        if rec.get("translation"):
            print(f"  translation: {rec['translation']}")
        print(f"  words ({len(rec.get('words') or [])}):")
        for w in rec.get("words") or []:
            line = f"L{w['line']}" if w.get("line") is not None else "—"
            cm_s = str(w.get("cypro_minoan") or UNREAD_GROUP_LABEL)
            vals = _format_word_values(w)
            gloss = w.get("gloss") or "—"
            print(
                f"    [{line:4s}] {cm_s:26s} | {vals:24s} | "
                f"{w.get('reading') or '—'!s:22s} | {w.get('confidence') or '—'!s:11s} | {gloss}"
            )
        if rec.get("notes"):
            print(f"  notes: {rec['notes']}")
        return 0

    matched = []
    for sig, rec in sorted(t_map.items()):
        meta = _catalogue_meta(cat.get(sig))
        site_val = meta.get("site") or _extract_site_from_siglum(sig)
        if args.site and _fold(site_val) != _fold(args.site) and _fold(_extract_site_from_siglum(sig)) != _fold(args.site):
            continue
        if args.subcorpus and _fold(meta.get("subcorpus")) != _fold(args.subcorpus):
            continue
        if args.script and _fold(meta.get("script")) != _fold(args.script):
            continue
        if args.status and _fold(rec.get("status")) != _fold(args.status):
            continue
        if args.confidence and _fold(rec.get("confidence")) != _fold(args.confidence):
            continue
        if not _matches_query(
            args.search, sig, rec.get("record_id"), rec.get("translation"), rec.get("notes"), rec.get("words")
        ):
            continue
        matched.append({"siglum": sig, **({"catalogue_meta": meta} if meta else {}), **rec})

    total = len(matched)
    shown = _slice_limit(matched, args.limit)
    if args.json:
        _print_json({"search": args.search, "total": total, "shown": len(shown), "translations": shown})
        return 0

    print(f"Cypro-Minoan Translations: showing {len(shown)} of {total}")
    for rec in shown:
        tr = (rec.get("translation") or "—").replace("\n", " ")
        if len(tr) > 90:
            tr = tr[:87] + "..."
        sub = (rec.get("catalogue_meta") or {}).get("subcorpus") or "—"
        print(
            f"  {rec['siglum']:20s} | {sub!s:4s} | {rec.get('record_id') or '—'!s:9s} | "
            f"{rec.get('status') or '—'!s:12s} | {rec.get('confidence') or '—'!s:11s} | "
            f"w={len(rec.get('words') or []):2d} | {tr}"
        )
    return 0


def cmd_token(args: argparse.Namespace) -> int:
    trans = _load(TRANSLATIONS_PATH, "cypro-minoan/translations.json")
    cat = _load_optional(CATALOGUE_PATH) or {}
    lex = _load_optional(LEXICON_PATH) or {}
    onom = _load_optional(ONOMASTICON_PATH) or {}
    gram = _load_optional(GRAMMAR_PATH) or {}

    q = _fold(args.token)
    q_nodash = q.replace("-", "")
    occs = []
    for sig, rec in sorted(trans.get("translations", {}).items()):
        meta = _catalogue_meta(cat.get(sig))
        site_val = meta.get("site") or _extract_site_from_siglum(sig)
        if args.site and _fold(site_val) != _fold(args.site) and _fold(_extract_site_from_siglum(sig)) != _fold(args.site):
            continue
        if args.subcorpus and _fold(meta.get("subcorpus")) != _fold(args.subcorpus):
            continue
        words = rec.get("words") or []
        for idx, w in enumerate(words):
            vals_s = _format_word_values(w)
            cm_s = str(w.get("cypro_minoan") or "")
            rd_s = str(w.get("reading") or "")
            cands = [_fold(vals_s), _fold(cm_s), _fold(rd_s)]
            if args.exact:
                hit = any(c == q for c in cands if c)
            else:
                hit = any((q in c or (q_nodash and q_nodash in c.replace("-", ""))) for c in cands if c)
            if not hit:
                continue
            prev_w = _format_word_values(words[idx - 1]) if idx > 0 else None
            next_w = _format_word_values(words[idx + 1]) if idx + 1 < len(words) else None
            occs.append(
                {
                    "siglum": sig,
                    "subcorpus": meta.get("subcorpus"),
                    "line": w.get("line"),
                    "cypro_minoan": w.get("cypro_minoan"),
                    "values": vals_s,
                    "reading": w.get("reading"),
                    "confidence": w.get("confidence"),
                    "gloss": w.get("gloss"),
                    "prev_word": prev_w,
                    "next_word": next_w,
                    "exact": any(c == q for c in cands if c),
                }
            )

    occs.sort(key=lambda o: (0 if o["exact"] else 1, o["siglum"], str(o["line"] or "")))
    shown_occs = _slice_limit(occs, args.limit)

    lex_hits = [
        {
            "entry_id": e.get("entry_id"),
            "values": e.get("values"),
            "cypro_minoan": e.get("cypro_minoan"),
            "tier": e.get("tier"),
            "gloss": e.get("gloss"),
        }
        for e in lex.get("entries", [])
        if _matches_query(args.token, e.get("values"), e.get("cypro_minoan"), e.get("reading"))
    ]
    lex_by_id = {e.get("entry_id"): e for e in lex.get("entries", [])}
    onom_hits = [
        {"onom_id": e.get("onom_id"), "normalized_name": e.get("normalized_name"), "name_type": e.get("name_type")}
        for e in onom.get("entries", [])
        if _matches_query(
            args.token,
            e.get("normalized_name"),
            lex_by_id.get(e.get("lexicon_ref"), {}).get("values"),
            lex_by_id.get(e.get("lexicon_ref"), {}).get("cypro_minoan"),
        )
    ]
    gram_hits = [
        {"id": h.get("id"), "tier": h.get("tier"), "label": h.get("label")}
        for h in gram.get("hypotheses", [])
        if _matches_query(args.token, h.get("label"), h.get("statement"), h.get("formal_pattern"))
    ]

    payload = {
        "query": args.token,
        "exact": args.exact,
        "occurrences_total": len(occs),
        "shown": len(shown_occs),
        "occurrences": shown_occs,
        "lexicon_hits": lex_hits[:10],
        "onomasticon_hits": onom_hits[:10],
        "grammar_hits": gram_hits[:10],
    }
    if args.json:
        _print_json(payload)
        return 0

    print(f"Cypro-Minoan Token Concordance for {args.token!r}: showing {len(shown_occs)} of {len(occs)} occurrences")
    for o in shown_occs:
        line = f"L{o['line']}" if o.get("line") is not None else "—"
        ctx = f"  [{o['prev_word'] or '∅'} > {o['values']} < {o['next_word'] or '∅'}]" if args.contexts else ""
        print(
            f"  {o['values']:22s} | {o['siglum']:18s} {line:5s} | "
            f"{o.get('reading') or '—'!s:18s} | {o.get('gloss') or '—'}{ctx}"
        )
    if lex_hits:
        print(f"  Lexicon hits ({len(lex_hits)}): {', '.join(str(h['values'] or h['cypro_minoan']) for h in lex_hits[:8])}")
    if onom_hits:
        print(f"  Onomasticon hits ({len(onom_hits)}): {', '.join(str(h['normalized_name']) for h in onom_hits[:8])}")
    if gram_hits:
        print(f"  Grammar hits ({len(gram_hits)}): {', '.join(str(h['id']) for h in gram_hits[:5])}")
    return 0


def cmd_unread(args: argparse.Namespace) -> int:
    unread = _load(UNREAD_PATH, "cypro-minoan/unread_words.json")
    if args.blockers:
        b = unread.get("sole_blockers_by_sign", [])
        shown = _slice_limit(b, args.limit)
        if args.json:
            _print_json({"total": len(b), "sole_blockers_by_sign": shown})
            return 0
        print(f"Cypro-Minoan Sole-Blocker Signs ({len(shown)} of {len(b)}):")
        for row in shown:
            texts = ", ".join((row.get("texts") or [])[:5])
            print(
                f"  CM {row.get('sign') or '—'!s:4s} | 1-sign-groups={row.get('sole_1_sign_groups') or 0:3d} | "
                f"unlockable_texts={row.get('sole_blocker_untranslated_non_held_out_texts') or 0:2d} | {texts}"
            )
        return 0

    bcode = _norm_sign_code(args.blocker) if args.blocker else None
    matched = []
    for e in unread.get("entries", []):
        if args.status and _fold(e.get("status")) != _fold(args.status):
            continue
        if args.exclude_held_out and e.get("held_out_s7_only"):
            continue
        if args.subcorpus:
            subs = [_fold(s) for s in (e.get("subcorpora") or [])]
            if _fold(args.subcorpus) not in subs:
                continue
        if bcode:
            blks = [_norm_sign_code(str(x)) for x in (e.get("blocking_signs") or [])]
            if bcode not in blks:
                continue
        if args.site:
            sites = [_fold(s) for s in (e.get("sites") or [])]
            if _fold(args.site) not in sites:
                continue
        if not _matches_query(
            args.query,
            e.get("cypro_minoan"),
            e.get("reading_corpus"),
            e.get("reading_emended"),
            e.get("attestations"),
            e.get("sites"),
            e.get("blocking_signs"),
        ):
            continue
        matched.append(e)

    matched.sort(key=lambda x: (-(x.get("unlock_priority_score") or 0), -(x.get("frequency") or 0), x.get("cypro_minoan") or ""))
    total = len(matched)
    shown = _slice_limit(matched, args.limit)
    if args.json:
        _print_json({"query": args.query, "total": total, "shown": len(shown), "entries": shown})
        return 0

    print(f"Cypro-Minoan Unread Words: showing {len(shown)} of {total}")
    for e in shown:
        blks = ",".join(e.get("blocking_signs") or []) or "none"
        sites = ",".join(e.get("sites") or []) or "—"
        ho = " [S7]" if e.get("held_out_s7_only") else ""
        print(
            f"  {e.get('reading_corpus') or e.get('cypro_minoan') or '—'!s:26s} | "
            f"{e.get('cypro_minoan') or '—'!s:22s} | {e.get('status') or '—'!s:18s} | "
            f"freq={e.get('frequency') or 0:2d} | prio={e.get('unlock_priority_score') or 0} | "
            f"blk={blks} | {sites}{ho}"
        )
    return 0


def cmd_grammar(args: argparse.Namespace) -> int:
    gram = _load(GRAMMAR_PATH, "cypro-minoan/grammar_hypotheses.json")
    matched = []
    for h in gram.get("hypotheses", []):
        if args.area and _fold(h.get("area")) != _fold(args.area):
            continue
        if args.tier and _fold(h.get("tier")) != _fold(args.tier):
            continue
        if args.status and _fold(h.get("status")) != _fold(args.status):
            continue
        if not _matches_query(
            args.query,
            h.get("id"),
            h.get("area"),
            h.get("label"),
            h.get("statement"),
            h.get("formal_pattern"),
            h.get("proposed_function"),
            h.get("eteocypriot_parallels"),
        ):
            continue
        matched.append(h)

    total = len(matched)
    shown = _slice_limit(matched, args.limit)
    if args.json:
        _print_json({"query": args.query, "total": total, "shown": len(shown), "hypotheses": shown})
        return 0

    print(f"Cypro-Minoan Grammar Hypotheses: showing {len(shown)} of {total}")
    for h in shown:
        print(
            f"  {h.get('id') or '—'!s:28s} | {h.get('tier') or '—'!s:11s} | "
            f"{h.get('area') or '—'!s:20s} | {h.get('label') or '—'}"
        )
        if args.detail or len(shown) <= 5:
            print(f"    pattern: {h.get('formal_pattern') or '—'} | subcorpora: {h.get('subcorpus_distribution') or '—'}")
            print(f"    statement: {h.get('statement') or '—'}")
            if h.get("eteocypriot_parallels"):
                print(f"    EC parallels: {h.get('eteocypriot_parallels')}")
    return 0


def cmd_values(args: argparse.Namespace) -> int:
    vals = _load_sign_values()
    raw_q = _fold(args.query) if args.query else ""
    q = re.sub(r"^cm\s*", "", raw_q) if raw_q and not args.evidence else raw_q
    q_code = _norm_sign_code(args.query) if args.query else ""
    q_base = _strip_digits(q)
    matched = []
    for code, info in sorted(vals.items()):
        if args.tier and _fold(info.get("tier")) != _fold(args.tier):
            continue
        if raw_q:
            c_norm = _norm_sign_code(code)
            val_f = _fold(info.get("value"))
            val_base = _strip_digits(val_f)
            is_code = bool(q_code) and (q_code == c_norm or q == _fold(code))
            is_val = (q == val_f) or (q == q_base and bool(q_base) and q == val_base)
            is_ev = args.evidence and raw_q in _fold(info.get("evidence"))
            if not (is_code or is_val or is_ev):
                continue
        matched.append({"sign": code, **info})

    if not matched:
        if args.json:
            _print_json({"error": "not_found", "query": args.query, "total": 0, "values": []})
        else:
            print(f"No ruled Cypro-Minoan sign value matched {args.query!r}.", file=sys.stderr)
        return 1

    if args.json:
        _print_json({"query": args.query, "total": len(matched), "values": matched})
        return 0

    print(f"Cypro-Minoan Ruled Sign Values ({len(matched)}):")
    for row in matched:
        ev = (row.get("evidence") or "").replace("\n", " ")
        if not args.detail and len(matched) > 5 and len(ev) > 95:
            ev = ev[:92] + "..."
        print(f"  CM {row['sign']:4s} = {row.get('value') or '—'!s:6s} | {row.get('tier') or '—'!s:11s} | {ev}")
    return 0


def cmd_grid(args: argparse.Namespace) -> int:
    grid = _load(GRID_PATH, "cypro-minoan/grid.json")
    sub_grids = grid.get("subcorpus_grids", {})
    if args.subcorpus:
        match_key = next((k for k in sub_grids if _fold(k) == _fold(args.subcorpus)), None)
        if match_key is None:
            if args.json:
                _print_json({"error": "not_found", "subcorpus": args.subcorpus, "available": sorted(sub_grids)})
            else:
                print(f"Unknown subcorpus {args.subcorpus!r}; available: {', '.join(sorted(sub_grids))}", file=sys.stderr)
            return 1
        sub_out = {"subcorpus": match_key, "cells": sub_grids[match_key]}
        if args.json:
            _print_json(sub_out)
            return 0
        print(f"Cypro-Minoan Syllabary Grid — {match_key} ({len(sub_grids[match_key])} filled cells):")
        for syl, signs in sorted(sub_grids[match_key].items()):
            print(f"  {syl:6s}: {', '.join(signs)}")
        return 0

    payload = {
        "ruled_sign_count": grid.get("ruled_sign_count"),
        "unvalued_sign_count": grid.get("unvalued_sign_count"),
        "global_empty_cells": grid.get("global_empty_cells", []),
        "allograph_pairs": grid.get("allograph_pairs", []),
        "subcorpora": sorted(sub_grids),
    }
    if args.json:
        _print_json(payload)
        return 0

    print(
        f"Cypro-Minoan Aggregate Syllabary Grid: {payload['ruled_sign_count']} ruled, "
        f"{payload['unvalued_sign_count']} unvalued"
    )
    if args.empty or not args.allographs:
        print(f"  Global empty cells ({len(payload['global_empty_cells'])}): {', '.join(payload['global_empty_cells'])}")
    if args.allographs or not args.empty:
        print(f"  Regional allograph pairs ({len(payload['allograph_pairs'])}):")
        for pair in payload["allograph_pairs"]:
            print(
                f"    {pair.get('value') or '—'!s:8s} | CM1={','.join(pair.get('cm1_signs') or []) or '—':9s} | "
                f"CM2={','.join(pair.get('cm2_signs') or []) or '—':9s} | "
                f"CM3={','.join(pair.get('cm3_signs') or []) or '—':9s} | {pair.get('valerio_grapheme') or '—'}"
            )
    return 0


def cmd_search(args: argparse.Namespace) -> int:
    q = args.query
    lex_entries = (_load_optional(LEXICON_PATH) or {}).get("entries", [])
    lex_by_id = {e.get("entry_id"): e for e in lex_entries}
    onom_entries = (_load_optional(ONOMASTICON_PATH) or {}).get("entries", [])
    trans_map = (_load_optional(TRANSLATIONS_PATH) or {}).get("translations", {})
    unread_data = _load_optional(UNREAD_PATH)
    gram_hyps = (_load_optional(GRAMMAR_PATH) or {}).get("hypotheses", [])

    lex = [
        e
        for e in lex_entries
        if _matches_query(
            q, e.get("entry_id"), e.get("cypro_minoan"), e.get("values"), e.get("reading"), e.get("gloss"), e.get("note")
        )
    ]
    onom = [
        e
        for e in onom_entries
        if _matches_query(
            q,
            e.get("onom_id"),
            e.get("normalized_name"),
            e.get("syntax_context"),
            e.get("caveats"),
            lex_by_id.get(e.get("lexicon_ref"), {}).get("values"),
            lex_by_id.get(e.get("lexicon_ref"), {}).get("cypro_minoan"),
        )
    ]
    trans = [
        {"siglum": s, **r}
        for s, r in sorted(trans_map.items())
        if _matches_query(q, s, r.get("record_id"), r.get("translation"), r.get("words"), r.get("notes"))
    ]
    unread = (
        [
            e
            for e in unread_data.get("entries", [])
            if _matches_query(q, e.get("cypro_minoan"), e.get("reading_corpus"), e.get("reading_emended"), e.get("attestations"))
        ]
        if isinstance(unread_data, dict)
        else []
    )
    gram = [
        h
        for h in gram_hyps
        if _matches_query(q, h.get("id"), h.get("label"), h.get("statement"), h.get("formal_pattern"))
    ]

    lim = args.limit
    payload = {
        "query": q,
        "counts": {
            "lexicon": len(lex),
            "onomasticon": len(onom),
            "translations": len(trans),
            "unread": len(unread),
            "grammar": len(gram),
        },
        "lexicon": _slice_limit(lex, lim),
        "onomasticon": _slice_limit(onom, lim),
        "translations": [
            {"siglum": r["siglum"], "record_id": r.get("record_id"), "status": r.get("status"), "translation": r.get("translation")}
            for r in _slice_limit(trans, lim)
        ],
        "unread": _slice_limit(unread, lim),
        "grammar": [{"id": h.get("id"), "tier": h.get("tier"), "label": h.get("label")} for h in _slice_limit(gram, lim)],
    }
    if args.json:
        _print_json(payload)
        return 0

    print(f"Cypro-Minoan Cross-Layer Search for {q!r}: {payload['counts']}")
    if payload["lexicon"]:
        print("  [Lexicon]")
        for e in payload["lexicon"]:
            print(
                f"    {e.get('values') or e.get('cypro_minoan') or '—'!s:22s} | "
                f"{e.get('entry_kind') or '—'!s:14s} | {e.get('tier') or '—'!s:11s} | {e.get('gloss') or '—'}"
            )
    if payload["onomasticon"]:
        print("  [Onomasticon]")
        for e in payload["onomasticon"]:
            print(
                f"    {e.get('normalized_name') or '—'!s:22s} | "
                f"{e.get('name_type') or '—'!s:14s} | {e.get('language_affiliation') or '—'}"
            )
    if payload["translations"]:
        print("  [Translations]")
        for r in payload["translations"]:
            tr = (r.get("translation") or "—").replace("\n", " ")[:85]
            print(f"    {r['siglum']:20s} | {r.get('status') or '—'!s:12s} | {tr}")
    if payload["unread"]:
        print("  [Unread]")
        for e in payload["unread"]:
            print(
                f"    {e.get('reading_corpus') or e.get('cypro_minoan') or '—'!s:24s} | "
                f"{e.get('status') or '—'!s:18s} | freq={e.get('frequency') or 0}"
            )
    if payload["grammar"]:
        print("  [Grammar]")
        for h in payload["grammar"]:
            print(f"    {h['id'] or '—'!s:28s} | {h['tier'] or '—'!s:11s} | {h['label'] or '—'}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description=(
            "Query the shipped Cypro-Minoan analytical layers "
            "(lexicon, onomasticon, translations, concordance, grammar, grid, and ruled sign values)."
        )
    )
    sub = p.add_subparsers(dest="command", required=True)

    s_st = sub.add_parser("status", help="Show counts across shipped Cypro-Minoan layers")
    s_st.add_argument("--json", action="store_true")
    s_st.set_defaults(func=cmd_status)

    s_lex = sub.add_parser("lexicon", help="Search/filter the Cypro-Minoan read-word lexicon")
    s_lex.add_argument("query", nargs="?", default=None, help="Match values, reading, Olivier sequence, gloss, or note")
    s_lex.add_argument("--kind", help="Filter entry_kind (lexical, name_ref, paradigm_stem, phonetic_entry)")
    s_lex.add_argument("--tier", help="Filter confidence tier (CONFIRMED, PROBABLE, CANDIDATE, SPECULATIVE)")
    s_lex.add_argument("--affiliation", help="Filter language_affiliation (e.g. proto_eteocypriot, nw_semitic, hurrian)")
    s_lex.add_argument("--subcorpus", help="Filter subcorpus (CM 1, CM 2, CM 3)")
    s_lex.add_argument("--site", help="Filter attestation site code (e.g. ENKO, RASH, KITI)")
    s_lex.add_argument("--eteocypriot", action="store_true", help="Only entries with Eteocypriot comparanda")
    s_lex.add_argument("--detail", action="store_true", help="Show full notes and comparanda")
    s_lex.add_argument("--limit", type=int, default=25, help="Max results (0 = unlimited)")
    s_lex.add_argument("--json", action="store_true")
    s_lex.set_defaults(func=cmd_lexicon)

    s_on = sub.add_parser("onomasticon", help="Search/filter the Cypro-Minoan onomasticon")
    s_on.add_argument("query", nargs="?", default=None)
    s_on.add_argument("--type", help="Filter name_type (personal_name, patronymic, gentilic, etc.)")
    s_on.add_argument("--affiliation", help="Filter language_affiliation")
    s_on.add_argument("--site", help="Filter attestation site (e.g. RASH, ENKO, KITI)")
    s_on.add_argument("--cross-site", action="store_true")
    s_on.add_argument("--detail", action="store_true")
    s_on.add_argument("--limit", type=int, default=25, help="Max results (0 = unlimited)")
    s_on.add_argument("--json", action="store_true")
    s_on.set_defaults(func=cmd_onomasticon)

    s_tr = sub.add_parser("translation", help="Inspect one translated CM inscription by siglum/record_id, or search/list")
    s_tr.add_argument("siglum", nargs="?", default=None, help="Corpus siglum (e.g. 'RASH Atab 004') or record_id")
    s_tr.add_argument("--search", help="Search across translated texts, words, glosses, and notes")
    s_tr.add_argument("--site", help="Filter site code (e.g. ENKO, RASH, KITI)")
    s_tr.add_argument("--subcorpus", help="Filter subcorpus (CM 1, CM 2, CM 3)")
    s_tr.add_argument("--script", help="Filter script label from catalogue metadata")
    s_tr.add_argument("--status", help="Filter translation status")
    s_tr.add_argument("--confidence", help="Filter confidence tier")
    s_tr.add_argument("--limit", type=int, default=25, help="Max results (0 = unlimited)")
    s_tr.add_argument("--json", action="store_true")
    s_tr.set_defaults(func=cmd_translation)

    s_tk = sub.add_parser("token", help="Concordance of a CM syllable/Olivier sequence across translated texts")
    s_tk.add_argument("token", help="Syllable sequence (a-mo-ta-ro, pi-nu) or Olivier sequence (051-028)")
    s_tk.add_argument("--exact", action="store_true", help="Exact whole-word match only")
    s_tk.add_argument("--site", help="Filter site code")
    s_tk.add_argument("--subcorpus", help="Filter subcorpus (CM 1, CM 2, CM 3)")
    s_tk.add_argument("--contexts", action="store_true", help="Show preceding/following neighbor words")
    s_tk.add_argument("--limit", type=int, default=30, help="Max occurrences (0 = unlimited)")
    s_tk.add_argument("--json", action="store_true")
    s_tk.set_defaults(func=cmd_token)

    s_un = sub.add_parser("unread", help="Query unread CM groups (T5-withheld; requires local KAPHTOR_DATA checkout)")
    s_un.add_argument("query", nargs="?", default=None)
    s_un.add_argument("--status", help="Filter unread status (single_sign_blocked, multi_sign_blocked, phonetic_only)")
    s_un.add_argument("--blocker", help="Filter by blocking Olivier sign number (e.g. 107, 'CM 107', 12b)")
    s_un.add_argument("--site", help="Filter site code")
    s_un.add_argument("--subcorpus", help="Filter subcorpus (CM 1, CM 2, CM 3)")
    s_un.add_argument("--exclude-held-out", action="store_true", help="Exclude §7 held-out entries")
    s_un.add_argument("--blockers", action="store_true", help="Show sole-blocker signs ranked by unlock leverage")
    s_un.add_argument("--limit", type=int, default=25, help="Max results (0 = unlimited)")
    s_un.add_argument("--json", action="store_true")
    s_un.set_defaults(func=cmd_unread)

    s_gr = sub.add_parser("grammar", help="Search/inspect Cypro-Minoan grammar hypotheses")
    s_gr.add_argument("query", nargs="?", default=None)
    s_gr.add_argument("--area", help="Filter grammar area (e.g. suffix_morphology)")
    s_gr.add_argument("--tier", help="Filter tier")
    s_gr.add_argument("--status", help="Filter status")
    s_gr.add_argument("--detail", action="store_true")
    s_gr.add_argument("--limit", type=int, default=25, help="Max results (0 = unlimited)")
    s_gr.add_argument("--json", action="store_true")
    s_gr.set_defaults(func=cmd_grammar)

    s_va = sub.add_parser("values", help="Query ruled Cypro-Minoan sign values")
    s_va.add_argument("query", nargs="?", default=None, help="Olivier sign number (001, 'CM 001') or syllable (we, we2)")
    s_va.add_argument("--tier", help="Filter confidence tier")
    s_va.add_argument("--evidence", action="store_true", help="Also match query inside evidence prose")
    s_va.add_argument("--detail", action="store_true")
    s_va.add_argument("--json", action="store_true")
    s_va.set_defaults(func=cmd_values)

    s_gd = sub.add_parser("grid", help="Inspect the aggregate Cypro-Minoan syllabary grid, empty cells, and allograph pairs")
    s_gd.add_argument("--subcorpus", help="Show filled cells for one subcorpus (CM 1, CM 2, CM 3)")
    s_gd.add_argument("--empty", action="store_true", help="Show global empty cells only")
    s_gd.add_argument("--allographs", action="store_true", help="Show regional allograph pairs only")
    s_gd.add_argument("--json", action="store_true")
    s_gd.set_defaults(func=cmd_grid)

    s_se = sub.add_parser("search", help="Unified search across shipped Cypro-Minoan layers")
    s_se.add_argument("query", help="Search term (syllable sequence, Olivier sequence, name, gloss, or siglum)")
    s_se.add_argument("--limit", type=int, default=10, help="Max results per layer (0 = unlimited)")
    s_se.add_argument("--json", action="store_true")
    s_se.set_defaults(func=cmd_search)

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
