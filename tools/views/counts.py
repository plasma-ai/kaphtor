"""Every count the wiki prints, computed from the data files: documents, the census classes, complete translations,
the lexicon's tiers and the sign values.

A document groups the records that differ only in a side suffix (HT9a/HT9b, GO2r/GO2v, KNWc<24a>/<24b>). HT 154 A–N
are separate fragments in GORILA I, so HT154a…n stay apart, and HT154ja/jb are the two sides of fragment J. Keys
ending `.`, `ter` or `bis` are documents of their own.

The census sorts every document into one class against the published census (GORILA 1,427 + RILA-S1 107), using the
hand-curated sets in `census_classes.json`. The classes are taken in the order of CLASSES, first match wins.
"""
from __future__ import annotations

import collections
import re
from collections.abc import Iterable, Mapping
from typing import Any

SIDE = re.compile(r"^(.*\d)([a-h]|r|v)$")
FRAGMENT_SIDE = re.compile(r"^(HT154[a-n])([ab])$")
SLOT_SIDE = re.compile(r"^(.*<\d+)[a-h]>$")

CLASSES = (
    "outside the Linear A area", "RILA-S1 accepted", "RILA-S1 doubtful", "RILA-S1 listed, not counted",
    "published after 2023", "outside both editions", "GORILA, labelled", "GORILA, unlabelled", "unresolved",
)
DOCUMENT_SETS = ("published_after_2023", "outside_editions", "gorila_unlabelled", "unresolved")
TIERS = ("CONFIRMED", "PROBABLE", "CANDIDATE", "SPECULATIVE")


def doc_id(key: str) -> str:
    """The document a corpus key belongs to."""
    if key.startswith("HT154"):
        m = FRAGMENT_SIDE.match(key)
        return m.group(1) if m else key
    m = SLOT_SIDE.match(key)
    if m:
        return m.group(1) + ">"
    m = SIDE.match(key)
    return m.group(1) if m else key


def documents(corpus: dict) -> dict[str, list[str]]:
    """Document id -> its corpus keys, in corpus order."""
    groups: dict[str, list[str]] = collections.defaultdict(list)
    for key in corpus:
        groups[doc_id(key)].append(key)
    return dict(groups)


def _rila_keys(table: dict) -> set[str]:
    return {k for value in table.values() for k in (value["keys"] if isinstance(value, dict) else value)}


def classify(corpus: dict, classes: dict) -> dict[str, str]:
    """Document id -> census class. ValueError if the class file does not fit the corpus or a document fits no class."""
    groups = documents(corpus)
    accepted = _rila_keys(classes["rila_s1_accepted"])
    doubtful = _rila_keys(classes["rila_s1_doubtful"])
    listed = _rila_keys(classes["rila_s1_listed_not_counted"])
    missing = sorted((accepted | doubtful | listed) - set(corpus))
    if missing:
        raise ValueError(f"RILA-S1 keys not in the corpus: {missing}")
    sets = {name: set(classes[name]) for name in DOCUMENT_SETS}
    for i, a in enumerate(DOCUMENT_SETS):
        not_documents = sorted(sets[a] - set(groups))
        if not_documents:
            raise ValueError(f"{a}: not documents of the corpus: {not_documents}")
        for b in DOCUMENT_SETS[i + 1:]:
            if sets[a] & sets[b]:
                raise ValueError(f"{a} and {b} share {sorted(sets[a] & sets[b])}")
    for drop, keeper in classes["merged"].items():
        if drop in corpus or doc_id(keeper) not in groups:
            raise ValueError(f"merged record {drop} -> {keeper}: the second record is still held, or its keeper is not")
    outside_sites = set(classes["outside_area_sites"])

    def klass(document: str, keys: list[str]) -> str:
        if any(corpus[k].get("site") in outside_sites for k in keys):
            return "outside the Linear A area"
        for name, held in (("RILA-S1 accepted", accepted), ("RILA-S1 doubtful", doubtful),
                           ("RILA-S1 listed, not counted", listed)):
            if any(k in held for k in keys):
                return name
        if document in sets["published_after_2023"]:
            return "published after 2023"
        if document in sets["outside_editions"]:
            return "outside both editions"
        if any(corpus[k].get("source_provenance") == "GORILA" for k in keys):
            return "GORILA, labelled"
        if document in sets["gorila_unlabelled"]:
            return "GORILA, unlabelled"
        if document in sets["unresolved"]:
            return "unresolved"
        raise ValueError(f"document {document} ({', '.join(keys)}) fits no census class")

    return {document: klass(document, keys) for document, keys in groups.items()}


def census(corpus: dict, classes: dict) -> collections.Counter:
    """Documents per census class."""
    return collections.Counter(classify(corpus, classes).values())


def is_complete(entry: dict) -> bool:
    """A translation counts as complete when it has text and its status is not "incomplete"."""
    text = entry.get("translation") or entry.get("composite_translation") or ""
    return bool(str(text).strip()) and entry.get("status") != "incomplete"


def translation_counts(translations: dict) -> tuple[int, int]:
    """(complete, incomplete) over the `translations` sub-dict of translations.json."""
    complete = sum(1 for entry in translations.values() if is_complete(entry))
    return complete, len(translations) - complete


def lexicon_tiers(entries: Iterable[Mapping[str, Any]]) -> collections.Counter[Any]:
    """Lexicon entries per confidence label."""
    return collections.Counter(entry.get("confidence") for entry in entries)


def sign_value_counts(summary: Mapping[str, Any]) -> dict[str, int]:
    """The sign values of `resolution_summary` in sign_values.json, fractions left out: the `total` of resolved and
    proposed values, the `resolved` among them, and the `phonemic` and `logographic` values, resolved and proposed
    together."""
    proposed = summary["proposed"]
    return {"total": summary["total"] + proposed["phonemic_count"] + proposed["logogram_count"],
            "resolved": summary["total"],
            "phonemic": summary["phonemic_count"] + proposed["phonemic_count"],
            "logographic": summary["logogram_count"] + proposed["logogram_count"]}


from ..linear_a.validation import check_unread_signs as _cus
from ..linear_a.validation import check_unread_words as _cuw

_SUBSCRIPTS = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")
_NUMERAL_RE = re.compile(r"[\d/\.]+")
_DAMAGED_CHARS = ("[", "]", "?", "…", "(", "\U0001076b")
_AEGEAN_NUM_RE = re.compile(r"[\U00010100-\U0001013F]+")
_NON_LEX_EXCLUDED = frozenset({"DOUBLE MINA", "|||||||||||||", "*811"})


def _norm_token(token: str) -> str:
    return token.strip().translate(_SUBSCRIPTS).upper()


def _in_lex_or_split(nw: str, lex_forms: set[str]) -> bool:
    """True if `nw` matches `lex_forms` directly, after stripping a vessel/logogram prefix or suffix, splitting
    on an embedded Aegean numeral, or greedily segmenting into `>= 2`-sign lexicon words (mirroring
    `check_unread_words.py`)."""
    if nw in lex_forms:
        return True
    if "+" in nw or "-" not in nw:
        return False
    stripped = _cuw.PREFIX.sub("", nw)
    if stripped != nw and stripped in lex_forms:
        return True
    parts = [p for p in nw.split("-") if p and not _AEGEAN_NUM_RE.fullmatch(p)]
    core = [p for p in parts if p not in _cuw.LOGO]
    if len(core) >= 2 and "-".join(core) in lex_forms:
        return True
    if len(parts) >= 4:
        # Dynamic-programming segmentation into >= 2-sign words in lex_forms
        n = len(parts)
        dp = [False] * (n + 1)
        dp[0] = True
        for i in range(n):
            if not dp[i]:
                continue
            for j in range(i + 2, n + 1):
                if "-".join(parts[i:j]) in lex_forms:
                    dp[j] = True
        if dp[n]:
            return True
    return False


def intact_coverage(
    corpus: Mapping[str, Mapping[str, Any]],
    lexicon: Mapping[str, Mapping[str, Any]],
    onomasticon: Mapping[str, Mapping[str, Any]],
    translations: Mapping[str, Mapping[str, Any]],
    unread_signs: Mapping[str, Mapping[str, Any]] | None = None,
    excluded_words: Mapping[str, Any] | None = None,
) -> dict[str, tuple[int, ...]]:
    """Live intact-corpus coverage over `corpus.json` aligned with `check_unread_words.py` and
    `check_unread_signs.py`: excludes numerals, Unicode Linear A fractions, dividers, non-lexical artifacts,
    curated `word_parts` / `excluded` line-break stubs, and damaged tokens (including `\\U0001076b` in raw
    or aligned `words` arrays), and counts onomasticon entries only when they carry a non-empty `reading`.

    Returns exact `(lexicon_covered, combined_covered, total)` tuples for intact syllabic types/tokens and all intact
    non-numeral types/tokens, plus `(records_with_lex_syllabic, records_with_intact_syllabic)` and
    `(translated_corpus_records, total_corpus_records, intact_bearing_pool)`.
    """
    lex_forms: set[str] = set()
    for word, entry in lexicon.items():
        if (entry.get("confidence") or "").upper() == "REJECTED":
            continue
        lex_forms.add(_norm_token(word))
        for cf in entry.get("corpus_forms") or ():
            lex_forms.add(_norm_token(cf))

    ono_forms: set[str] = set()
    for tok, entry in onomasticon.items():
        rd = (entry.get("reading") or "").strip()
        if not rd or _cuw.NO_READING.search(rd):
            continue
        ono_forms.add(_norm_token(tok))
        if entry.get("normalized"):
            ono_forms.add(_norm_token(entry["normalized"]))

    tr_forms: set[str] = set()
    for rec in translations.values():
        raw = rec.get("raw") if isinstance(rec.get("raw"), Mapping) else rec
        words = raw.get("words") or ()
        items = words if isinstance(words, list) else ()
        for w in items:
            if not isinstance(w, Mapping):
                continue
            la = w.get("linear_a") or ""
            rd = (w.get("reading") or "").strip()
            gl = (w.get("gloss") or "").strip()
            if la and rd and rd not in ("?", "…", "—", "-") and not rd.startswith("?") and "unread" not in gl.lower():
                tr_forms.add(_norm_token(la))

    combined_forms = lex_forms | ono_forms | tr_forms
    excl_word_norm = {_norm_token(w) for w in (excluded_words or ())}
    word_parts_by_doc: dict[str, set[str]] = collections.defaultdict(set)
    for sign, entry in (unread_signs or {}).items():
        for doc_id in entry.get("word_parts") or ():
            word_parts_by_doc[doc_id].add(_norm_token(sign))

    syl_types: set[str] = set()
    all_types: set[str] = set()
    syl_lex_tok = syl_comb_tok = syl_tot_tok = 0
    all_lex_tok = all_comb_tok = all_tot_tok = 0
    rec_with_syl = rec_with_syl_lex = 0
    untranslated_intact_docs = 0

    for doc_key, rec in corpus.items():
        raw_list = rec.get("transliteratedWords") or ()
        uni_list = rec.get("words") or ()
        aligned = len(uni_list) == len(raw_list)
        doc_word_parts = word_parts_by_doc.get(doc_key, ())
        intact_items: list[str] = []
        for idx, raw_tok in enumerate(raw_list):
            if not raw_tok or _cus.is_counted(raw_tok) or _NUMERAL_RE.fullmatch(raw_tok):
                continue
            if "⁄" in raw_tok or "≈" in raw_tok:
                continue
            uni_tok = uni_list[idx] if aligned else ""
            if any(c in raw_tok for c in _DAMAGED_CHARS) or "\U0001076b" in uni_tok:
                continue
            nw = _norm_token(raw_tok)
            if not nw or _NUMERAL_RE.fullmatch(nw) or nw in _NON_LEX_EXCLUDED or nw in excl_word_norm:
                continue
            if nw in doc_word_parts:
                continue
            intact_items.append(nw)

        has_syl = False
        has_syl_lex = False
        for nw in intact_items:
            in_lex = _in_lex_or_split(nw, lex_forms)
            in_comb = in_lex or (nw in combined_forms)
            all_types.add(nw)
            all_tot_tok += 1
            if in_lex:
                all_lex_tok += 1
            if in_comb:
                all_comb_tok += 1
            if "+" not in nw and "-" in nw:
                has_syl = True
                syl_types.add(nw)
                syl_tot_tok += 1
                if in_lex:
                    has_syl_lex = True
                    syl_lex_tok += 1
                if in_comb:
                    syl_comb_tok += 1

        if has_syl:
            rec_with_syl += 1
            if has_syl_lex:
                rec_with_syl_lex += 1
        if doc_key not in translations and (len(intact_items) >= 2 or has_syl):
            untranslated_intact_docs += 1

    translated_in_corpus = sum(1 for k in corpus if k in translations)
    return {
        "syllabic_types": (sum(1 for w in syl_types if _in_lex_or_split(w, lex_forms)),
                           sum(1 for w in syl_types if _in_lex_or_split(w, lex_forms) or w in combined_forms),
                           len(syl_types)),
        "syllabic_tokens": (syl_lex_tok, syl_comb_tok, syl_tot_tok),
        "all_types": (sum(1 for w in all_types if _in_lex_or_split(w, lex_forms)),
                      sum(1 for w in all_types if _in_lex_or_split(w, lex_forms) or w in combined_forms),
                      len(all_types)),
        "all_tokens": (all_lex_tok, all_comb_tok, all_tot_tok),
        "syllabic_records": (rec_with_syl_lex, rec_with_syl),
        "translated_records": (translated_in_corpus, len(corpus), translated_in_corpus + untranslated_intact_docs),
    }
