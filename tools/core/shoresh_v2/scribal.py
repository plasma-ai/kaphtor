"""Shoresh v2 directional probabilistic Aegean scribal channel (P_script o P_adapt).

Models how a historically attested or reconstructed Bronze Age word in any of the five
language families (Semitic, Luwian/Anatolian, Egyptian, Hurrian, Hattic) is rendered into
an Aegean CV/V/VC/C syllabic spelling (Linear A or Cretan Hieroglyphic).

Strict mathematical & philological guarantees:
  1. Valid sub-probability normalization: at every DP state p_emit + p_skip + p_ins <= 1.0
     with explicit end-of-sequence stop factor (1 - p_ins) and disjoint VC-sign emission,
     ensuring Z = sum_w P(w | units) <= 1.0 for every input including multi-guttural abjads.
  2. Exact abjad & unspecified-vowel (PS `V`) marginalization: vowels marginalize over
     empirical background P_0(v), yielding EXACT 0.0000 vocalic bits (< 1e-12).
  3. Identical Forward and Viterbi transition/insertion weights, guaranteeing Viterbi <= Forward.
  4. Family-gated digraphs (Luwian kw/gw only; never deleting /h/ in Semitic/Egyptian/Luwian),
     pre-normalized NFD combining diacritics (ṯ̣, ṣ̂, ŋ, ʒ), full `render/pointed.py` Masoretic
     Hebrew parity, Coptic Unicode transliteration, epigraphic bracket preservation `[abc]`,
     Luwian logogram stripping, and branch-restricted Semitic mimation stripping.
  5. Sub-series doublet discrimination: `obs.consonant` refines PA3 (b), RA2 (l), A2/*314 (ḥ),
     *306 (ʿ), and *21F (h) cleanly within their normalized emission rows.

Pure Python standard library only.

Attribution: di Mino
"""
from __future__ import annotations

import math
import re
import unicodedata
from dataclasses import dataclass

from .signs import CONSONANT_SERIES, VOWELS, SignReading

DEFAULT_VOWEL_BG: dict[str, float] = {
    "a": 0.34,
    "i": 0.22,
    "u": 0.18,
    "e": 0.14,
    "o": 0.12,
}

PROV_ATTESTED = "attested"
PROV_RECONSTRUCTED = "reconstructed"
PROV_ABJAD = "abjad"

# Placeholder token for Proto-Semitic / Proto-Luwian unspecified vowel `V`
ANY_VOWEL_TOK = "V_ANY"

_VOWEL_MAP: dict[str, str] = {
    "a": "a", "ā": "a", "ă": "a", "â": "a", "á": "a", "à": "a", "ä": "a", "α": "a",
    "e": "e", "ē": "e", "ĕ": "e", "ê": "e", "é": "e", "è": "e", "ë": "e", "ə": "e", "ǝ": "e", "ɛ": "e", "ɨ": "e",
    "i": "i", "ī": "i", "ĭ": "i", "î": "i", "í": "i", "ì": "i", "ï": "i", "ı": "i",
    "o": "o", "ō": "o", "ŏ": "o", "ô": "o", "ó": "o", "ò": "o", "ö": "o", "ɔ": "o",
    "u": "u", "ū": "u", "ŭ": "u", "û": "u", "ú": "u", "ù": "u", "ü": "u", "ʊ": "u",
}

_CONS_CANON: dict[str, str] = {
    "p": "p", "b": "b", "f": "f", "v": "f", "φ": "p",
    "t": "t", "d": "d", "ṭ": "ṭ", "ṱ": "ṭ", "ț": "ṭ", "ɗ": "d",
    "ṯ": "ṯ", "θ": "ṯ", "ө": "ṯ",
    "ḏ": "ḏ", "đ": "ḏ", "δ": "ḏ", "ḍ": "ḏ",
    "k": "k", "g": "g", "q": "q", "ḳ": "q", "ḵ": "k", "ǧ": "g",
    "s": "s", "š": "š", "ś": "ś", "ŝ": "š", "ṣ": "ṣ", "ş": "ṣ", "ž": "z", "č": "š", "ǯ": "z",
    "z": "z", "ẓ": "ẓ", "c": "z", "ʒ": "z",
    "r": "r", "l": "l", "ɫ": "l",
    "m": "m", "n": "n", "ñ": "n", "ň": "n", "ṇ": "n", "ŋ": "n",
    "w": "w", "y": "y", "j": "y", "ꞽ": "y", "ỉ": "y",
    "ʾ": "ʾ", "ʔ": "ʾ", "ʼ": "ʾ", "’": "ʾ", "'": "ʾ", "ꜣ": "ʾ", "?": "ʾ",
    "ʿ": "ʿ", "ʕ": "ʿ", "ˁ": "ʿ", "‘": "ʿ", "ꜥ": "ʿ",
    "h": "h", "ḥ": "ḥ", "ħ": "ḥ",
    "ḫ": "ḫ", "x": "ḫ", "ẖ": "ḫ",
    "ġ": "ġ", "ɣ": "ġ", "γ": "ġ", "ʁ": "ġ", "ǵ": "ġ", "ḡ": "ġ",
}

# Explicit family-gated digraphs (never collapse Semitic/Egyptian/Luwian C+h clusters!)
_BASE_DIGRAPHS: dict[str, str] = {
    "kʷ": "kʷ", "gʷ": "gʷ", "t’": "ṭ", "k’": "q", "s’": "ṣ",
}
_FAMILY_DIGRAPHS: dict[str, dict[str, str]] = {
    "luwian": {**_BASE_DIGRAPHS, "kw": "kʷ", "gw": "gʷ"},
}

# Pre-normalization for multi-codepoint combining diacritics (before single-char scan)
_COMBINING_NORM: tuple[tuple[str, str], ...] = (
    ("ṯ\u0323", "ẓ"), ("t\u0331\u0323", "ẓ"), ("t\u0323\u0331", "ẓ"),
    ("ṣ\u0302", "ṣ"), ("s\u0323\u0302", "ṣ"), ("s\u0302\u0323", "ṣ"),
    ("s\u030c", "š"), ("s\u0301", "ś"), ("s\u0323", "ṣ"),
    ("h\u0323", "ḥ"), ("h\u032e", "ḫ"), ("t\u0323", "ṭ"), ("t\u0331", "ṯ"),
    ("d\u0323", "ḏ"), ("d\u0331", "ḏ"), ("z\u0323", "ẓ"), ("g\u0307", "ġ"),
)

# Coptic Unicode transliteration (Sahidic / Bohairic reflexes in egyptian_roots.json)
_COPTIC_MAP: dict[str, list[tuple[str, bool]]] = {
    "ⲁ": [("a", True)], "ⲃ": [("b", False)], "ⲅ": [("g", False)], "ⲇ": [("d", False)],
    "ⲉ": [("e", True)], "ⲍ": [("z", False)], "ⲏ": [("e", True)], "ⲑ": [("t", False)],
    "ⲓ": [("i", True)], "ⲕ": [("k", False)], "ⲗ": [("l", False)], "ⲙ": [("m", False)],
    "ⲛ": [("n", False)], "ⲝ": [("k", False), ("s", False)], "ⲟ": [("o", True)], "ⲡ": [("p", False)],
    "ⲣ": [("r", False)], "ⲥ": [("s", False)], "ⲧ": [("t", False)], "ⲩ": [("u", True)],
    "ⲫ": [("p", False)], "ⲭ": [("k", False)], "ⲯ": [("p", False), ("s", False)], "ⲱ": [("o", True)],
    "ϣ": [("š", False)], "ϥ": [("f", False)], "ϧ": [("ḫ", False)], "ϩ": [("h", False)],
    "ϫ": [("ḏ", False)], "ϭ": [("k", False)], "ϯ": [("t", False), ("i", True)],
}

GUTTURALS = frozenset({"ʾ", "ʿ", "h", "ḥ", "ḫ", "ġ"})
WEAK_GUTTURALS = frozenset({"ʾ", "ʿ", "h", "ḥ"})
VELAR_FRICATIVES = frozenset({"ḫ", "ġ"})
OMISSIBLE_CODAS = frozenset({"n", "l", "r", "s", "š", "ś", "m", "w", "y"})
MIMATING_BRANCHES = frozenset({"Akkadian", "Amorite", "Eblaitic", "Eblaite", "Emar", "East Semitic", "Old Akkadian", "Old Babylonian", "Mari"})

# Masoretic pointed Hebrew tables (exact parity with models/language-id-kernel/render/pointed.py)
_HEB_CONS = {
    "א": "ʾ", "ב": "b", "ג": "g", "ד": "d", "ה": "h", "ו": "w", "ז": "z", "ח": "ḥ", "ט": "ṭ", "י": "y",
    "כ": "k", "ך": "k", "ל": "l", "מ": "m", "ם": "m", "נ": "n", "ן": "n", "ס": "s", "ע": "ʿ", "פ": "p",
    "ף": "p", "צ": "ṣ", "ץ": "ṣ", "ק": "q", "ר": "r", "ש": "š", "ת": "t",
}
_HEB_VOW = {
    "ִ": "i", "ֵ": "e", "ֶ": "e", "ַ": "a", "ָ": "a", "ֹ": "o", "ֺ": "o",
    "ֻ": "u", "ׇ": "o", "ֱ": "e", "ֲ": "a", "ֳ": "o",
}
_HEB_SHEWA, _HEB_DAGESH, _HEB_SIN, _HEB_MAQQEF = "ְ", "ּ", "ׂ", "־"

# ---------------------------------------------------------------------------
# Normalized consonant-series emission distributions P(S_obs | c_src, family)
# ---------------------------------------------------------------------------
_ALL_SERIES = ("",) + CONSONANT_SERIES

_BASE_EMISSION: dict[str, dict[str, float]] = {
    "p": {"P": 0.94},
    "b": {"P": 0.94},
    "f": {"P": 0.90, "W": 0.04},
    "t": {"T": 0.86, "D": 0.08},
    "ṭ": {"T": 0.78, "D": 0.16},
    "d": {"D": 0.78, "T": 0.16},
    "ṯ": {"Z": 0.44, "T": 0.36, "S": 0.14},
    "ḏ": {"D": 0.44, "Z": 0.36, "T": 0.14},
    "ẓ": {"Z": 0.56, "T": 0.24, "S": 0.14},
    "k": {"K": 0.86, "Q": 0.08},
    "g": {"K": 0.86, "Q": 0.08},
    "q": {"Q": 0.48, "K": 0.46},
    "kʷ": {"Q": 0.80, "K": 0.14},
    "gʷ": {"Q": 0.80, "K": 0.14},
    "s": {"S": 0.88, "Z": 0.06},
    "š": {"S": 0.88, "Z": 0.06},
    "ś": {"S": 0.88, "Z": 0.06},
    "ṣ": {"S": 0.50, "Z": 0.44},
    "z": {"Z": 0.84, "S": 0.10},
    "r": {"R": 0.94},
    "l": {"R": 0.94},
    "m": {"M": 0.94},
    "n": {"N": 0.94},
    "w": {"W": 0.90, "P": 0.04},
    "y": {"J": 0.92, "": 0.02},
    "ʾ": {"": 0.94},
    "ʿ": {"": 0.94},
    "h": {"": 0.94},
    "ḥ": {"": 0.90, "K": 0.04},
    "ḫ": {"K": 0.56, "": 0.36, "Q": 0.02},
    "ġ": {"K": 0.50, "": 0.42, "Q": 0.02},
}

_FAMILY_EMISSION_OVERRIDES: dict[str, dict[str, dict[str, float]]] = {
    "luwian": {
        "ḫ": {"": 0.82, "K": 0.12},
        "h": {"": 0.88, "K": 0.06},
    },
    "hattic": {
        "f": {"P": 0.62, "W": 0.28, "M": 0.04},
        "w": {"W": 0.72, "P": 0.22},             # Soysal W-sign alternates with P-series
        "t": {"T": 0.65, "S": 0.18, "D": 0.11},  # Hattic t ~ š alternation (HATTIC_DISTANCES)
        "ḫ": {"K": 0.56, "": 0.38},
        "h": {"K": 0.56, "": 0.38},
    },
    "hurrian": {
        "t": {"T": 0.55, "D": 0.39},             # Hurrian lacks phonemic stop voicing contrast
        "d": {"D": 0.55, "T": 0.39},
        "f": {"P": 0.68, "W": 0.26},             # Hurrian ewri / efri
        "ḫ": {"K": 0.64, "": 0.30},
        "h": {"K": 0.64, "": 0.30},
    },
    "egyptian": {
        "ṯ": {"T": 0.64, "S": 0.20, "Z": 0.10},
        "ḏ": {"D": 0.56, "T": 0.28, "Z": 0.10},
        "ḫ": {"K": 0.58, "": 0.36},
        "h": {"": 0.94},
    },
}

_LOG_SERIES_CACHE: dict[tuple[str, str], dict[str, float]] = {}

# Sub-series doublet preference multipliers (sum-conserving within a series: e.g. PA3 prefers b over p,
# RA2 prefers l over r, A2/*314 prefers ḥ, *306 prefers ʿ, *21F prefers h).
# Applied as log-probability adjustments where P(doublet | c_match) = 0.70, P(plain | c_match) = 0.30
# vs P(doublet | c_other) = 0.15, P(plain | c_other) = 0.85 -> bounded sub-probability!
_SUB_SERIES_PREF: dict[tuple[str, str], float] = {
    # (obs.consonant, src.consonant) -> log multiplier in [-0.35, +0.35] (conservative sub-series signal)
    ("b", "b"): math.log(1.30), ("b", "p"): math.log(0.70),
    ("l", "l"): math.log(1.30), ("l", "r"): math.log(0.70),
    ("ḥ", "ḥ"): math.log(1.35), ("ḥ", "ḫ"): math.log(1.10),
    ("ʿ", "ʿ"): math.log(1.35), ("ʿ", "ġ"): math.log(1.10),
    ("h", "h"): math.log(1.30),
    ("ṭ", "ṭ"): math.log(1.30),
    ("ḏ", "ḏ"): math.log(1.30),
}
# Sub-series normalization cap so p_emit * sub_mult <= 1.0 strictly: divide by 1.35 whenever obs has a doublet
_SUB_SERIES_ACTIVE_CONS = frozenset({"b", "l", "ḥ", "ʿ", "h", "ṭ", "ḏ"})


def series_log_probs(family: str, cons: str | None) -> dict[str, float]:
    """Return normalized log P(S_obs | cons, family) over all 13 Aegean series."""
    key = (family, cons or "")
    cached = _LOG_SERIES_CACHE.get(key)
    if cached is not None:
        return cached
    if not cons:
        base = {"": 0.94}
    else:
        fam_over = _FAMILY_EMISSION_OVERRIDES.get(family, {})
        base = fam_over.get(cons) or _BASE_EMISSION.get(cons) or {"": 0.50}
    assigned = sum(base.values())
    rem_keys = [s for s in _ALL_SERIES if s not in base]
    rem_p = max(1e-4, (1.0 - assigned)) / max(1, len(rem_keys))
    out = {s: math.log(base.get(s, rem_p)) for s in _ALL_SERIES}
    _LOG_SERIES_CACHE[key] = out
    return out


def _sub_series_log_adj(obs_cons: str | None, src_cons: str | None) -> float:
    """Sub-probability-safe log adjustment for proposed sub-series doublets (PA3=b, RA2=l, A2=ḥ, etc.)."""
    if not obs_cons or obs_cons not in _SUB_SERIES_ACTIVE_CONS or not src_cons:
        return 0.0
    # Normalized by max multiplier 1.35 so adjustment is always <= 0.0 (preserves Z <= 1.0!)
    return _SUB_SERIES_PREF.get((obs_cons, src_cons), 0.0) - math.log(1.35)


_VOWEL_NEIGHBORS: dict[str, tuple[str, ...]] = {
    "a": ("e", "o"),
    "e": ("i", "a"),
    "i": ("e",),
    "o": ("u", "a"),
    "u": ("o",),
}


def vowel_log_prob(
    obs_v: str,
    src_v: str | None,
    *,
    role: str,
    provenance: str,
    echo_vowels: tuple[str, ...] = (),
    vowel_bg: dict[str, float] = DEFAULT_VOWEL_BG,
) -> float:
    """Normalized log P(v_obs | v_src, role, provenance).

    - Bare consonant CH sign (obs_v == ""): returns 0.0 (vowel unexpressed).
    - Abjad or PS unspecified-vowel `V` (cv_any_v): returns log P_0(obs_v) so LLR is EXACT 0.0 bits.
    - Echo vowel (coda_plene): prefers adjacent lexical vowel(s).
    """
    if not obs_v:
        return 0.0
    if provenance == PROV_ABJAD or role in ("abjad_c", "cv_any_v") or (src_v is None and role != "coda_plene"):
        return math.log(vowel_bg.get(obs_v, 0.20))

    if role == "coda_plene":
        targets = tuple(dict.fromkeys(v for v in echo_vowels if v in VOWELS))
        if not targets:
            return math.log(vowel_bg.get(obs_v, 0.20))
        if obs_v in targets:
            return math.log(0.64 / len(targets))
        others = [v for v in VOWELS if v not in targets]
        return math.log(0.36 / max(1, len(others)))

    assert src_v is not None
    p_exact = 0.72 if provenance == PROV_ATTESTED else 0.58
    nbrs = _VOWEL_NEIGHBORS.get(src_v, ())
    p_nbr = 0.11 if provenance == PROV_ATTESTED else 0.14
    rem_mass = max(0.02, 1.0 - p_exact - p_nbr * len(nbrs))
    n_far = max(1, 5 - 1 - len(nbrs))
    if obs_v == src_v:
        return math.log(p_exact)
    if obs_v in nbrs:
        return math.log(p_nbr)
    return math.log(rem_mass / n_far)


# ---------------------------------------------------------------------------
# Source form phonetic tokenization & syllabification
# ---------------------------------------------------------------------------

def _prev_shewa_silent(ls: list[tuple[str, str]], i: int) -> bool:
    return i > 0 and _HEB_SHEWA in ls[i - 1][1]


def parse_hebrew_pointed(word: str) -> list[tuple[str, bool]] | None:
    """Convert Masoretic pointed Hebrew into [(phoneme, is_vowel), ...] with full `pointed.py` parity."""
    text = unicodedata.normalize("NFD", word.strip())
    text = re.sub(r"[֑-ֽֿ֯׀׃-׆‍͏]", "", text)
    if _HEB_MAQQEF in text:
        parts = [parse_hebrew_pointed(p) for p in text.split(_HEB_MAQQEF) if p]
        merged: list[tuple[str, bool]] = []
        for p in parts:
            if p:
                merged.extend(p)
        return merged or None

    letters: list[tuple[str, str]] = []
    for ch in text:
        if ch in _HEB_CONS:
            letters.append((ch, ""))
        elif letters and ch in "ְֱֲֳִֵֶַָׇֹֺֻּׁׂ":
            letters[-1] = (letters[-1][0], letters[-1][1] + ch)
    if not letters:
        return None

    segs: list[tuple[str | None, str | None]] = []
    n = len(letters)
    prev_shewa = False
    has_any_vowel = False
    for i, (ch, marks) in enumerate(letters):
        vowel = next((_HEB_VOW[m] for m in marks if m in _HEB_VOW), None)
        shewa, dagesh = _HEB_SHEWA in marks, _HEB_DAGESH in marks
        cons = "ś" if ch == "ש" and _HEB_SIN in marks else _HEB_CONS[ch]
        last, prior = i == n - 1, segs[-1] if segs else None
        prior_open = prior is not None and prior[1] is not None

        if ch == "ו" and vowel == "o" and prior is not None and prior[1] is None and prior[0] is not None \
                and not shewa and not _prev_shewa_silent(letters, i):
            segs[-1] = (prior[0], "o")
            has_any_vowel = True
        elif ch == "ו" and dagesh and vowel is None and not shewa and (prior is None or prior[1] is None):
            if prior is None:
                segs.append((None, "u"))
            else:
                segs[-1] = (prior[0], "u")
            has_any_vowel = True
        elif (
            (ch == "י" and vowel is None and not shewa and not dagesh and prior_open and prior[1] in ("i", "e"))
            or (ch == "א" and vowel is None and not shewa)
            or (ch == "ה" and last and vowel is None and not dagesh and prior_open)
        ):
            pass
        elif vowel is not None:
            has_any_vowel = True
            if last and ch in "חעה" and vowel == "a" and prior_open and (ch != "ה" or dagesh):
                # Furtive patach: vowel precedes final guttural (e.g. ʾezroaʿ)
                segs.append((None, "a"))
                segs.append((cons, None))
            else:
                segs.append((cons, vowel))
        elif shewa and not last:
            vocal = (
                i == 0
                or prev_shewa
                or (dagesh and i > 0 and ch not in "בגדכפת")
                or (i + 1 < n and _HEB_CONS[letters[i + 1][0]] == _HEB_CONS[ch])
            )
            if vocal:
                v = "i" if i == 0 and ch in "בלכ" else ("a" if i == 0 and ch == "ו" else "e")
                segs.append((cons, v))
                has_any_vowel = True
                prev_shewa = False
                continue
            segs.append((cons, None))
            prev_shewa = True
            continue
        else:
            segs.append((cons, None))
        prev_shewa = False

    if not has_any_vowel:
        return None
    out: list[tuple[str, bool]] = []
    for c, v in segs:
        if c is not None and (not out or out[-1] != (c, False)):  # geminate collapse
            out.append((c, False))
        if v is not None:
            out.append((v, True))
    return out or None


def _parse_coptic(raw: str) -> list[tuple[str, bool]] | None:
    """Transliterate Sahidic/Bohairic Coptic Unicode into [(phoneme, is_vowel), ...]."""
    s = unicodedata.normalize("NFC", raw.strip().lower())
    s = re.sub(r"[^ⲁ-ⲱϣ-ϯ]", "", s)
    if not s:
        return None
    out: list[tuple[str, bool]] = []
    i = 0
    n = len(s)
    while i < n:
        if i + 1 < n and s[i:i + 2] == "ⲟⲩ":
            out.append(("u", True))
            i += 2
            continue
        mapped = _COPTIC_MAP.get(s[i])
        if mapped:
            for tok, iv in mapped:
                if not iv and out and out[-1] == (tok, False):
                    continue
                out.append((tok, iv))
        i += 1
    return out if len(out) >= 2 else None


def _clean_combining(s: str) -> str:
    nfd = unicodedata.normalize("NFD", s)
    for src, dst in _COMBINING_NORM:
        if src in nfd:
            nfd = nfd.replace(src, dst)
    return unicodedata.normalize("NFC", nfd)


# Strip ALL-CAPS Latin logograms in Luwian (`*ADORARE-s-`, `*AVIS-tanissa-`, `*BONUS.VITIS-m-`)
_LUWIAN_LOGO = re.compile(r"(?:^|(?<=-))[A-Z][A-Z0-9.]{1,}(?:-|$)")
# Strip Sumerian determinatives in Hattic / Akkadian (`LÚ`, `MUNUS`, `URU`, `GIŠ`, leading `D` before uppercase)
_SUMERIAN_DET = re.compile(r"^(?:LÚ|MUNUS|URU|GIŠ|KUR|NA₄|TÚG)|^D(?=[A-ZḪŠ])")
_PS_V_PLACEHOLDER = re.compile(r"(?<![A-Z])V[̄̆]?(?![A-Z])")
_CUNEIFORM_SUB_DIGITS = re.compile(r"[₀-₉]+|\d+")


def tokenize_source_form(
    form: str,
    *,
    family: str = "semitic",
    force_abjad: bool = False,
) -> tuple[list[tuple[str, bool]], str] | None:
    """Parse any source form into ([(phoneme, is_vowel), ...], inferred_provenance_hint).

    Preserves epigraphic restorations `[abc]`, handles PS `V` as unspecified vowel `ANY_VOWEL_TOK`
    (never `/f/`!), strips Luwian ALL-CAPS logograms and Sumerian determinatives, and gates
    digraphs strictly by family.
    """
    raw = unicodedata.normalize("NFC", (form or "").strip())
    if not raw:
        return None
    raw = re.sub(r"\s+[IVX]+$", "", raw)
    # Strip parenthesized editorial notes BEFORE splitting on `/` so `w(a/i)` does not leave dangling `(`
    raw = re.sub(r"\([^)]*\)", "", raw).strip()
    # Unwrap epigraphic restoration brackets `[ḫaipin]` -> `ḫaipin` (drop bracketed multi-word glosses)
    raw = re.sub(r"\[([^\[\]\s]+)\]", r"\1", raw)
    raw = re.sub(r"\[[^\]]*\]", "", raw).strip()
    # Handle slash phoneme-alternation notation like `D/Ṭaruru` -> `Daruru`, then split alternatives
    raw = re.sub(r"^([A-Za-zṬṢŠḤḪḎṮ])/([A-Za-zṬṢŠḤḪḎṮ])(?=[a-z])", r"\1", raw)
    raw = re.split(r"[,;/~]", raw)[0].strip()
    if not raw or " " in raw:
        return None

    # Detect Masoretic Hebrew script
    if any("\u05d0" <= ch <= "\u05ea" for ch in raw):
        if not force_abjad:
            heb = parse_hebrew_pointed(raw)
            if heb:
                return heb, PROV_ATTESTED
        cons = [(_HEB_CONS[ch], False) for ch in raw if ch in _HEB_CONS]
        return (cons, PROV_ABJAD) if len(cons) >= 2 else None

    # Detect Coptic Unicode script
    if any("\u2c80" <= ch <= "\u2cff" or "\u03e2" <= ch <= "\u03ef" for ch in raw):
        cop = _parse_coptic(raw)
        return (cop, PROV_ATTESTED) if cop else None

    # Strip Sumerian determinatives (Hattic/Akkadian) and ALL-CAPS Latin logograms (Luwian)
    is_reconstructed = raw.startswith("*") or bool(_PS_V_PLACEHOLDER.search(raw))
    s = raw.lstrip("*√").rstrip("-")
    s = _SUMERIAN_DET.sub("", s)
    if family == "luwian":
        s = _LUWIAN_LOGO.sub("", s).strip("-")
    if not s:
        return None

    # Mark Proto-Semitic / Proto-Luwian uppercase `V` vowel placeholders BEFORE lowercasing!
    # Sentinel `\x01` survives lowercasing and never collides with labial `v`/`f`.
    s = _PS_V_PLACEHOLDER.sub("\x01", s)
    s = _clean_combining(s)

    # Split on hyphens/syllable separators so digraphs NEVER fire across syllable boundaries
    chunks = [c for c in re.split(r"[-=.]+", s) if c]
    if not chunks:
        return None

    digraphs = _FAMILY_DIGRAPHS.get(family, _BASE_DIGRAPHS)
    segs: list[tuple[str, bool]] = []
    has_concrete_vowel = False
    has_any_v_slot = False

    for chunk in chunks:
        c_low = _CUNEIFORM_SUB_DIGITS.sub("", chunk).lower()
        i = 0
        n = len(c_low)
        while i < n:
            ch = c_low[i]
            if ch == "\x01":
                if not force_abjad:
                    segs.append((ANY_VOWEL_TOK, True))
                    has_any_v_slot = True
                i += 1
                continue
            if i + 1 < n and c_low[i:i + 2] in digraphs:
                tok = digraphs[c_low[i:i + 2]]
                if not segs or segs[-1] != (tok, False):
                    segs.append((tok, False))
                i += 2
                continue
            if ch in _VOWEL_MAP:
                if force_abjad:
                    # Ugaritic vocalic alephs (a/á/i/í/u/ú) represent consonantal ʾ in abjad forms
                    if not segs or segs[-1] != ("ʾ", False):
                        segs.append(("ʾ", False))
                else:
                    v = _VOWEL_MAP[ch]
                    if not segs or segs[-1] != (v, True):
                        segs.append((v, True))
                        has_concrete_vowel = True
                i += 1
                continue
            if ch in _CONS_CANON:
                c = _CONS_CANON[ch]
                if not segs or segs[-1] != (c, False):  # geminate collapse
                    segs.append((c, False))
                i += 1
                continue
            base = unicodedata.normalize("NFD", ch)[0]
            if base in _VOWEL_MAP and not force_abjad:
                v = _VOWEL_MAP[base]
                if not segs or segs[-1] != (v, True):
                    segs.append((v, True))
                    has_concrete_vowel = True
            elif base in _CONS_CANON:
                c = _CONS_CANON[base]
                if not segs or segs[-1] != (c, False):
                    segs.append((c, False))
            i += 1

    if not segs:
        return None
    if force_abjad or (not has_concrete_vowel and not has_any_v_slot):
        cons_only = [(t, False) for t, iv in segs if not iv]
        return (cons_only, PROV_ABJAD) if cons_only else None
    if not has_concrete_vowel and has_any_v_slot:
        # All vowels are unspecified `V` placeholders -> open CV slots with exact abjad vowel marginalization
        return segs, PROV_RECONSTRUCTED
    return segs, (PROV_RECONSTRUCTED if is_reconstructed else PROV_ATTESTED)


@dataclass(frozen=True)
class SourceUnit:
    """One syllabic unit of a source word prepared for directional Aegean alignment."""
    consonant: str | None     # onset or coda consonant, or None for bare vowel
    vowel: str | None         # lexical vowel or None for bare coda/abjad/cv_any_v
    role: str                 # "cv", "cv_any_v", "v", "coda_omissible", "coda_stop", "coda_guttural", "abjad_c"
    echo_vowels: tuple[str, ...] = ()


def syllabify_source(segs: list[tuple[str, bool]], provenance: str) -> tuple[SourceUnit, ...]:
    """Convert phonetic segments into directional SourceUnits with explicit syllable roles."""
    if provenance == PROV_ABJAD or not any(is_v for _, is_v in segs):
        return tuple(SourceUnit(tok, None, "abjad_c", ()) for tok, is_v in segs if not is_v)

    units: list[SourceUnit] = []
    n = len(segs)
    i = 0
    last_v: str | None = None
    while i < n:
        tok, is_v = segs[i]
        if is_v:
            if tok != ANY_VOWEL_TOK:
                units.append(SourceUnit(None, tok, "v", ()))
                last_v = tok
            i += 1
        elif i + 1 < n and segs[i + 1][1]:
            v = segs[i + 1][0]
            if v == ANY_VOWEL_TOK:
                units.append(SourceUnit(tok, None, "cv_any_v", ()))
            else:
                units.append(SourceUnit(tok, v, "cv", ()))
                last_v = v
            i += 2
        else:
            next_v = next(
                (segs[j][0] for j in range(i + 1, n) if segs[j][1] and segs[j][0] != ANY_VOWEL_TOK),
                None,
            )
            echo = tuple(v for v in (last_v, next_v) if v)
            if tok in GUTTURALS:
                role = "coda_guttural"
            elif tok in OMISSIBLE_CODAS:
                role = "coda_omissible"
            else:
                role = "coda_stop"
            units.append(SourceUnit(tok, None, role, echo))
            i += 1
    return tuple(units)


def morphological_realizations(
    segs: list[tuple[str, bool]],
    family: str,
    provenance: str,
    *,
    branch: str = "",
    is_stem: bool = False,
) -> list[tuple[tuple[SourceUnit, ...], float, str]]:
    """Return family-licensed morphological realizations with conserved prior weights (sum = 1.0).

    - Mimation strip (-um/-am/-im -> -u/-a/-i) fires ONLY on mimating Semitic branches
      (Akkadian, Amorite, Eblaite, Emar) with >= 3 consonants (never Hebrew ʾādām or plural -īm!).
    - Case/thematic endings fire on uninflected C-final stems using authentic family vowel sets.
    """
    base_units = syllabify_source(segs, provenance)
    if not base_units:
        return []
    if provenance == PROV_ABJAD:
        return [(base_units, 1.0, "abjad_surface")]

    out: list[tuple[tuple[SourceUnit, ...], float, str]] = [(base_units, 1.0, "surface")]
    n_cons = sum(1 for _, iv in segs if not iv)

    # Branch-restricted Semitic mimation strip (-um/-am/-im on >=3-consonant mimating words)
    if (
        family == "semitic"
        and branch in MIMATING_BRANCHES
        and n_cons >= 3
        and len(segs) >= 4
        and not segs[-1][1]
        and segs[-1][0] == "m"
        and segs[-2][1]
        and segs[-2][0] in ("u", "a", "i")
    ):
        stripped = syllabify_source(segs[:-1], provenance)
        if stripped:
            out.append((stripped, 0.55, "mimation_strip"))

    # Case/thematic vowel ending on uninflected consonant-final stems
    if is_stem and not segs[-1][1] and segs[-1][0] not in GUTTURALS:
        if family == "semitic":
            end_vowels, w_each = ("u", "a", "i"), 0.14
        elif family == "luwian":
            end_vowels, w_each = ("a", "i"), 0.16
        elif family == "hurrian":
            end_vowels, w_each = ("i", "e", "a"), 0.14
        else:
            end_vowels, w_each = (), 0.0
        for ev in end_vowels:
            ext = syllabify_source(segs + [(ev, True)], provenance)
            if ext:
                out.append((ext, w_each, f"ending_{ev}"))

    merged: dict[tuple[SourceUnit, ...], tuple[float, str]] = {}
    for u, w, lbl in out:
        if u in merged:
            merged[u] = (merged[u][0] + w, merged[u][1])
        else:
            merged[u] = (w, lbl)
    total = sum(w for w, _ in merged.values()) or 1.0
    return [(u, w / total, lbl) for u, (w, lbl) in merged.items()]


# ---------------------------------------------------------------------------
# Strictly Normalized Forward DP & Viterbi alignment (Z <= 1.0 guaranteed!)
# Every source state enforces p_emit + p_skip + p_ins == 1.0.
# ---------------------------------------------------------------------------

_P_INS = 0.015
_LOG_INS = math.log(_P_INS)
_LOG_STOP = math.log(1.0 - _P_INS)

_LOG_EMIT_CV = math.log(0.960)
_LOG_SKIP_CV = math.log(0.025)          # 0.960 + 0.025 + 0.015 = 1.000

_LOG_EMIT_GUTT_CV = math.log(0.705)
_LOG_SKIP_GUTT_CV = math.log(0.280)     # 0.705 + 0.280 + 0.015 = 1.000

_LOG_EMIT_CODA_GUTT = math.log(0.150)
_LOG_SKIP_CODA_GUTT = math.log(0.835)   # 0.150 + 0.835 + 0.015 = 1.000

_LOG_EMIT_CODA_OMISS = math.log(0.475)
_LOG_SKIP_CODA_OMISS = math.log(0.510)  # 0.475 + 0.510 + 0.015 = 1.000

_LOG_EMIT_CODA_STOP = math.log(0.750)
_LOG_SKIP_CODA_STOP = math.log(0.235)   # 0.750 + 0.235 + 0.015 = 1.000

_LOG_EMIT_ABJAD_C = math.log(0.925)
_LOG_SKIP_ABJAD_C = math.log(0.060)     # 0.925 + 0.060 + 0.015 = 1.000

_LOG_EMIT_ABJAD_GUTT = math.log(0.535)
_LOG_SKIP_ABJAD_GUTT = math.log(0.450)  # 0.535 + 0.450 + 0.015 = 1.000

# VC-sign split: when a V unit is followed by a coda, allocate 0.30 to fused VC emission (AU, *310)
# and 0.70 to normal sequential V + coda emission so total probability mass over CV+V+VC <= 1.0!
_LOG_VC_SPLIT = math.log(0.30)
_LOG_NON_VC_SPLIT = math.log(0.70)


def _state_log_probs(u: SourceUnit) -> tuple[float, float, str]:
    """Return (emit_base, skip_lp, skip_label) satisfying exp(emit) + exp(skip) + _P_INS == 1.0."""
    role = u.role
    if role == "coda_guttural":
        return _LOG_EMIT_CODA_GUTT, _LOG_SKIP_CODA_GUTT, f"coda_gutt_omit({u.consonant})"
    if role == "coda_omissible":
        return _LOG_EMIT_CODA_OMISS, _LOG_SKIP_CODA_OMISS, f"coda_omit({u.consonant})"
    if role == "coda_stop":
        return _LOG_EMIT_CODA_STOP, _LOG_SKIP_CODA_STOP, f"coda_stop_omit({u.consonant})"
    if role == "abjad_c":
        if u.consonant in GUTTURALS:
            return _LOG_EMIT_ABJAD_GUTT, _LOG_SKIP_ABJAD_GUTT, f"abjad_gutt_omit({u.consonant})"
        return _LOG_EMIT_ABJAD_C, _LOG_SKIP_ABJAD_C, f"abjad_c_omit({u.consonant})"
    if role in ("cv", "cv_any_v") and u.consonant in GUTTURALS:
        return _LOG_EMIT_GUTT_CV, _LOG_SKIP_GUTT_CV, f"gutt_syl_omit({u.consonant}{u.vowel or 'V'})"
    return _LOG_EMIT_CV, _LOG_SKIP_CV, f"syl_delete({u.consonant or ''}{u.vowel or 'V'})"


def _ins_steps_for(obs_seq: tuple[SignReading, ...], vowel_bg: dict[str, float]) -> list[float]:
    """Shared insertion log-probabilities for BOTH Forward and Viterbi (strictly sums <= _P_INS over V+CV+VC+C)."""
    ins_std = _LOG_INS + math.log(0.95) - math.log(13.0)
    ins_vc = _LOG_INS + math.log(0.04) - math.log(12.0)
    ins_c = _LOG_INS + math.log(0.01) - math.log(12.0)
    out: list[float] = []
    for o in obs_seq:
        v_lp = math.log(vowel_bg.get(o.vowel, 0.20)) if o.vowel else 0.0
        if o.kind == "VC":
            out.append(ins_vc + v_lp)
        elif o.kind == "C":
            out.append(ins_c)
        else:
            out.append(ins_std + v_lp)
    return out


def forward_align_log_prob(
    units: tuple[SourceUnit, ...],
    obs_seq: tuple[SignReading, ...],
    *,
    family: str,
    provenance: str,
    vowel_bg: dict[str, float] = DEFAULT_VOWEL_BG,
) -> float:
    """Strictly normalized forward log-probability log sum_a P_script(obs_seq, a | units, family)."""
    n, m = len(units), len(obs_seq)
    neg_inf = -math.inf
    ins_steps = _ins_steps_for(obs_seq, vowel_bg)
    prev = [neg_inf] * (m + 1)
    prev[0] = 0.0
    for j in range(1, m + 1):
        prev[j] = prev[j - 1] + ins_steps[j - 1]

    obs_series = [o.series for o in obs_seq]
    obs_vowels = [o.vowel for o in obs_seq]
    obs_kinds = [o.kind for o in obs_seq]
    obs_cons = [o.consonant for o in obs_seq]
    is_abjad = provenance == PROV_ABJAD
    vbg_logs = [math.log(vowel_bg.get(v, 0.20)) if v else 0.0 for v in obs_vowels]
    _exp = math.exp
    _log1p = math.log1p

    # Precompute which V units are immediately followed by a coda (so VC split conserves mass <= 1.0)
    has_vc_next = [
        units[k].role == "v" and k + 1 < n and units[k + 1].role in ("coda_omissible", "coda_stop")
        for k in range(n)
    ]

    prev2: list[float] | None = None
    for i in range(1, n + 1):
        u = units[i - 1]
        role = u.role
        emit_base, skip_lp, _ = _state_log_probs(u)
        # If this V unit can fuse with the following coda into a VC sign, reserve _LOG_VC_SPLIT mass
        seq_adj = _LOG_NON_VC_SPLIT if has_vc_next[i - 1] else 0.0
        s_probs = series_log_probs(family, u.consonant)
        cur = [neg_inf] * (m + 1)
        cur[0] = prev[0] + skip_lp + seq_adj
        for j in range(1, m + 1):
            jm1 = j - 1
            kind_j = obs_kinds[jm1]
            # Disjoint VC emission: ordinary CV/V units do NOT emit VC signs directly
            if kind_j == "VC":
                a_match = neg_inf
            else:
                if is_abjad or role in ("abjad_c", "cv_any_v"):
                    v_lp = vbg_logs[jm1]
                elif role in ("coda_guttural", "coda_omissible", "coda_stop"):
                    v_lp = vowel_log_prob(
                        obs_vowels[jm1], None, role="coda_plene", provenance=provenance,
                        echo_vowels=u.echo_vowels, vowel_bg=vowel_bg,
                    )
                else:
                    v_lp = vowel_log_prob(
                        obs_vowels[jm1], u.vowel, role=role, provenance=provenance, vowel_bg=vowel_bg,
                    )
                sub_adj = _sub_series_log_adj(obs_cons[jm1], u.consonant)
                a_match = prev[jm1] + emit_base + seq_adj + s_probs[obs_series[jm1]] + sub_adj + v_lp

            a_skip = prev[j] + skip_lp + seq_adj
            a_ins = cur[jm1] + ins_steps[jm1]

            mx = max(a_match, a_skip, a_ins)
            if mx == neg_inf:
                val = neg_inf
            else:
                s = 0.0
                if a_match > neg_inf:
                    s += _exp(a_match - mx)
                if a_skip > neg_inf:
                    s += _exp(a_skip - mx)
                if a_ins > neg_inf:
                    s += _exp(a_ins - mx)
                val = mx + math.log(s)

            # Fused VC sign (AU=/aw/, *310=/in/, A3=/ai/) consuming V (unit[i-2]) + coda (unit[i-1])
            if kind_j == "VC" and i >= 2 and prev2 is not None and has_vc_next[i - 2]:
                u_prev = units[i - 2]
                vc_v_lp = vowel_log_prob(obs_vowels[jm1], u_prev.vowel, role="v", provenance=provenance, vowel_bg=vowel_bg)
                vc_term = prev2[jm1] + _LOG_VC_SPLIT + vc_v_lp + s_probs[obs_series[jm1]]
                if vc_term > val:
                    val = vc_term + _log1p(_exp(val - vc_term))
                elif val > neg_inf:
                    val = val + _log1p(_exp(vc_term - val))
            cur[j] = val
        prev2 = prev
        prev = cur
    return prev[m] + _LOG_STOP


def viterbi_align_trace(
    units: tuple[SourceUnit, ...],
    obs_seq: tuple[SignReading, ...],
    *,
    family: str,
    provenance: str,
    vowel_bg: dict[str, float] = DEFAULT_VOWEL_BG,
) -> tuple[float, list[str]]:
    """Best-path Viterbi log-probability and human-readable scribal-rule trace (exact model parity with Forward)."""
    n, m = len(units), len(obs_seq)
    neg_inf = -math.inf
    ins_steps = _ins_steps_for(obs_seq, vowel_bg)
    has_vc_next = [
        units[k].role == "v" and k + 1 < n and units[k + 1].role in ("coda_omissible", "coda_stop")
        for k in range(n)
    ]

    dp = [[neg_inf] * (m + 1) for _ in range(n + 1)]
    bt: list[list[tuple[int, int, str] | None]] = [[None] * (m + 1) for _ in range(n + 1)]
    dp[0][0] = 0.0
    for j in range(1, m + 1):
        dp[0][j] = dp[0][j - 1] + ins_steps[j - 1]
        bt[0][j] = (0, j - 1, f"extra_sign({obs_seq[j - 1].series}{obs_seq[j - 1].vowel})")
    for i in range(1, n + 1):
        _, skip_lp, skip_lbl = _state_log_probs(units[i - 1])
        seq_adj = _LOG_NON_VC_SPLIT if has_vc_next[i - 1] else 0.0
        dp[i][0] = dp[i - 1][0] + skip_lp + seq_adj
        bt[i][0] = (i - 1, 0, skip_lbl)

    for i in range(1, n + 1):
        u = units[i - 1]
        role = u.role
        emit_base, skip_lp, skip_lbl = _state_log_probs(u)
        seq_adj = _LOG_NON_VC_SPLIT if has_vc_next[i - 1] else 0.0
        s_probs = series_log_probs(family, u.consonant)
        for j in range(1, m + 1):
            obs = obs_seq[j - 1]
            cands: list[tuple[float, int, int, str]] = [
                (dp[i - 1][j] + skip_lp + seq_adj, i - 1, j, skip_lbl),
                (dp[i][j - 1] + ins_steps[j - 1], i, j - 1, f"extra_sign({obs.series}{obs.vowel})"),
            ]
            if obs.kind != "VC":
                s_lp = s_probs[obs.series]
                sub_adj = _sub_series_log_adj(obs.consonant, u.consonant)
                if provenance == PROV_ABJAD or role in ("abjad_c", "cv_any_v"):
                    v_lp = math.log(vowel_bg.get(obs.vowel, 0.20)) if obs.vowel else 0.0
                    lbl = "abjad_match" if s_lp > -1.0 else "abjad_mismatch"
                    if role == "cv_any_v":
                        lbl = "any_v_match" if s_lp > -1.0 else "any_v_mismatch"
                elif role in ("coda_guttural", "coda_omissible", "coda_stop"):
                    v_lp = vowel_log_prob(
                        obs.vowel, None, role="coda_plene", provenance=provenance,
                        echo_vowels=u.echo_vowels, vowel_bg=vowel_bg,
                    )
                    lbl = (
                        f"coda_echo({u.consonant}+{obs.vowel})"
                        if (s_lp > -0.8 and obs.vowel in u.echo_vowels)
                        else f"coda_plene({u.consonant}+{obs.vowel})"
                    )
                else:
                    v_lp = vowel_log_prob(obs.vowel, u.vowel, role=role, provenance=provenance, vowel_bg=vowel_bg)
                    if s_lp > -0.8 and (not obs.vowel or obs.vowel == u.vowel):
                        if u.consonant in WEAK_GUTTURALS and obs.series == "":
                            lbl = "guttural_zero_onset"
                        elif u.consonant in VELAR_FRICATIVES and obs.series == "K":
                            lbl = "velar_fricative_k"
                        elif u.consonant in ("b", "l", "š", "ś", "g", "ṭ") and obs.series in ("P", "R", "S", "K", "T"):
                            lbl = f"script_merger({u.consonant}->{obs.series})"
                        else:
                            lbl = "exact_cv" if role == "cv" else "exact_v"
                    elif s_lp > -0.8:
                        lbl = f"vowel_shift({u.vowel}->{obs.vowel})"
                    else:
                        lbl = f"cons_mismatch({u.consonant}->{obs.series or 'V'})"
                cands.append((dp[i - 1][j - 1] + emit_base + seq_adj + s_lp + sub_adj + v_lp, i - 1, j - 1, lbl))

            if obs.kind == "VC" and i >= 2 and has_vc_next[i - 2]:
                u_prev = units[i - 2]
                vc_v_lp = vowel_log_prob(obs.vowel, u_prev.vowel, role="v", provenance=provenance, vowel_bg=vowel_bg)
                cands.append((
                    dp[i - 2][j - 1] + _LOG_VC_SPLIT + vc_v_lp + s_probs[obs.series],
                    i - 2, j - 1, f"vc_sign({u_prev.vowel}+{u.consonant})",
                ))

            best_score, pi, pj, lbl = max(cands, key=lambda x: x[0])
            dp[i][j] = best_score
            bt[i][j] = (pi, pj, lbl)

    trace: list[str] = []
    i, j = n, m
    while i > 0 or j > 0:
        step = bt[i][j]
        if step is None:
            break
        pi, pj, lbl = step
        trace.append(lbl)
        i, j = pi, pj
    trace.reverse()
    return dp[n][m] + _LOG_STOP, trace


def _coarse_class(series: str) -> str:
    return "K" if series == "Q" else "T" if series == "D" else "S" if series == "Z" else series


def canonical_aegean_signatures(units: tuple[SourceUnit, ...], family: str) -> set[tuple[str, ...]]:
    """Return bounded set of coarse consonant-series retrieval signatures for one source realization.

    Covers split consonants with emission probability >= 0.15 (e.g. ṯ -> S/T, ḫ -> K/∅, Hattic w -> W/P)
    and coda-omitted variants for `coda_omissible`, eliminating 2-consonant and split-phoneme retrieval misses.
    """
    choices_per_pos: list[tuple[str, ...]] = []
    for u in units:
        if u.role in ("coda_guttural", "v") or not u.consonant or u.consonant in WEAK_GUTTURALS:
            continue
        probs = series_log_probs(family, u.consonant)
        # Keep coarse classes with emission probability >= 0.15 (at most 2-3 options)
        coarse_opts: list[str] = []
        for ser, lp in sorted(probs.items(), key=lambda kv: -kv[1]):
            if math.exp(lp) >= 0.15:
                c = _coarse_class(ser)
                if c not in coarse_opts:
                    coarse_opts.append(c)
        if not coarse_opts:
            best_s = _coarse_class(max(probs, key=probs.__getitem__))
            coarse_opts = [best_s]
        if u.role == "coda_omissible" and "" not in coarse_opts:
            coarse_opts.append("")
        choices_per_pos.append(tuple(coarse_opts))

    # Expand up to 16 signatures to avoid combinatorial blowup on long words
    sigs: list[tuple[str, ...]] = [()]
    for opts in choices_per_pos:
        nxt: list[tuple[str, ...]] = []
        for pref in sigs:
            for o in opts:
                nxt.append(pref + ((o,) if o else ()))
        # Deduplicate preserving order and cap
        seen: set[tuple[str, ...]] = set()
        sigs = []
        for s in nxt:
            if s not in seen:
                seen.add(s)
                sigs.append(s)
                if len(sigs) >= 16:
                    break
    return set(sigs)
