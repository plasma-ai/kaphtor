#!/usr/bin/env python3
"""Validate data/share-alike/linear-b/linear_b_onomasticon.json, overrides, MANIFEST, and firewall."""
from __future__ import annotations

import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
    __package__ = "tools.linear_a.validation"

from ...paths import LINEAR_A_DATA, LINEAR_B_DATA, NotInCheckout, require
from ..linear_b_comparisons import validate_compared_forms

REQUIRED_TOP_KEYS = {
    "schema_version",
    "description",
    "authors",
    "policy",
    "sources",
    "name_types",
    "name_categories",
    "genders",
    "language_affiliations",
    "greek_certainty_levels",
    "stats",
    "entries",
}
REQUIRED_ENTRY_KEYS = {
    "token", "intact", "name_type", "greek_certainty", "language_affiliation",
    "confidence_tier", "provenance", "sites", "prosopographical_slices", "undeciphered_signs",
}

VALID_NAME_TYPES = {
    "MN", "WN", "PN", "TN", "ethn", "DN", "patronymic", "oxen", "uncertain_name",
}
VALID_NAME_CATEGORIES = {
    "personal_name", "place_name", "theonym", "ethnonym", "patronymic", "ox_name", "uncertain_name",
}
VALID_GENDERS = {"male", "female", "mixed", "unspecified", None}
NAME_TYPE_TO_CATEGORY = {
    "MN": "personal_name",
    "WN": "personal_name",
    "PN": "personal_name",
    "TN": "place_name",
    "DN": "theonym",
    "ethn": "ethnonym",
    "patronymic": "patronymic",
    "oxen": "ox_name",
    "uncertain_name": "uncertain_name",
}
VALID_GREEK_CERTAINTY = {"unhedged", "hedged", "footnote_only", "none"}
VALID_LANGUAGE_AFFILIATIONS = {
    "mycenaean_greek", "aegean", "anatolian", "semitic",
    "egyptian", "cypriot", "hurrian", "unknown",
}
VALID_CONFIDENCE_TIERS = {"CONFIRMED", "PROBABLE", "CANDIDATE", "SPECULATIVE", "UNANALYZED"}
VALID_PROVENANCE = {"auto_seeded", "override_curated", "adjudicated"}
RIVAL_LABEL = re.compile(r"Rival\b[^:]*:")
VALID_DMIC_FAMILIES = {"anatolian", "semitic", "egyptian", "cypriot", "hurrian", "aegean"}
VALID_LA_MATCH_TYPES = {"exact", "exact_lexicon", "stem_variant"}
LANDMARK_EXACT_OVERLAPS = {"pa-i-to", "se-to-i-ja", "su-ki-ri-ta", "da-i-pi-ta", "pa-de"}
REQUIRED_RECOVERED_ENTRIES = {
    "e-te-wo-ke-re-we-i-jo", "ku-sa-me-ni-jo", "da-pu2-ri-to-jo",
    "ko-*18", "ra-wa-ni-jo", "ko-ro-su-ka", "da-qo-ta",
}
BANNED_NON_NAME_LEAKS = {
    "-qe", "da-mo", "do-so-mo", "di-do-si", "e-pi-de-da-to", "a-ko-ra", "a-te-u-ke",
    "na-ti", "ai-ku-pi-ti-jo", "ku-ro1", "ku-ro₁", "a-gi-ro", "az-ne-u-te",
    "a-ka-pa-no", "da-pu-ri-to-jo",
    "a-de-te-re", "i-je-re-wo", "ka-ke-u-si", "ke-se-nu-wi-ja",
    "po-pu-ro2", "me-ka-ro-de", "ki-wa-ra", "wi-ri-ne-u",
}
FORBIDDEN_CLOSED_PROSE_FIELDS: dict[str, tuple[str, ...]] = {
    "dmic": ("classification", "non_greek_excerpts"),
    "dmic_supl_2020": ("classification", "non_greek_excerpts"),
    "killen_2024": ("gloss",),
    "nakassis_2013": ("summary", "identification"),
    "vc1956": ("interpretation",),
    "linearb_xyz": ("gloss",),
}


def recompute_stats(entries: list[dict[str, Any]]) -> dict[str, Any]:
    intact = [e for e in entries if e["intact"]]
    by_type: Counter[str] = Counter()
    by_type_intact: Counter[str] = Counter()
    by_cat: Counter[str] = Counter()
    by_cat_intact: Counter[str] = Counter()
    by_gender_intact: Counter[str] = Counter()
    by_greek: Counter[str] = Counter()
    by_greek_intact: Counter[str] = Counter()
    by_aff: Counter[str] = Counter()
    by_aff_intact: Counter[str] = Counter()
    by_site_intact: Counter[str] = Counter()
    by_slice_intact: Counter[str] = Counter()
    by_tier: Counter[str] = Counter()
    by_prov: Counter[str] = Counter()
    la_overlap_counts: Counter[str] = Counter()
    dmic_body_tags: Counter[str] = Counter()
    dmic_fn_tags: Counter[str] = Counter()
    by_morph_intact: Counter[str] = Counter()
    killen_matched = 0
    dmic_supl_matched = 0
    suppressed_count = 0
    nakassis_matched = 0
    nakassis_roles: Counter[str] = Counter()
    undeciphered_intact = 0
    kn_zero_greek = 0
    kn_intact_pn = 0
    py_zero_greek = 0
    py_intact_pn = 0

    for e in entries:
        for t in e["name_type"]:
            by_type[t] += 1
        for c in e.get("name_categories") or []:
            by_cat[c] += 1
        by_greek[e["greek_certainty"]] += 1
        by_aff[e["language_affiliation"]] += 1
        by_tier[e["confidence_tier"]] += 1
        by_prov[e["provenance"]] += 1
        if e.get("suppressed_in_dmic_supl_2020"):
            suppressed_count += 1
        auth = e.get("authority_citations") or {}
        dm = auth.get("dmic") or {}
        ds = auth.get("dmic_supl_2020") or {}
        if ds:
            dmic_supl_matched += 1
        for tag in sorted(set((dm.get("body_family_tags") or []) + (ds.get("body_family_tags") or []))):
            dmic_body_tags[tag] += 1
        for tag in sorted(set((dm.get("footnote_family_tags") or []) + (ds.get("footnote_family_tags") or []))):
            dmic_fn_tags[tag] += 1
        if auth.get("killen_2024"):
            killen_matched += 1
        nak = auth.get("nakassis_2013")
        if nak:
            nakassis_matched += 1
            for r in nak.get("roles") or []:
                nakassis_roles[r] += 1

    for e in intact:
        for t in e["name_type"]:
            by_type_intact[t] += 1
        for c in e.get("name_categories") or []:
            by_cat_intact[c] += 1
        by_gender_intact[e.get("gender") or "null"] += 1
        by_greek_intact[e["greek_certainty"]] += 1
        by_aff_intact[e["language_affiliation"]] += 1
        for s in e["sites"]:
            by_site_intact[s] += 1
        for sl in e["prosopographical_slices"]:
            by_slice_intact[sl] += 1
        for mt in e.get("morphological_tags") or []:
            by_morph_intact[mt] += 1
        if e["undeciphered_signs"] and not e.get("suppressed_in_dmic_supl_2020"):
            undeciphered_intact += 1
        lc = e.get("la_counterpart")
        if lc:
            la_overlap_counts[lc["match_type"]] += 1
        is_pn = bool(set(e["name_type"]) & {"MN", "WN", "PN"}) and not e.get("suppressed_in_dmic_supl_2020")
        if is_pn:
            if "KN" in e["sites"]:
                kn_intact_pn += 1
                if e["greek_certainty"] == "none":
                    kn_zero_greek += 1
            if "PY" in e["sites"]:
                py_intact_pn += 1
                if e["greek_certainty"] == "none":
                    py_zero_greek += 1

    return {
        "total": len(entries),
        "intact": len(intact),
        "fragmentary_or_editorial": len(entries) - len(intact),
        "suppressed_in_dmic_supl_2020": suppressed_count,
        "by_name_type": dict(sorted(by_type.items())),
        "by_name_type_intact": dict(sorted(by_type_intact.items())),
        "by_name_category": dict(sorted(by_cat.items())),
        "by_name_category_intact": dict(sorted(by_cat_intact.items())),
        "by_gender_intact": dict(sorted(by_gender_intact.items())),
        "by_greek_certainty": dict(sorted(by_greek.items())),
        "by_greek_certainty_intact": dict(sorted(by_greek_intact.items())),
        "by_language_affiliation": dict(sorted(by_aff.items())),
        "by_language_affiliation_intact": dict(sorted(by_aff_intact.items())),
        "by_site_intact": dict(by_site_intact.most_common()),
        "by_prosopographical_slice_intact": dict(sorted(by_slice_intact.items())),
        "by_confidence_tier": dict(sorted(by_tier.items())),
        "by_provenance": dict(sorted(by_prov.items())),
        "dmic_fulltext_body_tags": dict(sorted(dmic_body_tags.items())),
        "dmic_fulltext_footnote_tags": dict(sorted(dmic_fn_tags.items())),
        "dmic_supl_2020_matched": dmic_supl_matched,
        "killen_2024_matched": killen_matched,
        "nakassis_2013_matched": nakassis_matched,
        "nakassis_2013_by_role": dict(nakassis_roles.most_common()),
        "by_morphological_tag_intact": dict(sorted(by_morph_intact.items())),
        "undeciphered_sign_entries_intact": undeciphered_intact,
        "la_counterpart_matches_intact": dict(sorted(la_overlap_counts.items())),
        "benchmarks": {
            "kn_intact_pn": kn_intact_pn,
            "kn_intact_pn_zero_greek": kn_zero_greek,
            "kn_intact_pn_zero_greek_pct": round(100 * kn_zero_greek / kn_intact_pn, 1) if kn_intact_pn else 0.0,
            "py_intact_pn": py_intact_pn,
            "py_intact_pn_zero_greek": py_zero_greek,
            "py_intact_pn_zero_greek_pct": round(100 * py_zero_greek / py_intact_pn, 1) if py_intact_pn else 0.0,
        },
    }


def check_payload(
    data: dict[str, Any],
    ov_data: dict[str, Any],
    la_ono_toks: set[str] | None = None,
    la_lex_toks: set[str] | None = None,
    *,
    strict_corpus_thresholds: bool = True,
) -> list[tuple[str, bool, str]]:
    """Run deterministic invariants over parsed Linear B onomasticon + overrides payloads."""
    results: list[tuple[str, bool, str]] = []

    def add(name: str, ok: bool, detail: str) -> None:
        results.append((name, ok, detail))

    missing_top = sorted(REQUIRED_TOP_KEYS - set(data.keys()))
    add(
        "required_top_level_keys",
        not missing_top,
        f"{len(REQUIRED_TOP_KEYS)} keys" if not missing_top else f"missing={missing_top}",
    )
    add(
        "sole_attribution",
        data.get("authors") == "di Mino" and ov_data.get("authors") == "di Mino",
        f"authors={data.get('authors')!r}",
    )

    entries = data.get("entries", [])
    if not isinstance(entries, list):
        entries = []
    add("entries_non_empty", len(entries) > 0, f"count={len(entries)}")

    # The checks below read these keys directly: a malformed entry fails this check and is left out of them.
    malformed = {i for i, e in enumerate(entries) if not isinstance(e, dict) or not REQUIRED_ENTRY_KEYS <= e.keys()}
    add(
        "required_entry_keys",
        not malformed,
        f"{len(REQUIRED_ENTRY_KEYS)} keys" if not malformed else f"malformed_entries={sorted(malformed)[:10]}",
    )
    entries = [e for i, e in enumerate(entries) if i not in malformed]

    tokens = [e.get("token") for e in entries]
    tok_counts = Counter(tokens)
    dupes = [t for t, c in tok_counts.items() if c > 1]
    empty_toks = sum(1 for t in tokens if not t)
    add("unique_token_keys", not dupes and empty_toks == 0, f"unique={len(tok_counts)}, dupes={len(dupes)}")

    by_tok = {e["token"]: e for e in entries if e.get("token")}
    leaks = sorted(BANNED_NON_NAME_LEAKS & set(by_tok.keys()))
    add("no_banned_non_name_or_ocr_leaks", not leaks, f"leaks={leaks}")

    bad_nt, bad_nc, bad_gender, bad_gc, bad_aff, bad_tier, bad_prov, bad_dmic_tag = [], [], [], [], [], [], [], []
    null_lb_key, non_ascii_intact, bad_freq_sum, bad_h124_rct = [], [], [], []
    closed_prose_leaks, firewall_leaks, bad_la_refs, frag_with_la = [], [], [], []
    exact_la: set[str] = set()

    for e in entries:
        tok = e["token"]
        nts = e.get("name_type")
        if not isinstance(nts, list) or not nts or any(t not in VALID_NAME_TYPES for t in nts):
            bad_nt.append(tok)
        ncs = e.get("name_categories")
        expected_ncs = {NAME_TYPE_TO_CATEGORY[t] for t in (nts or []) if t in NAME_TYPE_TO_CATEGORY}
        if (
            not isinstance(ncs, list)
            or not ncs
            or any(c not in VALID_NAME_CATEGORIES for c in ncs)
            or set(ncs) != expected_ncs
        ):
            bad_nc.append(tok)
        g = e.get("gender")
        expected_g = (
            "mixed" if ("MN" in (nts or []) and "WN" in (nts or []))
            else "male" if "MN" in (nts or [])
            else "female" if "WN" in (nts or [])
            else "unspecified" if "PN" in (nts or [])
            else None
        )
        if g not in VALID_GENDERS or g != expected_g:
            bad_gender.append(tok)
        if e.get("greek_certainty") not in VALID_GREEK_CERTAINTY:
            bad_gc.append(tok)
        if e.get("language_affiliation") not in VALID_LANGUAGE_AFFILIATIONS:
            bad_aff.append(tok)
        if e.get("confidence_tier") not in VALID_CONFIDENCE_TIERS:
            bad_tier.append(tok)
        if e.get("provenance") not in VALID_PROVENANCE:
            bad_prov.append(tok)
        if not isinstance(e.get("lb_key"), str):
            null_lb_key.append(tok)
        if e.get("intact") and not tok.isascii():
            non_ascii_intact.append(tok)
        if sum((e.get("site_counts") or {}).values()) != e.get("frequency"):
            bad_freq_sum.append(tok)
        if (
            "KN" in (e.get("sites") or [])
            and any(str(h).upper().lstrip("H").startswith("124") for h in (e.get("scribal_hands") or []))
            and "kn_rct" not in (e.get("prosopographical_slices") or [])
        ):
            bad_h124_rct.append(tok)
        auth = e.get("authority_citations") or {}
        for src_key in ("dmic", "dmic_supl_2020"):
            dm = auth.get(src_key) or {}
            for t in (dm.get("body_family_tags") or []) + (dm.get("footnote_family_tags") or []):
                if t not in VALID_DMIC_FAMILIES:
                    bad_dmic_tag.append(f"{tok}:{src_key}:{t}")
        for src_key, forbidden_fields in FORBIDDEN_CLOSED_PROSE_FIELDS.items():
            block = auth.get(src_key)
            if isinstance(block, dict):
                for fld in forbidden_fields:
                    if fld in block:
                        closed_prose_leaks.append(f"{tok}:{src_key}.{fld}")
        if e.get("provenance") == "auto_seeded" and "la_" in (e.get("affiliation_evidence") or ""):
            firewall_leaks.append(tok)
        lc = e.get("la_counterpart")
        if lc is not None:
            if not e["intact"]:
                frag_with_la.append(tok)
            if lc.get("match_type") not in VALID_LA_MATCH_TYPES:
                bad_la_refs.append(f"{tok}:match_type")
            if la_ono_toks is not None and lc.get("la_onomasticon_ref") and lc["la_onomasticon_ref"] not in la_ono_toks:
                bad_la_refs.append(f"{tok}:ono_ref")
            if la_lex_toks is not None and lc.get("la_lexicon_ref") and lc["la_lexicon_ref"] not in la_lex_toks:
                bad_la_refs.append(f"{tok}:lex_ref")
            if lc.get("match_type") == "exact":
                exact_la.add(tok)

    add("vocab_name_type", not bad_nt, "all valid" if not bad_nt else f"bad={bad_nt[:5]}")
    add("vocab_name_categories_parity", not bad_nc, "all valid" if not bad_nc else f"bad={bad_nc[:5]}")
    add("vocab_gender_parity", not bad_gender, "all valid" if not bad_gender else f"bad={bad_gender[:5]}")
    add("vocab_greek_certainty", not bad_gc, "all valid" if not bad_gc else f"bad={bad_gc[:5]}")
    add("vocab_language_affiliation", not bad_aff, "all valid" if not bad_aff else f"bad={bad_aff[:5]}")
    add("vocab_confidence_tier", not bad_tier, "all valid" if not bad_tier else f"bad={bad_tier[:5]}")
    add("vocab_provenance", not bad_prov, "all valid" if not bad_prov else f"bad={bad_prov[:5]}")
    add("vocab_dmic_family_tags", not bad_dmic_tag, "all valid" if not bad_dmic_tag else f"bad={bad_dmic_tag[:5]}")
    add("no_closed_source_prose_leaks", not closed_prose_leaks, f"leaks={closed_prose_leaks[:5]}")
    add("lb_key_never_null", not null_lb_key, f"null_count={len(null_lb_key)}")
    add("intact_tokens_ascii", not non_ascii_intact, f"non_ascii={len(non_ascii_intact)}")
    add("site_counts_frequency_parity", not bad_freq_sum, f"mismatches={len(bad_freq_sum)}")
    add("kn_hand_124_in_kn_rct", not bad_h124_rct, f"missed_h124={len(bad_h124_rct)}")
    add("firewall_auto_seeded_no_la_leak", not firewall_leaks, f"leaks={firewall_leaks}")
    add(
        "la_counterpart_referential_integrity",
        not bad_la_refs and not frag_with_la,
        f"bad={len(bad_la_refs)}, frag={len(frag_with_la)}",
    )

    stored_stats = data.get("stats", {})
    recomp = recompute_stats(entries)
    mismatched_keys = [k for k, v in recomp.items() if stored_stats.get(k) != v]
    add(
        "stats_parity",
        not mismatched_keys,
        f"{len(recomp)} blocks" if not mismatched_keys else f"mismatch={mismatched_keys}",
    )

    overrides = ov_data.get("overrides", {})
    unlabelled = [
        tok
        for tok, ov in overrides.items()
        for rival in (ov.get("etymology") or {}).get("rivals") or []
        if not RIVAL_LABEL.match(rival)
    ]
    add("rivals_labelled", not unlabelled, "all labelled" if not unlabelled else f"bad={unlabelled[:5]}")

    comp_errors: list[str] = []
    comp_count = 0
    for tok, entry in by_tok.items():
        rows = entry.get("compared_forms")
        if rows is None:
            rows = []
        try:
            validate_compared_forms(tok, rows)
        except (TypeError, ValueError) as exc:
            comp_errors.append(str(exc))
            continue
        if rows != overrides.get(tok, {}).get("compared_forms", []):
            comp_errors.append(f"{tok}: mismatch with curated comparisons")
        comp_count += len(rows)
    add("compared_forms", not comp_errors, f"comparisons={comp_count}, errors={comp_errors[:10]}")

    ov_errors: list[str] = []
    for raw_tok, ov in overrides.items():
        tok = raw_tok.strip().lower()
        e = by_tok.get(tok)
        if not e:
            ov_errors.append(f"missing:{tok}")
            continue
        default_prov = "auto_seeded" if set(ov) == {"compared_forms"} else "override_curated"
        if e.get("provenance") != ov.get("provenance", default_prov):
            ov_errors.append(f"{tok}:provenance")
        for field in ("language_affiliation", "confidence_tier", "name_type", "affiliation_evidence", "greek_certainty"):
            if field in ov and e.get(field) != ov[field]:
                ov_errors.append(f"{tok}:{field}")
        if "etymology" in ov:
            for ef, ev in ov["etymology"].items():
                if e.get("etymology", {}).get(ef) != ev:
                    ov_errors.append(f"{tok}:etymology.{ef}")
        if "literature" in ov and e.get("authority_citations", {}).get("literature") != ov["literature"]:
            ov_errors.append(f"{tok}:literature")
    add("override_preservation_full", not ov_errors, f"overrides={len(overrides)}, errors={ov_errors}")

    if strict_corpus_thresholds:
        missing_rec = sorted(t for t in REQUIRED_RECOVERED_ENTRIES if t not in by_tok or not by_tok[t].get("intact"))
        add(
            "recovered_landmarks_intact",
            not missing_rec,
            f"checked={len(REQUIRED_RECOVERED_ENTRIES)}, missing={missing_rec}",
        )
        supl_ok = (
            bool((by_tok.get("ru-*18") or {}).get("suppressed_in_dmic_supl_2020"))
            and bool((by_tok.get("ra-wa-ni") or {}).get("suppressed_in_dmic_supl_2020"))
            and not bool((by_tok.get("a-ka-de") or {}).get("suppressed_in_dmic_supl_2020"))
            and not bool((by_tok.get("a-o-ri-jo") or {}).get("suppressed_in_dmic_supl_2020"))
        )
        add("dmic_supl_2020_suppression_hygiene", supl_ok, f"suppressed={recomp['suppressed_in_dmic_supl_2020']}")
        slices = stored_stats.get("by_prosopographical_slice_intact", {})
        for sl in ("kn_ap", "kn_da_dg", "kn_rct", "kn_collectors", "kn_d_dual_role"):
            c = slices.get(sl, 0)
            add(f"slice_non_empty_{sl}", c > 0, f"intact={c}")
        add(
            "authority_enrichment_coverage",
            stored_stats.get("dmic_supl_2020_matched", 0) >= 1000
            and stored_stats.get("killen_2024_matched", 0) >= 2300
            and stored_stats.get("nakassis_2013_matched", 0) >= 800,
            f"dmic_supl={stored_stats.get('dmic_supl_2020_matched')}, "
            f"killen={stored_stats.get('killen_2024_matched')}, "
            f"nakassis={stored_stats.get('nakassis_2013_matched')}",
        )
        bench = stored_stats.get("benchmarks", {})
        kn_pct = bench.get("kn_intact_pn_zero_greek_pct", 0.0)
        py_pct = bench.get("py_intact_pn_zero_greek_pct", 0.0)
        ratio = (kn_pct / py_pct) if py_pct > 0 else 0.0
        add("kn_py_zero_greek_ratio_gt_1_8x", ratio > 1.8, f"KN={kn_pct:.1f}% / PY={py_pct:.1f}% = {ratio:.2f}x")
        missing_landmarks = sorted(LANDMARK_EXACT_OVERLAPS - exact_la)
        add(
            "intact_exact_la_lb_overlaps",
            len(exact_la) >= 10 and not missing_landmarks,
            f"exact={len(exact_la)}, missing_landmarks={missing_landmarks}",
        )

    return results


def check_manifest_pins(lb_dir: Path) -> list[tuple[str, bool, str]]:
    manifest_path = require(lb_dir / "MANIFEST.json", "linear-b MANIFEST.json")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    results: list[tuple[str, bool, str]] = []
    results.append(
        (
            "manifest_merge_firewall",
            manifest.get("policy", {}).get("merge_into_linear_a") is False,
            f"merge_into_linear_a={manifest.get('policy', {}).get('merge_into_linear_a')!r}",
        )
    )
    for fname, pin in (manifest.get("files") or {}).items():
        fpath = lb_dir / fname
        if not fpath.exists():
            results.append((f"manifest_pin_{fname}", False, "missing"))
            continue
        raw = fpath.read_bytes()
        sha = hashlib.sha256(raw).hexdigest()
        ok = len(raw) == pin.get("bytes") and sha == pin.get("sha256")
        results.append((f"manifest_pin_{fname}", ok, f"bytes={len(raw)}, sha256={sha[:12]}"))
    return results


def manifest_counts(data: dict[str, Any], ov_data: dict[str, Any]) -> dict[str, int]:
    """The counts MANIFEST.json publishes, recomputed from the onomasticon and its overrides."""
    entries = data.get("entries", [])
    overrides = ov_data.get("overrides", {})
    intact = [e for e in entries if e.get("intact")]
    return {
        "total_entries": len(entries),
        "intact_entries": len(intact),
        "active_intact_entries": sum(1 for e in intact if not e.get("suppressed_in_dmic_supl_2020")),
        "fragmentary_or_editorial": len(entries) - len(intact),
        "suppressed_in_dmic_supl_2020": sum(1 for e in entries if e.get("suppressed_in_dmic_supl_2020")),
        "curated_overrides": len(overrides),
        "affiliation_overrides": sum(1 for v in overrides.values() if "language_affiliation" in v),
        "entries_with_compared_forms": sum(1 for e in entries if e.get("compared_forms")),
        "total_compared_forms": sum(len(e.get("compared_forms") or []) for e in entries),
    }


def check_manifest_counts(
    stored: dict[str, Any], data: dict[str, Any], ov_data: dict[str, Any]
) -> list[tuple[str, bool, str]]:
    recomp = manifest_counts(data, ov_data)
    off = sorted(k for k in set(stored) | set(recomp) if stored.get(k) != recomp.get(k))
    detail = f"{len(recomp)} counts" if not off else ", ".join(f"{k}: {stored.get(k)} vs {recomp.get(k)}" for k in off)
    return [("manifest_counts", not off, detail)]


def main() -> int:
    try:
        ono_path = require(LINEAR_B_DATA / "linear_b_onomasticon.json", "linear_b_onomasticon.json")
        ov_path = require(LINEAR_B_DATA / "linear_b_name_etymologies.json", "linear_b_name_etymologies.json")
        la_ono_path = require(LINEAR_A_DATA / "onomasticon.json", "onomasticon.json")
        la_lex_path = require(LINEAR_A_DATA / "lexicon.json", "lexicon.json")
        manifest_path = require(LINEAR_B_DATA / "MANIFEST.json", "linear-b MANIFEST.json")
    except NotInCheckout as e:
        print(f"stopped: {e}", file=sys.stderr)
        return 2

    data = json.loads(ono_path.read_text(encoding="utf-8"))
    ov_data = json.loads(ov_path.read_text(encoding="utf-8"))
    la_ono_toks = {e["token"] for e in json.loads(la_ono_path.read_text(encoding="utf-8")).get("entries", [])}
    la_lex_raw = json.loads(la_lex_path.read_text(encoding="utf-8")).get("entries", [])
    la_lex_toks = (
        {e.get("word") or e.get("token") for e in la_lex_raw}
        if isinstance(la_lex_raw, list)
        else set(la_lex_raw.keys())
    )

    stored_counts = json.loads(manifest_path.read_text(encoding="utf-8")).get("counts") or {}
    results = (
        check_manifest_pins(LINEAR_B_DATA)
        + check_manifest_counts(stored_counts, data, ov_data)
        + check_payload(data, ov_data, la_ono_toks=la_ono_toks, la_lex_toks=la_lex_toks, strict_corpus_thresholds=True)
    )
    for name, ok, detail in results:
        status = "PASS" if ok else "FAIL"
        print(f"{status:4s}  {name} ({detail})")
    failed = [r for r in results if not r[1]]
    print(f"\nSummary: {len(results) - len(failed)} passed, {len(failed)} failed.")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
