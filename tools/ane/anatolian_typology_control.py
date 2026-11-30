#!/usr/bin/env python3
"""T3-isolated comparative typological & acrophony control built on Anatolian Hieroglyphs.

Computes empirical, zero-LLM structural baselines from kaphtor's open Anatolian datasets:
1. 3-vowel (/a, i, u/) inventory & CV homophony audit over the 583-sign Unicode 18.0.0 signary
   (reporting both Unicode codepoint counts and deduplicated Laroche base-sign counts)
2. Dual-role (logogram + syllabogram/logosyllabogram) rate & attested Anatolian acrophony baseline
3. Thematic pictographic category distribution (Laroche A–K, M)
4. Late Bronze Age glyptic title & seal-archive baseline (BONUS_SCRIBA: 1,350 cleaned attestations /
   1,172 deduplicated personal-seal attestations, distinguishing office titles from BONUS2/VIR2/FEMINA)
5. Archaeological site chronology & language-distribution baseline (HMSI, n = 163 sites)

Epistemic boundary (T3): reads ONLY data/ane/anatolian-hieroglyphs/, data/ane/hittite-monuments/,
and data/share-alike/bonus-scriba/. Never reads Linear A data or language-identification kernels.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.paths import ANE_DATA, SHARE_ALIKE, NotInCheckout, require

NON_OFFICE_GLYPTIC_MARKERS = frozenset({
    "BONUS2",
    "BONUS2 VIR2",
    "BONUS2 FEMINA",
    "VIR2",
    "FEMINA",
})


def _strip_accents(text: str) -> str:
    return "".join(
        ch for ch in unicodedata.normalize("NFD", text)
        if unicodedata.category(ch) != "Mn"
    ).lower()


def laroche_base_id(sign_id: str) -> str:
    """Collapse graphic/allographic variant suffixes (e.g. A107A/B/C -> A107) to Laroche base sign."""
    m = re.match(r"^(A\d+)[A-Z]?$", sign_id)
    return m.group(1) if m else sign_id


def classify_reading(raw: str) -> tuple[str, str | None, str | None]:
    """Classify a UCD syllabic/logosyllabic reading into (shape, vowel_class, normalized_cell).

    Handles:
    - Dot-separated Latin logogram compounds (e.g. 'mí.regio' -> compound_or_mixed)
    - Plus-joined ligatures (e.g. 'a+tá', 'i+ra/i', 'a+ra/i', 'ra+a' -> ligature_plus)
    - Unnumbered homophone suffix '-x' / '-x?' (e.g. 'sa-x', 'ta-x?', 'a-x?', 'hwi-x', 'tara/i-x')
    - Both 'a/i' and 'i/a' underspecified vowels ('wa/i', 'kwi/a', 'zi/a', 'hwi/a')
    - Monosyllabic V, CV, CCV, VC, CVC, CV(a/i), CCV(a/i) vs. polysyllabic CVCV_or_VCV(a/i) / CVCV_or_other
    """
    clean = _strip_accents(raw).strip()
    if "." in clean:
        return "compound_or_mixed", None, None
    if "+" in clean:
        return "ligature_plus", None, None

    # Strip unnumbered-homophone notation '-x'/'-x?', trailing '?' and homophone index digits
    base = re.sub(r"-x\??$", "", clean)
    base = re.sub(r"[0-9?]+$", "", base)
    base = re.sub(r"[0-9?]+", "", base)

    if "a/i" in base or "i/a" in base:
        if re.match(r"^[bcdfghjklmnpqrstvwxyz](a/i|i/a)$", base):
            return "CV(a/i)", "a/i", base
        if re.match(r"^[bcdfghjklmnpqrstvwxyz]{2,}(a/i|i/a)$", base):
            return "CCV(a/i)", "a/i", base
        return "CVCV_or_VCV(a/i)", None, base

    if re.match(r"^[aeiou]$", base):
        return "V", base, base
    if re.match(r"^[bcdfghjklmnpqrstvwxyz][aeiou]$", base):
        return "CV", base[-1], base
    if re.match(r"^[bcdfghjklmnpqrstvwxyz]{2,}[aeiou]$", base):
        return "CCV", base[-1], base
    if re.match(r"^[aeiou][bcdfghjklmnpqrstvwxyz]+$", base):
        return "VC", base[0], base
    if re.match(r"^[bcdfghjklmnpqrstvwxyz]+[aeiou][bcdfghjklmnpqrstvwxyz]+$", base):
        return "CVC", None, base
    return "CVCV_or_other", None, base


def _has_office_title(row: dict) -> bool:
    """True if a seal row carries at least one administrative/royal office title (not solely BONUS2/VIR2/FEMINA)."""
    all_titles = ([row["title_primary"]] if row.get("title_primary") else []) + list(row.get("titles_additional") or [])
    if not all_titles:
        return False
    for t in all_titles:
        norm = re.sub(r"\s+", " ", t.strip().upper())
        if norm and norm not in NON_OFFICE_GLYPTIC_MARKERS:
            return True
    return False


def load_dual_role_signs(ane_base: Path | None = None) -> list[dict]:
    """Load only signary.json and return all dual-role (logogram + phonetic) signs."""
    ane_root = ane_base if ane_base is not None else ANE_DATA
    signary = json.loads(
        require(ane_root / "anatolian-hieroglyphs" / "signary.json", "anatolian-hieroglyphs").read_text(encoding="utf-8")
    )
    return [r for r in signary["signs"] if r["logograms"] and (r["syllabic_values"] or r["logosyllabic_values"])]


def compute_typology_report(
    ane_base: Path | None = None,
    sa_base: Path | None = None,
) -> dict:
    ane_root = ane_base if ane_base is not None else ANE_DATA
    sa_root = sa_base if sa_base is not None else SHARE_ALIKE

    signary = json.loads(
        require(ane_root / "anatolian-hieroglyphs" / "signary.json", "anatolian-hieroglyphs").read_text(encoding="utf-8")
    )
    monuments = json.loads(
        require(ane_root / "hittite-monuments" / "monuments.json", "hittite-monuments").read_text(encoding="utf-8")
    )
    seals = json.loads(
        require(sa_root / "bonus-scriba" / "names_in_seals.json", "bonus-scriba").read_text(encoding="utf-8")
    )

    signs = signary["signs"]
    total = len(signs)

    # 1. Dual-role (logogram + phonetic) audit — both codepoint and Laroche base-sign levels
    logogram_signs = [r for r in signs if r["logograms"]]
    phonetic_signs = [r for r in signs if r["syllabic_values"] or r["logosyllabic_values"]]
    dual_role = [r for r in signs if r["logograms"] and (r["syllabic_values"] or r["logosyllabic_values"])]

    base_logo = {laroche_base_id(r["id"]) for r in logogram_signs}
    base_phon = {laroche_base_id(r["id"]) for r in phonetic_signs}
    base_dual = {laroche_base_id(r["id"]) for r in dual_role}

    # 2. Syllabic shape, vowel inventory (/a, i, u/ check), and CV homophony
    shapes: Counter[str] = Counter()
    monosyllabic_vowels: Counter[str] = Counter()
    all_non_compound_vowel_chars: Counter[str] = Counter()
    cv_codepoints: dict[str, set[str]] = {}
    cv_base_signs: dict[str, set[str]] = {}
    ai_codepoints: set[str] = set()
    eo_exceptions: list[dict] = []
    reading_count = 0

    for r in signs:
        sid = r["id"]
        bid = laroche_base_id(sid)
        for val in r["syllabic_values"] + r["logosyllabic_values"]:
            reading_count += 1
            shape, vclass, cell = classify_reading(val)
            shapes[shape] += 1
            if vclass:
                monosyllabic_vowels[vclass] += 1
            if shape in {"CV(a/i)", "CCV(a/i)"}:
                ai_codepoints.add(sid)
            if shape == "CV" and cell:
                cv_codepoints.setdefault(cell, set()).add(sid)
                cv_base_signs.setdefault(cell, set()).add(bid)

            stripped = _strip_accents(val)
            if shape != "compound_or_mixed":
                for ch in stripped:
                    if ch in "aeiou":
                        all_non_compound_vowel_chars[ch] += 1
            if re.search(r"[eo]", stripped):
                eo_exceptions.append({"id": sid, "glyph": r["glyph"], "reading": val, "shape": shape})

    cv_ranked = sorted(
        cv_codepoints.keys(),
        key=lambda k: (-len(cv_codepoints[k]), -len(cv_base_signs[k]), k),
    )

    # 3. Thematic pictographic category profile
    categories = Counter(f"{r['category_code']}: {r['category']}" for r in signs)

    # 4. Glyptic / seal onomastics baseline (BONUS_SCRIBA) — raw cleaned AND deduplicated personal seals
    seal_rows = seals["attestations"]
    n_seals = len(seal_rows)
    with_title_raw = sum(1 for r in seal_rows if r["title_primary"] or r["titles_additional"])
    with_office_raw = sum(1 for r in seal_rows if _has_office_title(r))
    with_reading_raw = sum(1 for r in seal_rows if r["hieroglyphic_readings"])

    dedup_personal = [
        r for r in seal_rows
        if r.get("upstream_duplicate_of") is None and not r.get("is_formula_not_personal_name")
    ]
    n_dedup = len(dedup_personal)
    with_title_dedup = sum(1 for r in dedup_personal if r["title_primary"] or r["titles_additional"])
    with_office_dedup = sum(1 for r in dedup_personal if _has_office_title(r))
    owners_with_title = {
        r["owner_name"] for r in dedup_personal
        if r.get("owner_name") and (r["title_primary"] or r["titles_additional"])
    }
    distinct_personal_owners = seals["summary"]["distinct_owner_names"]

    top_titles = Counter(r["title_primary"] for r in dedup_personal if r["title_primary"]).most_common(12)
    top_archives = Counter(r["archive_or_corpus"] for r in dedup_personal if r["archive_or_corpus"]).most_common(10)

    # 5. Archaeological site chronology baseline (HMSI — unit of analysis is sites/findspots, not single monuments)
    site_rows = monuments["monuments"]
    luw_sites = [m for m in site_rows if m["has_luwian"]]
    luw_periods = Counter(p for m in luw_sites for p in m["periods"])
    luw_multilingual = Counter(
        " + ".join(sorted(m["languages"])) for m in luw_sites if len(m["languages"]) > 1
    )

    return {
        "schema_version": 2,
        "control_role": "Deciphered Bronze/Iron Age Eastern Mediterranean logo-syllabic typological control (T3-isolated; never promotes Linear A values)",
        "signary_typology": {
            "total_signs": total,
            "logogram_signs": len(logogram_signs),
            "phonetic_signs": len(phonetic_signs),
            "dual_role_signs": len(dual_role),
            "dual_role_share_of_logograms": round(len(dual_role) / len(logogram_signs), 4),
            "dual_role_share_of_phonetic": round(len(dual_role) / len(phonetic_signs), 4),
            "laroche_base_counts": {
                "logogram_base_signs": len(base_logo),
                "phonetic_base_signs": len(base_phon),
                "dual_role_base_signs": len(base_dual),
                "dual_role_share_of_logograms": round(len(base_logo & base_phon) / len(base_logo), 4),
                "dual_role_share_of_phonetic": round(len(base_dual) / len(base_phon), 4),
            },
            "total_ucd_phonetic_readings": reading_count,
            "reading_shapes": dict(sorted(shapes.items())),
            "monosyllabic_vowel_inventory": dict(sorted(monosyllabic_vowels.items())),
            "monosyllabic_vowel_inventory_n": sum(monosyllabic_vowels.values()),
            "all_non_compound_vowel_characters": dict(sorted(all_non_compound_vowel_chars.items())),
            "native_e_or_o_phonetic_readings": sum(1 for x in eo_exceptions if x["shape"] != "compound_or_mixed"),
            "e_or_o_non_syllabogram_compounds": eo_exceptions,
            "monosyllabic_ai_distinct_signs": len(ai_codepoints),
            "distinct_cv_cells": len(cv_codepoints),
            "top_homophonous_cv_cells": [
                {
                    "cell": k,
                    "codepoint_count": len(cv_codepoints[k]),
                    "laroche_base_sign_count": len(cv_base_signs[k]),
                }
                for k in cv_ranked[:15]
            ],
            "thematic_categories": dict(sorted(categories.items())),
            "sample_dual_role_signs": [
                {
                    "id": r["id"],
                    "glyph": r["glyph"],
                    "logograms": r["logograms"],
                    "syllabic_values": r["syllabic_values"],
                    "logosyllabic_values": r["logosyllabic_values"],
                }
                for r in dual_role[:20]
            ],
        },
        "glyptic_control_bonus_scriba": {
            "total_cleaned_attestations": n_seals,
            "deduplicated_personal_attestations": n_dedup,
            "upstream_duplicate_rows_excluded": n_seals - n_dedup - seals["summary"]["formula_legend_rows"],
            "formula_legend_rows_excluded": seals["summary"]["formula_legend_rows"],
            "distinct_personal_owners": distinct_personal_owners,
            "raw_with_any_title_or_epithet": with_title_raw,
            "raw_title_or_epithet_rate": round(with_title_raw / n_seals, 4),
            "raw_with_office_title": with_office_raw,
            "dedup_with_any_title_or_epithet": with_title_dedup,
            "dedup_title_or_epithet_rate": round(with_title_dedup / n_dedup, 4),
            "dedup_with_office_title": with_office_dedup,
            "dedup_office_title_rate": round(with_office_dedup / n_dedup, 4),
            "owner_level_title_or_epithet_rate": round(len(owners_with_title) / distinct_personal_owners, 4),
            "with_explicit_hieroglyphic_reading": with_reading_raw,
            "top_primary_titles_dedup": [{"title": k, "count": v} for k, v in top_titles],
            "top_archives_dedup": [{"archive": k, "count": v} for k, v in top_archives],
        },
        "site_chronology_hmsi": {
            "unit_of_analysis": "archaeological sites/findspots (not individual monuments)",
            "total_sites": len(site_rows),
            "luwian_inscribed_sites": len(luw_sites),
            "luwian_sites_by_period": dict(sorted(luw_periods.items())),
            "luwian_sites_spanning_both_periods": sum(1 for m in luw_sites if len(m["periods"]) > 1),
            "multi_language_luwian_sites": dict(sorted(luw_multilingual.items())),
        },
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="Emit full JSON report")
    parser.add_argument("--dual-role", action="store_true", help="List all dual-role (logogram + phonetic) signs (reads signary.json only)")
    args = parser.parse_args(argv)

    if args.dual_role:
        try:
            dual = load_dual_role_signs()
        except NotInCheckout as exc:
            print(str(exc), file=sys.stderr)
            return 2
        if args.json:
            print(json.dumps({"count": len(dual), "signs": dual}, ensure_ascii=False, indent=2))
        else:
            print(f"Dual-role Anatolian Hieroglyphs ({len(dual)} signs):")
            for r in dual:
                phon = r["syllabic_values"] + [f"logosyl:{x}" for x in r["logosyllabic_values"]]
                print(f"  {r['id']:5s} {r['glyph']}  logo={','.join(r['logograms'])}  |  phon={','.join(phon)}")
        return 0

    try:
        report = compute_typology_report()
    except NotInCheckout as exc:
        print(str(exc), file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0

    st = report["signary_typology"]
    gc = report["glyptic_control_bonus_scriba"]
    sc = report["site_chronology_hmsi"]
    print("Anatolian Hieroglyphs — T3-Isolated Typological Control")
    print(
        f"  Signary: {st['total_signs']} signs | {st['logogram_signs']} logograms | {st['phonetic_signs']} phonetic | "
        f"{st['dual_role_signs']} dual-role ({st['dual_role_share_of_phonetic']*100:.1f}% codepoints; "
        f"{st['laroche_base_counts']['dual_role_base_signs']}/{st['laroche_base_counts']['phonetic_base_signs']} = "
        f"{st['laroche_base_counts']['dual_role_share_of_phonetic']*100:.1f}% Laroche base signs)"
    )
    print(
        f"  Monosyllabic vowels (n={st['monosyllabic_vowel_inventory_n']}/{st['total_ucd_phonetic_readings']}): "
        f"{st['monosyllabic_vowel_inventory']} | Native /e/ or /o/ phonetic readings (all 170): {st['native_e_or_o_phonetic_readings']}"
    )
    print(f"  Shapes:  {st['reading_shapes']}")
    top_cv = ", ".join(
        f"{x['cell']}={x['codepoint_count']}({x['laroche_base_sign_count']}L)"
        for x in st["top_homophonous_cv_cells"][:8]
    )
    print(f"  Top homophonous CV cells [codepoints(Laroche base)]: {top_cv}")
    print(
        f"  Glyptic (BONUS_SCRIBA): {gc['deduplicated_personal_attestations']} dedup personal seals "
        f"({gc['total_cleaned_attestations']} cleaned, {gc['distinct_personal_owners']} owners) | "
        f"any title/epithet {gc['dedup_title_or_epithet_rate']*100:.1f}% | office titles {gc['dedup_office_title_rate']*100:.1f}%"
    )
    print(f"  Sites (HMSI): {sc['luwian_inscribed_sites']}/{sc['total_sites']} Luwian sites ({sc['luwian_sites_by_period']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
