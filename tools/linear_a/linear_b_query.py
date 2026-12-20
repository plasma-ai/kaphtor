#!/usr/bin/env python3
"""Query the Linear B inscription corpus (DAMOS / LiBER), tokens, and firewalled onomasticon.

Document resolution priority:
1. Optional installed contextual layer in data/linear-a/linear_b_document_contexts.json.
2. Shipped DAMOS corpus in data/share-alike/linear-b/linear_b_documents.jsonl (5,932 docs, CC BY-NC-SA 4.0).
3. Optional LiBER staging JSONL via LINEAR_B_CORPUS_DIR or data/linear-a/linear_b_corpus/.
4. Shipped PY/KN syllabic tokens in data/share-alike/linear-b/linear_b_tokens.jsonl (reconstructed per tablet).

The onomasticon commands (onomasticon, onomasticon-analyze, onomasticon-firth) read
data/share-alike/linear-b/linear_b_onomasticon.json: Mycenaean proper names with their sites, hands, affiliation,
compared forms and Linear A counterparts, and Firth's (2016) sign-frequency Greekness diagnostic.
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
HAND_OVERLAY = DATA_DIR / "linear_b_scribal_hand_overlay.json"
ONOMASTICON = LINEAR_B_DATA / "linear_b_onomasticon.json"
LINEAR_B_DOCUMENTS = LINEAR_B_DATA / "linear_b_documents.jsonl"
LINEAR_B_TOKENS = LINEAR_B_DATA / "linear_b_tokens.jsonl"
LA_ONOMASTICON = LINEAR_A_DATA / "onomasticon.json"
LA_LEXICON = LINEAR_A_DATA / "lexicon.json"
SEMITIC_ROOTS = SEMITIC_ROOTS_DATA / "semitic_roots.json"
LSJ_KEYS = SHARE_ALIKE / "greek" / "lsj_lb_keys.jsonl"
LSJ_GLOSSES = SHARE_ALIKE / "greek" / "lsj_glosses.jsonl"

_SUBSCRIPT_TRANS = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")
_SITE_CODE_TO_NAME: dict[str, str] = {
    "KN": "Knossos",
    "PY": "Pylos",
    "TH": "Thebes",
    "MY": "Mycenae",
    "TI": "Tiryns",
    "KH": "Khania",
    "ARM": "Armenoi",
    "DI": "Dimini",
    "DIM": "Dimini",
    "EL": "Eleusis",
    "GLA": "Gla",
    "IK": "Iklaina",
    "MA": "Malia",
    "MI": "Midea",
    "OR": "Orchomenos",
    "PR": "Prinias",
    "PRI": "Prinias",
    "SI": "Sissi",
    "VOL": "Volos",
    "HV": "Hagios Vasileios",
    "AV": "Hagios Vasileios",
    "ME": "Medeon",
    "KR": "Kreusis",
    "MAM": "Mamelouko",
    "SID": "Sidon",
}
_SITE_NAME_TO_CODE: dict[str, str] = {v.lower(): k for k, v in _SITE_CODE_TO_NAME.items()}
_SITE_NAME_TO_CODE.update({"dimini": "DIM", "ayios vasileios": "HV", "hagios vasileios": "HV", "chania": "KH"})
_VERIFIED_STATUS_PREFIXES = ("DAMOS_CANONICAL", "DAMOS_VERIFIED", "PTT3_VERIFIED", "ARIADNE_VERIFIED")
_SEPARATORS = {
    "", ",", ".", ":", ";", "|", "/", "//", "[", "]", "vac.", "vacat", "inf.", "mut.", "sup.", "deest", "×",
}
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


def _find_corpus_dir_optional() -> Path | None:
    for path in DEFAULT_DIRS:
        if path and (path / "liber_linear_b_documents.jsonl").exists():
            return path
    return None


def corpus_dir() -> Path:
    root = _find_corpus_dir_optional()
    if root is not None:
        return root
    searched = [str(p) for p in DEFAULT_DIRS if p]
    raise NotInCheckout(f"liber_linear_b_documents.jsonl is not in this checkout (looked in {', '.join(searched)})")


def load_docs() -> Iterable[dict]:
    path = corpus_dir() / "liber_linear_b_documents.jsonl"
    with path.open(encoding="utf-8") as f:
        for line in f:
            if line.strip():
                yield json.loads(line)


def load_manifest() -> dict:
    root = _find_corpus_dir_optional()
    if root is not None:
        path = root / "liber_linear_b_manifest.json"
        if path.exists():
            return json.loads(path.read_text(encoding="utf-8"))
        docs = list(load_docs())
        return {
            "status": "partial_no_manifest",
            "document_records": len(docs),
            "documents_with_extracted_text": sum(1 for d in docs if d.get("tokens")),
            "extracted_token_count": sum(len(d.get("tokens", [])) for d in docs),
        }
    return {}


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", str(s or "")).strip()


def _strip_combining(s: str) -> str:
    decomposed = unicodedata.normalize("NFD", s)
    return unicodedata.normalize("NFC", "".join(ch for ch in decomposed if unicodedata.category(ch) != "Mn"))


def _clean_ideogram_text(s: str) -> str:
    return _strip_combining(str(s or "").translate(_SUBSCRIPT_TRANS)).upper()


def _is_ideogram_token(s: str) -> bool:
    plain = _strip_combining(str(s or "").translate(_SUBSCRIPT_TRANS))
    return bool(re.search(r"[A-Z]{2,}", plain))


def _compile_regex(pattern: str) -> re.Pattern:
    try:
        return re.compile(pattern, re.IGNORECASE)
    except re.error as exc:
        raise SystemExit(f"Invalid regex {pattern!r}: {exc}") from exc


def token_key(s: str) -> str:
    return _strip_combining(norm(s).translate(_SUBSCRIPT_TRANS)).lower()


def _strip_editorial_edges(s: str) -> str:
    return re.sub(
        r"^[\[\]\(\)\u2e24\u2e25\u231e\u231f\u27e6\u27e7'\"`·•\s]+|[\[\]\(\)\u2e24\u2e25\u231e\u231f\u27e6\u27e7'\"`·•\s]+$",
        "",
        s,
    )


def _is_verified_status(status: str | None) -> bool:
    s = str(status or "").upper()
    return any(s.startswith(p) for p in _VERIFIED_STATUS_PREFIXES)


def _doc_site_code(doc_id: str, site_name: str = "") -> str:
    m = re.match(r"^([A-Za-z]+)\b", str(doc_id or "").strip())
    if m:
        code = m.group(1).upper()
        if code in _SITE_CODE_TO_NAME:
            return code
    low = str(site_name or "").strip().lower()
    if low in _SITE_NAME_TO_CODE:
        return _SITE_NAME_TO_CODE[low]
    return m.group(1).upper() if m else ""


def _site_matches(query: str, *, site: str = "", doc_id: str = "") -> bool:
    q = query.strip()
    if not q:
        return True
    q_up = q.upper()
    q_low = q.lower()
    code = _doc_site_code(doc_id, site)
    full = (site or _SITE_CODE_TO_NAME.get(code, "")).lower()
    canon_code = _SITE_NAME_TO_CODE.get(full, code)
    canon_doc = _SITE_CODE_TO_NAME.get(canon_code, "").lower() or full
    if q_up in _SITE_CODE_TO_NAME:
        wanted_name = _SITE_CODE_TO_NAME[q_up].lower()
        return code == q_up or canon_doc == wanted_name or full == wanted_name or wanted_name in full
    if q_low in _SITE_NAME_TO_CODE:
        wanted_code = _SITE_NAME_TO_CODE[q_low]
        wanted_name = _SITE_CODE_TO_NAME.get(wanted_code, q_low).lower()
        return code == wanted_code or canon_doc == wanted_name or q_low in full
    return q_low in full or q_up == code or str(doc_id or "").upper().startswith(f"{q_up} ")


def _doc_all_tokens(doc: dict) -> list[str]:
    if "tokens" in doc and isinstance(doc["tokens"], list):
        return doc["tokens"]
    out: list[str] = []
    for line in doc.get("lines") or []:
        out.extend(line.get("tokens") or [])
    return out


def _doc_all_tokens_normalized(doc: dict) -> list[str]:
    out: list[str] = []
    for line in doc.get("lines") or []:
        toks = line.get("tokens_normalized") or line.get("tokens") or []
        out.extend(toks)
    if not out and isinstance(doc.get("tokens"), list):
        out = [token_key(t) for t in doc["tokens"]]
    return out


def _doc_transliteration(doc: dict) -> str:
    if doc.get("transliteration"):
        return str(doc["transliteration"])
    lines = doc.get("lines") or []
    parts = [str(ln.get("line_context_raw") or ln.get("text") or " ".join(ln.get("tokens") or [])) for ln in lines]
    return "\n".join(p for p in parts if p)


def _natural_sort_key(text: str) -> list:
    return [int(p) if p.isdigit() else p.lower() for p in re.split(r"(\d+)", str(text or ""))]


def _normalize_doc_keys(label: str) -> tuple[str, str, str]:
    raw = norm(label).lower()
    cleaned = (
        raw.replace("$", "")
        .replace("(-)", "")
        .replace("‹", "")
        .replace("›", "")
        .replace("<", "")
        .replace(">", "")
    )
    compact = re.sub(r"\s+", "", cleaned)
    primary = re.split(r"\[\+\]|\+", cleaned, maxsplit=1)[0].strip()
    primary_compact = re.sub(r"\s+", "", primary)
    base_primary = re.sub(r"\([^)]*\)", "", primary)
    base_compact = re.sub(r"\s+", "", base_primary)
    return compact, primary_compact, base_compact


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


def load_hand_overlay() -> dict[str, dict]:
    raw = load_json(HAND_OVERLAY, {})
    return raw if isinstance(raw, dict) else {}


def _doc_hand_info(doc: dict, hand_overlay: dict[str, dict]) -> dict | None:
    doc_id = doc.get("document_id") or ""
    rec = hand_overlay.get(doc_id)
    if isinstance(rec, dict) and (rec.get("hand") or rec.get("raw_scribe")):
        return rec
    if doc.get("hand") or doc.get("scribe"):
        raw = str(doc.get("scribe") or doc.get("hand") or "").strip()
        if raw and raw not in ("—", "-"):
            hand = doc.get("hand")
            if not hand:
                clean = raw.replace("?", "").strip()
                hand = f"H{clean}" if clean and clean[0].isdigit() else clean
            return {
                "hand": hand,
                "raw_scribe": raw,
                "confidence": "uncertain" if doc.get("hand_doubt") or "?" in raw else "high",
                "hand_source": "DAMOS" if doc.get("source_status") == "DAMOS_CANONICAL" else "corpus_scribe_field",
            }
    return None


def _hand_labels(ho: dict | None) -> list[str]:
    if not isinstance(ho, dict):
        return []
    val = ho.get("hand")
    if isinstance(val, list):
        return [str(x).strip() for x in val if str(x).strip()]
    if val:
        return [str(val).strip()]
    return []


def _hand_display(ho: dict | None) -> str | None:
    labs = _hand_labels(ho)
    return ", ".join(labs) if labs else None


def _hand_query_matches(hand_val: str | list[str] | None, query: str) -> bool:
    if not hand_val:
        return False
    vals = [str(x) for x in hand_val] if isinstance(hand_val, list) else [str(hand_val)]
    q = re.sub(r"^hand\s+", "", query.strip().lower()).strip()
    alts = {q}
    if q.isdigit():
        alts.add(f"h{q}")
    elif q.startswith("h") and len(q) > 1 and q[1].isdigit():
        alts.add(q[1:])
    elif q and q[0].isdigit():
        alts.add(f"h{q}")
    for v in vals:
        h = v.strip().lower()
        if any(h == a or h.startswith((f"{a}-", f"{a} ")) for a in alts):
            return True
    return False


def _docs_from_shipped_tokens(path: Path) -> list[dict]:
    """Reconstruct per-tablet line views from shipped linear_b_tokens.jsonl (PY+KN syllabic fallback)."""
    by_doc: dict[str, dict] = {}
    doc_order: list[str] = []
    for row in iter_jsonl(path):
        doc_id = row.get("document_id") or ""
        if not doc_id:
            continue
        if doc_id not in by_doc:
            doc_order.append(doc_id)
            sc = _doc_site_code(doc_id)
            m = re.match(r"^[A-Za-z]+\s+\$?([A-Za-z]+(?:\([^)]*\))?)\s+(\S+)", doc_id)
            by_doc[doc_id] = {
                "document_id": doc_id,
                "site_code": sc,
                "site": _SITE_CODE_TO_NAME.get(sc, sc),
                "series": m.group(1) if m else "",
                "tablet_number": m.group(2) if m else "",
                "source_status": row.get("source_status") or "UNKNOWN",
                "partial_layer": "syllabic_only_py_kn",
                "_lines": {},
                "_line_order": [],
            }
        rec = by_doc[doc_id]
        lid = str(row.get("line_id") or "1")
        if lid not in rec["_lines"]:
            rec["_line_order"].append(lid)
            rec["_lines"][lid] = []
        tok = str(row.get("token_normalized") or "").strip()
        if tok:
            rec["_lines"][lid].append(tok)
    docs = []
    for doc_id in doc_order:
        rec = by_doc[doc_id]
        lines = []
        all_toks = []
        for lid in rec["_line_order"]:
            toks = rec["_lines"][lid]
            lines.append({
                "line_id": lid,
                "line_context_raw": " ".join(toks),
                "tokens": toks,
                "tokens_normalized": [token_key(t) for t in toks],
            })
            all_toks.extend(toks)
        rec["lines"] = lines
        rec["tokens"] = all_toks
        rec["transliteration"] = "\n".join(f".{ln['line_id']} {ln['line_context_raw']}" for ln in lines if ln["line_context_raw"])
        del rec["_lines"]
        del rec["_line_order"]
        docs.append(rec)
    return docs


def load_all_documents() -> tuple[list[dict], str]:
    """Load the best available Linear B document corpus (contextual -> shipped DAMOS -> LiBER -> shipped tokens)."""
    if CONTEXT_DOCUMENTS.exists():
        docs = load_json(CONTEXT_DOCUMENTS, [])
        if isinstance(docs, list) and docs:
            return docs, "contextual_damos_ptt3"
    if LINEAR_B_DOCUMENTS.exists():
        docs = list(iter_jsonl(LINEAR_B_DOCUMENTS))
        if docs:
            return docs, "damos_shipped"
    if _find_corpus_dir_optional() is not None:
        docs = []
        for d in load_docs():
            raw_lines = d.get("lines") or []
            lines = [
                {
                    "line_id": str(ln.get("line_index", idx + 1)),
                    "line_context_raw": ln.get("text") or " ".join(ln.get("tokens") or []),
                    "tokens": ln.get("tokens") or [],
                    "tokens_normalized": [token_key(t) for t in (ln.get("tokens") or [])],
                }
                for idx, ln in enumerate(raw_lines)
            ]
            docs.append({
                "document_id": d.get("document") or "",
                "source_record_id": str(d.get("id") or ""),
                "site": d.get("site") or "",
                "series": d.get("series") or "",
                "tablet_number": str(d.get("document_numbers") or ""),
                "findspot": d.get("findspot") or "",
                "period": d.get("chronology") or "",
                "scribe": d.get("scribe") or "",
                "source_status": "LIBER_UNVERIFIED",
                "source_system": "LiBER",
                "source_urls": [d["source_url"]] if d.get("source_url") else [],
                "lines": lines,
                "tokens": d.get("tokens") or [],
                "transliteration": d.get("transliteration") or "",
            })
        return docs, "liber_staging"
    if LINEAR_B_TOKENS.exists():
        docs = _docs_from_shipped_tokens(LINEAR_B_TOKENS)
        if docs:
            return docs, "shipped_tokens_py_kn"
    raise NotInCheckout(
        f"linear_b_documents.jsonl is not in this checkout (looked for {LINEAR_B_DOCUMENTS} and {LINEAR_B_TOKENS})"
    )


def resolve_documents(query: str, docs: list[dict]) -> list[dict]:
    """Resolve a Linear B tablet ID across exact, compact, join-stripped, and subseries-stripped forms."""
    q_raw = norm(query).lower()
    if not q_raw:
        return []
    q_compact, q_primary, q_base = _normalize_doc_keys(query)
    allow_base = "(" not in q_primary

    exact_hits: list[dict] = []
    compact_hits: list[dict] = []
    primary_hits: list[dict] = []
    base_hits: list[dict] = []
    number_hits: list[dict] = []

    for d in docs:
        doc_id = str(d.get("document_id") or "")
        damos_id = str(d.get("damos_id") or "")
        damos_short = str(d.get("damos_heading_short") or "")
        src_id = str(d.get("source_record_id") or "")
        tab_no = str(d.get("tablet_number") or "")
        if q_raw in {doc_id.lower(), damos_id.lower(), damos_short.lower(), src_id.lower()}:
            exact_hits.append(d)
            continue
        best_tier: int | None = None
        for cand in (doc_id, damos_short, damos_id):
            if not cand:
                continue
            c_compact, c_primary, c_base = _normalize_doc_keys(cand)
            if q_compact == c_compact:
                best_tier = 0
                break
            if q_primary == c_primary:
                best_tier = min(best_tier, 1) if best_tier is not None else 1
            elif allow_base and q_base == c_base:
                best_tier = min(best_tier, 2) if best_tier is not None else 2
        if best_tier == 0:
            compact_hits.append(d)
        elif best_tier == 1:
            primary_hits.append(d)
        elif best_tier == 2:
            base_hits.append(d)
        elif q_raw == tab_no.lower():
            number_hits.append(d)

    for bucket in (exact_hits, compact_hits, primary_hits, base_hits, number_hits):
        if bucket:
            return sorted(
                bucket,
                key=lambda x: (len(str(x.get("document_id") or "")), _natural_sort_key(x.get("document_id") or "")),
            )
    return []


def _summarize_doc_verification(docs: list[dict]) -> dict:
    counts = Counter(str(d.get("source_status") or "UNKNOWN") for d in docs)
    total = len(docs)
    verified = sum(v for k, v in counts.items() if _is_verified_status(k))
    label = "DAMOS_VERIFIED" if verified > 0 else "DAMOS_NOT_YET_VERIFIED"
    return {
        "status": label,
        "verified_documents": verified,
        "total_documents": total,
        "verified_pct": round(100.0 * verified / total, 1) if total else 0.0,
        "counts": dict(counts.most_common()),
    }


def contextual_layer_status() -> dict:
    files = {
        "damos_documents": LINEAR_B_DOCUMENTS,
        "shipped_tokens": LINEAR_B_TOKENS,
        "onomasticon": ONOMASTICON,
        "documents": CONTEXT_DOCUMENTS,
        "token_occurrences": CONTEXT_TOKEN_OCCURRENCES,
        "token_index": CONTEXT_TOKEN_INDEX,
        "ideogram_occurrences": CONTEXT_IDEOGRAM_OCCURRENCES,
        "domain_model": CONTEXT_DOMAIN_MODEL,
    }
    status: dict = {
        "available": LINEAR_B_DOCUMENTS.exists() or all(
            files[k].exists() for k in ("documents", "token_occurrences", "token_index", "ideogram_occurrences")
        ),
        "files": {key: {"path": str(path), "exists": path.exists()} for key, path in files.items()},
        "source_status": "DAMOS_CANONICAL" if LINEAR_B_DOCUMENTS.exists() else "DAMOS_NOT_YET_VERIFIED",
        "source_system": "DAMOS canonical corpus (CC BY-NC-SA 4.0)" if LINEAR_B_DOCUMENTS.exists() else "LiBER fallback contextual layer",
    }
    if LINEAR_B_DOCUMENTS.exists():
        status["damos_documents"] = sum(1 for _ in iter_jsonl(LINEAR_B_DOCUMENTS))
    if LINEAR_B_TOKENS.exists():
        status["shipped_tokens"] = sum(1 for _ in iter_jsonl(LINEAR_B_TOKENS))
    if CONTEXT_DOCUMENTS.exists():
        docs = load_json(CONTEXT_DOCUMENTS, [])
        status["document_contexts"] = len(docs)
        ver = _summarize_doc_verification(docs)
        status["source_status"] = ver["status"]
        status["document_verification"] = ver
    if CONTEXT_TOKEN_INDEX.exists():
        index = load_json(CONTEXT_TOKEN_INDEX, {})
        status["token_context_forms"] = len(index)
    if CONTEXT_TOKEN_OCCURRENCES.exists():
        status["token_occurrences"] = sum(1 for _ in iter_jsonl(CONTEXT_TOKEN_OCCURRENCES))
    if CONTEXT_IDEOGRAM_OCCURRENCES.exists():
        status["ideogram_occurrences"] = sum(1 for _ in iter_jsonl(CONTEXT_IDEOGRAM_OCCURRENCES))
    if CONTEXT_DOMAIN_MODEL.exists():
        status["domain_model"] = load_json(CONTEXT_DOMAIN_MODEL, {})
    if ONOMASTICON.exists():
        ono = load_json(ONOMASTICON, {})
        status["onomasticon_entries"] = len(ono.get("entries", []))
    return status


def token_match(token: str, query: str, *, exact: bool = False, regex: re.Pattern | None = None) -> bool:
    t = token_key(token)
    if regex is not None:
        return bool(regex.search(t) or regex.search(str(token)))
    q = token_key(query)
    if exact:
        return t == q or _strip_editorial_edges(t) == _strip_editorial_edges(q)
    return q == t or q in t


def _doc_series_candidates(doc: dict) -> list[str]:
    cands: list[str] = []
    if doc.get("series"):
        cands.append(str(doc["series"]))
    doc_id = str(doc.get("document_id") or "")
    m = re.match(r"^[A-Za-z]+\s+\$?([A-Za-z]+(?:\([^)]*\))?)(?=\s|$)", doc_id)
    if m:
        s = m.group(1)
        if s not in cands:
            cands.append(s)
    return cands


def _doc_matches_filters(
    doc: dict,
    *,
    site: str | None = None,
    series_targets: tuple[set[str], set[str]] | None = None,
    domain: str | None = None,
    hand: str | None = None,
    verified_only: bool = False,
    hand_overlay: dict[str, dict] | None = None,
) -> bool:
    if verified_only and not _is_verified_status(doc.get("source_status")):
        return False
    if site and not _site_matches(site, site=doc.get("site") or "", doc_id=doc.get("document_id") or ""):
        return False
    if series_targets is not None:
        exact_t, base_t = series_targets
        if not _series_matches(_doc_series_candidates(doc), exact_t, base_t):
            return False
    if domain:
        want_dom = token_key(domain).replace("-", "_")
        got_dom = token_key(doc.get("administrative_domain") or "").replace("-", "_")
        if want_dom not in got_dom:
            return False
    if hand:
        ho = _doc_hand_info(doc, hand_overlay or {})
        if not ho or not _hand_query_matches(ho.get("hand"), hand):
            return False
    return True


def _load_onomasticon_index() -> dict[str, dict]:
    if not ONOMASTICON.exists():
        return {}
    raw = load_json(ONOMASTICON, {})
    return {
        normalize_lb_token(e.get("token", "")): e
        for e in (raw.get("entries") or [])
        if e.get("token")
    }


def _short_onomasticon_gloss(tok: str, ono: dict[str, dict]) -> str:
    raw_clean = _strip_editorial_edges(str(tok))
    if not raw_clean or raw_clean.isupper():
        return ""
    k = token_key(raw_clean)
    if not k or k not in ono:
        return ""
    e = ono[k]
    cats = "/".join(e.get("name_type") or e.get("name_categories") or [])
    aff = e.get("language_affiliation") or ""
    etym = (e.get("etymology") or {}).get("meaning") or (e.get("etymology") or {}).get("primary_proposal") or ""
    cands = ", ".join((e.get("greek_candidates") or [])[:2])
    tag = f"[{cats}" + (f"/{aff}" if aff and aff != "unknown" else "") + "]"
    detail = etym[:75] if etym else cands
    return f"{tag} {detail}".strip()


def cmd_status(args: argparse.Namespace) -> None:
    docs, doc_source = load_all_documents()
    root = _find_corpus_dir_optional()
    manifest = load_manifest()
    site_counts = Counter(
        d.get("site") or _SITE_CODE_TO_NAME.get(_doc_site_code(d.get("document_id") or ""), "")
        for d in docs
    )
    series_counts = Counter(d.get("series") or "" for d in docs)
    docs_with_text = sum(1 for d in docs if _doc_all_tokens(d))
    token_count = sum(len(_doc_all_tokens(d)) for d in docs)
    payload = {
        "active_document_source": doc_source,
        "corpus_dir": str(root) if root else None,
        "contextual_layer": contextual_layer_status(),
        "manifest": manifest,
        "observed_document_records": len(docs),
        "observed_documents_with_text": docs_with_text,
        "observed_token_count": token_count,
        "document_verification": _summarize_doc_verification(docs),
        "top_sites": site_counts.most_common(20),
        "top_series": series_counts.most_common(20),
    }
    if getattr(args, "pretty", False):
        ver = payload["document_verification"]
        cl = payload["contextual_layer"]
        print(f"=== Linear B Corpus Status ({doc_source}) ===")
        print(f"Documents: {len(docs)} ({docs_with_text} with text, {token_count} tokens)")
        print(f"Verified:  {ver['verified_documents']}/{ver['total_documents']} ({ver['verified_pct']}%) [{ver['status']}]")
        print(f"Onomasticon: {cl.get('onomasticon_entries', 0)} entries | Shipped PY/KN tokens: {cl.get('shipped_tokens', 0)}")
        print("Top sites: " + ", ".join(f"{s}={n}" for s, n in payload["top_sites"][:10]))
        print("Top series: " + ", ".join(f"{s}={n}" for s, n in payload["top_series"][:12]))
        return
    print(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True))


def cmd_source_status(_: argparse.Namespace) -> None:
    status = contextual_layer_status()
    source_counts: Counter[str] = Counter()
    if CONTEXT_TOKEN_OCCURRENCES.exists():
        for row in iter_jsonl(CONTEXT_TOKEN_OCCURRENCES):
            source_counts[row.get("source_status") or "UNKNOWN"] += 1
    elif LINEAR_B_TOKENS.exists():
        for row in iter_jsonl(LINEAR_B_TOKENS):
            source_counts[row.get("source_status") or "UNKNOWN"] += 1
    status["token_occurrence_source_status_counts"] = dict(source_counts)
    print(json.dumps(status, ensure_ascii=False, indent=2, sort_keys=True))


def cmd_search(args: argparse.Namespace) -> None:
    if not str(args.query or "").strip() or (not args.regex and not token_key(args.query)):
        raise SystemExit("Search query must not be empty.")
    docs, _ = load_all_documents()
    hand_overlay = load_hand_overlay()
    series_targets = _expand_series_query(args.series) if args.series else None
    regex = _compile_regex(args.query) if args.regex else None
    ideogram_q = _clean_ideogram_text(args.ideogram).strip() if args.ideogram else None
    q_norm = token_key(args.query)

    rows = []
    total_matches = 0
    for d in docs:
        if not _doc_matches_filters(
            d,
            site=args.site,
            series_targets=series_targets,
            domain=args.domain,
            hand=args.hand,
            verified_only=args.verified_only,
            hand_overlay=hand_overlay,
        ):
            continue
        raw_tokens = _doc_all_tokens(d)
        norm_tokens = _doc_all_tokens_normalized(d)
        text = _doc_transliteration(d)
        text_norm = token_key(text)

        if ideogram_q:
            doc_ideos = d.get("ideograms") or []
            if not (
                any(ideogram_q in _clean_ideogram_text(t) for t in raw_tokens)
                or any(ideogram_q in _clean_ideogram_text(i) for i in doc_ideos)
            ):
                continue

        if regex is not None:
            matched = (
                any(token_match(t, args.query, regex=regex) for t in raw_tokens)
                or bool(regex.search(text))
                or bool(regex.search(text_norm))
            )
        elif args.exact:
            matched = any(token_match(t, args.query, exact=True) for t in raw_tokens) or any(
                token_match(t, args.query, exact=True) for t in norm_tokens
            )
        else:
            matched = (
                any(token_match(t, args.query) for t in raw_tokens)
                or any(token_match(t, args.query) for t in norm_tokens)
                or (bool(q_norm) and q_norm in text_norm)
            )
        if not matched:
            continue

        matched_lines: list[str] = []
        for ln in d.get("lines") or []:
            lraw = str(ln.get("line_context_raw") or "")
            ltoks = ln.get("tokens") or []
            lnorm = ln.get("tokens_normalized") or ltoks
            hit_line = (
                (regex is not None and (bool(regex.search(lraw)) or bool(regex.search(token_key(lraw)))))
                or (
                    args.exact
                    and (
                        any(token_match(t, args.query, exact=True) for t in ltoks)
                        or any(token_match(t, args.query, exact=True) for t in lnorm)
                    )
                )
                or (not args.exact and regex is None and (q_norm in token_key(lraw) or any(token_match(t, args.query) for t in lnorm)))
            )
            if hit_line:
                matched_lines.append(f".{ln.get('line_id')}: {lraw}")

        total_matches += 1
        if len(rows) < args.limit:
            ho = _doc_hand_info(d, hand_overlay)
            rows.append({
                "id": d.get("damos_id") or d.get("source_record_id") or d.get("id"),
                "document": d.get("document_id") or d.get("document"),
                "site": d.get("site"),
                "series": d.get("series"),
                "hand": _hand_display(ho),
                "source_status": d.get("source_status"),
                "source_url": d.get("damos_permalink") or (d.get("source_urls") or [d.get("source_url")])[0]
                if (d.get("damos_permalink") or d.get("source_urls") or d.get("source_url"))
                else None,
                "matched_lines": matched_lines[:5],
                "tokens": raw_tokens[: args.context_tokens],
                "transliteration": text[: args.max_chars],
            })

    if getattr(args, "pretty", False):
        if not rows:
            print(f"(no inscriptions matching {args.query!r})")
            return
        print(f"=== Linear B Search: {args.query!r} ({total_matches} documents matched; showing {len(rows)}) ===")
        table_rows = []
        for r in rows:
            snippet = " / ".join(r["matched_lines"][:2]) if r["matched_lines"] else norm(r["transliteration"])
            table_rows.append([
                r["document"] or "",
                r["site"] or "",
                r["series"] or "",
                r["hand"] or "—",
                r["source_status"] or "",
                snippet,
            ])
        _print_table(["document", "site", "series", "hand", "status", "matched_lines"], table_rows, max_width=64)
        return
    print(json.dumps(rows, ensure_ascii=False, indent=2, sort_keys=True))


def _print_inscription_view(doc: dict, *, hand_info: dict | None = None, show_glosses: bool = True) -> None:
    doc_id = doc.get("document_id") or doc.get("document") or ""
    site = doc.get("site") or "—"
    series = doc.get("series") or "—"
    period = doc.get("period") or "—"
    findspot = doc.get("findspot") or "—"
    support = doc.get("support") or "—"
    status = doc.get("source_status") or "—"
    hand = _hand_display(hand_info) or "—"
    hand_raw = (hand_info or {}).get("raw_scribe")
    hand_disp = f"{hand} ({hand_raw})" if hand_raw and hand_raw != hand else hand

    print(f"=== {doc_id} ===")
    if doc.get("heading") and doc["heading"] != doc_id:
        print(f"Heading:  {doc['heading']}")
    print(f"Site: {site} | Series: {series} | Support: {support} | Hand: {hand_disp}")
    print(f"Period: {period} | Findspot: {findspot} | Status: {status}")
    if doc.get("damos_permalink"):
        tm_val = doc.get("trismegistos")
        tm = f" | TM {tm_val}" if tm_val not in (None, "", "-") else ""
        print(f"DAMOS: {doc['damos_permalink']}{tm}")
    elif doc.get("source_urls"):
        print(f"Source: {doc['source_urls'][0]}")
    if doc.get("ideograms"):
        print(f"Ideograms: {', '.join(doc['ideograms'])}")
    if doc.get("other_matching_documents"):
        print(f"Other matching IDs: {', '.join(doc['other_matching_documents'])}")

    print("\n[Text]")
    for ln in doc.get("lines") or []:
        lid = str(ln.get("line_id") or "")
        raw = str(ln.get("line_context_raw") or " ".join(ln.get("tokens") or []))
        print(f"  .{lid:<8s} {raw}")

    if show_glosses:
        ono = _load_onomasticon_index()
        if ono:
            seen: set[str] = set()
            hits = []
            for ln in doc.get("lines") or []:
                for t in ln.get("tokens_normalized") or ln.get("tokens") or []:
                    k = token_key(_strip_editorial_edges(t))
                    if k and k not in seen and k in ono:
                        seen.add(k)
                        hits.append((t, _short_onomasticon_gloss(t, ono)))
            if hits:
                print("\n[Onomasticon Matches]")
                for t, g in hits:
                    print(f"  {t:24s} → {g}")


def cmd_document(args: argparse.Namespace) -> None:
    docs, _ = load_all_documents()
    matches = resolve_documents(args.document, docs)
    if not matches:
        raise SystemExit(f"Document not found: {args.document}")
    doc = dict(matches[0])
    hand_overlay = load_hand_overlay()
    ho = _doc_hand_info(doc, hand_overlay)
    if ho:
        doc["hand_info"] = ho
    if len(matches) > 1:
        doc["other_matching_documents"] = [m.get("document_id") for m in matches[1:10]]
    if getattr(args, "pretty", False):
        _print_inscription_view(doc, hand_info=ho, show_glosses=True)
        return
    print(json.dumps(doc, ensure_ascii=False, indent=2, sort_keys=True))


def cmd_inscription(args: argparse.Namespace) -> None:
    docs, _ = load_all_documents()
    matches = resolve_documents(args.document, docs)
    if not matches:
        raise SystemExit(f"Document not found: {args.document}")
    doc = dict(matches[0])
    hand_overlay = load_hand_overlay()
    ho = _doc_hand_info(doc, hand_overlay)
    if ho:
        doc["hand_info"] = ho
    if len(matches) > 1:
        doc["other_matching_documents"] = [m.get("document_id") for m in matches[1:10]]
    if args.json:
        print(json.dumps(doc, ensure_ascii=False, indent=2, sort_keys=True))
        return
    _print_inscription_view(doc, hand_info=ho, show_glosses=not args.no_gloss)


def cmd_context(args: argparse.Namespace) -> None:
    """Contextual neighborhood analysis across Linear B inscriptions (parity with context_search.py)."""
    if not str(args.query or "").strip() or (not args.regex and not token_key(args.query)):
        raise SystemExit("Context query must not be empty.")
    hand_overlay = load_hand_overlay()
    series_targets = _expand_series_query(args.series) if args.series else None
    regex = _compile_regex(args.query) if args.regex else None
    q_norm = token_key(args.query)

    occ_rows: list[dict] = []
    site_counts: Counter[str] = Counter()
    series_counts: Counter[str] = Counter()
    status_counts: Counter[str] = Counter()
    matched_forms: Counter[str] = Counter()
    cooccur_words: Counter[str] = Counter()
    cooccur_ideograms: Counter[str] = Counter()
    doc_ids: set[str] = set()

    docs, doc_source = load_all_documents()
    for d in docs:
        if not _doc_matches_filters(
            d,
            site=args.site,
            series_targets=series_targets,
            domain=args.domain,
            hand=args.hand,
            verified_only=args.verified_only,
            hand_overlay=hand_overlay,
        ):
            continue
        doc_id = d.get("document_id") or ""
        ho = _doc_hand_info(d, hand_overlay)
        doc_ideos = d.get("ideograms") or sorted({t for t in _doc_all_tokens(d) if _is_ideogram_token(t)})
        for ln in d.get("lines") or []:
            toks = ln.get("tokens") or []
            norm_toks = ln.get("tokens_normalized") or toks
            for idx, tok in enumerate(toks):
                ntok = norm_toks[idx] if idx < len(norm_toks) else tok
                if not (
                    token_match(tok, args.query, exact=args.exact, regex=regex)
                    or token_match(ntok, args.query, exact=args.exact, regex=regex)
                ):
                    continue
                doc_ids.add(doc_id)
                site_counts[d.get("site") or _doc_site_code(doc_id)] += 1
                series_counts[d.get("series") or ""] += 1
                status_counts[d.get("source_status") or "UNKNOWN"] += 1
                tok_norm = token_key(_strip_editorial_edges(ntok or tok))
                matched_forms[tok_norm] += 1
                for j in range(max(0, idx - 3), min(len(toks), idx + 4)):
                    if j == idx:
                        continue
                    nk = token_key(_strip_editorial_edges(toks[j]))
                    if nk and nk not in _SEPARATORS and not nk.isdigit() and nk != tok_norm:
                        cooccur_words[toks[j]] += 1
                for ideo in doc_ideos:
                    cooccur_ideograms[ideo] += 1
                if len(occ_rows) < args.limit:
                    occ_rows.append({
                        "document_id": doc_id,
                        "line_id": ln.get("line_id"),
                        "site": d.get("site"),
                        "series": d.get("series"),
                        "hand": _hand_display(ho),
                        "source_status": d.get("source_status"),
                        "token_raw": tok,
                        "token_normalized": token_key(_strip_editorial_edges(ntok or tok)),
                        "line_context_raw": ln.get("line_context_raw") or " ".join(toks),
                        "ideograms": doc_ideos,
                    })

    ono = _load_onomasticon_index()
    gloss_summary = _short_onomasticon_gloss(q_norm, ono)
    total_occs = sum(matched_forms.values())
    cooccur_annotated = [
        {"token": w, "count": c, "gloss": _short_onomasticon_gloss(w, ono)}
        for w, c in cooccur_words.most_common(args.cooccur_limit)
    ]
    payload = {
        "query": args.query,
        "document_source": doc_source,
        "total_occurrences": total_occs,
        "distinct_documents": len(doc_ids),
        "gloss": gloss_summary or None,
        "matched_forms": matched_forms.most_common(20),
        "by_site": site_counts.most_common(),
        "by_series": series_counts.most_common(20),
        "by_source_status": status_counts.most_common(),
        "cooccurring_words": cooccur_annotated,
        "cooccurring_ideograms": cooccur_ideograms.most_common(args.cooccur_limit),
        "occurrences": occ_rows,
    }
    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True))
        return

    print(f"=== Linear B Context Search: {args.query!r} ({total_occs} occurrences in {len(doc_ids)} documents) ===")
    if gloss_summary:
        print(f"Onomasticon: {gloss_summary}")
    if total_occs == 0:
        print("(no matching occurrences)")
        return
    print("Sites:   " + ", ".join(f"{s}={n}" for s, n in site_counts.most_common(10)))
    print("Series:  " + ", ".join(f"{s}={n}" for s, n in series_counts.most_common(12)))
    if len(matched_forms) > 1:
        print("Forms:   " + ", ".join(f"{f} ({c})" for f, c in matched_forms.most_common(12)))
    if cooccur_ideograms:
        print("\n[Co-occurring Ideograms (tablet-level)]")
        print("  " + ", ".join(f"{i} ({c})" for i, c in cooccur_ideograms.most_common(args.cooccur_limit)))
    if cooccur_annotated:
        print(f"\n[Co-occurring Words (top {len(cooccur_annotated)})]")
        for item in cooccur_annotated:
            g = f"  — {item['gloss']}" if item["gloss"] else ""
            print(f"  {item['token']:22s} ×{item['count']:<4d}{g}")
    print(f"\n[Inscription Contexts (showing {len(occ_rows)} of {total_occs})]")
    for r in occ_rows:
        h = f" {r['hand']}" if r.get("hand") else ""
        ideos = f"  [{','.join(r['ideograms'][:5])}]" if r.get("ideograms") else ""
        print(f"  {r['document_id']}.{r['line_id']}{h} [{r['source_status']}]: {r['line_context_raw']}{ideos}")


def cmd_site(args: argparse.Namespace) -> None:
    docs, doc_source = load_all_documents()
    hand_overlay = load_hand_overlay()
    series_targets = _expand_series_query(args.series) if args.series else None

    matched_docs = [
        d for d in docs
        if _doc_matches_filters(
            d,
            site=args.site,
            series_targets=series_targets,
            domain=args.domain,
            hand=args.hand,
            verified_only=args.verified_only,
            hand_overlay=hand_overlay,
        )
    ]
    if not matched_docs:
        if args.json:
            empty = (
                {"site": args.site, "total_documents": 0, "documents": []}
                if args.docs
                else {
                    "site": args.site,
                    "total_documents": 0,
                    "verified_documents": 0,
                    "top_series": [],
                    "top_hands": [],
                    "words": [],
                }
            )
            print(json.dumps(empty, ensure_ascii=False, indent=2))
            return
        print(f"No inscriptions matching site '{args.site}'")
        return
    matched_docs.sort(key=lambda d: _natural_sort_key(d.get("document_id") or ""))

    if args.docs:
        rows_out = []
        for d in matched_docs[: args.limit]:
            ho = _doc_hand_info(d, hand_overlay)
            rows_out.append({
                "document_id": d.get("document_id"),
                "site": d.get("site"),
                "series": d.get("series"),
                "hand": _hand_display(ho),
                "period": d.get("period"),
                "source_status": d.get("source_status"),
                "lines": len(d.get("lines") or []),
                "snippet": norm(_doc_transliteration(d))[:120],
            })
        if args.json:
            print(json.dumps({"site": args.site, "total_documents": len(matched_docs), "documents": rows_out}, ensure_ascii=False, indent=2))
            return
        print(f"=== Site '{args.site}': {len(matched_docs)} inscriptions (showing {len(rows_out)}; source={doc_source}) ===")
        _print_table(
            ["document", "series", "hand", "status", "snippet"],
            [[r["document_id"], r["series"] or "", r["hand"] or "—", r["source_status"] or "", r["snippet"]] for r in rows_out],
            max_width=56,
        )
        return

    word_docs: dict[str, list[str]] = {}
    series_counts: Counter[str] = Counter()
    hand_counts: Counter[str] = Counter()
    for d in matched_docs:
        doc_id = d.get("document_id") or ""
        series_counts[d.get("series") or ""] += 1
        ho = _doc_hand_info(d, hand_overlay)
        for h in _hand_labels(ho):
            hand_counts[h] += 1
        seen_in_doc: set[str] = set()
        for t in _doc_all_tokens_normalized(d):
            k = token_key(_strip_editorial_edges(t))
            if not k or k in _SEPARATORS or k.isdigit() or k in seen_in_doc:
                continue
            seen_in_doc.add(k)
            word_docs.setdefault(k, []).append(doc_id)

    sorted_words = sorted(word_docs.items(), key=lambda x: (-len(x[1]), x[0]))
    if args.json:
        print(json.dumps({
            "site": args.site,
            "total_documents": len(matched_docs),
            "verified_documents": sum(1 for d in matched_docs if _is_verified_status(d.get("source_status"))),
            "top_series": series_counts.most_common(20),
            "top_hands": hand_counts.most_common(20),
            "words": [{"word": w, "documents": len(ds), "inscriptions": ds[:10]} for w, ds in sorted_words[: args.limit]],
        }, ensure_ascii=False, indent=2))
        return

    ver_n = sum(1 for d in matched_docs if _is_verified_status(d.get("source_status")))
    print(f"=== Site '{args.site}': {len(matched_docs)} inscriptions ({ver_n} verified) | {len(sorted_words)} distinct tokens ===")
    print("Top series: " + ", ".join(f"{s}={n}" for s, n in series_counts.most_common(12)))
    if hand_counts:
        print("Top hands:  " + ", ".join(f"{h}={n}" for h, n in hand_counts.most_common(10)))
    print()
    _print_table(
        ["word", "docs", "sample_inscriptions"],
        [[w, str(len(ds)), ", ".join(ds[:5]) + ("..." if len(ds) > 5 else "")] for w, ds in sorted_words[: args.limit]],
        max_width=60,
    )


def cmd_series(args: argparse.Namespace) -> None:
    docs, _ = load_all_documents()
    hand_overlay = load_hand_overlay()
    series_targets = _expand_series_query(args.series)
    matched_docs = [
        d for d in docs
        if _doc_matches_filters(
            d,
            site=args.site,
            series_targets=series_targets,
            hand=args.hand,
            verified_only=args.verified_only,
            hand_overlay=hand_overlay,
        )
    ]
    if not matched_docs:
        if args.json:
            empty = (
                {"series": args.series, "total_documents": 0, "documents": []}
                if args.docs
                else {
                    "series": args.series,
                    "total_documents": 0,
                    "verified_documents": 0,
                    "by_site": [],
                    "top_hands": [],
                    "top_tokens": [],
                    "top_ideograms": [],
                    "sample_documents": [],
                }
            )
            print(json.dumps(empty, ensure_ascii=False, indent=2))
            return
        print(f"No inscriptions matching series '{args.series}'")
        return
    matched_docs.sort(key=lambda d: _natural_sort_key(d.get("document_id") or ""))

    if args.docs:
        rows_out = []
        for d in matched_docs[: args.limit]:
            ho = _doc_hand_info(d, hand_overlay)
            rows_out.append({
                "document_id": d.get("document_id"),
                "site": d.get("site"),
                "series": d.get("series"),
                "hand": _hand_display(ho),
                "source_status": d.get("source_status"),
                "snippet": norm(_doc_transliteration(d))[:120],
            })
        if args.json:
            print(json.dumps({"series": args.series, "total_documents": len(matched_docs), "documents": rows_out}, ensure_ascii=False, indent=2))
            return
        print(f"=== Series '{args.series}': {len(matched_docs)} inscriptions (showing {len(rows_out)}) ===")
        _print_table(
            ["document", "site", "hand", "status", "snippet"],
            [[r["document_id"], r["site"] or "", r["hand"] or "—", r["source_status"] or "", r["snippet"]] for r in rows_out],
            max_width=58,
        )
        return

    site_counts: Counter[str] = Counter()
    hand_counts: Counter[str] = Counter()
    tok_counts: Counter[str] = Counter()
    ideo_counts: Counter[str] = Counter()
    for d in matched_docs:
        doc_id = d.get("document_id") or ""
        site_counts[d.get("site") or _doc_site_code(doc_id)] += 1
        ho = _doc_hand_info(d, hand_overlay)
        for h in _hand_labels(ho):
            hand_counts[h] += 1
        doc_ideos = d.get("ideograms")
        if doc_ideos:
            for ideo in doc_ideos:
                ideo_counts[ideo] += 1
        else:
            for raw_t in _doc_all_tokens(d):
                if _is_ideogram_token(raw_t):
                    ideo_counts[str(raw_t)] += 1
        for t in _doc_all_tokens_normalized(d):
            k = token_key(_strip_editorial_edges(t))
            if k and k not in _SEPARATORS and not k.isdigit():
                tok_counts[k] += 1

    payload = {
        "series": args.series,
        "total_documents": len(matched_docs),
        "verified_documents": sum(1 for d in matched_docs if _is_verified_status(d.get("source_status"))),
        "by_site": site_counts.most_common(),
        "top_hands": hand_counts.most_common(15),
        "top_tokens": tok_counts.most_common(args.limit),
        "top_ideograms": ideo_counts.most_common(25),
        "sample_documents": [d.get("document_id") for d in matched_docs[:15]],
    }
    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return
    print(f"=== Series '{args.series}': {len(matched_docs)} inscriptions ({payload['verified_documents']} verified) ===")
    print("Sites:      " + ", ".join(f"{s}={n}" for s, n in site_counts.most_common()))
    if hand_counts:
        print("Hands:      " + ", ".join(f"{h}={n}" for h, n in hand_counts.most_common(10)))
    if ideo_counts:
        print("Ideograms:  " + ", ".join(f"{i} ({c})" for i, c in ideo_counts.most_common(12)))
    print("Top tokens: " + ", ".join(f"{t} ({c})" for t, c in tok_counts.most_common(20)))
    print("Sample docs: " + ", ".join(payload["sample_documents"][:10]))


def cmd_scribe(args: argparse.Namespace) -> None:
    """List Linear B scribal hands with tablet counts, or inspect one hand's tablets and shared words."""
    docs, _ = load_all_documents()
    hand_overlay = load_hand_overlay()
    series_targets = _expand_series_query(args.series) if args.series else None

    docs_by_hand: dict[str, list[dict]] = {}
    for d in docs:
        if not _doc_matches_filters(d, site=args.site, series_targets=series_targets, verified_only=args.verified_only):
            continue
        ho = _doc_hand_info(d, hand_overlay)
        for h in _hand_labels(ho):
            docs_by_hand.setdefault(h, []).append({**d, "_hand_info": {**ho, "hand": h}})

    if not args.hand:
        rows = []
        for h, hdocs in sorted(docs_by_hand.items(), key=lambda kv: (-len(kv[1]), _natural_sort_key(kv[0]))):
            sites = Counter(d.get("site") or _doc_site_code(d.get("document_id") or "") for d in hdocs)
            sers = Counter(d.get("series") or "" for d in hdocs)
            rows.append({
                "hand": h,
                "documents": len(hdocs),
                "sites": [s for s, _ in sites.most_common(3)],
                "top_series": [s for s, _ in sers.most_common(5) if s],
            })
        if args.json:
            print(json.dumps(rows[: args.limit], ensure_ascii=False, indent=2))
            return
        print(f"=== Linear B Scribal Hands ({len(rows)} hands; showing {min(len(rows), args.limit)}) ===")
        _print_table(
            ["hand", "docs", "sites", "top_series"],
            [[r["hand"], str(r["documents"]), ", ".join(r["sites"]), ", ".join(r["top_series"])] for r in rows[: args.limit]],
        )
        return

    matched_hands = [h for h in docs_by_hand if _hand_query_matches(h, args.hand)]
    if not matched_hands:
        raise SystemExit(f"No Linear B scribal hand matching {args.hand!r}")
    matched_hands.sort(key=_natural_sort_key)

    selected_docs: list[dict] = []
    seen_doc_ids: set[str] = set()
    for h in matched_hands:
        for d in docs_by_hand[h]:
            did = str(d.get("document_id") or "")
            if did and did in seen_doc_ids:
                continue
            if did:
                seen_doc_ids.add(did)
            selected_docs.append(d)
    selected_docs.sort(key=lambda d: _natural_sort_key(d.get("document_id") or ""))

    word_docs: dict[str, list[str]] = {}
    for d in selected_docs:
        doc_id = d.get("document_id") or ""
        seen: set[str] = set()
        for t in _doc_all_tokens_normalized(d):
            k = token_key(_strip_editorial_edges(t))
            if k and k not in _SEPARATORS and not k.isdigit() and k not in seen:
                seen.add(k)
                word_docs.setdefault(k, []).append(doc_id)
    shared = sorted([(w, ds) for w, ds in word_docs.items() if len(ds) >= 2], key=lambda x: (-len(x[1]), x[0]))

    doc_rows = [
        {
            "document_id": d.get("document_id"),
            "hand": d["_hand_info"].get("hand"),
            "confidence": d["_hand_info"].get("confidence"),
            "site": d.get("site"),
            "series": d.get("series"),
            "findspot": d.get("findspot"),
            "source_status": d.get("source_status"),
            "snippet": norm(_doc_transliteration(d))[:100],
        }
        for d in selected_docs
    ]
    if args.json:
        print(json.dumps({
            "query": args.hand,
            "matched_hands": matched_hands,
            "document_count": len(doc_rows),
            "documents": doc_rows[: args.limit],
            "shared_words": [{"word": w, "documents": len(ds), "inscriptions": ds[:10]} for w, ds in shared[:40]],
        }, ensure_ascii=False, indent=2))
        return

    print(f"=== Scribal Hand {', '.join(matched_hands)}: {len(doc_rows)} inscriptions ===")
    _print_table(
        ["document", "hand", "conf", "series", "findspot", "snippet"],
        [
            [r["document_id"], r["hand"] or "", r["confidence"] or "—", r["series"] or "", r["findspot"] or "", r["snippet"]]
            for r in doc_rows[: args.limit]
        ],
        max_width=44,
    )
    if shared:
        print(f"\nShared words across >=2 tablets ({len(shared)} total; top 25):")
        for w, ds in shared[:25]:
            print(f"  {w:24s} {len(ds):3d}  {', '.join(ds[:5])}{'...' if len(ds) > 5 else ''}")


def cmd_word(args: argparse.Namespace) -> None:
    """Unified lookup across Linear B onomasticon and corpus attestations."""
    q = token_key(args.query)
    if not q:
        raise SystemExit("Word query must not be empty.")
    ono = _load_onomasticon_index()
    docs, _ = load_all_documents()

    # Collect corpus attestations matching query
    corpus_hits: dict[str, dict] = {}
    for d in docs:
        if args.site and not _site_matches(args.site, site=d.get("site") or "", doc_id=d.get("document_id") or ""):
            continue
        doc_id = d.get("document_id") or ""
        site = d.get("site") or _doc_site_code(doc_id)
        for t in _doc_all_tokens_normalized(d):
            k = token_key(_strip_editorial_edges(t))
            if not k or k in _SEPARATORS:
                continue
            if (k == q) if args.exact else (q in k):
                rec = corpus_hits.setdefault(k, {"occurrence_count": 0, "documents": [], "_doc_set": set(), "sites": set()})
                rec["occurrence_count"] += 1
                if doc_id not in rec["_doc_set"]:
                    rec["_doc_set"].add(doc_id)
                    rec["documents"].append(doc_id)
                rec["sites"].add(site)

    ono_keys = [
        k for k in ono
        if ((k == q) if args.exact else (q in k))
        and (
            not args.site
            or any(_site_matches(args.site, site=s, doc_id=f"{s} ") for s in (ono[k].get("sites") or []))
        )
    ]
    all_keys = sorted(
        set(corpus_hits) | set(ono_keys),
        key=lambda k: (0 if k == q else 1, -(corpus_hits.get(k, {}).get("occurrence_count", 0)), k),
    )

    results = []
    for k in all_keys[: args.limit]:
        entry: dict = {"token": k}
        if k in ono:
            e = ono[k]
            entry["onomasticon"] = {
                "name_type": e.get("name_type"),
                "name_categories": e.get("name_categories"),
                "gender": e.get("gender"),
                "sites": e.get("sites"),
                "greek_certainty": e.get("greek_certainty"),
                "greek_candidates": e.get("greek_candidates"),
                "language_affiliation": e.get("language_affiliation"),
                "confidence_tier": e.get("confidence_tier"),
                "etymology": e.get("etymology"),
                "la_counterpart": e.get("la_counterpart"),
            }
        if k in corpus_hits:
            ch = corpus_hits[k]
            entry["corpus"] = {
                "occurrence_count": ch["occurrence_count"],
                "document_count": len(ch["documents"]),
                "sites": sorted(ch["sites"]),
                "sample_documents": ch["documents"][:10],
            }
        results.append(entry)

    if args.json:
        print(json.dumps({"query": args.query, "total_matched_keys": len(all_keys), "entries": results}, ensure_ascii=False, indent=2))
        return
    if not results:
        print(f"(no Linear B word matching {args.query!r})")
        return
    print(f"=== Linear B Word Lookup: {args.query!r} ({len(results)} of {len(all_keys)} forms) ===")
    for r in results:
        tok = r["token"]
        corp = r.get("corpus") or {}
        occ_str = (
            f"occ={corp.get('occurrence_count', 0)} docs={corp.get('document_count', 0)} sites={','.join(corp.get('sites') or [])}"
            if corp
            else ""
        )
        print(f"\n• {tok}  {occ_str}")
        if "onomasticon" in r:
            o = r["onomasticon"]
            print(
                f"  Onomasticon: {','.join(o.get('name_type') or [])} | aff={o.get('language_affiliation')} "
                f"({o.get('confidence_tier')}) | greek={o.get('greek_certainty')}"
            )
            etym = o.get("etymology") or {}
            if etym.get("meaning") or etym.get("primary_proposal"):
                print(f"    etymology: {etym.get('meaning') or etym.get('primary_proposal')}")
            if o.get("greek_candidates"):
                print(f"    Greek candidates: {', '.join(o['greek_candidates'][:5])}")
            if o.get("la_counterpart"):
                lc = o["la_counterpart"]
                print(f"    LA overlap: {lc.get('match_type')} -> {lc.get('la_token')}")
        if corp.get("sample_documents"):
            print(f"  Documents: {', '.join(corp['sample_documents'][:8])}")


def cmd_ideogram(args: argparse.Namespace) -> None:
    query = _clean_ideogram_text(args.query).strip()
    if not query:
        raise SystemExit("Ideogram query must not be empty.")
    series_targets = _expand_series_query(args.series) if getattr(args, "series", None) else None
    site_f = getattr(args, "site", None)
    verified_only = getattr(args, "verified_only", False)

    if getattr(args, "contexts", False) and CONTEXT_IDEOGRAM_OCCURRENCES.exists():
        rows = []
        cooccur: Counter[str] = Counter()
        total = 0
        for row in iter_jsonl(CONTEXT_IDEOGRAM_OCCURRENCES):
            if verified_only and not _is_verified_status(row.get("source_status")):
                continue
            if site_f and not _site_matches(site_f, site=row.get("site") or "", doc_id=row.get("document_id") or ""):
                continue
            if series_targets is not None and not _series_matches([row.get("series") or ""], *series_targets):
                continue
            raw = _clean_ideogram_text(row.get("token_raw") or "")
            normalized = _clean_ideogram_text(row.get("token_normalized") or "")
            if query in raw or query in normalized:
                total += 1
                if getattr(args, "cooccur", False):
                    for w in (row.get("left_window") or []) + (row.get("right_window") or []):
                        wk = token_key(_strip_editorial_edges(str(w)))
                        if wk and wk not in _SEPARATORS and not wk.isdigit():
                            cooccur[str(w)] += 1
                if len(rows) < args.limit:
                    rows.append(row)
        if getattr(args, "pretty", False):
            print(f"=== Ideogram {query} ({total} occurrences; showing {len(rows)}) ===")
            if cooccur:
                print("Co-occurring: " + ", ".join(f"{w} ({c})" for w, c in cooccur.most_common(15)))
            for r in rows:
                print(f"  {r.get('document_id')}.{r.get('line_id')} [{r.get('source_status')}]: {r.get('line_context_raw')}")
            return
        if getattr(args, "cooccur", False):
            print(json.dumps({"query": query, "total_occurrences": total, "top_cooccurring": cooccur.most_common(30), "occurrences": rows}, ensure_ascii=False, indent=2, sort_keys=True))
            return
        print(json.dumps(rows, ensure_ascii=False, indent=2, sort_keys=True))
        return

    docs, _ = load_all_documents()
    rows = []
    cooccur = Counter()
    for d in docs:
        if not _doc_matches_filters(d, site=site_f, series_targets=series_targets, verified_only=verified_only):
            continue
        tokens = _doc_all_tokens(d)
        hits = [i for i, tok in enumerate(tokens) if query in _clean_ideogram_text(tok)]
        for idx in hits:
            left = tokens[max(0, idx - args.window):idx]
            right = tokens[idx + 1:idx + 1 + args.window]
            if getattr(args, "cooccur", False):
                for w in left + right:
                    wk = token_key(_strip_editorial_edges(str(w)))
                    if wk and wk not in _SEPARATORS and not wk.isdigit():
                        cooccur[str(w)] += 1
            if len(rows) < args.limit:
                rows.append({
                    "id": d.get("damos_id") or d.get("source_record_id") or d.get("id"),
                    "document": d.get("document_id") or d.get("document"),
                    "site": d.get("site"),
                    "series": d.get("series"),
                    "source_status": d.get("source_status"),
                    "hit": tokens[idx],
                    "left": left,
                    "right": right,
                    "source_url": d.get("damos_permalink") or (d.get("source_urls") or [d.get("source_url")])[0]
                    if (d.get("damos_permalink") or d.get("source_urls") or d.get("source_url"))
                    else None,
                })
            if len(rows) >= args.limit and not getattr(args, "cooccur", False):
                break
        if len(rows) >= args.limit and not getattr(args, "cooccur", False):
            break
    if getattr(args, "pretty", False):
        print(f"=== Ideogram {query} (showing {len(rows)}) ===")
        if cooccur:
            print("Co-occurring: " + ", ".join(f"{w} ({c})" for w, c in cooccur.most_common(15)))
        for r in rows:
            print(f"  {r['document']} [{r.get('site','')}]: {' '.join(r['left'])} <<{r['hit']}>> {' '.join(r['right'])}")
        return
    if getattr(args, "cooccur", False):
        print(json.dumps({"query": query, "top_cooccurring": cooccur.most_common(30), "occurrences": rows}, ensure_ascii=False, indent=2, sort_keys=True))
        return
    print(json.dumps(rows, ensure_ascii=False, indent=2, sort_keys=True))


def cmd_tokens(args: argparse.Namespace) -> None:
    docs, _ = load_all_documents()
    series_targets = _expand_series_query(args.series) if getattr(args, "series", None) else None
    site_f = getattr(args, "site", None)
    verified_only = getattr(args, "verified_only", False)
    tok_type = getattr(args, "type", "all")

    counter: Counter[str] = Counter()
    doc_counter: Counter[str] = Counter()
    for d in docs:
        if not _doc_matches_filters(d, site=site_f, series_targets=series_targets, verified_only=verified_only):
            continue
        seen = set()
        for tok in _doc_all_tokens(d):
            s = str(tok)
            is_ideo = _is_ideogram_token(s)
            if tok_type == "ideogram" and not is_ideo:
                continue
            plain_s = _strip_editorial_edges(_strip_combining(s))
            if tok_type == "syllabic" and (
                is_ideo or not plain_s or s in _SEPARATORS or plain_s.isdigit() or plain_s.isupper()
            ):
                continue
            counter[s] += 1
            seen.add(s)
        for tok in seen:
            doc_counter[tok] += 1
    rows = [
        {"token": tok, "count": count, "documents": doc_counter[tok]}
        for tok, count in counter.most_common(args.limit)
    ]
    if getattr(args, "pretty", False):
        _print_table(["token", "count", "documents"], [[r["token"], str(r["count"]), str(r["documents"])] for r in rows])
        return
    print(json.dumps(rows, ensure_ascii=False, indent=2, sort_keys=True))


def cmd_token(args: argparse.Namespace) -> None:
    query = token_key(args.query)
    if not query:
        raise SystemExit("Token query must not be empty.")
    index = load_json(CONTEXT_TOKEN_INDEX, {})
    hand_overlay = load_hand_overlay() if getattr(args, "hand", None) else {}
    series_targets = _expand_series_query(args.series) if getattr(args, "series", None) else None
    site_f = getattr(args, "site", None)
    verified_only = getattr(args, "verified_only", False)
    exact_only = getattr(args, "exact", False)

    if not index:
        # Build token summary directly from the shipped DAMOS documents (or tokens fallback)
        docs, doc_source = load_all_documents()
        form_docs: dict[str, set[str]] = {}
        form_counts: Counter[str] = Counter()
        exact_occs: list[dict] = []
        related_occs: list[dict] = []
        exact_status_counts: Counter[str] = Counter()
        related_status_counts: Counter[str] = Counter()

        for d in docs:
            if not _doc_matches_filters(
                d, site=site_f, series_targets=series_targets, hand=getattr(args, "hand", None),
                verified_only=verified_only, hand_overlay=hand_overlay,
            ):
                continue
            doc_id = d.get("document_id") or ""
            st = str(d.get("source_status") or "UNKNOWN")
            for ln in d.get("lines") or []:
                toks = ln.get("tokens") or []
                norm_toks = ln.get("tokens_normalized") or toks
                for idx, tok in enumerate(toks):
                    ntok = token_key(_strip_editorial_edges(norm_toks[idx] if idx < len(norm_toks) else tok))
                    if not ntok:
                        continue
                    is_exact = ntok == query
                    is_rel = (not exact_only) and (not is_exact) and (
                        query in ntok or (len(ntok) >= 3 and ntok in query)
                    )
                    if not (is_exact or is_rel):
                        continue
                    form_counts[ntok] += 1
                    form_docs.setdefault(ntok, set()).add(doc_id)
                    if is_exact:
                        exact_status_counts[st] += 1
                    else:
                        related_status_counts[st] += 1
                    if args.contexts:
                        occ = {
                            "document_id": doc_id,
                            "line_id": ln.get("line_id"),
                            "site": d.get("site"),
                            "series": d.get("series"),
                            "token_raw": tok,
                            "token_normalized": ntok,
                            "line_context_raw": ln.get("line_context_raw") or " ".join(toks),
                            "source_status": d.get("source_status"),
                        }
                        if is_exact and len(exact_occs) < args.limit:
                            exact_occs.append(occ)
                        elif is_rel and len(related_occs) < args.limit:
                            related_occs.append(occ)

        exact_matches = (
            {
                query: {
                    "occurrence_count": form_counts[query],
                    "document_count": len(form_docs[query]),
                    "documents": sorted(form_docs[query])[:20],
                }
            }
            if query in form_counts
            else {}
        )
        want_related = (not exact_only) and (args.related or not exact_matches)
        related_keys = (
            sorted(
                (k for k in form_counts if k != query),
                key=lambda k: form_counts[k],
                reverse=True,
            )[: args.limit]
            if want_related
            else []
        )
        related_matches = {
            k: {
                "occurrence_count": form_counts[k],
                "document_count": len(form_docs[k]),
                "documents": sorted(form_docs[k])[:20],
            }
            for k in related_keys
        }
        if args.contexts:
            if want_related:
                occurrences = (exact_occs + related_occs)[: args.limit]
            else:
                occurrences = exact_occs[: args.limit]
        else:
            occurrences = []

        matched_status = Counter(exact_status_counts)
        if want_related:
            matched_status.update(related_status_counts)
        verified_n = sum(v for k, v in matched_status.items() if _is_verified_status(k))
        if matched_status:
            if verified_n > 0:
                src_status = "DAMOS_CANONICAL" if doc_source == "damos_shipped" else "DAMOS_VERIFIED"
            else:
                src_status = "UNVERIFIED_SUBSET"
        else:
            src_status = "NO_MATCHES"

        payload = {
            "query": args.query,
            "document_source": doc_source,
            "source_status": src_status,
            "exact_matches": exact_matches,
            "related_matches": related_matches,
            "occurrences": occurrences,
        }
        if matched_status:
            payload["source_status_counts"] = dict(matched_status)
        if getattr(args, "pretty", False):
            print(f"=== Token {args.query!r} (source={doc_source}; exact={len(exact_matches)}, related={len(related_matches)}) ===")
            for k, info in list(exact_matches.items()) + list(related_matches.items())[:15]:
                print(f"  {k:24s} occ={info['occurrence_count']:<4d} docs={info['document_count']:<4d} {', '.join(info['documents'][:5])}")
            if occurrences:
                print(f"\nOccurrences ({len(occurrences)}):")
                for r in occurrences:
                    print(f"  {r['document_id']}.{r['line_id']}: {r['line_context_raw']}")
            return
        print(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True))
        return

    norm_to_keys: dict[str, list[str]] = {}
    for k in index:
        norm_to_keys.setdefault(token_key(k), []).append(k)
    exact_keys = norm_to_keys.get(query, [])
    related_keys = []
    if not exact_only and (args.related or not exact_keys):
        for key in index:
            related_key = token_key(key)
            if query and related_key and (query in related_key or (len(related_key) >= 3 and related_key in query)):
                related_keys.append(key)
        related_keys = sorted(
            set(related_keys) - set(exact_keys),
            key=lambda k: index[k].get("occurrence_count", 0),
            reverse=True,
        )[: args.limit]
    selected = exact_keys + related_keys
    status_counts: Counter[str] = Counter()
    occurrences: list[dict] = []
    if (args.contexts or site_f or series_targets or getattr(args, "hand", None) or verified_only) and selected:
        selected_set = {token_key(k) for k in selected}
        for row in iter_jsonl(CONTEXT_TOKEN_OCCURRENCES):
            if token_key(row.get("token_normalized") or row.get("token_raw") or "") not in selected_set:
                continue
            if verified_only and not _is_verified_status(row.get("source_status")):
                continue
            if site_f and not _site_matches(site_f, site=row.get("site") or "", doc_id=row.get("document_id") or ""):
                continue
            if series_targets is not None and not _series_matches([row.get("series") or ""], *series_targets):
                continue
            if getattr(args, "hand", None):
                ho = _doc_hand_info(row, hand_overlay)
                if not ho or not _hand_query_matches(ho.get("hand"), args.hand):
                    continue
            status_counts[row.get("source_status") or "UNKNOWN"] += 1
            if args.contexts and len(occurrences) < args.limit:
                occurrences.append(row)

    verified_occ = sum(v for k, v in status_counts.items() if _is_verified_status(k))
    if status_counts:
        source_status = "DAMOS_VERIFIED" if verified_occ > 0 else "UNVERIFIED_SUBSET"
    elif selected:
        source_status = "DAMOS_VERIFIED"
    else:
        source_status = "NO_MATCHES"
    summary = {
        "query": args.query,
        "contextual_layer_available": True,
        "source_status": source_status,
        "exact_matches": {key: index[key] for key in exact_keys},
        "related_matches": {key: index[key] for key in related_keys},
        "occurrences": occurrences,
    }
    if status_counts:
        summary["filtered_occurrence_count"] = sum(status_counts.values())
        summary["filtered_source_status_counts"] = dict(status_counts)
    if getattr(args, "pretty", False):
        print(f"=== Token {args.query!r} (exact={len(exact_keys)}, related={len(related_keys)}) ===")
        if status_counts:
            print(f"Filtered occurrences: {sum(status_counts.values())} ({verified_occ} verified)")
        for k in selected[:15]:
            info = index[k]
            print(f"  {k:24s} occ={info.get('occurrence_count', 0):<4d} docs={info.get('document_count', 0):<4d} sites={','.join(info.get('sites') or [])}")
        if occurrences:
            print(f"\nOccurrences ({len(occurrences)}):")
            for r in occurrences:
                print(f"  {r.get('document_id')}.{r.get('line_id')} [{r.get('source_status')}]: {r.get('line_context_raw')}")
        return
    print(json.dumps(summary, ensure_ascii=False, indent=2, sort_keys=True))


def cmd_domain(args: argparse.Namespace) -> None:
    occ_path = require(CONTEXT_TOKEN_OCCURRENCES, "linear_b_token_occurrences.jsonl")
    query = token_key(args.domain).replace("-", "_")
    domain_model = load_json(CONTEXT_DOMAIN_MODEL, {})
    series_targets = _expand_series_query(args.series) if getattr(args, "series", None) else None
    site_f = getattr(args, "site", None)
    verified_only = getattr(args, "verified_only", False)
    rows = []
    token_counts: Counter[str] = Counter()
    ideogram_counts: Counter[str] = Counter()
    status_counts: Counter[str] = Counter()
    for row in iter_jsonl(occ_path):
        if token_key(row.get("administrative_domain", "")).replace("-", "_") != query:
            continue
        if verified_only and not _is_verified_status(row.get("source_status")):
            continue
        if site_f and not _site_matches(site_f, site=row.get("site") or "", doc_id=row.get("document_id") or ""):
            continue
        if series_targets is not None and not _series_matches([row.get("series") or ""], *series_targets):
            continue
        tok = row.get("token_normalized") or row.get("token_raw") or ""
        token_counts[tok] += 1
        status_counts[row.get("source_status") or "UNKNOWN"] += 1
        if row.get("token_type") == "ideogram":
            ideogram_counts[tok] += 1
        if len(rows) < args.limit:
            rows.append(row)
    verified_n = sum(v for k, v in status_counts.items() if _is_verified_status(k))
    payload = {
        "domain": args.domain,
        "source_status": "DAMOS_VERIFIED" if verified_n > 0 else "DAMOS_NOT_YET_VERIFIED",
        "source_status_counts": dict(status_counts),
        "domain_model": domain_model,
        "occurrence_count": sum(token_counts.values()),
        "top_tokens": token_counts.most_common(50),
        "top_ideograms": ideogram_counts.most_common(50),
        "sample_occurrences": rows,
    }
    if getattr(args, "pretty", False):
        print(f"=== Domain '{args.domain}': {payload['occurrence_count']} occurrences ({verified_n} verified) ===")
        print("Top ideograms: " + ", ".join(f"{i} ({c})" for i, c in payload["top_ideograms"][:15]))
        print("Top tokens:    " + ", ".join(f"{t} ({c})" for t, c in payload["top_tokens"][:20]))
        return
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
    if LINEAR_B_DOCUMENTS.exists():
        for doc in iter_jsonl(LINEAR_B_DOCUMENTS):
            for ln in doc.get("lines") or []:
                raw_line = ln.get("line_context_raw") or ""
                if wanted not in token_key(raw_line):
                    continue
                norm_toks = ln.get("tokens_normalized") or []
                if wanted in norm_toks:
                    contexts.append({
                        "document_id": doc.get("document_id"),
                        "line_id": ln.get("line_id"),
                        "line_context_raw": raw_line,
                        "nearest_ideograms": doc.get("ideograms") or [],
                        "source_status": doc.get("source_status"),
                    })
                    if len(contexts) >= limit:
                        return contexts
        if contexts:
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
    """Names and toponyms by Knossos D-series document, read from the shipped tokens alone."""
    doc_tokens: dict[str, set[str]] = {}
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
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("status", help="Show corpus manifest, verification, and counts")
    p.add_argument("--pretty", action="store_true", help="Human-readable summary")
    p.add_argument("--json", action="store_true", help="JSON output (default)")
    p.set_defaults(func=cmd_status)

    sub.add_parser("source-status", help="Show corpus source and verification status").set_defaults(
        func=cmd_source_status
    )

    p = sub.add_parser("search", help="Search Linear B inscriptions (subscript-normalized, filterable)")
    p.add_argument("query")
    p.add_argument("--site", help="Filter by site code or name (e.g., KN, Knossos, PY, TH)")
    p.add_argument("--series", help="Filter by tablet series or range (e.g., Ta, Ap(1), Da-Dg)")
    p.add_argument("--domain", help="Filter by administrative domain")
    p.add_argument("--hand", "--scribe", dest="hand", help="Filter by scribal hand (e.g., 103, H103, 1)")
    p.add_argument("--ideogram", help="Require an ideogram/logogram substring in the tablet (e.g., TELA, VIR)")
    p.add_argument("--verified-only", action="store_true", help="Keep only verified inscriptions")
    p.add_argument("--exact", action="store_true", help="Whole-token match instead of substring")
    p.add_argument("--regex", action="store_true", help="Treat query as a regular expression")
    p.add_argument("--limit", type=int, default=25)
    p.add_argument("--context-tokens", type=int, default=80)
    p.add_argument("--max-chars", type=int, default=500)
    p.add_argument("--pretty", action="store_true", help="Print human-readable table")
    p.add_argument("--json", action="store_true", help="JSON output (default)")
    p.set_defaults(func=cmd_search)

    p = sub.add_parser("document", help="Show one document (JSON by default) with fuzzy ID resolution and hand")
    p.add_argument("document")
    p.add_argument("--pretty", action="store_true", help="Print human-readable inscription view")
    p.add_argument("--json", action="store_true", help="Accepted for compatibility; output is JSON unless --pretty")
    p.set_defaults(func=cmd_document)

    p = sub.add_parser("inscription", help="Read one Linear B inscription with transliteration, hand, and onomasticon matches")
    p.add_argument("document", help="Tablet ID (e.g., 'PY Tn 316', 'PYTn316', 'KN Fp 1', 'KN Fh 365', 'TH Av 100')")
    p.add_argument("--no-gloss", action="store_true", help="Omit inline onomasticon matches")
    p.add_argument("--json", action="store_true", help="Output machine-readable JSON")
    p.set_defaults(func=cmd_inscription)

    p = sub.add_parser("context", help="KWIC contexts, co-occurring words/ideograms, and site/series breakdown")
    p.add_argument("query", help="Token, syllabic substring, or regex pattern (subscript-normalized)")
    p.add_argument("--site", help="Filter by site code or name")
    p.add_argument("--series", help="Filter by tablet series or range")
    p.add_argument("--domain", help="Filter by administrative domain")
    p.add_argument("--hand", "--scribe", dest="hand", help="Filter by scribal hand")
    p.add_argument("--verified-only", action="store_true", help="Keep only verified occurrences")
    p.add_argument("--exact", action="store_true", help="Whole-token match")
    p.add_argument("--regex", action="store_true", help="Treat query as a regular expression")
    p.add_argument("--limit", type=int, default=25, help="Max occurrence contexts to display (default: 25)")
    p.add_argument("--cooccur-limit", type=int, default=15, help="Max co-occurring words/ideograms (default: 15)")
    p.add_argument("--json", action="store_true", help="Output JSON")
    p.set_defaults(func=cmd_context)

    p = sub.add_parser("site", help="All attestations or inscriptions from a Linear B site")
    p.add_argument("site", help="Site code or name (e.g., KN, Knossos, PY, TH, MY, KH)")
    p.add_argument("--series", help="Filter by tablet series or range")
    p.add_argument("--domain", help="Filter by administrative domain")
    p.add_argument("--hand", "--scribe", dest="hand", help="Filter by scribal hand")
    p.add_argument("--verified-only", action="store_true", help="Keep only verified inscriptions")
    p.add_argument("--docs", action="store_true", help="List inscriptions instead of word frequency table")
    p.add_argument("--limit", type=int, default=50)
    p.add_argument("--json", action="store_true", help="Output JSON")
    p.set_defaults(func=cmd_site)

    p = sub.add_parser("series", help="Browse a Linear B tablet series or range (e.g., Ta, Ap(1), Da-Dg)")
    p.add_argument("series", help="Series code, comma list, or range (e.g., Ta, Da-Dg, En,Eo)")
    p.add_argument("--site", help="Filter by site code or name")
    p.add_argument("--hand", "--scribe", dest="hand", help="Filter by scribal hand")
    p.add_argument("--verified-only", action="store_true", help="Keep only verified inscriptions")
    p.add_argument("--docs", action="store_true", help="List inscriptions instead of summary")
    p.add_argument("--limit", type=int, default=50)
    p.add_argument("--json", action="store_true", help="Output JSON")
    p.set_defaults(func=cmd_series)

    p = sub.add_parser("scribe", aliases=["hand"], help="List Linear B scribal hands, or one hand's tablets and shared words")
    p.add_argument("hand", nargs="?", help="Hand label (e.g., 103, H103, 138, H124-A)")
    p.add_argument("--site", help="Filter by site code or name")
    p.add_argument("--series", help="Filter by tablet series or range")
    p.add_argument("--verified-only", action="store_true", help="Keep only verified inscriptions")
    p.add_argument("--limit", type=int, default=50)
    p.add_argument("--json", action="store_true", help="Output JSON")
    p.set_defaults(func=cmd_scribe)

    p = sub.add_parser("word", aliases=["gloss"], help="Unified lookup across Linear B onomasticon and corpus attestations")
    p.add_argument("query", help="Word or substring (subscript-normalized)")
    p.add_argument("--exact", action="store_true", help="Exact token match only")
    p.add_argument("--site", help="Filter by site code or name")
    p.add_argument("--limit", type=int, default=20)
    p.add_argument("--json", action="store_true", help="Output JSON")
    p.set_defaults(func=cmd_word)

    p = sub.add_parser("ideogram", help="Search token windows around an ideogram/logogram string")
    p.add_argument("query")
    p.add_argument("--window", type=int, default=5)
    p.add_argument("--limit", type=int, default=50)
    p.add_argument("--site", help="Filter by site code or name")
    p.add_argument("--series", help="Filter by tablet series or range")
    p.add_argument("--verified-only", action="store_true", help="Keep only verified occurrences")
    p.add_argument("--cooccur", action="store_true", help="Include top co-occurring tokens")
    p.add_argument("--contexts", action="store_true", help="Use installed contextual ideogram occurrence layer")
    p.add_argument("--pretty", action="store_true", help="Human-readable output")
    p.add_argument("--json", action="store_true", help="JSON output (default)")
    p.set_defaults(func=cmd_ideogram)

    p = sub.add_parser("token", help="Query token attestations across shipped DAMOS corpus or contextual index")
    p.add_argument("query")
    p.add_argument("--contexts", action="store_true", help="Return occurrence rows, not just index summaries")
    p.add_argument("--related", action="store_true", help="Include normalized forms containing or contained by the query")
    p.add_argument("--exact", action="store_true", help="Exact normalized match only")
    p.add_argument("--site", help="Filter occurrences by site code or name")
    p.add_argument("--series", help="Filter occurrences by tablet series or range")
    p.add_argument("--hand", "--scribe", dest="hand", help="Filter occurrences by scribal hand")
    p.add_argument("--verified-only", action="store_true", help="Keep only verified occurrences")
    p.add_argument("--limit", type=int, default=25)
    p.add_argument("--pretty", action="store_true", help="Human-readable output")
    p.add_argument("--json", action="store_true", help="JSON output (default)")
    p.set_defaults(func=cmd_token)

    p = sub.add_parser("domain", help="Summarize contextual occurrences by administrative domain")
    p.add_argument("domain")
    p.add_argument("--site", help="Filter by site code or name")
    p.add_argument("--series", help="Filter by tablet series or range")
    p.add_argument("--verified-only", action="store_true", help="Keep only verified occurrences")
    p.add_argument("--pretty", action="store_true", help="Human-readable output")
    p.add_argument("--json", action="store_true", help="Accepted for compatibility; output is JSON unless --pretty")
    p.add_argument("--limit", type=int, default=25)
    p.set_defaults(func=cmd_domain)

    p = sub.add_parser("tokens", help="List most common tokens")
    p.add_argument("--site", help="Filter by site code or name")
    p.add_argument("--series", help="Filter by tablet series or range")
    p.add_argument("--verified-only", action="store_true", help="Keep only verified inscriptions")
    p.add_argument("--type", choices=("all", "syllabic", "ideogram"), default="all")
    p.add_argument("--limit", type=int, default=100)
    p.add_argument("--pretty", action="store_true", help="Human-readable output")
    p.add_argument("--json", action="store_true", help="JSON output (default)")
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
        choices=("any", "anatolian", "aegean", "semitic", "egyptian", "cypriot", "hurrian"),
        help="Filter by DMic I-II or DMic Supl. 2020 full-text non-Greek family tag",
    )
    p.add_argument(
        "--morph-tag",
        help="Filter by morphological tag (e.g., any, aegean_to_anthroponym, graeco_anatolian_interchange)",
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
