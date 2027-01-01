"""Test M: Cross-Domain Posterior Transfer (M3) & Dictionary-Free Residualized QAP Companion.

Part 1 — Conditional Cross-Domain Posterior Transfer (Tamburini M3; Conditional Supporting Evidence):
  Learns an exact Bayesian posterior P(pi | Anchors, L_src) over all 8! = 40,320 COMMON8 consonant-series
  assignments from Test J's uncapped open-dictionary pre-linguistic anchors (LB_VESSEL_EXT9 for Linear B
  calibration; LA_VESSEL_CLEAN_7 / LA_VESSEL_CLEAN_8 for Linear A) and transfers that posterior onto Test F''s
  equal-capacity five-language steelman commodity ligatures (LB_18 calibration; ULTRA_29, NO_FRAC_STRICT_26,
  and FULL_36 on Linear A).

  Enforces four orthogonal nulls + two mandatory hostility checks:
    1. Exact left 40,320 grid permutation (p_left): permutes target consonant assignments tau o pi.
    2. Exact right 40,320 grid permutation (p_right): permutes source anchor assignments pi o tau.
    3. Conditional domain-assignment shuffle (p_dom): shuffles 1-syllable domain labels preserving
       domain multiplicities and prohibiting duplicate (adjunct, domain) pairs.
    4. Mandatory training-concept refitting shuffle (p_train): enumerates distinct multiset concept
       assignments on the training anchors (exact 210 on CLEAN_7, 336 on CLEAN_8; seeded sample on
       LB_VESSEL_EXT9), refitting the entire posterior P(pi) for every assignment.
    5. Mandatory Leave-One-Domain-Out (LODO) sensitivity audit (explicitly reporting OIL dependence).
    6. Linear B cross-family specificity check (explicitly reporting Greek -> Semitic leakage).

  Note: Overlaps Tests J and F'' (never statistically independent of them); classified as
  Conditional Supporting Evidence rather than an unrestricted language-identification proof.

Part 2 — Dictionary-Free Residualized Exact 40,320 QAP (--qap; Exploratory Diagnostic):
  Zero dictionaries, zero anchors, zero {J, W, Q, Z}. Evaluates symmetric w = 0.50 (50% 8x8 COMMON8
  adjacent-skeleton PMI + 50% 2x8 BOS/EOS word-boundary PMI) using 100% permutation-equivariant
  permute-then-residualize centering (perm_then_res) across seven Bronze Age families (ba_semitic,
  greek, anatolian, hurrian, hattic, sumerian, egyptian) over all 8! = 40,320 permutations.
  Reports both single-family discriminative margin p_margin and 7-family selection-corrected p_max_margin.

Never reads lexicon.json, translations.json, or onomasticon.json. Gated by SIGNATURE.txt for Linear A.

Attribution: di Mino
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import itertools
import json
import math
import random
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[1]
for _p in (str(REPO_ROOT), str(HERE), str(HERE / "render")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import auto_anchors_j as aj      # noqa: E402
import c_align as ca             # noqa: E402
import c_render as cr            # noqa: E402
import c_texts as ct             # noqa: E402
import lid                       # noqa: E402
import sensitivity_f_prime as fp # noqa: E402

SIGNATURE = HERE / "SIGNATURE.txt"
CORPUS_JSON = REPO_ROOT / "data/linear-a/corpus.json"
ORACC_LEVANT_DOCS = REPO_ROOT / "data/share-alike/oracc-levant/oracc_documents.jsonl"
UD_EGYPTIAN_DOCS = REPO_ROOT / "data/share-alike/ud-egyptian-pc/ud_sentences.jsonl"
DEFAULT_LEDGER = HERE / "runs" / "transfer-m-2026-12-21.json"

COMMON8 = ("D", "K", "M", "N", "P", "R", "S", "T")
C8_IDX = {c: i for i, c in enumerate(COMMON8)}
C8_SET = frozenset(COMMON8)
ALL_PERMS = np.array(list(itertools.permutations(range(8))), dtype=np.intp)
N_PERMS = len(ALL_PERMS)  # 40,320

Key = tuple[str, str]
Word = tuple[Key, ...]
LigItem = tuple[tuple[Key, ...], str, str]

_VOTIVE_CODES = ("Za", "Zb", "Zc", "Zd", "Ze", "Zf", "Zg")
_TOPONYM_TOKENS = ("I-DA", "JA-DI-KI-TU", "DI-KI-TE")


# ---------------------------------------------------------------------------
# PART 1: TAMBURINI M3 — EXACT 8! POSTERIOR TRANSFER (ANCHORS -> LIGATURES)
# ---------------------------------------------------------------------------

def _anchor_perm_ll_matrix(
    anchors: list[tuple[str, str]],
    synsets_by_concept: dict[str, dict[str, list[Word]]],
    lang: str,
    sign_table: dict,
    *,
    beta: float = 6.0,
) -> tuple[np.ndarray, dict[tuple[int, str], np.ndarray]]:
    """Compute exact (n_anchors, 40320) log-likelihoods for observed anchors and every unique concept."""
    obs_words = [ca.keys(aj._normalize_doublet(w), sign_table) for w, _ in anchors]
    uniq_concepts = sorted({c for _, c in anchors})
    concept_cache: dict[tuple[int, str], np.ndarray] = {}

    # Pre-score each (anchor_idx, concept) over all 40,320 COMMON8 permutations via exact active-consonant deduplication
    for i, w in enumerate(obs_words):
        active_c = sorted({c for c, _ in w if c in C8_SET})
        active_idx = [C8_IDX[c] for c in active_c]
        for concept in uniq_concepts:
            cands = (synsets_by_concept.get(concept) or {}).get(lang) or []
            if not cands:
                concept_cache[(i, concept)] = np.full(N_PERMS, -10.0, dtype=np.float64)
                continue
            if not active_idx:
                val = aj._score_one_anchor(w, cands, beta=beta)
                concept_cache[(i, concept)] = np.full(N_PERMS, val, dtype=np.float64)
                continue
            # Only len(active_idx) consonants matter -> at most P(8, k) unique scores (<= 336 for k <= 3)!
            memo: dict[tuple[int, ...], float] = {}
            arr = np.empty(N_PERMS, dtype=np.float64)
            # Extract columns for active_idx: shape (40320, k)
            sub_p = ALL_PERMS[:, active_idx]
            for pi_idx in range(N_PERMS):
                key_t = tuple(int(x) for x in sub_p[pi_idx])
                sc = memo.get(key_t)
                if sc is None:
                    mp = {active_c[j]: COMMON8[key_t[j]] for j in range(len(active_c))}
                    pw = tuple((mp.get(c, c), v) for c, v in w)
                    sc = aj._score_one_anchor(pw, cands, beta=beta)
                    memo[key_t] = sc
                arr[pi_idx] = sc
            concept_cache[(i, concept)] = arr

    obs_ll = np.zeros(N_PERMS, dtype=np.float64)
    for i, (_, concept) in enumerate(anchors):
        obs_ll += concept_cache[(i, concept)]
    return obs_ll, concept_cache


def _posterior_from_ll(ll_vec: np.ndarray) -> np.ndarray:
    mx = float(ll_vec.max())
    ex = np.exp(ll_vec - mx)
    return ex / float(ex.sum())


def _marginal_q_matrix(post: np.ndarray) -> np.ndarray:
    """Compute exact 8x8 doubly stochastic marginal matrix Q[c, c'] = sum_{pi: pi(c)=c'} P(pi)."""
    q = np.zeros((8, 8), dtype=np.float64)
    for c in range(8):
        q[c] = np.bincount(ALL_PERMS[:, c], weights=post, minlength=8)
    return q


def _ligature_1syl_weight_matrix(
    items: list[LigItem],
    tgt_lang: str,
    logp_1syl: dict,
) -> tuple[np.ndarray, float]:
    """Exact 8x8 matrix W[c, c'] = sum_{1-syl items with C=c} log P((c', v) | dom, tgt_lang), plus fixed non-C8 const."""
    w_mat = np.zeros((8, 8), dtype=np.float64)
    fixed_const = 0.0
    for ks, dom, _ in items:
        if len(ks) != 1:
            continue
        c, v = ks[0]
        if c not in C8_SET:
            fixed_const += logp_1syl[dom][tgt_lang][ks[0]]
            continue
        ci = C8_IDX[c]
        for cj, c_mapped in enumerate(COMMON8):
            w_mat[ci, cj] += logp_1syl[dom][tgt_lang][(c_mapped, v)]
    return w_mat, fixed_const


def _ligature_2syl_perm_vector(
    items: list[LigItem],
    tgt_lang: str,
    logp_2syl: dict,
    *,
    beta: float = 6.0,
) -> np.ndarray | None:
    """Exact (40320,) vector for any 2-syllable ligatures (e.g. SUS+SI+RE in FULL_36)."""
    two_items = [it for it in items if len(it[0]) == 2]
    if not two_items:
        return None
    vec = np.zeros(N_PERMS, dtype=np.float64)
    for ks, dom, _ in two_items:
        active_c = sorted({c for c, _ in ks if c in C8_SET})
        active_idx = [C8_IDX[c] for c in active_c]
        memo: dict[tuple[int, ...], float] = {}
        sub_p = ALL_PERMS[:, active_idx]
        for pi_idx in range(N_PERMS):
            key_t = tuple(int(x) for x in sub_p[pi_idx])
            sc = memo.get(key_t)
            if sc is None:
                mp = {active_c[j]: COMMON8[key_t[j]] for j in range(len(active_c))}
                pks = tuple((mp.get(c, c), v) for c, v in ks)
                sc, _ = fp.score_2syl_norm(pks, dom, tgt_lang, logp_2syl, beta=beta)
                memo[key_t] = sc
            vec[pi_idx] += sc
    return vec


def _transfer_gain_exact(
    post: np.ndarray,
    q_mat: np.ndarray,
    w_mat: np.ndarray,
    vec_2syl: np.ndarray | None = None,
) -> float:
    """Exact net transfer gain E_post[g(pi)] - E_unif[g(pi)]."""
    q_centered = q_mat - 0.125
    gain = float(np.sum(q_centered * w_mat))
    if vec_2syl is not None:
        gain += float(np.dot(post, vec_2syl) - float(vec_2syl.mean()))
    return gain


def _exact_left_right_exceedances(
    q_mat: np.ndarray,
    w_mat: np.ndarray,
    *,
    obs_gain: float,
) -> tuple[int, int]:
    """Exact left (tau o pi) and right (pi o tau) exceedance counts across all 8! = 40,320 maps (1-syl items)."""
    q_c = q_mat - 0.125
    # Left action: c' -> tau(c') => <Q_c, W[:, tau]>
    # Right action: c -> tau(c)  => <Q_c[tau, :], W>
    left_scores = np.empty(N_PERMS, dtype=np.float64)
    right_scores = np.empty(N_PERMS, dtype=np.float64)
    chunk = 8064
    for start in range(0, N_PERMS, chunk):
        P = ALL_PERMS[start:start + chunk]  # (C, 8)
        # W[:, P] has shape (8, C, 8)
        left_scores[start:start + chunk] = np.einsum("ij,icj->c", q_c, w_mat[:, P])
        # q_c[P, :] has shape (C, 8, 8)
        right_scores[start:start + chunk] = np.einsum("cij,ij->c", q_c[P, :], w_mat)
    left_ge = int(np.sum(left_scores >= obs_gain - 1e-12))
    right_ge = int(np.sum(right_scores >= obs_gain - 1e-12))
    return left_ge, right_ge


def _exact_left_right_with_2syl(
    post: np.ndarray,
    q_mat: np.ndarray,
    w_mat: np.ndarray,
    two_items: list[LigItem],
    tgt_lang: str,
    logp_2syl: dict,
    *,
    obs_gain: float,
    beta: float = 6.0,
) -> tuple[int, int]:
    """100% exact left & right exceedance counts when 2-syllable ligatures (all consonants in C8) are present."""
    q_c = q_mat - 0.125
    # Precompute 8x8 score table T2[c1', c2'] and 8x8 joint posterior M_pair[c1', c2'] for each 2-syl item
    pair_terms = []
    for ks, dom, _ in two_items:
        c1, v1 = ks[0]
        c2, v2 = ks[1]
        assert c1 in C8_SET and c2 in C8_SET and c1 != c2, (
            f"2-syl exact pair marginal requires distinct COMMON8 consonants, got {(c1, c2)}"
        )
        i1, i2 = C8_IDX[c1], C8_IDX[c2]
        t_mat = np.zeros((8, 8), dtype=np.float64)
        for a1 in range(8):
            for a2 in range(8):
                if a1 == a2:
                    continue
                pks = ((COMMON8[a1], v1), (COMMON8[a2], v2))
                sc, _ = fp.score_2syl_norm(pks, dom, tgt_lang, logp_2syl, beta=beta)
                t_mat[a1, a2] = sc
        # Uniform mean over all 8*7=56 ordered distinct pairs
        unif_mean = float(t_mat.sum() / 56.0)
        # Joint marginal J_post[a1, a2] = P(pi(i1)=a1, pi(i2)=a2)
        j_post = np.zeros((8, 8), dtype=np.float64)
        np.add.at(j_post, (ALL_PERMS[:, i1], ALL_PERMS[:, i2]), post)
        # For right action (pi o tau), (i1, i2) -> (tau(i1), tau(i2)), so precompute all 8x8 ordered pairs:
        j_all_pairs = np.zeros((8, 8, 8, 8), dtype=np.float64)
        for u in range(8):
            for v in range(8):
                if u == v:
                    continue
                np.add.at(j_all_pairs[u, v], (ALL_PERMS[:, u], ALL_PERMS[:, v]), post)
        pair_terms.append((i1, i2, t_mat, unif_mean, j_post, j_all_pairs))

    left_scores = np.empty(N_PERMS, dtype=np.float64)
    right_scores = np.empty(N_PERMS, dtype=np.float64)
    chunk = 8064
    for start in range(0, N_PERMS, chunk):
        P = ALL_PERMS[start:start + chunk]  # (C, 8)
        ls = np.einsum("ij,icj->c", q_c, w_mat[:, P])
        rs = np.einsum("cij,ij->c", q_c[P, :], w_mat)
        for i1, i2, t_mat, unif_mean, j_post, j_all_pairs in pair_terms:
            # Left action: (a1, a2) -> (tau(a1), tau(a2))
            tp = t_mat[P[:, :, None], P[:, None, :]]  # (C, 8, 8)
            ls = ls + np.einsum("ab,cab->c", j_post, tp) - unif_mean
            # Right action: (i1, i2) -> (tau(i1), tau(i2))
            jp = j_all_pairs[P[:, i1], P[:, i2]]  # (C, 8, 8)
            rs = rs + np.einsum("cab,ab->c", jp, t_mat) - unif_mean
        left_scores[start:start + chunk] = ls
        right_scores[start:start + chunk] = rs

    return int(np.sum(left_scores >= obs_gain - 1e-12)), int(np.sum(right_scores >= obs_gain - 1e-12))


def _conditional_domain_shuffle_p(
    q_mat: np.ndarray,
    items: list[LigItem],
    tgt_lang: str,
    logp_1syl: dict,
    *,
    obs_1syl_gain: float,
    n_draws: int = 50000,
    seed: int = 20261221,
) -> dict:
    """Conditional domain-assignment shuffle preserving domain multiplicities & forbidding duplicate (adjunct, domain)."""
    one_items = [it for it in items if len(it[0]) == 1]
    adj_keys = [it[0][0] for it in one_items]
    doms = [it[1] for it in one_items]
    if len(set(doms)) < 2:
        return {"p_dom": None, "n_draws": 0, "exceedances": 0}

    q_c = q_mat - 0.125
    # Precompute scalar gain contribution g[idx_item, dom] for each 1-syl item under each possible domain
    uniq_doms = sorted(set(doms))
    dom_to_i = {d: i for i, d in enumerate(uniq_doms)}
    dom_ids = [dom_to_i[d] for d in doms]
    gain_table = np.zeros((len(one_items), len(uniq_doms)), dtype=np.float64)
    for idx, (c, v) in enumerate(adj_keys):
        if c not in C8_SET:
            continue
        ci = C8_IDX[c]
        q_row = q_c[ci]
        for di, dname in enumerate(uniq_doms):
            vec = np.array([logp_1syl[dname][tgt_lang][(cm, v)] for cm in COMMON8], dtype=np.float64)
            gain_table[idx, di] = float(np.dot(q_row, vec))

    # Group item indices by adjunct key to quickly enforce no duplicate (adjunct, domain) pairs
    adj_ids = [adj_keys[i] for i in range(len(one_items))]
    rng = random.Random(seed)
    ge = 0
    valid = 0
    tries = 0
    max_tries = n_draws * 25
    perm_d = list(dom_ids)
    n_it = len(one_items)
    while valid < n_draws and tries < max_tries:
        tries += 1
        rng.shuffle(perm_d)
        # Reject duplicate (adjunct, domain) assignments (same constraint as exact conditional domain space)
        seen_ad: set[tuple[Key, int]] = set()
        dup = False
        for i in range(n_it):
            pair = (adj_ids[i], perm_d[i])
            if pair in seen_ad:
                dup = True
                break
            seen_ad.add(pair)
        if dup:
            continue
        valid += 1
        sc = 0.0
        for i in range(n_it):
            sc += float(gain_table[i, perm_d[i]])
        if sc >= obs_1syl_gain - 1e-12:
            ge += 1
    p_dom = (ge + 1) / (valid + 1) if valid else 1.0
    return {"p_dom": round(p_dom, 5), "n_draws": valid, "exceedances": ge}


def _training_concept_shuffle_p(
    anchors: list[tuple[str, str]],
    concept_cache: dict[tuple[int, str], np.ndarray],
    w_mat: np.ndarray,
    vec_2syl: np.ndarray | None,
    *,
    obs_gain: float,
    max_exact: int = 2000,
    n_mc: int = 2000,
    seed: int = 20261221,
) -> dict:
    """Mandatory training-concept refitting shuffle: permutes anchor concept labels and refits P(pi) each time."""
    concepts = [c for _, c in anchors]
    counts = collections.Counter(concepts)
    n_distinct = math.factorial(len(concepts))
    for cnt in counts.values():
        n_distinct //= math.factorial(cnt)

    if n_distinct <= max_exact:
        # Exact enumeration over all distinct multiset permutations (e.g. 210 for CLEAN_7, 336 for CLEAN_8)
        def _gen_multiset_perms(rem: dict[str, int], cur: list[str]):
            if not rem:
                yield tuple(cur)
                return
            for k in sorted(rem.keys()):
                nxt = dict(rem)
                if nxt[k] == 1:
                    del nxt[k]
                else:
                    nxt[k] -= 1
                cur.append(k)
                yield from _gen_multiset_perms(nxt, cur)
                cur.pop()

        assignments = list(_gen_multiset_perms(dict(counts), []))
        exact = True
    else:
        rng = random.Random(seed)
        assignments = [tuple(concepts)]
        for _ in range(n_mc):
            sh = list(concepts)
            rng.shuffle(sh)
            assignments.append(tuple(sh))
        exact = False

    ge = 0
    for assign in assignments:
        ll = np.zeros(N_PERMS, dtype=np.float64)
        for i, c in enumerate(assign):
            ll += concept_cache[(i, c)]
        post = _posterior_from_ll(ll)
        q_mat = _marginal_q_matrix(post)
        g = _transfer_gain_exact(post, q_mat, w_mat, vec_2syl)
        if g >= obs_gain - 1e-12:
            ge += 1
    p_train = ge / len(assignments)
    return {
        "p_train": round(p_train, 5),
        "exceedances": ge,
        "n_evaluated": len(assignments),
        "n_distinct_total": n_distinct,
        "exact": exact,
    }


def evaluate_transfer_pair(
    anchors: list[tuple[str, str]],
    lig_items: list[LigItem],
    src_lang: str,
    tgt_lang: str,
    synsets_by_concept: dict[str, dict[str, list[Word]]],
    logp_1syl: dict,
    logp_2syl: dict,
    sign_table: dict,
    *,
    beta: float = 6.0,
    n_dom_draws: int = 25000,
    seed: int = 20261221,
    run_train_shuffle: bool = True,
    anchor_cache: dict[tuple[tuple[tuple[str, str], ...], str], tuple[np.ndarray, dict[tuple[int, str], np.ndarray]]] | None = None,
) -> dict:
    """Evaluate one (source anchors, source lang) -> (target ligatures, target lang) transfer pair."""
    ck = (tuple(anchors), src_lang)
    obs_ll, concept_cache = (
        anchor_cache[ck]
        if (anchor_cache is not None and ck in anchor_cache)
        else _anchor_perm_ll_matrix(anchors, synsets_by_concept, src_lang, sign_table, beta=beta)
    )
    if anchor_cache is not None and ck not in anchor_cache:
        anchor_cache[ck] = (obs_ll, concept_cache)
    post = _posterior_from_ll(obs_ll)
    q_mat = _marginal_q_matrix(post)
    w_mat, fixed_const = _ligature_1syl_weight_matrix(lig_items, tgt_lang, logp_1syl)
    two_items = [it for it in lig_items if len(it[0]) == 2]
    vec_2syl = _ligature_2syl_perm_vector(lig_items, tgt_lang, logp_2syl, beta=beta)

    obs_gain_perm = _transfer_gain_exact(post, q_mat, w_mat, vec_2syl)
    obs_1syl_gain_perm = _transfer_gain_exact(post, q_mat, w_mat, None)
    # Full expected log-likelihood vs. Uniform-59 / Uniform-3481 random baseline
    n_syl_total = sum(len(ks) for ks, _, _ in lig_items)
    ll_unif59 = -n_syl_total * math.log(59.0)
    e_ll = float(np.sum(q_mat * w_mat)) + fixed_const + (float(np.dot(post, vec_2syl)) if vec_2syl is not None else 0.0)
    net_gain_unif59 = e_ll - ll_unif59

    if two_items:
        left_ge, right_ge = _exact_left_right_with_2syl(
            post, q_mat, w_mat, two_items, tgt_lang, logp_2syl, obs_gain=obs_gain_perm, beta=beta
        )
    else:
        left_ge, right_ge = _exact_left_right_exceedances(q_mat, w_mat, obs_gain=obs_gain_perm)

    dom_res = _conditional_domain_shuffle_p(
        q_mat, lig_items, tgt_lang, logp_1syl, obs_1syl_gain=obs_1syl_gain_perm, n_draws=n_dom_draws, seed=seed
    )
    out = {
        "src_lang": src_lang,
        "tgt_lang": tgt_lang,
        "n_anchors": len(anchors),
        "n_ligatures": len(lig_items),
        "net_gain_vs_unif59": round(net_gain_unif59, 4),
        "gain_vs_perm_mean": round(obs_gain_perm, 4),
        "left_exceedances": left_ge,
        "p_left": round(left_ge / N_PERMS, 6),
        "right_exceedances": right_ge,
        "p_right": round(right_ge / N_PERMS, 6),
        "p_dom": dom_res["p_dom"],
        "dom_draws": dom_res["n_draws"],
    }
    if run_train_shuffle:
        tr_res = _training_concept_shuffle_p(
            anchors, concept_cache, w_mat, vec_2syl, obs_gain=obs_gain_perm, seed=seed
        )
        out["train_concept_shuffle"] = tr_res
    return out


def _transfer_inputs(beta):
    tables, signs = cr.load_tables(), lid.sign_keys()
    sign_table = ca.load_signs()
    all_keys = sorted({k for k in sign_table.values() if isinstance(k, tuple) and len(k) == 2})

    # Reuse Test J's uncapped six-family open-dictionary synsets (HARDENED_CONCEPT_PATTERNS)
    preloaded = aj._iter_six_family_rows(tables, signs)
    syn_h, _ = aj.extract_six_family_synsets(
        tables, signs, max_per_concept=None, patterns=aj.HARDENED_CONCEPT_PATTERNS, preloaded_rows=preloaded
    )

    # Reuse Test F''s equal-capacity steelman ligatures
    synsets_f = json.loads(fp.SYNSETS_PATH.read_text(encoding="utf-8"))
    st_tables = fp.build_steelman_tables(synsets_f, tables)
    logp_1, _, logp_2 = fp.precompute_logp_tables(st_tables, all_keys, beta=beta, consonant_only=False)

    def _parse(raw_items: list[fp.Item]) -> list[LigItem]:
        return [(tuple(fp.parse_item_keys(adjs, sign_table)), dom, tok) for adjs, dom, tok in raw_items]

    lb_18 = _parse([([x["adjunct"]], x["domain"], x["ligature"]) for x in synsets_f["linear_b_calibration_gate"]["items"]])
    t0 = fp.TIER_0_BASE_10
    t1_all = fp.TIER_1_CORE4_STRICT
    t1_ultra = [x for x in t1_all if x[2] not in (fp.LB_OVERLAP_T1 | fp.DOTTED_T1 | fp.FRAC_HOMOGRAPH_T1)]
    t2_new = fp.TIER_2_CORE4_COMPOUND_NEW
    t3_all = fp.TIER_3_NEW_DOMAINS_DEDUP_10
    t3_zlb = [x for x in t3_all if x[2] not in fp.LB_OVERLAP_T3]
    ultra_29_raw = t0 + t1_ultra + t2_new + t3_zlb
    no_frac_strict_26_raw = [
        x for x in ultra_29_raw if x[2] not in (fp.FRAC_RIVAL_SALGARELLA | fp.CONTENTS_AMBIGUOUS_VESSEL)
    ]
    full_36_raw = t0 + t1_all + t2_new + t3_all

    ultra_29 = _parse(ultra_29_raw)
    no_frac_strict_26 = _parse(no_frac_strict_26_raw)
    full_36 = _parse(full_36_raw)

    return sign_table, syn_h, logp_1, logp_2, lb_18, ultra_29, no_frac_strict_26, full_36


def _prediction_panel(anchors, items, source, synsets, sign_table, logp, *, seed, draws):
    """Per-item posterior predictive gain for every target on the same grids and labelings."""
    if not items or any(len(ks) != 1 for ks, _, _ in items):
        raise ValueError("This comparison requires single-sign targets")
    keys = [ks[0] for ks, _, _ in items]
    domains = [d for _, d, _ in items]
    domain_names = sorted(set(domains))
    if len(set(zip(keys, domains))) != len(items) or len(domain_names) < 2:
        raise ValueError("Expected distinct predictions across multiple domains")
    if any(not synsets[c].get(source) for _, c in anchors):
        raise ValueError(f"Incomplete training coverage for {source}")
    ll, cache = _anchor_perm_ll_matrix(anchors, synsets, source, sign_table)
    q = _marginal_q_matrix(_posterior_from_ll(ll))
    langs = fp.LANGS_5
    # Dimensions: item, domain, target family, possible mapped consonant. Fixed signs
    # cancel against the uniform mapping but still enter the absolute predictive score.
    probs = np.array([[[[math.exp(logp[d][lang][(j if c in C8_SET else c, v)]) for j in COMMON8]
                        for lang in langs] for d in domain_names] for c, v in keys])
    pos = np.arange(len(items))
    ids = [domain_names.index(d) for d in domains]
    src = [C8_IDX.get(c, 0) for c, _ in keys]
    observed = probs[pos, ids]
    prior = observed.mean(axis=2)
    predictions = np.einsum("ij,ilj->il", q[src], observed)
    parts = np.log(predictions / prior)
    absolute = np.log(59 * predictions)

    def score_maps(maps):
        p = np.einsum("bij,ilj->bil", maps[:, src, :], observed)
        return np.log(p / prior).sum(axis=1)

    # A left composition permutes the output columns, a right one the input rows.
    # Taking inverses on the left visits the same complete group.
    left = score_maps(q.T[ALL_PERMS].transpose(0, 2, 1))
    right = score_maps(q[ALL_PERMS])
    if not all(np.allclose(x[0], parts.sum(axis=0), atol=1e-10, rtol=0) for x in (left, right)):
        raise ArithmeticError("Identity composition changed the observed scores")

    by_domain = np.log(np.einsum("ij,idlj->idl", q[src], probs) / probs.mean(axis=3))
    domain_scores = np.empty((draws, len(langs)))
    rng = random.Random(seed)
    valid = 0
    shuffled = ids.copy()
    for _ in range(draws * 25):
        rng.shuffle(shuffled)
        if len(set(zip(keys, shuffled))) != len(keys):
            continue
        domain_scores[valid] = by_domain[pos, shuffled].sum(axis=0)
        valid += 1
        if valid == draws:
            break
    if not draws or valid != draws:
        raise ValueError("Incomplete conditional domain sample")

    labels = [c for _, c in anchors]
    support = math.factorial(len(labels)) // math.prod(math.factorial(n) for n in collections.Counter(labels).values())
    exact = support <= 2000
    if exact:
        assignments = sorted(set(itertools.permutations(labels)))
    else:
        rng = random.Random(seed)
        assignments = []
        for _ in range(2000):
            sh = labels.copy()
            rng.shuffle(sh)
            assignments.append(sh)
    train_maps = []
    for assignment in assignments:
        perm_ll = sum(cache[i, c] for i, c in enumerate(assignment))
        train_maps.append(_marginal_q_matrix(_posterior_from_ll(perm_ll)))
    train = score_maps(np.array(train_maps))
    nulls = {"left": (left, True), "right": (right, True), "domain": (domain_scores, False), "train": (train, exact)}

    def evaluate(target):
        f = langs.index(target)

        def summarize(mask):
            gains = parts[mask].sum(axis=0)
            best = max((i for i in range(len(langs)) if i != f), key=gains.__getitem__)
            return {"n": int(mask.sum()), "gain": dict(zip(langs, gains.tolist())),
                    "absolute_gain": dict(zip(langs, absolute[mask].sum(axis=0).tolist())),
                    "best_rival": langs[best], "margin": float(gains[f] - gains[best])}

        out = summarize(np.ones(len(items), dtype=bool))
        out.update(source=source, target=target, nulls={}, train_support=support)
        for name, (scores, exhaustive) in nulls.items():
            if not np.isfinite(scores).all():
                raise ArithmeticError(f"Invalid {name} scores")
            ordered = np.sort(scores, axis=1)
            k = int(np.sum(ordered[:, -1] - ordered[:, -2] >= out["margin"] - 1e-12))
            n = len(scores)
            offset = 0 if exhaustive else 1
            out["nulls"][name] = {"exact": exhaustive, "performed": True, "exceedances": k,
                                  "trials": n, "seed": None if exhaustive else seed, "p": (k + offset) / (n + offset)}
        out["p"] = max(row["p"] for row in out["nulls"].values())
        out["nominal"] = (out["margin"] > 0 and out["gain"][target] > 0
                          and out["absolute_gain"][target] > 0 and out["p"] < 0.05)
        out["drop"] = {dom: summarize(np.array(domains) != dom) for dom in domain_names}
        out["keeps_lead"] = all(row["margin"] > 0 for row in out["drop"].values())
        if anchors == aj.LA_VESSEL_CLEAN_7:
            base = {(tuple(fp.parse_item_keys(ks, sign_table)), d) for ks, d, _ in fp.TIER_0_BASE_10}
            fresh = np.array([(ks, d) not in base for ks, d, _ in items])
            if int(fresh.sum()) != 19:
                raise ValueError("The disjoint additions changed")
            out["additions_only"] = summarize(fresh)
        return out

    return evaluate


def prediction_report(*, calibration_only=False):
    """Retrospective comparison. Preserve the original M ledger and the suite correction."""
    import multiple_testing as mt

    if not calibration_only and not SIGNATURE.is_file():
        raise ValueError("Missing signature for Linear A")
    st, syn, lp, _, lb, ultra, _, _ = _transfer_inputs(6.0)

    def panel(anchors, items, source):
        return _prediction_panel(anchors, items, source, syn, st, lp, seed=20261221, draws=25000)

    greek = panel(aj.LB_VESSEL_EXT9, lb, "greek")
    controls = {"greek_to_greek": greek("greek"), "greek_to_semitic": greek("semitic"),
                "ba_sem_to_semitic": panel(aj.LB_VESSEL_EXT9, lb, "ba_sem_admin")("semitic")}
    calibrated = (controls["greek_to_greek"]["nominal"] and not controls["greek_to_semitic"]["nominal"]
                  and not controls["ba_sem_to_semitic"]["nominal"])
    inputs = [Path(__file__), Path(aj.__file__), Path(fp.__file__), HERE / "anchors_d.py",
              HERE / "multiple_testing.py", HERE / "render/c_align.py", HERE / "render/c_render.py",
              HERE / "render/series.json", HERE / "render/series-a5-proposed.json",
              HERE / "render/signs-a5-proposed.json", fp.SYNSETS_PATH, aj.LSJ_GLOSSES, aj.BA_SEMITIC_LEX]
    out = {"mode": "retrospective", "promotion_allowed": False, "beta": 6.0, "targets": fp.LANGS_5,
           "control": controls, "calibrated": calibrated}
    if not calibration_only:
        # The Linear A data were already exposed. Keep failed controls visible and
        # never allow an uncalibrated result to qualify even as a diagnostic pass.
        inputs.extend([SIGNATURE, aj.CONTACT_DIR / "akkadian_lexicon.jsonl", mt.ABCD_LEDGER,
                       mt.J_HARDENED_LEDGER, mt.KL_LEDGER, mt.M_LEDGER])
        a = panel(aj.LA_VESSEL_CLEAN_7, ultra, "akkadian")("semitic")
        out["linear_a"] = {"akkadian": a, "ba_sem_admin": panel(aj.LA_VESSEL_CLEAN_7, ultra, "ba_sem_admin")("semitic")}
        family = mt.across_tests()
        if list(family) != list("ABCDEFHIJKM"):
            raise ValueError("Suite membership changed")
        ps = [a["p"] if key == "M" else value[0] for key, value in family.items()]
        j = list(family).index("M")
        m = len(ps)
        strict = all(20 * m * (t["exceedances"] + int(not t["exact"])) < t["trials"] + int(not t["exact"])
                     for t in a["nulls"].values())
        out["suite_sensitivity"] = {"members": list(family), "m": m, "registered": False, "historical_p": family["M"][0],
                                    "bh": mt.q_values(ps)[j], "by": mt.q_values(ps, dependent=True)[j],
                                    "below_bonferroni_05": strict,
                                    "robust": calibrated and a["nominal"] and a["keeps_lead"] and strict}
    out["input_sha256"] = {str(p.relative_to(REPO_ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                           for p in inputs}
    return out


def run_m3_transfer(
    *,
    beta: float = 6.0,
    n_dom_draws: int = 25000,
    seed: int = 20261221,
    include_linear_a: bool = True,
) -> dict:
    """Run the complete prospectively specified M3 transfer battery (LB calibration + LA tiers + LODO)."""
    sign_table, syn_h, logp_1, logp_2, lb_18, ultra_29, no_frac_strict_26, full_36 = _transfer_inputs(beta)
    anchor_cache: dict[tuple[tuple[tuple[str, str], ...], str], tuple[np.ndarray, dict[tuple[int, str], np.ndarray]]] = {}
    lb_cal = {
        "greek_to_greek": evaluate_transfer_pair(
            aj.LB_VESSEL_EXT9, lb_18, "greek", "greek", syn_h, logp_1, logp_2, sign_table,
            beta=beta, n_dom_draws=n_dom_draws, seed=seed, anchor_cache=anchor_cache,
        ),
        "greek_to_semitic_specificity_check": evaluate_transfer_pair(
            aj.LB_VESSEL_EXT9, lb_18, "greek", "semitic", syn_h, logp_1, logp_2, sign_table,
            beta=beta, n_dom_draws=n_dom_draws, seed=seed, anchor_cache=anchor_cache,
        ),
        "ba_sem_to_semitic_negative": evaluate_transfer_pair(
            aj.LB_VESSEL_EXT9, lb_18, "ba_sem_admin", "semitic", syn_h, logp_1, logp_2, sign_table,
            beta=beta, n_dom_draws=n_dom_draws, seed=seed, anchor_cache=anchor_cache,
        ),
    }

    out: dict = {
        "mode": "m3_conditional_posterior_transfer",
        "evidentiary_status": "Conditional supporting evidence (overlaps Tests J and F'')",
        "beta": beta,
        "exact_common8_perms": N_PERMS,
        "calibration_linear_b": lb_cal,
    }

    if include_linear_a:
        la_primary: dict = {}
        for key_name, src_l, tgt_l, anc_tier, lig_tier in (
            ("ba_sem_to_semitic_clean7_ultra29", "ba_sem_admin", "semitic", aj.LA_VESSEL_CLEAN_7, ultra_29),
            ("akkadian_to_semitic_clean7_ultra29", "akkadian", "semitic", aj.LA_VESSEL_CLEAN_7, ultra_29),
            ("ba_sem_to_semitic_clean7_strict26", "ba_sem_admin", "semitic", aj.LA_VESSEL_CLEAN_7, no_frac_strict_26),
            ("akkadian_to_semitic_clean7_strict26", "akkadian", "semitic", aj.LA_VESSEL_CLEAN_7, no_frac_strict_26),
            ("ba_sem_to_semitic_clean8_ultra29", "ba_sem_admin", "semitic", aj.LA_VESSEL_CLEAN_8, ultra_29),
            ("akkadian_to_semitic_clean8_ultra29", "akkadian", "semitic", aj.LA_VESSEL_CLEAN_8, ultra_29),
            ("ba_sem_to_semitic_clean7_full36", "ba_sem_admin", "semitic", aj.LA_VESSEL_CLEAN_7, full_36),
            ("greek_to_greek_clean7_ultra29", "greek", "greek", aj.LA_VESSEL_CLEAN_7, ultra_29),
            ("anatolian_to_anatolian_clean7_ultra29", "anatolian", "anatolian", aj.LA_VESSEL_CLEAN_7, ultra_29),
            ("hurrian_to_hurrian_clean7_ultra29", "hurrian", "hurrian", aj.LA_VESSEL_CLEAN_7, ultra_29),
        ):
            la_primary[key_name] = evaluate_transfer_pair(
                anc_tier, lig_tier, src_l, tgt_l, syn_h, logp_1, logp_2, sign_table,
                beta=beta, n_dom_draws=n_dom_draws, seed=seed, anchor_cache=anchor_cache,
            )

        # Mandatory Leave-One-Domain-Out (LODO) on CLEAN_7 -> ULTRA_29 (surfaces OIL dependence transparently)
        lodo: dict = {}
        for drop_dom in sorted({d for _, d, _ in ultra_29}):
            sub_ligs = [it for it in ultra_29 if it[1] != drop_dom]
            lodo[f"drop_{drop_dom}"] = {
                "ba_sem_admin": evaluate_transfer_pair(
                    aj.LA_VESSEL_CLEAN_7, sub_ligs, "ba_sem_admin", "semitic", syn_h, logp_1, logp_2, sign_table,
                    beta=beta, n_dom_draws=n_dom_draws, seed=seed, run_train_shuffle=False, anchor_cache=anchor_cache,
                ),
                "akkadian": evaluate_transfer_pair(
                    aj.LA_VESSEL_CLEAN_7, sub_ligs, "akkadian", "semitic", syn_h, logp_1, logp_2, sign_table,
                    beta=beta, n_dom_draws=n_dom_draws, seed=seed, run_train_shuffle=False, anchor_cache=anchor_cache,
                ),
            }
        out["linear_a_transfer"] = la_primary
        out["linear_a_lodo_clean7_ultra29"] = lodo
    return out


# ---------------------------------------------------------------------------
# PART 2: DICTIONARY-FREE RESIDUALIZED EXACT 40,320 QAP (EXPLORATORY COMPANION)
# ---------------------------------------------------------------------------

def _load_oracc_levant_words(tables: cr.Tables, signs: set, conv: str) -> list[tuple[str, list[Word]]]:
    docs: dict[str, list[Word]] = collections.OrderedDict()
    with open(ORACC_LEVANT_DOCS, encoding="utf-8") as fh:
        for line in fh:
            row = json.loads(line)
            did = str(row.get("canonical_id") or row.get("id"))
            ws: list[Word] = []
            for tok in row.get("tokens") or []:
                lang = str(tok.get("lang") or "")
                if not (lang.startswith("akk") or lang in ("qca", "uga")):
                    continue
                if tok.get("damaged") or not tok.get("norm"):
                    continue
                segs = lid.norm_segments(tok["norm"])
                if not segs:
                    continue
                w = cr.word(segs, "akkadian", tables, conv)
                w = lid.glide(w, signs) if w else None
                if w and lid.valid(w, signs):
                    ws.append(w)
            if ws:
                docs[did] = ws
    return list(docs.items())


def _load_ud_egyptian_words(tables: cr.Tables, signs: set, conv: str) -> list[tuple[str, list[Word]]]:
    docs: dict[str, list[Word]] = collections.OrderedDict()
    with open(UD_EGYPTIAN_DOCS, encoding="utf-8") as fh:
        for line in fh:
            row = json.loads(line)
            meta = row.get("metadata") or {}
            did = f"{meta.get('title') or 'ud'}:{meta.get('spell') or row.get('sent_id')}"
            ws: list[Word] = []
            for tok in row.get("tokens") or []:
                lem = tok.get("lemma") or tok.get("form") or ""
                s = lem.replace("ꞽ", "j").replace("č̣", "ḏ").replace("č", "ṯ").replace("ś", "s").replace("ṭ", "d")
                segs = ct.egyptian_segments(s)
                if not segs:
                    continue
                w = cr.word(segs, "egyptian", tables, conv)
                w = lid.glide(w, signs) if w else None
                if w and lid.valid(w, signs):
                    ws.append(w)
            if ws:
                docs.setdefault(did, []).extend(ws)
    return list(docs.items())


def extract_c8_pmi_matrices(words: list[Word], *, smooth: float = 0.5) -> tuple[np.ndarray, np.ndarray]:
    """Build (8x8 adjacent-skeleton COMMON8 PMI, 2x8 BOS/EOS word-boundary log-odds) matrices."""
    m = np.full((8, 8), smooth, dtype=np.float64)
    b = np.full((2, 8), smooth, dtype=np.float64)
    uni = np.full(8, smooth, dtype=np.float64)
    for w in words:
        cs = [c for c, _ in w if c != ""]
        for c in cs:
            if c in C8_SET:
                uni[C8_IDX[c]] += 1.0
        if cs:
            if cs[0] in C8_SET:
                b[0, C8_IDX[cs[0]]] += 1.0
            if cs[-1] in C8_SET:
                b[1, C8_IDX[cs[-1]]] += 1.0
        for c1, c2 in zip(cs, cs[1:]):
            if c1 in C8_SET and c2 in C8_SET:
                m[C8_IDX[c1], C8_IDX[c2]] += 1.0
    p_ij = m / m.sum()
    pmi = np.log(p_ij / (p_ij.sum(axis=1, keepdims=True) * p_ij.sum(axis=0, keepdims=True)))
    p_uni = uni / uni.sum()
    bpmi = np.vstack([np.log((b[0] / b[0].sum()) / p_uni), np.log((b[1] / b[1].sum()) / p_uni)])
    return pmi, bpmi


def eval_qap_perm_then_res(
    a_pmi: np.ndarray,
    a_bnd: np.ndarray,
    ref_mats: dict[str, tuple[np.ndarray, np.ndarray]],
    *,
    bnd_weight: float = 0.50,
) -> dict:
    """100% permutation-equivariant permute-then-residualize exact 8! = 40,320 QAP evaluation."""
    fams = sorted(ref_mats.keys())
    n_f = len(fams)

    def _prep_mat(x: np.ndarray) -> np.ndarray:
        sd = float(x.std())
        return ((x - float(x.mean())) / (sd if sd > 1e-12 else 1.0)) / 8.0

    def _prep_bnd(v: np.ndarray) -> np.ndarray:
        out = np.zeros_like(v)
        for row in range(2):
            sd = float(v[row].std())
            out[row] = (v[row] - float(v[row].mean())) / (sd if sd > 1e-12 else 1.0)
        return out / 4.0

    rm_raw = np.stack([_prep_mat(ref_mats[f][0]) for f in fams], axis=0)
    rb_raw = np.stack([_prep_bnd(ref_mats[f][1]) for f in fams], axis=0)
    mean_m = rm_raw.mean(axis=0)
    mean_b = rb_raw.mean(axis=0)

    rm = rm_raw - mean_m[None, :, :]
    rb = rb_raw - mean_b[None, :, :]
    for i in range(n_f):
        nm, nb = float(np.linalg.norm(rm[i])), float(np.linalg.norm(rb[i]))
        if nm > 1e-12:
            rm[i] /= nm
        if nb > 1e-12:
            rb[i] /= nb

    am = _prep_mat(a_pmi)
    ab = _prep_bnd(a_bnd)
    rm_flat = rm.reshape(n_f, 64)
    mean_m_flat = mean_m.ravel()

    scores = np.empty((n_f, N_PERMS), dtype=np.float64)
    chunk = 8064
    for start in range(0, N_PERMS, chunk):
        P = ALL_PERMS[start:start + chunk]
        ap = am[P[:, :, None], P[:, None, :]].reshape(-1, 64) - mean_m_flat[None, :]
        norms_m = np.linalg.norm(ap, axis=1, keepdims=True)
        ap /= np.where(norms_m > 1e-12, norms_m, 1.0)
        sm = rm_flat @ ap.T

        abp = ab[:, P] - mean_b[:, None, :]
        norms_b = np.sqrt(np.sum(abp * abp, axis=(0, 2), keepdims=True))
        abp /= np.where(norms_b > 1e-12, norms_b, 1.0)
        sb = np.einsum("frk,rck->fc", rb, abp)

        scores[:, start:start + chunk] = (1.0 - bnd_weight) * sm + bnd_weight * sb

    id_scores = scores[:, 0]
    winner_i = int(np.argmax(id_scores))
    winner = fams[winner_i]

    max1 = np.max(scores, axis=0)
    argmax1 = np.argmax(scores, axis=0)
    masked = scores.copy()
    masked[argmax1, np.arange(N_PERMS)] = -1e9
    max_margin_pi = max1 - np.max(masked, axis=0)

    out_fams: dict[str, dict] = {}
    for i, f in enumerate(fams):
        sc_f = scores[i]
        rivals = np.delete(scores, i, axis=0)
        margin_pi = sc_f - rivals.max(axis=0)
        id_s = float(sc_f[0])
        id_m = float(margin_pi[0])
        out_fams[f] = {
            "r": round(id_s, 4),
            "margin": round(id_m, 4),
            "p_single": round(float(np.sum(sc_f >= id_s - 1e-12)) / N_PERMS, 5),
            "p_margin": round(float(np.sum(margin_pi >= id_m - 1e-12)) / N_PERMS, 5),
            "p_max_margin": round(float(np.sum(max_margin_pi >= id_m - 1e-12)) / N_PERMS, 5)
            if i == winner_i
            else 1.0,
        }
    return {"winner": winner, "n_perms": N_PERMS, "families": out_fams}


def _load_la_qap_slices() -> dict[str, list[Word]]:
    corp = json.loads(CORPUS_JSON.read_text(encoding="utf-8"))
    sign_table = ca.load_signs()
    valid_signs = {k for k in sign_table.values() if isinstance(k, tuple)}
    slices: dict[str, set[Word]] = {
        "LA_ALL_505": set(),
        "LA_HT": set(),
        "LA_NON_HT": set(),
        "LA_VOT_116": set(),
        "LA_VOT_NOTOPO": set(),
    }
    for doc_id, rec in sorted(corp.items()):
        is_ht = doc_id.startswith("HT")
        is_vot = any(code in doc_id for code in _VOTIVE_CODES)
        for tok in rec.get("transliteratedWords") or []:
            if not isinstance(tok, str) or any(ch in tok for ch in "[]?+/\\· "):
                continue
            w = ca.keys(tok, sign_table)
            if not (w and lid.valid(w, valid_signs)):
                continue
            slices["LA_ALL_505"].add(w)
            slices["LA_HT" if is_ht else "LA_NON_HT"].add(w)
            if is_vot:
                slices["LA_VOT_116"].add(w)
                if not any(tp in tok for tp in _TOPONYM_TOKENS):
                    slices["LA_VOT_NOTOPO"].add(w)
    return {k: sorted(v) for k, v in slices.items()}


def run_qap_companion(*, bnd_weight: float = 0.50, include_linear_a: bool = True) -> dict:
    """Run dictionary-free perm_then_res exact 40,320 QAP across omission and plene."""
    tables, signs = cr.load_tables(), lid.sign_keys()
    lb_docs, _ = lid.linear_b_docs(signs)
    lb_types = sorted({w for _, ws in lb_docs for w in ws})
    diod_docs, _ = lid.diodorus_docs(signs)
    raw_seg = {
        k: lid.segment_docs(k)
        for k in ("akkadian", "ugaritic", "hittite", "luwian", "hurrian", "hattic", "sumerian")
    }
    la_slices = _load_la_qap_slices() if include_linear_a else {}

    by_conv: dict[str, dict] = {}
    for conv in ("omission", "plene"):
        written = {k: lid.written_docs(v, k, conv, tables, signs)[0] for k, v in raw_seg.items()}
        lev_docs = _load_oracc_levant_words(tables, signs, conv)
        egy_docs = _load_ud_egyptian_words(tables, signs, conv)

        def _train_types(docs: list[tuple[str, list[Word]]]) -> list[Word]:
            tr = lid.select(docs, "train") or docs
            return sorted({w for _, ws in tr for w in ws})

        ref_tr = {
            "ba_semitic": _train_types(written["akkadian"] + written["ugaritic"] + lev_docs),
            "greek": _train_types(diod_docs),
            "anatolian": _train_types(written["hittite"] + written["luwian"]),
            "hurrian": _train_types(written["hurrian"]),
            "hattic": _train_types(written["hattic"]),
            "sumerian": _train_types(written["sumerian"]),
            "egyptian": _train_types(egy_docs),
        }
        ref_mats = {k: extract_c8_pmi_matrices(ws) for k, ws in ref_tr.items()}

        res_c: dict[str, dict] = {}
        tm_lb, tb_lb = extract_c8_pmi_matrices(lb_types)
        res_c["LINEAR_B"] = eval_qap_perm_then_res(tm_lb, tb_lb, ref_mats, bnd_weight=bnd_weight)
        for sname, swords in la_slices.items():
            tm, tb = extract_c8_pmi_matrices(swords)
            res_c[sname] = eval_qap_perm_then_res(tm, tb, ref_mats, bnd_weight=bnd_weight)
        by_conv[conv] = res_c

    return {
        "mode": "dictionary_free_qap_perm_then_res",
        "evidentiary_status": "Exploratory diagnostic (zero dictionaries, zero anchors)",
        "bnd_weight": bnd_weight,
        "exact_common8_perms": N_PERMS,
        "conventions": by_conv,
    }


def _strip_timing(obj: dict) -> dict:
    return {k: v for k, v in obj.items() if k != "seconds"}


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Test M: Cross-Domain Posterior Transfer (M3) & Dictionary-Free Residualized QAP."
    )
    ap.add_argument("--beta", type=float, default=6.0)
    ap.add_argument("--n-dom-draws", type=int, default=25000)
    ap.add_argument("--seed", type=int, default=20261221)
    ap.add_argument("--margins", action="store_true", help="Print posterior predictive margins within M")
    ap.add_argument("--calibration-only", action="store_true", help="With --margins, score only Linear B")
    ap.add_argument("--qap", action="store_true", help="Run dictionary-free residualized exact 40,320 QAP companion")
    ap.add_argument("--all", action="store_true", help="Run both M3 transfer and QAP companion")
    ap.add_argument("--write-ledger", type=Path, default=None, help="Write deterministic JSON ledger to path")
    ap.add_argument("--check", type=Path, default=None, help="Verify bit-for-bit parity against a pinned JSON ledger")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    if args.calibration_only and not args.margins:
        ap.error("--calibration-only requires --margins")
    if args.margins:
        if (args.qap or args.all or args.check or args.write_ledger
                or (args.beta, args.seed, args.n_dom_draws) != (6.0, 20261221, 25000)):
            ap.error("--margins uses fixed settings and writes only to stdout")
        print(json.dumps(prediction_report(calibration_only=args.calibration_only), indent=2, allow_nan=False))
        return 0

    t0 = time.time()
    include_la = SIGNATURE.exists()
    out: dict = {"seed": args.seed, "signature_present": include_la}

    run_m3 = (not args.qap) or args.all or (args.check is not None) or (args.write_ledger is not None)
    run_qap = args.qap or args.all or (args.check is not None) or (args.write_ledger is not None)

    if run_m3:
        out["m3_transfer"] = run_m3_transfer(
            beta=args.beta, n_dom_draws=args.n_dom_draws, seed=args.seed, include_linear_a=include_la
        )
    if run_qap:
        out["qap_companion"] = run_qap_companion(bnd_weight=0.50, include_linear_a=include_la)
    out["seconds"] = round(time.time() - t0, 2)

    if args.write_ledger is not None:
        args.write_ledger.parent.mkdir(parents=True, exist_ok=True)
        payload = json.dumps(_strip_timing(out), indent=2) + "\n"
        args.write_ledger.write_text(payload, encoding="utf-8")
        sha = hashlib.sha256(payload.encode("utf-8")).hexdigest()
        print(f"Wrote {args.write_ledger} (sha256={sha}, {out['seconds']}s)")
        return 0

    if args.check is not None:
        expected = json.loads(args.check.read_text(encoding="utf-8"))
        actual = _strip_timing(out)
        if actual != expected:
            print(f"MISMATCH against {args.check}", file=sys.stderr)
            return 1
        print(f"OK: byte-for-byte parity with {args.check} ({out['seconds']}s)")
        return 0

    if args.json:
        print(json.dumps(out, indent=2))
        return 0

    if "m3_transfer" in out:
        m3 = out["m3_transfer"]
        print(f"=== Test M (M3): Cross-Domain Posterior Transfer (exact COMMON8={N_PERMS}, beta={args.beta}) ===")
        print("  [Linear B Calibration: LB_VESSEL_EXT9 -> LB_18]")
        for k, v in m3["calibration_linear_b"].items():
            tr = v["train_concept_shuffle"]
            print(
                f"    {k:<36} gain={v['gain_vs_perm_mean']:+.3f} pL={v['p_left']:.5f}({v['left_exceedances']}) "
                f"pR={v['p_right']:.5f}({v['right_exceedances']}) p_dom={v['p_dom']:.5f} "
                f"p_train={tr['p_train']:.5f}({tr['exceedances']}/{tr['n_evaluated']})"
            )
        if "linear_a_transfer" in m3:
            print("  [Linear A Transfer]")
            for k, v in m3["linear_a_transfer"].items():
                tr = v["train_concept_shuffle"]
                print(
                    f"    {k:<38} gain={v['gain_vs_perm_mean']:+.3f} pL={v['p_left']:.5f}({v['left_exceedances']}) "
                    f"pR={v['p_right']:.5f}({v['right_exceedances']}) p_dom={v['p_dom']:.5f} "
                    f"p_train={tr['p_train']:.5f}({tr['exceedances']}/{tr['n_evaluated']})"
                )
            print("  [Linear A LODO (CLEAN_7 -> ULTRA_29)]")
            for dk, dv in m3["linear_a_lodo_clean7_ultra29"].items():
                ba, ak = dv["ba_sem_admin"], dv["akkadian"]
                print(
                    f"    {dk:<16} BA_Sem gain={ba['gain_vs_perm_mean']:+.3f} p_dom={ba['p_dom']:.5f} | "
                    f"Akk gain={ak['gain_vs_perm_mean']:+.3f} p_dom={ak['p_dom']:.5f}"
                )
    if "qap_companion" in out:
        qp = out["qap_companion"]
        print(f"\n=== Test M (--qap): Dictionary-Free Residualized Exact {N_PERMS} QAP (perm_then_res, w={qp['bnd_weight']}) ===")
        for conv, block in qp["conventions"].items():
            print(f"  [{conv.upper()}]")
            for sname, res in block.items():
                w = res["winner"]
                wf = res["families"][w]
                sf = res["families"]["ba_semitic"]
                print(
                    f"    {sname:<14} WIN={w:<10} r={wf['r']:+.3f} M={wf['margin']:+.3f} "
                    f"pM={wf['p_margin']:.5f} pMaxM={wf['p_max_margin']:.5f} | sem pM={sf['p_margin']:.5f}"
                )
    print(f"\nElapsed: {out['seconds']}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
