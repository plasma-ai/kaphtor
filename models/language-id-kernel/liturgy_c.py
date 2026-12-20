"""Kernel C: Size-Locked Inflected Phrase-Segmentation Cohesion (IO Za 2 & Libation Formula).

Builds exact size-locked inflected running-text CV vocabularies (cap K=3,000, locked to the
smallest family arm: K=3,000 plene / K=2,836 omission) from strictly disjoint `train` splits
across four symmetric families:
  - semitic   : OSHB Hebrew + ORACC Akkadian + Ugaritic (or `--semitic-mode ba_only` Akk+Ug)
  - anatolian : TLHdig Hittite + Luwian
  - hurrian   : TLHdig Hurrian
  - greek     : Diodorus

Scores every word of a prayer or formula slice continuously via a Forward semi-Markov
segmentation DP (no hard distance cliff), treating opaque Linear A signs (`*301`, `*307`,
`*314`, etc.) as neutral 1-sign boundaries (never deleted or crossed by multi-sign spans)
identically across all families and applying a shared OOV / proper-name fallback.
Calibrates discriminative margins under coherent consonant-series grid swaps (`full12` and
`common8`), reporting:
  - `p_sem_margin`: Semitic margin over its best rival under grid permutation
  - `p_max_margin`: max-over-all-families discriminative margin under grid permutation
  - `p_l1wo_margin`: Leave-One-Word-Out Semitic margin after dropping the top-scoring word

Linear A mode (`--run-linear-a`) is refused unless SIGNATURE.txt exists.

Attribution: di Mino
"""
from __future__ import annotations

import argparse
import collections
import json
import math
import os
import random
import sys
import time
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "render"))
import anchors_d as ad  # noqa: E402
import c_align as a     # noqa: E402
import c_render as r    # noqa: E402
import lid              # noqa: E402

SIGNATURE = HERE / "SIGNATURE.txt"
CONTROLS_V3 = Path(
    os.environ.get(
        "KAPHTOR_CONTROLS_V3",
        str(HERE.parents[1] / "ioza2-adjudication/protocol-d/controls/controls_v3.jsonl"),
    )
)

LN2 = math.log(2.0)
CVKey = tuple[str, str]
Word = tuple[CVKey, ...]
COMMON8_SERIES = ("D", "K", "M", "N", "P", "R", "S", "T")
FAM_NAMES = ("semitic", "anatolian", "hurrian", "greek")

# Canonical Mount Iouktas libation table IO Za 2 under strict Linear B values (*301 opaque)
IO_ZA_2_STRICT: list[str] = [
    "A-TA-I-*301-WA-JA",
    "JA-DI-KI-TU",
    "JA-SA-SA-RA-ME",
    "U-NA-KA-NA-SI",
    "I-PI-NA-MA",
    "SI-RU-TE",
    "TA-NA-RA-TE-U-TI-NU",
]

# Undamaged types attested verbatim on >= 2 vessels in the 33-vessel libation formula family
CORE_RECURRING_4: list[str] = [
    "A-TA-I-*301-WA-JA",
    "JA-SA-SA-RA-ME",
    "U-NA-KA-NA-SI",
    "SI-RU-TE",
]

# All 39 deduplicated undamaged strict-LB readable types (>= 2 readable signs) across the 33-vessel
# libation formula family (trailing commodity logograms stripped from SY Za 2 JA-SU-MA-TU[-OLIV]
# and U-NA-KA-NA-SI[-OLE], deduplicating U-NA-KA-NA-SI; 1-readable-sign PA₃-E excluded).
FORMULA_FAMILY_39: list[str] = [
    "A-TA-I-*301-WA-JA",
    "JA-DI-KI-TU",
    "SI-RU-TE",
    "TA-NA-RA-TE-U-TI-NU",
    "A-TA-I-*301-WA-E",
    "PI-TE-RI",
    "A-KO-A-NE",
    "SA-SA-RA-ME",
    "U-NA-RU-KA-NA-TI",
    "I-NA-JA-PA-QA",
    "O-SU-QA-RE",
    "JA-SA-SA-RA-ME",
    "TU-RU-SA",
    "DU-*314-RE",
    "I-DA-A",
    "U-NA-KA-NA-SI",
    "I-PI-NA-MA",
    "JA-PA-QA",
    "JA-SA-SA-RA",
    "TA-NA-I-*301-U-TI-NU",
    "I-NA-TA-I-ZU-DI-SI-KA",
    "I-DA-MI",
    "JA-TA-I-*301-U-JA",
    "I-PI-NA-MI-NA",
    "I-DA",
    "JA-DI-KI-TE-TE-*307-PU₂-RE",
    "TU-ME-I",
    "WI-TE-JA-MU",
    "U-QE-TI",
    "TA-NU-NI-KI-NA",
    "NI-NU-NI",
    "TA-NA-I-*301-TI",
    "JA-SU-MA-TU",
    "A-JA",
    "JA-I-NWA-ZA",
    "PA₃-NI-WI",
    "JA-SA",
    "SA-RA-ME",
    "JA-SA-SA-RA-MA",
]

FORMULA_FAMILY_EXCL_32: list[str] = [w for w in FORMULA_FAMILY_39 if w not in set(IO_ZA_2_STRICT)]


def _logsumexp(vals: list[float]) -> float:
    m = max(vals)
    if m == -math.inf:
        return -math.inf
    return m + math.log(sum(math.exp(v - m) for v in vals))


def parse_strict_word(w_str: str, sign_table: dict) -> tuple[CVKey | None, ...]:
    """Parse hyphenated transliteration under strict Linear B keys; '*' / unmapped signs -> None."""
    parts = [p.strip().upper() for p in w_str.strip().split("-") if p.strip()]
    out: list[CVKey | None] = []
    for tok in parts:
        if tok.startswith("*"):
            out.append(None)
            continue
        k = sign_table.get(tok)
        if isinstance(k, tuple) and len(k) == 2:
            out.append(k)
        else:
            out.append(None)
    return tuple(out)


def permute_word_opaque(w: tuple[CVKey | None, ...], smap: dict[str, str]) -> tuple[CVKey | None, ...]:
    """Apply a consonant-series permutation holding vowels and opaque wildcard slots fixed."""
    return tuple(None if k is None else (smap.get(k[0], k[0]), k[1]) for k in w)


class InflectedFamilyLM:
    """Size-locked inflected CV vocabulary + affix-stem + consonant-skeleton + smoothed bigram LM."""

    def __init__(self, name: str, word_counts: collections.Counter[Word], k_types: int):
        self.name = name
        filtered = [(w, c) for w, c in word_counts.items() if 2 <= len(w) <= 6]
        filtered.sort(key=lambda kv: (-kv[1], kv[0]))
        kept = filtered[:k_types]
        self.n_types = len(kept)

        weights = {w: math.log1p(c) for w, c in kept}
        tot_w = sum(weights.values()) or 1.0
        self.word_lp: dict[Word, float] = {w: math.log(wt / tot_w) for w, wt in weights.items()}

        skel_w: dict[tuple[Any, ...], float] = collections.defaultdict(float)
        stem_w: dict[Word, float] = collections.defaultdict(float)
        for w, wt in weights.items():
            cons = tuple(c for c, _ in w if c)
            if len(cons) >= 2:
                skel_w[(len(w),) + cons] += wt
            if len(w) >= 3:
                stem_w[w[1:]] += wt * 0.5
                stem_w[w[:-1]] += wt * 0.5
        self.skel_lp: dict[tuple[Any, ...], float] = {sk: math.log(wt / tot_w) for sk, wt in skel_w.items()}
        tot_st = sum(stem_w.values()) or 1.0
        self.stem_lp: dict[Word, float] = {st: math.log(wt / tot_st) for st, wt in stem_w.items()}

        bi_c: collections.Counter[tuple[CVKey | str, CVKey | str]] = collections.Counter()
        uni_c: collections.Counter[CVKey | str] = collections.Counter()
        for w, wt in weights.items():
            seq: list[CVKey | str] = ["^", *w, "$"]
            for i in range(len(seq) - 1):
                bi_c[(seq[i], seq[i + 1])] += wt
                uni_c[seq[i]] += wt
        self.bi_c = dict(bi_c)
        self.uni_c = dict(uni_c)
        self.vocab_sz = max(60, len(uni_c))

    def span_log_prob(self, span: tuple[CVKey, ...]) -> float:
        """Continuous log-probability of readable CV span under exact/stem/skeleton/bigram mixture."""
        terms: list[float] = []
        lp_ex = self.word_lp.get(span)
        if lp_ex is not None:
            terms.append(math.log(0.55) + lp_ex)

        if len(span) >= 2:
            lp_st = self.stem_lp.get(span)
            if lp_st is not None:
                terms.append(math.log(0.15) + lp_st - 0.6)

        cons = tuple(c for c, _ in span if c)
        if len(cons) >= 2:
            lp_sk = self.skel_lp.get((len(span),) + cons)
            if lp_sk is not None:
                terms.append(math.log(0.15) + lp_sk + len(span) * math.log(0.22))

        alpha = 0.05
        lp_bi = 0.0
        seq: list[CVKey | str] = ["^", *span, "$"]
        for i in range(len(seq) - 1):
            c_bi = self.bi_c.get((seq[i], seq[i + 1]), 0.0)
            c_u = self.uni_c.get(seq[i], 0.0)
            lp_bi += math.log((c_bi + alpha) / (c_u + alpha * self.vocab_sz))
        terms.append(math.log(0.15) + lp_bi)
        return _logsumexp(terms)


def score_word_dp(
    lm: InflectedFamilyLM,
    w: tuple[CVKey | None, ...],
    bg_sign_lp: dict[CVKey, float],
    default_bg: float,
    *,
    oov_eps: float = 0.15,
    split_pen: float = 1.5,
    max_seg: int = 6,
) -> float:
    """Continuous Forward semi-Markov log-odds (bits vs shared background P_0) over all partitions."""
    n = len(w)
    if n == 0:
        return 0.0
    log_oov = math.log(oov_eps)
    log_1_oov = math.log(1.0 - oov_eps)

    def span_gain(sub: tuple[CVKey, ...]) -> float:
        lp_fam = lm.span_log_prob(sub)
        lp_bg = sum(bg_sign_lp.get(k, default_bg) for k in sub)
        return _logsumexp([log_1_oov + (lp_fam - lp_bg), log_oov])

    has_opaque = any(k is None for k in w)
    dp = [-math.inf] * (n + 1)
    dp[0] = 0.0
    for i in range(1, n + 1):
        cands: list[float] = []
        if (n >= 3 or has_opaque) and dp[i - 1] != -math.inf:
            cands.append(dp[i - 1] - split_pen)
        for L in range(2, min(max_seg, i) + 1):
            j = i - L
            if dp[j] == -math.inf:
                continue
            sub = w[j:i]
            if any(k is None for k in sub):
                continue
            cands.append(dp[j] + span_gain(sub) - split_pen)  # type: ignore[arg-type]
        dp[i] = _logsumexp(cands) if cands else 0.0
    return (dp[n] + split_pen) / LN2


def viterbi_seg_trace(
    lm: InflectedFamilyLM,
    w: tuple[CVKey | None, ...],
    bg_sign_lp: dict[CVKey, float],
    default_bg: float,
    *,
    oov_eps: float = 0.15,
    split_pen: float = 1.5,
    max_seg: int = 6,
) -> list[str]:
    """Diagnostic best Viterbi segmentation trace for one word under `lm`."""
    n = len(w)
    if n == 0:
        return []
    log_oov = math.log(oov_eps)
    log_1_oov = math.log(1.0 - oov_eps)

    def _fmt(k: CVKey | None) -> str:
        if k is None:
            return "*"
        return (k[0] + k[1]).upper() if k[0] else k[1].upper()

    def span_gain(sub: tuple[CVKey, ...]) -> tuple[float, str]:
        lbl = "-".join(_fmt(k) for k in sub)
        lp_fam = lm.span_log_prob(sub)
        lp_bg = sum(bg_sign_lp.get(k, default_bg) for k in sub)
        if sub in lm.word_lp:
            tag = "exact"
        elif sub in lm.stem_lp:
            tag = "stem"
        elif (len(sub),) + tuple(c for c, _ in sub if c) in lm.skel_lp:
            tag = "skel"
        else:
            tag = "bg/oov"
        val = _logsumexp([log_1_oov + (lp_fam - lp_bg), log_oov])
        return val, f"{lbl}[{tag}:{val/LN2:+.1f}b]"

    has_opaque = any(k is None for k in w)
    dp = [-math.inf] * (n + 1)
    back: list[tuple[int, str] | None] = [None] * (n + 1)
    dp[0] = 0.0
    for i in range(1, n + 1):
        best_v = -math.inf
        best_b = None
        if (n >= 3 or has_opaque) and dp[i - 1] != -math.inf:
            v = dp[i - 1] - split_pen
            if v > best_v:
                best_v = v
                tag_1 = "opaque" if w[i - 1] is None else "aff"
                best_b = (i - 1, f"{_fmt(w[i - 1])}[{tag_1}]")
        for L in range(2, min(max_seg, i) + 1):
            j = i - L
            if dp[j] == -math.inf:
                continue
            sub = w[j:i]
            if any(k is None for k in sub):
                continue
            sg, slbl = span_gain(sub)  # type: ignore[arg-type]
            v = dp[j] + sg - split_pen
            if v > best_v:
                best_v = v
                best_b = (j, slbl)
        dp[i] = best_v
        back[i] = best_b
    segs: list[str] = []
    cur = n
    while cur > 0 and back[cur] is not None:
        prev, slbl = back[cur]
        segs.append(slbl)
        cur = prev
    return list(reversed(segs))


def _control_hebrew_chapters(controls: list[dict[str, Any]]) -> set[str]:
    chaps: set[str] = set()
    for row in controls:
        if row.get("language") == "hebrew":
            cl = str(row.get("cluster") or "")
            if cl:
                chaps.add(cl.replace(" ", "."))
            cid = str(row.get("id") or "")
            if "heb-" in cid:
                chaps.add(cid.split("heb-", 1)[1].split(".")[0])
    return chaps


def _control_cth_ids(controls: list[dict[str, Any]]) -> set[str]:
    cths: set[str] = set()
    for row in controls:
        cid = str(row.get("id") or "")
        if "CTH" in cid:
            cths.add(cid.split("CTH", 1)[1].split("-")[0].split("_")[0])
    return cths


def build_shared_background(lms: dict[str, InflectedFamilyLM]) -> tuple[dict[CVKey, float], float]:
    """Empirical sign background P_0 pooled equally across all loaded size-locked family arms."""
    bg_c: collections.Counter[CVKey] = collections.Counter()
    for lm in lms.values():
        for w in lm.word_lp:
            bg_c.update(w)
    tot_bg = sum(bg_c.values()) + len(bg_c)
    bg_lp = {k: math.log((v + 1) / tot_bg) for k, v in bg_c.items()}
    return bg_lp, math.log(1.0 / tot_bg)


def build_inflected_models(
    *,
    k_types: int = 3000,
    conv: str = "plene",
    semitic_mode: str = "ane_combined",
    exclude_heb_refs: set[str] | None = None,
    exclude_cth_ids: set[str] | None = None,
    exclude_akk_ids: set[str] | None = None,
    extra_arms: dict[str, collections.Counter[Word]] | None = None,
) -> tuple[dict[str, InflectedFamilyLM], dict[CVKey, float], float]:
    """Build exact size-locked K-type inflected CV models from shipped kaphtor train splits."""
    tables, signs = r.load_tables(), lid.sign_keys()
    excl_heb = exclude_heb_refs or set()
    excl_cth = exclude_cth_ids or set()
    excl_akk = exclude_akk_ids or set()

    def _collect(lang: str, excl: set[str]) -> collections.Counter[Word]:
        seg = lid.segment_docs(lang)
        docs, _ = lid.written_docs(seg, lang, conv, tables, signs)
        c: collections.Counter[Word] = collections.Counter()
        for doc_id, ws in lid.select(docs, "train"):
            if any(e and e in str(doc_id) for e in excl):
                continue
            c.update(ws)
        return c

    c_heb = _collect("hebrew", excl_heb)
    c_akk = _collect("akkadian", excl_akk)
    c_uga = _collect("ugaritic", set())
    if semitic_mode == "ba_only":
        c_sem = c_akk + c_uga
    elif semitic_mode == "hebrew_only":
        c_sem = c_heb
    else:
        c_sem = collections.Counter()
        for src in (c_heb, c_akk, c_uga):
            tot = sum(src.values()) or 1
            for w, v in src.items():
                c_sem[w] += v / tot * 10000.0

    c_ana = _collect("hittite", excl_cth) + _collect("luwian", excl_cth)
    c_hur = _collect("hurrian", excl_cth)
    dio_docs, _ = lid.diodorus_docs(signs)
    c_grk: collections.Counter[Word] = collections.Counter(w for _, ws in lid.select(dio_docs, "train") for w in ws)

    raw_counts: dict[str, collections.Counter[Word]] = {
        "semitic": c_sem,
        "anatolian": c_ana,
        "hurrian": c_hur,
        "greek": c_grk,
    }
    if extra_arms:
        raw_counts.update(extra_arms)

    avail = {f: sum(1 for w in c if 2 <= len(w) <= 6) for f, c in raw_counts.items()}
    k_eff = min(k_types, min(avail.values()))
    lms = {f: InflectedFamilyLM(f, c, k_eff) for f, c in raw_counts.items()}
    bg_lp, default_bg = build_shared_background(lms)
    return lms, bg_lp, default_bg


def eval_slice(
    name: str,
    forms: list[str],
    lms: dict[str, InflectedFamilyLM],
    bg_lp: dict[CVKey, float],
    default_bg: float,
    sign_table: dict,
    *,
    focal_family: str = "semitic",
    n_perm: int = 2000,
    perm_mode: str = "full12",
    seed: int = 20261218,
    include_traces: bool = False,
) -> dict[str, Any]:
    """Score a multi-word slice across all loaded families with grid-permutation margin & L1WO nulls."""
    active_fams = tuple(lms.keys())
    parsed = [(w, parse_strict_word(w, sign_table)) for w in forms]
    parsed = [(w, p) for w, p in parsed if sum(1 for k in p if k is not None) >= 2]
    if not parsed:
        return {"slice": name, "n_types": 0, "skipped": True}

    word_rows: list[dict[str, Any]] = []
    word_scores: list[dict[str, float]] = []
    for w_str, p in parsed:
        ws = {f: score_word_dp(lms[f], p, bg_lp, default_bg) for f in active_fams}
        word_scores.append(ws)
        best_r = max((g for g in active_fams if g != focal_family), key=ws.__getitem__)
        row_d: dict[str, Any] = {
            "word": w_str,
            "scores": {f: round(v, 3) for f, v in ws.items()},
            "winner": max(active_fams, key=ws.__getitem__),
            "focal_margin": round(ws[focal_family] - ws[best_r], 3),
            "best_rival": best_r,
        }
        if include_traces:
            row_d["focal_trace"] = viterbi_seg_trace(lms[focal_family], p, bg_lp, default_bg)
            row_d["rival_trace"] = viterbi_seg_trace(lms[best_r], p, bg_lp, default_bg)
        word_rows.append(row_d)

    tot = {f: sum(ws[f] for ws in word_scores) for f in active_fams}
    winner = max(active_fams, key=tot.__getitem__)
    best_r_of = lambda f: max((g for g in active_fams if g != f), key=tot.__getitem__)
    obs_focal_m = tot[focal_family] - tot[best_r_of(focal_family)]
    obs_max_m = tot[winner] - tot[best_r_of(winner)]

    wm = [ws[focal_family] - max(ws[g] for g in active_fams if g != focal_family) for ws in word_scores]
    top_i = max(range(len(wm)), key=wm.__getitem__)
    top_word = parsed[top_i][0]
    pos_sum = sum(m for m in wm if m > 0)
    top_share = (wm[top_i] / pos_sum) if pos_sum > 1e-9 else 0.0
    l1_tot = {f: sum(ws[f] for i2, ws in enumerate(word_scores) if i2 != top_i) for f in active_fams}
    obs_l1_m = l1_tot[focal_family] - max(l1_tot[g] for g in active_fams if g != focal_family)

    pool_series = list(COMMON8_SERIES) if perm_mode == "common8" else list(ad.CONSONANT_SERIES)
    rng = random.Random(seed)
    ge_focal = ge_max = ge_l1 = ge_tot = 0
    perm_ms: list[float] = []
    for _ in range(n_perm):
        shuf = list(pool_series)
        rng.shuffle(shuf)
        smap = dict(zip(pool_series, shuf))
        pt = {f: 0.0 for f in active_fams}
        pl1 = {f: 0.0 for f in active_fams}
        for i2, (_, p) in enumerate(parsed):
            pp = permute_word_opaque(p, smap)
            for f in active_fams:
                sc = score_word_dp(lms[f], pp, bg_lp, default_bg)
                pt[f] += sc
                if i2 != top_i:
                    pl1[f] += sc
        pfm = pt[focal_family] - max(pt[g] for g in active_fams if g != focal_family)
        pw = max(active_fams, key=pt.__getitem__)
        pmm = pt[pw] - max(pt[g] for g in active_fams if g != pw)
        pl1m = pl1[focal_family] - max(pl1[g] for g in active_fams if g != focal_family)
        perm_ms.append(pfm)
        if pfm >= obs_focal_m - 1e-12:
            ge_focal += 1
        if pmm >= obs_max_m - 1e-12:
            ge_max += 1
        if pl1m >= obs_l1_m - 1e-12:
            ge_l1 += 1
        if pt[focal_family] >= tot[focal_family] - 1e-12:
            ge_tot += 1

    mean_pm = (sum(perm_ms) / len(perm_ms)) if perm_ms else 0.0
    sd_pm = math.sqrt(sum((x - mean_pm) ** 2 for x in perm_ms) / len(perm_ms)) if perm_ms else 1.0
    sd_pm = sd_pm if sd_pm > 1e-12 else 1e-9

    return {
        "slice": name,
        "n_types": len(parsed),
        "k_types_per_arm": lms[focal_family].n_types,
        "perm_mode": perm_mode,
        "n_perm": n_perm,
        "winner": winner,
        "tot_bits": {f: round(v, 3) for f, v in tot.items()},
        "sem_margin_bits": round(obs_focal_m, 3),
        "z_sem_margin": round((obs_focal_m - mean_pm) / sd_pm, 3),
        "p_sem_tot": round((1 + ge_tot) / (n_perm + 1), 5),
        "p_sem_margin": round((1 + ge_focal) / (n_perm + 1), 5),
        "p_max_margin": round((1 + ge_max) / (n_perm + 1), 5),
        "l1wo_dropped_word": top_word,
        "l1wo_sem_margin_bits": round(obs_l1_m, 3),
        "p_l1wo_margin": round((1 + ge_l1) / (n_perm + 1), 5),
        "n_pos_words": sum(m > 0 for m in wm),
        "top_word_share": round(top_share, 3),
        "words": word_rows,
    }


def _build_shipped_dev_controls(conv: str = "plene", seed: int = 20261218) -> list[dict[str, Any]]:
    """Build 101 strictly disjoint held-out 7-word calibration excerpts from shipped kaphtor corpora.

    All in-family controls come exclusively from `lid.select(docs, "dev")` (strictly disjoint from
    `train`), while Sumerian serves as an out-of-family isolate negative control.
    """
    tables, signs = r.load_tables(), lid.sign_keys()
    specs = [
        ("akkadian", "H1_akkadian_dev", 15, True),
        ("hebrew",   "H1_hebrew_dev",   15, True),
        ("hittite",  "NEG_hittite_dev", 15, True),
        ("luwian",   "NEG_luwian_dev",  15, True),
        ("hurrian",  "NEG_hurrian_dev", 15, True),
        ("greek",    "NEG_greek_dev",   15, True),
        ("sumerian", "NEG_sumerian_iso", 15, False),
    ]
    out: list[dict[str, Any]] = []
    for offset, (lang, cls_name, n_docs, use_dev) in enumerate(specs):
        rng = random.Random(seed + offset * 97)
        if lang == "greek":
            docs, _ = lid.diodorus_docs(signs)
        else:
            seg = lid.segment_docs(lang)
            docs, _ = lid.written_docs(seg, lang, conv, tables, signs)
        pool = list(lid.select(docs, "dev")) if use_dev else list(docs)
        rng.shuffle(pool)
        count = 0
        for doc_id, ws in pool:
            rendered = [
                "-".join(f"{c}{v}".upper() if c else v.upper() for c, v in w)
                for w in ws
                if 2 <= len(w) <= 6
            ]
            if len(rendered) >= 7:
                start = rng.randint(0, len(rendered) - 7)
                out.append({
                    "id": f"DEV-{lang[:3].upper()}-{doc_id}",
                    "class": cls_name,
                    "language": lang,
                    "la_canonical": rendered[start : start + 7],
                })
                count += 1
                if count >= n_docs:
                    break
    return out


def run_calibration(
    *,
    k_types: int = 3000,
    conv: str = "plene",
    semitic_mode: str = "ane_combined",
    perm_mode: str = "full12",
    n_perm: int = 200,
    seed: int = 20261218,
) -> dict[str, Any]:
    """Run held-out calibration over 101 shipped dev/isolate excerpts (+ optional Protocol D controls)."""
    t0 = time.time()
    controls: list[dict[str, Any]] = []
    if CONTROLS_V3.is_file():
        controls = [json.loads(line) for line in CONTROLS_V3.read_text(encoding="utf-8").splitlines() if line.strip()]
    shipped_dev = _build_shipped_dev_controls(conv=conv, seed=seed)

    lms, bg_lp, default_bg = build_inflected_models(
        k_types=k_types,
        conv=conv,
        semitic_mode=semitic_mode,
        exclude_heb_refs=_control_hebrew_chapters(controls),
        exclude_cth_ids=_control_cth_ids(controls),
    )
    sign_table = a.load_signs()

    all_rows = controls + shipped_dev
    by_class: dict[str, list[dict[str, Any]]] = collections.defaultdict(list)
    for idx, row in enumerate(all_rows):
        res = eval_slice(
            row["id"],
            row["la_canonical"],
            lms,
            bg_lp,
            default_bg,
            sign_table,
            n_perm=n_perm,
            perm_mode=perm_mode,
            seed=seed + idx * 31,
        )
        if not res.get("skipped"):
            by_class[row["class"]].append(res)

    summary = {}
    for cls, items in sorted(by_class.items()):
        n = len(items)
        summary[cls] = {
            "n": n,
            "sem_wins": sum(x["winner"] == "semitic" for x in items),
            "mean_sem_margin_bits": round(sum(x["sem_margin_bits"] for x in items) / n, 3),
            "pass_p_sem_margin_05": sum(x["winner"] == "semitic" and x["p_sem_margin"] < 0.05 for x in items),
            "pass_p_max_margin_05": sum(x["winner"] == "semitic" and x["p_max_margin"] < 0.05 for x in items),
            "pass_p_l1wo_05": sum(x["winner"] == "semitic" and x["p_l1wo_margin"] < 0.05 for x in items),
        }
    return {
        "k_types_per_arm": lms["semitic"].n_types,
        "conv": conv,
        "semitic_mode": semitic_mode,
        "perm_mode": perm_mode,
        "n_perm": n_perm,
        "seconds": round(time.time() - t0, 1),
        "summary": summary,
    }


def run_linear_a(
    *,
    k_types: int = 3000,
    conv: str = "plene",
    semitic_mode: str = "ane_combined",
    perm_mode: str = "full12",
    n_perm: int = 2000,
    seed: int = 20261218,
) -> dict[str, Any]:
    """Score IO Za 2, recurring core, and the 33-vessel formula family under strict LB values."""
    t0 = time.time()
    sign_table = a.load_signs()
    lms, bg_lp, default_bg = build_inflected_models(k_types=k_types, conv=conv, semitic_mode=semitic_mode)
    slices = {
        "IO_ZA_2_7": IO_ZA_2_STRICT,
        "CORE_RECURRING_4": CORE_RECURRING_4,
        "FORMULA_FAMILY_ALL_39": FORMULA_FAMILY_39,
        "FORMULA_FAMILY_EXCL_32": FORMULA_FAMILY_EXCL_32,
    }
    out = {}
    for sname, sforms in slices.items():
        out[sname] = eval_slice(
            sname,
            sforms,
            lms,
            bg_lp,
            default_bg,
            sign_table,
            n_perm=n_perm,
            perm_mode=perm_mode,
            seed=seed,
            include_traces=(sname in ("IO_ZA_2_7", "CORE_RECURRING_4")),
        )
    return {
        "k_types_per_arm": lms["semitic"].n_types,
        "conv": conv,
        "semitic_mode": semitic_mode,
        "perm_mode": perm_mode,
        "n_perm": n_perm,
        "seconds": round(time.time() - t0, 1),
        "slices": out,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--calibrate", action="store_true")
    ap.add_argument("--run-linear-a", action="store_true")
    ap.add_argument("--k-types", type=int, default=3000)
    ap.add_argument("--n-perm", type=int, default=2000)
    ap.add_argument("--conv", choices=("plene", "omission"), default="plene")
    ap.add_argument("--semitic-mode", choices=("ane_combined", "ba_only", "hebrew_only"), default="ane_combined")
    ap.add_argument("--perm-mode", choices=("full12", "common8"), default="full12")
    ap.add_argument("--save", type=Path, default=None, help="Optional JSON ledger output path")
    args = ap.parse_args()

    payload: dict[str, Any] = {}
    if args.calibrate:
        cal = run_calibration(
            k_types=args.k_types,
            conv=args.conv,
            semitic_mode=args.semitic_mode,
            perm_mode=args.perm_mode,
            n_perm=min(args.n_perm, 400),
        )
        payload["calibration"] = cal
        print(
            f"=== Test C Calibration (K={cal['k_types_per_arm']}, {args.semitic_mode}, {args.conv}, "
            f"{args.perm_mode}, B={cal['n_perm']}) in {cal['seconds']}s ==="
        )
        for cls, s in cal["summary"].items():
            print(
                f"  {cls:22s} | n={s['n']:2d} | SemWin={s['sem_wins']:2d}/{s['n']:<2d} "
                f"| MeanM={s['mean_sem_margin_bits']:+6.2f}b | pSemM<.05={s['pass_p_sem_margin_05']:2d}/{s['n']:<2d} "
                f"| pMaxM<.05={s['pass_p_max_margin_05']:2d}/{s['n']:<2d} | L1WO<.05={s['pass_p_l1wo_05']:2d}/{s['n']:<2d}"
            )

    if args.run_linear_a:
        if not SIGNATURE.is_file():
            print("REFUSED: SIGNATURE.txt not found beside pre-registration.", file=sys.stderr)
            return 2
        la = run_linear_a(
            k_types=args.k_types,
            conv=args.conv,
            semitic_mode=args.semitic_mode,
            perm_mode=args.perm_mode,
            n_perm=args.n_perm,
        )
        payload["linear_a"] = la
        print(
            f"\n=== Test C Linear A (K={la['k_types_per_arm']}, {args.semitic_mode}, {args.conv}, "
            f"{args.perm_mode}, B={args.n_perm}) in {la['seconds']}s ==="
        )
        for sname, r_s in la["slices"].items():
            print(
                f"  {sname:24s} (n={r_s['n_types']:2d}) | winner={r_s['winner']:9s} "
                f"| SemM={r_s['sem_margin_bits']:+6.2f}b (Z={r_s['z_sem_margin']:+5.2f}) "
                f"| PosW={r_s['n_pos_words']:2d}/{r_s['n_types']:<2d} "
                f"| pSemM={r_s['p_sem_margin']:.5f} pMaxM={r_s['p_max_margin']:.5f} "
                f"pL1WO={r_s['p_l1wo_margin']:.5f} (drop {r_s['l1wo_dropped_word']})"
            )

    if args.save and payload:
        args.save.parent.mkdir(parents=True, exist_ok=True)
        args.save.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"Wrote {args.save}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
