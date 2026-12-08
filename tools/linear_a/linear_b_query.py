#!/usr/bin/env python3
"""Query the locally staged Linear B reference corpus (LiBER).

The corpus is read from data/linear-a/linear_b_corpus/; set LINEAR_B_CORPUS_DIR to read it from elsewhere.

When present, the contextual layer in data/linear-a/ adds document, token occurrence, and ideogram occurrence
indexes built from the same LiBER package.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import unicodedata
from collections import Counter
from collections.abc import Iterable
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    __package__ = "tools.linear_a"

from ..paths import (
    CONTACT_DATA,
    LINEAR_A_DATA,
    LINEAR_B_DATA,
    SEMITIC_ROOTS_DATA,
    SHARE_ALIKE,
    NotInCheckout,
    require,
)

DEFAULT_DIRS = [
    Path(os.environ.get("LINEAR_B_CORPUS_DIR", "")) if os.environ.get("LINEAR_B_CORPUS_DIR") else None,
    LINEAR_A_DATA / "linear_b_corpus",
]

DATA_DIR = LINEAR_A_DATA
CONTEXT_DOCUMENTS = DATA_DIR / "linear_b_document_contexts.json"
CONTEXT_TOKEN_OCCURRENCES = DATA_DIR / "linear_b_token_occurrences.jsonl"
CONTEXT_TOKEN_INDEX = DATA_DIR / "linear_b_token_context_index.json"
CONTEXT_IDEOGRAM_OCCURRENCES = DATA_DIR / "linear_b_ideogram_contexts.jsonl"
CONTEXT_DOMAIN_MODEL = DATA_DIR / "linear_b_administrative_domain_model.json"
ONOMASTICON = LINEAR_B_DATA / "linear_b_onomasticon.json"
LINEAR_B_TOKENS = LINEAR_B_DATA / "linear_b_tokens.jsonl"
LA_ONOMASTICON = LINEAR_A_DATA / "onomasticon.json"
LA_LEXICON = LINEAR_A_DATA / "lexicon.json"
SEMITIC_ROOTS = SEMITIC_ROOTS_DATA / "semitic_roots.json"
LSJ_KEYS = SHARE_ALIKE / "greek" / "lsj_lb_keys.jsonl"
LSJ_GLOSSES = SHARE_ALIKE / "greek" / "lsj_glosses.jsonl"

_SUBSCRIPT_TRANS = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")
_CONSONANT_TRANS = str.maketrans({
    "j": "y", "ꞽ": "y",
    "š": "s", "ś": "s", "ṣ": "s", "ŝ": "s",
    "ṭ": "t", "ṯ": "t", "θ": "t",
    "ḥ": "h", "ḫ": "h", "ẖ": "h",
    "ġ": "g",
    "ḏ": "d", "ḍ": "d",
    "ẓ": "z",
    "q": "k", "c": "k",
    "v": "w", "f": "p",
    "ā": "a", "ē": "e", "ī": "i", "ō": "o", "ū": "u",
    "â": "a", "ê": "e", "î": "i", "ô": "o", "û": "u",
    "á": "a", "é": "e", "í": "i", "ó": "o", "ú": "u",
    "à": "a", "è": "e", "ì": "i", "ò": "o", "ù": "u",
    "ä": "a", "ë": "e", "ï": "i", "ö": "o", "ü": "u",
})

_CATEGORY_ALIASES: dict[str, str] = {
    "personal_name": "personal_name",
    "personal": "personal_name",
    "person": "personal_name",
    "anthroponym": "personal_name",
    "pn": "personal_name",
    "place_name": "place_name",
    "place": "place_name",
    "toponym": "place_name",
    "tn": "place_name",
    "theonym": "theonym",
    "deity": "theonym",
    "divinity": "theonym",
    "god": "theonym",
    "goddess": "theonym",
    "dn": "theonym",
    "ethnonym": "ethnonym",
    "ethnic": "ethnonym",
    "gentilic": "ethnonym",
    "ethn": "ethnonym",
    "patronymic": "patronymic",
    "patr": "patronymic",
    "ox_name": "ox_name",
    "ox": "ox_name",
    "oxen": "ox_name",
    "uncertain_name": "uncertain_name",
    "uncertain": "uncertain_name",
}

# Firth (2016, Minos 39: 379-400) 13-bucket reference frequency arrays (%) — Tables 1, 4, 14, B1
FIRTH_BUCKETS = ("vowel", "d", "j", "k", "m", "n", "p", "q", "r", "s", "t", "w", "z")
FIRTH_GREEK = (17.67, 2.96, 7.31, 11.42, 6.49, 5.26, 6.66, 2.71, 15.12, 3.12, 12.24, 8.79, 0.25)
FIRTH_LA_DUHOUX = (10.64, 9.67, 4.90, 10.80, 7.12, 9.06, 5.83, 2.61, 13.00, 10.35, 12.19, 2.61, 1.16)
FIRTH_ILIEVSKI_NONGK = (7.32, 7.49, 4.99, 8.32, 5.99, 8.82, 2.66, 4.33, 15.14, 11.15, 14.64, 5.99, 3.16)
FIRTH_LA_HT = (7.84, 11.65, 4.85, 12.27, 7.22, 8.45, 4.74, 3.81, 14.85, 9.69, 12.68, 1.55, 0.41)
FIRTH_LA_NON_HT = (15.63, 8.04, 5.78, 8.49, 8.95, 7.81, 5.44, 2.15, 10.31, 10.53, 13.25, 1.81, 1.81)

# Wilson (1977) / Firth (2016 Table 11) Cretan toponym groups
WILSON_KN_GROUPS: dict[str, tuple[str, set[str]]] = {
    "group_i": ("Group I (Phaistos / Mesara)", {"da-wo", "da-*22-to", "e-ko-so", "e-ra", "pa-i-to", "ku-ta-to"}),
    "group_ii": (
        "Group II (ra-su-to / do-ti-ja cluster)",
        {"pu-na-so", "ra-ja", "ra-su-to", "ra-to", "ri-jo-no", "tu-ni-ja", "do-ti-ja"},
    ),
    "group_iii": (
        "Group III (Tylisos / Knossos)",
        {"a-ka", "pu-so", "qa-mo", "qa-ra", "ru-ki-to", "su-ri-mo", "ti-ri-to", "tu-ri-so", "u-ta-no"},
    ),
    "group_iv": ("Group IV (far west)", {"o-du-ru-wo", "*56-ko-we", "si-ra-ro", "wa-to"}),
    "group_v": ("Group V (major centres)", {"a-mi-ni-so", "ko-no-so", "se-to-i-ja"}),
}

_FIRTH_SYL_BUCKET: dict[str, str] = {
    "a": "vowel", "a2": "vowel", "a3": "vowel", "au": "vowel",
    "e": "vowel", "i": "vowel", "o": "vowel", "u": "vowel",
    "da": "d", "de": "d", "di": "d", "do": "d", "du": "d", "dwe": "d", "dwo": "d",
    "ja": "j", "je": "j", "jo": "j", "ju": "j",
    "ka": "k", "ke": "k", "ki": "k", "ko": "k", "ku": "k",
    "ma": "m", "me": "m", "mi": "m", "mo": "m", "mu": "m",
    "na": "n", "ne": "n", "ni": "n", "no": "n", "nu": "n", "nwa": "n",
    "pa": "p", "pa3": "p", "pe": "p", "pi": "p", "po": "p", "pu": "p", "pu2": "p", "pte": "p",
    "qa": "q", "qe": "q", "qi": "q", "qo": "q",
    "ra": "r", "ra2": "r", "ra3": "r", "re": "r", "ri": "r", "ro": "r", "ro2": "r", "ru": "r",
    "sa": "s", "se": "s", "si": "s", "so": "s", "su": "s",
    "ta": "t", "ta2": "t", "te": "t", "ti": "t", "to": "t", "tu": "t", "twe": "t", "two": "t",
    "wa": "w", "we": "w", "wi": "w", "wo": "w",
    "za": "z", "ze": "z", "zo": "z", "zu": "z",
}


def corpus_dir() -> Path:
    for path in DEFAULT_DIRS:
        if path and (path / "liber_linear_b_documents.jsonl").exists():
            return path
    searched = [str(p) for p in DEFAULT_DIRS if p]
    raise NotInCheckout(f"liber_linear_b_documents.jsonl is not in this checkout (looked in {', '.join(searched)})")


def load_docs() -> Iterable[dict]:
    path = corpus_dir() / "liber_linear_b_documents.jsonl"
    with path.open(encoding="utf-8") as f:
        for line in f:
            if line.strip():
                yield json.loads(line)


def load_manifest() -> dict:
    path = corpus_dir() / "liber_linear_b_manifest.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    docs = list(load_docs())
    return {
        "status": "partial_no_manifest",
        "document_records": len(docs),
        "documents_with_extracted_text": sum(1 for d in docs if d.get("tokens")),
        "extracted_token_count": sum(len(d.get("tokens", [])) for d in docs),
    }


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", str(s or "")).strip()


def token_key(s: str) -> str:
    return norm(s).lower()


def load_json(path: Path, default):
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def iter_jsonl(path: Path):
    if not path.exists():
        return
    with path.open(encoding="utf-8") as f:
        for line in f:
            if line.strip():
                yield json.loads(line)


def contextual_layer_status() -> dict:
    files = {
        "documents": CONTEXT_DOCUMENTS,
        "token_occurrences": CONTEXT_TOKEN_OCCURRENCES,
        "token_index": CONTEXT_TOKEN_INDEX,
        "ideogram_occurrences": CONTEXT_IDEOGRAM_OCCURRENCES,
        "domain_model": CONTEXT_DOMAIN_MODEL,
    }
    status = {
        "available": all(path.exists() for key, path in files.items() if key != "domain_model"),
        "files": {key: {"path": str(path), "exists": path.exists()} for key, path in files.items()},
        "source_status": "DAMOS_NOT_YET_VERIFIED",
        "source_system": "LiBER fallback contextual layer",
    }
    if CONTEXT_DOCUMENTS.exists():
        docs = load_json(CONTEXT_DOCUMENTS, [])
        status["document_contexts"] = len(docs)
    if CONTEXT_TOKEN_INDEX.exists():
        index = load_json(CONTEXT_TOKEN_INDEX, {})
        status["token_context_forms"] = len(index)
    if CONTEXT_TOKEN_OCCURRENCES.exists():
        status["token_occurrences"] = sum(1 for _ in iter_jsonl(CONTEXT_TOKEN_OCCURRENCES))
    if CONTEXT_IDEOGRAM_OCCURRENCES.exists():
        status["ideogram_occurrences"] = sum(1 for _ in iter_jsonl(CONTEXT_IDEOGRAM_OCCURRENCES))
    if CONTEXT_DOMAIN_MODEL.exists():
        status["domain_model"] = load_json(CONTEXT_DOMAIN_MODEL, {})
    return status


def token_match(token: str, query: str) -> bool:
    q = query.lower()
    t = token.lower()
    return q == t or q in t


def cmd_status(_: argparse.Namespace) -> None:
    root = corpus_dir()
    manifest = load_manifest()
    docs = list(load_docs())
    site_counts = Counter(d.get("site") or "" for d in docs)
    series_counts = Counter(d.get("series") or "" for d in docs)
    payload = {
        "corpus_dir": str(root),
        "contextual_layer": contextual_layer_status(),
        "manifest": manifest,
        "observed_document_records": len(docs),
        "observed_documents_with_text": sum(1 for d in docs if d.get("tokens")),
        "observed_token_count": sum(len(d.get("tokens", [])) for d in docs),
        "top_sites": site_counts.most_common(20),
        "top_series": series_counts.most_common(20),
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True))


def cmd_source_status(_: argparse.Namespace) -> None:
    status = contextual_layer_status()
    source_counts: Counter[str] = Counter()
    if CONTEXT_TOKEN_OCCURRENCES.exists():
        for row in iter_jsonl(CONTEXT_TOKEN_OCCURRENCES):
            source_counts[row.get("source_status") or "UNKNOWN"] += 1
    status["token_occurrence_source_status_counts"] = dict(source_counts)
    print(json.dumps(status, ensure_ascii=False, indent=2, sort_keys=True))


def cmd_search(args: argparse.Namespace) -> None:
    rows = []
    for d in load_docs():
        tokens = d.get("tokens") or []
        text = d.get("transliteration") or " ".join(tokens)
        if any(token_match(t, args.query) for t in tokens) or args.query.lower() in text.lower():
            rows.append({
                "id": d.get("id"),
                "document": d.get("document"),
                "site": d.get("site"),
                "series": d.get("series"),
                "source_url": d.get("source_url"),
                "tokens": tokens[: args.context_tokens],
                "transliteration": text[: args.max_chars],
            })
            if len(rows) >= args.limit:
                break
    print(json.dumps(rows, ensure_ascii=False, indent=2, sort_keys=True))


def cmd_document(args: argparse.Namespace) -> None:
    wanted = str(args.document).lower()
    for d in load_json(CONTEXT_DOCUMENTS, []):
        identifiers = {
            str(d.get("source_record_id", "")).lower(),
            str(d.get("document_id", "")).lower(),
            str(d.get("tablet_number", "")).lower(),
        }
        if wanted in identifiers:
            print(json.dumps(d, ensure_ascii=False, indent=2, sort_keys=True))
            return
    for d in load_docs():
        if str(d.get("id")) == wanted or str(d.get("document", "")).lower() == wanted:
            print(json.dumps(d, ensure_ascii=False, indent=2, sort_keys=True))
            return
    raise SystemExit(f"Document not found: {args.document}")


def cmd_ideogram(args: argparse.Namespace) -> None:
    query = args.query.upper()
    if getattr(args, "contexts", False) and CONTEXT_IDEOGRAM_OCCURRENCES.exists():
        rows = []
        for row in iter_jsonl(CONTEXT_IDEOGRAM_OCCURRENCES):
            raw = str(row.get("token_raw") or "")
            normalized = str(row.get("token_normalized") or "")
            if query in raw.upper() or query in normalized.upper():
                rows.append(row)
                if len(rows) >= args.limit:
                    break
        print(json.dumps(rows, ensure_ascii=False, indent=2, sort_keys=True))
        return
    rows = []
    for d in load_docs():
        tokens = d.get("tokens") or []
        hits = [i for i, tok in enumerate(tokens) if query in tok.upper()]
        for idx in hits:
            left = tokens[max(0, idx - args.window):idx]
            right = tokens[idx + 1:idx + 1 + args.window]
            rows.append({
                "id": d.get("id"),
                "document": d.get("document"),
                "site": d.get("site"),
                "series": d.get("series"),
                "hit": tokens[idx],
                "left": left,
                "right": right,
                "source_url": d.get("source_url"),
            })
            if len(rows) >= args.limit:
                print(json.dumps(rows, ensure_ascii=False, indent=2, sort_keys=True))
                return
    print(json.dumps(rows, ensure_ascii=False, indent=2, sort_keys=True))


def cmd_tokens(args: argparse.Namespace) -> None:
    counter: Counter[str] = Counter()
    doc_counter: Counter[str] = Counter()
    for d in load_docs():
        seen = set()
        for tok in d.get("tokens") or []:
            counter[tok] += 1
            seen.add(tok)
        for tok in seen:
            doc_counter[tok] += 1
    rows = [
        {"token": tok, "count": count, "documents": doc_counter[tok]}
        for tok, count in counter.most_common(args.limit)
    ]
    print(json.dumps(rows, ensure_ascii=False, indent=2, sort_keys=True))


def cmd_token(args: argparse.Namespace) -> None:
    query = token_key(args.query)
    index = load_json(CONTEXT_TOKEN_INDEX, {})
    if not index:
        # Fallback to old corpus search if the contextual layer is not installed.
        args.query = query
        args.context_tokens = 80
        args.max_chars = 500
        cmd_search(args)
        return

    exact_keys = [query] if query in index else []
    related_keys = []
    if args.related or not exact_keys:
        related_keys = []
        for key in index:
            related_key = token_key(key)
            if not query or not related_key:
                continue
            if query in related_key:
                related_keys.append(key)
        related_keys = sorted(
            set(related_keys) - set(exact_keys),
            key=lambda k: index[k].get("occurrence_count", 0),
            reverse=True,
        )[: args.limit]

    selected = exact_keys + related_keys
    summary = {
        "query": args.query,
        "contextual_layer_available": True,
        "source_status": "DAMOS_NOT_YET_VERIFIED",
        "exact_matches": {key: index[key] for key in exact_keys},
        "related_matches": {key: index[key] for key in related_keys},
        "occurrences": [],
    }
    if args.contexts and selected:
        selected_set = set(selected)
        for row in iter_jsonl(CONTEXT_TOKEN_OCCURRENCES):
            if token_key(row.get("token_normalized") or row.get("token_raw") or "") in selected_set:
                summary["occurrences"].append(row)
                if len(summary["occurrences"]) >= args.limit:
                    break
    print(json.dumps(summary, ensure_ascii=False, indent=2, sort_keys=True))


def cmd_domain(args: argparse.Namespace) -> None:
    query = token_key(args.domain).replace("-", "_")
    domain_model = load_json(CONTEXT_DOMAIN_MODEL, {})
    rows = []
    token_counts: Counter[str] = Counter()
    ideogram_counts: Counter[str] = Counter()
    for row in iter_jsonl(CONTEXT_TOKEN_OCCURRENCES):
        if token_key(row.get("administrative_domain", "")).replace("-", "_") == query:
            tok = row.get("token_normalized") or row.get("token_raw") or ""
            token_counts[tok] += 1
            if row.get("token_type") == "ideogram":
                ideogram_counts[tok] += 1
            if len(rows) < args.limit:
                rows.append(row)
    payload = {
        "domain": args.domain,
        "source_status": "DAMOS_NOT_YET_VERIFIED",
        "domain_model": domain_model,
        "occurrence_count": sum(token_counts.values()),
        "top_tokens": token_counts.most_common(50),
        "top_ideograms": ideogram_counts.most_common(50),
        "sample_occurrences": rows,
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True))


def normalize_lb_token(token: str) -> str:
    return (token or "").strip().lower().translate(_SUBSCRIPT_TRANS)


def load_onomasticon() -> dict:
    path = require(ONOMASTICON, "linear_b_onomasticon.json")
    return json.loads(path.read_text(encoding="utf-8"))


def _expand_series_query(query: str) -> tuple[set[str], set[str]]:
    exact: set[str] = set()
    base: set[str] = set()
    for part in (p.strip() for p in query.split(",") if p.strip()):
        m = re.fullmatch(r"([A-Za-z]+)([a-z])-([A-Za-z]+)([a-z])", part)
        if m and m.group(1).lower() == m.group(3).lower() and ord(m.group(2)) <= ord(m.group(4)):
            prefix = m.group(1).lower()
            for code in range(ord(m.group(2)), ord(m.group(4)) + 1):
                base.add(prefix + chr(code))
            continue
        m_single = re.fullmatch(r"([A-Za-z])-([A-Za-z])", part)
        if m_single and ord(m_single.group(1).lower()) <= ord(m_single.group(2).lower()):
            for code in range(ord(m_single.group(1).lower()), ord(m_single.group(2).lower()) + 1):
                base.add(chr(code))
            continue
        low = part.lower()
        if "(" in low:
            exact.add(low)
        else:
            base.add(low)
    return exact, base


def _series_matches(entry_series: list[str], exact_targets: set[str], base_targets: set[str]) -> bool:
    for s in entry_series or []:
        low = str(s).strip().lower()
        stripped = re.sub(r"\([^)]*\)", "", low).strip()
        if low in exact_targets or stripped in base_targets or low in base_targets:
            return True
    return False


def _hand_matches(entry_hands: list[str], query: str) -> bool:
    q = query.strip().lower()
    alts = {q}
    if q.isdigit():
        alts.add(f"h{q}")
    elif q.startswith("h") and q[1:].isdigit():
        alts.add(q[1:])
    for h in entry_hands or []:
        h_low = str(h).strip().lower()
        if any(h_low == a or h_low.startswith(f"{a}-") for a in alts):
            return True
    return False


def _resolve_category(raw: str) -> str:
    key = raw.strip().lower().replace("-", "_").replace(" ", "_")
    if key not in _CATEGORY_ALIASES:
        valid = ", ".join(sorted(set(_CATEGORY_ALIASES.values())))
        raise SystemExit(f"Unknown --category value {raw!r}. Valid categories: {valid}")
    return _CATEGORY_ALIASES[key]


def _compute_onomasticon_stats(entries: list[dict]) -> dict:
    intact_entries = [e for e in entries if e.get("intact")]
    by_name_type: Counter[str] = Counter()
    by_name_category: Counter[str] = Counter()
    by_gender: Counter[str] = Counter()
    by_greek_certainty: Counter[str] = Counter()
    by_affiliation: Counter[str] = Counter()
    by_site: Counter[str] = Counter()
    by_slice: Counter[str] = Counter()
    by_tier: Counter[str] = Counter()
    by_provenance: Counter[str] = Counter()
    by_la_match: Counter[str] = Counter()
    by_nakassis_role: Counter[str] = Counter()
    undeciphered = 0
    suppressed = 0

    for e in entries:
        for nt in e.get("name_type") or []:
            by_name_type[nt] += 1
        for nc in e.get("name_categories") or []:
            by_name_category[nc] += 1
        by_gender[e.get("gender") or "null"] += 1
        by_greek_certainty[e.get("greek_certainty") or "none"] += 1
        by_affiliation[e.get("language_affiliation") or "unknown"] += 1
        for s in e.get("sites") or []:
            by_site[s] += 1
        for sl in e.get("prosopographical_slices") or []:
            by_slice[sl] += 1
        by_tier[e.get("confidence_tier") or "UNANALYZED"] += 1
        by_provenance[e.get("provenance") or "unknown"] += 1
        if e.get("undeciphered_signs"):
            undeciphered += 1
        if e.get("suppressed_in_dmic_supl_2020"):
            suppressed += 1
        lc = e.get("la_counterpart")
        if isinstance(lc, dict) and lc.get("match_type"):
            by_la_match[lc["match_type"]] += 1
        nak = (e.get("authority_citations") or {}).get("nakassis_2013")
        if isinstance(nak, dict):
            for r in nak.get("roles") or []:
                by_nakassis_role[r] += 1

    total = len(entries)
    zero_greek = by_greek_certainty.get("none", 0)
    return {
        "total": total,
        "intact": len(intact_entries),
        "fragmentary_or_editorial": total - len(intact_entries),
        "suppressed_in_dmic_supl_2020": suppressed,
        "zero_greek_count": zero_greek,
        "zero_greek_pct": round(zero_greek * 100.0 / total, 1) if total else 0.0,
        "undeciphered_sign_entries": undeciphered,
        "by_name_type": dict(by_name_type.most_common()),
        "by_name_category": dict(by_name_category.most_common()),
        "by_gender": dict(by_gender.most_common()),
        "by_greek_certainty": dict(by_greek_certainty.most_common()),
        "by_language_affiliation": dict(by_affiliation.most_common()),
        "by_site": dict(by_site.most_common(15)),
        "by_prosopographical_slice": dict(by_slice.most_common()),
        "by_confidence_tier": dict(by_tier.most_common()),
        "by_provenance": dict(by_provenance.most_common()),
        "la_counterpart_matches": dict(by_la_match.most_common()),
        "nakassis_2013_roles": dict(by_nakassis_role.most_common()),
    }


def _print_table(headers: list[str], rows: list[list[str]], max_width: int = 42) -> None:
    if not rows:
        print("(no results)")
        return
    widths = [len(h) for h in headers]
    clipped_rows = []
    for row in rows:
        clipped = []
        for i, val in enumerate(row):
            s = str(val) if val is not None else ""
            if len(s) > max_width:
                s = s[: max_width - 3] + "..."
            widths[i] = max(widths[i], len(s))
            clipped.append(s)
        clipped_rows.append(clipped)
    print(" | ".join(h.ljust(widths[i]) for i, h in enumerate(headers)))
    print("-+-".join("-" * w for w in widths))
    for row in clipped_rows:
        print(" | ".join(row[i].ljust(widths[i]) for i in range(len(headers))))


def _comparison_label(row: dict) -> str:
    reading = row.get("project_reading")
    if reading:
        return f"{row['form']} ({reading['reading']})"
    return row["form"]


def _reading_key(text: str) -> str:
    # Only for finding proposed readings. Source forms retain exact NFC matching.
    return unicodedata.normalize("NFD", text.casefold()).replace("\u0304", "")


def cmd_onomasticon(args: argparse.Namespace) -> None:
    data = load_onomasticon()
    all_entries = data.get("entries") or []
    entries = list(all_entries)

    if args.compared_form is not None:
        query = unicodedata.normalize("NFC", args.compared_form.strip())
        reading_key = _reading_key(query)
        entries = [
            e for e in entries
            if any(
                not query
                or unicodedata.normalize("NFC", row["form"]) == query
                or (
                    "project_reading" in row
                    and _reading_key(row["project_reading"]["reading"]) == reading_key
                )
                for row in e.get("compared_forms", [])
            )
        ]

    if args.token:
        q = normalize_lb_token(args.token)
        q_nodash = q.replace("-", "")
        entries = [
            e for e in entries
            if q in normalize_lb_token(e.get("token", ""))
            or q_nodash in normalize_lb_token(e.get("normalized", ""))
        ]

    if args.site:
        wanted_site = args.site.strip().upper()
        entries = [e for e in entries if wanted_site in {s.upper() for s in (e.get("sites") or [])}]

    if args.series:
        exact_t, base_t = _expand_series_query(args.series)
        entries = [e for e in entries if _series_matches(e.get("tablet_series") or [], exact_t, base_t)]

    if args.slice:
        wanted_slice = args.slice.strip().lower()
        entries = [
            e for e in entries
            if wanted_slice in {sl.lower() for sl in (e.get("prosopographical_slices") or [])}
        ]

    if args.name_type:
        wanted_nt = args.name_type.strip().lower()
        entries = [
            e for e in entries
            if wanted_nt in {nt.lower() for nt in (e.get("name_type") or [])}
        ]

    if args.category:
        wanted_cat = _resolve_category(args.category)
        entries = [
            e for e in entries
            if wanted_cat in {nc.lower() for nc in (e.get("name_categories") or [])}
        ]

    if args.gender:
        wanted_g = args.gender.strip().lower()
        if wanted_g in ("none", "null"):
            entries = [e for e in entries if e.get("gender") is None]
        else:
            entries = [e for e in entries if (e.get("gender") or "").lower() == wanted_g]

    if args.role:
        wanted_role = args.role.strip().lower()
        if wanted_role == "any":
            entries = [
                e for e in entries
                if isinstance((e.get("authority_citations") or {}).get("nakassis_2013"), dict)
            ]
        else:
            entries = [
                e for e in entries
                if wanted_role in {
                    r.lower()
                    for r in (((e.get("authority_citations") or {}).get("nakassis_2013") or {}).get("roles") or [])
                }
            ]

    if args.exclude_suppressed:
        entries = [e for e in entries if not e.get("suppressed_in_dmic_supl_2020")]

    if args.affiliation:
        wanted_aff = args.affiliation.strip().lower()
        entries = [e for e in entries if (e.get("language_affiliation") or "").lower() == wanted_aff]

    if args.greek_certainty:
        wanted_gc = args.greek_certainty.strip().lower()
        entries = [e for e in entries if (e.get("greek_certainty") or "").lower() == wanted_gc]

    if args.la_overlap is not None:
        wanted_la = args.la_overlap.strip().lower()
        if wanted_la == "any":
            entries = [e for e in entries if e.get("la_counterpart") is not None]
        else:
            entries = [
                e for e in entries
                if isinstance(e.get("la_counterpart"), dict)
                and (e["la_counterpart"].get("match_type") or "").lower() == wanted_la
            ]

    if args.undeciphered:
        entries = [e for e in entries if e.get("undeciphered_signs")]

    if args.hand:
        entries = [e for e in entries if _hand_matches(e.get("scribal_hands") or [], args.hand)]

    if args.intact_only:
        entries = [e for e in entries if e.get("intact")]

    if args.dmic_tag:
        wanted_tag = args.dmic_tag.strip().lower()

        def _has_dmic_tag(entry: dict) -> bool:
            auth = entry.get("authority_citations") or {}
            dm = auth.get("dmic") or {}
            ds = auth.get("dmic_supl_2020") or {}
            tags = {
                t.lower()
                for t in (dm.get("body_family_tags") or [])
                + (dm.get("footnote_family_tags") or [])
                + (ds.get("body_family_tags") or [])
                + (ds.get("footnote_family_tags") or [])
            }
            return bool(tags) if wanted_tag == "any" else (wanted_tag in tags)

        entries = [e for e in entries if _has_dmic_tag(e)]

    if args.morph_tag:
        wanted_morph = args.morph_tag.strip().lower()
        if wanted_morph == "any":
            entries = [e for e in entries if e.get("morphological_tags")]
        else:
            entries = [
                e for e in entries
                if wanted_morph in {m.lower() for m in (e.get("morphological_tags") or [])}
            ]

    if args.stats:
        stats = _compute_onomasticon_stats(entries)
        if args.json:
            print(json.dumps(stats, ensure_ascii=False, indent=2, sort_keys=True))
            return
        print(
            f"Linear B Onomasticon Summary ({stats['total']} entries: {stats['intact']} intact, "
            f"{stats['fragmentary_or_editorial']} fragmentary/editorial; "
            f"DMic Supl. suppressed: {stats['suppressed_in_dmic_supl_2020']})"
        )
        print(f"  Zero-Greek ('none'): {stats['zero_greek_count']} ({stats['zero_greek_pct']}%)")
        print(f"  Undeciphered signs:  {stats['undeciphered_sign_entries']}")
        for label, key in (
            ("Name categories", "by_name_category"),
            ("Gender", "by_gender"),
            ("Name types", "by_name_type"),
            ("Greek certainty", "by_greek_certainty"),
            ("Language affiliation", "by_language_affiliation"),
            ("Sites (top 15)", "by_site"),
            ("Prosopographical slices", "by_prosopographical_slice"),
            ("Confidence tiers", "by_confidence_tier"),
            ("LA counterpart matches", "la_counterpart_matches"),
            ("Nakassis 2013 roles", "nakassis_2013_roles"),
            ("Provenance", "by_provenance"),
        ):
            mapping = stats.get(key) or {}
            if mapping:
                formatted = ", ".join(f"{k}={v}" for k, v in mapping.items())
                print(f"  {label}: {formatted}")
        return

    shown = entries[: args.limit]
    if args.json:
        print(json.dumps(shown, ensure_ascii=False, indent=2, sort_keys=True))
        return

    headers = [
        "token", "intact", "categories", "type", "sites",
        "series", "freq", "greek", "affiliation", "la_overlap",
    ]
    if args.compared_form is not None:
        headers.append("compared_forms")
    rows = []
    for e in shown:
        lc = e.get("la_counterpart")
        la_str = f"{lc.get('match_type')}:{lc.get('la_token')}" if isinstance(lc, dict) else ""
        rows.append([
            e.get("token", ""),
            "Y" if e.get("intact") else "N",
            ",".join(e.get("name_categories") or []),
            ",".join(e.get("name_type") or []),
            ",".join(e.get("sites") or []),
            ",".join((e.get("tablet_series") or [])[:4]),
            str(e.get("frequency", 0)),
            e.get("greek_certainty", ""),
            e.get("language_affiliation", ""),
            la_str,
        ])
        if args.compared_form is not None:
            rows[-1].append(", ".join(_comparison_label(row) for row in e.get("compared_forms", [])))
    _print_table(headers, rows)
    print(f"\nShowing {len(shown)} of {len(entries)} matching entries (total onomasticon: {len(all_entries)})")


def _normalize_skeleton(raw: str) -> str:
    if not raw:
        return ""
    s = re.sub(r"\*\d+[a-z]?", "", str(raw).lower())
    s = s.translate(_CONSONANT_TRANS)
    s = re.sub(r"[^a-z]", "", s)
    s = re.sub(r"[aeiou]", "", s)
    return re.sub(r"(.)\1+", r"\1", s)


def _skeleton_match_rank(query_skel: str, cand_skel: str) -> int | None:
    if not query_skel or not cand_skel:
        return None
    if cand_skel == query_skel:
        return 0
    if (
        len(query_skel) >= 3
        and len(cand_skel) >= 3
        and (cand_skel.startswith(query_skel) or query_skel.startswith(cand_skel))
    ):
        return 1
    return None


def _lookup_lsj_by_lb_key(lb_key: str, limit: int = 10) -> list[dict]:
    if not lb_key or not LSJ_KEYS.exists():
        return []
    glosses_by_id: dict[str, str] = {}
    needle = f'"{lb_key}"'
    if LSJ_GLOSSES.exists():
        with LSJ_GLOSSES.open(encoding="utf-8") as f:
            for line in f:
                if needle not in line:
                    continue
                row = json.loads(line)
                if row.get("lb_key") == lb_key and row.get("id"):
                    glosses_by_id[str(row["id"])] = str(row.get("meaning") or "")[:160]
    hits = []
    with LSJ_KEYS.open(encoding="utf-8") as f:
        for line in f:
            if needle not in line:
                continue
            row = json.loads(line)
            if row.get("lb_key") == lb_key:
                rid = str(row.get("id") or "")
                hits.append({
                    "id": rid,
                    "form": row.get("form_original") or row.get("normalized"),
                    "normalized": row.get("normalized"),
                    "pos": row.get("pos"),
                    "meaning": (row.get("meaning") or glosses_by_id.get(rid) or "")[:160],
                })
                if len(hits) >= limit:
                    break
    return hits


def _scan_contact_jsonl(path: Path, query_skel: str, limit: int = 5) -> list[dict]:
    if not path.exists() or len(query_skel) < 2:
        return []
    exact_hits: list[dict] = []
    prefix_hits: list[dict] = []
    seen_ids: set[str] = set()
    with path.open(encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            row = json.loads(line)
            cands = []
            for key in ("normalized", "form_original", "transliteration_unicode"):
                val = row.get(key)
                if val:
                    cands.append(str(val))
            for mk in row.get("match_keys") or []:
                if mk:
                    cands.append(str(mk))
            best_rank = None
            matched_skel = ""
            for c in cands:
                sk = _normalize_skeleton(c)
                r = _skeleton_match_rank(query_skel, sk)
                if r is not None and (best_rank is None or r < best_rank):
                    best_rank = r
                    matched_skel = sk
                    if r == 0:
                        break
            if best_rank is not None:
                rid = str(row.get("id") or row.get("form_original") or row.get("normalized") or "")
                if rid in seen_ids:
                    continue
                seen_ids.add(rid)
                item = {
                    "form": row.get("form_original") or row.get("transliteration_unicode") or row.get("normalized"),
                    "normalized": row.get("normalized"),
                    "skeleton": matched_skel,
                    "match": "exact" if best_rank == 0 else "prefix",
                    "meaning": (row.get("meaning") or "")[:120],
                    "language": row.get("language"),
                }
                if best_rank == 0:
                    exact_hits.append(item)
                    if len(exact_hits) >= limit:
                        return exact_hits[:limit]
                elif len(prefix_hits) < limit:
                    prefix_hits.append(item)
    return (exact_hits + prefix_hits)[:limit]


def _scan_rival_roots(path: Path, query_skel: str, limit: int = 5) -> list[dict]:
    if not path.exists() or len(query_skel) < 2:
        return []
    raw = load_json(path, [])
    rows = raw if isinstance(raw, list) else (raw.get("entries") or raw.get("roots") or [])
    exact_hits: list[dict] = []
    prefix_hits: list[dict] = []
    for row in rows:
        if not isinstance(row, dict):
            continue
        form = row.get("form") or row.get("root") or row.get("word") or row.get("normalized") or ""
        if not form:
            continue
        sk = _normalize_skeleton(str(form))
        r = _skeleton_match_rank(query_skel, sk)
        if r is not None:
            item = {
                "form": str(form),
                "skeleton": sk,
                "match": "exact" if r == 0 else "prefix",
                "meaning": str(row.get("meaning") or row.get("gloss") or "")[:120],
                "language": row.get("language") or path.stem.replace("_roots", ""),
            }
            if r == 0:
                exact_hits.append(item)
                if len(exact_hits) >= limit:
                    return exact_hits[:limit]
            elif len(prefix_hits) < limit:
                prefix_hits.append(item)
    return (exact_hits + prefix_hits)[:limit]


def _scan_la_onomasticon(query_skel: str, limit: int = 5) -> list[dict]:
    if not LA_ONOMASTICON.exists() or len(query_skel) < 2:
        return []
    data = load_json(LA_ONOMASTICON, {})
    exact_hits: list[dict] = []
    prefix_hits: list[dict] = []
    for e in data.get("entries") or []:
        cands = [e.get("token") or "", e.get("reading") or ""]
        best_rank = None
        matched_skel = ""
        for c in cands:
            sk = _normalize_skeleton(c)
            r = _skeleton_match_rank(query_skel, sk)
            if r is not None and (best_rank is None or r < best_rank):
                best_rank = r
                matched_skel = sk
                if r == 0:
                    break
        if best_rank is not None:
            item = {
                "token": e.get("token"),
                "reading": e.get("reading"),
                "type": e.get("type"),
                "affiliation": e.get("affiliation"),
                "skeleton": matched_skel,
                "match": "exact" if best_rank == 0 else "prefix",
                "meaning": (e.get("meaning") or "")[:120],
            }
            if best_rank == 0:
                exact_hits.append(item)
                if len(exact_hits) >= limit:
                    return exact_hits[:limit]
            elif len(prefix_hits) < limit:
                prefix_hits.append(item)
    return (exact_hits + prefix_hits)[:limit]


def _scan_semitic_roots(query_skel: str, limit: int = 5) -> list[dict]:
    if not SEMITIC_ROOTS.exists() or len(query_skel) < 2:
        return []
    raw = load_json(SEMITIC_ROOTS, {})
    rows = raw.get("roots", []) if isinstance(raw, dict) else raw
    exact_hits: list[dict] = []
    prefix_hits: list[dict] = []
    for row in rows:
        ps = row.get("ps") or row.get("Proto-Semitic") or ""
        sk = _normalize_skeleton(ps)
        r = _skeleton_match_rank(query_skel, sk)
        if r is not None:
            item = {
                "number": row.get("id") or row.get("Number"),
                "proto_semitic": ps,
                "skeleton": sk,
                "match": "exact" if r == 0 else "prefix",
                "meaning": (row.get("meaning") or row.get("Meaning") or "")[:120],
            }
            if r == 0:
                exact_hits.append(item)
                if len(exact_hits) >= limit:
                    return exact_hits[:limit]
            elif len(prefix_hits) < limit:
                prefix_hits.append(item)
    return (exact_hits + prefix_hits)[:limit]


def _lookup_occurrence_contexts(token: str, limit: int = 5) -> list[dict]:
    if limit <= 0:
        return []
    wanted = normalize_lb_token(token)
    contexts = []
    if CONTEXT_TOKEN_OCCURRENCES.exists():
        with CONTEXT_TOKEN_OCCURRENCES.open(encoding="utf-8") as f:
            for line in f:
                if wanted not in line.lower().translate(_SUBSCRIPT_TRANS):
                    continue
                row = json.loads(line)
                tok_n = normalize_lb_token(row.get("token_normalized") or "")
                tok_r = normalize_lb_token(row.get("token_raw") or "")
                if tok_n == wanted or tok_r == wanted:
                    contexts.append({
                        "document_id": row.get("document_id"),
                        "line_id": row.get("line_id"),
                        "line_context_raw": row.get("line_context_raw"),
                        "nearest_ideograms": row.get("nearest_ideograms") or [],
                        "source_status": row.get("source_status"),
                    })
                    if len(contexts) >= limit:
                        break
        return contexts
    if LINEAR_B_TOKENS.exists():
        with LINEAR_B_TOKENS.open(encoding="utf-8") as f:
            for line in f:
                if wanted not in line.lower().translate(_SUBSCRIPT_TRANS):
                    continue
                row = json.loads(line)
                if normalize_lb_token(row.get("token_normalized") or "") == wanted:
                    contexts.append({
                        "document_id": row.get("document_id"),
                        "line_id": row.get("line_id"),
                        "line_context_raw": row.get("token_normalized"),
                        "nearest_ideograms": [],
                        "source_status": row.get("source_status"),
                    })
                    if len(contexts) >= limit:
                        break
    return contexts


def _lookup_la_counterpart_details(la_counterpart: dict | None) -> dict | None:
    if not isinstance(la_counterpart, dict):
        return None
    details = dict(la_counterpart)
    ono_ref = la_counterpart.get("la_onomasticon_ref")
    lex_ref = la_counterpart.get("la_lexicon_ref")
    if ono_ref and LA_ONOMASTICON.exists():
        la_ono = load_json(LA_ONOMASTICON, {})
        for e in la_ono.get("entries") or []:
            if e.get("token") == ono_ref:
                details["la_onomasticon_entry"] = {
                    "token": e.get("token"),
                    "type": e.get("type"),
                    "affiliation": e.get("affiliation"),
                    "reading": e.get("reading"),
                    "meaning": e.get("meaning"),
                    "frequency": e.get("frequency"),
                    "sites": e.get("sites") or [],
                    "attestations": e.get("attestations") or [],
                }
                break
    if lex_ref and LA_LEXICON.exists():
        la_lex = load_json(LA_LEXICON, {})
        for e in la_lex.get("entries") or []:
            if e.get("word") == lex_ref:
                details["la_lexicon_entry"] = {
                    "word": e.get("word"),
                    "reading": e.get("reading"),
                    "root": e.get("root"),
                    "meaning": e.get("meaning"),
                    "confidence": e.get("confidence"),
                    "language_layer": e.get("language_layer"),
                    "semantic_field": e.get("semantic_field"),
                }
                break
    return details


def _build_override_stub(entry: dict) -> dict:
    etym = entry.get("etymology") or {}
    lit = (entry.get("authority_citations") or {}).get("literature") or []
    return {
        entry["token"]: {
            "name_type": entry.get("name_type") or ["PN"],
            "language_affiliation": entry.get("language_affiliation") or "unknown",
            "affiliation_evidence": entry.get("affiliation_evidence") or "TODO_evidence_basis",
            "confidence_tier": entry.get("confidence_tier") or "CANDIDATE",
            "compared_forms": entry.get("compared_forms") or [],
            "etymology": {
                "primary_proposal": etym.get("primary_proposal") or "TODO_primary_proposal",
                "root": etym.get("root") or "TODO_root",
                "meaning": etym.get("meaning") or "TODO_meaning",
                "rivals": etym.get("rivals") or [],
                "notes": etym.get("notes") or "TODO_notes",
            },
            "literature": lit if lit else ["DMic"],
        }
    }


def cmd_onomasticon_analyze(args: argparse.Namespace) -> None:
    data = load_onomasticon()
    entries = data.get("entries") or []
    q = normalize_lb_token(args.token)
    q_nodash = q.replace("-", "")

    entry = None
    for e in entries:
        if normalize_lb_token(e.get("token", "")) == q:
            entry = e
            break
    if entry is None:
        norm_matches = [e for e in entries if normalize_lb_token(e.get("normalized", "")) == q_nodash]
        intact_matches = [e for e in norm_matches if e.get("intact")]
        if intact_matches:
            entry = intact_matches[0]
        elif norm_matches:
            entry = norm_matches[0]
    if entry is None:
        suggestions = [
            e["token"] for e in entries
            if q in normalize_lb_token(e.get("token", "")) or q_nodash in normalize_lb_token(e.get("normalized", ""))
        ][:10]
        hint = f" Close matches: {', '.join(suggestions)}" if suggestions else ""
        raise SystemExit(f"Token not found in Linear B onomasticon: {args.token}.{hint}")

    override_stub = _build_override_stub(entry)
    if args.emit_override and not args.json:
        print(json.dumps(override_stub, ensure_ascii=False, indent=2))
        return

    contexts = _lookup_occurrence_contexts(entry["token"], limit=args.contexts_limit)
    lb_key = entry.get("lb_key") or ""
    lsj_matches = _lookup_lsj_by_lb_key(lb_key, limit=10)

    raw_skel = entry.get("consonantal_skeleton") or ""
    has_undec = bool(entry.get("undeciphered_signs")) or ("*" in raw_skel)
    query_skel = "" if has_undec else _normalize_skeleton(raw_skel)
    multi_family = {
        "query_skeleton": query_skel,
        "skipped_reason": "contains_undeciphered_sign" if has_undec else None,
        "la_onomasticon": [] if has_undec else _scan_la_onomasticon(query_skel, limit=5),
        "semitic_roots": [] if has_undec else _scan_semitic_roots(query_skel, limit=5),
        "hebrew": [] if has_undec else _scan_contact_jsonl(CONTACT_DATA / "hebrew_lexicon.jsonl", query_skel, limit=5),
        "aramaic": [] if has_undec else _scan_contact_jsonl(
            CONTACT_DATA / "aramaic_lexicon.jsonl", query_skel, limit=5
        ),
        "akkadian": [] if has_undec else _scan_contact_jsonl(
            CONTACT_DATA / "akkadian_lexicon.jsonl", query_skel, limit=5
        ),
        "amarna_canaanite": [] if has_undec else _scan_contact_jsonl(
            CONTACT_DATA / "amarna_canaanite.jsonl", query_skel, limit=5
        ),
        "luwian_roots": [] if has_undec else _scan_rival_roots(
            LINEAR_A_DATA / "luwian_roots.json", query_skel, limit=5
        ),
        "hurrian_roots": [] if has_undec else _scan_rival_roots(
            LINEAR_A_DATA / "hurrian_roots.json", query_skel, limit=5
        ),
        "egyptian_roots": [] if has_undec else _scan_rival_roots(
            LINEAR_A_DATA / "egyptian_roots.json", query_skel, limit=5
        ),
    }

    la_details = _lookup_la_counterpart_details(entry.get("la_counterpart"))

    dossier = {
        "token": entry["token"],
        "metadata": {
            "normalized": entry.get("normalized"),
            "unicode": entry.get("unicode"),
            "consonantal_skeleton": raw_skel,
            "intact": entry.get("intact"),
            "suppressed_in_dmic_supl_2020": bool(entry.get("suppressed_in_dmic_supl_2020")),
            "name_type": entry.get("name_type") or [],
            "name_categories": entry.get("name_categories") or [],
            "gender": entry.get("gender"),
            "sites": entry.get("sites") or [],
            "site_counts": entry.get("site_counts") or {},
            "tablet_series": entry.get("tablet_series") or [],
            "administrative_domains": entry.get("administrative_domains") or [],
            "prosopographical_slices": entry.get("prosopographical_slices") or [],
            "morphological_tags": entry.get("morphological_tags") or [],
            "scribal_hands": entry.get("scribal_hands") or [],
            "frequency": entry.get("frequency", 0),
            "source_verified_count": entry.get("source_verified_count", 0),
            "undeciphered_signs": entry.get("undeciphered_signs") or [],
            "greek_certainty": entry.get("greek_certainty"),
            "language_affiliation": entry.get("language_affiliation"),
            "affiliation_evidence": entry.get("affiliation_evidence"),
            "confidence_tier": entry.get("confidence_tier"),
            "provenance": entry.get("provenance"),
            "etymology": entry.get("etymology"),
            "compared_forms": entry.get("compared_forms") or [],
            "authority_citations": entry.get("authority_citations"),
        },
        "tablet_contexts": contexts,
        "greek_internal": {
            "lb_key": lb_key,
            "greek_candidates": entry.get("greek_candidates") or [],
            "lsj_matches": lsj_matches,
        },
        "multi_family_comparison": multi_family,
        "la_counterpart_details": la_details,
    }
    if args.emit_override:
        dossier["override_stub"] = override_stub

    if args.json:
        print(json.dumps(dossier, ensure_ascii=False, indent=2, sort_keys=True))
        return

    meta = dossier["metadata"]
    uni = f"  {meta['unicode']}" if meta.get("unicode") else ""
    print(f"=== Linear B Onomasticon Dossier: {entry['token']}{uni} ===")
    if meta.get("suppressed_in_dmic_supl_2020"):
        stgt = ((meta.get("authority_citations") or {}).get("dmic_supl_2020") or {}).get("suppressed_to")
        print(f"WARNING: Suppressed in DMic Suplemento (2020) (Suprímase el artículo -> {stgt or '—'})")
    print(
        f"Intact: {meta['intact']} | Categories: {', '.join(meta['name_categories']) or '—'} "
        f"| Types: {', '.join(meta['name_type']) or '—'} | Gender: {meta['gender'] or '—'} "
        f"| Freq: {meta['frequency']} (DAMOS-verified: {meta['source_verified_count']})"
    )
    print(
        f"Sites: {', '.join(meta['sites']) or '—'} | Series: {', '.join(meta['tablet_series']) or '—'} "
        f"| Slices: {', '.join(meta['prosopographical_slices']) or '—'}"
    )
    if meta.get("morphological_tags"):
        print(f"Morphological tags: {', '.join(meta['morphological_tags'])}")
    print(
        f"Hands: {', '.join(meta['scribal_hands']) or '—'} "
        f"| Domains: {', '.join(meta['administrative_domains']) or '—'}"
    )
    if meta["undeciphered_signs"]:
        print(f"Undeciphered signs: {', '.join(meta['undeciphered_signs'])}")
    print(
        f"Greek certainty: {meta['greek_certainty']} | Affiliation: {meta['language_affiliation']} "
        f"({meta['affiliation_evidence']}) | Tier: {meta['confidence_tier']} [{meta['provenance']}]"
    )

    etym = meta.get("etymology") or {}
    if etym.get("primary_proposal") or etym.get("meaning"):
        print("\n[Curated Etymology]")
        if etym.get("primary_proposal"):
            print(f"  Proposal: {etym['primary_proposal']}")
        if etym.get("root"):
            print(f"  Root:     {etym['root']}")
        if etym.get("meaning"):
            print(f"  Meaning:  {etym['meaning']}")
        for riv in etym.get("rivals") or []:
            print(f"  {riv}")
        if etym.get("notes"):
            print(f"  Notes:    {etym['notes']}")

    if meta["compared_forms"]:
        print("\n[Compared forms]")
        for row in meta["compared_forms"]:
            print(f"  {_comparison_label(row)}  ({row['language']}, {row['status']})")
            if reading := row.get("project_reading"):
                print(f"    Project reading [{reading['confidence']}, {reading['type']}] {reading['meaning']}")
                print(f"    {reading['source']}")
            print(f"    {row['source']} — {row['attribution']}")
            print(f"    {row['note']}")

    auth = meta.get("authority_citations") or {}
    print("\n[Authority Citations]")
    for src in ("dmic", "dmic_supl_2020", "killen_2024", "vc1956", "linearb_xyz"):
        val = auth.get(src)
        if isinstance(val, dict):
            summary_parts = [f"{k}={v}" for k, v in val.items() if v not in (None, "", [], {}, False)]
            print(f"  {src}: " + "; ".join(summary_parts[:6]))
        else:
            print(f"  {src}: none")
    if auth.get("literature"):
        print(f"  literature: {', '.join(auth['literature'])}")

    nak = auth.get("nakassis_2013")
    if isinstance(nak, dict):
        print(f"\n[Pylos Prosopography (Nakassis 2013, #{nak.get('entry_number')} p. {nak.get('page')})]")
        di = nak.get("distinct_individuals")
        di_str = f"{di['min']}/{di['max']}/{di['probable']}" if isinstance(di, dict) else "—"
        print(
            f"  Headword: {nak.get('headword')} (via {nak.get('matched_via')}) | "
            f"Certainty: {nak.get('certainty_grade')} ({nak.get('occurrence_count')} occs) | "
            f"Individuals (min/max/prob): {di_str}"
        )
        print(
            f"  Greek rendering: {nak.get('greek_rendering') or '—'} | "
            f"Roles: {', '.join(nak.get('roles') or []) or '—'}"
        )
        if nak.get("places") or nak.get("provinces"):
            print(
                f"  Places: {', '.join(nak.get('places') or []) or '—'} "
                f"| Provinces: {', '.join(nak.get('provinces') or []) or '—'}"
            )

    print(f"\n[Tablet Occurrence Contexts (showing {len(contexts)}, limit {args.contexts_limit})]")
    if contexts:
        for c in contexts:
            raw_ideos = c.get("nearest_ideograms") or []
            ideo_strs = [str(x.get("token") or x) if isinstance(x, dict) else str(x) for x in raw_ideos]
            ideos = f"  ideograms={','.join(ideo_strs)}" if ideo_strs else ""
            print(f"  {c['document_id']} .{c['line_id']} [{c['source_status']}]: {c['line_context_raw']}{ideos}")
    else:
        print("  (no occurrence rows in shipped Linear B token files)")

    print(f"\n[Greek-Internal Comparison (lb_key={lb_key or 'none'})]")
    cands = dossier["greek_internal"]["greek_candidates"]
    print(f"  DMic/V&C candidates: {', '.join(cands) if cands else '(none)'}")
    if lsj_matches:
        print(f"  LSJ exact lb_key matches ({len(lsj_matches)}):")
        for m in lsj_matches:
            pos = f" ({m['pos']})" if m.get("pos") else ""
            print(f"    {m['form']}{pos}: {m['meaning']}")
    else:
        print("  LSJ exact lb_key matches: (none)")

    print(f"\n[Multi-Family Consonantal-Skeleton Comparison (skeleton={raw_skel or 'none'} -> {query_skel or 'none'})]")
    for fam in (
        "la_onomasticon", "semitic_roots", "hebrew", "aramaic",
        "akkadian", "amarna_canaanite", "luwian_roots", "hurrian_roots", "egyptian_roots",
    ):
        hits = multi_family.get(fam) or []
        if not hits:
            print(f"  {fam}: (none)")
            continue
        print(f"  {fam} ({len(hits)}):")
        for h in hits:
            if fam == "la_onomasticon":
                print(
                    f"    [{h['match']}] {h['token']} ({h['reading'] or '—'}, {h['type']}, "
                    f"{h['affiliation']}): {h['meaning']}"
                )
            elif fam == "semitic_roots":
                print(f"    [{h['match']}] #{h['number']} {h['proto_semitic']} [{h['skeleton']}]: {h['meaning']}")
            else:
                lang = f"/{h['language']}" if h.get("language") else ""
                print(f"    [{h['match']}] {h['form']}{lang} [{h['skeleton']}]: {h['meaning']}")

    if la_details:
        print("\n[Linear A Counterpart (Read-Only Overlay)]")
        print(
            f"  Match: {la_details.get('match_type')} -> {la_details.get('la_token')} "
            f"(sites: {', '.join(la_details.get('la_sites') or []) or '—'})"
        )
        if la_details.get("stripped_tail"):
            print(f"  Stripped tail: {la_details['stripped_tail']}")
        if la_details.get("la_onomasticon_entry"):
            oe = la_details["la_onomasticon_entry"]
            print(
                f"  LA Onomasticon: {oe['token']} | type={oe['type']} | aff={oe['affiliation']} "
                f"| reading={oe['reading']} | freq={oe['frequency']}"
            )
            if oe.get("meaning"):
                print(f"    meaning: {oe['meaning']}")
        if la_details.get("la_lexicon_entry"):
            le = la_details["la_lexicon_entry"]
            print(
                f"  LA Lexicon:     {le['word']} | {le['confidence']} | layer={le['language_layer']} "
                f"| reading={le['reading']} | root={le['root']}"
            )
            if le.get("meaning"):
                print(f"    meaning: {le['meaning']}")


def _firth_1d_fit(
    target: tuple[float, ...], greek: tuple[float, ...], nongk: tuple[float, ...]
) -> tuple[float, float]:
    num = sum((t - n) * (g - n) for t, g, n in zip(target, greek, nongk))
    den = sum((g - n) ** 2 for g, n in zip(greek, nongk))
    y = max(0.0, min(1.0, num / den)) if den > 0 else 0.0
    rs = sum((y * g + (1.0 - y) * n - t) ** 2 for t, g, n in zip(target, greek, nongk))
    return round(y * 100.0, 1) + 0.0, round(rs, 1) + 0.0


def _firth_method_c_fit(target: tuple[float, ...]) -> tuple[float, float, float, float]:
    best_rs = float("inf")
    best_w = (0.0, 0.0, 1.0)
    steps = 200
    for ig in range(steps + 1):
        wg = ig / steps
        for ih in range(steps - ig + 1):
            wh = ih / steps
            wn = 1.0 - wg - wh
            rs = 0.0
            for idx in range(13):
                diff = wg * FIRTH_GREEK[idx] + wh * FIRTH_LA_HT[idx] + wn * FIRTH_LA_NON_HT[idx] - target[idx]
                rs += diff * diff
            if rs < best_rs:
                best_rs = rs
                best_w = (wg, wh, wn)
    return (
        round(best_w[0] * 100.0, 1) + 0.0,
        round(best_w[1] * 100.0, 1) + 0.0,
        round(best_w[2] * 100.0, 1) + 0.0,
        round(best_rs, 1) + 0.0,
    )


def _firth_analyze_tokens(tokens: list[str]) -> dict:
    bucket_counts: Counter[str] = Counter()
    init_vowels: Counter[str] = Counter()
    n_words = 0
    n_signs = 0
    n_undec_skipped = 0

    for tok in tokens:
        clean = normalize_lb_token(tok)
        left_damaged = clean.startswith(("]", "-"))
        stripped = re.sub(r"[\[\]]", "", clean)
        parts = [p for p in stripped.split("-") if p]
        if not parts:
            continue
        n_words += 1
        first = parts[0]
        if not left_damaged and _FIRTH_SYL_BUCKET.get(first) == "vowel":
            vkey = "a" if first in ("a", "a2", "a3", "au") else first
            init_vowels[vkey] += 1
        for p in parts:
            if p.startswith("*"):
                n_undec_skipped += 1
                continue
            b = _FIRTH_SYL_BUCKET.get(p)
            if b:
                bucket_counts[b] += 1
                n_signs += 1

    if n_signs == 0:
        return {
            "n_names": n_words,
            "n_signs": 0,
            "n_undeciphered_skipped": n_undec_skipped,
            "low_sample_warning": True,
            "method_a": None,
            "method_b": None,
            "method_c": None,
            "free_vowel_pct": 0.0,
            "initial_vowel_pct": 0.0,
            "initial_a_pct": 0.0,
            "initial_vowels": {},
            "bucket_pcts": {},
        }

    pcts = tuple(bucket_counts[b] * 100.0 / n_signs for b in FIRTH_BUCKETS)
    a_gk, a_rs = _firth_1d_fit(pcts, FIRTH_GREEK, FIRTH_LA_DUHOUX)
    b_gk, b_rs = _firth_1d_fit(pcts, FIRTH_GREEK, FIRTH_ILIEVSKI_NONGK)
    c_gk, c_ht, c_nht, c_rs = _firth_method_c_fit(pcts)
    init_total = sum(init_vowels.values())
    return {
        "n_names": n_words,
        "n_signs": n_signs,
        "n_undeciphered_skipped": n_undec_skipped,
        "low_sample_warning": n_signs < 150,
        "method_a": {"greek_pct": a_gk, "non_greek_pct": round(100.0 - a_gk, 1), "residual_sum": a_rs},
        "method_b": {"greek_pct": b_gk, "non_greek_pct": round(100.0 - b_gk, 1), "residual_sum": b_rs},
        "method_c": {"greek_pct": c_gk, "ht_la_pct": c_ht, "non_ht_la_pct": c_nht, "residual_sum": c_rs},
        "free_vowel_pct": round(pcts[0], 2),
        "initial_vowel_pct": round(init_total * 100.0 / n_words, 1) if n_words else 0.0,
        "initial_a_pct": round(init_vowels.get("a", 0) * 100.0 / n_words, 1) if n_words else 0.0,
        "initial_vowels": {v: round(init_vowels.get(v, 0) * 100.0 / n_words, 1) for v in ("a", "e", "i", "o", "u")},
        "bucket_pcts": {b: round(v, 2) for b, v in zip(FIRTH_BUCKETS, pcts)},
    }


def _collect_kn_d_doc_tokens(pn_tokens: set[str], all_wilson_tns: set[str]) -> dict[str, set[str]]:
    doc_tokens: dict[str, set[str]] = {}
    if CONTEXT_TOKEN_OCCURRENCES.exists():
        with CONTEXT_TOKEN_OCCURRENCES.open(encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                r = json.loads(line)
                doc_id = r.get("document_id") or ""
                if not doc_id.startswith("KN "):
                    continue
                ser = re.sub(r"\([^)]*\)", "", str(r.get("series") or "")).strip()
                if not ser.startswith("D"):
                    continue
                tok = normalize_lb_token(r.get("token_normalized") or r.get("token_raw") or "")
                if tok in pn_tokens or tok in all_wilson_tns:
                    doc_tokens.setdefault(doc_id, set()).add(tok)
        return doc_tokens

    token_path = require(LINEAR_B_TOKENS, "linear_b_tokens.jsonl")
    with token_path.open(encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            r = json.loads(line)
            doc_id = r.get("document_id") or ""
            if not re.match(r"^KN\s+D[a-z]?(?:\(\d+\))?\s", doc_id):
                continue
            tok = normalize_lb_token(r.get("token_normalized") or "")
            if tok and (tok in pn_tokens or tok in all_wilson_tns):
                doc_tokens.setdefault(doc_id, set()).add(tok)
    return doc_tokens


def cmd_onomasticon_firth(args: argparse.Namespace) -> None:
    data = load_onomasticon()
    all_entries = data.get("entries") or []

    if args.kn_regions:
        all_wilson_tns = set().union(*(tns for _, tns in WILSON_KN_GROUPS.values()))
        pn_tokens = {
            e["token"]
            for e in all_entries
            if e.get("intact")
            and not e.get("suppressed_in_dmic_supl_2020")
            and "KN" in (e.get("sites") or [])
            and "personal_name" in (e.get("name_categories") or [])
            and e["token"] not in all_wilson_tns
            and (args.include_collectors or "kn_collectors" not in (e.get("prosopographical_slices") or []))
        }
        doc_tokens = _collect_kn_d_doc_tokens(pn_tokens, all_wilson_tns)

        group_names: dict[str, set[str]] = {gk: set() for gk in WILSON_KN_GROUPS}
        group_docs: dict[str, int] = {gk: 0 for gk in WILSON_KN_GROUPS}
        for toks in doc_tokens.values():
            pns_in_doc = toks & pn_tokens
            if not pns_in_doc:
                continue
            for gk, (_label, tns) in WILSON_KN_GROUPS.items():
                if toks & tns:
                    group_docs[gk] += 1
                    group_names[gk].update(pns_in_doc)

        name_group_membership: Counter[str] = Counter()
        for gk in ("group_i", "group_ii", "group_iii", "group_iv", "group_v"):
            for n in group_names[gk]:
                name_group_membership[n] += 1
        multi_region = sorted(n for n, c in name_group_membership.items() if c > 1)

        out = {
            "reference": "Firth (2016, Minos 39: 379-400) Wilson (1977) KN D-series regional breakdown",
            "multi_region_names_count": len(multi_region),
            "multi_region_sample": multi_region[:15],
            "groups": {},
        }
        for gk, (label, _tns) in WILSON_KN_GROUPS.items():
            res = _firth_analyze_tokens(sorted(group_names[gk]))
            res["label"] = label
            res["d_series_docs"] = group_docs[gk]
            out["groups"][gk] = res

        if args.json:
            print(json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True))
            return

        print("=== Firth (2016) Regional Cretan Profile: Knossos D-Series by Wilson (1977) Group ===")
        print(f"Multi-region / transhumant KN D-series personal names: {len(multi_region)} (Civitillo 2025 fn. 64)")
        headers = [
            "group", "docs", "names", "signs",
            "MethA%Gk(RS)", "MethB%Gk(RS)", "MethC Gk/HT/nonHT(RS)", "freeV%", "init_a%",
        ]
        rows = []
        for gk, (label, _tns) in WILSON_KN_GROUPS.items():
            r = out["groups"][gk]
            if r["n_signs"] == 0:
                rows.append([label, str(r["d_series_docs"]), str(r["n_names"]), "0", "—", "—", "—", "—", "—"])
                continue
            ma = r["method_a"]
            mb = r["method_b"]
            mc = r["method_c"]
            warn = "*" if r["low_sample_warning"] else ""
            rows.append([
                label,
                str(r["d_series_docs"]),
                str(r["n_names"]),
                f"{r['n_signs']}{warn}",
                f"{ma['greek_pct']}% ({ma['residual_sum']})",
                f"{mb['greek_pct']}% ({mb['residual_sum']})",
                f"{mc['greek_pct']}/{mc['ht_la_pct']}/{mc['non_ht_la_pct']} ({mc['residual_sum']})",
                f"{r['free_vowel_pct']}%",
                f"{r['initial_a_pct']}%",
            ])
        _print_table(headers, rows, max_width=40)
        print(
            "\n* Warning: n_signs < 150. Firth (2016) Table 13a/16 benchmarks: "
            "Group I freeV 10.2% / II 15.9% / III 10.7%; LA HT init a- 7.2% vs non-HT 23.7%."
        )
        return

    entries = list(all_entries)
    if not args.include_fragmentary:
        entries = [e for e in entries if e.get("intact") and not e.get("suppressed_in_dmic_supl_2020")]
    if args.site:
        ws = args.site.strip().upper()
        entries = [e for e in entries if ws in {s.upper() for s in (e.get("sites") or [])}]
    if args.series:
        et, bt = _expand_series_query(args.series)
        entries = [e for e in entries if _series_matches(e.get("tablet_series") or [], et, bt)]
    if args.slice:
        wsl = args.slice.strip().lower()
        entries = [e for e in entries if wsl in {sl.lower() for sl in (e.get("prosopographical_slices") or [])}]
    if args.name_type:
        wnt = args.name_type.strip().lower()
        entries = [e for e in entries if wnt in {nt.lower() for nt in (e.get("name_type") or [])}]
    if args.category:
        wc = _resolve_category(args.category)
        entries = [e for e in entries if wc in {nc.lower() for nc in (e.get("name_categories") or [])}]
    if args.greek_certainty:
        wgc = args.greek_certainty.strip().lower()
        entries = [e for e in entries if (e.get("greek_certainty") or "").lower() == wgc]
    if args.morph_tag:
        wm = args.morph_tag.strip().lower()
        entries = [
            e for e in entries
            if (
                bool(e.get("morphological_tags"))
                if wm == "any"
                else wm in {m.lower() for m in (e.get("morphological_tags") or [])}
            )
        ]

    res = _firth_analyze_tokens([e["token"] for e in entries])
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2, sort_keys=True))
        return

    print(
        f"=== Firth (2016) Sign-Frequency Greekness Diagnostic ({res['n_names']} names, "
        f"{res['n_signs']} deciphered signs; {res['n_undeciphered_skipped']} undeciphered skipped) ==="
    )
    if res["low_sample_warning"]:
        print("  WARNING: Sample < 150 signs; residual sums are noisy at small N (Firth 2016:382).")
    if res["n_signs"] == 0:
        print("  (no signs to analyze)")
        return
    ma, mb, mc = res["method_a"], res["method_b"], res["method_c"]
    print(
        f"  Method A (vs. Duhoux LA):            {ma['greek_pct']}% Greek / "
        f"{ma['non_greek_pct']}% non-Greek (RS = {ma['residual_sum']})"
    )
    print(
        f"  Method B (vs. Ilievski non-Gk, rec): {mb['greek_pct']}% Greek / "
        f"{mb['non_greek_pct']}% non-Greek (RS = {mb['residual_sum']})"
    )
    print(
        f"  Method C (3-way Gk / HT / non-HT):   {mc['greek_pct']}% Greek | "
        f"{mc['ht_la_pct']}% HT-LA | {mc['non_ht_la_pct']}% non-HT-LA (RS = {mc['residual_sum']})"
    )
    iv = res["initial_vowels"]
    print(
        f"  Free vowels: {res['free_vowel_pct']}% | Initial vowels: {res['initial_vowel_pct']}% "
        f"(a-={iv['a']}%, e-={iv['e']}%, i-={iv['i']}%, o-={iv['o']}%, u-={iv['u']}%)"
    )
    print("  13-bucket %: " + ", ".join(f"{b}={res['bucket_pcts'][b]}" for b in FIRTH_BUCKETS))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("status", help="Show corpus manifest and counts").set_defaults(func=cmd_status)
    sub.add_parser("source-status", help="Show contextual layer source and install status").set_defaults(func=cmd_source_status)

    p = sub.add_parser("search", help="Search tokens/transliteration text")
    p.add_argument("query")
    p.add_argument("--limit", type=int, default=25)
    p.add_argument("--context-tokens", type=int, default=80)
    p.add_argument("--max-chars", type=int, default=500)
    p.set_defaults(func=cmd_search)

    p = sub.add_parser("document", help="Show one document by LiBER id, contextual source id, or document label")
    p.add_argument("document")
    p.add_argument("--json", action="store_true", help="Accepted for compatibility; output is always JSON")
    p.set_defaults(func=cmd_document)

    p = sub.add_parser("ideogram", help="Search token windows around an ideogram/logogram string")
    p.add_argument("query")
    p.add_argument("--window", type=int, default=5)
    p.add_argument("--limit", type=int, default=50)
    p.add_argument("--contexts", action="store_true", help="Use installed contextual ideogram occurrence layer")
    p.set_defaults(func=cmd_ideogram)

    p = sub.add_parser("token", help="Query installed contextual token occurrence layer")
    p.add_argument("query")
    p.add_argument("--contexts", action="store_true", help="Return occurrence rows, not just index summaries")
    p.add_argument("--related", action="store_true", help="Include normalized forms containing or contained by the query")
    p.add_argument("--limit", type=int, default=25)
    p.set_defaults(func=cmd_token)

    p = sub.add_parser("domain", help="Summarize contextual occurrences by administrative domain")
    p.add_argument("domain")
    p.add_argument("--json", action="store_true", help="Accepted for compatibility; output is always JSON")
    p.add_argument("--limit", type=int, default=25)
    p.set_defaults(func=cmd_domain)

    p = sub.add_parser("tokens", help="List most common tokens")
    p.add_argument("--limit", type=int, default=100)
    p.set_defaults(func=cmd_tokens)

    p = sub.add_parser("onomasticon", help="Query and summarize the Linear B onomasticon")
    p.add_argument("--token", help="Exact or substring match on token / normalized")
    p.add_argument(
        "--compared-form",
        nargs="?",
        const="",
        metavar="FORM",
        help="Names with curated comparisons, optionally matching an exact form (NFC) or project reading",
    )
    p.add_argument("--site", help="Filter by site code (e.g., KN, PY, TH, MY)")
    p.add_argument("--series", help="Filter by tablet series (supports ranges like Da-Dg and strips parentheticals)")
    p.add_argument(
        "--slice",
        help="Filter by prosopographical slice (kn_rct, kn_da_dg, kn_ap, kn_ak, kn_collectors, kn_d_dual_role, py_*)",
    )
    p.add_argument("--name-type", help="Filter by Mycenological name_type (MN, WN, PN, TN, ethn, DN, patronymic, oxen)")
    p.add_argument(
        "--category", "--type", dest="category",
        help="Filter by category (personal_name, place_name/toponym, theonym, ethnonym, patronymic, ox_name)",
    )
    p.add_argument(
        "--gender", choices=("male", "female", "mixed", "unspecified", "none"), help="Filter personal-name gender"
    )
    p.add_argument(
        "--role", help="Filter by Nakassis (2013) Pylos prosopographical role (e.g., any, smith, herder, collector)"
    )
    p.add_argument(
        "--exclude-suppressed", action="store_true", help="Exclude entries flagged suppressed_in_dmic_supl_2020"
    )
    p.add_argument("--affiliation", help="Filter by language_affiliation")
    p.add_argument(
        "--greek-certainty", choices=("unhedged", "hedged", "footnote_only", "none"), help="Filter by greek_certainty"
    )
    p.add_argument(
        "--la-overlap", nargs="?", const="any", default=None,
        choices=("any", "exact", "exact_lexicon", "stem_variant"),
        help="Filter by Linear A counterpart match type (flag-only defaults to 'any')",
    )
    p.add_argument("--undeciphered", action="store_true", help="Filter entries containing undeciphered signs")
    p.add_argument("--hand", help="Filter by scribal hand (e.g., H103)")
    p.add_argument(
        "--dmic-tag",
        choices=("any", "anatolian", "pre_greek_minoan", "semitic", "egyptian", "cypriot", "hurrian"),
        help="Filter by DMic I-II or DMic Supl. 2020 full-text non-Greek family tag",
    )
    p.add_argument(
        "--morph-tag",
        help="Filter by morphological tag (e.g., any, pre_greek_to_anthroponym, graeco_anatolian_interchange)",
    )
    p.add_argument("--intact-only", action="store_true", help="Keep only intact entries")
    p.add_argument("--stats", action="store_true", help="Print summary breakdown (full or filtered subset)")
    p.add_argument("--limit", type=int, default=50, help="Max rows to show (default: 50)")
    p.add_argument("--json", action="store_true", help="Output JSON")
    p.set_defaults(func=cmd_onomasticon)

    p = sub.add_parser("onomasticon-analyze", help="Comparative etymology dossier for a Linear B onomasticon token")
    p.add_argument("token", help="Linear B token (case-insensitive, subscript-normalized)")
    p.add_argument(
        "--contexts-limit", type=int, default=5, help="Max tablet occurrence contexts to display (default: 5)"
    )
    p.add_argument("--emit-override", action="store_true", help="Emit a ready-to-edit JSON override stub")
    p.add_argument("--json", action="store_true", help="Output machine-readable JSON")
    p.set_defaults(func=cmd_onomasticon_analyze)

    p = sub.add_parser(
        "onomasticon-firth", help="Firth (2016) 13-bucket Greekness & Cretan regional free-vowel diagnostic"
    )
    p.add_argument("--site", help="Filter by site code (e.g., KN, PY, TH, MY)")
    p.add_argument("--series", help="Filter by tablet series (e.g., Da-Dg, Ap)")
    p.add_argument("--slice", help="Filter by prosopographical slice (e.g., kn_da_dg, kn_ap, kn_rct, kn_collectors)")
    p.add_argument("--name-type", help="Filter by Mycenological name_type (MN, WN, PN, TN, etc.)")
    p.add_argument(
        "--category", "--type", dest="category", help="Filter by category (personal_name, place_name, theonym, etc.)"
    )
    p.add_argument(
        "--greek-certainty", choices=("unhedged", "hedged", "footnote_only", "none"), help="Filter by greek_certainty"
    )
    p.add_argument("--morph-tag", help="Filter by morphological tag")
    p.add_argument(
        "--include-fragmentary", action="store_true", help="Include fragmentary and DMic Supl. suppressed entries"
    )
    p.add_argument("--include-collectors", action="store_true", help="Include kn_collectors in --kn-regions")
    p.add_argument(
        "--kn-regions",
        action="store_true",
        help="Compare Knossos D-series personal names across Wilson (1977) Groups I-V",
    )
    p.add_argument("--json", action="store_true", help="Output JSON")
    p.set_defaults(func=cmd_onomasticon_firth)

    args = parser.parse_args()
    try:
        args.func(args)
    except NotInCheckout as e:
        print(f"stopped: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
