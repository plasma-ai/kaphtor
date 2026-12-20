"""Shoresh v2 stratified five-family vocalized lexical index (`root_index_cv.v1.sqlite`).

Builds and loads a unified, duplicate-invariant, chronologically stratified lexical inventory
covering all five comparative families symmetrically:
  1. Semitic  (semitic_roots.json + contact lexica; strictly excludes `non_semitic` analogues!)
  2. Luwian   (luwian_roots.json — vocalized Proto-Luwian stems)
  3. Egyptian (egyptian_roots.json — Middle_Egyptian abjad + Coptic_Reflexes diachronic)
  4. Hurrian  (hurrian_roots.json — vocalized Hurrian stems)
  5. Hattic   (hattic_roots.json — vocalized Soysal stems)

Key guarantees:
  - Portable repo/skill-relative provenance paths (no absolute local home paths stored or leaked).
  - Full staleness verification (`IndexStaleError`): hashes key-logic code (`signs.py`, `scribal.py`,
    `lexicon.py`) + exact read data files (recording absent optional files as `"missing"`), with
    before/after TOCTOU verification and atomic `NamedTemporaryFile` replacement.
  - Clean analogue extraction via `semitic_root_schema.analogue_forms` + dialect/sigla blocklist.
  - Proper-name filtering checks `pos`, `onomastic`, `Category`, `Name_Elements`, AND `semantic_domain`.
  - Contact lexemes link to existing PS root clusters via `semitic_roots_ref` or exact consonantal
    root key matching before creating standalone clusters.
  - Strictly duplicate-invariant hierarchical prior conservation (`sum pi == 1.0`).

Pure Python standard library only.

Attribution: di Mino
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import re
import sqlite3
import tempfile
from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

try:
    from ..root_index import NON_SEMITIC
    from ..semitic_root_schema import analogue_forms, is_analogue_language_key
except ImportError:
    import sys

    sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
    from tools.core.root_index import NON_SEMITIC
    from tools.core.semitic_root_schema import analogue_forms, is_analogue_language_key

try:
    from ...paths import CACHE, CONTACT_DATA, LINEAR_A_DATA, SEMITIC_ROOTS_DATA
    from ...paths import REPO as BASE_ROOT
except ImportError:
    BASE_ROOT = Path(__file__).resolve().parents[2]
    LINEAR_A_DATA = BASE_ROOT / "data"
    SEMITIC_ROOTS_DATA = BASE_ROOT / "data"
    CONTACT_DATA = BASE_ROOT / "data" / "contact"
    CACHE = BASE_ROOT / "data"

from .scribal import (
    PROV_ABJAD,
    PROV_ATTESTED,
    PROV_RECONSTRUCTED,
    SourceUnit,
    canonical_aegean_signatures,
    morphological_realizations,
    tokenize_source_form,
)

SCHEMA_VERSION = 2
DEFAULT_CV_INDEX = CACHE / "root_index_cv.v1.sqlite"
MISSING = "missing"

FAMILIES: tuple[str, ...] = ("semitic", "luwian", "egyptian", "hurrian", "hattic")
STRATA: tuple[str, ...] = ("ba_attested", "ba_reconstructible", "diachronic")

_HERE = Path(__file__).resolve().parent
KEY_LOGIC_FILES: tuple[Path, ...] = (
    _HERE / "signs.py",
    _HERE / "scribal.py",
    _HERE / "lexicon.py",
)

# Chronological stratum classification for Semitic languages/lexica
_BA_ATTESTED_SEMITIC = frozenset({
    "Akkadian", "Ugaritic", "Eblaitic", "Eblaite", "Amorite", "Canaanite", "Amarna",
    "Emar", "Palaeosyrian", "East Semitic", "Old Akkadian", "Old Babylonian", "Mari",
})
_BA_RECONSTRUCTIBLE_SEMITIC = frozenset({
    "Proto-Semitic", "Hebrew", "Phoenician", "Punic", "Moabite", "Ammonite",
    "Aramaic", "Biblical Aramaic", "Old Aramaic", "Imperial Aramaic", "Egyptian Aramaic",
})

_ONOMASTIC_TAGS = frozenset({
    "personal_name", "proper_noun", "GN", "PN", "DN", "RN", "TN", "toponym",
    "divine_name", "ethnonym", "name_element", "royal_name", "divine_epithet", "ethnic",
})

# Dialect sigla, Akkadian period abbreviations, and English philological prose words
# that must NEVER be ingested as Semitic lexical forms from Analogues strings.
_SIGLA_STOPWORDS = frozenset({
    "in", "of", "on", "to", "as", "or", "by", "at", "an", "is", "be", "no", "so", "if",
    "cf", "pl", "sg", "du", "f", "m", "n", "v", "adj", "adv", "prep", "conj", "inf", "var",
    "also", "from", "with", "and", "the", "for", "see", "not", "old", "new", "late", "early",
    "emph", "fem", "masc", "stat", "abs", "const", "voc", "act", "pass", "caus", "refl", "denom",
    "oakk", "oa", "ob", "ma", "mb", "na", "nb", "sb", "ll", "ea", "lb", "mari", "emar", "nuzi",
    "sab", "min", "qat", "had", "zwy", "sel", "wol", "cha", "sod", "mal", "off", "pb", "eg",
    "jpa", "jba", "cpa", "syr", "aram", "heb", "arab", "akk", "ug", "phn", "pun", "eth", "gez",
    "tig", "tna", "amh", "gur", "har", "meh", "jib", "soq", "hars", "msa", "esa", "nws", "ps",
    "safaitic", "taymanitic", "dadanitic", "lihyanitic", "thamudic", "hismaic", "bathari",
    "harsusi", "hobyot", "mishnaic", "targumic", "talmudic", "classical", "modern", "biblical",
    "dn", "gn", "pn", "tn", "rn", "cad", "halot", "dulat", "ahw", "sed", "leslau",
    "amarna", "ancient", "apoc", "arabian", "aramaic", "arm.-eg", "biella", "central", "chr-pal",
    "d-stem", "g-stem", "š-stem", "n-stem", "gt-stem", "dt-stem", "d.-alla", "dat.modhad",
    "dathina", "dhofar", "eg.-arm", "eg.-syll", "egyptian", "emparm", "endegeñ", "epigraphic",
    "gye", "jewish", "jparam", "lane", "lgz", "maʕlula", "maʿlula", "maʿīn", "mlaḥso", "modyem",
    "n.-syr", "n.heb", "n.pu", "nassyr", "nabataean", "neo-pun", "neo-punic", "neo-syriac",
    "oarm", "post-biblical", "qadhub", "qalan-b", "qalan-v", "qalan.-v", "qumran", "quranic",
    "sakk", "samalian", "samaritan", "spanish", "syrian", "taanach", "taʿnak", "vte", "yemeni", "zw",
})

# Contact lexica specification (open + optional private lexica; absent files recorded as "missing")
_CONTACT_SPECS: tuple[tuple[str, str, str, tuple[str, ...], bool], ...] = (
    # (filename, language, stratum, field_priority, force_abjad_default)
    ("akkadian_lexicon.jsonl", "Akkadian", "ba_attested", ("form_original", "headword", "form", "normalized"), False),
    ("cad_headwords.jsonl", "Akkadian", "ba_attested", ("headword", "form_original", "form", "normalized"), False),
    ("amarna_canaanite.jsonl", "Canaanite", "ba_attested", ("form", "form_original", "normalized"), False),
    ("amorite_vocabulary.jsonl", "Amorite", "ba_attested", ("form_original", "form", "root"), False),
    ("ugaritic_lexicon.jsonl", "Ugaritic", "ba_attested", ("syllabic_transcription", "normalized", "form"), True),
    ("hebrew_lexicon.jsonl", "Hebrew", "ba_reconstructible", ("form_original", "headword", "form", "normalized"), False),
    ("phoenician_lexicon.jsonl", "Phoenician", "ba_reconstructible", ("normalized", "root"), True),
    ("aramaic_lexicon.jsonl", "Aramaic", "ba_reconstructible", ("normalized", "root"), True),
)


class IndexStaleError(RuntimeError):
    """Raised when `root_index_cv.v1.sqlite` is stale or has an incompatible schema version."""


def _roots_records(doc: dict[str, Any] | list[dict[str, Any]]) -> list[dict[str, Any]]:
    if isinstance(doc, list):
        return doc
    if doc.get("schema_version") == 2:
        return [
            {
                "Number": r["id"],
                "Proto-Semitic": r["ps"],
                "Meaning": r["meaning"],
                "Analogues": {x["lang"]: x["text"] for x in r["reflexes"] if "text" in x},
            }
            for r in doc["roots"]
        ]
    raise ValueError(f"unsupported semitic_roots schema: {doc.get('schema_version')}")


_ARAMAIC_NON_PN_CAPS = frozenset({"I", "God", "Passover"})


def _is_onomastic_entry(entry: dict[str, Any], *, language: str = "") -> bool:
    """Unified proper-name detector across Semitic and all four competitor families."""
    if entry.get("onomastic") or entry.get("Name_Elements"):
        return True
    pos = str(entry.get("pos") or "")
    if pos in _ONOMASTIC_TAGS:
        return True
    meaning = str(entry.get("Meaning") or entry.get("meaning") or entry.get("gloss") or "").strip()
    if re.search(r"\((?:PN|GN|DN|TN|RN|name)\)", meaning, re.IGNORECASE):
        return True
    # Biblical Aramaic proper nouns & ethnics in aramaic_lexicon.jsonl carry TitleCase single/hyphenated glosses
    if (
        language == "Aramaic"
        and meaning
        and meaning not in _ARAMAIC_NON_PN_CAPS
        and re.match(r"^[A-Z][a-z]+(?:-[A-Z][a-z]+)*$", meaning)
    ):
        return True
    # Unflagged divine/personal/toponym entries in akkadian_lexicon.jsonl have pos=None & capitalized headword
    if language == "Akkadian" and not pos:
        head = str(entry.get("form_original") or entry.get("headword") or entry.get("form") or "").strip()
        if head and head[0].isupper():
            return True
    for fld in ("Category", "semantic_field", "semantic_domain"):
        val = entry.get(fld)
        if isinstance(val, str):
            toks = {t.strip() for t in val.split(",") if t.strip()}
            if toks & _ONOMASTIC_TAGS:
                return True
        elif isinstance(val, (list, tuple, set)):
            if {str(x) for x in val} & _ONOMASTIC_TAGS:
                return True
    return False


def classify_semitic_stratum(language: str) -> str:
    if language in _BA_ATTESTED_SEMITIC:
        return "ba_attested"
    if language in _BA_RECONSTRUCTIBLE_SEMITIC:
        return "ba_reconstructible"
    return "diachronic"


def active_strata_for(stratum: str) -> frozenset[str]:
    if stratum == "ba_attested":
        return frozenset({"ba_attested"})
    if stratum == "ba_reconstructible":
        return frozenset({"ba_attested", "ba_reconstructible"})
    if stratum in ("diachronic", "all"):
        return frozenset(STRATA)
    raise ValueError(f"unknown stratum {stratum!r}; choose from ba_attested, ba_reconstructible, diachronic, all")


@dataclass(frozen=True)
class FormEntry:
    """One deduplicated, compiled realization belonging to a cluster."""
    family: str
    stratum: str
    cluster_id: str
    branch: str
    form_raw: str
    meaning: str
    provenance: str
    morph_rule: str
    units: tuple[SourceUnit, ...]
    signatures: tuple[tuple[str, ...], ...]
    log_prior: float


@dataclass
class CompiledFamilySpace:
    """In-memory compiled forward-scoring space for one family under a chosen stratum scope."""
    family: str
    stratum_scope: str
    n_clusters: int
    entries: tuple[FormEntry, ...]
    by_sig: dict[tuple[str, ...], list[int]]
    by_sig_del1: dict[tuple[str, ...], list[int]]
    by_unit_len: dict[int, list[int]]
    pattern_priors: dict[tuple[tuple[SourceUnit, ...], str], float]
    pattern_by_sig: dict[tuple[str, ...], list[tuple[tuple[SourceUnit, ...], str]]]
    pattern_by_del1: dict[tuple[str, ...], list[tuple[tuple[SourceUnit, ...], str]]]
    cluster_meanings: dict[str, str]
    cluster_glosses: dict[str, tuple[str, ...]]


def _del1(sig: tuple[str, ...]) -> set[tuple[str, ...]]:
    return {sig[:i] + sig[i + 1:] for i in range(len(sig))} if len(sig) >= 2 else set()


def _logsumexp(vals: Iterable[float]) -> float:
    arr = [v for v in vals if v > -math.inf]
    if not arr:
        return -math.inf
    m = max(arr)
    return m + math.log(sum(math.exp(v - m) for v in arr))


def compile_family_space(
    family: str,
    raw_records: list[tuple[str, str, str, str, str, str, str, tuple[SourceUnit, ...], float]],
    *,
    stratum_scope: str = "ba_reconstructible",
) -> CompiledFamilySpace:
    """Compile raw records into a strictly duplicate-invariant, order-independent CompiledFamilySpace."""
    allowed = active_strata_for(stratum_scope)
    clusters: dict[str, dict[str, dict[tuple[tuple[SourceUnit, ...], str], tuple[str, str, str, str, float]]]] = {}
    cluster_meanings: dict[str, str] = {}
    gloss_sets: dict[str, set[str]] = {}

    for stratum, cid, branch, form_raw, meaning, prov, morph_rule, units, morph_w in raw_records:
        if stratum not in allowed or not units:
            continue
        if meaning:
            gloss_sets.setdefault(cid, set()).add(meaning)
            if cid not in cluster_meanings or len(meaning) > len(cluster_meanings[cid]):
                cluster_meanings[cid] = meaning
        b_map = clusters.setdefault(cid, {}).setdefault(branch, {})
        ukey = (units, prov)
        if ukey not in b_map:
            b_map[ukey] = (stratum, form_raw, meaning, morph_rule, morph_w)
        else:
            # Order-independent & strictly duplicate-invariant: always preserve max(old_w, morph_w)
            old_s, old_f, old_m, old_r, old_w = b_map[ukey]
            best_w = max(old_w, morph_w)
            best_m = meaning if len(meaning) > len(old_m) else old_m
            best_f = form_raw if morph_w > old_w else old_f
            best_r = morph_rule if morph_w > old_w else old_r
            b_map[ukey] = (old_s, best_f, best_m, best_r, best_w)

    n_clusters = len(clusters)
    if n_clusters == 0:
        return CompiledFamilySpace(family, stratum_scope, 0, (), {}, {}, {}, {}, {}, {}, {}, {})

    log_pi_r = -math.log(n_clusters)
    entries: list[FormEntry] = []

    for cid in sorted(clusters):
        branches = clusters[cid]
        log_pi_b = -math.log(len(branches))
        for branch in sorted(branches):
            forms_map = branches[branch]
            total_w = sum(v[4] for v in forms_map.values()) or 1.0
            for (units, prov), (stratum, form_raw, meaning, morph_rule, w) in forms_map.items():
                log_p = log_pi_r + log_pi_b + math.log(w / total_w)
                sigs = tuple(sorted(canonical_aegean_signatures(units, family)))
                entries.append(FormEntry(
                    family=family,
                    stratum=stratum,
                    cluster_id=cid,
                    branch=branch,
                    form_raw=form_raw,
                    meaning=meaning or cluster_meanings.get(cid, ""),
                    provenance=prov,
                    morph_rule=morph_rule,
                    units=units,
                    signatures=sigs,
                    log_prior=log_p,
                ))

    by_sig: dict[tuple[str, ...], list[int]] = {}
    by_sig_del1: dict[tuple[str, ...], list[int]] = {}
    by_unit_len: dict[int, list[int]] = {}
    pat_masses: dict[tuple[tuple[SourceUnit, ...], str], list[float]] = {}
    pat_sigs_map: dict[tuple[tuple[SourceUnit, ...], str], set[tuple[str, ...]]] = {}

    for idx, e in enumerate(entries):
        by_unit_len.setdefault(len(e.units), []).append(idx)
        pkey = (e.units, e.provenance)
        pat_masses.setdefault(pkey, []).append(e.log_prior)
        ps = pat_sigs_map.setdefault(pkey, set())
        seen_del1: set[tuple[str, ...]] = set()
        for sig in e.signatures:
            by_sig.setdefault(sig, []).append(idx)
            ps.add(sig)
            for d1 in _del1(sig):
                if d1 not in seen_del1:
                    by_sig_del1.setdefault(d1, []).append(idx)
                    seen_del1.add(d1)

    pattern_priors: dict[tuple[tuple[SourceUnit, ...], str], float] = {
        pk: _logsumexp(lps) for pk, lps in pat_masses.items()
    }
    pattern_by_sig: dict[tuple[str, ...], list[tuple[tuple[SourceUnit, ...], str]]] = {}
    pattern_by_del1: dict[tuple[str, ...], list[tuple[tuple[SourceUnit, ...], str]]] = {}
    for pk, sigs in pat_sigs_map.items():
        seen_d1: set[tuple[str, ...]] = set()
        for sig in sigs:
            pattern_by_sig.setdefault(sig, []).append(pk)
            for d1 in _del1(sig):
                if d1 not in seen_d1:
                    pattern_by_del1.setdefault(d1, []).append(pk)
                    seen_d1.add(d1)

    cluster_glosses = {cid: tuple(sorted(gs)) for cid, gs in gloss_sets.items()}
    return CompiledFamilySpace(
        family=family,
        stratum_scope=stratum_scope,
        n_clusters=n_clusters,
        entries=tuple(entries),
        by_sig=by_sig,
        by_sig_del1=by_sig_del1,
        by_unit_len=by_unit_len,
        pattern_priors=pattern_priors,
        pattern_by_sig=pattern_by_sig,
        pattern_by_del1=pattern_by_del1,
        cluster_meanings=cluster_meanings,
        cluster_glosses=cluster_glosses,
    )


# ---------------------------------------------------------------------------
# Clean extractors from kaphtor / linear-a-decipherment data files
# ---------------------------------------------------------------------------

def _is_valid_headform(tok: str) -> bool:
    """Reject dialect sigla, period codes, ALL-CAPS abbreviations, Egyptological '=' group-writing, and prose."""
    t = tok.strip(".:!?*'-")
    if len(t) < 2 or " " in t or "=" in t:
        return False
    if t.isupper() and len(t) <= 5 and t.isascii():
        return False
    # Reject ALL-CAPS dot-separated Sumerograms (e.g. SA.GÁZ, GIŠ.BAL, LU.MES.MA.AZ.ZA)
    if "." in t:
        alpha_chars = [ch for ch in t if ch.isalpha()]
        if alpha_chars and all(ch.isupper() for ch in alpha_chars):
            return False
    low = t.lower()
    if low in _SIGLA_STOPWORDS:
        return False
    # Reject bare numbers or citation ranges
    return bool(re.search(r"[a-zšṣṭḥḫṯḏġʾʿʔʕ\u05d0-\u05ea]", low))


_EG_SYLL_RE = re.compile(r"\beg\.?-?\s*syll\.?\b", re.IGNORECASE)


def _extract_eg_syll_reconstructions(clause: str) -> list[str]:
    """Extract reconstructed Canaanite/Semitic forms from /.../ or [*...] inside an EG SYLL (Hoch) clause.

    Raw Egyptological syllabic group-writing (e.g. `ḏa=ra=ʿa`, `ga=ra=ta`, `pa₂=ra=ku`, `ṯu=pi₂=-r`)
    uses Egyptological consonant conventions (ḏ=/ṣ,z,ṯ̣/, ṯ=/s,š/, g=/k/, p=/b/) that must NEVER be
    tokenized as Semitic phonemes; only the philologist's reconstructed Semitic /.../ form is valid.
    """
    blocks = re.findall(r"/([^/]+)/|\[\*([^\]]+)\]", clause)
    out: list[str] = []
    seen: set[str] = set()
    for slash_grp, bracket_grp in blocks:
        body = slash_grp or bracket_grp
        for part in re.split(r"[,;]", body):
            tok = part.strip().lstrip("*").rstrip("?.,;:! ")
            tok = tok.split(" ")[0].strip(".:!?*[]()")
            if _is_valid_headform(tok) and tok not in seen:
                seen.add(tok)
                out.append(tok)
    return out


def _extract_analogue_headforms(text: str, number: str, language: str) -> list[str]:
    """Extract clean lexical headforms using `semitic_root_schema.analogue_forms` + EG SYLL & sigla filters."""
    if not text or not isinstance(text, str):
        return []
    out: list[str] = []
    seen: set[str] = set()

    def _add(tok: str) -> None:
        t = tok.strip().split(" ")[0].strip(".:!?*")
        if _is_valid_headform(t) and t not in seen:
            seen.add(t)
            out.append(t)

    if _EG_SYLL_RE.search(text):
        for clause in text.split(";"):
            c = clause.strip()
            if not c:
                continue
            if _EG_SYLL_RE.search(c) or "=" in c:
                for rf in _extract_eg_syll_reconstructions(c):
                    _add(rf)
            else:
                try:
                    forms, _ = analogue_forms(c, number, language)
                except (ValueError, KeyError, TypeError, AttributeError):
                    forms = []
                for f in forms:
                    _add(f)
        return out[:3]

    try:
        forms, _ = analogue_forms(text, number, language)
    except (ValueError, KeyError, TypeError, AttributeError):
        forms = []
    for f in forms:
        _add(f)
    return out[:3]


def _consonantal_root_key(segs: list[tuple[str, bool]]) -> str:
    return "".join(t for t, iv in segs if not iv)


def _looks_like_space_stripped_english(s: str) -> bool:
    """Reject corrupted space-stripped English prose phrases in legacy normalized fields."""
    if not s.isascii() or not s.isalpha():
        return False
    return len(s) >= 13 and any(w in s.lower() for w in ("paraphrase", "particle", "emphatic", "enclitic", "english", "unknown", "uncertain"))


def _load_semitic_raw(
    roots_path: Path,
    contact_dir: Path | None,
    *,
    exclude_numbers: frozenset[str] = frozenset(),
    names: bool = False,
) -> list[tuple[str, str, str, str, str, str, str, tuple[SourceUnit, ...], float]]:
    """Load stratified Semitic forms. Strictly excludes `non_semitic` branch and proper names."""
    rows: list[tuple[str, str, str, str, str, str, str, tuple[SourceUnit, ...], float]] = []
    ps_root_to_num: dict[str, str] = {}

    if roots_path.exists():
        records = _roots_records(json.loads(roots_path.read_text(encoding="utf-8")))
        for rec in records:
            num = str(rec.get("Number") or "")
            if not num or num in exclude_numbers:
                continue
            meaning = str(rec.get("Meaning") or "")
            ps = str(rec.get("Proto-Semitic") or "")
            if ps:
                tok = tokenize_source_form(ps, family="semitic")
                if tok:
                    segs, _ = tok
                    rkey = _consonantal_root_key(segs)
                    if len(rkey) >= 2 and rkey not in ps_root_to_num:
                        ps_root_to_num[rkey] = num
                    prov = PROV_RECONSTRUCTED if any(iv for _, iv in segs) else PROV_ABJAD
                    is_stem = ps.rstrip().endswith("-") or ps.lstrip().startswith("*")
                    for units, w, mrule in morphological_realizations(
                        segs, "semitic", prov, branch="PS", is_stem=is_stem
                    ):
                        rows.append(("ba_reconstructible", num, "PS", ps, meaning, prov, mrule, units, w))

            for lang, text in (rec.get("Analogues") or {}).items():
                if not is_analogue_language_key(lang) or lang in NON_SEMITIC:
                    continue
                if not isinstance(text, str) or not text.strip():
                    continue
                stratum = classify_semitic_stratum(lang)
                force_abj = lang in ("Ugaritic", "Phoenician", "Punic", "Epigraphic South Arabian", "Pre-Islamic North Arabian")
                for hf in _extract_analogue_headforms(text, num, lang):
                    tok = tokenize_source_form(hf, family="semitic", force_abjad=force_abj)
                    if not tok:
                        continue
                    segs, prov_hint = tok
                    prov = PROV_ATTESTED if prov_hint != PROV_ABJAD else PROV_ABJAD
                    for units, w, mrule in morphological_realizations(
                        segs, "semitic", prov, branch=lang, is_stem=hf.endswith("-")
                    ):
                        rows.append((stratum, num, lang, hf, meaning, prov, mrule, units, w))

    if contact_dir and contact_dir.exists():
        for fname, lang, stratum, fields, default_abjad in _CONTACT_SPECS:
            fp = contact_dir / fname
            if not fp.exists():
                continue
            for idx, line in enumerate(fp.read_text(encoding="utf-8").splitlines(), 1):
                if not line.strip():
                    continue
                try:
                    rec = json.loads(line)
                except ValueError:
                    continue
                if rec.get("ghost"):
                    continue
                if not names and _is_onomastic_entry(rec, language=lang):
                    continue

                # Pick best form field (respecting vocalized syllabic_transcription for Ugaritic!)
                chosen_field = ""
                form_val = ""
                for f in fields:
                    v = rec.get(f)
                    if isinstance(v, str) and v.strip():
                        chosen_field = f
                        form_val = v.strip()
                        break
                if not form_val or _looks_like_space_stripped_english(form_val):
                    continue
                # Reject multi-word English prose motifs or dialect/source labels even when names=True
                if len(form_val.split()) >= 3 or form_val.strip(".:!?*'-").lower() in _SIGLA_STOPWORDS:
                    continue

                force_abj = default_abjad and chosen_field != "syllabic_transcription"
                tok = tokenize_source_form(form_val, family="semitic", force_abjad=force_abj)
                if not tok:
                    continue
                segs, prov_hint = tok
                n_cons = sum(1 for _, iv in segs if not iv)
                if n_cons < 2:
                    continue

                # Link to existing PS root cluster: fk -> exact root match -> normalized root key
                refs = rec.get("semitic_roots_ref")
                if isinstance(refs, list) and refs:
                    cid = str(refs[0])
                elif isinstance(refs, (str, int)) and str(refs).strip():
                    cid = str(refs).strip()
                else:
                    rkey = _consonantal_root_key(segs)
                    raw_root = str(rec.get("root") or rec.get("root_consonants") or "").strip().lower()
                    raw_root = re.sub(r"[^a-zšṣṭḥḫṯḏġʾʿ]", "", raw_root)
                    if raw_root and raw_root in ps_root_to_num:
                        cid = ps_root_to_num[raw_root]
                    elif rkey in ps_root_to_num:
                        cid = ps_root_to_num[rkey]
                    elif len(raw_root) >= 2:
                        cid = f"root:{raw_root}"
                    elif len(rkey) >= 2:
                        cid = f"root:{rkey}"
                    else:
                        cid = f"{lang.lower()}:{rec.get('id') or idx}"
                if cid in exclude_numbers:
                    continue

                meaning = str(rec.get("meaning") or rec.get("gloss") or "")
                is_stem = form_val.endswith("-")
                for units, w, mrule in morphological_realizations(
                    segs, "semitic", prov_hint, branch=lang, is_stem=is_stem
                ):
                    rows.append((stratum, cid, lang, form_val, meaning, prov_hint, mrule, units, w))
    return rows


def _load_competitor_raw(
    family: str,
    path: Path,
    *,
    names: bool = False,
) -> list[tuple[str, str, str, str, str, str, str, tuple[SourceUnit, ...], float]]:
    """Load vocalized (Luwian, Hurrian, Hattic) or abjad+Coptic (Egyptian) competitor inventory."""
    if not path.exists():
        return []
    entries = json.loads(path.read_text(encoding="utf-8"))
    rows: list[tuple[str, str, str, str, str, str, str, tuple[SourceUnit, ...], float]] = []

    field_map = {
        "luwian": ("Proto-Luwian", "ba_attested", PROV_RECONSTRUCTED),
        "hurrian": ("Hurrian", "ba_attested", PROV_ATTESTED),
        "hattic": ("Hattic", "ba_attested", PROV_ATTESTED),
        "egyptian": ("Middle_Egyptian", "ba_attested", PROV_ABJAD),
    }
    form_field, default_stratum, default_prov = field_map[family]

    for e in entries:
        if not names and _is_onomastic_entry(e):
            continue
        cid = str(e.get("Number") or "")
        if not cid:
            continue
        meaning = str(e.get("Meaning") or "")
        raw_form = str(e.get(form_field) or e.get("Consonantal_Root") or "").strip()
        if raw_form:
            tok = tokenize_source_form(raw_form, family=family, force_abjad=(family == "egyptian"))
            if tok:
                segs, prov_hint = tok
                prov = PROV_ABJAD if (family == "egyptian" or prov_hint == PROV_ABJAD) else default_prov
                n_cons = sum(1 for _, iv in segs if not iv)
                if n_cons >= 2:
                    is_stem = raw_form.rstrip().endswith("-")
                    for units, w, mrule in morphological_realizations(
                        segs, family, prov, branch=family, is_stem=is_stem
                    ):
                        rows.append((default_stratum, cid, family, raw_form, meaning, prov, mrule, units, w))

        # Egyptian Coptic reflexes -> diachronic stratum (handles nested dict {'forms': {'Sahidic': ...}} or list)
        if family == "egyptian" and e.get("Coptic_Reflexes"):
            coptic = e["Coptic_Reflexes"]
            c_forms: list[str] = []
            if isinstance(coptic, dict):
                forms_obj = coptic.get("forms", coptic)
                if isinstance(forms_obj, dict):
                    c_forms = [str(v) for v in forms_obj.values() if isinstance(v, str)]
                elif isinstance(forms_obj, list):
                    c_forms = [str(v) for v in forms_obj if isinstance(v, str)]
            elif isinstance(coptic, list):
                c_forms = [str(v) for v in coptic if isinstance(v, str)]
            elif isinstance(coptic, str):
                c_forms = [coptic]
            for cf in c_forms[:3]:
                tok = tokenize_source_form(cf, family="egyptian")
                if tok:
                    segs, prov_hint = tok
                    if prov_hint != PROV_ABJAD and sum(1 for _, iv in segs if not iv) >= 2:
                        for units, w, mrule in morphological_realizations(segs, "egyptian", PROV_ATTESTED, branch="Coptic"):
                            rows.append(("diachronic", cid, "Coptic", cf, meaning, PROV_ATTESTED, mrule, units, w))
    return rows


# ---------------------------------------------------------------------------
# SQLite persistence (`root_index_cv.v1.sqlite`) with staleness & portable paths
# ---------------------------------------------------------------------------

_SQL_SCHEMA = """
CREATE TABLE provenance (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE cv_forms (
    id INTEGER PRIMARY KEY,
    family TEXT NOT NULL,
    stratum TEXT NOT NULL,
    cluster_id TEXT NOT NULL,
    branch TEXT NOT NULL,
    form_raw TEXT NOT NULL,
    meaning TEXT NOT NULL,
    provenance TEXT NOT NULL,
    morph_rule TEXT NOT NULL,
    units_json TEXT NOT NULL,
    morph_weight REAL NOT NULL
);
CREATE INDEX idx_cv_family_stratum ON cv_forms (family, stratum);
"""


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _portable(path: Path, base: Path = BASE_ROOT) -> str:
    """Store repo/skill-relative paths so no private home-directory paths leak into SQLite or JSON."""
    rp = path.resolve()
    try:
        return str(rp.relative_to(base.resolve()))
    except ValueError:
        return rp.name


def _resolve_portable(stored: str, base: Path = BASE_ROOT) -> Path:
    p = Path(stored)
    return p if p.is_absolute() else (base / p)


def _units_to_json(units: tuple[SourceUnit, ...]) -> str:
    return json.dumps(
        [[u.consonant, u.vowel, u.role, list(u.echo_vowels)] for u in units],
        ensure_ascii=False,
        separators=(",", ":"),
    )


def _units_from_json(raw: str) -> tuple[SourceUnit, ...]:
    return tuple(SourceUnit(r[0], r[1], r[2], tuple(r[3])) for r in json.loads(raw))


def _tracked_input_hashes(
    roots_path: Path,
    contact_dir: Path | None,
    competitor_dir: Path,
) -> tuple[dict[str, str], dict[str, str]]:
    """Return (key_logic_hashes, data_hashes) using portable repo-relative keys."""
    code_hashes = {_portable(p): (_sha256_file(p) if p.exists() else MISSING) for p in KEY_LOGIC_FILES}
    data_hashes: dict[str, str] = {}
    data_hashes[_portable(roots_path)] = _sha256_file(roots_path) if roots_path.exists() else MISSING
    for fam in ("luwian", "egyptian", "hurrian", "hattic"):
        p = competitor_dir / f"{fam}_roots.json"
        data_hashes[_portable(p)] = _sha256_file(p) if p.exists() else MISSING
    if contact_dir is not None:
        for fname, *_ in _CONTACT_SPECS:
            p = contact_dir / fname
            data_hashes[_portable(p)] = _sha256_file(p) if p.exists() else MISSING
    return code_hashes, data_hashes


def stale_cv_inputs(index_path: Path = DEFAULT_CV_INDEX, *, base: Path = BASE_ROOT) -> list[str]:
    """Return portable paths of code or data inputs whose SHA-256 changed since the CV index was built."""
    conn = sqlite3.connect(index_path.resolve().as_uri() + "?mode=ro", uri=True)
    try:
        prov = {k: json.loads(v) for k, v in conn.execute("SELECT key, value FROM provenance")}
    finally:
        conn.close()
    if prov.get("schema_version") != SCHEMA_VERSION:
        return [f"schema_version:{prov.get('schema_version')}!=expected:{SCHEMA_VERSION}"]
    stored = {**prov.get("code_sha256", {}), **prov.get("input_sha256", {})}
    drifted: list[str] = []
    for rel, expected in sorted(stored.items()):
        fp = _resolve_portable(rel, base)
        now = _sha256_file(fp) if fp.exists() else MISSING
        if now != expected:
            drifted.append(rel)
    return drifted


def build_cv_index(
    out_path: Path = DEFAULT_CV_INDEX,
    *,
    roots_path: Path = SEMITIC_ROOTS_DATA / "semitic_roots.json",
    contact_dir: Path | None = CONTACT_DATA,
    competitor_dir: Path = LINEAR_A_DATA,
    exclude_numbers: frozenset[str] = frozenset(),
    names: bool = False,
    overwrite: bool = False,
    allow_missing: bool = False,
) -> dict[str, Any]:
    """Build `root_index_cv.v1.sqlite` atomically with TOCTOU verification and portable provenance."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if out_path.exists() and not overwrite:
        raise FileExistsError(f"{out_path} exists; pass overwrite=True to replace")

    required = [roots_path, *(competitor_dir / f"{f}_roots.json" for f in ("luwian", "egyptian", "hurrian", "hattic"))]
    missing_req = [p for p in required if not p.exists()]
    if missing_req and not allow_missing:
        raise FileNotFoundError("required root file(s) missing: " + ", ".join(str(p) for p in missing_req))

    code_before, data_before = _tracked_input_hashes(roots_path, contact_dir, competitor_dir)

    fd, tmp_name = tempfile.mkstemp(dir=out_path.parent, prefix=".root_index_cv.", suffix=".tmp")
    os.close(fd)
    tmp = Path(tmp_name)

    conn = sqlite3.connect(tmp)
    try:
        conn.executescript(_SQL_SCHEMA)
        counts: dict[str, dict[str, int]] = {}
        all_insert: list[tuple] = []

        sem_rows = _load_semitic_raw(roots_path, contact_dir, exclude_numbers=exclude_numbers, names=names)
        counts["semitic"] = dict(Counter(r[0] for r in sem_rows))
        for stratum, cid, branch, form_raw, meaning, prov, mrule, units, w in sem_rows:
            all_insert.append(("semitic", stratum, cid, branch, form_raw, meaning, prov, mrule, _units_to_json(units), w))

        for fam in ("luwian", "egyptian", "hurrian", "hattic"):
            c_rows = _load_competitor_raw(fam, competitor_dir / f"{fam}_roots.json", names=names)
            counts[fam] = dict(Counter(r[0] for r in c_rows))
            for stratum, cid, branch, form_raw, meaning, prov, mrule, units, w in c_rows:
                all_insert.append((fam, stratum, cid, branch, form_raw, meaning, prov, mrule, _units_to_json(units), w))

        code_after, data_after = _tracked_input_hashes(roots_path, contact_dir, competitor_dir)
        if code_after != code_before or data_after != data_before:
            raise IndexStaleError("an input file changed while building root_index_cv.v1.sqlite; build aborted")

        conn.executemany(
            "INSERT INTO cv_forms (family, stratum, cluster_id, branch, form_raw, meaning, provenance, morph_rule, units_json, morph_weight) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            all_insert,
        )
        provenance = {
            "schema_version": SCHEMA_VERSION,
            "built_at": datetime.now(UTC).isoformat(timespec="seconds"),
            "names": names,
            "excluded_count": len(exclude_numbers),
            "counts": counts,
            "total_rows": len(all_insert),
            "code_sha256": code_before,
            "input_sha256": data_before,
        }
        conn.executemany(
            "INSERT INTO provenance VALUES (?, ?)",
            [(k, json.dumps(v, ensure_ascii=False)) for k, v in provenance.items()],
        )
        conn.commit()
    except BaseException:
        conn.close()
        tmp.unlink(missing_ok=True)
        raise
    conn.close()
    os.replace(tmp, out_path)
    return provenance


def load_cv_spaces(
    index_path: Path = DEFAULT_CV_INDEX,
    *,
    stratum_scope: str = "ba_reconstructible",
    families: Iterable[str] = FAMILIES,
    check_inputs: bool = True,
) -> tuple[dict[str, CompiledFamilySpace], dict[str, Any]]:
    """Load compiled five-family spaces from `root_index_cv.v1.sqlite` (read-only; fails closed if stale)."""
    if check_inputs:
        drifted = stale_cv_inputs(index_path)
        if drifted:
            raise IndexStaleError(
                f"CV index stale ({', '.join(drifted[:5])}); rebuild with `--build-index` or pass `--allow-stale`"
            )
    conn = sqlite3.connect(index_path.resolve().as_uri() + "?mode=ro", uri=True)
    try:
        prov = {k: json.loads(v) for k, v in conn.execute("SELECT key, value FROM provenance")}
        if prov.get("schema_version") != SCHEMA_VERSION:
            raise IndexStaleError(
                f"CV index schema_version {prov.get('schema_version')} != {SCHEMA_VERSION}; rebuild with `--build-index`"
            )
        allowed = sorted(active_strata_for(stratum_scope))
        placeholders = ",".join("?" for _ in allowed)
        spaces: dict[str, CompiledFamilySpace] = {}
        for fam in families:
            raw: list[tuple[str, str, str, str, str, str, str, tuple[SourceUnit, ...], float]] = []
            q = (
                f"SELECT stratum, cluster_id, branch, form_raw, meaning, provenance, morph_rule, units_json, morph_weight "
                f"FROM cv_forms WHERE family = ? AND stratum IN ({placeholders})"
            )
            for row in conn.execute(q, (fam, *allowed)):
                raw.append((row[0], row[1], row[2], row[3], row[4], row[5], row[6], _units_from_json(row[7]), float(row[8])))
            spaces[fam] = compile_family_space(fam, raw, stratum_scope=stratum_scope)
    finally:
        conn.close()
    prov["index_checked"] = check_inputs
    return spaces, prov


def load_live_spaces(
    *,
    roots_path: Path = SEMITIC_ROOTS_DATA / "semitic_roots.json",
    contact_dir: Path | None = CONTACT_DATA,
    competitor_dir: Path = LINEAR_A_DATA,
    exclude_numbers: frozenset[str] = frozenset(),
    names: bool = False,
    stratum_scope: str = "ba_reconstructible",
    families: Iterable[str] = FAMILIES,
) -> dict[str, CompiledFamilySpace]:
    """Build compiled spaces directly in memory (tests & one-off runs without disk writes)."""
    spaces: dict[str, CompiledFamilySpace] = {}
    for fam in families:
        if fam == "semitic":
            raw = _load_semitic_raw(roots_path, contact_dir, exclude_numbers=exclude_numbers, names=names)
        else:
            raw = _load_competitor_raw(fam, competitor_dir / f"{fam}_roots.json", names=names)
        spaces[fam] = compile_family_space(fam, raw, stratum_scope=stratum_scope)
    return spaces
