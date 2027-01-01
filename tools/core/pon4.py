"""Reading rules for the texts of Palace of Nestor IV: editorial marks, tokens, sigla. Stdlib only.

Shared by tools/linear_a/build_pon4_index.py, which writes the index, and tools/linear_a/pon4_query.py.
"""
from __future__ import annotations

import re
import unicodedata

UNDERDOT = "\u0323"
MARKS = set("[]⟦⟧<>{}˻˼˹˺?,")
SUBSCRIPTS = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")
TIERS = {"intact": 0, "supralinear": 1, "damaged": 2, "broken": 3, "restored": 3, "erased": 4, "apparatus": 4}

MEASURES = {"t", "v", "z", "s", "m", "n", "p", "q", "qs", "l"}
EDITORIAL = {"vacat", "vac.", "vacant", "vest.", "vestigia", "vestigium", "deest", "desunt", "angustum", "supra", "infra",
             "mutila", "mut.", "sigillum", "latus", "superius", "inferius", "dextrum", "sinistrum", "recto", "verso",
             "originalis", "fragmentum", "separatum", "margo", "×", "•", "—", "prior", "pars", "reliqua", "sine", "regulis"}
COMMODITIES = ("gra", "hord", "far", "aes", "aur", "ole", "oliv", "olig", "ovis", "cap", "sus", "bos", "vir", "mul", "cerv", "equ",
               "rota", "lana", "arm", "tela", "vin", "arom", "cyp", "pte", "alv", "big", "cur", "caps", "tun", "gal", "croc",
               "has", "pug", "jac", "sag", "biga")
COMMODITY = re.compile(rf"^({'|'.join(sorted(COMMODITIES, key=len, reverse=True))})(?:[fmxab]|vas)?(\+\S+)?$")
STAR_SIGN = re.compile(r"^(\*\d+)(?:vas|[a-z])?(\+\S+)?$")
SYLLABLE = r"(?:\*\d+|[a-z]{1,3}\d?|•)"
WORD = re.compile(rf"^-?{SYLLABLE}(?:-{SYLLABLE})*-?$")


def is_font_dot(ch: str) -> bool:
    """The Semiramis font's damage dot under a commodity sign, coded as a Linear B vessel character."""
    return 0x100E0 <= ord(ch) <= 0x100EF


def states(raw: str) -> list[tuple[str, str]]:
    """Each character of a line (NFD) with 'r' in [ ], 'e' in ⟦ ⟧, 'a' in < >, else ''.

    A bracket with no partner on the line marks a broken edge: only signs joined to it, up to the next space, are lost.
    """
    text = unicodedata.normalize("NFD", raw)
    out = [""] * len(text)
    open_at: int | None = None
    erased = added = False

    def lost(start: int, end: int) -> None:
        for j in range(start, end):
            out[j] = out[j] or "r"

    def edge(start: int) -> None:
        lost(start, next((j for j in range(start, len(text)) if text[j].isspace()), len(text)))

    for i, ch in enumerate(text):
        if ch == "[":
            if open_at is not None:
                edge(open_at)
            open_at = i
        elif ch == "]":
            lost(next((j + 1 for j in range(i - 1, -1, -1) if text[j].isspace()), 0) if open_at is None else open_at, i)
            open_at = None
        elif ch == "⟦":
            erased = True
        elif ch == "⟧":
            erased = False
        elif ch == "<":
            added = True
        elif ch == ">":
            added = False
        elif erased:
            out[i] = "e"
        elif added:
            out[i] = "a"
    if open_at is not None:
        edge(open_at)
    return list(zip(text, out))


def clean(raw: str) -> str:
    """The signs alone: no brackets, damage dots, dividers or spacing marks."""
    text = unicodedata.normalize("NFD", raw.translate(SUBSCRIPTS))
    kept = "".join(c for c in text if c not in MARKS and c != UNDERDOT and not is_font_dot(c)
                   and c != "\u00ad" and not 0xE000 <= ord(c) <= 0xF8FF)  # soft hyphen, pieces of tall braces
    return " ".join(unicodedata.normalize("NFC", kept).split())


def token_type(word: str) -> tuple[str, str | None]:
    """(kind, commodity base): 'ovisf' -> ('ideogram', 'OVIS')."""
    low = word.lower()
    if re.fullmatch(r"[\d/]+|I+", word):  # I, II, III: tally strokes
        return "numeral", None
    if low in EDITORIAL:
        return "editorial", None
    if "-" not in word:
        star = STAR_SIGN.match(word)
        if star:
            return "ideogram", star[1] + (star[2] or "").upper()
        good = COMMODITY.match(word)
        if good:
            return "ideogram", good[1].upper()
        if word in MEASURES:
            return "measure", None
        if re.fullmatch(r"[A-Z]+\d?(?:\+[A-Z\d]+)?", word):
            return "ideogram", word
    if WORD.match(word):
        return "syllabic", None
    return "other", None


def tokens(raw: str) -> list[dict]:
    """The words, commodity signs, measures and numbers of a line, each with its state of preservation."""
    out: list[dict] = []
    chunk: list[tuple[str, str]] = []

    def flush() -> None:
        text = "".join(c for c, _ in chunk)
        word = clean(text)
        if word:
            letters = {s for c, s in chunk if c.isalnum() or c in "*•"}
            if letters == {"e"}:
                status = "erased"
            elif "r" in letters or "a" in letters:
                status = "restored"
            elif "[" in text or "]" in text:
                status = "broken"
            elif UNDERDOT in text or "•" in text or any(is_font_dot(c) or c in "˻˼˹˺" for c in text):
                status = "damaged"
            else:
                status = "intact"
            kind, base = token_type(word)
            out.append({"raw": unicodedata.normalize("NFC", text), "clean": word, "type": kind, "base": base,
                        "status": status, "tier": TIERS[status]})
        chunk.clear()

    for ch, state in states(raw):
        if ch.isspace() or ch == ",":
            flush()
        else:
            chunk.append((ch, state))
    flush()
    return out


def siglum_key(label: str) -> str:
    """'PY Cn(4) 45', 'cn45' and 'Cn 45' read alike: 'cn 45'. A bare number stays a number."""
    text = re.sub(r"\(\w+\)", " ", label.strip())
    text = re.sub(r"^PY\s+", "", text, flags=re.IGNORECASE)
    m = re.match(r"^([A-Za-z]{2})?\s*(\d+)", text)
    if not m:
        return text.lower()
    return f"{m[1].lower()} {int(m[2])}" if m[1] else str(int(m[2]))
