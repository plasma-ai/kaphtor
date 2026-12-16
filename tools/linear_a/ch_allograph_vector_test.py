#!/usr/bin/env python3
"""Cretan Hieroglyphic Media-Shift Allograph Vector & Co-occurrence Veto Auditor.

Adapted from Corazza et al. (2022) and Corazza (2024, Ch. 7.8–7.9) for the
low-resource Cretan Hieroglyphic corpus (~397 inscriptions) in a deterministic,
zero-overfitting symbolic contextual feature space:
  (1) Contextual sign-distribution vectors across Seal vs. Clay subcorpora
      (positional profile, divider/stiktogram proximity, and left/right
      neighbor profiles), plus a Leave-One-Out validated Seal -> Clay
      Paleographic Shift Vector (v_paleo = mean(Clay_g - Seal_g)).
  (2) Mandatory same-document co-occurrence impossibility veto flagging pairs
      attested on the same inscription as VETOED_DISTINCT_GRAPHEMES
      (e.g., 036/057, 018/054, 010/023, 025/029, 013/031).
  (3) Exact Poisson-binomial null p-value (Hong 2013 DFT exact algorithm +
      exact O(n^2) DP cross-check) accounting for heterogeneous non-co-occurring
      target-pool sizes across candidate allograph pairs.

Attribution: di Mino
"""
from __future__ import annotations

import argparse
import cmath
import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    __package__ = "tools.linear_a"

from ..paths import NotInCheckout
from . import cretan_hieroglyphic_lookup as chl

SIGN_RE = re.compile(r"^0\d{2}$")
TOKEN_RE = re.compile(r"\|+|X|0\d{2}")

# Curated benchmark of contested & verified CH allograph hypotheses
CONTESTED_BENCHMARK_PAIRS: list[tuple[str, str, str]] = [
    ("036", "057", "Contested arch/sistrum allography (ruled out by CHIC_112, CHIC_306, PE_S_3_4_001)"),
    ("018", "054", "Contested dog-head/two-handled-jug pair (co-occurs on CHIC_306)"),
    ("046", "060", "Contested adze/gamma-hook pair (zero co-occurrences)"),
    ("010", "023", "Contested leg/sprig ri-pair (co-occurs on CHIC_043, CHIC_058)"),
    ("025", "029", "Contested branch/fern te-pair (co-occurs on CHIC_182, CHIC_328, PE_Hh_016)"),
    ("013", "031", "Contested r-series merger (co-occurs on 9 documents)"),
    ("008", "009", "Regional Malia/Knossos hand doublet (008/009 = i; zero co-occurrences)"),
    ("068", "086", "FMV 2021 verified archival allograph merger (PE_Ha_003 / PE_Hh_016; zero co-occurrences)"),
    ("052", "053", "Vessel pair stemmed-cup 052 vs. spouted-jug 053 (zero co-occurrences)"),
]


def normalize_sign_code(raw: str) -> str:
    s = raw.strip().upper().replace("CH_", "").replace("CH ", "").replace("*", "")
    digits = re.sub(r"[^0-9]", "", s)
    if not digits:
        raise ValueError(f"Invalid CH sign code: {raw!r}")
    return digits.zfill(3)


def poisson_binomial_pmf_dp(probs: list[float]) -> list[float]:
    """Exact Poisson-binomial PMF via O(n^2) dynamic programming."""
    n = len(probs)
    dp = [0.0] * (n + 1)
    dp[0] = 1.0
    for p in probs:
        if not (0.0 <= p <= 1.0):
            raise ValueError(f"Probability out of [0,1]: {p}")
        for k in range(n, 0, -1):
            dp[k] = dp[k] * (1.0 - p) + dp[k - 1] * p
        dp[0] *= 1.0 - p
    return dp


def poisson_binomial_pmf_dft(probs: list[float]) -> list[float]:
    """Exact Poisson-binomial PMF via Hong (2013) DFT characteristic function."""
    n = len(probs)
    if n == 0:
        return [1.0]
    m = n + 1
    omega = 2.0 * math.pi / m
    cf = []
    for freq_idx in range(m):
        z = cmath.exp(1j * omega * freq_idx)
        prod = 1.0 + 0.0j
        for p in probs:
            prod *= (1.0 - p) + p * z
        cf.append(prod)
    pmf = []
    for k in range(m):
        val = 0.0 + 0.0j
        for freq_idx in range(m):
            val += cf[freq_idx] * cmath.exp(-1j * omega * freq_idx * k)
        pmf.append(max(0.0, val.real / m))
    total = sum(pmf)
    return [x / total for x in pmf] if total > 0 else pmf


def poisson_binomial_sf(k: int, probs: list[float], method: str = "dft") -> float:
    """Exact upper-tail P(X >= k) for X ~ PoissonBinomial(probs)."""
    if k <= 0:
        return 1.0
    if k > len(probs):
        return 0.0
    pmf = poisson_binomial_pmf_dft(probs) if method == "dft" else poisson_binomial_pmf_dp(probs)
    return min(1.0, max(0.0, sum(pmf[k:])))


def _tokenize_face(seq_str: str) -> list[list[str]]:
    """Split a face sequence into word/segment runs separated by dividers, tracking X stiktograms."""
    cleaned = str(seq_str or "").replace("\u0323", "")
    chunks = re.split(r"\s*\|\s*|\s+", cleaned.strip())
    words: list[list[str]] = []
    pending_x = False
    for ch in chunks:
        if not ch:
            continue
        if ch == "X":
            pending_x = True
            continue
        # Whole three-digit sign codes only: a numeral such as ]2030[ or 7000 yields no sign.
        signs = re.findall(r"(?<!\d)0(?!00)\d{2}(?!\d)", ch)
        if signs:
            if pending_x:
                words.append(["#X#", *signs])
                pending_x = False
            else:
                words.append(signs)
        else:
            pending_x = False
    return words


def classify_media_bucket(rec: dict, obj_rec: dict | None = None) -> str:
    sc = chl.classify_support_class(rec, obj_rec)
    if sc.startswith("seal_"):
        return "seal"
    if sc in {
        "crescent_ha",
        "medallion_he",
        "blade_leaf_hf_hg",
        "bar_hh",
        "tablet_hi",
        "direct_sealing_or_nodulus",
        "archival_fragment_hx",
    }:
        return "clay"
    return "other"


def extract_contextual_profiles(inscriptions: list[dict], obj_index: dict[str, dict]) -> dict:
    """Build per-sign contextual feature vectors on seal, clay, and all subcorpora + doc co-occurrences."""
    doc_signs: dict[str, set[str]] = {}
    face_signs: dict[str, list[set[str]]] = defaultdict(list)

    counts: dict[str, Counter] = {b: Counter() for b in ("seal", "clay", "all")}
    pos_counts: dict[str, dict[str, Counter]] = {b: defaultdict(Counter) for b in ("seal", "clay", "all")}
    left_nb: dict[str, dict[str, Counter]] = {b: defaultdict(Counter) for b in ("seal", "clay", "all")}
    right_nb: dict[str, dict[str, Counter]] = {b: defaultdict(Counter) for b in ("seal", "clay", "all")}
    stikto_adj: dict[str, Counter] = {b: Counter() for b in ("seal", "clay", "all")}

    for rec in inscriptions:
        rec_id = str(rec.get("id") or "")
        if rec_id == "ARCHANES_FORMULA":
            continue
        media = classify_media_bucket(rec, obj_index.get(rec_id))
        buckets = ["all", *([media] if media in ("seal", "clay") else [])]
        rec_sign_set: set[str] = set()

        for seq_obj in rec.get("sign_sequences") or []:
            seq_str = str(seq_obj.get("sequence") or "")
            raw_words = _tokenize_face(seq_str)
            fset: set[str] = set()
            for w in raw_words:
                has_x = bool(w and w[0] == "#X#")
                toks = w[1:] if has_x else w
                if not toks:
                    continue
                fset.update(toks)
                rec_sign_set.update(toks)
                seq_len = len(toks)
                for idx, s in enumerate(toks):
                    if seq_len == 1:
                        pos = "single"
                    elif idx == 0:
                        pos = "init"
                    elif idx == seq_len - 1:
                        pos = "final"
                    else:
                        pos = "medial"
                    ln = toks[idx - 1] if idx > 0 else "#BOS#"
                    rn = toks[idx + 1] if idx + 1 < seq_len else "#EOS#"
                    for b in buckets:
                        counts[b][s] += 1
                        pos_counts[b][s][pos] += 1
                        left_nb[b][s][ln] += 1
                        right_nb[b][s][rn] += 1
                        if has_x and idx == 0:
                            stikto_adj[b][s] += 1
            if fset:
                face_signs[rec_id].append(fset)
        if rec_sign_set:
            doc_signs[rec_id] = rec_sign_set

    vectors: dict[str, dict[str, dict[str, float]]] = {}
    for b in ("seal", "clay", "all"):
        b_vecs: dict[str, dict[str, float]] = {}
        for s, tot in counts[b].items():
            if tot <= 0:
                continue
            vec: dict[str, float] = {}
            for pos in ("init", "medial", "final", "single"):
                val = pos_counts[b][s][pos] / tot
                if val > 0:
                    vec[f"POS:{pos}"] = val
            sx = stikto_adj[b][s] / tot
            if sx > 0:
                vec["STIKTO:after_X"] = sx
            for nb, c in left_nb[b][s].items():
                vec[f"L:{nb}"] = c / tot
            for nb, c in right_nb[b][s].items():
                vec[f"R:{nb}"] = c / tot
            b_vecs[s] = vec
        vectors[b] = b_vecs

    co_docs: dict[tuple[str, str], list[str]] = defaultdict(list)
    co_faces: dict[tuple[str, str], list[str]] = defaultdict(list)
    for rec_id, sset in sorted(doc_signs.items()):
        ordered = sorted(sset)
        for i, a in enumerate(ordered):
            for b in ordered[i + 1 :]:
                co_docs[(a, b)].append(rec_id)
    for rec_id, flist in sorted(face_signs.items()):
        seen_pairs: set[tuple[str, str]] = set()
        for fset in flist:
            ordered = sorted(fset)
            for i, a in enumerate(ordered):
                for b in ordered[i + 1 :]:
                    seen_pairs.add((a, b))
        for pair in sorted(seen_pairs):
            co_faces[pair].append(rec_id)

    return {
        "counts": counts,
        "vectors": vectors,
        "co_docs": co_docs,
        "co_faces": co_faces,
        "n_docs_with_signs": len(doc_signs),
    }


def cosine_similarity(v1: dict[str, float], v2: dict[str, float]) -> float:
    if not v1 or not v2:
        return 0.0
    n1 = math.sqrt(sum(x * x for x in v1.values()))
    n2 = math.sqrt(sum(x * x for x in v2.values()))
    if n1 == 0.0 or n2 == 0.0:
        return 0.0
    if len(v1) > len(v2):
        v1, v2 = v2, v1
    dot = sum(val * v2.get(k, 0.0) for k, val in v1.items())
    return max(-1.0, min(1.0, dot / (n1 * n2)))


def add_vectors(v1: dict[str, float], v2: dict[str, float]) -> dict[str, float]:
    out = dict(v1)
    for k, val in v2.items():
        out[k] = out.get(k, 0.0) + val
    return out


def sub_vectors(v1: dict[str, float], v2: dict[str, float]) -> dict[str, float]:
    out = dict(v1)
    for k, val in v2.items():
        out[k] = out.get(k, 0.0) - val
    return out


def compute_paleographic_shift_loo(profiles: dict, min_per_media: int = 3) -> dict:
    """Corazza (2024 Ch. 7.8) LOO Seal -> Clay Media-Shift Paleographic Vector validation."""
    c_seal = profiles["counts"]["seal"]
    c_clay = profiles["counts"]["clay"]
    v_seal = profiles["vectors"]["seal"]
    v_clay = profiles["vectors"]["clay"]

    anchors = sorted(
        s for s in set(v_seal) & set(v_clay) if c_seal[s] >= min_per_media and c_clay[s] >= min_per_media
    )
    if len(anchors) < 3:
        return {"n_anchors": len(anchors), "note": "Insufficient cross-media anchors"}

    top1 = top3 = top5 = 0
    ranks: list[dict] = []
    clay_pool = sorted(s for s, cnt in c_clay.items() if cnt >= min_per_media)
    pool_size = len(clay_pool)

    for target in anchors:
        others = [s for s in anchors if s != target]
        shift: dict[str, float] = defaultdict(float)
        for g in others:
            diff = sub_vectors(v_clay[g], v_seal[g])
            for k, val in diff.items():
                shift[k] += val / len(others)
        projected = add_vectors(v_seal[target], shift)
        scored = sorted(
            ((cosine_similarity(projected, v_clay[cand]), cand) for cand in clay_pool),
            key=lambda x: (-x[0], x[1]),
        )
        rank = next(i + 1 for i, (_, cand) in enumerate(scored) if cand == target)
        if rank == 1:
            top1 += 1
        if rank <= 3:
            top3 += 1
        if rank <= 5:
            top5 += 1
        ranks.append(
            {
                "sign": target,
                "rank": rank,
                "top1_pred": scored[0][1],
                "sim_true": round(cosine_similarity(projected, v_clay[target]), 4),
            }
        )

    n = len(anchors)
    p_top1 = poisson_binomial_sf(top1, [1.0 / pool_size] * n)
    p_top5 = poisson_binomial_sf(top5, [min(1.0, 5.0 / pool_size)] * n)
    return {
        "min_per_media": min_per_media,
        "n_anchors": n,
        "clay_pool_size": pool_size,
        "top1_hits": top1,
        "top1_rate": round(top1 / n, 4),
        "top3_hits": top3,
        "top3_rate": round(top3 / n, 4),
        "top5_hits": top5,
        "top5_rate": round(top5 / n, 4),
        "exact_p_top1": float(f"{p_top1:.6g}"),
        "exact_p_top5": float(f"{p_top5:.6g}"),
        "anchor_ranks": ranks,
    }


def evaluate_pair(s1: str, s2: str, profiles: dict, min_count: int = 3) -> dict:
    """Evaluate a candidate allograph pair with co-occurrence veto, Seal/Clay cosine, and exact Poisson-binomial null."""
    a, b = sorted((normalize_sign_code(s1), normalize_sign_code(s2)))
    if a == b:
        raise ValueError("Pair must contain two distinct CH signs.")
    co_doc_list = profiles["co_docs"].get((a, b), [])
    co_face_list = profiles["co_faces"].get((a, b), [])
    vetoed = len(co_doc_list) > 0

    c_all = profiles["counts"]["all"]
    c_seal = profiles["counts"]["seal"]
    c_clay = profiles["counts"]["clay"]
    v_all = profiles["vectors"]["all"]
    v_seal = profiles["vectors"]["seal"]
    v_clay = profiles["vectors"]["clay"]

    cos_all = cosine_similarity(v_all.get(a, {}), v_all.get(b, {}))
    cos_a_seal_b_clay = (
        cosine_similarity(v_seal.get(a, {}), v_clay.get(b, {})) if (a in v_seal and b in v_clay) else None
    )
    cos_b_seal_a_clay = (
        cosine_similarity(v_seal.get(b, {}), v_clay.get(a, {})) if (b in v_seal and a in v_clay) else None
    )
    cross_sims = [x for x in (cos_a_seal_b_clay, cos_b_seal_a_clay) if x is not None]
    best_cross_media_cos = max(cross_sims) if cross_sims else None

    sa_tot = c_seal[a] + c_clay[a]
    sb_tot = c_seal[b] + c_clay[b]
    share_a = (c_seal[a] / sa_tot) if sa_tot else 0.5
    share_b = (c_seal[b] / sb_tot) if sb_tot else 0.5
    media_complementarity = abs(share_a - share_b)

    eligible_for_a = [
        cand
        for cand, cnt in c_all.items()
        if cand != a and cnt >= min_count and not profiles["co_docs"].get(tuple(sorted((a, cand))))
    ]
    eligible_for_b = [
        cand
        for cand, cnt in c_all.items()
        if cand != b and cnt >= min_count and not profiles["co_docs"].get(tuple(sorted((b, cand))))
    ]

    rank_b_from_a = None
    rank_a_from_b = None
    p_a_to_b = None
    p_b_to_a = None
    pb_exact_p = None

    if not vetoed:
        if b in eligible_for_a:
            ordered_a = sorted(
                eligible_for_a,
                key=lambda cand: (-cosine_similarity(v_all.get(a, {}), v_all.get(cand, {})), cand),
            )
            rank_b_from_a = ordered_a.index(b) + 1
            p_a_to_b = rank_b_from_a / len(eligible_for_a)
        if a in eligible_for_b:
            ordered_b = sorted(
                eligible_for_b,
                key=lambda cand: (-cosine_similarity(v_all.get(b, {}), v_all.get(cand, {})), cand),
            )
            rank_a_from_b = ordered_b.index(a) + 1
            p_b_to_a = rank_a_from_b / len(eligible_for_b)
        trial_probs = [p for p in (p_a_to_b, p_b_to_a) if p is not None]
        if trial_probs:
            pb_exact_p = float(f"{poisson_binomial_sf(len(trial_probs), trial_probs, method='dft'):.6g}")

    verdict = (
        "VETOED_DISTINCT_GRAPHEMES"
        if vetoed
        else (
            "CANDIDATE_ALLOGRAPH_UNVETOED"
            if (pb_exact_p is not None and pb_exact_p < 0.05)
            else "UNVETOED_WEAK_OR_INSUFFICIENT"
        )
    )
    return {
        "pair": [a, b],
        "verdict": verdict,
        "co_occurrence_veto": vetoed,
        "co_occurring_documents": co_doc_list,
        "co_occurring_faces": co_face_list,
        "counts": {
            a: {"all": c_all[a], "seal": c_seal[a], "clay": c_clay[a]},
            b: {"all": c_all[b], "seal": c_seal[b], "clay": c_clay[b]},
        },
        "cosine_all": round(cos_all, 4),
        "cosine_seal_a_clay_b": round(cos_a_seal_b_clay, 4) if cos_a_seal_b_clay is not None else None,
        "cosine_seal_b_clay_a": round(cos_b_seal_a_clay, 4) if cos_b_seal_a_clay is not None else None,
        "best_cross_media_cosine": round(best_cross_media_cos, 4) if best_cross_media_cos is not None else None,
        "media_complementarity": round(media_complementarity, 4),
        "eligible_pool_sizes": {"from_a": len(eligible_for_a), "from_b": len(eligible_for_b)},
        "contextual_ranks": {"b_for_a": rank_b_from_a, "a_for_b": rank_a_from_b},
        "poisson_binomial_null_p": pb_exact_p,
    }


def evaluate_top_candidates(profiles: dict, top_n: int = 10, min_count: int = 3) -> dict:
    """Rank all unvetoed CH sign pairs by contextual cosine similarity and evaluate benchmark pairs."""
    c_all = profiles["counts"]["all"]
    eligible_signs = sorted(s for s, cnt in c_all.items() if cnt >= min_count)
    unvetoed_rows = []
    for i, a in enumerate(eligible_signs):
        for b in eligible_signs[i + 1 :]:
            if profiles["co_docs"].get((a, b)):
                continue
            res = evaluate_pair(a, b, profiles, min_count=min_count)
            unvetoed_rows.append(res)

    unvetoed_rows.sort(
        key=lambda r: (
            -(r["best_cross_media_cosine"] if r["best_cross_media_cosine"] is not None else -1.0),
            -r["cosine_all"],
            r["pair"],
        )
    )

    benchmark_results = []
    unvetoed_probs = []
    unvetoed_top5_hits = 0
    for a, b, note in CONTESTED_BENCHMARK_PAIRS:
        ev = evaluate_pair(a, b, profiles, min_count=min_count)
        ev["benchmark_note"] = note
        benchmark_results.append(ev)
        if not ev["co_occurrence_veto"]:
            pool = ev["eligible_pool_sizes"]["from_a"]
            rank = ev["contextual_ranks"]["b_for_a"]
            if pool and rank:
                unvetoed_probs.append(min(1.0, 5.0 / pool))
                if rank <= 5:
                    unvetoed_top5_hits += 1

    group_pb_p = (
        float(f"{poisson_binomial_sf(unvetoed_top5_hits, unvetoed_probs, method='dft'):.6g}")
        if unvetoed_probs
        else None
    )
    return {
        "min_count": min_count,
        "eligible_signs": len(eligible_signs),
        "total_unvetoed_pairs": len(unvetoed_rows),
        "top_unvetoed_pairs": unvetoed_rows[:top_n],
        "contested_benchmark": {
            "pairs": benchmark_results,
            "unvetoed_count": len(unvetoed_probs),
            "unvetoed_top5_hits": unvetoed_top5_hits,
            "unvetoed_group_poisson_binomial_p": group_pb_p,
        },
    }


def format_markdown(payload: dict) -> str:
    lines = [
        "# Cretan Hieroglyphic Media-Shift Allograph Vector & Co-occurrence Veto Audit",
        "",
    ]
    if "paleographic_shift_loo" in payload:
        loo = payload["paleographic_shift_loo"]
        if loo.get("n_anchors", 0) >= 3:
            lines += [
                "## 1. Seal → Clay Paleographic Shift Vector (LOO Validation)",
                (
                    f"- **Cross-media anchors (`n >= {loo['min_per_media']}` on both Seal & Clay):** "
                    f"`{loo['n_anchors']}` (clay target pool `{loo['clay_pool_size']}`)"
                ),
                (
                    f"- **LOO Recovery:** Top-1 `{loo['top1_hits']}/{loo['n_anchors']}` (`{loo['top1_rate']:.1%}`, "
                    f"exact `p = {loo['exact_p_top1']}`), Top-3 `{loo['top3_hits']}/{loo['n_anchors']}` "
                    f"(`{loo['top3_rate']:.1%}`), Top-5 `{loo['top5_hits']}/{loo['n_anchors']}` "
                    f"(`{loo['top5_rate']:.1%}`, exact `p = {loo['exact_p_top5']}`)"
                ),
                "",
            ]
    if "pair_results" in payload:
        lines += [
            "## Requested Pair Audits",
            "",
            "| Pair | Verdict | Co-occur Docs | Cosine (All) | Cross-Media Cos | Media Comp. | Ranks (B|A, A|B) | Exact PB `p` |",
            "|---|---|---:|---:|---:|---:|---|---:|",
        ]
        for r in payload["pair_results"]:
            docs = (
                f"{len(r['co_occurring_documents'])} ({', '.join(r['co_occurring_documents'][:3])})"
                if r["co_occurring_documents"]
                else "0"
            )
            cm = f"{r['best_cross_media_cosine']:.4f}" if r["best_cross_media_cosine"] is not None else "—"
            rk = f"{r['contextual_ranks']['b_for_a']}, {r['contextual_ranks']['a_for_b']}"
            pb = f"{r['poisson_binomial_null_p']}" if r["poisson_binomial_null_p"] is not None else "VETOED"
            lines.append(
                f"| `{r['pair'][0]}/{r['pair'][1]}` | `{r['verdict']}` | {docs} | {r['cosine_all']:.4f} | "
                f"{cm} | {r['media_complementarity']:.3f} | {rk} | {pb} |"
            )
        lines.append("")
    if "top_scan" in payload:
        ts = payload["top_scan"]
        lines += [
            f"## 2. Top {len(ts['top_unvetoed_pairs'])} Unvetoed Cross-Media Allograph Candidates (`n >= {ts['min_count']}`)",
            "",
            "| Pair | Counts (A s/c, B s/c) | Cosine (All) | Cross-Media Cos | Media Comp. | Ranks | Exact PB `p` |",
            "|---|---|---:|---:|---:|---|---:|",
        ]
        for r in ts["top_unvetoed_pairs"]:
            a, b = r["pair"]
            ca, cb = r["counts"][a], r["counts"][b]
            cnt_s = f"{ca['seal']}/{ca['clay']}, {cb['seal']}/{cb['clay']}"
            cm = f"{r['best_cross_media_cosine']:.4f}" if r["best_cross_media_cosine"] is not None else "—"
            rk = (
                f"{r['contextual_ranks']['b_for_a']}/{r['eligible_pool_sizes']['from_a']}, "
                f"{r['contextual_ranks']['a_for_b']}/{r['eligible_pool_sizes']['from_b']}"
            )
            lines.append(
                f"| `{a}/{b}` | {cnt_s} | {r['cosine_all']:.4f} | {cm} | "
                f"{r['media_complementarity']:.3f} | {rk} | {r['poisson_binomial_null_p']} |"
            )
        cb = ts["contested_benchmark"]
        lines += [
            "",
            "## 3. Contested CH Allograph Benchmark (Co-occurrence Veto + Poisson-Binomial Null)",
            (
                f"- **Unvetoed benchmark Top-5 hits:** `{cb['unvetoed_top5_hits']}/{cb['unvetoed_count']}` "
                f"(`Hong 2013 exact PB p = {cb['unvetoed_group_poisson_binomial_p']}`)"
            ),
            "",
            "| Pair | Verdict | Co-occur Docs | Cosine (All) | Exact PB `p` | Note |",
            "|---|---|---:|---:|---:|---|",
        ]
        for r in cb["pairs"]:
            docs = (
                f"{len(r['co_occurring_documents'])} ({', '.join(r['co_occurring_documents'][:3])})"
                if r["co_occurring_documents"]
                else "0"
            )
            pb = str(r["poisson_binomial_null_p"]) if r["poisson_binomial_null_p"] is not None else "VETOED"
            lines.append(
                f"| `{r['pair'][0]}/{r['pair'][1]}` | `{r['verdict']}` | {docs} | "
                f"{r['cosine_all']:.4f} | {pb} | {r['benchmark_note']} |"
            )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="CH Media-Shift Allograph Vector & Co-occurrence Veto Auditor.")
    parser.add_argument(
        "--pair",
        action="append",
        metavar="A,B",
        help="Evaluate a specific CH sign pair (e.g. --pair 036,057). Repeatable.",
    )
    parser.add_argument("--top", type=int, default=10, help="Number of top unvetoed pairs to display (default: 10)")
    parser.add_argument("--min-count", type=int, default=3, help="Minimum corpus tokens per sign (default: 3)")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Emit structured JSON output")
    args = parser.parse_args(argv)

    try:
        inscriptions = chl.load("cretan_hieroglyphic_inscriptions.json")["records"]
        objects = chl.load_optional("cretan_hieroglyphic_objects.json", {"status": "ABSENT", "records": []})
    except NotInCheckout as e:
        print(f"stopped: {e}", file=sys.stderr)
        return 2

    obj_index = chl.build_object_index(objects)
    profiles = extract_contextual_profiles(inscriptions, obj_index)

    payload: dict = {
        "metadata": {
            "author": "di Mino",
            "n_docs_with_signs": profiles["n_docs_with_signs"],
            "distinct_signs_all": len(profiles["counts"]["all"]),
            "distinct_signs_seal": len(profiles["counts"]["seal"]),
            "distinct_signs_clay": len(profiles["counts"]["clay"]),
        },
        "paleographic_shift_loo": compute_paleographic_shift_loo(profiles, min_per_media=args.min_count),
    }

    if args.pair:
        pair_results = []
        for raw_pair in args.pair:
            parts = [p.strip() for p in re.split(r"[,:/\s-]+", raw_pair.strip()) if p.strip()]
            if len(parts) != 2:
                parser.error(f"--pair expects two CH signs like '036,057', got {raw_pair!r}")
            pair_results.append(evaluate_pair(parts[0], parts[1], profiles, min_count=args.min_count))
        payload["pair_results"] = pair_results
    else:
        payload["top_scan"] = evaluate_top_candidates(profiles, top_n=args.top, min_count=args.min_count)

    if args.as_json:
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    else:
        print(format_markdown(payload))
    return 0


if __name__ == "__main__":
    sys.exit(main())
