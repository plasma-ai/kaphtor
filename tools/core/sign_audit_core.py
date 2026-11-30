"""Deterministic, zero-LLM, anti-circular Linear A sign-value auditor & unread-sign narrower.

Unifies seven orthogonal evidence planes across kaphtor's Shoresh engine, twelve-kernel
probabilistic suite (Kernels A-L), SigLA sign-position database, and shipped/local ANE corpora:

  1. Lexical (LOSO Strict-LB Shoresh): sweeps ~72 CV cells (5 vowels + 12 LB consonant series
     x 5 vowels + PS phonemic-gap cells) holding every *other* sign to strict conventional
     Linear B values. Quarantines coupled words (>=2 non-LB signs) into a separate sensitivity
     block. Replaces saturating raw-distance scoring with Bayesian log-mean-exp + 4-rival
     (Luwian, Egyptian, Hurrian, Hattic) distance margins, followed by exact Family C
     consonant-grid permutation nulls and frozen semantic-gate checks on top candidates.
  2. Morphological (Kernel I Bound-Affix & Kernel B Kober Delta): measures strict stem-
     containment affix pairs unlocked when assigning S -> (series, vowel) and the resulting
     change in Semitic vs rival bound-affix margin.
  3. Alternation & Minimal-Pair Frames: language-independent 1-sign substitution neighbors
     (prefix, OTHER, suffix) across intact corpus words, tracking same-site vs cross-site
     splits (including Kernel G Palaikastro palatalization shifts).
  4. Blind Role & Distributional Gate: LB ROC-calibrated ideogram log-odds, SigLA role
     consensus, fractional-quantifier rate (ruling out personnel), physical support domains,
     and PMI-ranked commodity-community co-occurrence graph.
  5. Metrological & Accounting (Kernel K / Corazza-Ferrara): exact rational verification of
     A700 fraction signs, compound-fraction properness, KU-RO/KI-RO participation, and 3D/RTI
     autopsy conflict flags.
  6. Ligature & Vessel Decomposition + Palaeographic Lineage (non-gating metadata): splits
     compound/ligature tokens into base + modifier/fraction, flags vessel signs (-VS), and
     attaches sign-registry LB/CH lineage (explicitly tagging Kernel L4's CH acrophony null).
  7. Deep ANE Multi-Corpus Corroboration: single-connection in-process DuckDB query over
     shipped kaphtor ANE views (and optional local ANE directory via --ane-dir / KAPHTOR_ANE_DIR),
     keeping common nouns strictly separate from onomastica.

ANTI-CIRCULARITY FIREWALL:
  Scoring functions NEVER read lexicon.json, translations.json, or onomasticon.json.
  sign_values.json and unread_signs.json are read ONLY to assemble target queues and render
  post-hoc comparisons after blind scoring completes.

Attribution: di Mino
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import random
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from contextlib import suppress
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    __package__ = "tools.core"

from ..paths import ANE_DATA, CACHE, LINEAR_A_DATA, REPO, SHARE_ALIKE, NotInCheckout, require
from . import competitors as comp_mod
from . import root_match as rm
from .corpus_utils import CORPUS_PATH, extract_words
from .root_index import DEFAULT_INDEX, RootIndex, _ro
from .semantic_gate import LOGOGRAM_DOMAINS, SPELLINGS, SUPPORT_DOMAINS, Contexts, cluster_domains, fits
from .shoresh_nulls import permuted_cons_map, sign_group_key
from .skeleton import _SUBSCRIPT_MAP, load_registry

DEFAULT_SEED = 20261127
DEFAULT_BETA = 6.0

# Built-in LB ROC calibration parameters (8,630 LB ideogram positives vs 2,107 syllabic negatives).
# Overridden if a local lb_calibration_thresholds.json is supplied via --skill-dir.
DEFAULT_LB_ROC: dict[str, dict[str, Any]] = {
    "numeric_follower_rate": {"threshold": 0.5, "direction": "gte", "auc": 0.7271, "weight": 1.2309},
    "window_class_entropy": {"threshold": 0.0, "direction": "lte", "auc": 0.6605, "weight": 1.0786},
    "standalone_count": {"threshold": 19.0, "direction": "gte", "auc": 0.9132, "weight": 1.8756},
    "site_concentration": {"threshold": 3.0, "direction": "gte", "auc": 0.8122, "weight": 2.3132},
}

LB_SERIES = ("D", "J", "K", "M", "N", "P", "Q", "R", "S", "T", "W", "Z")
LB_SERIES_TO_PHONEME: dict[str, str] = {
    "D": "d", "J": "y", "K": "k", "M": "m", "N": "n", "P": "p",
    "Q": "q", "R": "r", "S": "s", "T": "t", "W": "w", "Z": "z",
}
PHONEME_TO_LB_SERIES: dict[str, str] = {
    "d": "D", "ḏ": "D", "ḍ": "D",
    "y": "J", "j": "J",
    "k": "K", "g": "K", "ḫ": "K", "x": "K", "ġ": "K",
    "m": "M",
    "n": "N",
    "p": "P", "b": "P", "f": "P",
    "q": "Q",
    "r": "R", "l": "R",
    "s": "S", "š": "S", "ś": "S", "ṣ": "S",
    "t": "T", "ṭ": "T", "ṯ": "T",
    "w": "W",
    "z": "Z", "ẓ": "Z",
    "ʾ": "", "ʿ": "", "h": "", "ḥ": "",
}
VOWELS = ("a", "e", "i", "o", "u")

# Proto-Semitic / Aegean phonemic-gap CV cells beyond the 12x5 LB grid.
PS_GAP_CELLS: tuple[tuple[str, str | None, str], ...] = (
    ("ḤA", "ḥ", "a"),
    ("ḤI", "ḥ", "i"),
    ("ḤU", "ḥ", "u"),
    ("ʿA", "ʿ", "a"),
    ("ʿI", "ʿ", "i"),
    ("ʿU", "ʿ", "u"),
    ("HA", "h", "a"),
    ("HI", "h", "i"),
    ("HU", "h", "u"),
    ("ṬA", "ṭ", "a"),
    ("ṬI", "ṭ", "i"),
    ("ṬU", "ṭ", "u"),
    ("ṮA", "ṯ", "a"),
    ("ṮU", "ṯ", "u"),
    ("ḎA", "ḏ", "a"),
    ("BA", "b", "a"),
    ("BI", "b", "i"),
    ("BU", "b", "u"),
    ("LA", "l", "a"),
    ("LI", "l", "i"),
    ("LU", "l", "u"),
    ("ṢA", "ṣ", "a"),
    ("GA", "g", "a"),
    ("ḪA", "ḫ", "a"),
)

_NUMERAL_RE = re.compile(r"^[0-9]+(?:\.[0-9]+)?$|^[0-9]*[½¼¾⅓⅔⅕⅖⅗⅘⅙⅚⅛⅜⅝⅞⁄/]+[0-9]*$")
_FRACTION_TOKEN_RE = re.compile(
    r"^(?:[JEFDBKHAXWL]|L[2346]|JE|DD|DDDD|BB|EF|KL2|EL2|JB|JEL2|JL2|AA|OMEGA|Y)$"
)
_AEGEAN_NUM_RE = re.compile(r"[\U00010107-\U0001013F]")
_AEGEAN_FRAC_RE = re.compile(r"[\U00010740-\U00010755]")
_DAMAGE_CHARS = frozenset("[]?𐝫()")
_LAYOUT_TOKENS = frozenset({"\n", "𐄁", "·", "|", ",", ""})
_SYLLABLE_RE = re.compile(r"^([DJKMNPQRSTWZ])([AEIOU])$")

# Known fraction names -> Corazza 2021 Unicode codepoint
FRACTION_NAME_TO_CP: dict[str, int] = {
    "J": 0x10746, "E": 0x10743, "F": 0x10744, "D": 0x10742, "B": 0x10741,
    "K": 0x10747, "H": 0x10745, "A": 0x10740, "L2": 0x10749, "L3": 0x1074A,
    "L4": 0x1074B, "L6": 0x1074C, "X": 0x1074E, "W": 0x1074D, "L": 0x10748,
    "Y": 0x1074F, "OMEGA": 0x10750,
}

# Known conventional commodity/ideogram codes for co-occurrence community mapping
CONVENTIONAL_COMMODITIES = frozenset({
    "GRA", "OLE", "VIN", "OLIV", "CYP", "VIR", "MUL", "HIDE", "TELA",
    "NI", "*118", "*131B", "*131C", "*21M", "*21F", "*22M", "*22F", "*23M",
    "FIC", "BOS", "OVIS", "CAP", "SUS", "EQU", "A559", "MA+RU",
})

# Domain keywords for blind semantic narrowing -> ANE dictionary search
DOMAIN_QUERY_TERMS: dict[str, tuple[str, ...]] = {
    "agriculture": ("grain", "wheat", "barley", "seed", "harvest", "flour", "emmer"),
    "food_drink": ("wine", "oil", "olive", "fig", "honey", "bread", "beer", "jar"),
    "pottery_vessel": ("vessel", "jar", "cup", "bowl", "pot", "amphora", "jug", "pitcher"),
    "fauna": ("sheep", "goat", "bull", "cow", "ox", "ram", "ewe", "wool", "hide", "skin"),
    "textile": ("cloth", "wool", "linen", "garment", "fabric", "weave", "flax"),
    "ritual_cultic": ("offering", "libation", "altar", "sacred", "vow", "temple", "priest"),
    "metrology": ("talent", "weight", "measure", "total", "deficit", "shekel", "mina"),
    "administrative": ("servant", "worker", "man", "overseer", "scribe", "ration"),
}


@dataclass(frozen=True)
class CandidateCV:
    label: str
    consonant: str | None
    vowel: str
    series: str
    is_gap_cell: bool = False
    rejected_reason: str | None = None


@dataclass
class AuditContext:
    """Shared read-only data bundle loaded once per run. Never loads lexicon/translations/onomasticon."""

    corpus: dict[str, dict[str, Any]]
    corpus_sha256: str
    sigla_db: dict[str, Any] | None
    registry: dict[str, Any]
    missing_sound_map: dict[str, Any]
    shoresh: rm.Shoresh
    root_meta: dict[str, tuple[str | None, str | None]]
    competitors: list[comp_mod.CompetitorSpace]
    contexts: Contexts
    cluster_domain_map: dict[str, frozenset[str]]
    gold_keys: frozenset[tuple[str, ...]]
    lb_roc: dict[str, dict[str, Any]]
    rejected_values: dict[str, list[dict[str, Any]]]
    acrophony_lineage: dict[str, Any] | None
    ane_corroborator: AneCorroborator | None
    intact_word_docs: dict[str, list[str]]
    intact_word_sites: dict[str, list[str]]
    consonant_baseline_cache: dict[tuple[str | None, int], float] = field(default_factory=dict)
    provenance: dict[str, str] = field(default_factory=dict)


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canon_sign(sign: str) -> str:
    """Canonicalize sign spelling: uppercase + Unicode subscript digits -> ASCII."""
    return sign.strip().upper().translate(_SUBSCRIPT_MAP)


def is_damaged_token(tok: str) -> bool:
    return any(ch in _DAMAGE_CHARS for ch in tok)


def is_numeric_or_layout(tok: str) -> bool:
    s = tok.strip()
    if not s or s in _LAYOUT_TOKENS:
        return True
    return bool(_NUMERAL_RE.fullmatch(s) or _AEGEAN_NUM_RE.search(s))


def is_fraction_token(tok: str) -> bool:
    s = tok.strip().upper()
    return bool(_FRACTION_TOKEN_RE.fullmatch(s) or _AEGEAN_FRAC_RE.search(tok))


def normalize_proposed_entry(entry_str: str) -> tuple[str, str]:
    """Parse 'SIGN=VALUE' (e.g. '*314=ḤA', 'JU=/lu/', 'ZU=/ṯu/, /zu/') into (sign, raw_value)."""
    head, _, val = entry_str.partition("=")
    return canon_sign(head), val.strip()


def parse_cv_value(raw_val: str) -> tuple[str | None, str] | None:
    """Parse a proposed phonemic string like 'ḤA', '/lu/', 'ʿA', 'IN', 'TI' into (cons, vowel)."""
    cleaned = raw_val.split(",")[0].strip().strip("/").strip()
    if not cleaned:
        return None
    low = unicodedata.normalize("NFC", cleaned.lower())
    # Special VC signs like 'in' or 'au'/'aw'
    if low == "in":
        return ("n", "i")
    if low in ("au", "aw"):
        return ("w", "a")
    if len(low) == 1 and low in VOWELS:
        return (None, low)
    if low[-1] in VOWELS:
        c_part = low[:-1]
        v_part = low[-1]
        # Normalize common romanizations
        c_map = {"j": "y", "'": "ʾ", "ʔ": "ʾ", "`": "ʿ", "ʕ": "ʿ", "x": "ḫ", "th": "ṯ", "dh": "ḏ", "sh": "š"}
        c_norm = c_map.get(c_part, c_part)
        toks = rm.phonemes(c_norm)
        if toks:
            return (toks[0], v_part)
        if c_norm in ("ʾ", "ʿ", "h", "ḥ", "ḫ", "ṭ", "ṯ", "ḏ", "ṣ", "š", "ś"):
            return (c_norm, v_part)
    return None


def load_rejected_values(skill_dir: Path | None) -> dict[str, list[dict[str, Any]]]:
    """Load rejected_sign_values.json if available in data/linear-a or --skill-dir."""
    candidates = [LINEAR_A_DATA / "rejected_sign_values.json"]
    if skill_dir is not None:
        candidates.append(skill_dir / "data" / "rejected_sign_values.json")
    for p in candidates:
        if p.exists():
            raw = json.loads(p.read_text(encoding="utf-8"))
            out: dict[str, list[dict[str, Any]]] = defaultdict(list)
            entries = raw.get("entries") if isinstance(raw, dict) else raw
            if isinstance(entries, dict):
                for sign, vals in entries.items():
                    if isinstance(vals, list):
                        out[canon_sign(sign)].extend(vals)
                    elif isinstance(vals, dict):
                        out[canon_sign(sign)].append(vals)
            elif isinstance(entries, list):
                for row in entries:
                    if isinstance(row, dict) and row.get("sign"):
                        out[canon_sign(row["sign"])].append(row)
            return dict(out)
    return {}


def load_lb_roc(skill_dir: Path | None) -> dict[str, dict[str, Any]]:
    candidates = [LINEAR_A_DATA / "lb_calibration_thresholds.json"]
    if skill_dir is not None:
        candidates.append(skill_dir / "data" / "lb_calibration_thresholds.json")
    for p in candidates:
        if p.exists():
            raw = json.loads(p.read_text(encoding="utf-8"))
            feats = raw.get("features") or {}
            return {k: v for k, v in feats.items() if float(v.get("weight", 0.0)) > 0.0}
    return dict(DEFAULT_LB_ROC)


def load_acrophony_lineage(skill_dir: Path | None) -> dict[str, Any] | None:
    candidates = [LINEAR_A_DATA / "sign_acrophony_lineage.json"]
    if skill_dir is not None:
        candidates.append(skill_dir / "data" / "sign_acrophony_lineage.json")
    for p in candidates:
        if p.exists():
            return json.loads(p.read_text(encoding="utf-8"))
    return None


def load_gold_keys() -> frozenset[tuple[str, ...]]:
    gold_path = REPO / "tests" / "fixtures" / "root_match_gold.v3.json"
    if not gold_path.exists():
        return frozenset()
    raw = json.loads(gold_path.read_text(encoding="utf-8"))
    words = raw.get("words") or raw.get("entries") or []
    keys: set[tuple[str, ...]] = set()
    for item in words:
        w = item.get("word") if isinstance(item, dict) else item
        if isinstance(w, str) and w:
            keys.add(sign_group_key(w))
    return frozenset(keys)


def build_candidate_grid(
    target_sign: str,
    rejected_values: dict[str, list[dict[str, Any]]] | None = None,
    extra_candidates: list[str] | None = None,
) -> list[CandidateCV]:
    """Build the deduplicated ~72-cell CV sweep grid (5 vowels + 12x5 LB + PS gap cells)."""
    rej_map: dict[str, str] = {}
    for row in (rejected_values or {}).get(canon_sign(target_sign), []):
        val = str(row.get("value") or row.get("reading") or "").strip().lower()
        reason = str(row.get("reason") or row.get("note") or "rejected on file")
        if val:
            rej_map[val] = reason

    seen: set[tuple[str | None, str]] = set()
    grid: list[CandidateCV] = []

    def add_cell(label: str, cons: str | None, vowel: str, is_gap: bool = False) -> None:
        key = (cons, vowel)
        if key in seen:
            return
        seen.add(key)
        series = PHONEME_TO_LB_SERIES.get(cons, "") if cons else ""
        rej = rej_map.get(label.lower())
        grid.append(CandidateCV(label=label, consonant=cons, vowel=vowel, series=series,
                                is_gap_cell=is_gap, rejected_reason=rej))

    for v in VOWELS:
        add_cell(v.upper(), None, v, is_gap=False)
    for ser in LB_SERIES:
        ph = LB_SERIES_TO_PHONEME[ser]
        for v in VOWELS:
            add_cell(f"{ser}{v.upper()}", ph, v, is_gap=False)
    for label, ph, v in PS_GAP_CELLS:
        add_cell(label, ph, v, is_gap=True)
    for raw in extra_candidates or ():
        parsed = parse_cv_value(raw)
        if parsed is not None:
            add_cell(raw.upper(), parsed[0], parsed[1], is_gap=True)
    return grid


# ---------------------------------------------------------------------------
# Plane 7: Single-Connection In-Process ANE Corroborator (Optional DuckDB)
# ---------------------------------------------------------------------------

class AneCorroborator:
    """Single-connection in-process DuckDB reader across shipped kaphtor + optional local ANE views."""

    def __init__(self, ane_dir: Path | None = None):
        self.available = False
        self.views: list[str] = []
        self._con: Any = None
        self._ane_keys: Any = None
        self._init_connection(ane_dir)

    def _init_connection(self, ane_dir: Path | None) -> None:
        try:
            import duckdb
        except ImportError:
            return
        try:
            from ..ane import ane_keys
        except ImportError:
            return

        self._ane_keys = ane_keys
        self._duck_err = duckdb.Error
        self._root_cache: dict[str, dict[str, Any]] = {}
        con = duckdb.connect(":memory:")
        self._con = con

        def register_jsonl(view: str, path: Path, materialize: bool = False) -> None:
            if path.exists() and path.stat().st_size > 0:
                q = str(path).replace("'", "''")
                kind = "TABLE" if materialize else "VIEW"
                with suppress(duckdb.Error, OSError):
                    con.execute(f"CREATE {kind} {view} AS SELECT * FROM read_json_auto('{q}', maximum_object_size=67108864)")
                    self.views.append(view)

        # Materialize compact lexica (<20 MB) into DuckDB memory once for sub-millisecond queries
        register_jsonl("akkadian", ANE_DATA / "akkadian_literary.jsonl", materialize=True)
        register_jsonl("elisir", ANE_DATA / "elisir_eblaite.jsonl", materialize=True)
        register_jsonl("diana", ANE_DATA / "diana-safaitic" / "diana.jsonl", materialize=True)
        register_jsonl("diana2", ANE_DATA / "diana2-taymanitic" / "diana2.jsonl", materialize=True)
        register_jsonl("oracc_levant", SHARE_ALIKE / "oracc-levant" / "cuneiform_tokens.jsonl")
        register_jsonl("tlhdig", SHARE_ALIKE / "anatolian" / "tlhdig_words.jsonl")
        register_jsonl("hebrew_oshb", SHARE_ALIKE / "hebrew" / "oshb_words.jsonl")
        register_jsonl("epsd2", SHARE_ALIKE / "cuneiform" / "epsd2_sumerian.jsonl")

        # Optional local ANE research directory (--ane-dir or KAPHTOR_ANE_DIR)
        resolved_ane = ane_dir
        if resolved_ane is None:
            env_dir = os.environ.get("KAPHTOR_ANE_DIR")
            if env_dir:
                resolved_ane = Path(env_dir).expanduser()
        if resolved_ane is not None and resolved_ane.exists():
            data_root = resolved_ane / "data" if (resolved_ane / "data").is_dir() else resolved_ane
            register_jsonl("sabaic", data_root / "sabaic_dictionary.jsonl", materialize=True)
            register_jsonl("quran", data_root / "quran_roots.jsonl", materialize=True)
            register_jsonl("harding_names", data_root / "arabian_onomasticon.jsonl", materialize=True)
            register_jsonl("egylex", data_root / "egyptian_lexica.jsonl")
            register_jsonl("diana_local", data_root / "diana.jsonl", materialize=True)
            register_jsonl("diana2_local", data_root / "diana2.jsonl", materialize=True)
            register_jsonl("akkadian_local", data_root / "akkadian_literary.jsonl", materialize=True)

        self.available = bool(self.views)

    def corroborate_root(self, root_str: str, limit_per_view: int = 3) -> dict[str, Any]:
        """Query registered common-noun ANE views for a candidate consonantal root (e.g. 'ḥ-t-m')."""
        if not self.available or not root_str:
            return {"views_checked": [], "common_hits": {}, "onomastic_hits": {}}
        if root_str in self._root_cache:
            return self._root_cache[root_str]
        parsed = self._ane_keys.parse_query(root_str)
        loose = self._ane_keys.loose_key(root_str)
        if len(loose) < 2:
            return {"views_checked": list(self.views), "common_hits": {}, "onomastic_hits": {}}

        common_hits: dict[str, list[dict[str, Any]]] = {}
        onomastic_hits: dict[str, list[dict[str, Any]]] = {}

        # 1. Akkadian literary glossary (lemma/citation + guideword)
        for vname in ("akkadian", "akkadian_local"):
            if vname in self.views:
                pat = self._ane_keys.fold_pattern(loose)
                with suppress(self._duck_err):
                    rows = self._con.execute(
                        f"SELECT citation_form, guideword, pos FROM {vname} "
                        "WHERE regexp_matches(lower(coalesce(citation_form, '')), ?) LIMIT ?",
                        [pat, limit_per_view],
                    ).fetchall()
                    if rows:
                        common_hits[vname] = [
                            {"form": r[0], "gloss": r[1], "pos": r[2], "match_basis": 2}
                            for r in rows
                        ]
                break

        # 2. Sabaic dictionary (local ANE)
        if "sabaic" in self.views:
            pat = self._ane_keys.fold_pattern(loose)
            with suppress(self._duck_err):
                rows = self._con.execute(
                    "SELECT root, lemma, gloss FROM sabaic "
                    "WHERE regexp_matches(lower(coalesce(root, lemma, '')), ?) LIMIT ?",
                    [pat, limit_per_view],
                ).fetchall()
                if rows:
                    common_hits["sabaic"] = [
                        {"root": r[0], "form": r[1], "gloss": r[2], "match_basis": 2}
                        for r in rows
                    ]

        # 3. Quranic Arabic roots (local ANE)
        if "quran" in self.views:
            with suppress(self._duck_err):
                rows = self._con.execute(
                    "SELECT root, gloss FROM quran "
                    "WHERE lower(replace(coalesce(root, ''), '-', '')) = ? LIMIT ?",
                    [loose.lower(), limit_per_view],
                ).fetchall()
                if rows:
                    common_hits["quran"] = [{"root": r[0], "gloss": r[1], "match_basis": 1} for r in rows]

        # 4. DIANA Safaitic / Taymanitic (common dictionary vs onomasticon segregated)
        for vname in ("diana", "diana2"):
            if vname in self.views:
                with suppress(self._duck_err):
                    cols = {r[0] for r in self._con.execute(f"DESCRIBE {vname}").fetchall()}
                    key_col = "headword" if "headword" in cols else ("lemma" if "lemma" in cols else None)
                    gloss_col = "gloss" if "gloss" in cols else ("meaning" if "meaning" in cols else None)
                    sec_col = "section" if "section" in cols else None
                    if key_col and gloss_col:
                        pat = self._ane_keys.fold_pattern(loose)
                        sel_sec = f", {sec_col}" if sec_col else ", 'dict'"
                        rows = self._con.execute(
                            f"SELECT {key_col}, {gloss_col}{sel_sec} FROM {vname} "
                            f"WHERE regexp_matches(lower(coalesce({key_col}, '')), ?) LIMIT ?",
                            [pat, limit_per_view],
                        ).fetchall()
                        for r in rows:
                            sec = str(r[2] or "").lower()
                            target = onomastic_hits if ("name" in sec or "onomast" in sec) else common_hits
                            target.setdefault(vname, []).append(
                                {"form": r[0], "gloss": str(r[1])[:120], "section": r[2], "match_basis": 2}
                            )

        # 5. Harding Pre-Islamic Arabian names (strictly segregated into onomastic_hits)
        if "harding_names" in self.views:
            with suppress(self._duck_err):
                rows = self._con.execute(
                    "SELECT name, root, total FROM harding_names "
                    "WHERE lower(replace(coalesce(root, name, ''), '-', '')) = ? LIMIT ?",
                    [loose.lower(), limit_per_view],
                ).fetchall()
                if rows:
                    onomastic_hits["harding_names"] = [
                        {"name": r[0], "root": r[1], "count": r[2], "match_basis": 2} for r in rows
                    ]

        res = {
            "query_parsed": getattr(parsed, "kind", "root"),
            "loose_key": loose,
            "views_checked": list(self.views),
            "common_hits": common_hits,
            "onomastic_hits": onomastic_hits,
        }
        self._root_cache[root_str] = res
        return res

    def query_domain_terms(self, domains: list[str], limit: int = 8) -> dict[str, list[dict[str, Any]]]:
        """Search ANE common-noun views by blind semantic domain keywords (for unread logograms/vessels)."""
        if not self.available or not domains:
            return {}
        terms: list[str] = []
        for d in domains:
            terms.extend(DOMAIN_QUERY_TERMS.get(d, ()))
        if not terms:
            return {}
        pat = "|".join(sorted(set(terms)))
        out: dict[str, list[dict[str, Any]]] = {}
        if "akkadian" in self.views:
            with suppress(self._duck_err):
                rows = self._con.execute(
                    "SELECT citation_form, guideword, pos FROM akkadian "
                    "WHERE regexp_matches(lower(coalesce(guideword, '')), ?) LIMIT ?",
                    [pat, limit],
                ).fetchall()
                if rows:
                    out["akkadian"] = [{"form": r[0], "gloss": r[1], "pos": r[2]} for r in rows]
        if "sabaic" in self.views:
            with suppress(self._duck_err):
                rows = self._con.execute(
                    "SELECT root, lemma, gloss FROM sabaic "
                    "WHERE regexp_matches(lower(coalesce(gloss, '')), ?) LIMIT ?",
                    [pat, limit],
                ).fetchall()
                if rows:
                    out["sabaic"] = [{"root": r[0], "form": r[1], "gloss": str(r[2])[:100]} for r in rows]
        return out


# ---------------------------------------------------------------------------
# Context Initialization (Zero Project-Lexicon Leakage)
# ---------------------------------------------------------------------------

def build_audit_context(
    *,
    skill_dir: Path | None = None,
    ane_dir: Path | None = None,
    enable_ane: bool = True,
    root_index_path: Path | None = None,
) -> AuditContext:
    """Load all blind resources once. NEVER touches lexicon.json, translations.json, or onomasticon.json."""
    corpus_path = require(CORPUS_PATH, "corpus.json")
    corpus_bytes = corpus_path.read_bytes()
    corpus = json.loads(corpus_bytes)
    corpus_sha = hashlib.sha256(corpus_bytes).hexdigest()

    sigla_path = LINEAR_A_DATA / "sigla_db.json"
    sigla_db = json.loads(sigla_path.read_text(encoding="utf-8")) if sigla_path.exists() else None

    registry = load_registry()
    msm_path = LINEAR_A_DATA / "missing_sound_map.json"
    missing_sound_map = json.loads(msm_path.read_text(encoding="utf-8")) if msm_path.exists() else {}

    idx_path = root_index_path or DEFAULT_INDEX
    if not idx_path.exists():
        raise NotInCheckout(
            f"Shoresh root index not found at {idx_path}. Build it first with:\n"
            "  uv run tools/linear_a/build_root_index.py --allow-missing"
        )
    index = RootIndex.load(idx_path, check_inputs=False)
    conn = _ro(idx_path)
    try:
        root_meta: dict[str, tuple[str | None, str | None]] = {
            str(row[0]): (row[1], row[2])
            for row in conn.execute("SELECT * FROM roots")
        }
    finally:
        conn.close()

    competitors = comp_mod.load_all(names=False, data_dir=LINEAR_A_DATA)
    contexts = Contexts(corpus)
    shoresh = rm.Shoresh(
        index,
        names=False,
        registry=registry,
        competitors=competitors,
        contexts=contexts,
        conventional=True,
    )

    # Precompute frozen semantic domains per Semitic cluster (zero project lexicon!)
    meanings = {n: meta[1] for n, meta in root_meta.items()}
    joined_glosses: dict[str, list[str]] = defaultdict(list)
    for lid, lex in index.lexemes.items():
        if lex.get("onomastic"):
            continue
        for num in rm.joined_clusters(index, lid):
            if lex.get("meaning"):
                joined_glosses[num].append(str(lex["meaning"]))
    cdom = cluster_domains(meanings, joined_glosses)

    # Extract intact word types with doc & site lists
    word_docs: dict[str, set[str]] = defaultdict(set)
    word_sites: dict[str, set[str]] = defaultdict(set)
    for rec in extract_words(corpus):
        w = rec["word"]
        if len(rec["signs"]) >= 2 and not is_damaged_token(w) and "+" not in w:
            word_docs[w].add(rec["doc_id"])
            if rec.get("site"):
                word_sites[w].add(rec["site"])

    ane = AneCorroborator(ane_dir=ane_dir) if enable_ane else None
    prov = {
        "corpus.json": corpus_sha,
        "root_index.sqlite": sha256_file(idx_path),
    }
    if sigla_path.exists():
        prov["sigla_db.json"] = sha256_file(sigla_path)

    return AuditContext(
        corpus=corpus,
        corpus_sha256=corpus_sha,
        sigla_db=sigla_db,
        registry=registry,
        missing_sound_map=missing_sound_map,
        shoresh=shoresh,
        root_meta=root_meta,
        competitors=competitors,
        contexts=contexts,
        cluster_domain_map=cdom,
        gold_keys=load_gold_keys(),
        lb_roc=load_lb_roc(skill_dir),
        rejected_values=load_rejected_values(skill_dir),
        acrophony_lineage=load_acrophony_lineage(skill_dir),
        ane_corroborator=ane,
        intact_word_docs={w: sorted(ds) for w, ds in sorted(word_docs.items())},
        intact_word_sites={w: sorted(ss) for w, ss in sorted(word_sites.items())},
        provenance=prov,
    )


# ---------------------------------------------------------------------------
# Plane 4: Blind Role, LB ROC Ideogram Score & Commodity Community Profile
# ---------------------------------------------------------------------------

def profile_sign_distribution(ctx: AuditContext, target_sign: str) -> dict[str, Any]:
    """Compute completely blind distributional, LB-ROC, SigLA, support, and commodity-PMI profile."""
    canon = canon_sign(target_sign)
    standalone_docs: list[str] = []
    standalone_sites: Counter[str] = Counter()
    word_positions: Counter[str] = Counter()
    ligature_tokens: Counter[str] = Counter()
    support_counts: Counter[str] = Counter()
    support_domains: Counter[str] = Counter()
    next_classes: Counter[str] = Counter()
    numeric_followers = 0
    fraction_followers = 0
    co_commodities: Counter[str] = Counter()
    all_commodity_docs: Counter[str] = Counter()
    sign_docs: set[str] = set()
    in_kuro_docs = 0
    in_kiro_docs = 0

    total_docs = len(ctx.corpus)
    for doc_id, doc in ctx.corpus.items():
        toks = [t.strip() for t in (doc.get("transliteratedWords") or []) if isinstance(t, str) and t.strip()]
        site = doc.get("site") or "Unknown"
        support = doc.get("support") or ""
        doc_comms: set[str] = set()
        doc_has_target = False
        doc_has_kuro = False
        doc_has_kiro = False

        for i, tok in enumerate(toks):
            utok = canon_sign(tok)
            if utok == "KU-RO" or utok == "PO-TO-KU-RO":
                doc_has_kuro = True
            elif utok == "KI-RO":
                doc_has_kiro = True
            base_c = SPELLINGS.get(utok.split("+")[0], utok.split("+")[0])
            if base_c in CONVENTIONAL_COMMODITIES:
                doc_comms.add(base_c)

            # Exact standalone match OR undamaged ligature-head match (e.g. VIR+KA, VIR+[?], HIDE+[?])
            is_exact_solo = (utok == canon) and not is_damaged_token(tok)
            lig_parts = [canon_sign(p) for p in utok.split("+") if p] if "+" in utok else []
            is_undamaged_lig_head = (
                bool(lig_parts)
                and lig_parts[0] == canon
                and not is_damaged_token(tok.split("+")[0])
            )
            if is_exact_solo or is_undamaged_lig_head:
                doc_has_target = True
                if is_exact_solo:
                    standalone_docs.append(doc_id)
                else:
                    ligature_tokens[utok] += 1
                    word_positions["ligature_head"] += 1
                standalone_sites[site] += 1
                support_counts[support or "Unspecified"] += 1
                sdom = SUPPORT_DOMAINS.get(support)
                if sdom:
                    for d in sdom:
                        support_domains[d] += 1
                # Next non-layout token
                j = i + 1
                while j < len(toks) and toks[j] in _LAYOUT_TOKENS:
                    j += 1
                if j < len(toks):
                    nxt = toks[j]
                    if is_fraction_token(nxt):
                        fraction_followers += 1
                        numeric_followers += 1
                        next_classes["fraction"] += 1
                    elif is_numeric_or_layout(nxt):
                        numeric_followers += 1
                        next_classes["numeral"] += 1
                    elif "+" in nxt or canon_sign(nxt.split("+")[0]) in CONVENTIONAL_COMMODITIES:
                        next_classes["logogram"] += 1
                    elif "-" in nxt:
                        next_classes["word"] += 1
                    else:
                        next_classes["sign"] += 1
                else:
                    next_classes["end"] += 1
                continue

            if is_damaged_token(tok):
                continue

            # Non-head component of ligature
            if "+" in utok:
                if canon in lig_parts[1:]:
                    doc_has_target = True
                    ligature_tokens[utok] += 1
                    word_positions["ligature_modifier"] += 1
                continue

            # Inside multi-sign word
            if "-" in utok:
                parts = [canon_sign(p) for p in utok.split("-") if p]
                for idx_p, p in enumerate(parts):
                    if p == canon:
                        doc_has_target = True
                        if idx_p == 0:
                            word_positions["initial"] += 1
                        elif idx_p == len(parts) - 1:
                            word_positions["final"] += 1
                        else:
                            word_positions["medial"] += 1

        for c in doc_comms:
            all_commodity_docs[c] += 1
        if doc_has_target:
            sign_docs.add(doc_id)
            if doc_has_kuro:
                in_kuro_docs += 1
            if doc_has_kiro:
                in_kiro_docs += 1
            for c in doc_comms:
                if c != canon:
                    co_commodities[c] += 1

    # SigLA independent role breakdown
    sigla_roles: Counter[str] = Counter()
    if ctx.sigla_db and isinstance(ctx.sigla_db, dict):
        docs_list = ctx.sigla_db.get("documents") or ctx.sigla_db.get("docs") or []
        if isinstance(docs_list, dict):
            docs_list = list(docs_list.values())
        for sdoc in docs_list:
            for pos in sdoc.get("signs") or sdoc.get("positions") or []:
                sval = canon_sign(str(pos.get("reading") or pos.get("sign") or pos.get("code") or ""))
                if sval == canon:
                    role = str(pos.get("role") or "unknown")
                    sigla_roles[role] += 1
                    if pos.get("certain") is False:
                        sigla_roles["uncertain_flag"] += 1
                    if pos.get("erased") is True:
                        sigla_roles["erased_flag"] += 1

    n_standalone = len(standalone_docs)
    n_embedded = word_positions["initial"] + word_positions["medial"] + word_positions["final"]
    n_lig_head = word_positions["ligature_head"]
    n_lig = n_lig_head + word_positions["ligature_modifier"]
    standalone_or_head = n_standalone + n_lig_head
    num_rate = numeric_followers / standalone_or_head if standalone_or_head else 0.0
    frac_rate = fraction_followers / standalone_or_head if standalone_or_head else 0.0
    total_uses = standalone_or_head + n_embedded
    ideogram_use_ratio = standalone_or_head / total_uses if total_uses else 0.0

    # Window class entropy (bits) — defined only when standalone tokens exist
    total_nxt = sum(next_classes.values())
    entropy = 0.0
    if total_nxt > 0:
        for cnt in next_classes.values():
            p = cnt / total_nxt
            if p > 0:
                entropy -= p * math.log2(p)

    # LB ROC features strictly measure standalone/ideogram behavior (never fall back to word-embedded sites!)
    n_standalone_sites = len(standalone_sites)
    n_sites = len({ctx.corpus[d].get("site") for d in sign_docs if ctx.corpus[d].get("site")})

    feat_vals = {
        "standalone_count": float(standalone_or_head),
        "site_concentration": float(n_standalone_sites),
        "numeric_follower_rate": float(num_rate),
        "window_class_entropy": float(entropy),
    }
    roc_score = 0.0
    roc_max = 0.0
    roc_breakdown: dict[str, Any] = {}
    for fname, spec in ctx.lb_roc.items():
        w = float(spec.get("weight", 0.0))
        if w <= 0.0 or fname not in feat_vals:
            continue
        roc_max += w
        val = feat_vals[fname]
        thr = float(spec["threshold"])
        if standalone_or_head == 0 and fname in ("window_class_entropy", "numeric_follower_rate"):
            passed = False
        else:
            passed = (val >= thr) if spec["direction"] == "gte" else (val <= thr)
        if passed:
            roc_score += w
        roc_breakdown[fname] = {"value": round(val, 4), "threshold": thr, "passed": passed, "weight": round(w, 3)}
    # Modulate raw LB ROC score by ideogram_use_ratio so pure syllabograms (embedded >95%) do not falsely score high
    roc_raw = (roc_score / roc_max) if roc_max > 0 else 0.0
    roc_norm = round(roc_raw * (0.5 + 0.5 * ideogram_use_ratio), 4) if standalone_or_head > 0 else 0.0

    # Commodity co-occurrence PMI
    comm_pmi: list[dict[str, Any]] = []
    n_sd = len(sign_docs)
    if n_sd > 0:
        for comm, co_cnt in co_commodities.most_common(8):
            c_cnt = all_commodity_docs[comm]
            p_xy = co_cnt / total_docs
            p_x = n_sd / total_docs
            p_y = c_cnt / total_docs
            pmi = math.log2(p_xy / (p_x * p_y)) if (p_xy > 0 and p_x > 0 and p_y > 0) else 0.0
            comm_pmi.append({
                "commodity": comm,
                "co_docs": co_cnt,
                "pmi": round(pmi, 3),
                "domains": sorted(LOGOGRAM_DOMAINS.get(comm, ())),
            })
        comm_pmi.sort(key=lambda r: (-r["co_docs"], -r["pmi"]))

    # Infer functional class blindly
    if is_fraction_token(canon) and canon in FRACTION_NAME_TO_CP and n_embedded == 0:
        inferred_role = "fraction"
    elif "+" in canon:
        inferred_role = "ligature"
    elif canon.endswith(("-VS", "VAS")):
        inferred_role = "vessel_sign"
    elif n_embedded >= 2 and n_standalone >= 2:
        inferred_role = "dual_role"
    elif n_embedded > n_standalone and n_embedded > 0:
        inferred_role = "syllabogram"
    elif n_standalone > 0 or n_lig > 0:
        inferred_role = "logogram_or_abbreviation"
    else:
        inferred_role = "unattested_or_damaged_only"

    # Narrowed blind semantic domains (purely from support + co-occurring conventional logograms + fractions)
    domain_votes: Counter[str] = Counter(support_domains)
    for row in comm_pmi[:5]:
        if row["co_docs"] >= 1 and row["pmi"] > 0:
            for d in row["domains"]:
                domain_votes[d] += row["co_docs"]
    if canon.endswith(("-VS", "VAS")):
        domain_votes["pottery_vessel"] += 3
    if frac_rate > 0:
        domain_votes["measurable_commodity_not_personnel"] += fraction_followers

    return {
        "sign": canon,
        "inferred_role": inferred_role,
        "counts": {
            "total_docs": n_sd,
            "standalone": n_standalone,
            "embedded_in_words": n_embedded,
            "ligature_components": n_lig,
            "initial": word_positions["initial"],
            "medial": word_positions["medial"],
            "final": word_positions["final"],
        },
        "sites": dict(standalone_sites.most_common(10)),
        "n_sites": n_sites,
        "numeric_follower_rate": round(num_rate, 4),
        "fraction_follower_rate": round(frac_rate, 4),
        "rules_out_personnel": frac_rate > 0.0,
        "accounting_context": {"kuro_docs": in_kuro_docs, "kiro_docs": in_kiro_docs},
        "window_class_entropy_bits": round(entropy, 4),
        "lb_roc_ideogram_score": roc_norm,
        "lb_roc_breakdown": roc_breakdown,
        "sigla_roles": dict(sigla_roles),
        "supports": dict(support_counts.most_common(8)),
        "top_ligatures": dict(ligature_tokens.most_common(8)),
        "commodity_community": comm_pmi[:6],
        "narrowed_domains": [d for d, _ in domain_votes.most_common(4)],
    }


# ---------------------------------------------------------------------------
# Plane 3: Language-Independent Minimal-Pair / Alternation Frames
# ---------------------------------------------------------------------------

def find_alternation_frames(ctx: AuditContext, target_sign: str) -> dict[str, Any]:
    """Find intact corpus words differing from a word containing `target_sign` in ONLY that slot."""
    canon = canon_sign(target_sign)
    words_split: dict[str, list[str]] = {w: [canon_sign(s) for s in w.split("-")] for w in ctx.intact_word_docs}

    by_frame: dict[tuple[tuple[str, ...], tuple[str, ...]], list[tuple[str, str]]] = defaultdict(list)
    target_words: list[str] = []
    for w, signs in words_split.items():
        if canon in signs:
            target_words.append(w)
        for i, s in enumerate(signs):
            frame = (tuple(signs[:i]), tuple(signs[i + 1:]))
            by_frame[frame].append((s, w))

    alternations: list[dict[str, Any]] = []
    partner_counts: Counter[str] = Counter()
    partner_vowels: Counter[str] = Counter()
    partner_series: Counter[str] = Counter()

    for w in target_words:
        signs = words_split[w]
        w_sites = set(ctx.intact_word_sites.get(w, ()))
        for i, s in enumerate(signs):
            if s != canon:
                continue
            frame = (tuple(signs[:i]), tuple(signs[i + 1:]))
            for alt_sign, alt_word in by_frame.get(frame, ()):
                if alt_sign == canon:
                    continue
                alt_sites = set(ctx.intact_word_sites.get(alt_word, ()))
                same_site = sorted(w_sites & alt_sites)
                partner_counts[alt_sign] += 1
                m = _SYLLABLE_RE.fullmatch(alt_sign)
                if m:
                    partner_series[m.group(1)] += 1
                    partner_vowels[m.group(2).lower()] += 1
                elif len(alt_sign) == 1 and alt_sign.lower() in VOWELS:
                    partner_vowels[alt_sign.lower()] += 1
                alternations.append({
                    "target_word": w,
                    "alt_word": alt_word,
                    "alt_sign": alt_sign,
                    "slot_index": i,
                    "word_len": len(signs),
                    "target_sites": sorted(w_sites),
                    "alt_sites": sorted(alt_sites),
                    "same_site_overlap": same_site,
                    "cross_site_only": not bool(same_site) and bool(w_sites) and bool(alt_sites),
                })

    return {
        "n_target_words": len(target_words),
        "n_alternations": len(alternations),
        "partner_signs": dict(partner_counts.most_common(10)),
        "partner_series": dict(partner_series.most_common(6)),
        "partner_vowels": dict(partner_vowels.most_common(5)),
        "pairs": alternations[:25],
    }


# ---------------------------------------------------------------------------
# Plane 1: Strict-LB LOSO Lexical Sweep + 4-Rival Margins + Family C Null
# ---------------------------------------------------------------------------

def loso_word_readings(
    word: str,
    target_sign: str,
    candidate: CandidateCV,
    registry: dict[str, Any],
) -> list[list[tuple[str | None, str]]] | None:
    """Resolve `target_sign` to `candidate` and every other sign via strict conventional Linear B.

    Returns None if any *other* sign in the word lacks a conventional Linear B value
    (coupled word -> quarantined out of primary scoring).
    """
    canon = canon_sign(target_sign)
    per_sign: list[list[tuple[str | None, str]]] = []
    saw_target = False
    for raw_s in rm.word_signs(word):
        cs = canon_sign(raw_s)
        if cs == canon:
            saw_target = True
            per_sign.append([(candidate.consonant, candidate.vowel)])
        else:
            try:
                per_sign.append(rm.sign_options(raw_s, registry, conventional=True))
            except rm.UnmappedSign:
                return None
    if not saw_target:
        return None
    return rm.readings(per_sign)


def _best_semitic_hit(shoresh: rm.Shoresh, root_meta: dict[str, tuple[str | None, str | None]],
                      vs: list[rm.Variant], ctx_domains: frozenset[str] | None,
                      cdom: dict[str, frozenset[str]]) -> tuple[float, float, str | None, str | None, str | None]:
    """Return (d_sem, d_sem_gated, best_number, best_ps_form, best_meaning)."""
    d_sem = shoresh.d_star(vs)
    best_num: str | None = None
    best_form: str | None = None
    best_meaning: str | None = None
    d_gated = rm.INF
    best_d_found = rm.INF

    for v in vs:
        for e in shoresh._retrieve(v.tokens):
            d = rm._q(rm.distance(v.tokens, e.tokens) + v.penalty)
            if d < best_d_found:
                best_d_found = d
                best_num = next(iter(sorted(e.clusters)), None)
            if ctx_domains is not None and d < d_gated and any(
                fits(cdom.get(num, frozenset()), ctx_domains) for num in e.clusters
            ):
                d_gated = d

    if best_num is not None and best_num in root_meta:
        best_form, best_meaning = root_meta[best_num]
    return d_sem, d_gated, best_num, best_form, best_meaning


def _family_c_loso_pvalue(
    shoresh: rm.Shoresh,
    competitors: list[comp_mod.CompetitorSpace],
    word: str,
    target_sign: str,
    candidate: CandidateCV,
    obs_d_sem: float,
    obs_d_rivals: dict[str, float],
    n_perm: int,
    seed: int,
) -> dict[str, Any]:
    """Exact Family C (consonant-grid permutation) null for a single word under LOSO strict-LB."""
    canon = canon_sign(target_sign)
    signs = rm.word_signs(word)
    base_map = rm.conventional_consonant_map()
    base_map[canon] = candidate.consonant

    # Pre-resolve non-target options count + vowels
    sign_vowels: list[str] = []
    for raw_s in signs:
        cs = canon_sign(raw_s)
        if cs == canon:
            sign_vowels.append(candidate.vowel)
        else:
            sign_vowels.append(rm.sign_decomposition(raw_s, conventional=True)[1])

    digest = hashlib.sha256(f"{seed}\x00{word}\x00{candidate.label}\x00C".encode()).digest()
    rng = random.Random(int.from_bytes(digest[:8], "big"))

    sem_le = 0
    rival_le: dict[str, int] = {c.name: 0 for c in competitors}
    for _ in range(n_perm):
        cmap = permuted_cons_map(rng, base_map)
        rs = [[(cmap.get(canon_sign(s), None), v) for s, v in zip(signs, sign_vowels)]]
        vs = rm.variants(rs, word)
        if shoresh.d_star(vs, cutoff=obs_d_sem) <= obs_d_sem:
            sem_le += 1
        for comp in competitors:
            od = obs_d_rivals[comp.name]
            if od < rm.INF and comp.classify(vs, od) <= 0:
                rival_le[comp.name] += 1

    p_sem = (1 + sem_le) / (1 + n_perm)
    rival_ps = {name: round((1 + cnt) / (1 + n_perm), 5) for name, cnt in rival_le.items()}
    min_rival_p = min(rival_ps.values()) if rival_ps else None
    return {
        "p_sem_c": round(p_sem, 5),
        "rival_p_c": rival_ps,
        "min_rival_p_c": min_rival_p,
        "competitor_margin_p": round(min_rival_p - p_sem, 5) if min_rival_p is not None else None,
        "semitic_specific": (p_sem < 0.05 and all(rp >= 0.05 for rp in rival_ps.values())),
    }


def fisher_combine(pvals: list[float]) -> float | None:
    clean = [max(min(p, 1.0), 1e-12) for p in pvals if p is not None]
    if not clean:
        return None
    if len(clean) == 1:
        return round(clean[0], 6)
    stat = -2.0 * sum(math.log(p) for p in clean)
    df = 2 * len(clean)
    # Exact survival function of chi-squared with even df = 2k: exp(-x/2) * sum_{j=0}^{k-1} (x/2)^j / j!
    half = stat / 2.0
    k = df // 2
    term = 1.0
    total = 1.0
    for j in range(1, k):
        term *= half / j
        total += term
    p = math.exp(-half) * total
    return round(min(max(p, 0.0), 1.0), 6)


def _consonant_null_baseline(
    ctx: AuditContext,
    cand: CandidateCV,
    other_cons_count: int,
    seed: int = DEFAULT_SEED,
    n_samples: int = 24,
) -> float:
    """Expected Shoresh d_sem when substituting `cand` into a random strict-LB word with `other_cons_count` other consonants.

    Keying by (cand.consonant, other_cons_count) guarantees pure vowels (consonant=None) cannot gain
    spurious credit by shortening a 2-sign word to a degenerate 1-consonant skeleton.
    """
    bucket = min(max(other_cons_count, 1), 4)
    key = (cand.consonant, bucket)
    if key in ctx.consonant_baseline_cache:
        return ctx.consonant_baseline_cache[key]

    rng = random.Random(seed + bucket * 131)
    # Pool of intact strict-LB words whose non-replaced signs have `bucket` consonants
    pool: list[tuple[str, int]] = []
    for w in ctx.intact_word_docs:
        parts = rm.word_signs(w)
        if len(parts) < 2:
            continue
        decomps: list[tuple[str | None, str]] = []
        ok = True
        for p in parts:
            try:
                decomps.append(rm.sign_options(p, ctx.registry, conventional=True)[0])
            except rm.UnmappedSign:
                ok = False
                break
        if not ok:
            continue
        total_c = sum(1 for c, _ in decomps if c is not None)
        for idx, (c, _) in enumerate(decomps):
            rem_c = total_c - (1 if c is not None else 0)
            if rem_c == bucket:
                pool.append((w, idx))
    if not pool:
        ctx.consonant_baseline_cache[key] = 0.5
        return 0.5

    sample = rng.sample(pool, min(n_samples, len(pool)))
    ds: list[float] = []
    for w, slot in sample:
        parts = rm.word_signs(w)
        per_sign: list[list[tuple[str | None, str]]] = []
        for idx, p in enumerate(parts):
            if idx == slot:
                per_sign.append([(cand.consonant, cand.vowel)])
            else:
                per_sign.append(rm.sign_options(p, ctx.registry, conventional=True))
        vs = rm.variants(rm.readings(per_sign), w)
        d = ctx.shoresh.d_star(vs)
        ds.append(d if d < rm.INF else 2.5)
    mean_d = sum(ds) / len(ds) if ds else 0.5
    ctx.consonant_baseline_cache[key] = mean_d
    return mean_d


def sweep_phonemic_sign(
    ctx: AuditContext,
    target_sign: str,
    *,
    proposed_value: str | None = None,
    extra_candidates: list[str] | None = None,
    top_k_deep: int = 5,
    n_perm: int = 200,
    seed: int = DEFAULT_SEED,
    beta: float = DEFAULT_BETA,
) -> dict[str, Any]:
    """Run two-stage anti-circular, density-debiased LOSO CV sweep for a phonemic sign."""
    canon = canon_sign(target_sign)
    # Find all intact multi-sign words containing target_sign
    all_words = [
        w for w in ctx.intact_word_docs
        if canon in [canon_sign(s) for s in w.split("-")]
    ]

    # Partition into strict-LB LOSO words vs coupled words (>=1 other non-LB sign)
    dummy = CandidateCV(label="A", consonant=None, vowel="a", series="")
    strict_words: list[str] = []
    coupled_words: list[str] = []
    gold_flagged: list[str] = []
    for w in all_words:
        if sign_group_key(w) in ctx.gold_keys:
            gold_flagged.append(w)
        if loso_word_readings(w, canon, dummy, ctx.registry) is not None:
            strict_words.append(w)
        else:
            coupled_words.append(w)

    extras = list(extra_candidates or ())
    proposed_parsed = parse_cv_value(proposed_value) if proposed_value else None
    if proposed_value and proposed_parsed is not None:
        extras.append(proposed_value)

    grid = build_candidate_grid(canon, ctx.rejected_values, extra_candidates=extras)

    if not strict_words:
        return {
            "sign": canon,
            "n_strict_lb_words": 0,
            "strict_lb_words": [],
            "coupled_words": coupled_words,
            "gold_flagged_words": gold_flagged,
            "grid_size": len(grid),
            "ranked_candidates": [],
            "proposed_summary": None,
            "status": "UNDERPOWERED_NO_STRICT_LB_WORDS",
        }

    word_ctx = {w: ctx.contexts.context(w) for w in strict_words}

    # Stage 1: Exact fast consonant-deduplicated scoring across ALL ~24 unique consonant phonemes.
    # Ranks by density-debiased Semitic gain: mean(E[d_sem | c, len] - d_sem_obs(w, c)) weighted
    # toward >=3-consonant informative words (Shoresh §3), eliminating both guttural and exotic-phoneme bias.
    cons_reps: dict[str | None, CandidateCV] = {}
    cons_labels: dict[str | None, list[str]] = defaultdict(list)
    for cand in grid:
        cons_labels[cand.consonant].append(cand.label)
        if cand.consonant not in cons_reps or (
            proposed_parsed is not None and cand.consonant == proposed_parsed[0] and cand.vowel == proposed_parsed[1]
        ):
            cons_reps[cand.consonant] = cand

    stage1_rows: list[dict[str, Any]] = []
    for cons_key, cand in cons_reps.items():
        sem_ds: list[float] = []
        rival_margins: list[float] = []
        weighted_gains: list[tuple[float, float]] = []
        word_details: list[dict[str, Any]] = []

        for w in strict_words:
            rs = loso_word_readings(w, canon, cand, ctx.registry)
            if rs is None:
                continue
            vs = rm.variants(rs, w)
            d_sem = ctx.shoresh.d_star(vs)
            r_ds = {comp.name: comp.d_star(vs) for comp in ctx.competitors}
            finite_rivals = [v for v in r_ds.values() if v < rm.INF]
            best_rival_d = min(finite_rivals) if finite_rivals else 2.5
            d_sem_clamped = d_sem if d_sem < rm.INF else 2.5
            margin = best_rival_d - d_sem_clamped

            n_cons = len(rm.phonemes(rm.skeleton_of(rs[0])))
            other_cons = n_cons - (1 if cand.consonant is not None else 0)
            base_d = _consonant_null_baseline(ctx, cand, other_cons, seed=seed)
            gain = 0.0 if n_cons < 2 else (base_d - d_sem_clamped)
            # Weight informative >=3-consonant words 3x over 2-consonant words
            weight = 3.0 if n_cons >= 3 else (1.0 if n_cons == 2 else 0.25)

            sem_ds.append(d_sem_clamped)
            rival_margins.append(margin)
            weighted_gains.append((gain, weight))
            word_details.append({
                "word": w,
                "consonants": n_cons,
                "d_sem": round(d_sem_clamped, 4),
                "null_baseline_d": round(base_d, 4),
                "debiased_gain_d": round(gain, 4),
                "d_rivals": {k: (round(v, 4) if v < rm.INF else None) for k, v in r_ds.items()},
                "best_rival_d": round(best_rival_d, 4),
                "rival_margin_d": round(margin, 4),
                "semantic_context": sorted(word_ctx[w]) if word_ctx[w] else None,
                "d_sem_gated": None,
                "best_root_num": None,
                "best_ps": None,
                "best_meaning": None,
            })

        mean_d_sem = sum(sem_ds) / len(sem_ds)
        mean_margin = sum(rival_margins) / len(rival_margins)
        total_w = sum(wt for _, wt in weighted_gains)
        debiased_gain = sum(g * wt for g, wt in weighted_gains) / total_w if total_w else 0.0
        composite = beta * debiased_gain
        is_proposed = (proposed_parsed is not None and cons_key == proposed_parsed[0])
        stage1_rows.append({
            "candidate": cand,
            "label": cand.label,
            "consonant": cons_key,
            "vowel": cand.vowel,
            "vowel_family_labels": cons_labels[cons_key],
            "series": cand.series,
            "is_gap_cell": cand.is_gap_cell,
            "is_proposed": is_proposed,
            "rejected_reason": cand.rejected_reason,
            "mean_d_sem": round(mean_d_sem, 4),
            "debiased_gain_d": round(debiased_gain, 4),
            "mean_rival_margin_d": round(mean_margin, 4),
            "composite_score": round(composite, 4),
            "semantic_gate_hits": "pending",
            "words": word_details,
        })

    # Rank all consonant classes by density-debiased gain descending
    stage1_rows.sort(key=lambda r: (-r["composite_score"], r["mean_d_sem"], -r["mean_rival_margin_d"], r["label"]))
    n_grid = len(stage1_rows)
    grid_pvals: list[float] = []
    for idx, row in enumerate(stage1_rows, start=1):
        row["grid_rank"] = idx
        ge_cnt = sum(1 for other in stage1_rows if other["composite_score"] >= row["composite_score"] - 1e-9)
        p_grid = ge_cnt / n_grid
        row["p_grid"] = round(p_grid, 5)
        grid_pvals.append(p_grid)

    q_vals = rm.bh_q(grid_pvals)
    for row, q in zip(stage1_rows, q_vals):
        row["q_grid_bh"] = round(q, 5) if q is not None else None

    # Stage 2: Enrich best root + semantic gate + exact Family C permutation null on Top-K + proposed value
    deep_indices = set(range(min(top_k_deep, len(stage1_rows))))
    for idx, row in enumerate(stage1_rows):
        if row["is_proposed"]:
            deep_indices.add(idx)

    for idx in sorted(deep_indices):
        row = stage1_rows[idx]
        cand = row["candidate"]
        all_ps: list[float] = []
        info_ps: list[float] = []
        p_margins: list[float] = []
        spec_cnt = 0
        tested_cnt = 0
        info_tested = 0
        gated_hits = 0
        gated_total = 0
        for wd in row["words"]:
            rs = loso_word_readings(wd["word"], canon, cand, ctx.registry)
            if rs is not None:
                vs = rm.variants(rs, wd["word"])
                _, d_gated, bnum, bform, bmean = _best_semitic_hit(
                    ctx.shoresh, ctx.root_meta, vs, word_ctx[wd["word"]], ctx.cluster_domain_map
                )
                wd["best_root_num"] = bnum
                wd["best_ps"] = bform
                wd["best_meaning"] = (bmean[:80] if isinstance(bmean, str) else None)
                wd["d_sem_gated"] = round(d_gated, 4) if d_gated < rm.INF else None
                if word_ctx[wd["word"]] is not None:
                    gated_total += 1
                    if d_gated <= wd["d_sem"] + 0.15:
                        gated_hits += 1
            if wd["consonants"] < 2:
                continue
            tested_cnt += 1
            r_ds = {k: (v if v is not None else rm.INF) for k, v in wd["d_rivals"].items()}
            fc = _family_c_loso_pvalue(
                ctx.shoresh, ctx.competitors, wd["word"], canon, cand,
                wd["d_sem"], r_ds, n_perm=n_perm, seed=seed,
            )
            wd["family_c"] = fc
            all_ps.append(fc["p_sem_c"])
            if fc["competitor_margin_p"] is not None:
                p_margins.append(fc["competitor_margin_p"])
            if wd["consonants"] >= 3:
                info_tested += 1
                info_ps.append(fc["p_sem_c"])
            if fc["semitic_specific"]:
                spec_cnt += 1
        row["semantic_gate_hits"] = f"{gated_hits}/{gated_total}" if gated_total else "0/0"
        row["deep_null"] = {
            "n_perm": n_perm,
            "words_tested": tested_cnt,
            "informative_3c_words": info_tested,
            "semitic_specific_words": spec_cnt,
            "mean_competitor_p_margin": round(sum(p_margins) / len(p_margins), 4) if p_margins else None,
            "fisher_p_3c": fisher_combine(info_ps),
            "fisher_p_sem_c": fisher_combine(all_ps),
            "min_word_p_c": round(min(info_ps or all_ps), 5) if (info_ps or all_ps) else None,
        }

    # Strip internal dataclass before JSON serialization
    cleaned_top: list[dict[str, Any]] = []
    proposed_summary: dict[str, Any] | None = None
    top_margin_over_second = (
        round(stage1_rows[0]["composite_score"] - stage1_rows[1]["composite_score"], 4)
        if len(stage1_rows) >= 2 else 0.0
    )

    for idx, row in enumerate(stage1_rows):
        out_row = {k: v for k, v in row.items() if k != "candidate"}
        if idx < max(top_k_deep, 10):
            cleaned_top.append(out_row)
        if row["is_proposed"]:
            proposed_summary = {
                "proposed_raw": proposed_value,
                "matched_label": row["label"],
                "grid_rank": row["grid_rank"],
                "grid_size": n_grid,
                "composite_score": row["composite_score"],
                "delta_vs_rank1": round(row["composite_score"] - stage1_rows[0]["composite_score"], 4),
                "mean_d_sem": row["mean_d_sem"],
                "debiased_gain_d": row["debiased_gain_d"],
                "mean_rival_margin_d": row["mean_rival_margin_d"],
                "p_grid": row["p_grid"],
                "q_grid_bh": row["q_grid_bh"],
                "deep_null": row.get("deep_null"),
                "words": row["words"],
            }

    return {
        "sign": canon,
        "n_strict_lb_words": len(strict_words),
        "strict_lb_words": strict_words,
        "coupled_words": coupled_words,
        "gold_flagged_words": gold_flagged,
        "grid_size": n_grid,
        "top_margin_over_second": top_margin_over_second,
        "ranked_candidates": cleaned_top,
        "proposed_summary": proposed_summary,
        "status": "OK",
    }


# ---------------------------------------------------------------------------
# Plane 2: Kernel I Bound-Affix & Kernel B Kober Trio Morphological Delta
# ---------------------------------------------------------------------------

def _load_kernel_i_models() -> tuple[Any, Any, list[tuple[str, str]]] | None:
    """Lazily import Kernel I's BoundAffixModel & extract_bound_affixes from models/language-id-kernel."""
    kdir = REPO / "models" / "language-id-kernel"
    if not (kdir / "morphology_i.py").exists():
        return None
    if str(kdir) not in sys.path:
        sys.path.insert(0, str(kdir))
    rdir = kdir / "render"
    if str(rdir) not in sys.path:
        sys.path.insert(0, str(rdir))
    try:
        import c_align as ca
        import morphology_i as mi
    except (ImportError, OSError):
        return None
    return mi, ca, []


def score_morphology_delta(
    ctx: AuditContext,
    target_sign: str,
    candidate_series: str,
    candidate_vowel: str,
) -> dict[str, Any]:
    """Measure new Kernel I bound-affix transitions & Kernel B Kober clusters unlocked by S -> (series, vowel)."""
    canon = canon_sign(target_sign)
    kload = _load_kernel_i_models()
    if kload is None:
        return {"available": False, "reason": "models/language-id-kernel/morphology_i.py not present"}
    mi, ca, _ = kload
    signs_tbl = ca.load_signs()

    # Build strict-LB baseline word tuples and augmented word tuples with ONLY target_sign unmasked
    base_words: list[tuple[tuple[str, str], ...]] = []
    aug_words: list[tuple[tuple[str, str], ...]] = []
    newly_unmasked: list[str] = []

    for w in ctx.intact_word_docs:
        parts = [canon_sign(p) for p in w.split("-")]
        if len(parts) < 2:
            continue
        base_ok = True
        aug_ok = True
        b_seq: list[tuple[str, str]] = []
        a_seq: list[tuple[str, str]] = []
        has_target = False
        for p in parts:
            if p == canon:
                has_target = True
                base_ok = False
                a_seq.append((candidate_series, candidate_vowel))
            elif p in signs_tbl:
                sv = signs_tbl[p]
                k = (sv[0], sv[1]) if isinstance(sv, (list, tuple)) else ("", "")
                b_seq.append(k)
                a_seq.append(k)
            else:
                base_ok = False
                aug_ok = False
        if base_ok:
            base_words.append(tuple(b_seq))
            aug_words.append(tuple(b_seq))
        elif aug_ok and has_target:
            aug_words.append(tuple(a_seq))
            newly_unmasked.append(w)

    base_feats = mi.extract_bound_affixes(base_words)
    aug_feats = mi.extract_bound_affixes(aug_words)

    # Kober stem-final vowel-series clusters unlocked (same stem[:-1], same final consonant series, >=2 vowels)
    def kober_count(words_list: list[tuple[tuple[str, str], ...]]) -> int:
        by_stem_c: dict[tuple[tuple[tuple[str, str], ...], str], set[str]] = defaultdict(set)
        for wt in set(words_list):
            if len(wt) >= 3 and wt[-1][0]:
                by_stem_c[(wt[:-1], wt[-1][0])].add(wt[-1][1])
        return sum(1 for vs in by_stem_c.values() if len(vs) >= 2)

    base_kober = kober_count(base_words)
    aug_kober = kober_count(aug_words)

    return {
        "available": True,
        "candidate_cv": f"{candidate_series}{candidate_vowel.upper()}" if candidate_series else candidate_vowel.upper(),
        "newly_unmasked_words": len(newly_unmasked),
        "sample_unmasked": newly_unmasked[:10],
        "delta_bound_transitions": aug_feats["n_transitions"] - base_feats["n_transitions"],
        "delta_prefixes": aug_feats["n_pre"] - base_feats["n_pre"],
        "delta_suffixes": aug_feats["n_suf"] - base_feats["n_suf"],
        "delta_kober_clusters": aug_kober - base_kober,
    }


# ---------------------------------------------------------------------------
# Plane 5: Metrological Fractions (Kernel K / Corazza-Ferrara)
# ---------------------------------------------------------------------------

def audit_fractions_plane(ctx: AuditContext, sign_values_doc: dict[str, Any]) -> dict[str, Any]:
    """Language-free verification of all A700 fraction signs via Kernel K (fractions_k.py)."""
    kdir = REPO / "models" / "language-id-kernel"
    if str(kdir) not in sys.path:
        sys.path.insert(0, str(kdir))
    rdir = kdir / "render"
    if str(rdir) not in sys.path:
        sys.path.insert(0, str(rdir))
    try:
        import fractions_k as fk
    except (ImportError, OSError) as exc:
        return {"available": False, "error": str(exc)}

    properness = fk.audit_compound_fraction_properness(ctx.corpus)
    sum_hits = fk.discover_sum_words(ctx.corpus, fk.CORAZZA_2021)
    top_sums = sorted(
        ({"word": w, "exact_sums": len(ev)} for w, ev in sum_hits.items()),
        key=lambda x: (-x["exact_sums"], x["word"]),
    )[:5]

    # Per-fraction attestation counts in raw corpus transliterations & Unicode
    frac_signs = (sign_values_doc.get("fractions") or {}).get("signs") or {}
    autopsy_by_sign: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for conf in fk.AUTOPSY_CONFLICTS:
        for s in conf.get("signs", []):
            for fname in FRACTION_NAME_TO_CP:
                if f"({fname})" in s or s.endswith(fname):
                    autopsy_by_sign[fname].append(conf)

    rows: list[dict[str, Any]] = []
    for fname, meta in frac_signs.items():
        cf = canon_sign(fname)
        cp = FRACTION_NAME_TO_CP.get(cf)
        cor_val = str(fk.CORAZZA_2021[cp]) if (cp and cp in fk.CORAZZA_2021) else None
        ben_val = str(fk.BENNETT_LEGACY[cp]) if (cp and cp in fk.BENNETT_LEGACY) else None
        glyph = chr(cp) if cp else None
        raw_hits = 0
        if glyph:
            for doc in ctx.corpus.values():
                for t in doc.get("transliteratedWords") or []:
                    if isinstance(t, str) and (glyph in t or canon_sign(t) == cf):
                        raw_hits += 1
        conflicts = autopsy_by_sign.get(cf, [])
        file_val = str(meta.get("value") or "")
        cor_agrees = (cor_val is not None and file_val == cor_val)
        if meta.get("status") == "resolved" and cor_agrees and not conflicts:
            verdict = "CONFIRMED_ARITHMETIC"
        elif conflicts:
            verdict = "CONFLICT_3D_AUTOPSY_REQUIRED"
        elif cor_agrees:
            verdict = "SUPPORTED_CORAZZA_PROPERNESS"
        elif meta.get("verdict") == "REJECTED":
            verdict = "REJECTED_CORAZZA_FN2"
        else:
            verdict = "OPEN_INSUFFICIENT_EQUATIONS"
        rows.append({
            "sign": cf,
            "a_number": meta.get("a_number"),
            "file_value": file_val,
            "file_status": meta.get("status"),
            "corazza_2021": cor_val,
            "bennett_legacy": ben_val,
            "corpus_hits": raw_hits,
            "autopsy_conflicts": [c["tablet"] + ": " + c["tablet_constraint"] for c in conflicts],
            "verdict": verdict,
        })

    return {
        "available": True,
        "compound_properness": properness,
        "blind_sum_discovery_top5": top_sums,
        "fractions": rows,
    }


# ---------------------------------------------------------------------------
# Plane 6: Ligature / Vessel / Logogram Blind Narrowing
# ---------------------------------------------------------------------------

def audit_non_phonemic_sign(
    ctx: AuditContext,
    target_sign: str,
    *,
    file_metadata: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Blindly narrow semantic domain, decomposition, and ANE parallels for a logogram, ligature, or vessel sign."""
    canon = canon_sign(target_sign)
    dist = profile_sign_distribution(ctx, canon)

    # Ligature / compound decomposition
    decomp: dict[str, Any] | None = None
    if "+" in canon or ("-" in canon and not canon.endswith("-VS")):
        sep = "+" if "+" in canon else "-"
        parts = [canon_sign(p) for p in canon.split(sep) if p]
        part_roles = []
        for p in parts:
            if p in FRACTION_NAME_TO_CP:
                role = "fraction"
            elif p in CONVENTIONAL_COMMODITIES or p in LOGOGRAM_DOMAINS:
                role = "conventional_commodity"
            elif _SYLLABLE_RE.fullmatch(p) or (len(p) == 1 and p.lower() in VOWELS):
                role = "lb_syllabogram"
            elif p == "[?]":
                role = "damaged_component"
            else:
                role = "unvalued_or_starred_sign"
            part_roles.append({"component": p, "blind_class": role})
        decomp = {
            "separator": sep,
            "head": parts[0] if parts else None,
            "modifiers": parts[1:],
            "components": part_roles,
            "has_fraction_rider": any(r["blind_class"] == "fraction" for r in part_roles[1:]),
            "has_known_commodity_base": bool(part_roles and part_roles[0]["blind_class"] == "conventional_commodity"),
        }

    # Narrowed semantic domain candidates + ANE corroboration
    domains = [d for d in dist["narrowed_domains"] if d != "measurable_commodity_not_personnel"]
    ane_domain_hits = (
        ctx.ane_corroborator.query_domain_terms(domains, limit=5)
        if (ctx.ane_corroborator and ctx.ane_corroborator.available and domains)
        else {}
    )

    # Check palaeographic / LB lineage from sign-registry (non-gating)
    reg_entry = ctx.registry.get(canon) or {}
    lineage = {
        "linear_b": reg_entry.get("linear_b") or reg_entry.get("lb_equivalent"),
        "ab_number": reg_entry.get("ab_number"),
        "unicode": reg_entry.get("unicode"),
        "ch_acrophony_note": "Kernel L4 pre-registered CH->LA acrophony battery = NULL (3/20, p ~ 0.31); shape non-gating.",
    }

    # Verdict logic (strictly blind)
    if lineage["linear_b"] and dist["counts"]["standalone"] >= 3:
        verdict = "SUPPORTED_LB_HOMOMORPH"
    elif decomp and decomp["has_known_commodity_base"] and decomp["has_fraction_rider"]:
        verdict = "NARROWED_COMMODITY_FRACTION_LIGATURE"
    elif dist["inferred_role"] == "vessel_sign":
        verdict = "NARROWED_VESSEL_IDEOGRAM"
    elif dist["lb_roc_ideogram_score"] >= 0.5 and domains:
        verdict = "NARROWED_DOMAIN_BY_CONTEXT"
    elif dist["counts"]["total_docs"] <= 2:
        verdict = "UNDERPOWERED_LOW_FREQUENCY"
    else:
        verdict = "OPEN_DISTRIBUTIONAL_ONLY"

    return {
        "sign": canon,
        "distribution": dist,
        "decomposition": decomp,
        "lineage_non_gating": lineage,
        "ane_domain_leads": ane_domain_hits,
        "l4_saturation_caveat": (
            "Single-sign acrophonic matching saturates even on Linear B (Kernel L4 p = 0.395); "
            "domain narrowing rests on distribution, fractions, supports, and co-occurring commodities."
        ),
        "comparison_to_current_file": file_metadata,
        "verdict": verdict,
    }


# ---------------------------------------------------------------------------
# Unified Full Sign Dossier (All 7 Planes)
# ---------------------------------------------------------------------------

def audit_single_sign(
    ctx: AuditContext,
    target_sign: str,
    *,
    proposed_value: str | None = None,
    file_metadata: dict[str, Any] | None = None,
    extra_candidates: list[str] | None = None,
    n_perm: int = 200,
    top_k_deep: int = 5,
    seed: int = DEFAULT_SEED,
    standalone_only: bool = False,
) -> dict[str, Any]:
    """Run all applicable blind planes on a single sign and emit a unified verdict."""
    canon = canon_sign(target_sign)
    dist = profile_sign_distribution(ctx, canon)
    alts = find_alternation_frames(ctx, canon) if not standalone_only else {
        "n_target_words": 0, "n_alternations": 0, "partner_signs": {}, "partner_series": {}, "partner_vowels": {}, "pairs": [],
    }

    run_phonemic = (
        not standalone_only
        and (
            dist["inferred_role"] in ("syllabogram", "dual_role")
            or (proposed_value is not None and parse_cv_value(proposed_value) is not None)
        )
    )

    lexical: dict[str, Any] | None = None
    morph_top: dict[str, Any] | None = None
    morph_proposed: dict[str, Any] | None = None
    ane_corr: dict[str, Any] = {}

    if run_phonemic:
        lexical = sweep_phonemic_sign(
            ctx, canon,
            proposed_value=proposed_value,
            extra_candidates=extra_candidates,
            top_k_deep=top_k_deep,
            n_perm=n_perm,
            seed=seed,
        )
        if lexical["ranked_candidates"]:
            top1 = lexical["ranked_candidates"][0]
            morph_top = score_morphology_delta(ctx, canon, top1["series"], top1["vowel"])
            # ANE corroboration on top-1 candidate's best Semitic root(s)
            if ctx.ane_corroborator and ctx.ane_corroborator.available:
                seen_roots: set[str] = set()
                for wd in top1["words"][:5]:
                    ps = wd.get("best_ps")
                    if ps and ps not in seen_roots:
                        seen_roots.add(ps)
                        ane_corr[ps] = ctx.ane_corroborator.corroborate_root(ps)
        if lexical.get("proposed_summary"):
            ps_val = parse_cv_value(proposed_value or "")
            if ps_val is not None:
                ser = PHONEME_TO_LB_SERIES.get(ps_val[0], "") if ps_val[0] else ""
                morph_proposed = score_morphology_delta(ctx, canon, ser, ps_val[1])

    non_phonemic = (
        audit_non_phonemic_sign(ctx, canon, file_metadata=file_metadata)
        if standalone_only or dist["inferred_role"] in ("logogram_or_abbreviation", "ligature", "vessel_sign", "dual_role", "fraction")
        else None
    )

    # Verdict synthesis (strictly conservative)
    verdict = _synthesize_phonemic_verdict(lexical, alts, morph_proposed or morph_top, proposed_value) if run_phonemic \
        else (non_phonemic["verdict"] if non_phonemic else "UNATTESTED")

    return {
        "sign": canon,
        "inferred_role": dist["inferred_role"],
        "distribution": dist,
        "alternation_frames": alts,
        "phonemic_sweep": lexical,
        "morphology_delta_top1": morph_top,
        "morphology_delta_proposed": morph_proposed,
        "non_phonemic_profile": non_phonemic,
        "ane_corroboration": ane_corr,
        "comparison_to_current_file": file_metadata,
        "verdict": verdict,
    }


def _synthesize_phonemic_verdict(
    lexical: dict[str, Any] | None,
    alts: dict[str, Any],
    morph: dict[str, Any] | None,
    proposed_value: str | None,
) -> str:
    if not lexical or lexical["n_strict_lb_words"] == 0:
        return "UNDERPOWERED_NO_STRICT_LB_WORDS"
    n_w = lexical["n_strict_lb_words"]
    if n_w <= 1:
        return "UNDERPOWERED_SINGLE_WORD"

    prop = lexical.get("proposed_summary")
    if proposed_value and prop:
        rk = prop["grid_rank"]
        dn = prop.get("deep_null") or {}
        p_3c = dn.get("fisher_p_3c")
        min_p = dn.get("min_word_p_c")
        spec_w = dn.get("semitic_specific_words", 0)
        gain = prop.get("debiased_gain_d", 0.0)
        p_marg = dn.get("mean_competitor_p_margin")
        has_alt = alts["n_alternations"] > 0
        has_morph = bool(morph and morph.get("delta_bound_transitions", 0) > 0)

        if rk <= 4 and gain > 0.05 and (spec_w >= 1 or (p_3c is not None and p_3c < 0.05)) and (has_alt or has_morph):
            return "SUPPORTED_SEMITIC_SPECIFIC"
        if rk <= 6 and gain > 0.0 and (spec_w >= 1 or (min_p is not None and min_p < 0.05) or has_alt):
            return "MODERATE_MULTI_PLANE"
        if p_marg is not None and p_marg < -0.05:
            return "WEAK_RIVAL_COMPETITIVE"
        if gain <= 0.0:
            return "WEAK_BELOW_NULL_BASELINE"
        return "WEAK_OUTRANKED_IN_GRID"

    # Unread sign narrowing verdict
    top1 = lexical["ranked_candidates"][0]
    dn = top1.get("deep_null") or {}
    spec_w = dn.get("semitic_specific_words", 0)
    if top1.get("debiased_gain_d", 0.0) > 0.08 and (spec_w >= 1 or top1["mean_d_sem"] <= 0.2):
        if lexical["top_margin_over_second"] >= 0.25:
            return "NARROWED_STRONG_CANDIDATE"
        return "NARROWED_TOP_CLUSTER"
    return "AMBIGUOUS_OPEN_GRID"


# ---------------------------------------------------------------------------
# Positive Control Calibration Gate (Linear B + LB ROC + Corazza Properness)
# ---------------------------------------------------------------------------

def run_calibration_gate(ctx: AuditContext, n_perm: int = 100, seed: int = DEFAULT_SEED) -> dict[str, Any]:
    """Mandatory calibration gate proving the instrument detects Greek in LB, separates logograms, and validates fractions."""
    # Gate 1: LB ROC separation on 6 known LA logograms vs 8 known LA syllabograms
    known_logos = ["GRA", "OLE", "VIN", "OLIV", "VIR", "CYP"]
    known_sylls = ["A", "KA", "KU", "RO", "TA", "SA", "DA", "JA"]
    logo_scores = {s: profile_sign_distribution(ctx, s)["lb_roc_ideogram_score"] for s in known_logos}
    syll_scores = {s: profile_sign_distribution(ctx, s)["lb_roc_ideogram_score"] for s in known_sylls}
    correct_pairs = sum(1 for ls in logo_scores.values() for ss in syll_scores.values() if ls > ss)
    tied_pairs = sum(1 for ls in logo_scores.values() for ss in syll_scores.values() if ls == ss)
    total_pairs = len(logo_scores) * len(syll_scores)
    roc_auc = round((correct_pairs + 0.5 * tied_pairs) / total_pairs, 4) if total_pairs else 0.0

    # Gate 2: Corazza-Ferrara compound-fraction properness
    sv_path = LINEAR_A_DATA / "sign_values.json"
    sv_doc = json.loads(sv_path.read_text(encoding="utf-8")) if sv_path.exists() else {}
    frac_res = audit_fractions_plane(ctx, sv_doc)
    prop_dict = frac_res.get("compound_properness") or {}
    cor_viol = prop_dict.get("corazza_2021_strict_gt1_violations", -1)
    ben_viol = prop_dict.get("bennett_legacy_strict_gt1_violations", -1)

    # Gate 3: Linear B negative Semitic control on shipped linear_b_tokens.jsonl
    lb_path = SHARE_ALIKE / "linear-b" / "linear_b_tokens.jsonl"
    lb_gate: dict[str, Any] = {"available": False}
    if lb_path.exists():
        lb_words_set: set[str] = set()
        with lb_path.open(encoding="utf-8") as fh:
            for line in fh:
                row = json.loads(line)
                if row.get("editorial_status") == "clean" and row.get("token_type") == "syllabic":
                    tok = str(row.get("token_normalized") or "").strip("'").upper()
                    if "-" in tok and not is_damaged_token(tok) and "*" not in tok:
                        lb_words_set.add(tok)
        rng = random.Random(seed)
        # Mask KA on up to 20 clean 3+ sign Linear B words and verify Semitic does NOT win as Semitic-specific
        ka_lb = sorted(w for w in lb_words_set if "KA" in w.split("-") and len(w.split("-")) >= 3)
        sample_ka = rng.sample(ka_lb, min(20, len(ka_lb)))
        ka_cand = CandidateCV(label="KA", consonant="k", vowel="a", series="K")
        sem_wins = 0
        tested = 0
        for w in sample_ka:
            rs = loso_word_readings(w, "KA", ka_cand, ctx.registry)
            if rs is None:
                continue
            vs = rm.variants(rs, w)
            d_sem = ctx.shoresh.d_star(vs)
            r_ds = {comp.name: comp.d_star(vs) for comp in ctx.competitors}
            fc = _family_c_loso_pvalue(ctx.shoresh, ctx.competitors, w, "KA", ka_cand, d_sem, r_ds, n_perm, seed)
            tested += 1
            if fc["semitic_specific"]:
                sem_wins += 1
        false_pos_rate = round(sem_wins / tested, 4) if tested else 0.0
        lb_gate = {
            "available": True,
            "lb_clean_types": len(lb_words_set),
            "masked_sign": "KA",
            "words_tested": tested,
            "semitic_specific_false_positives": sem_wins,
            "false_positive_rate": false_pos_rate,
            "pass": false_pos_rate <= 0.15,
        }

    overall_pass = (roc_auc >= 0.90) and (cor_viol == 0) and (not lb_gate["available"] or lb_gate["pass"])
    return {
        "overall_pass": overall_pass,
        "gate_1_lb_roc_separation": {
            "auc": roc_auc,
            "logograms": logo_scores,
            "syllabograms": syll_scores,
            "pass": roc_auc >= 0.90,
        },
        "gate_2_corazza_fraction_properness": {
            "corazza_strict_violations": cor_viol,
            "bennett_strict_violations": ben_viol,
            "pass": cor_viol == 0,
        },
        "gate_3_linear_b_negative_semitic_control": lb_gate,
    }


# ---------------------------------------------------------------------------
# Batch Drivers: Audit Proposed & Narrow Unread
# ---------------------------------------------------------------------------

def load_sign_values_queue() -> dict[str, Any]:
    return json.loads(require(LINEAR_A_DATA / "sign_values.json", "sign_values.json").read_text(encoding="utf-8"))


def load_unread_signs_queue() -> dict[str, Any]:
    return json.loads(require(LINEAR_A_DATA / "unread_signs.json", "unread_signs.json").read_text(encoding="utf-8"))


def discover_unlisted_starred_signs(ctx: AuditContext, sign_values_doc: dict[str, Any]) -> list[dict[str, Any]]:
    """Find starred signs (*NNN) in corpus.json completely absent from sign_values.json (signs + logograms)."""
    known = {canon_sign(k) for k in (sign_values_doc.get("signs") or {})}
    known |= {canon_sign(k) for k in (sign_values_doc.get("logograms") or {})}

    counts: Counter[str] = Counter()
    word_counts: Counter[str] = Counter()
    solo_counts: Counter[str] = Counter()
    lig_counts: Counter[str] = Counter()
    sites_of: dict[str, set[str]] = defaultdict(set)

    for doc in ctx.corpus.values():
        site = doc.get("site") or ""
        for raw_t in doc.get("transliteratedWords") or []:
            if not isinstance(raw_t, str) or is_damaged_token(raw_t):
                continue
            tok = canon_sign(raw_t)
            if tok.endswith(("-VS", "VAS")):
                if tok.startswith("*") and tok not in known:
                    counts[tok] += 1
                    solo_counts[tok] += 1
                    if site:
                        sites_of[tok].add(site)
            elif "+" in tok:
                for p in tok.split("+"):
                    if p.startswith("*") and p not in known:
                        counts[p] += 1
                        lig_counts[p] += 1
                        if site:
                            sites_of[p].add(site)
            elif "-" in tok:
                for p in tok.split("-"):
                    if p.startswith("*") and p not in known:
                        counts[p] += 1
                        word_counts[p] += 1
                        if site:
                            sites_of[p].add(site)
            elif tok.startswith("*") and tok not in known:
                counts[tok] += 1
                solo_counts[tok] += 1
                if site:
                    sites_of[tok].add(site)

    rows = [
        {
            "sign": s,
            "total_tokens": cnt,
            "word_tokens": word_counts[s],
            "solo_tokens": solo_counts[s],
            "ligature_tokens": lig_counts[s],
            "sites": sorted(sites_of[s]),
        }
        for s, cnt in counts.most_common()
    ]
    return rows


def compute_sole_blocker_priorities(unread_doc: dict[str, Any]) -> dict[str, int]:
    """Optional prioritization-only helper using check_unread_signs.sole_blockers (never feeds into scoring!)."""
    try:
        from ..linear_a.validation import check_unread_signs as cus
        from ..linear_a.validation import check_unread_words as cuw
    except ImportError:
        return {}
    try:
        cuw.load_sign_classes()
        corpus = cuw.load("corpus.json")
        lex_hit = cuw.make_lex_hit(cuw.live_lexicon(cuw.load("lexicon.json")))
        named = {o["token"] for o in cuw.load("onomasticon.json")["entries"] if o.get("reading")}
        listed = {e["sign"]: e for e in unread_doc["entries"]}
        translated = cuw.load("translations.json")["translations"]
        blocked = cus.sole_blockers(corpus, translated, listed, lex_hit, named)
        return {canon_sign(s): len(recs) for s, recs in blocked.items()}
    except (NotInCheckout, OSError, KeyError, ValueError):
        return {}


def format_markdown_report(report: dict[str, Any]) -> str:
    """Render concise Markdown scoreboard and per-sign details from a JSON audit report."""
    lines = [f"# Linear A Sign Audit Report — `{report.get('mode', 'audit')}`", ""]
    lines.append(f"- **Seed**: `{report.get('seed')}`")
    lines.append(f"- **Strict-LB LOSO**: `{report.get('strict_lb_loso', True)}`")
    if report.get("ane_views"):
        lines.append(f"- **ANE DuckDB views**: `{len(report['ane_views'])}` ({', '.join(report['ane_views'][:10])})")
    lines.append("")

    if "calibration" in report:
        cal = report["calibration"]
        lines.append(f"## Calibration Gate (`overall_pass = {cal['overall_pass']}`)")
        lines.append("")
        lines.append(f"- **LB ROC Separation AUC**: `{cal['gate_1_lb_roc_separation']['auc']}` "
                     f"(pass: `{cal['gate_1_lb_roc_separation']['pass']}`)")
        lines.append(f"- **Corazza Compound-Fraction Violations**: "
                     f"`{cal['gate_2_corazza_fraction_properness']['corazza_strict_violations']}` "
                     f"(vs Bennett `{cal['gate_2_corazza_fraction_properness']['bennett_strict_violations']}`)")
        lbg = cal["gate_3_linear_b_negative_semitic_control"]
        if lbg.get("available"):
            lines.append(f"- **Linear B Negative Semitic Control (`KA`)**: "
                         f"`{lbg['semitic_specific_false_positives']}/{lbg['words_tested']}` "
                         f"(FPR `{lbg['false_positive_rate']}`, pass: `{lbg['pass']}`)")
        lines.append("")

    if "phonemic" in report:
        lines.append("## Proposed Phonemic Sign Values (Strict-LB LOSO Audit)")
        lines.append("")
        lines.append("| Sign | Proposed | Strict-LB Words | Grid Rank | Top-1 Cell | Debiased Gain Δd | Sem-Spec Words | Min p (Fam C) | Alts | Morph Δ | Verdict |")
        lines.append("|---|---|---:|---:|---|---:|---:|---:|---:|---:|---|")
        for row in report["phonemic"]:
            lex = row.get("phonemic_sweep") or {}
            ps = lex.get("proposed_summary") or {}
            top1 = (lex.get("ranked_candidates") or [{}])[0]
            dn = ps.get("deep_null") or {}
            min_p = dn.get("min_word_p_c")
            spec_w = f"{dn.get('semitic_specific_words', 0)}/{dn.get('words_tested', 0)}" if dn else "—"
            mdelta = (row.get("morphology_delta_proposed") or {}).get("delta_bound_transitions", 0)
            lines.append(
                f"| `{row['sign']}` | `{ps.get('proposed_raw', '—')}` | {lex.get('n_strict_lb_words', 0)} | "
                f"{ps.get('grid_rank', '—')}/{ps.get('grid_size', '—')} | `{top1.get('label', '—')}` | "
                f"{ps.get('debiased_gain_d', '—')} | {spec_w} | {min_p if min_p is not None else '—'} | "
                f"{(row.get('alternation_frames') or {}).get('n_alternations', 0)} | {mdelta} | "
                f"`{row['verdict']}` |"
            )
        lines.append("")

    if "logograms" in report:
        lines.append("## Proposed Logogram Values (Blind Distributional & Domain Audit)")
        lines.append("")
        lines.append("| Sign | File Gloss | Role | Solo | Frac% | LB ROC | Narrowed Domains | Verdict |")
        lines.append("|---|---|---|---:|---:|---:|---|---|")
        for row in report["logograms"]:
            dist = row["distribution"]
            meta = row.get("comparison_to_current_file") or {}
            doms = ", ".join(dist.get("narrowed_domains", [])[:3]) or "—"
            lines.append(
                f"| `{row['sign']}` | {str(meta.get('entry', '—'))[:36]} | {dist['inferred_role']} | "
                f"{dist['counts']['standalone']} | {round(dist['fraction_follower_rate'] * 100, 1)}% | "
                f"{dist['lb_roc_ideogram_score']} | {doms} | `{row['verdict']}` |"
            )
        lines.append("")

    if "fractions" in report and report["fractions"].get("available"):
        lines.append("## Metrological Fraction Audit (Kernel K / Corazza–Ferrara)")
        lines.append("")
        lines.append("| Sign | File Value | Corazza 2021 | Bennett | Hits | Verdict |")
        lines.append("|---|---|---|---|---:|---|")
        for frow in report["fractions"]["fractions"]:
            lines.append(
                f"| `{frow['sign']}` | `{frow['file_value']}` | `{frow['corazza_2021']}` | "
                f"`{frow['bennett_legacy']}` | {frow['corpus_hits']} | `{frow['verdict']}` |"
            )
        lines.append("")

    if "narrowed_unread" in report:
        lines.append("## Unread Signs Narrowing Queue")
        lines.append("")
        lines.append("| Sign | Source | Sole-Blocker | Role | Freq/Words | Top Narrowed Value / Domains | Verdict |")
        lines.append("|---|---|---:|---|---:|---|---|")
        for row in report["narrowed_unread"]:
            lex = row.get("phonemic_sweep")
            dist = row["distribution"]
            if lex and lex.get("ranked_candidates"):
                top3 = ", ".join(
                    f"`{c['label']}` (+{c.get('debiased_gain_d', 0)})" for c in lex["ranked_candidates"][:3]
                )
                summary = f"CV top-3: {top3}"
                cnt = f"{lex['n_strict_lb_words']}w/{dist['counts']['total_docs']}d"
            else:
                doms = ", ".join(dist.get("narrowed_domains", [])[:3]) or "open"
                decomp = (row.get("non_phonemic_profile") or {}).get("decomposition")
                d_txt = f" [{decomp['head']}+{'+'.join(decomp['modifiers'])}]" if decomp else ""
                summary = f"{doms}{d_txt}"
                cnt = f"{dist['counts']['standalone']}s/{dist['counts']['total_docs']}d"
            lines.append(
                f"| `{row['sign']}` | {row.get('queue_source', 'unread')} | {row.get('sole_blocker_records', 0)} | "
                f"{dist['inferred_role']} | {cnt} | {summary} | `{row['verdict']}` |"
            )
        lines.append("")

    return "\n".join(lines) + "\n"


def default_cache_dir() -> Path:
    return CACHE / "linear-a" / "sign-audit"
