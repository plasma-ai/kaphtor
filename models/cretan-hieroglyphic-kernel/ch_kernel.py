#!/usr/bin/env python3
"""Cretan Hieroglyphic Deterministic Statistical Evaluation Suite (`ch_kernel.py`).

Zero-LLM, seed-locked statistical evaluation suite for Cretan Hieroglyphic (`CHIC` + post-CHIC)
reusing `models/language-id-kernel/morphology_i.py`'s trained 7-family rival models directly so
Cretan Hieroglyphic is evaluated on the exact same ruler as Linear A and Linear B:

  1. CH-Calibrate:
     - Linear B full calibration gate (verifies Greek wins Test I cleanly).
     - Downsampled Linear B & Linear A power curves matched to CH's exact corpus size
       (`n = 281` non-emblem word types) across anchor coverage levels (`TOP_12`, `TOP_20`,
       `TOP_24`, `ALL_100%`), establishing the exact statistical power ceiling at `n = 281`.

  2. CH-Test I (Lexicon-Free Bound-Affix Morphology & Prefix/Suffix Polarity):
     - View A (`view_a_raw_polarity_*`, zero phonetic values): extracts exact stem-containment
       and >=4-sign alternation transitions directly on opaque CH sign IDs (`all` + `clay`),
       comparing CH's phonetics-free `pre_rate` against all 7 trained family baselines.
     - View B (`view_b_exp14_strict_words`): CH words 100% covered by the `Expanded-14` core.
     - View C (`view_c_exp24_strict_words`, strictly tagged `EXPLORATORY`): CH words 100%
       covered by `Exp24` (includes speculative bridge signs).
     - View D (`view_d_raw_affix_proj_*`): preserves all phonetics-free CH transitions and
       projects mapped bound affix signs into `BoundAffixModel` under `B` consonant-series
       permutations (`Expanded-14` core strict vs. `Exp24` exploratory + clay-only).

  3. CH-Test L3 (Anchor Corruption Sensitivity Curve, 0% / 10% / 20% / 30%):
     - Randomly corrupts CH sign assignments across seeded trials and measures degradation of
       CH <-> Linear A bigram-PMI z-score and CH-Test I View D Semitic win rate / margin.

  4. CH-Holdout (`CHIC-331` -> `Post-CHIC` Out-of-Sample Replication):
     - Freezes prefix/suffix polarity and `Exp24` LA bigram alignment strictly on CHIC records,
       then evaluates blindly on transcribed post-CHIC records (Petras, Vrysinas, CMS).

  5. Honest Negative-Control & Ceiling Ledger:
     - Surfaces every proven null or saturation ceiling alongside positive signals.

Subcommands:
  python3 models/cretan-hieroglyphic-kernel/ch_kernel.py manifest
  python3 models/cretan-hieroglyphic-kernel/ch_kernel.py run [--out runs/ch-kernel-ledger.json]
  python3 models/cretan-hieroglyphic-kernel/ch_kernel.py check --ledger runs/ch-kernel-ledger.json

Policy:
  `merge_into_linear_a: false`, `promotion_allowed: false` (observational verification only).

Attribution: di Mino
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import random
import re
import statistics
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _resolve_roots() -> tuple[Path, Path, Path]:
    """Locate (kaphtor_root, ch_data_dir, kernel_dir) whether run inside kaphtor or standalone."""
    # Case 1: Inside kaphtor/models/cretan-hieroglyphic-kernel/
    cand_kap = HERE.parents[1]
    if (cand_kap / "models/language-id-kernel/morphology_i.py").is_file():
        ch_dir = Path(
            os.environ.get(
                "KAPHTOR_CH_DIR",
                str(cand_kap / "data/linear-a/cretan-hieroglyphic"),
            )
        )
        return cand_kap, ch_dir, cand_kap / "models/language-id-kernel"

    # Case 2: Standalone / external evaluation folder (set KAPHTOR_DIR or run from kaphtor root)
    ch_dir = Path(os.environ.get("KAPHTOR_CH_DIR", str(HERE.parent)))
    kap_env = os.environ.get("KAPHTOR_DIR")
    if kap_env:
        kap_root = Path(kap_env)
    else:
        kap_root = Path.cwd()
        for cand in (Path.cwd(), *Path.cwd().parents):
            if (cand / "models/language-id-kernel/morphology_i.py").is_file():
                kap_root = cand
                break
    kdir = kap_root / "models/language-id-kernel"
    if not (kdir / "morphology_i.py").is_file():
        raise FileNotFoundError(
            f"Cannot locate language-id-kernel/morphology_i.py (checked {kdir}; set KAPHTOR_DIR)."
        )
    return kap_root, ch_dir, kdir


KAPHTOR_ROOT, CH_DATA_DIR, KDIR = _resolve_roots()
for _p in (str(KAPHTOR_ROOT), str(KDIR), str(KDIR / "render")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import c_render as r       # noqa: E402
import kaphtor_kernel as kk  # noqa: E402
import lid                 # noqa: E402
import morphology_i as mi  # noqa: E402
import pilot               # noqa: E402

CH_INSC_PATH = CH_DATA_DIR / "cretan_hieroglyphic_inscriptions.json"
CH_SV_PATH = CH_DATA_DIR / "cretan_hieroglyphic_sign_values.json"
LA_CORPUS_PATH = Path(
    os.environ.get("KAPHTOR_CORPUS_JSON", str(KAPHTOR_ROOT / "data/linear-a/corpus.json"))
)
SEED_DEFAULT = 20261203

EXP24_SPECULATIVE_ADDITIONS: dict[str, str] = {
    "005": "za",
    "020": "pi",
    "040": "mi",
    "057": "da",
    "011": "i",
    "023": "ri",
    "034": "su",
    "050": "ti",
    "053": "se",
    "029": "te",
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


OPTIONAL_ANE_INPUTS: dict[str, str] = {
    "ane_syriac": "aramaic_texts.jsonl",
    "ane_arabic": "ingest/quran/quran-uthmani-numbered.txt",
    "ane_geez": "ingest/open-semitic/derived/traces-geez/tokens.jsonl",
    "ane_urartian": "ingest/cuneiform/derived/oracc_documents_supplement_ckst_csik_ecut.jsonl",
}


def build_manifest() -> dict:
    """Deterministic SHA-256 manifest of all shipped (and optional active ANE) inputs consumed by ch_kernel.py."""
    input_paths = {
        "ch_inscriptions": CH_INSC_PATH,
        "ch_sign_values": CH_SV_PATH,
        "linear_a_corpus": LA_CORPUS_PATH,
        "linear_b_tokens": KAPHTOR_ROOT / "data/share-alike/linear-b/linear_b_tokens.jsonl",
        "hebrew_oshb": KAPHTOR_ROOT / "data/share-alike/hebrew/oshb_words.jsonl",
        "ugaritic_eupt": KAPHTOR_ROOT / "data/share-alike/ugaritic/eupt_tokens.jsonl",
        "anatolian_tlhdig": KAPHTOR_ROOT / "data/share-alike/anatolian/tlhdig_docs.jsonl",
        "greek_diodorus": KAPHTOR_ROOT / "data/share-alike/greek/diodorus_1_5.jsonl",
        "latin_forms": KAPHTOR_ROOT / "data/share-alike/latin/latinf_forms.jsonl",
        "oracc_akkadian": KAPHTOR_ROOT / "data/share-alike/cuneiform/oracc_akkadian.jsonl",
        "oracc_sumerian": KAPHTOR_ROOT / "data/share-alike/cuneiform/oracc_sumerian.jsonl",
    }
    inputs = {}
    for key, p in input_paths.items():
        if not p.is_file():
            raise FileNotFoundError(f"Missing required input `{key}`: {p}")
        try:
            rel = str(p.resolve().relative_to(KAPHTOR_ROOT.resolve()))
        except ValueError:
            rel = p.name
        inputs[key] = {
            "path": rel,
            "bytes": p.stat().st_size,
            "sha256": sha256_file(p),
        }

    ane_env = os.environ.get("KAPHTOR_ANE_DIR", "").strip()
    optional_ane: dict[str, dict] = {}
    if ane_env and ane_env != "/dev/null":
        ane_dir = Path(ane_env)
        if ane_dir.is_dir():
            for key, rel_p in OPTIONAL_ANE_INPUTS.items():
                p = ane_dir / rel_p
                if p.is_file():
                    optional_ane[key] = {
                        "path": rel_p,
                        "bytes": p.stat().st_size,
                        "sha256": sha256_file(p),
                    }

    return {
        "schema_version": 2,
        "corpus_profile": "full_ane" if optional_ane else "open",
        "policy": {
            "merge_into_linear_a": False,
            "promotion_allowed": False,
            "exp24_status": "EXPLORATORY",
        },
        "inputs": inputs,
        "optional_ane_inputs": optional_ane,
    }


def parse_ch_words(seq_str: str) -> list[tuple[str, ...]]:
    """Parse undamaged >=2-sign Cretan Hieroglyphic syllabic sign-groups (CH 001..096)."""
    if not seq_str or seq_str.strip().lower() == "vacat":
        return []
    words: list[tuple[str, ...]] = []
    for ch in re.split(r"[|/,;·\n]+", seq_str):
        for part in ch.split():
            # A break, a doubt, a lost sign (•) or a sign outside the CH numbering (*566) ends the reading:
            # no word is joined across it.
            if any(mark in part for mark in ("[", "]", "?", "•", "*")):
                continue
            toks = [t for t in part.split("-") if re.fullmatch(r"\d{3}", t)]
            syls = [t for t in toks if 1 <= int(t) <= 96]
            if len(syls) >= 2 and len(syls) == len(toks):
                words.append(tuple(syls))
    return words


def load_ch_split(
    insc_path: Path = CH_INSC_PATH,
    sv_path: Path = CH_SV_PATH,
) -> tuple[dict[str, str], dict[str, str], list[tuple[str, ...]], list[tuple[str, ...]], list[tuple[str, ...]], list[tuple[str, ...]]]:
    """Load Expanded-14 core, Exp24 exploratory map, and deduplicated CH corpus partitions."""
    sv = json.loads(sv_path.read_text(encoding="utf-8"))["signs"]
    exp14 = {
        k: v["value"].lower()
        for k, v in sv.items()
        if re.fullmatch(r"\d{3}", k)
        and v.get("tier") in ("PROBABLE", "CANDIDATE")
        and v.get("value")
        and re.fullmatch(r"[a-z]{1,2}[aeiou]|[aeiou]", v["value"].lower())
    }
    exp24 = {**exp14, **EXP24_SPECULATIVE_ADDITIONS}

    insc = json.loads(insc_path.read_text(encoding="utf-8"))["records"]
    emblems = {("044", "049"), ("044", "005"), ("046", "044")}

    chic_words: list[tuple[str, ...]] = []
    post_words: list[tuple[str, ...]] = []
    all_words: list[tuple[str, ...]] = []
    clay_words: list[tuple[str, ...]] = []

    for rec in insc:
        rid = rec.get("id", "")
        if rid in ("ARCHANES_FORMULA", "ARKALOCHORI_AXE") or rec.get("default_stats_excluded"):
            continue
        is_post = rec.get("corpus_layer") == "post_chic"
        cat = (rec.get("category") or "").lower()
        ot = (rec.get("object_type") or "").lower()
        mat = (rec.get("material") or "").lower()
        is_seal = "seal" in cat or "seal" in ot or "prism" in ot or ("stone" in mat and "archive" not in cat)
        is_clay = (
            "archive" in cat
            or "clay" in mat
            or "bar" in ot
            or "medallion" in ot
            or "nodule" in ot
            or any(x in rid for x in ("_Ha_", "_He_", "_Hh_", "_Hf_", "_Hg_"))
        )

        for sq in rec.get("sign_sequences", []):
            for wt in parse_ch_words(sq.get("sequence") or ""):
                if wt in emblems:
                    continue
                all_words.append(wt)
                if is_post:
                    post_words.append(wt)
                else:
                    chic_words.append(wt)
                if is_clay and not is_seal:
                    clay_words.append(wt)

    return (
        exp14,
        exp24,
        sorted(set(all_words)),
        sorted(set(clay_words)),
        sorted(set(chic_words)),
        sorted(set(post_words)),
    )


def build_syl_to_key(signs: set) -> dict[str, tuple[str, str]]:
    """Map lowercase Aegean CV syllable strings (e.g. 'a', 'sa', 'te') -> (series, vowel) tuples."""
    s2k: dict[str, tuple[str, str]] = {}
    for k in signs:
        c, v = k
        if c in ("", "V", "Ø", None):
            s2k[v.lower()] = k
        else:
            s2k[(c + v).lower()] = k
    return s2k


def extract_raw_ch_affix_pairs(raw_words: list[tuple[str, ...]]) -> dict:
    """Phonetics-free exact replica of `morphology_i.extract_bound_affixes` on opaque CH sign IDs."""
    types = sorted({w for w in raw_words if len(w) >= 2})
    type_set = set(types)
    seen_pairs: set[tuple[tuple[str, ...], tuple[str, ...]]] = set()
    pre_signs: list[str] = []
    suf_signs: list[str] = []
    pair_details: list[tuple[str, str, tuple[str, ...], tuple[str, ...]]] = []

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
                    pre_signs.append(w[0])
                    pair_details.append(("pre_contain", w[0], stem_p, w))
            stem_s = w[:-alen]
            if stem_s in type_set:
                pair = (stem_s, w)
                if pair not in seen_pairs:
                    seen_pairs.add(pair)
                    suf_signs.append(w[-1])
                    pair_details.append(("suf_contain", w[-1], stem_s, w))

    by_tail3: dict[tuple[str, ...], list[tuple[str, ...]]] = defaultdict(list)
    by_head3: dict[tuple[str, ...], list[tuple[str, ...]]] = defaultdict(list)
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
                        pre_signs.extend([grp[i][0], grp[j][0]])
                        pair_details.append(("pre_alt", grp[i][0], grp[i][1:], grp[i]))
                        pair_details.append(("pre_alt", grp[j][0], grp[j][1:], grp[j]))

    for grp in by_head3.values():
        if 2 <= len(grp) <= 8:
            for i in range(len(grp)):
                for j in range(i + 1, len(grp)):
                    pair = (grp[i], grp[j])
                    if pair not in seen_pairs:
                        seen_pairs.add(pair)
                        suf_signs.extend([grp[i][-1], grp[j][-1]])
                        pair_details.append(("suf_alt", grp[i][-1], grp[i][:-1], grp[i]))
                        pair_details.append(("suf_alt", grp[j][-1], grp[j][:-1], grp[j]))

    n_pre = sum(1 for k, _, _, _ in pair_details if k == "pre_contain") + sum(
        1 for k, _, _, _ in pair_details if k == "pre_alt"
    ) // 2
    n_suf = sum(1 for k, _, _, _ in pair_details if k == "suf_contain") + sum(
        1 for k, _, _, _ in pair_details if k == "suf_alt"
    ) // 2

    top_pre = sorted(Counter(pre_signs).items(), key=lambda kv: (-kv[1], kv[0]))[:10]
    top_suf = sorted(Counter(suf_signs).items(), key=lambda kv: (-kv[1], kv[0]))[:10]
    return {
        "n_types": len(types),
        "n_transitions": len(seen_pairs),
        "n_pre": n_pre,
        "n_suf": n_suf,
        "pre_rate": round(n_pre / (n_pre + n_suf), 4) if (n_pre + n_suf) else 0.0,
        "top_prefix_signs": top_pre,
        "top_suffix_signs": top_suf,
        "pre_signs_raw": pre_signs,
        "suf_signs_raw": suf_signs,
        "pair_details": pair_details,
    }


def score_projected_affix_feats(
    raw_affix: dict,
    val_map: dict[str, str],
    syl_to_key: dict[str, tuple[str, str]],
    models: dict[str, mi.BoundAffixModel],
    n_perm: int = 5000,
    seed: int = SEED_DEFAULT,
) -> dict:
    """Keep all phonetics-free CH polarity transitions and project mapped bound affixes into BoundAffixModel."""
    pre_keys = [syl_to_key[val_map[s]] for s in raw_affix["pre_signs_raw"] if s in val_map and val_map[s] in syl_to_key]
    suf_keys = [syl_to_key[val_map[s]] for s in raw_affix["suf_signs_raw"] if s in val_map and val_map[s] in syl_to_key]
    pre_cons = [k[0] for k in pre_keys if k[0] in mi.CSET]
    suf_cons = [k[0] for k in suf_keys if k[0] in mi.CSET]

    feats = {
        "n_transitions": raw_affix["n_transitions"],
        "n_pre": raw_affix["n_pre"],
        "n_suf": raw_affix["n_suf"],
        "pre_rate": raw_affix["pre_rate"],
        "pre_cv_counts": dict(Counter(pre_keys)),
        "suf_cv_counts": dict(Counter(suf_keys)),
        "pre_c_counts": dict(Counter(pre_cons)),
        "suf_c_counts": dict(Counter(suf_cons)),
        "n_pre_cv": len(pre_keys),
        "n_suf_cv": len(suf_keys),
        "n_pre_c": len(pre_cons),
        "n_suf_c": len(suf_cons),
    }

    rng = random.Random(seed)
    perms = []
    for _ in range(n_perm):
        shuf = list(mi.CONSONANT_SERIES)
        rng.shuffle(shuf)
        perms.append(dict(zip(mi.CONSONANT_SERIES, shuf)))

    results = {}
    null_joint = {}
    for fam, m in models.items():
        ll_pol, ll_cv, _ = m.score_all(feats)
        null_cv = [m.score_all(feats, p)[1] for p in perms]
        null_joint[fam] = [ll_pol + x for x in null_cv]
        mu_cv = sum(null_cv) / len(null_cv)
        sd_cv = math.sqrt(sum((x - mu_cv) ** 2 for x in null_cv) / len(null_cv))
        z_cv = (ll_cv - mu_cv) / sd_cv if sd_cv > 0 else 0.0
        p_cv = (sum(1 for x in null_cv if x >= ll_cv - 1e-12) + 1) / (n_perm + 1)

        results[fam] = {
            "ll_pol": round(ll_pol, 3),
            "ll_cv": round(ll_cv, 3),
            "ll_joint_cv": round(ll_pol + ll_cv, 3),
            "z_cv_perm": round(z_cv, 3),
            "p_cv_perm": round(p_cv, 5),
            "train_pre_rate": round(m.p_pre, 4),
        }

    fams = list(models.keys())
    for fam in fams:
        obs_m = results[fam]["ll_joint_cv"] - max(results[r_f]["ll_joint_cv"] for r_f in fams if r_f != fam)
        null_m = [
            null_joint[fam][i] - max(null_joint[r_f][i] for r_f in fams if r_f != fam)
            for i in range(n_perm)
        ]
        mu_m = sum(null_m) / n_perm
        sd_m = math.sqrt(sum((x - mu_m) ** 2 for x in null_m) / n_perm)
        z_m = (obs_m - mu_m) / sd_m if sd_m > 0 else 0.0
        p_m = (sum(1 for x in null_m if x >= obs_m - 1e-12) + 1) / (n_perm + 1)
        results[fam]["margin_obs"] = round(obs_m, 3)
        results[fam]["z_margin_perm"] = round(z_m, 3)
        results[fam]["p_margin_perm"] = round(p_m, 5)

    ranked = sorted(results.items(), key=lambda kv: (-kv[1]["ll_joint_cv"], kv[0]))
    return {
        "n_raw_types": raw_affix["n_types"],
        "n_pre": raw_affix["n_pre"],
        "n_suf": raw_affix["n_suf"],
        "observed_pre_rate": raw_affix["pre_rate"],
        "mapped_pre_affix_tokens": f"{len(pre_keys)}/{len(raw_affix['pre_signs_raw'])}",
        "mapped_suf_affix_tokens": f"{len(suf_keys)}/{len(raw_affix['suf_signs_raw'])}",
        "winner_joint_cv": ranked[0][0],
        "runner_up": ranked[1][0],
        "delta_ll_joint_cv": round(ranked[0][1]["ll_joint_cv"] - ranked[1][1]["ll_joint_cv"], 3),
        "families": results,
    }


def ch_power_calibration(
    corpus_words: list[tuple],
    target_family: str,
    models: dict[str, mi.BoundAffixModel],
    n_types_target: int,
    anchor_counts: list[int],
    n_draws: int = 20,
    n_perm: int = 600,
    seed: int = SEED_DEFAULT,
) -> list[dict]:
    """Downsample a known corpus (Linear B or Linear A) to CH's exact word-type count (`n = 281`)."""
    rng = random.Random(seed)
    uniq_words = sorted({w for w in corpus_words if len(w) >= 2})
    key_freq = Counter(k for w in uniq_words for k in w)
    ranked_keys = [k for k, _ in sorted(key_freq.items(), key=lambda kv: (-kv[1], kv[0]))]

    rows = []
    for k_anc in anchor_counts:
        allowed_keys = set(ranked_keys) if k_anc <= 0 else set(ranked_keys[:k_anc])
        wins = 0
        sig_m = 0
        margins = []
        p_ms = []
        n_trans_list = []

        for _ in range(n_draws):
            sub = rng.sample(uniq_words, min(n_types_target, len(uniq_words)))
            feats_full = mi.extract_bound_affixes(sub)
            n_trans_list.append(feats_full["n_transitions"])
            pre_cv = {k: v for k, v in feats_full["pre_cv_counts"].items() if k in allowed_keys}
            suf_cv = {k: v for k, v in feats_full["suf_cv_counts"].items() if k in allowed_keys}
            pre_c: Counter = Counter()
            for (c, _), v in pre_cv.items():
                if c in mi.CSET:
                    pre_c[c] += v
            suf_c: Counter = Counter()
            for (c, _), v in suf_cv.items():
                if c in mi.CSET:
                    suf_c[c] += v
            feats = {
                **feats_full,
                "pre_cv_counts": pre_cv,
                "suf_cv_counts": suf_cv,
                "pre_c_counts": dict(pre_c),
                "suf_c_counts": dict(suf_c),
            }
            perms = []
            for _ in range(n_perm):
                sh = list(mi.CONSONANT_SERIES)
                rng.shuffle(sh)
                perms.append(dict(zip(mi.CONSONANT_SERIES, sh)))
            fams = list(models.keys())
            obs_j = {}
            null_j = {}
            for fam, m in models.items():
                lp, lcv, _ = m.score_all(feats)
                obs_j[fam] = lp + lcv
                null_j[fam] = [lp + m.score_all(feats, p)[1] for p in perms]
            winner = max(fams, key=lambda f: obs_j[f])
            if winner == target_family:
                wins += 1
            obs_m = obs_j[target_family] - max(obs_j[f] for f in fams if f != target_family)
            null_m = [
                null_j[target_family][i] - max(null_j[f][i] for f in fams if f != target_family)
                for i in range(n_perm)
            ]
            p_m = (sum(1 for x in null_m if x >= obs_m - 1e-12) + 1) / (n_perm + 1)
            margins.append(obs_m)
            p_ms.append(p_m)
            if winner == target_family and p_m <= 0.05:
                sig_m += 1

        rows.append(
            {
                "anchor_level": "ALL_100%" if k_anc <= 0 else f"TOP_{k_anc}",
                "mean_transitions": round(statistics.mean(n_trans_list), 1),
                "target_win_rate": round(wins / n_draws, 3),
                "target_sig_p05_rate": round(sig_m / n_draws, 3),
                "median_margin_M": round(statistics.median(margins), 2),
                "median_p_M": round(statistics.median(p_ms), 4),
            }
        )
    return rows


def load_la_bigram_scorer(corpus_path: Path = LA_CORPUS_PATH):
    """Build Linear A syllabic bigram PMI scorer from shipped corpus.json."""
    data = json.loads(corpus_path.read_text(encoding="utf-8"))
    items = data["inscriptions"] if isinstance(data, dict) and "inscriptions" in data else list(data.values())
    la_words: set[tuple[str, ...]] = set()
    uni: Counter = Counter()
    bi: Counter = Counter()
    for rec in items:
        for w in rec.get("transliteratedWords", []):
            if not isinstance(w, str):
                continue
            w = w.strip()
            if not w or any(c in w for c in "[]?…·*"):
                continue
            syls = [s.lower() for s in w.split("-") if s]
            if len(syls) >= 2 and all(re.fullmatch(r"[a-z]{1,2}[aeiou]|[aeiou]", s) for s in syls):
                la_words.add(tuple(syls))
    for wt in sorted(la_words):
        for s in wt:
            uni[s] += 1
        for a, b in zip(wt, wt[1:]):
            bi[(a, b)] += 1
    tot_u = sum(uni.values())
    tot_b = sum(bi.values())
    V = max(len(uni), 1)

    def score_words(raw_ch_words: list[tuple[str, ...]], val_map: dict[str, str]) -> tuple[float, int, int]:
        pmis = []
        n_readable = 0
        n_exact_la = 0
        for wt in raw_ch_words:
            if all(s in val_map for s in wt):
                dec = tuple(val_map[s] for s in wt)
                n_readable += 1
                if dec in la_words:
                    n_exact_la += 1
            for a, b in zip(wt, wt[1:]):
                if a in val_map and b in val_map:
                    sa, sb = val_map[a], val_map[b]
                    pa = (uni[sa] + 0.5) / (tot_u + 0.5 * V)
                    pb = (uni[sb] + 0.5) / (tot_u + 0.5 * V)
                    # Backoff-smoothed PMI: unseen bigrams (bi == 0) get constant ratio k / (tot_b + k),
                    # preventing quadratic rare-unigram inflation when corruptions draw rare syllables.
                    k_prior = 5.0
                    pab = (bi.get((sa, sb), 0) + k_prior * pa * pb) / (tot_b + k_prior)
                    pmis.append(math.log2(pab / (pa * pb)))
        return (statistics.mean(pmis) if pmis else 0.0), n_readable, n_exact_la

    return la_words, sorted(uni.keys()), score_words


def run_l3_corruption_curve(
    ch_all_words: list[tuple[str, ...]],
    raw_affix_all: dict,
    base_map: dict[str, str],
    la_vocab: list[str],
    score_bigram_fn,
    syl_to_key: dict[str, tuple[str, str]],
    models: dict[str, mi.BoundAffixModel],
    n_draws: int = 20,
    seed: int = SEED_DEFAULT,
) -> list[dict]:
    """CH-Test L3: Corrupt 0%, 10%, 20%, 30% of CH sign assignments and measure signal decay."""
    rng = random.Random(seed)
    keys = sorted(base_map.keys())
    null_pmis = []
    vals_list = [base_map[k] for k in keys]
    for _ in range(500):
        sh = vals_list[:]
        rng.shuffle(sh)
        pmi_s, _, _ = score_bigram_fn(ch_all_words, dict(zip(keys, sh)))
        null_pmis.append(pmi_s)
    mu_null = statistics.mean(null_pmis)
    sd_null = statistics.stdev(null_pmis) or 1e-6

    curve = []
    for rate in (0.0, 0.10, 0.20, 0.30):
        n_corrupt = int(round(len(keys) * rate))
        draws = 1 if n_corrupt == 0 else n_draws
        zs = []
        exact_hits = []
        sem_wins = 0
        sem_margins = []
        for d in range(draws):
            cmap = dict(base_map)
            if n_corrupt > 0:
                chosen = rng.sample(keys, n_corrupt)
                for ck in chosen:
                    pool = [v for v in la_vocab if v != cmap[ck]]
                    cmap[ck] = rng.choice(pool)
            pmi_v, _, n_hit = score_bigram_fn(ch_all_words, cmap)
            zs.append((pmi_v - mu_null) / sd_null)
            exact_hits.append(n_hit)
            ti = score_projected_affix_feats(raw_affix_all, cmap, syl_to_key, models, n_perm=500, seed=seed + d)
            if ti["winner_joint_cv"] == "semitic":
                sem_wins += 1
            sem_margins.append(ti["families"]["semitic"]["margin_obs"])
        curve.append(
            {
                "corruption_rate": f"{int(rate * 100)}%",
                "n_signs_corrupted": n_corrupt,
                "mean_la_bigram_z": round(statistics.mean(zs), 2),
                "mean_exact_la_word_hits": round(statistics.mean(exact_hits), 2),
                "test_i_semitic_win_rate": round(sem_wins / draws, 3),
                "test_i_mean_semitic_margin": round(statistics.mean(sem_margins), 2),
            }
        )
    return curve


def run_suite(
    *,
    seed: int = SEED_DEFAULT,
    perms: int = 5000,
    lb_perms: int = 2000,
    power_draws: int = 20,
    power_perms: int = 600,
    l3_draws: int = 20,
    holdout_perms: int = 1000,
) -> dict:
    """Execute the full deterministic Cretan Hieroglyphic evaluation suite."""
    t0 = time.time()
    manifest = build_manifest()
    tables, signs = r.load_tables(), lid.sign_keys()
    alphabet = sorted(signs)
    syl_to_key = build_syl_to_key(signs)

    fam_train, _ = mi.load_family_splits(tables, signs, mode="omission")
    models = {
        fam: mi.BoundAffixModel(mi.extract_bound_affixes(mi._cap_types(words)), alphabet)
        for fam, words in sorted(fam_train.items())
    }

    lb_docs, _ = lid.linear_b_docs(signs)
    lb_words = pilot.flat(lb_docs)
    la_docs, _ = kk.load_linear_a_strict_words(LA_CORPUS_PATH)
    la_words_keys = [w for _, ws in la_docs for w in ws]

    cal_lb_full = mi.evaluate_corpus(lb_words, models, n_perm=lb_perms, seed=seed)
    exp14, exp24, ch_all, ch_clay, ch_chic, ch_post = load_ch_split()
    n_ch = len(ch_all)

    power_lb = ch_power_calibration(
        lb_words, "greek", models, n_ch, [12, 20, 24, 0], n_draws=power_draws, n_perm=power_perms, seed=seed
    )
    power_la = ch_power_calibration(
        la_words_keys, "semitic", models, n_ch, [12, 20, 24, 0], n_draws=power_draws, n_perm=power_perms, seed=seed + 1
    )

    raw_all = extract_raw_ch_affix_pairs(ch_all)
    raw_clay = extract_raw_ch_affix_pairs(ch_clay)
    raw_chic = extract_raw_ch_affix_pairs(ch_chic)
    raw_post = extract_raw_ch_affix_pairs(ch_post)

    ch_exp14_words = [tuple(syl_to_key[exp14[s]] for s in w) for w in ch_all if all(s in exp14 and exp14[s] in syl_to_key for s in w)]
    ch_exp24_words = [tuple(syl_to_key[exp24[s]] for s in w) for w in ch_all if all(s in exp24 and exp24[s] in syl_to_key for s in w)]
    test_i_exp14_strict = mi.evaluate_corpus(ch_exp14_words, models, n_perm=perms, seed=seed)
    test_i_exp24_strict = mi.evaluate_corpus(ch_exp24_words, models, n_perm=perms, seed=seed)

    test_i_proj_exp14 = score_projected_affix_feats(raw_all, exp14, syl_to_key, models, n_perm=perms, seed=seed)
    test_i_proj_exp24 = score_projected_affix_feats(raw_all, exp24, syl_to_key, models, n_perm=perms, seed=seed)
    test_i_proj_clay24 = score_projected_affix_feats(raw_clay, exp24, syl_to_key, models, n_perm=perms, seed=seed)

    _, la_vocab, score_bigram_fn = load_la_bigram_scorer()
    l3_exp14 = run_l3_corruption_curve(ch_all, raw_all, exp14, la_vocab, score_bigram_fn, syl_to_key, models, n_draws=l3_draws, seed=seed)
    l3_exp24 = run_l3_corruption_curve(ch_all, raw_all, exp24, la_vocab, score_bigram_fn, syl_to_key, models, n_draws=l3_draws, seed=seed + 10)

    chic_set = set(ch_chic)
    ch_post_unseen = [w for w in ch_post if w not in chic_set]
    chic_pmi, chic_rd, chic_hits = score_bigram_fn(ch_chic, exp24)
    post_pmi, post_rd, post_hits = score_bigram_fn(ch_post, exp24)
    unseen_pmi, unseen_rd, unseen_hits = score_bigram_fn(ch_post_unseen, exp24)
    rng = random.Random(seed + 99)
    e24_keys = sorted(exp24.keys())
    e24_vals = [exp24[k] for k in e24_keys]
    post_null = []
    unseen_null = []
    for _ in range(holdout_perms):
        sh = e24_vals[:]
        rng.shuffle(sh)
        sh_map = dict(zip(e24_keys, sh))
        p_s, _, _ = score_bigram_fn(ch_post, sh_map)
        u_s, _, _ = score_bigram_fn(ch_post_unseen, sh_map)
        post_null.append(p_s)
        unseen_null.append(u_s)
    post_mu = statistics.mean(post_null)
    post_sd = statistics.stdev(post_null) or 1e-6
    post_z = (post_pmi - post_mu) / post_sd
    post_p = (sum(1 for x in post_null if x >= post_pmi - 1e-12) + 1) / (len(post_null) + 1)
    unseen_mu = statistics.mean(unseen_null)
    unseen_sd = statistics.stdev(unseen_null) or 1e-6
    unseen_z = (unseen_pmi - unseen_mu) / unseen_sd
    unseen_p = (sum(1 for x in unseen_null if x >= unseen_pmi - 1e-12) + 1) / (len(unseen_null) + 1)

    chic_top_pre = {s for s, _ in raw_chic["top_prefix_signs"][:5]}
    chic_top_suf = {s for s, _ in raw_chic["top_suffix_signs"][:5]}
    post_init_check = sum(1 for w in ch_post if w[0] in chic_top_pre)
    post_fin_check = sum(1 for w in ch_post if w[-1] in chic_top_suf)

    holdout = {
        "chic_train_types": len(ch_chic),
        "post_chic_holdout_types": len(ch_post),
        "post_chic_overlap_with_chic": len(ch_post) - len(ch_post_unseen),
        "post_chic_unseen_types": len(ch_post_unseen),
        "chic_pre_rate": raw_chic["pre_rate"],
        "post_chic_pre_rate": raw_post["pre_rate"],
        "chic_exp24_bigram_pmi": round(chic_pmi, 4),
        "chic_exp24_exact_la_hits": f"{chic_hits}/{chic_rd}",
        "post_chic_exp24_bigram_pmi": round(post_pmi, 4),
        "post_chic_bigram_null_mean": round(post_mu, 4),
        "post_chic_bigram_z": round(post_z, 2),
        "post_chic_bigram_p": round(post_p, 4),
        "post_chic_exp24_exact_la_hits": f"{post_hits}/{post_rd}",
        "post_chic_unseen_exp24_bigram_pmi": round(unseen_pmi, 4),
        "post_chic_unseen_bigram_null_mean": round(unseen_mu, 4),
        "post_chic_unseen_bigram_z": round(unseen_z, 2),
        "post_chic_unseen_bigram_p": round(unseen_p, 4),
        "post_chic_unseen_exp24_exact_la_hits": f"{unseen_hits}/{unseen_rd}",
        "chic_top5_prefixes_seen_initial_in_post": f"{post_init_check}/{len(ch_post)} ({100*post_init_check/max(len(ch_post),1):.1f}%)",
        "chic_top5_suffixes_seen_final_in_post": f"{post_fin_check}/{len(ch_post)} ({100*post_fin_check/max(len(ch_post),1):.1f}%)",
    }

    negative_controls = [
        {"control": "CH->LA Pictographic Acrophony (Test L4)", "result": "3/20 frozen Semitic object names match C-series (p ~ 0.31)", "status": "NULL_PREREGISTERED"},
        {"control": "Unvalued-Sign Bigram-LLO Domino Saturation", "result": "0/25 remaining unvalued CH signs pass p_MC < 0.05; ta-hub pulls 10 signs, all rejected", "status": "SATURATION_CEILING"},
        {"control": "4-Family Coarse Consonant-Grid Sweep", "result": "0 unvalued CH signs pass p < 0.05 against Ugaritic/Luwian/Egyptian", "status": "SATURATION_CEILING"},
        {"control": "CH Fraction Linear Solver", "result": "Underconstrained linear system (precedence hierarchy verified, exact values bounded)", "status": "INSUFFICIENT_CONSTRAINTS"},
        {"control": "Cross-Palace Simulated Annealing Calibration", "result": "Linear B Pylos->Knossos (12% >=3-syl overlap) collapses to 6.7% exact CV (FDR 90.5%)", "status": "STOP_GATE_TRIGGERED"},
        {"control": "Protopalatial LA Stratigraphy (MM II-IIIA)", "result": "n = 38 clean types; size-matched delta_strat p = 0.26 (GORILA) / p = 1.00 (SigLA)", "status": "UNDERPOWERED_NULL"},
    ]

    return {
        "manifest": manifest,
        "generated_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "seed": seed,
        "parameters": {
            "perms": perms,
            "lb_perms": lb_perms,
            "power_draws": power_draws,
            "power_perms": power_perms,
            "l3_draws": l3_draws,
            "holdout_perms": holdout_perms,
        },
        "corpora_counts": {
            "exp14_core_signs": len(exp14),
            "exp24_exploratory_signs": len(exp24),
            "ch_all_non_emblem_types": len(ch_all),
            "ch_clay_types": len(ch_clay),
            "ch_chic_types": len(ch_chic),
            "ch_post_chic_types": len(ch_post),
        },
        "trained_family_pre_rates": {f: round(m.p_pre, 4) for f, m in models.items()},
        "ch_calibrate": {
            "linear_b_full_gate": {
                "winner": cal_lb_full["winner_joint_cv"],
                "greek_M": cal_lb_full["families"]["greek"]["margin_obs"],
                "greek_p_M": cal_lb_full["families"]["greek"]["p_margin_perm"],
                "pass": cal_lb_full["winner_joint_cv"] == "greek" and cal_lb_full["families"]["greek"]["p_margin_perm"] <= 0.05,
            },
            "downsampled_lb_n281_power_curve": power_lb,
            "downsampled_la_n281_power_curve": power_la,
        },
        "ch_test_i": {
            "view_a_raw_polarity_all": {k: v for k, v in raw_all.items() if k not in ("pre_signs_raw", "suf_signs_raw", "pair_details")},
            "view_a_raw_polarity_clay": {k: v for k, v in raw_clay.items() if k not in ("pre_signs_raw", "suf_signs_raw", "pair_details")},
            "view_b_exp14_strict_words": test_i_exp14_strict,
            "view_c_exp24_strict_words": test_i_exp24_strict,
            "view_d_raw_affix_proj_exp14": test_i_proj_exp14,
            "view_d_raw_affix_proj_exp24": test_i_proj_exp24,
            "view_d_raw_affix_proj_clay24": test_i_proj_clay24,
        },
        "ch_test_l3": {"exp14_corruption_curve": l3_exp14, "exp24_corruption_curve": l3_exp24},
        "ch_holdout": holdout,
        "honest_negative_controls": negative_controls,
        "elapsed_seconds": round(time.time() - t0, 2),
    }


def cmd_manifest() -> int:
    print(json.dumps(build_manifest(), indent=2, ensure_ascii=False))
    return 0


def cmd_check(ledger_path: Path) -> int:
    ledger = json.loads(ledger_path.read_text(encoding="utf-8"))
    live = build_manifest()
    recorded = ledger.get("manifest") or {}
    pol = recorded.get("policy") or {}
    if pol.get("merge_into_linear_a") is not False:
        print("FAIL: merge_into_linear_a policy flag must be false", file=sys.stderr)
        return 1
    if pol.get("promotion_allowed") is not False:
        print("FAIL: promotion_allowed policy flag must be false", file=sys.stderr)
        return 1
    if pol.get("exp24_status") != "EXPLORATORY":
        print("FAIL: exp24_status policy flag must be EXPLORATORY", file=sys.stderr)
        return 1
    if recorded.get("corpus_profile") != live["corpus_profile"]:
        print(
            f"FAIL: corpus_profile mismatch (ledger={recorded.get('corpus_profile')!r}, live={live['corpus_profile']!r})",
            file=sys.stderr,
        )
        return 1
    mismatches = []
    for k, live_info in live["inputs"].items():
        rec_info = (recorded.get("inputs") or {}).get(k)
        if not rec_info or rec_info.get("sha256") != live_info["sha256"]:
            mismatches.append(k)
    rec_opt = recorded.get("optional_ane_inputs") or {}
    if set(rec_opt.keys()) != set(live["optional_ane_inputs"].keys()):
        mismatches.append("optional_ane_inputs_keys")
    else:
        for k, live_info in live["optional_ane_inputs"].items():
            if rec_opt[k].get("sha256") != live_info["sha256"]:
                mismatches.append(k)
    if mismatches:
        print(f"FAIL: input SHA-256 mismatch on {mismatches}", file=sys.stderr)
        return 1
    gate = (ledger.get("ch_calibrate") or {}).get("linear_b_full_gate") or {}
    if not gate.get("pass") or gate.get("winner") != "greek" or float(gate.get("greek_p_M", 1.0)) > 0.05:
        print("FAIL: Linear B full calibration gate did not pass", file=sys.stderr)
        return 1
    n_pins = len(live["inputs"]) + len(live["optional_ane_inputs"])
    print(
        f"OK: {n_pins}/{n_pins} input SHA-256 pins verified ({live['corpus_profile']}) | "
        f"LB gate PASS (greek M={gate['greek_M']:+.2f}, p_M={gate['greek_p_M']:.5f}) | "
        f"CH n={ledger['corpora_counts']['ch_all_non_emblem_types']}"
    )
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Cretan Hieroglyphic deterministic statistical evaluation suite.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("manifest", help="Print SHA-256 manifest of all shipped inputs.")

    p_run = sub.add_parser("run", help="Run the full deterministic CH evaluation suite.")
    p_run.add_argument("--seed", type=int, default=SEED_DEFAULT)
    p_run.add_argument("--perms", type=int, default=5000)
    p_run.add_argument("--lb-perms", type=int, default=2000)
    p_run.add_argument("--power-draws", type=int, default=20)
    p_run.add_argument("--power-perms", type=int, default=600)
    p_run.add_argument("--l3-draws", type=int, default=20)
    p_run.add_argument("--holdout-perms", type=int, default=1000)
    p_run.add_argument("--out", type=Path, default=None, help="Optional JSON ledger output path.")

    p_chk = sub.add_parser("check", help="Verify a pinned JSON ledger against live input SHA-256 hashes.")
    p_chk.add_argument("--ledger", type=Path, required=True)

    args = ap.parse_args(argv)
    if args.cmd == "manifest":
        return cmd_manifest()
    if args.cmd == "check":
        return cmd_check(args.ledger)
    if args.cmd == "run":
        payload = run_suite(
            seed=args.seed,
            perms=args.perms,
            lb_perms=args.lb_perms,
            power_draws=args.power_draws,
            power_perms=args.power_perms,
            l3_draws=args.l3_draws,
            holdout_perms=args.holdout_perms,
        )
        if args.out:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            print(f"Wrote ledger: {args.out} ({payload['elapsed_seconds']}s)")
        else:
            print(json.dumps(payload, indent=2, ensure_ascii=False))
        return 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
