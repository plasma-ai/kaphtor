#!/usr/bin/env python3
"""Cretan Hieroglyphic Seal Social Network Analysis, Formula Implication & Personalizer Tests.

Pure-Python (zero external dependencies), deterministic analytical companion to
cretan_hieroglyphic_lookup.py implementing:
  (a) Santamaría (2025)-style multi-feature CH prism similarity network metrics
      (degree, density, connected components, greedy modularity communities,
      material x sequence-count Fisher test, and readability x sequence-count
      correlation when cretan_hieroglyphic_objects.json carries readability_1_to_5).
  (b) Ferrara & Weingarten (2022) directional formula-implication matrix P(B|A)
      vs. P(A|B) with exact Fisher tests across the major CH seal formulas.
  (c) Civitillo (2023) all-formula prism personalizer-compensation exact Fisher test.

Attribution: di Mino
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from collections import Counter, defaultdict, deque
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    __package__ = "tools.linear_a"

from ..paths import NotInCheckout
from . import cretan_hieroglyphic_lookup as chl

SIGN_RE = re.compile(r"\b0\d{2}\b")
EXCLUDED_PRISM_IDS = {"CHIC_222", "CHIC_232"}

# Major Poursat / Civitillo / Ferrara-Weingarten CH seal formulas
SEAL_FORMULAS: dict[str, tuple[str, ...]] = {
    "044-049": ("044", "049"),
    "044-005": ("044", "005"),
    "038-010": ("038", "010"),
    "036-092": ("036", "092"),
    "057-034-056": ("057", "034", "056"),
    "046-044": ("046", "044"),
    "042-054-061": ("042", "054", "061"),
    "042-019": ("042", "019"),
}

# Civitillo (2023, Table 2, pp. 125–129) 10 all-formula prisms & personalizer compensation
CIVITILLO_CAT2_3C_PRISMS = {"CHIC_253", "CHIC_257", "CHIC_260", "CHIC_262", "CHIC_274"}
CIVITILLO_DECORATIVE_PRISMS = {"CHIC_259", "CHIC_261", "CHIC_266"}
CIVITILLO_CAT3C_SIGNS = {"001", "004", "012", "013", "020", "031", "042", "061", "065", "073"}
DECORATIVE_MARKER_RE = re.compile(
    r"(\{!\}|explétif|expletif|cat|chat|spiral|fleur|ornament|décor|decor|motif|stiktogram|\*153|\*156)",
    re.IGNORECASE,
)


def extract_signs(seq_str: str) -> list[str]:
    """Extract canonical 3-digit CH syllabogram codes from a sequence string."""
    cleaned = str(seq_str or "").replace("\u0323", "")
    return SIGN_RE.findall(cleaned)


def sequence_has_formula(seq_str: str, formula: tuple[str, ...]) -> bool:
    toks = extract_signs(seq_str)
    n = len(formula)
    for i in range(len(toks) - n + 1):
        sub = tuple(toks[i : i + n])
        if sub == formula or sub == formula[::-1]:
            return True
    return False


def sequence_is_formulaic(seq_str: str) -> bool:
    """True if a face sequence consists primarily of one of the known CH seal formulas."""
    toks = extract_signs(seq_str)
    if not toks:
        return False
    extra_formulas = [*SEAL_FORMULAS.values(), ("019", "095", "052"), ("042", "038")]
    return any(sequence_has_formula(seq_str, f) for f in extra_formulas)


def normalize_material(raw: str | None) -> str:
    s = str(raw or "").strip().lower()
    if not s:
        return "unknown"
    if "pseudo-jasper" in s or "limestone" in s or "calcaire" in s:
        return "limestone_pseudo_jasper"
    if "jaspe" in s or "jasper" in s:
        return "jasper"
    if "cornaline" in s or "carnelian" in s:
        return "carnelian"
    if "stéatite" in s or "steatite" in s:
        return "steatite"
    if "agate" in s:
        return "agate"
    if "calcédoine" in s or "chalcedony" in s:
        return "chalcedony"
    if "sardoine" in s or "sardonyx" in s:
        return "sardonyx"
    if "cristal" in s or "crystal" in s:
        return "rock_crystal"
    if "serpentine" in s:
        return "serpentine"
    if "chlorite" in s:
        return "chlorite"
    if "améthyste" in s or "amethyst" in s:
        return "amethyst"
    if "onyx" in s:
        return "onyx"
    if re.search(r"\b(or|gold)\b", s):
        return "gold"
    if "ivoire" in s or "ivory" in s:
        return "ivory"
    if re.search(r"\b(os|bone)\b", s):
        return "bone"
    if "pâte de verre" in s or "glass" in s:
        return "glass_paste"
    return re.sub(r"[^a-z0-9]+", "_", s).strip("_") or "unknown"


def infer_color_category(raw_material: str | None, obj_rec: dict | None = None) -> str:
    if obj_rec:
        sm = obj_rec.get("santamaria_2025") or {}
        if sm.get("color_category"):
            return str(sm["color_category"])
        if sm.get("color_category_reassigned"):
            return str(sm["color_category_reassigned"])
    s = str(raw_material or "").lower()
    if any(k in s for k in ("vert", "green", "plasma")):
        return "green"
    if any(k in s for k in ("rouge", "red", "claret", "rose", "pink", "orange", "carnelian", "cornaline")):
        return "red_orange"
    if any(k in s for k in ("noir", "black", "sombre", "dark")):
        return "black_dark"
    if any(k in s for k in ("blanc", "white", "ivoire", "ivory", "pale", "buff", "crème", "cream")):
        return "white_pale"
    if any(k in s for k in ("jaune", "yellow", "or", "gold", "ocre", "olive")):
        return "yellow_gold"
    if any(k in s for k in ("brun", "brown", "marron")):
        return "brown"
    if any(k in s for k in ("gris", "grey", "gray", "bleu", "blue")):
        return "grey_blue"
    if any(k in s for k in ("cristal", "crystal", "translucid")):
        return "translucent"
    return "unspecified"


def fisher_exact_2x2(a: int, b: int, c: int, d: int) -> dict[str, float | None]:
    """Exact 2x2 Fisher test (pure Python via math.comb)."""
    r1 = a + b
    r2 = c + d
    c1 = a + c
    n = r1 + r2
    if n == 0:
        return {"p_two_sided": 1.0, "p_greater": 1.0, "odds_ratio": float("nan")}
    denom = math.comb(n, c1)

    def pmf(x: int) -> float:
        return (math.comb(r1, x) * math.comb(r2, c1 - x)) / denom

    lo = max(0, c1 - r2)
    hi = min(r1, c1)
    p_obs = pmf(a)
    p_two = 0.0
    p_greater = 0.0
    for x in range(lo, hi + 1):
        px = pmf(x)
        if px <= p_obs + 1e-12:
            p_two += px
        if x >= a:
            p_greater += px
    odds = (a * d) / (b * c) if (b * c) > 0 else float("inf") if (a * d) > 0 else 0.0
    return {
        "p_two_sided": float(f"{min(1.0, p_two):.6g}"),
        "p_greater": float(f"{min(1.0, p_greater):.6g}"),
        "odds_ratio": round(odds, 4) if math.isfinite(odds) else None,
    }


def _student_t_two_sided_p(t_stat: float, df: int) -> float:
    """Two-sided p-value for Student-t via composite Simpson integration on [0, |t|]."""
    if df <= 0:
        return 1.0
    t_abs = abs(t_stat)
    if t_abs == 0.0:
        return 1.0
    if not math.isfinite(t_abs):
        return 0.0
    coeff = math.exp(math.lgamma((df + 1) / 2.0) - math.lgamma(df / 2.0)) / math.sqrt(df * math.pi)
    steps = 1000
    h = t_abs / steps
    total = 0.0
    for i in range(steps + 1):
        x = i * h
        fx = coeff * ((1.0 + (x * x) / df) ** (-(df + 1) / 2.0))
        w = 1.0 if (i == 0 or i == steps) else (4.0 if i % 2 == 1 else 2.0)
        total += w * fx
    cdf_half = total * (h / 3.0)
    return max(0.0, min(1.0, 1.0 - 2.0 * cdf_half))


def pearson_r_and_p(xs: list[float], ys: list[float]) -> dict[str, float | int | None]:
    n = len(xs)
    if n < 3 or len(ys) != n:
        return {"n": n, "r": None, "p_two_sided": None}
    mx = sum(xs) / n
    my = sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    syy = sum((y - my) ** 2 for y in ys)
    if sxx == 0.0 or syy == 0.0:
        return {"n": n, "r": 0.0, "p_two_sided": 1.0}
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    r = max(-1.0, min(1.0, sxy / math.sqrt(sxx * syy)))
    if abs(r) >= 1.0 - 1e-12:
        p = 0.0
    else:
        t_stat = r * math.sqrt((n - 2) / (1.0 - r * r))
        p = _student_t_two_sided_p(t_stat, n - 2)
    return {"n": n, "r": round(r, 4), "p_two_sided": round(p, 8)}


def greedy_modularity_communities(
    nodes: list[str],
    adj: dict[str, dict[str, float]],
) -> tuple[list[list[str]], float]:
    """Deterministic greedy modularity community detection (Clauset-Newman-Moore)."""
    if not nodes:
        return [], 0.0
    strength = {u: sum(adj[u].values()) for u in nodes}
    two_m = sum(strength.values())
    if two_m == 0.0:
        return [[u] for u in sorted(nodes)], 0.0

    comms: dict[int, set[str]] = {i: {u} for i, u in enumerate(sorted(nodes))}
    comm_vol: dict[int, float] = {i: strength[u] for i, u in enumerate(sorted(nodes))}
    comm_edges: dict[int, dict[int, float]] = defaultdict(lambda: defaultdict(float))
    node_to_c = {u: i for i, u in enumerate(sorted(nodes))}
    for u in nodes:
        cu = node_to_c[u]
        for v, w in adj[u].items():
            if u < v:
                cv = node_to_c[v]
                if cu != cv:
                    comm_edges[cu][cv] += w
                    comm_edges[cv][cu] += w

    q = sum(-((comm_vol[c] / two_m) ** 2) for c in comms)

    while len(comms) > 1:
        best_dq = 0.0
        best_pair: tuple[int, int] | None = None
        for ci in sorted(comm_edges):
            if ci not in comms:
                continue
            for cj, e_ij in sorted(comm_edges[ci].items()):
                if cj <= ci or cj not in comms:
                    continue
                dq = 2.0 * (e_ij / two_m - (comm_vol[ci] * comm_vol[cj]) / (two_m * two_m))
                if dq > best_dq + 1e-12:
                    best_dq = dq
                    best_pair = (ci, cj)
        if best_pair is None:
            break
        ci, cj = best_pair
        comms[ci] |= comms.pop(cj)
        comm_vol[ci] += comm_vol.pop(cj)
        q += best_dq
        cj_neighbors = dict(comm_edges.pop(cj, {}))
        comm_edges[ci].pop(cj, None)
        for ck, w in cj_neighbors.items():
            if ck == ci or ck not in comms:
                continue
            comm_edges[ck].pop(cj, None)
            comm_edges[ci][ck] += w
            comm_edges[ck][ci] += w

    ordered = sorted((sorted(c) for c in comms.values()), key=lambda c: (-len(c), c[0]))
    return ordered, round(q, 4)


def compute_graph_metrics(nodes: list[str], adj: dict[str, dict[str, float]]) -> dict:
    n = len(nodes)
    if n == 0:
        return {
            "n_nodes": 0,
            "n_edges": 0,
            "avg_degree": 0.0,
            "density": 0.0,
            "avg_weighted_degree": 0.0,
            "n_components": 0,
            "giant_component_size": 0,
            "avg_path_length": None,
        }
    degrees = [len(adj[u]) for u in nodes]
    w_degrees = [sum(adj[u].values()) for u in nodes]
    n_edges = sum(degrees) // 2
    avg_degree = sum(degrees) / n
    density = (2.0 * n_edges) / (n * (n - 1)) if n > 1 else 0.0
    avg_w_degree = sum(w_degrees) / n

    seen: set[str] = set()
    components: list[list[str]] = []
    for u in nodes:
        if u in seen:
            continue
        comp: list[str] = []
        q = deque([u])
        seen.add(u)
        while q:
            cur = q.popleft()
            comp.append(cur)
            for nb in adj[cur]:
                if nb not in seen:
                    seen.add(nb)
                    q.append(nb)
        components.append(comp)
    components.sort(key=len, reverse=True)
    giant = components[0]

    avg_path = None
    if len(giant) > 1:
        total_dist = 0
        pairs = 0
        for src in giant:
            dist = {src: 0}
            q = deque([src])
            while q:
                cur = q.popleft()
                for nb in adj[cur]:
                    if nb not in dist:
                        dist[nb] = dist[cur] + 1
                        q.append(nb)
            for dst, d in dist.items():
                if dst > src:
                    total_dist += d
                    pairs += 1
        avg_path = round(total_dist / pairs, 4) if pairs else None

    return {
        "n_nodes": n,
        "n_edges": n_edges,
        "avg_degree": round(avg_degree, 3),
        "density": round(density, 4),
        "avg_weighted_degree": round(avg_w_degree, 3),
        "n_components": len(components),
        "giant_component_size": len(giant),
        "avg_path_length": avg_path,
    }


def build_prism_sna(inscriptions: list[dict], obj_index: dict[str, dict], min_weight: int = 1) -> dict:
    """Build Santamaría (2025)-style multi-feature CH prism similarity network."""
    has_sna_flags = any(
        isinstance((o.get("santamaria_2025") or {}).get("in_sna_sample"), bool)
        for o in obj_index.values()
    )
    prisms = []
    for rec in inscriptions:
        rec_id = str(rec.get("id") or "")
        if rec_id in EXCLUDED_PRISM_IDS:
            continue
        obj_rec = obj_index.get(rec_id)
        if has_sna_flags:
            if not (obj_rec and (obj_rec.get("santamaria_2025") or {}).get("in_sna_sample")):
                continue
        else:
            sc = chl.classify_support_class(rec, obj_rec)
            ot_l = str(rec.get("object_type") or "").lower()
            is_prism = sc == "seal_writing_prism" or (sc == "seal_counting_archanes" and "prism" in ot_l)
            if not is_prism:
                continue
        seqs = [
            tuple(extract_signs(s.get("sequence", "")))
            for s in (rec.get("sign_sequences") or [])
            if extract_signs(s.get("sequence", ""))
        ]
        if not seqs:
            continue
        prisms.append((rec, obj_rec, seqs))

    def canon_seq(t: tuple[str, ...]) -> tuple[str, ...]:
        return min(t, t[::-1])

    seq_doc_freq: Counter = Counter()
    for _, _, seqs in prisms:
        for cs in {canon_seq(s) for s in seqs}:
            seq_doc_freq[cs] += 1
    non_hapax_seqs = {cs for cs, cnt in seq_doc_freq.items() if cnt >= 2}

    features: dict[str, dict] = {}
    readability_pairs: list[tuple[float, int, str]] = []
    for rec, obj_rec, seqs in prisms:
        rec_id = str(rec["id"])
        mat = normalize_material(rec.get("material"))
        color = infer_color_category(rec.get("material"), obj_rec)
        n_seqs = len(seqs)
        shared_seqs = {canon_seq(s) for s in seqs} & non_hapax_seqs
        sm = (obj_rec or {}).get("santamaria_2025") or {}
        readability = sm.get("readability_1_to_5")
        side_cm = sm.get("longest_side_cm")
        side_bin = round(float(side_cm), 1) if side_cm is not None else None
        features[rec_id] = {
            "material": mat,
            "color": color,
            "n_seqs": n_seqs,
            "shared_seqs": shared_seqs,
            "readability": readability,
            "side_bin": side_bin,
        }
        if readability is not None:
            readability_pairs.append((float(readability), n_seqs, mat))

    nodes = sorted(features.keys())
    adj: dict[str, dict[str, float]] = {u: {} for u in nodes}
    for i, u in enumerate(nodes):
        fu = features[u]
        for v in nodes[i + 1 :]:
            fv = features[v]
            w = 0
            if fu["material"] != "unknown" and fu["material"] == fv["material"]:
                w += 1
            if fu["color"] != "unspecified" and fu["color"] == fv["color"]:
                w += 1
            if fu["n_seqs"] == fv["n_seqs"]:
                w += 1
            if fu["shared_seqs"] & fv["shared_seqs"]:
                w += 1
            if fu["readability"] is not None and fu["readability"] == fv["readability"]:
                w += 1
            if fu["side_bin"] is not None and fu["side_bin"] == fv["side_bin"]:
                w += 1
            if w >= min_weight:
                adj[u][v] = float(w)
                adj[v][u] = float(w)

    metrics = compute_graph_metrics(nodes, adj)
    communities, modularity = greedy_modularity_communities(nodes, adj)

    j_hi = sum(1 for f in features.values() if f["material"] == "jasper" and f["n_seqs"] >= 3)
    j_lo = sum(1 for f in features.values() if f["material"] == "jasper" and f["n_seqs"] < 3)
    nj_hi = sum(1 for f in features.values() if f["material"] != "jasper" and f["n_seqs"] >= 3)
    nj_lo = sum(1 for f in features.values() if f["material"] != "jasper" and f["n_seqs"] < 3)
    jasper_fisher = fisher_exact_2x2(j_hi, j_lo, nj_hi, nj_lo)

    readability_corr = None
    readability_non_jasper_corr = None
    if len(readability_pairs) >= 3:
        readability_corr = pearson_r_and_p(
            [p[0] for p in readability_pairs], [float(p[1]) for p in readability_pairs]
        )
        non_j = [p for p in readability_pairs if p[2] != "jasper"]
        if len(non_j) >= 3:
            readability_non_jasper_corr = pearson_r_and_p(
                [p[0] for p in non_j], [float(p[1]) for p in non_j]
            )

    comm_summaries = []
    for idx, members in enumerate(communities, 1):
        mats = Counter(features[m]["material"] for m in members).most_common(3)
        mean_seqs = round(sum(features[m]["n_seqs"] for m in members) / len(members), 2)
        comm_summaries.append(
            {
                "community_id": idx,
                "size": len(members),
                "mean_sequences": mean_seqs,
                "top_materials": mats,
            }
        )

    return {
        "feature_mode": (
            "6-feature (with readability/side)"
            if readability_pairs
            else "4-feature fallback (material, color, sequence_count, shared_non_hapax)"
        ),
        "min_weight": min_weight,
        "graph_metrics": metrics,
        "community_structure": {
            "n_communities": len(communities),
            "modularity_Q": modularity,
            "communities": comm_summaries,
        },
        "jasper_vs_sequence_count_ge3": {
            "table_jasper_ge3_lt3_vs_other": [[j_hi, j_lo], [nj_hi, nj_lo]],
            **jasper_fisher,
        },
        "readability_correlation": (
            {
                "available": True,
                "all_prisms": readability_corr,
                "non_jasper_prisms": readability_non_jasper_corr,
            }
            if readability_corr is not None
            else {
                "available": False,
                "note": (
                    "readability_1_to_5 not populated in cretan_hieroglyphic_objects.json; "
                    "Santamaría (2025) benchmark r = 0.44, p = 0.00033."
                ),
            }
        ),
    }


def build_formula_implication_matrix(inscriptions: list[dict], obj_index: dict[str, dict]) -> dict:
    """Compute Ferrara & Weingarten (2022) directional formula-implication matrix P(B|A) across CH seals."""
    seals = []
    for rec in inscriptions:
        rec_id = str(rec.get("id") or "")
        if rec_id == "ARCHANES_FORMULA":
            continue
        sc = chl.classify_support_class(rec, obj_index.get(rec_id))
        if not sc.startswith("seal_"):
            continue
        present = set()
        for fname, ftup in SEAL_FORMULAS.items():
            if any(sequence_has_formula(s.get("sequence", ""), ftup) for s in rec.get("sign_sequences") or []):
                present.add(fname)
        seals.append((rec_id, present))

    n_seals = len(seals)
    formula_counts = {f: sum(1 for _, p in seals if f in p) for f in SEAL_FORMULAS}
    rows = []
    for fa in SEAL_FORMULAS:
        ca = formula_counts[fa]
        if ca == 0:
            continue
        for fb in SEAL_FORMULAS:
            if fa == fb:
                continue
            cb = formula_counts[fb]
            if cb == 0:
                continue
            ab = sum(1 for _, p in seals if fa in p and fb in p)
            if ab == 0:
                continue
            p_b_given_a = ab / ca
            p_a_given_b = ab / cb
            fisher = fisher_exact_2x2(ab, ca - ab, cb - ab, n_seals - ca - cb + ab)
            rows.append(
                {
                    "antecedent_A": fa,
                    "consequent_B": fb,
                    "count_A": ca,
                    "count_B": cb,
                    "co_occur_AB": ab,
                    "P_B_given_A": round(p_b_given_a, 4),
                    "P_A_given_B": round(p_a_given_b, 4),
                    "asymmetry": round(p_b_given_a - p_a_given_b, 4),
                    "fisher_p_greater": fisher["p_greater"],
                    "fisher_p_two_sided": fisher["p_two_sided"],
                }
            )

    rows.sort(key=lambda r: (-r["P_B_given_A"], r["fisher_p_greater"], -r["co_occur_AB"]))

    s_36 = {sid for sid, p in seals if "036-092" in p}
    s_38 = {sid for sid, p in seals if "038-010" in p}
    spotlight_36_38 = {
        "strict_corpus_co_occur": len(s_36 & s_38),
        "strict_corpus_036_092_total": len(s_36),
        "strict_P_038_010_given_036_092": round(len(s_36 & s_38) / len(s_36), 4) if s_36 else 0.0,
        "strict_exceptions": sorted(s_36 - s_38),
        "apparatus_note": (
            "CHIC_254 face alpha reads 010-031 with CHIC apparatus 'Compléter <038>-010-031 (24 exemples) ??'; "
            "counting that editorial restoration recovers Ferrara & Weingarten's (2022, 117) 13/16 (81.3%) "
            "Eastern Crete implication."
        ),
    }
    return {
        "n_seals": n_seals,
        "formula_counts": formula_counts,
        "directional_implications": rows,
        "spotlight_036_092_to_038_010": spotlight_36_38,
    }


def build_civitillo_personalizer_test(inscriptions: list[dict], obj_index: dict[str, dict]) -> dict:
    """Compute Civitillo (2023) all-formula prism personalizer-compensation Fisher exact test."""
    all_formula_comp = 0
    all_formula_plain = 0
    free_face_comp = 0
    free_face_plain = 0
    all_formula_ids: list[str] = []

    for rec in inscriptions:
        rec_id = str(rec.get("id") or "")
        obj_rec = obj_index.get(rec_id)
        sc = chl.classify_support_class(rec, obj_rec)
        if sc != "seal_writing_prism":
            continue
        seqs = [
            s.get("sequence", "")
            for s in (rec.get("sign_sequences") or [])
            if extract_signs(s.get("sequence", ""))
        ]
        if len(seqs) < 2:
            continue

        civ = (obj_rec or {}).get("civitillo_2023_semiotic") or {}
        if "all_formula_prism" in civ:
            is_all_formula = bool(civ["all_formula_prism"])
        else:
            is_all_formula = all(sequence_is_formulaic(s) for s in seqs)

        if "has_personalizer_compensation" in civ:
            has_comp = bool(civ["has_personalizer_compensation"])
        else:
            blob = " ".join(
                seqs
                + list(rec.get("apparatus") or [])
                + list(rec.get("provenance_notes") or [])
            )
            has_comp = (
                rec_id in CIVITILLO_CAT2_3C_PRISMS
                or rec_id in CIVITILLO_DECORATIVE_PRISMS
                or bool(DECORATIVE_MARKER_RE.search(blob))
            )

        if is_all_formula:
            all_formula_ids.append(rec_id)
            if has_comp:
                all_formula_comp += 1
            else:
                all_formula_plain += 1
        elif has_comp:
            free_face_comp += 1
        else:
            free_face_plain += 1

    corpus_fisher = fisher_exact_2x2(all_formula_comp, all_formula_plain, free_face_comp, free_face_plain)
    pub_fisher = fisher_exact_2x2(8, 2, free_face_comp, free_face_plain)

    return {
        "corpus_detected": {
            "all_formula_prisms_total": all_formula_comp + all_formula_plain,
            "all_formula_with_compensation": all_formula_comp,
            "all_formula_without_compensation": all_formula_plain,
            "free_face_prisms_total": free_face_comp + free_face_plain,
            "free_face_with_compensation": free_face_comp,
            "free_face_without_compensation": free_face_plain,
            "all_formula_prism_ids": sorted(all_formula_ids),
            "contingency_2x2": [[all_formula_comp, all_formula_plain], [free_face_comp, free_face_plain]],
            **corpus_fisher,
        },
        "civitillo_2023_table2_benchmark": {
            "all_formula_compensated": 8,
            "all_formula_total": 10,
            "breakdown": "5 Cat. 2/3c (#253, #257, #260, #262, #274) + 3 large decorative motifs (#259, #261, #266)",
            "vs_corpus_free_face_baseline": [[8, 2], [free_face_comp, free_face_plain]],
            **pub_fisher,
        },
    }


def run_analysis(min_weight: int = 1) -> dict:
    inscriptions = chl.load("cretan_hieroglyphic_inscriptions.json")["records"]
    objects = chl.load_optional("cretan_hieroglyphic_objects.json", {"status": "ABSENT", "records": []})
    obj_index = chl.build_object_index(objects)
    return {
        "metadata": {
            "author": "di Mino",
            "inscriptions_total": len(inscriptions),
            "objects_metadata_loaded": len(obj_index),
        },
        "santamaria_2025_prism_sna": build_prism_sna(inscriptions, obj_index, min_weight=min_weight),
        "ferrara_weingarten_2022_formula_implications": build_formula_implication_matrix(inscriptions, obj_index),
        "civitillo_2023_personalizer_compensation": build_civitillo_personalizer_test(inscriptions, obj_index),
    }


def format_markdown(res: dict) -> str:
    sna = res["santamaria_2025_prism_sna"]
    gm = sna["graph_metrics"]
    cs = sna["community_structure"]
    jf = sna["jasper_vs_sequence_count_ge3"]
    fi = res["ferrara_weingarten_2022_formula_implications"]
    sp = fi["spotlight_036_092_to_038_010"]
    civ = res["civitillo_2023_personalizer_compensation"]
    cd = civ["corpus_detected"]
    cb = civ["civitillo_2023_table2_benchmark"]

    lines = [
        "# Cretan Hieroglyphic Seal SNA, Formula Implications & Personalizer Audit",
        "",
        "## 1. Santamaría (2025) Multi-Feature Prism Similarity Network",
        f"- **Feature mode:** {sna['feature_mode']} (`min_weight = {sna['min_weight']}`)",
        f"- **Nodes / Edges:** `{gm['n_nodes']}` prisms, `{gm['n_edges']}` edges",
        f"- **Avg degree / Density / Avg path length:** `{gm['avg_degree']}` / `{gm['density']}` / `{gm['avg_path_length']}`",
        f"- **Connected components:** `{gm['n_components']}` (giant component `{gm['giant_component_size']}`)",
        f"- **Greedy modularity communities:** `{cs['n_communities']}` (`Q = {cs['modularity_Q']}`)",
        (
            f"- **Jasper × `≥3` sequences Fisher test:** table `{jf['table_jasper_ge3_lt3_vs_other']}`, "
            f"`p_two_sided = {jf['p_two_sided']}`, `p_greater = {jf['p_greater']}`"
        ),
    ]
    rc = sna["readability_correlation"]
    if rc["available"]:
        non_j = rc.get("non_jasper_prisms") or {}
        lines.append(
            f"- **Readability × sequence count:** all prisms `r = {rc['all_prisms']['r']}` "
            f"(`p = {rc['all_prisms']['p_two_sided']}`); "
            f"non-jasper `r = {non_j.get('r')}` (`p = {non_j.get('p_two_sided')}`)"
        )
    else:
        lines.append(f"- **Readability × sequence count:** {rc['note']}")

    lines += [
        "",
        "## 2. Ferrara & Weingarten (2022) Directional Formula-Implication Matrix",
        f"- **Seals analyzed:** `{fi['n_seals']}`",
        (
            f"- **`036-092 → 038-010` spotlight:** `{sp['strict_corpus_co_occur']}/{sp['strict_corpus_036_092_total']}` "
            f"(`P = {sp['strict_P_038_010_given_036_092']}`); exceptions `{sp['strict_exceptions']}`"
        ),
        f"  - *{sp['apparatus_note']}*",
        "",
        "| Antecedent A | Consequent B | Co-occur | `P(B|A)` | `P(A|B)` | Asymmetry | Fisher `p` (>) |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    for row in fi["directional_implications"][:12]:
        lines.append(
            f"| `{row['antecedent_A']}` | `{row['consequent_B']}` | {row['co_occur_AB']} | "
            f"{row['P_B_given_A']:.3f} | {row['P_A_given_B']:.3f} | {row['asymmetry']:+.3f} | "
            f"{row['fisher_p_greater']:.6g} |"
        )

    lines += [
        "",
        "## 3. Civitillo (2023) All-Formula Prism Personalizer-Compensation Test",
        (
            f"- **Corpus-detected all-formula prisms:** `{cd['all_formula_with_compensation']}/{cd['all_formula_prisms_total']}` "
            f"compensated vs. `{cd['free_face_with_compensation']}/{cd['free_face_prisms_total']}` free-face prisms "
            f"(`p_greater = {cd['p_greater']}`, `p_two_sided = {cd['p_two_sided']}`)"
        ),
        (
            f"- **Civitillo (2023 Table 2) 10-prism benchmark (`8/10`):** vs. corpus free-face baseline "
            f"`{cb['vs_corpus_free_face_baseline']}` (`p_greater = {cb['p_greater']}`, `p_two_sided = {cb['p_two_sided']}`)"
        ),
    ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="CH Seal SNA, formula implication matrix, and Civitillo personalizer test."
    )
    parser.add_argument("--json", action="store_true", dest="as_json", help="Emit structured JSON output")
    parser.add_argument(
        "--min-weight",
        type=int,
        default=1,
        help="Minimum shared-feature edge weight for prism SNA (default: 1)",
    )
    args = parser.parse_args(argv)

    try:
        res = run_analysis(min_weight=args.min_weight)
    except NotInCheckout as e:
        print(f"stopped: {e}", file=sys.stderr)
        return 2
    if args.as_json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        print(format_markdown(res))
    return 0


if __name__ == "__main__":
    sys.exit(main())
