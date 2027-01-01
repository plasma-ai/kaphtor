"""Test I: Unsupervised Bound-Affix Morphology & Corpus-Coverage Kernel.

Extracts strict one-sided bound affixes from distinct word types (single-sign affixes on
len(stem) >= 2; two-sign affixes strictly on len(stem) >= 3; plus len(stem) >= 3 single-sided
alternations) and scores five Bronze Age language families (Greek [inflected Diodorus],
Bronze Age Semitic [ORACC OB/SB Akkadian + Ugaritic + ORACC Levant MB], Anatolian [TLHdig],
Hurrian [TLHdig], and Hattic [TLHdig]) with Latin held out as an out-of-set negative control.

Uses cuneiform-safe three-vowel projection (V3: e->i, o->u) under both COMMON8 x V3 (c8_v3)
and 12-series x V3 (c12_v3), sample-size-invariant proportional Dirichlet smoothing (lam=0.05),
and batch permutation Z-standardization under joint S_C x S_3 alphabet relabeling with an FWER
dual gate (p_margin <= 0.05 and p_top <= 0.05).

Evaluates Linear A across both strict-Linear-B undamaged types (n=505) and all undamaged
multi-sign types with opaque Linear A-only stem signs (n=710, requiring agreed core Linear B
values strictly on the extracted prefix/suffix edge sign), plus GORILA administrative vs.
votive (Za-Zg) register splits.

Attribution: di Mino
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import math
import random
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "render"))
import c_align as a          # noqa: E402
import c_render as r         # noqa: E402
import kaphtor_kernel as kk  # noqa: E402
import lid                   # noqa: E402
import pilot                 # noqa: E402

CONSONANT_SERIES = ("D", "J", "K", "M", "N", "P", "Q", "R", "S", "T", "W", "Z")
CSET = set(CONSONANT_SERIES)
COMMON8 = ("D", "K", "M", "N", "P", "R", "S", "T")
C8_SET = frozenset(COMMON8)
V3 = ("a", "i", "u")
V3_MAP = {"a": "a", "e": "i", "i": "i", "o": "u", "u": "u"}

SIGNATURE = HERE / "SIGNATURE.txt"
CORPUS_JSON = HERE.parents[1] / "data/linear-a/corpus.json"
ORACC_LEVANT_DOCS = HERE.parents[1] / "data/share-alike/oracc-levant/oracc_documents.jsonl"

_LOGOGRAMS = frozenset({
    "GRA", "VIN", "OLE", "FIC", "OLIV", "VIR", "MUL", "OVIS", "BOS",
    "SUS", "CAP", "TELA", "AES", "CYP", "FAR", "HORD", "AROM", "LANA",
})
_VOTIVE_CODES = ("Za", "Zb", "Zc", "Zd", "Ze", "Zf", "Zg")

Key = tuple[str, str]


def _proj_v3_key(k: Key, alphabet_mode: str) -> Key | None:
    """Project a CV key onto cuneiform-safe V3; omit non-COMMON8 consonants in c8_v3."""
    c, v = k
    v3 = V3_MAP[v]
    if alphabet_mode == "c8_v3":
        if c and c not in C8_SET:
            return None
        return (c, v3)
    return (c, v3)


def extract_affixes_v3(words: list[tuple], alphabet_mode: str = "c8_v3") -> dict:
    """Extract strict one-sided bound affixes projected onto cuneiform-safe V3.

    - Single-sign affix (alen=1): requires len(stem) >= 2.
    - Two-sign affix (alen=2): requires len(stem) >= 3 (prevents 2-sign slicing of 4-sign words).
    - Single-sided 1-sign alternations on shared len(stem) >= 3 stems.
    - Under c8_v3, non-COMMON8 consonant signs {J, W, Q, Z} are omitted (never merged into bare vowels).
    """
    types = sorted(set(w for w in words if len(w) >= 2))
    type_set = set(types)
    pre_keys: list[Key] = []
    suf_keys: list[Key] = []
    n_pre_masked = 0
    n_suf_masked = 0
    seen_pairs: set[tuple[tuple, tuple]] = set()

    def _add_pre(raw_k: Key) -> None:
        nonlocal n_pre_masked
        pk = _proj_v3_key(raw_k, alphabet_mode)
        if pk is not None:
            pre_keys.append(pk)
        else:
            n_pre_masked += 1

    def _add_suf(raw_k: Key) -> None:
        nonlocal n_suf_masked
        pk = _proj_v3_key(raw_k, alphabet_mode)
        if pk is not None:
            suf_keys.append(pk)
        else:
            n_suf_masked += 1

    for w in types:
        lw = len(w)
        for alen in (1, 2):
            min_stem = 2 if alen == 1 else 3
            if lw - alen < min_stem:
                continue
            stem_p = w[alen:]
            if stem_p in type_set and (stem_p, w) not in seen_pairs:
                seen_pairs.add((stem_p, w))
                _add_pre(w[0])
            stem_s = w[:-alen]
            if stem_s in type_set and (stem_s, w) not in seen_pairs:
                seen_pairs.add((stem_s, w))
                _add_suf(w[-1])

    by_tail3: dict[tuple, list[tuple]] = collections.defaultdict(list)
    by_head3: dict[tuple, list[tuple]] = collections.defaultdict(list)
    for w in types:
        if len(w) >= 4:
            by_tail3[w[1:]].append(w)
            by_head3[w[:-1]].append(w)
    for grp in by_tail3.values():
        if 2 <= len(grp) <= 8:
            for i in range(len(grp)):
                for j in range(i + 1, len(grp)):
                    if (grp[i], grp[j]) not in seen_pairs:
                        seen_pairs.add((grp[i], grp[j]))
                        _add_pre(grp[i][0])
                        _add_pre(grp[j][0])
    for grp in by_head3.values():
        if 2 <= len(grp) <= 8:
            for i in range(len(grp)):
                for j in range(i + 1, len(grp)):
                    if (grp[i], grp[j]) not in seen_pairs:
                        seen_pairs.add((grp[i], grp[j]))
                        _add_suf(grp[i][-1])
                        _add_suf(grp[j][-1])

    tok_counts = collections.Counter(w for w in words if len(w) >= 2)
    n_hapax = sum(1 for c in tok_counts.values() if c == 1)
    return {
        "n_tokens": sum(tok_counts.values()),
        "n_types": len(types),
        "n_hapax": n_hapax,
        "hapax_rate": round(n_hapax / len(types), 4) if types else 0.0,
        "n_distinct_relations": len(seen_pairs),
        "n_pre": len(pre_keys),
        "n_suf": len(suf_keys),
        "n_pre_masked": n_pre_masked,
        "n_suf_masked": n_suf_masked,
        "pre_rate": len(pre_keys) / (len(pre_keys) + len(suf_keys)) if (pre_keys or suf_keys) else 0.0,
        "pre_counts": dict(collections.Counter(pre_keys)),
        "suf_counts": dict(collections.Counter(suf_keys)),
    }


def extract_triliteral_vowel_alternations(words: list[tuple]) -> dict:
    """Diagnostic: strict 3-sign equal-length final-vowel alternations preserving the final consonant."""
    types3 = sorted({w for w in words if len(w) == 3})
    by_head: dict[tuple, list[tuple]] = collections.defaultdict(list)
    for w in types3:
        by_head[(w[0], w[1], w[2][0])].append(w)

    pairs_v5: list[tuple[tuple, tuple]] = []
    pairs_v3: list[tuple[tuple, tuple]] = []
    v3_cons: set[str] = set()
    for grp in by_head.values():
        if len(grp) < 2:
            continue
        for i in range(len(grp)):
            for j in range(i + 1, len(grp)):
                w1, w2 = grp[i], grp[j]
                if w1[2][1] != w2[2][1]:
                    pairs_v5.append((w1, w2))
                    if V3_MAP[w1[2][1]] != V3_MAP[w2[2][1]]:
                        pairs_v3.append((w1, w2))
                        if w1[2][0]:
                            v3_cons.add(w1[2][0])
    return {
        "n_3sign_types": len(types3),
        "n_pairs_v5": len(pairs_v5),
        "n_pairs_v3": len(pairs_v3),
        "occupied_v3_consonants": sorted(v3_cons),
        "p_min_c8": round(1.0 / len(COMMON8), 5) if (len(v3_cons) == 1 and v3_cons <= set(COMMON8)) else None,
        "p_min_c12": round(1.0 / len(CONSONANT_SERIES), 5) if len(v3_cons) == 1 else None,
    }


def generate_exact_length_markov(
    ref_words: list[tuple],
    *,
    n_types: int | None = None,
    seed: int = 20261218,
) -> list[tuple]:
    """Generate zero-morphology order-1 sign-bigram pseudo-corpus matching ref_words' exact length histogram."""
    ref_types = sorted({w for w in ref_words if len(w) >= 2})
    if not ref_types:
        return []
    target_hist = collections.Counter(len(w) for w in ref_types)
    if n_types is not None and n_types != len(ref_types):
        rng_h = random.Random(seed ^ 0x51A7)
        sampled_lens = [len(w) for w in rng_h.choices(ref_types, k=n_types)]
        target_hist = collections.Counter(sampled_lens)

    starts = [w[0] for w in ref_types]
    trans: dict[Key, list[Key]] = collections.defaultdict(list)
    all_signs: list[Key] = []
    for w in ref_types:
        all_signs.extend(w)
        for s1, s2 in zip(w, w[1:]):
            trans[s1].append(s2)

    rng = random.Random(seed)
    out: set[tuple] = set()
    for length, need in sorted(target_hist.items()):
        got = 0
        tries = 0
        max_tries = max(need * 200, 2000)
        while got < need and tries < max_tries:
            tries += 1
            cur = [rng.choice(starts)]
            for _ in range(length - 1):
                nxt = trans.get(cur[-1])
                cur.append(rng.choice(nxt) if nxt else rng.choice(all_signs))
            cand = tuple(cur)
            if cand not in out:
                out.add(cand)
                got += 1
    return sorted(out)


def _doc_site_and_tablet(doc_id: str) -> tuple[str, str]:
    m_site = re.match(r"^([A-Z]+)", doc_id)
    site = m_site.group(1) if m_site else doc_id
    # Collapse faces a/b/c/r/v onto the physical tablet id (e.g. HT86a/HT86b -> HT86, GOWc1a -> GOWc1, PH(?)31a -> PH(?)31)
    m_tab = re.match(r"^([A-Z]+(?:[A-Z][a-z])?(?:\(\?\))?\d+)", doc_id)
    tablet = m_tab.group(1) if m_tab else doc_id
    return site, tablet


def relation_pairs(all_words) -> list[tuple[tuple, tuple]]:
    """One ordered list for both provenance analyses, retaining the original stem floors."""
    types = sorted(set(all_words))
    type_set = set(types)
    pairs: set[tuple[tuple, tuple]] = set()
    for w in types:
        lw = len(w)
        for alen in (1, 2):
            min_stem = 2 if alen == 1 else 3
            if lw - alen < min_stem:
                continue
            if w[alen:] in type_set:
                pairs.add((w[alen:], w))
            if w[:-alen] in type_set:
                pairs.add((w[:-alen], w))
    by_tail3: dict[tuple, list[tuple]] = collections.defaultdict(list)
    by_head3: dict[tuple, list[tuple]] = collections.defaultdict(list)
    for w in types:
        if len(w) >= 4:
            by_tail3[w[1:]].append(w)
            by_head3[w[:-1]].append(w)
    for grp in list(by_tail3.values()) + list(by_head3.values()):
        if 2 <= len(grp) <= 8:
            for i in range(len(grp)):
                for j in range(i + 1, len(grp)):
                    pairs.add((grp[i], grp[j]))

    return sorted(pairs)


def evaluate_provenance_locality(
    la_docs: list[tuple[str, list[tuple]]],
    *,
    n_perm: int = 1000,
    seed: int = 20261218,
) -> dict:
    """Legacy siglum-based counts for replay. Use --predict for catalogue sites and physical objects."""
    word_sites: dict[tuple, set[str]] = collections.defaultdict(set)
    word_tablets: dict[tuple, set[str]] = collections.defaultdict(set)
    all_words: list[tuple] = []
    for doc_id, ws in la_docs:
        site, tab = _doc_site_and_tablet(doc_id)
        for w in ws:
            if len(w) >= 2:
                all_words.append(w)
                word_sites[w].add(site)
                word_tablets[w].add(tab)

    pair_list = relation_pairs(all_words)
    obs_site = sum(1 for u, v in pair_list if word_sites[u] & word_sites[v])
    obs_tab = sum(1 for u, v in pair_list if word_tablets[u] & word_tablets[v])
    same_tab_examples = [
        {"tablets": sorted(word_tablets[u] & word_tablets[v]), "w1": u, "w2": v}
        for u, v in pair_list
        if word_tablets[u] & word_tablets[v]
    ]

    # Frequency-preserving permutation: shuffle word identities within exact tablet-support multiplicity buckets
    rng = random.Random(seed)
    by_support: dict[int, list[tuple]] = collections.defaultdict(list)
    for w in sorted(word_tablets):
        by_support[len(word_tablets[w])].append(w)

    null_site: list[int] = []
    null_tab: list[int] = []
    ge_site = 0
    ge_tab = 0
    for _ in range(n_perm):
        perm_map: dict[tuple, tuple] = {}
        for bucket in by_support.values():
            shuf = list(bucket)
            rng.shuffle(shuf)
            for orig, mapped in zip(bucket, shuf):
                perm_map[orig] = mapped
        ns = sum(1 for u, v in pair_list if word_sites[perm_map[u]] & word_sites[perm_map[v]])
        nt = sum(1 for u, v in pair_list if word_tablets[perm_map[u]] & word_tablets[perm_map[v]])
        null_site.append(ns)
        null_tab.append(nt)
        if ns >= obs_site:
            ge_site += 1
        if nt >= obs_tab:
            ge_tab += 1

    return {
        "n_distinct_relations": len(pair_list),
        "same_site_obs": obs_site,
        "same_site_null_mean": round(sum(null_site) / n_perm, 2),
        "same_site_p": round((ge_site + 1) / (n_perm + 1), 5),
        "same_tablet_obs": obs_tab,
        "same_tablet_null_mean": round(sum(null_tab) / n_perm, 2),
        "same_tablet_p": round((ge_tab + 1) / (n_perm + 1), 5),
        "same_tablet_pairs": same_tab_examples,
    }


def load_linear_a_opaque_stem_types(
    corpus_path: Path = CORPUS_JSON,
    *,
    register: str = "all",
) -> list[tuple[str, ...]]:
    """All undamaged >=2-sign Linear A syllabic word types keeping Linear A-only stem signs opaque.

    register in {'all', 'admin', 'votive'} splits strictly by agreed GORILA support codes (Za-Zg vs clay admin).
    """
    raw = json.loads(corpus_path.read_text(encoding="utf-8"))
    out: set[tuple[str, ...]] = set()
    for doc_id, rec in sorted(raw.items()):
        is_vot = any(code in doc_id for code in _VOTIVE_CODES)
        if register == "admin" and is_vot:
            continue
        if register == "votive" and not is_vot:
            continue
        for tok in rec.get("transliteratedWords") or []:
            if not isinstance(tok, str) or any(ch in tok for ch in "[]?+/\\· "):
                continue
            parts = [p.strip() for p in tok.split("-") if p.strip()]
            if len(parts) < 2:
                continue
            if any(
                p.isdigit() or p in _LOGOGRAMS or not re.match(r"^(\*\d{2,3}|[A-Z]{1,3}[0-9₂₃]*)$", p)
                for p in parts
            ):
                continue
            out.add(tuple(parts))
    return sorted(out)


def extract_opaque_stem_affixes_v3(
    raw_types: list[tuple[str, ...]],
    sign_table: dict,
    valid_signs: set,
    alphabet_mode: str = "c8_v3",
) -> dict:
    """Extract affixes allowing opaque Linear A-only signs in stems, requiring agreed LB values on edges."""
    tset = set(raw_types)
    seen: set[tuple[tuple[str, ...], tuple[str, ...]]] = set()
    pre_keys: list[Key] = []
    suf_keys: list[Key] = []
    pre_non_lb = 0
    suf_non_lb = 0
    pre_masked = 0
    suf_masked = 0

    def edge_key(sign_str: str) -> tuple[str, Key | None]:
        try:
            ks = tuple(a.keys(sign_str, sign_table))
            if len(ks) == 1 and ks[0] in valid_signs:
                pk = _proj_v3_key(ks[0], alphabet_mode)
                return ("ok", pk) if pk is not None else ("masked", None)
        except Exception:
            pass
        return ("non_lb", None)

    def _record_edge(sign_str: str, is_prefix: bool) -> None:
        nonlocal pre_non_lb, suf_non_lb, pre_masked, suf_masked
        status, pk = edge_key(sign_str)
        if status == "ok" and pk is not None:
            (pre_keys if is_prefix else suf_keys).append(pk)
        elif status == "masked":
            if is_prefix:
                pre_masked += 1
            else:
                suf_masked += 1
        else:
            if is_prefix:
                pre_non_lb += 1
            else:
                suf_non_lb += 1

    for w in sorted(tset):
        lw = len(w)
        for alen in (1, 2):
            min_stem = 2 if alen == 1 else 3
            if lw - alen < min_stem:
                continue
            sp = w[alen:]
            if sp in tset and (sp, w) not in seen:
                seen.add((sp, w))
                _record_edge(w[0], True)
            ss = w[:-alen]
            if ss in tset and (ss, w) not in seen:
                seen.add((ss, w))
                _record_edge(w[-1], False)

    by_tail3: dict[tuple[str, ...], list[tuple[str, ...]]] = collections.defaultdict(list)
    by_head3: dict[tuple[str, ...], list[tuple[str, ...]]] = collections.defaultdict(list)
    for w in sorted(tset):
        if len(w) >= 4:
            by_tail3[w[1:]].append(w)
            by_head3[w[:-1]].append(w)
    for grp in by_tail3.values():
        if 2 <= len(grp) <= 8:
            for i in range(len(grp)):
                for j in range(i + 1, len(grp)):
                    if (grp[i], grp[j]) not in seen:
                        seen.add((grp[i], grp[j]))
                        for x in (grp[i], grp[j]):
                            _record_edge(x[0], True)
    for grp in by_head3.values():
        if 2 <= len(grp) <= 8:
            for i in range(len(grp)):
                for j in range(i + 1, len(grp)):
                    if (grp[i], grp[j]) not in seen:
                        seen.add((grp[i], grp[j]))
                        for x in (grp[i], grp[j]):
                            _record_edge(x[-1], False)

    return {
        "n_types": len(tset),
        "n_pre": len(pre_keys),
        "n_suf": len(suf_keys),
        "n_pre_masked": pre_masked,
        "n_suf_masked": suf_masked,
        "n_pre_non_lb": pre_non_lb,
        "n_suf_non_lb": suf_non_lb,
        "pre_rate": len(pre_keys) / (len(pre_keys) + len(suf_keys)) if (pre_keys or suf_keys) else 0.0,
        "pre_counts": dict(collections.Counter(pre_keys)),
        "suf_counts": dict(collections.Counter(suf_keys)),
    }


def _cap_types(words: list[tuple], max_types: int = 2500, seed: int = 20261123) -> list[tuple]:
    """Legacy sorted-slice sampler retained for backward compatibility with homomorph_l / ch_kernel."""
    types = sorted(set(words))
    if len(types) <= max_types:
        return types
    return random.Random(seed).sample(types, max_types)


def _cap_types_stable(words: list[tuple], max_types: int = 2500, seed: int = 20261218) -> list[tuple]:
    """Stable SHA-256 hash-ranked type capper invariant to minor vocabulary insertions/deletions."""
    types = sorted(set(words))
    if len(types) <= max_types:
        return types
    prefix = f"{seed}:".encode("utf-8")
    ranked = sorted(types, key=lambda w: hashlib.sha256(prefix + repr(w).encode("utf-8")).digest())
    return sorted(ranked[:max_types])


def load_ba_semitic_splits(tables: r.Tables, signs: set, mode: str = "omission") -> tuple[list[tuple], list[tuple]]:
    """Bronze Age Semitic (ORACC OB/SB Akkadian + Ugaritic + ORACC Levant Ugarit/myAmarna MB)."""
    tr: list[tuple] = []
    dv: list[tuple] = []
    for lang in ("akkadian", "ugaritic"):
        seg = lid.segment_docs(lang)
        docs, _ = lid.written_docs(seg, lang, mode, tables, signs)
        tr.extend(pilot.flat(lid.select(docs, "train")))
        dv.extend(pilot.flat(lid.select(docs, "dev")))
    if ORACC_LEVANT_DOCS.is_file():
        with ORACC_LEVANT_DOCS.open(encoding="utf-8") as fh:
            for line in fh:
                if not line.strip():
                    continue
                rec = json.loads(line)
                if rec.get("source_project") not in ("aemw/ugarit", "aemw/myamarna"):
                    continue
                if rec.get("period") != "Middle Babylonian":
                    continue
                did = str(rec.get("canonical_id") or rec.get("id"))
                ws: list[tuple] = []
                for tok in rec.get("tokens") or []:
                    if tok.get("lang") != "akk-x-mbperi" or tok.get("damaged") or not tok.get("norm"):
                        continue
                    segs = lid.norm_segments(tok["norm"])
                    if not segs:
                        continue
                    w = r.word(segs, "akkadian", tables, mode)
                    if w:
                        w = tuple(lid.glide(w, signs))
                        if len(w) >= 2 and all(k in signs for k in w):
                            ws.append(w)
                if ws:
                    hb = hashlib.sha256(("ba_sem/" + did).encode("utf-8")).digest()[0]
                    (tr if hb % 4 in (2, 3) else dv).extend(ws)
    return tr, dv


def ba_semitic_cap_composition(
    tables: r.Tables,
    signs: set,
    ba_tr: list[tuple],
    *,
    mode: str = "omission",
    max_types: int = 2500,
    seed: int = 20261218,
) -> dict:
    """Audit the exact source composition of the capped Bronze Age Semitic training arm."""
    capped = set(_cap_types_stable(ba_tr, max_types=max_types, seed=seed))
    akk_set: set[tuple] = set()
    ug_set: set[tuple] = set()
    for lang, dest in (("akkadian", akk_set), ("ugaritic", ug_set)):
        seg = lid.segment_docs(lang)
        docs, _ = lid.written_docs(seg, lang, mode, tables, signs)
        dest.update(pilot.flat(lid.select(docs, "train")))
    return {
        "n_capped": len(capped),
        "in_akkadian": len(capped & akk_set),
        "in_ugaritic": len(capped & ug_set),
        "ugaritic_only": len(capped & ug_set - akk_set),
        "levant_mb_only": len(capped - akk_set - ug_set),
    }


def load_family_splits(
    tables: r.Tables,
    signs: set,
    mode: str = "omission",
) -> tuple[dict[str, list[tuple]], dict[str, list[tuple]]]:
    by_lang_train: dict[str, list[tuple]] = {}
    by_lang_dev: dict[str, list[tuple]] = {}
    for language in pilot.TEST_LANGUAGES:
        if language == "diodorus":
            continue
        seg = lid.segment_docs(language)
        docs, _ = lid.written_docs(seg, language, mode, tables, signs)
        by_lang_train[language] = pilot.flat(lid.select(docs, "train"))
        by_lang_dev[language] = pilot.flat(lid.select(docs, "dev"))

    if not lid.DIODORUS.is_file():
        raise SystemExit(
            f"Test I requires inflected Greek running text via KAPHTOR_DIODORUS_XML (missing {lid.DIODORUS})."
        )
    dio_docs, _ = lid.diodorus_docs(signs)
    dio_train = pilot.flat(lid.select(dio_docs, "train"))
    dio_dev = pilot.flat(lid.select(dio_docs, "dev"))

    fam_train: dict[str, list[tuple]] = {}
    fam_dev: dict[str, list[tuple]] = {}
    for arm, member_list in lid.ARMS.items():
        if arm == "greek":
            fam_train[arm] = list(dio_train)
            fam_dev[arm] = list(dio_dev)
        else:
            tr_w: list[tuple] = []
            dv_w: list[tuple] = []
            for m in member_list:
                if m in by_lang_train:
                    tr_w.extend(by_lang_train[m])
                    dv_w.extend(by_lang_dev[m])
            if tr_w:
                fam_train[arm] = tr_w
                fam_dev[arm] = dv_w
    return fam_train, fam_dev


def fit_v3_models(
    train_by_fam: dict[str, list[tuple]],
    *,
    alphabet_mode: str = "c8_v3",
    seed: int = 20261218,
    lam: float = 0.05,
) -> tuple[list[Key], dict[str, list[float]], dict[str, list[float]]]:
    """Fit proportional-Dirichlet V3 prefix/suffix log-probability vectors for each family."""
    cons = COMMON8 if alphabet_mode == "c8_v3" else CONSONANT_SERIES
    keys = [(c, v) for c in ("",) + cons for v in V3]
    k_len = len(keys)
    log_pre: dict[str, list[float]] = {}
    log_suf: dict[str, list[float]] = {}
    for f in sorted(train_by_fam.keys()):
        ft_tr = extract_affixes_v3(_cap_types_stable(train_by_fam[f], max_types=2500, seed=seed), alphabet_mode)
        vp = [float(ft_tr["pre_counts"].get(k, 0)) for k in keys]
        vs = [float(ft_tr["suf_counts"].get(k, 0)) for k in keys]
        sp_tot = sum(vp) or 1.0
        ss_tot = sum(vs) or 1.0
        log_pre[f] = [math.log((x / sp_tot + lam / k_len) / (1.0 + lam)) for x in vp]
        log_suf[f] = [math.log((x / ss_tot + lam / k_len) / (1.0 + lam)) for x in vs]
    return keys, log_pre, log_suf


def score_affix_features_v3(
    ft: dict,
    keys: list[Key],
    log_pre: dict[str, list[float]],
    log_suf: dict[str, list[float]],
    *,
    alphabet_mode: str = "c8_v3",
    n_perm: int = 1000,
    seed: int = 20261218,
) -> dict:
    """Batch permutation Z-standardized FWER dual-gate evaluation under joint S_C x S_3 relabeling."""
    cons = COMMON8 if alphabet_mode == "c8_v3" else CONSONANT_SERIES
    k2i = {k: i for i, k in enumerate(keys)}
    k_len = len(keys)
    fams = sorted(log_pre.keys())

    qp = [float(ft["pre_counts"].get(k, 0)) for k in keys]
    qs = [float(ft["suf_counts"].get(k, 0)) for k in keys]

    rng = random.Random(seed)
    perms: list[list[int]] = []
    for _ in range(n_perm):
        c_shuf = list(cons)
        v_shuf = list(V3)
        rng.shuffle(c_shuf)
        rng.shuffle(v_shuf)
        cm = dict(zip(cons, c_shuf))
        vm = dict(zip(V3, v_shuf))
        perms.append([k2i[(cm.get(c, c), vm.get(v, v))] for (c, v) in keys])

    s_obs = {
        f: sum(qp[i] * log_pre[f][i] + qs[i] * log_suf[f][i] for i in range(k_len))
        for f in fams
    }
    s_perm: dict[str, list[float]] = {f: [] for f in fams}
    for idx_map in perms:
        for f in fams:
            lp, ls = log_pre[f], log_suf[f]
            s_perm[f].append(sum(qp[i] * lp[idx_map[i]] + qs[i] * ls[idx_map[i]] for i in range(k_len)))

    z_obs: dict[str, float] = {}
    z_perm: dict[str, list[float]] = {}
    for f in fams:
        mu = sum(s_perm[f]) / n_perm
        var = sum((x - mu) ** 2 for x in s_perm[f]) / n_perm
        sd = max(math.sqrt(var), 1e-6)
        z_obs[f] = (s_obs[f] - mu) / sd
        z_perm[f] = [(x - mu) / sd for x in s_perm[f]]

    ranked = sorted(fams, key=lambda f: z_obs[f], reverse=True)
    winner, runner_up = ranked[0], ranked[1]
    z_margin = z_obs[winner] - z_obs[runner_up]
    ge_m, ge_t = 0, 0
    for pi in range(n_perm):
        vals = sorted((z_perm[f][pi] for f in fams), reverse=True)
        if (vals[0] - vals[1]) >= z_margin - 1e-12:
            ge_m += 1
        if vals[0] >= z_obs[winner] - 1e-12:
            ge_t += 1
    p_m = (ge_m + 1) / (n_perm + 1)
    p_t = (ge_t + 1) / (n_perm + 1)
    passed = (p_m <= 0.05) and (p_t <= 0.05)
    out = {
        "alphabet_mode": alphabet_mode,
        "n_types": ft["n_types"],
        "n_pre": ft["n_pre"],
        "n_suf": ft["n_suf"],
        "observed_pre_rate": round(ft["pre_rate"], 4),
        "winner": winner,
        "runner_up": runner_up,
        "Z_obs": {f: round(z_obs[f], 4) for f in fams},
        "Z_margin": round(z_margin, 4),
        "p_margin_fwer": round(p_m, 5),
        "p_top_fwer": round(p_t, 5),
        "passes_fwer_dual": passed,
        "verdict": f"PASS:{winner}" if passed else "INCONCLUSIVE",
    }
    if "n_distinct_relations" in ft:
        out["n_distinct_relations"] = ft["n_distinct_relations"]
    if "n_hapax" in ft:
        out["n_hapax"] = ft["n_hapax"]
        out["hapax_rate"] = ft["hapax_rate"]
    if "n_pre_non_lb" in ft:
        out["n_pre_non_lb"] = ft["n_pre_non_lb"]
        out["n_suf_non_lb"] = ft["n_suf_non_lb"]
    return out


def evaluate_v3(
    words: list[tuple],
    train_by_fam: dict[str, list[tuple]],
    *,
    alphabet_mode: str = "c8_v3",
    n_perm: int = 1000,
    seed: int = 20261218,
    max_types: int = 2500,
    lam: float = 0.05,
) -> dict:
    keys, log_pre, log_suf = fit_v3_models(train_by_fam, alphabet_mode=alphabet_mode, seed=seed, lam=lam)
    ft = extract_affixes_v3(_cap_types_stable(words, max_types=max_types, seed=seed), alphabet_mode)
    return score_affix_features_v3(ft, keys, log_pre, log_suf, alphabet_mode=alphabet_mode, n_perm=n_perm, seed=seed)


# ---- Shared CV-grid interface used by Test L (homomorph_l.py), CH kernel, and sign_audit_core ----

def extract_bound_affixes(words: list[tuple]) -> dict:
    """Extract strict one-sided morphological affixes from distinct CV word types."""
    types = sorted(set(w for w in words if len(w) >= 2))
    type_set = set(types)
    n_pre = 0
    n_suf = 0
    pre_keys: list[Key] = []
    suf_keys: list[Key] = []
    seen_pairs: set[tuple[tuple, tuple]] = set()

    for w in types:
        lw = len(w)
        for alen in (1, 2):
            if lw - alen < 2:
                continue
            stem_p = w[alen:]
            if stem_p in type_set:
                pair = (stem_p, w)
                if pair not in seen_pairs:
                    seen_pairs.add(pair)
                    n_pre += 1
                    pre_keys.append(w[0])
            stem_s = w[:-alen]
            if stem_s in type_set:
                pair = (stem_s, w)
                if pair not in seen_pairs:
                    seen_pairs.add(pair)
                    n_suf += 1
                    suf_keys.append(w[-1])

    by_tail3: dict[tuple, list[tuple]] = collections.defaultdict(list)
    by_head3: dict[tuple, list[tuple]] = collections.defaultdict(list)
    for w in types:
        if len(w) >= 4:
            by_tail3[w[1:]].append(w)
            by_head3[w[:-1]].append(w)
    for grp in by_tail3.values():
        if 2 <= len(grp) <= 8:
            for i in range(len(grp)):
                for j in range(i + 1, len(grp)):
                    pair = (grp[i], grp[j])
                    if pair not in seen_pairs:
                        seen_pairs.add(pair)
                        n_pre += 1
                        pre_keys.append(grp[i][0])
                        pre_keys.append(grp[j][0])
    for grp in by_head3.values():
        if 2 <= len(grp) <= 8:
            for i in range(len(grp)):
                for j in range(i + 1, len(grp)):
                    pair = (grp[i], grp[j])
                    if pair not in seen_pairs:
                        seen_pairs.add(pair)
                        n_suf += 1
                        suf_keys.append(grp[i][-1])
                        suf_keys.append(grp[j][-1])

    pre_cons = [k[0] for k in pre_keys if k[0] in CSET]
    suf_cons = [k[0] for k in suf_keys if k[0] in CSET]
    return {
        "n_transitions": len(seen_pairs),
        "n_pre": n_pre,
        "n_suf": n_suf,
        "pre_rate": n_pre / (n_pre + n_suf) if (n_pre + n_suf) else 0.0,
        "pre_cv_counts": dict(collections.Counter(pre_keys)),
        "suf_cv_counts": dict(collections.Counter(suf_keys)),
        "pre_c_counts": dict(collections.Counter(pre_cons)),
        "suf_c_counts": dict(collections.Counter(suf_cons)),
        "n_pre_cv": len(pre_keys),
        "n_suf_cv": len(suf_keys),
        "n_pre_c": len(pre_cons),
        "n_suf_c": len(suf_cons),
    }


class BoundAffixModel:
    """Dirichlet-smoothed model of polarity + bound CV-sign & consonant-series affixes."""

    def __init__(self, feats: dict, alphabet: list[Key], alpha: float = 0.5):
        self.alphabet = alphabet
        n_pre, n_suf = feats["n_pre"], feats["n_suf"]
        self.p_pre = (n_pre + 1.0) / (n_pre + n_suf + 2.0)
        self.p_suf = 1.0 - self.p_pre
        self.train_n_pre = n_pre
        self.train_n_suf = n_suf

        v = len(alphabet)
        t_pre_cv = feats["n_pre_cv"]
        t_suf_cv = feats["n_suf_cv"]
        self.pre_cv_dist = {
            k: (feats["pre_cv_counts"].get(k, 0) + alpha) / (t_pre_cv + alpha * v)
            for k in alphabet
        }
        self.suf_cv_dist = {
            k: (feats["suf_cv_counts"].get(k, 0) + alpha) / (t_suf_cv + alpha * v)
            for k in alphabet
        }
        self.floor_pre_cv = alpha / (t_pre_cv + alpha * v)
        self.floor_suf_cv = alpha / (t_suf_cv + alpha * v)

        t_pre_c = feats["n_pre_c"]
        t_suf_c = feats["n_suf_c"]
        self.pre_c_dist = {
            c: (feats["pre_c_counts"].get(c, 0) + alpha) / (t_pre_c + alpha * len(CONSONANT_SERIES))
            for c in CONSONANT_SERIES
        }
        self.suf_c_dist = {
            c: (feats["suf_c_counts"].get(c, 0) + alpha) / (t_suf_c + alpha * len(CONSONANT_SERIES))
            for c in CONSONANT_SERIES
        }

    def score_all(self, feats: dict, perm: dict[str, str] | None = None) -> tuple[float, float, float]:
        ll_pol = feats["n_pre"] * math.log(self.p_pre) + feats["n_suf"] * math.log(self.p_suf)
        ll_cv = 0.0
        for (c, v), cnt in feats["pre_cv_counts"].items():
            mk = (perm.get(c, c), v) if perm else (c, v)
            ll_cv += cnt * math.log(self.pre_cv_dist.get(mk, self.floor_pre_cv))
        for (c, v), cnt in feats["suf_cv_counts"].items():
            mk = (perm.get(c, c), v) if perm else (c, v)
            ll_cv += cnt * math.log(self.suf_cv_dist.get(mk, self.floor_suf_cv))

        ll_cons = 0.0
        for c, cnt in feats["pre_c_counts"].items():
            mc = perm[c] if perm else c
            ll_cons += cnt * math.log(self.pre_c_dist[mc])
        for c, cnt in feats["suf_c_counts"].items():
            mc = perm[c] if perm else c
            ll_cons += cnt * math.log(self.suf_c_dist[mc])
        return ll_pol, ll_cv, ll_cons


def evaluate_corpus(
    words: list[tuple],
    models: dict[str, BoundAffixModel],
    n_perm: int = 5000,
    seed: int = 20261123,
    max_types: int = 2500,
) -> dict:
    words = _cap_types(words, max_types=max_types, seed=seed)
    feats = extract_bound_affixes(words)
    rng = random.Random(seed)
    perms: list[dict[str, str]] = []
    for _ in range(n_perm):
        shuf = list(CONSONANT_SERIES)
        rng.shuffle(shuf)
        perms.append(dict(zip(CONSONANT_SERIES, shuf)))

    results: dict[str, dict] = {}
    null_joint_by_fam: dict[str, list[float]] = {}
    for fam, m in models.items():
        ll_pol, ll_cv, ll_cons = m.score_all(feats)
        null_cv = [m.score_all(feats, p)[1] for p in perms]
        null_joint_by_fam[fam] = [ll_pol + x for x in null_cv]
        mu_cv = sum(null_cv) / len(null_cv)
        sd_cv = math.sqrt(sum((x - mu_cv) ** 2 for x in null_cv) / len(null_cv))
        z_cv = (ll_cv - mu_cv) / sd_cv if sd_cv > 0 else 0.0
        p_cv = (sum(1 for x in null_cv if x >= ll_cv - 1e-12) + 1) / (n_perm + 1)

        null_c = [m.score_all(feats, p)[2] for p in perms]
        mu_c = sum(null_c) / len(null_c)
        sd_c = math.sqrt(sum((x - mu_c) ** 2 for x in null_c) / len(null_c))
        z_c = (ll_cons - mu_c) / sd_c if sd_c > 0 else 0.0
        p_c = (sum(1 for x in null_c if x >= ll_cons - 1e-12) + 1) / (n_perm + 1)

        results[fam] = {
            "ll_pol": round(ll_pol, 3),
            "ll_cv": round(ll_cv, 3),
            "ll_joint_cv": round(ll_pol + ll_cv, 3),
            "z_cv_perm": round(z_cv, 3),
            "p_cv_perm": round(p_cv, 5),
            "ll_cons": round(ll_cons, 3),
            "z_c_perm": round(z_c, 3),
            "p_c_perm": round(p_c, 5),
            "train_pre_rate": round(m.p_pre, 4),
        }

    fams = list(models.keys())
    for fam in fams:
        obs_m = results[fam]["ll_joint_cv"] - max(results[r]["ll_joint_cv"] for r in fams if r != fam)
        null_m = [
            null_joint_by_fam[fam][i] - max(null_joint_by_fam[r][i] for r in fams if r != fam)
            for i in range(n_perm)
        ]
        mu_m = sum(null_m) / n_perm
        sd_m = math.sqrt(sum((x - mu_m) ** 2 for x in null_m) / n_perm)
        z_m = (obs_m - mu_m) / sd_m if sd_m > 0 else 0.0
        p_m = (sum(1 for x in null_m if x >= obs_m - 1e-12) + 1) / (n_perm + 1)
        results[fam]["margin_obs"] = round(obs_m, 3)
        results[fam]["z_margin_perm"] = round(z_m, 3)
        results[fam]["p_margin_perm"] = round(p_m, 5)

    ranked = sorted(results.items(), key=lambda kv: -kv[1]["ll_joint_cv"])
    return {
        "n_types": len(words),
        "n_pre": feats["n_pre"],
        "n_suf": feats["n_suf"],
        "observed_pre_rate": round(feats["pre_rate"], 4),
        "winner_joint_cv": ranked[0][0],
        "delta_ll_joint_cv": round(ranked[0][1]["ll_joint_cv"] - ranked[1][1]["ll_joint_cv"], 3),
        "families": results,
    }


def _sample_length_matched(pool: list[tuple], target_hist: dict[int, int], seed: int) -> list[tuple]:
    by_len: dict[int, list[tuple]] = collections.defaultdict(list)
    for w in sorted(set(pool)):
        by_len[len(w)].append(w)
    rng = random.Random(seed)
    out: list[tuple] = []
    for length, need in sorted(target_hist.items()):
        cands = by_len.get(length) or []
        if len(cands) >= need:
            out.extend(rng.sample(cands, need))
        else:
            out.extend(cands)
    return sorted(out)


def main() -> int:
    ap = argparse.ArgumentParser(description="Test I: Unsupervised Bound-Affix Morphology & Corpus-Coverage Kernel.")
    ap.add_argument("--mode", choices=("omission", "plene"), default="omission")
    ap.add_argument("--n-perm", type=int, default=1000)
    ap.add_argument("--seed", type=int, default=20261218)
    ap.add_argument("--predict", action="store_true", help="Predict the removable side and check conditional locality")
    ap.add_argument("--diagnostics", action="store_true", help="Run exact-length Markov null, locality, triliteral, & small-sample power diagnostics")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    if args.predict:
        if args.diagnostics or args.n_perm < 1:
            ap.error("--predict requires positive --n-perm and runs separately from --diagnostics")
        if not SIGNATURE.is_file():
            ap.error("Linear A unavailable without SIGNATURE.txt")
        sys.path.insert(0, str(HERE.parents[1]))
        import prediction_i

        report = prediction_i.run(args.mode, args.seed, args.n_perm)
        if args.json:
            print(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False))
        else:
            prediction_i.display(report)
        return 0

    tables, signs = r.load_tables(), lid.sign_keys()
    sign_table = a.load_signs()
    fam_train, fam_dev = load_family_splits(tables, signs, mode=args.mode)
    ba_tr, ba_dv = load_ba_semitic_splits(tables, signs, mode=args.mode)
    train_arms = {
        "greek": fam_train["greek"],
        "semitic_ba": ba_tr,
        "anatolian": fam_train["anatolian"],
        "hurrian": fam_train["hurrian"],
        "hattic": fam_train["hattic"],
    }
    lb_docs, _ = lid.linear_b_docs(signs)
    lb_words = pilot.flat(lb_docs)

    out: dict = {
        "mode": args.mode,
        "n_perm": args.n_perm,
        "seed": args.seed,
        "sampler": "stable_sha256_hash",
        "arms": sorted(train_arms.keys()),
    }
    la_docs: list[tuple[str, list[tuple]]] = []
    la_all: list[tuple] = []
    if SIGNATURE.exists():
        la_docs, _ = kk.load_linear_a_strict_words()
        la_all = [w for _, ws in la_docs for w in ws]

    for amode in ("c8_v3", "c12_v3"):
        keys, log_pre, log_suf = fit_v3_models(train_arms, alphabet_mode=amode, seed=args.seed)
        block: dict = {
            "calibration_linear_b": score_affix_features_v3(
                extract_affixes_v3(_cap_types_stable(lb_words, max_types=2500, seed=args.seed), amode),
                keys, log_pre, log_suf, alphabet_mode=amode, n_perm=args.n_perm, seed=args.seed,
            ),
            "calibration_semitic_ba_dev": score_affix_features_v3(
                extract_affixes_v3(_cap_types_stable(ba_dv, max_types=2500, seed=args.seed), amode),
                keys, log_pre, log_suf, alphabet_mode=amode, n_perm=args.n_perm, seed=args.seed,
            ),
            "calibration_out_of_set_latin": score_affix_features_v3(
                extract_affixes_v3(_cap_types_stable(fam_dev["latin"], max_types=2500, seed=args.seed), amode),
                keys, log_pre, log_suf, alphabet_mode=amode, n_perm=args.n_perm, seed=args.seed,
            ),
        }
        if SIGNATURE.exists():
            la_adm = [w for doc_id, ws in la_docs if not any(s in doc_id for s in _VOTIVE_CODES) for w in ws]
            la_vot = [w for doc_id, ws in la_docs if any(s in doc_id for s in _VOTIVE_CODES) for w in ws]

            block["linear_a_strict_lb_all"] = score_affix_features_v3(
                extract_affixes_v3(la_all, amode),
                keys, log_pre, log_suf, alphabet_mode=amode, n_perm=args.n_perm, seed=args.seed,
            )
            block["linear_a_strict_lb_admin"] = score_affix_features_v3(
                extract_affixes_v3(la_adm, amode),
                keys, log_pre, log_suf, alphabet_mode=amode, n_perm=args.n_perm, seed=args.seed,
            )
            block["linear_a_strict_lb_votive"] = score_affix_features_v3(
                extract_affixes_v3(la_vot, amode),
                keys, log_pre, log_suf, alphabet_mode=amode, n_perm=args.n_perm, seed=args.seed,
            )
            # Full undamaged corpus keeping Linear A-only signs opaque inside stems (strict-LB edge signs only)
            raw_all = load_linear_a_opaque_stem_types(register="all")
            raw_adm = load_linear_a_opaque_stem_types(register="admin")
            raw_vot = load_linear_a_opaque_stem_types(register="votive")
            block["linear_a_opaque_stems_all"] = score_affix_features_v3(
                extract_opaque_stem_affixes_v3(raw_all, sign_table, signs, amode),
                keys, log_pre, log_suf, alphabet_mode=amode, n_perm=args.n_perm, seed=args.seed,
            )
            block["linear_a_opaque_stems_admin"] = score_affix_features_v3(
                extract_opaque_stem_affixes_v3(raw_adm, sign_table, signs, amode),
                keys, log_pre, log_suf, alphabet_mode=amode, n_perm=args.n_perm, seed=args.seed,
            )
            block["linear_a_opaque_stems_votive"] = score_affix_features_v3(
                extract_opaque_stem_affixes_v3(raw_vot, sign_table, signs, amode),
                keys, log_pre, log_suf, alphabet_mode=amode, n_perm=args.n_perm, seed=args.seed,
            )
        out[amode] = block

    if args.diagnostics and la_all:
        la_types = sorted({w for w in la_all if len(w) >= 2})
        la_hist = dict(sorted(collections.Counter(len(w) for w in la_types).items()))
        diag: dict = {
            "semitic_ba_cap_composition": ba_semitic_cap_composition(
                tables, signs, ba_tr, mode=args.mode, max_types=2500, seed=args.seed,
            ),
            "strict_length_histogram": la_hist,
            "triliteral_vowel_alternations": extract_triliteral_vowel_alternations(la_all),
            "provenance_locality": evaluate_provenance_locality(la_docs, n_perm=args.n_perm, seed=args.seed),
            "exact_length_markov_fp": {},
            "small_sample_power_n505": {},
            "cross_branch_semitic_dev": {},
        }
        # Evaluate held-out 1st-millennium NWS (Hebrew, Aramaic) & Ugaritic dev against the Akkadian-heavy BA arm
        nws_dev: dict[str, list[tuple]] = {}
        for lang in ("hebrew", "aramaic", "ugaritic"):
            seg = lid.segment_docs(lang)
            docs, _ = lid.written_docs(seg, lang, args.mode, tables, signs)
            nws_dev[lang] = pilot.flat(lid.select(docs, "dev"))
        markov_sources = [lb_words, ba_dv, fam_dev["anatolian"], fam_dev["hurrian"]]
        for amode in ("c8_v3", "c12_v3"):
            keys, log_pre, log_suf = fit_v3_models(train_arms, alphabet_mode=amode, seed=args.seed)
            diag["cross_branch_semitic_dev"][amode] = {
                lang: score_affix_features_v3(
                    extract_affixes_v3(_cap_types_stable(ws, max_types=2500, seed=args.seed), amode),
                    keys, log_pre, log_suf, alphabet_mode=amode, n_perm=min(args.n_perm, 500), seed=args.seed,
                )
                for lang, ws in nws_dev.items()
            }
            fp_any = 0
            fp_sem = 0
            for idx in range(20):
                src = markov_sources[idx % len(markov_sources)]
                ref_m = _sample_length_matched(src, la_hist, seed=args.seed + 100 + idx)
                mk = generate_exact_length_markov(ref_m, seed=args.seed + 500 + idx)
                res = score_affix_features_v3(
                    extract_affixes_v3(mk, amode),
                    keys, log_pre, log_suf, alphabet_mode=amode, n_perm=min(args.n_perm, 500), seed=args.seed + idx,
                )
                if res["passes_fwer_dual"]:
                    fp_any += 1
                    if res["winner"] == "semitic_ba":
                        fp_sem += 1
            diag["exact_length_markov_fp"][amode] = {"draws": 20, "any_pass": fp_any, "semitic_pass": fp_sem}

            pow_block: dict = {}
            for lbl, pool, expect in (("linear_b", lb_words, "greek"), ("semitic_ba_dev", ba_dv, "semitic_ba")):
                rank1 = 0
                passed = 0
                for idx in range(20):
                    samp = _sample_length_matched(pool, la_hist, seed=args.seed + 900 + idx)
                    res = score_affix_features_v3(
                        extract_affixes_v3(samp, amode),
                        keys, log_pre, log_suf, alphabet_mode=amode, n_perm=min(args.n_perm, 500), seed=args.seed + idx,
                    )
                    if res["winner"] == expect:
                        rank1 += 1
                        if res["passes_fwer_dual"]:
                            passed += 1
                pow_block[lbl] = {"draws": 20, "rank1": rank1, "dual_pass": passed}
            diag["small_sample_power_n505"][amode] = pow_block
        out["diagnostics"] = diag

    if args.json:
        print(json.dumps(out, indent=2))
        return 0

    for amode in ("c8_v3", "c12_v3"):
        print(f"\n=== Test I: Bound-Affix Morphology ({amode}, BA Semitic, B={args.n_perm}) ===")
        for lbl, res in out[amode].items():
            rel = f" rel={res['n_distinct_relations']}" if "n_distinct_relations" in res else ""
            print(
                f"  {lbl:<30} n={res['n_types']:4d} obs={res['n_pre']+res['n_suf']:4d}{rel} "
                f"verdict={res['verdict']:<16} p_m={res['p_margin_fwer']:.4f} p_t={res['p_top_fwer']:.4f} Z={res['Z_obs']}"
            )
    if "diagnostics" in out:
        d = out["diagnostics"]
        print("\n=== Test I Diagnostics ===")
        print(f"  semitic_ba 2,500-type cap composition: {d['semitic_ba_cap_composition']}")
        print(f"  Length histogram (n=505): {d['strict_length_histogram']}")
        print(f"  Triliteral vowel alternations: {d['triliteral_vowel_alternations']}")
        loc = d["provenance_locality"]
        print(
            f"  Provenance locality (rel={loc['n_distinct_relations']}): "
            f"same_site={loc['same_site_obs']} (null={loc['same_site_null_mean']}, p={loc['same_site_p']}), "
            f"same_tablet={loc['same_tablet_obs']} (null={loc['same_tablet_null_mean']}, p={loc['same_tablet_p']})"
        )
        print(f"  Exact-length Markov FP (20 draws): {d['exact_length_markov_fp']}")
        print(f"  Small-sample power @ LA histogram (20 draws): {d['small_sample_power_n505']}")
        for amode, blk in d["cross_branch_semitic_dev"].items():
            summary = {k: f"{v['verdict']} (win={v['winner']}, p_m={v['p_margin_fwer']:.3f})" for k, v in blk.items()}
            print(f"  Cross-branch Semitic dev ({amode}): {summary}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
