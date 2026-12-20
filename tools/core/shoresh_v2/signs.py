"""Shoresh v2 lossless Aegean sign parsing, reading priors, and fail-closed library gold guard.

Preserves distinctions discarded by Shoresh v1's bare-consonant skeleton and A24's regex parser:
  - Distinct doublets/variants: A2 (/ḥa/ vs /a/), RA2 (/la/ vs /ra/), PA3 (/ba/ vs /pa/),
    ZU (interdental Z-series), JU (/lu/ vs /yu/), A3 (/ai/)
  - VC/diphthong signs in true phonological order: AU (/aw/), *310 (/in/)
  - Cretan Hieroglyphic (CH) script profile including bare-consonant 005=Ṯ and tentative `*`
  - SIGN_ALIASES (*364 -> *324) applied consistently in BOTH parsing and null permutations
  - Explicit reading prior mass (primary carries bulk mass; alternates share finite tail)
  - Fail-closed library-level gold-set guard covering BOTH default and conventional profiles
    across all expanded readings (including A <-> A2/*306/*314/*21F zero-onset equivalence)

Pure Python standard library only (passes isolated -I -S import checks).

Attribution: di Mino
"""
from __future__ import annotations

import json
import math
import re
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

try:
    from ..skeleton import _SUBSCRIPT_MAP, SIGN_ALIASES, SIGN_DECOMPOSITION, SIGN_STATUS
except ImportError:
    import sys

    sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
    from tools.core.skeleton import _SUBSCRIPT_MAP, SIGN_ALIASES, SIGN_DECOMPOSITION, SIGN_STATUS

VOWELS = frozenset("aeiou")
CONSONANT_SERIES = ("D", "J", "K", "M", "N", "P", "Q", "R", "S", "T", "W", "Z")
_A_NUMBER = re.compile(r"^A\d{3,}$")
_LINEAR_B_GRID = re.compile(r"^[DJKMNPQRSTWZ]?[AEIOU]$|^RA2$|^AU$|^A2$")

# Conventional Linear B values for signs where the decipherment model goes beyond Linear B.
CONVENTIONAL_OVERRIDES: dict[str, tuple[tuple[str | None, str, str], ...]] = {
    "PA3": (("p", "a", "CV"),),
    "JU": (("y", "u", "CV"),),
    "ZU": (("z", "u", "CV"),),
    "AU": (("w", "a", "VC"),),    # true phonological order is a + w
    "A2": ((None, "a", "V"),),    # conventional LB a2 = /ha/ -> zero onset + a
    "A3": (("y", "a", "VC"),),    # conventional LB a3 = /ai/ diphthong (a + y)
    "RA2": (("r", "a", "CV"),),   # conventional LB ra2 = /rya/ -> R-series + a
}

# Explicit special-sign decompositions (default profile).
# Stored as (consonant_or_None, vowel, kind, series_override).
# Zero-series guttural signs (A2, *306, *314, *21F) carry kind="V" so template-matched
# Null T preserves zero-onset vs. consonantal-onset slot structure, while retaining their
# specific guttural consonant for sub-series emission scoring.
# ZU carries one unified interdental reading ("ṯ", "u", "CV", "Z") because scribal.py
# models ṯ/ḏ/ẓ/z -> Z natively, preventing ZU from burning 4/8 polyphonic beam slots.
SPECIAL_SIGNS: dict[str, tuple[tuple[str | None, str, str, str], ...]] = {
    "AU": (("w", "a", "VC", "W"),),                      # /aw/ (resolved)
    "A3": (("y", "a", "VC", "J"),),                      # /ai/ diphthong
    "*310": (("n", "i", "VC", "N"),),                    # /in/ (proposed)
    "A2": (("ḥ", "a", "V", ""), (None, "a", "V", "")),   # /ḥa/ or /ha/
    "RA2": (("l", "a", "CV", "R"), ("r", "a", "CV", "R")),
    "PA3": (("b", "a", "CV", "P"), ("p", "a", "CV", "P")),
    "JU": (("l", "u", "CV", "R"), ("y", "u", "CV", "J")),
    "ZU": (("ṯ", "u", "CV", "Z"),),                      # interdental Z-series (ṯ/ḏ/ẓ/z)
    "QA": (("q", "a", "CV", "Q"), ("z", "a", "CV", "Z")),
    "QE": (("q", "e", "CV", "Q"),),
    "*306": (("ʿ", "a", "V", ""),),
    "*314": (("ḥ", "a", "V", ""),),
    "*21F": (("h", "a", "V", ""),),
    "*118": (("ṭ", "a", "CV", "T"),),
    "*86": (("n", "a", "CV", "N"),),
    "*324": (("ṯ", "a", "CV", "Z"), ("s", "o", "CV", "S")),
    "*34": (("q", "i", "CV", "Q"),),
    "*325": (("b", "u", "CV", "P"),),
    "*47": (("m", "o", "CV", "M"),),
    "*28B": (("y", "i", "CV", "J"),),
    "*305": (("ḏ", "a", "CV", "D"),),
    "*301": (("n", "a", "CV", "N"),),
}

# Cretan Hieroglyphic (CH) script-specific signs (used when script == "CH")
CH_SPECIAL_SIGNS: dict[str, tuple[tuple[str | None, str, str, str], ...]] = {
    "Ṯ": (("ṯ", "", "C", "Z"),),          # CH 005 bare interdental consonant (e.g. DU-Ṯ)
    "ṢU": (("ṣ", "u", "CV", "S"),),       # CH 052 ṣu
    "ṢA": (("ṣ", "a", "CV", "S"),),
    "ṢI": (("ṣ", "i", "CV", "S"),),
}

CONS_TO_SERIES: dict[str, str] = {
    "p": "P", "b": "P", "f": "P",
    "t": "T", "ṭ": "T",
    "d": "D", "ḏ": "D",
    "k": "K", "g": "K", "ḫ": "K", "ġ": "K",
    "q": "Q",
    "s": "S", "š": "S", "ś": "S", "ṣ": "S",
    "z": "Z", "ṯ": "Z", "ẓ": "Z",
    "r": "R", "l": "R",
    "m": "M",
    "n": "N",
    "w": "W",
    "y": "J", "j": "J",
    "ʾ": "", "ʿ": "", "h": "", "ḥ": "",
}

PRIMARY_READING_PRIOR = 0.80
MAX_WORD_READINGS = 8


class UnmappedSignError(ValueError):
    """Raised when a sign cannot be decomposed under the active script/conventional profile."""


class GoldSetViolationError(PermissionError):
    """Raised when a gold-set word is passed to ShoreshV2 without explicit gold_run=True."""


@dataclass(frozen=True)
class SignReading:
    """One phonetic realization of a single sign."""
    consonant: str | None   # canonical phoneme or None for pure V
    vowel: str              # a, e, i, o, u (or "" for bare CH consonant sign like 005=Ṯ)
    kind: str               # "CV", "V", "VC", "C"
    series: str             # "", "P", "T", "D", "K", "Q", "S", "Z", "R", "M", "N", "W", "J"
    prior: float            # probability mass in (0, 1]
    is_primary: bool = True

    @property
    def log_prior(self) -> float:
        return math.log(self.prior)


@dataclass(frozen=True)
class SignAtom:
    """Lossless parsed representation of one Aegean sign in a word."""
    raw: str
    canonical: str
    readings: tuple[SignReading, ...]
    script: str = "LA"

    @property
    def primary(self) -> SignReading:
        return self.readings[0]

    @property
    def is_vowel_only(self) -> bool:
        return self.primary.kind == "V"

    @property
    def is_polyphonic(self) -> bool:
        return len(self.readings) > 1

    @property
    def series(self) -> str:
        return self.primary.series

    @property
    def vowel(self) -> str:
        return self.primary.vowel

    @property
    def kind(self) -> str:
        return self.primary.kind


def canonicalize_sign(sign: str) -> str:
    """Normalize case, Unicode subscripts, CH tentative `*`, and SIGN_ALIASES (*364 -> *324)."""
    s = sign.strip().upper().translate(_SUBSCRIPT_MAP)
    if len(s) > 1 and s.endswith("*"):
        s = s.rstrip("*")
    return SIGN_ALIASES.get(s, s)


def canonicalize_word(word: str) -> str:
    """Canonical hyphen-joined sign group."""
    return "-".join(canonicalize_sign(s) for s in word.strip().split("-") if s.strip())


def sign_group_key(word: str) -> tuple[str, ...]:
    """Tuple of canonicalized sign names."""
    return tuple(canonicalize_sign(s) for s in word.strip().split("-") if s.strip())


def _beyond_linear_b(canon: str) -> bool:
    base = canon if canon in SIGN_DECOMPOSITION else re.sub(r"\d+$", "", canon)
    if base in ("A2", "A3", "RA2", "AU"):
        return False
    status = SIGN_STATUS.get(base)
    if status is not None:
        return status != "resolved"
    return not _LINEAR_B_GRID.fullmatch(base)


def _assign_priors(raw_readings: list[tuple[str | None, str, str, str]]) -> tuple[SignReading, ...]:
    """Conserve probability mass: primary takes PRIMARY_READING_PRIOR, alternates split the remainder."""
    if not raw_readings:
        raise ValueError("empty reading list")
    if len(raw_readings) == 1:
        c, v, k, ser = raw_readings[0]
        return (SignReading(c, v, k, ser, 1.0, True),)
    alt_p = (1.0 - PRIMARY_READING_PRIOR) / (len(raw_readings) - 1)
    out = [SignReading(*raw_readings[0], PRIMARY_READING_PRIOR, True)]
    for item in raw_readings[1:]:
        out.append(SignReading(*item, alt_p, False))
    return tuple(out)


def parse_sign(sign: str, *, conventional: bool = False, script: str = "LA") -> SignAtom:
    """Parse one Aegean sign token losslessly into a SignAtom."""
    raw = sign.strip()
    canon = canonicalize_sign(raw)
    if not canon or _A_NUMBER.fullmatch(canon):
        raise UnmappedSignError(raw)

    # 0. CH-specific bare/special signs when script == "CH"
    if script == "CH" and not conventional and canon in CH_SPECIAL_SIGNS:
        return SignAtom(raw, canon, _assign_priors(list(CH_SPECIAL_SIGNS[canon])), script)

    # 1. Conventional Linear B profile
    if conventional:
        if canon in CONVENTIONAL_OVERRIDES:
            rows = [
                (c, v, k, CONS_TO_SERIES.get(c, "") if c else "")
                for c, v, k in CONVENTIONAL_OVERRIDES[canon]
            ]
            return SignAtom(raw, canon, _assign_priors(rows), script)
        if _beyond_linear_b(canon):
            raise UnmappedSignError(f"{raw} (beyond Linear B)")

    # 2. Special signs (VC signs, doublets, proposed/speculative values)
    if not conventional and canon in SPECIAL_SIGNS:
        return SignAtom(raw, canon, _assign_priors(list(SPECIAL_SIGNS[canon])), script)

    # 3. Direct lookup in SIGN_DECOMPOSITION (exact first, then strip subscript digit)
    decomp = SIGN_DECOMPOSITION.get(canon)
    if decomp is None:
        base = re.sub(r"\d+$", "", canon)
        if base and base != canon and not _A_NUMBER.fullmatch(canon):
            if conventional and _beyond_linear_b(base):
                raise UnmappedSignError(f"{raw} (beyond Linear B)")
            decomp = SIGN_DECOMPOSITION.get(base)
    if decomp is None:
        m = re.fullmatch(r"([DJKMNPQRSTWZ]|Ṣ|Ṯ)?([AEIOU])\d*", canon)
        if m:
            c_raw, v_raw = m.group(1), m.group(2).lower()
            if conventional and c_raw in ("Ṣ", "Ṯ"):
                raise UnmappedSignError(f"{raw} (beyond Linear B)")
            c_map = {
                "D": "d", "J": "y", "K": "k", "M": "m", "N": "n", "P": "p",
                "Q": "q", "R": "r", "S": "s", "T": "t", "W": "w", "Z": "z",
                "Ṣ": "ṣ", "Ṯ": "ṯ",
            }
            c = c_map.get(c_raw) if c_raw else None
            kind = "V" if c is None else "CV"
            ser = CONS_TO_SERIES.get(c, "") if c else ""
            return SignAtom(raw, canon, (SignReading(c, v_raw, kind, ser, 1.0, True),), script)
        raise UnmappedSignError(raw)

    c, v = decomp[0] or None, decomp[1].lower()
    ser = CONS_TO_SERIES.get(c, "") if c else ""
    kind = "V" if not ser else "CV"
    return SignAtom(raw, canon, (SignReading(c, v, kind, ser, 1.0, True),), script)


def parse_word(word: str, *, conventional: bool = False, script: str = "LA") -> tuple[SignAtom, ...]:
    """Parse a hyphenated Aegean word into a lossless tuple of SignAtoms."""
    parts = [p for p in word.strip().split("-") if p.strip()]
    if not parts:
        raise UnmappedSignError(f"empty word: {word!r}")
    return tuple(parse_sign(p, conventional=conventional, script=script) for p in parts)


def expand_word_readings(
    atoms: tuple[SignAtom, ...],
    max_readings: int = MAX_WORD_READINGS,
) -> list[tuple[tuple[SignReading, ...], float]]:
    """Expand SignAtoms into (reading_sequence, normalized_prior) pairs, primary first, capped at max_readings."""
    beam: list[tuple[tuple[SignReading, ...], float]] = [((), 1.0)]
    for atom in atoms:
        nxt: list[tuple[tuple[SignReading, ...], float]] = []
        for seq, prob in beam:
            for r in atom.readings:
                nxt.append((seq + (r,), prob * r.prior))
        nxt.sort(key=lambda x: (-x[1], tuple(r.series + r.vowel + (r.consonant or "") for r in x[0])))
        beam = nxt[:max_readings]
    total = sum(p for _, p in beam) or 1.0
    return [(seq, p / total) for seq, p in beam]


def permute_atoms_grid(
    atoms: tuple[SignAtom, ...],
    series_perm: dict[str, str],
) -> tuple[SignAtom, ...]:
    """Coherent global consonant-series grid permutation (Null G)."""
    out: list[SignAtom] = []
    ser_to_cons = {
        "D": "d", "J": "y", "K": "k", "M": "m", "N": "n", "P": "p",
        "Q": "q", "R": "r", "S": "s", "T": "t", "W": "w", "Z": "z", "": None,
    }
    for atom in atoms:
        new_readings: list[SignReading] = []
        for r in atom.readings:
            if not r.series:
                new_readings.append(r)
            else:
                new_ser = series_perm.get(r.series, r.series)
                new_c = ser_to_cons.get(new_ser, r.consonant)
                new_readings.append(
                    SignReading(new_c, r.vowel, r.kind, new_ser, r.prior, r.is_primary)
                )
        out.append(SignAtom(atom.raw, atom.canonical, tuple(new_readings), atom.script))
    return tuple(out)


def _reading_guard_keys(atoms: tuple[SignAtom, ...]) -> set[tuple[tuple[str, str, str], ...]]:
    """Canonical guard keys across all expanded readings of a word.

    Normalizes series == "" signs (A, A2, *306, *314, *21F) to kind="V" so guttural-A variants
    cannot bypass the gold guard for plain A words (and vice versa).
    """
    keys: set[tuple[tuple[str, str, str], ...]] = set()
    for seq, _ in expand_word_readings(atoms):
        keys.add(tuple((r.series, r.vowel, "V" if r.series == "" else r.kind) for r in seq))
    return keys


def build_gold_guard(gold_path: Path, *, conventional: bool = False) -> tuple[Callable[[str], bool], Callable[[tuple[SignAtom, ...]], bool]]:
    """Fail-closed library-level gold-set guard.

    Returns (is_gold_word, is_gold_atoms).
    Matches by sign name OR any expanded reading under EITHER default or conventional Linear B
    values (honoring v1 A14/A20 so neither --conventional-values nor A <-> A2/*306/*314 can bypass).
    """
    if not gold_path.exists():
        raise FileNotFoundError(f"gold set not found: {gold_path}")
    data = json.loads(gold_path.read_text(encoding="utf-8"))
    sections = ("positives", "negatives", "controls", "lb_negatives", "lb_loans", "lb_shuffles", "excluded")
    if not all(isinstance(data.get(s), list) and data[s] for s in sections):
        raise ValueError(f"malformed gold file: {gold_path}")

    gold_names: set[tuple[str, ...]] = set()
    gold_keys: set[tuple[tuple[str, str, str], ...]] = set()
    for sec in sections:
        for row in data[sec]:
            for fld in ("word", "lexicon_word"):
                w = row.get(fld)
                if not isinstance(w, str) or not w.strip():
                    continue
                gold_names.add(sign_group_key(w))
                for conv in (False, True):
                    try:
                        atoms = parse_word(w, conventional=conv)
                        gold_keys.update(_reading_guard_keys(atoms))
                    except UnmappedSignError:
                        pass

    def is_gold_word(word: str) -> bool:
        if sign_group_key(word) in gold_names:
            return True
        for conv in (False, True):
            try:
                atoms = parse_word(word, conventional=conv)
                if _reading_guard_keys(atoms) & gold_keys:
                    return True
            except UnmappedSignError:
                pass
        return False

    def is_gold_atoms(atoms: tuple[SignAtom, ...]) -> bool:
        name_key = tuple(a.canonical for a in atoms)
        if name_key in gold_names:
            return True
        if _reading_guard_keys(atoms) & gold_keys:
            return True
        return bool(name_key and is_gold_word("-".join(name_key)))

    return is_gold_word, is_gold_atoms
