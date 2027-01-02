#!/usr/bin/env python3
"""Query the Cretan Hieroglyphic reference layer (data/linear-a/cretan-hieroglyphic/)."""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    __package__ = "tools.linear_a"

from ..paths import LINEAR_A_DATA, NotInCheckout, require

BASE = LINEAR_A_DATA / "cretan-hieroglyphic"


def load(name: str):
    return json.loads(require(BASE / name, name).read_text(encoding="utf-8"))


def load_optional(name: str, default: dict | None = None) -> dict:
    """Load an optional CH dataset, returning a copy of `default` when absent."""
    path = BASE / name
    if not path.exists():
        return {} if default is None else dict(default)
    return json.loads(path.read_text(encoding="utf-8"))


PD_TARGET = "phaistos disc"
AH_TARGET = "anatolian hieroglyphs"
PD_FIELD = "phaistos_disc_correspondences"
AH_OVERLAP_FIELD = "anatolian_hieroglyphic_overlaps"
PROJECT_BRIDGE_SOURCE = "di Mino sign bridge"  # the source the CH data gives the project's own sign bridge
TABLE_7_1_SOURCE = "Meissner & Salgarella 2024 Table 7.1"
DAVIS_2026_SOURCE = "Davis 2026b Table 8.2 & Table 9.2"
SCHOLARLY_PD_SOURCES = (TABLE_7_1_SOURCE, DAVIS_2026_SOURCE)

# Civitillo (2023) / Palaima (1990) / Finlayson (2018) 8-class administrative support taxonomy
SUPPORT_CLASSES = (
    "crescent_ha",
    "medallion_he",
    "blade_leaf_hf_hg",
    "bar_hh",
    "tablet_hi",
    "direct_sealing_or_nodulus",
    "seal_writing_petschaft",
    "seal_writing_prism",
    "seal_counting_archanes",
    "seal_writing_other",
    "archival_fragment_hx",
    "vessel_or_votive_y",
)

SEAL_FILTER_CHOICES = (
    "all",
    "per_scrivere",
    "per_contare",
    "prism",
    "petschaft",
    "hdg",
    "msg",
    "mws",
    "clay",
)

COUNTING_SEAL_IDS = {"CHIC_206", "CHIC_291", "CHIC_292", "KN_S_4_4_001"}
MWS_SEAL_IDS = {"PE_S_2_3_001", "PE_S_1_3_001", "PE_S_1_3_002"}

HARD_STONE_RE = re.compile(
    r"\b(?:jaspe|jasper|cornaline|carnelian|agate|calcédoine|chalcedony|sardoine|sardonyx|"
    r"cristal|crystal|améthyste|amethyst|plasma|or|gold|argent|silver|hard[- ]stone|pierre dure)\b",
    re.IGNORECASE,
)
SOFT_STONE_RE = re.compile(
    r"\b(?:stéatite|steatite|serpentine|chlorite|ivoire|ivory|os|bone|pâte de verre|"
    r"glass paste|calcaire|limestone|soft[- ]stone|pierre tendre)\b",
    re.IGNORECASE,
)

EXTERNAL_3D_DATABASES = {
    "inscribe_3d_viewer": "https://www.inscribercproject.com/3d_viewer_home.php",
    "dbas_chs": "https://dbas.sciant.unifi.it/",
    "musint_ii": "https://www.aegean-museum.it/musint2/it",
}

METROLOGY_PROTOCOLS = {
    "seal_or_nodule": {
        "method": "Focus-stacked macro-photogrammetry (Ravanelli et al. 2022, JCH 54: 130–145)",
        "checkbar_rmse_mm": 0.02,
        "mesh_edge_resolution_um": "23–36",
        "recommended_shaders": ["texture", "radiance_scaling", "lit_sphere_red_clay", "synthetic_rti"],
    },
    "clay_bar_or_tablet": {
        "method": (
            "Structured light scanning (VGER ScanRider 1.2) + close-range photogrammetry "
            "texture baking (Ravanelli et al. 2025)"
        ),
        "checkbar_rmse_mm": 0.05,
        "mesh_edge_resolution_um": "<=50",
        "recommended_shaders": [
            "texture",
            "radiance_scaling",
            "lit_sphere_red_clay",
            "synthetic_rti",
            "metric_orthomosaic",
        ],
    },
}


def normalize_ch_sign(value: str) -> str:
    """Comparison key for a CH id: 'CH 40', 'ch_040' and 'CH_040' all give 'CH_040'. Stored ids mix cases."""
    wanted = value.strip().replace(" ", "_").upper()
    if wanted.startswith("CH_"):
        num, _, rest = wanted[3:].partition("_")
        digits = len(num) - len(num.lstrip("0123456789"))
        return "CH_" + num[:digits].zfill(3) + num[digits:] + (f"_{rest}" if rest else "")
    return wanted


def normalize_cms_ref(ref: str | None) -> str:
    if not ref:
        return ""
    return re.sub(r"[\s,.;:]+", " ", str(ref)).strip().upper()


def build_object_index(objects_data: dict) -> dict[str, dict]:
    idx: dict[str, dict] = {}
    for row in objects_data.get("records", []):
        for key in ("id", "object_id", "inscription_id", "chic_id", "source_id"):
            val = row.get(key)
            if val:
                idx[str(val)] = row
    return idx


def classify_support_class(rec: dict, obj_rec: dict | None = None) -> str:
    """Classify an inscription/object into the Civitillo (2023) / Palaima (1990) 8-class support taxonomy.

    Uses structured metadata from cretan_hieroglyphic_objects.json when populated,
    falling back deterministically to cretan_hieroglyphic_inscriptions.json fields.
    """
    if obj_rec:
        if obj_rec.get("support_class"):
            return str(obj_rec["support_class"])
        civ = obj_rec.get("civitillo_2023_semiotic") or {}
        if civ.get("seal_function") == "per_contare":
            return "seal_counting_archanes"

    rec_id = str(rec.get("id") or "")
    if rec_id == "ARCHANES_FORMULA":
        return "meta_formula_summary"
    if rec_id in COUNTING_SEAL_IDS:
        return "seal_counting_archanes"

    ot = str(rec.get("object_type") or "")
    ot_l = ot.lower()
    cat = str(rec.get("category") or "").lower()
    ident = str(rec.get("identification") or "")

    # 1. Crescent hanging nodules (Ha)
    if (
        "(ha)" in ot_l
        or "croissant" in ot_l
        or "_ha_" in rec_id.lower()
        or ident.startswith("Ha")
        or "crescent" in ot_l
    ):
        return "crescent_ha"
    # 2. Perforated medallions (He)
    if (
        "(he)" in ot_l
        or "médaillon" in ot_l
        or "medallion" in ot_l
        or "_he_" in rec_id.lower()
        or ident.startswith("He")
    ):
        return "medallion_he"
    # 3. Two-sided blades / perforated leaf tablets (Hf, Hg)
    if (
        "(hf)" in ot_l
        or "(hg)" in ot_l
        or "lame" in ot_l
        or "_hf_" in rec_id.lower()
        or "_hg_" in rec_id.lower()
        or ident.startswith(("Hf", "Hg"))
    ):
        return "blade_leaf_hf_hg"
    # 4. Four-sided clay bars (Hh)
    if "(hh)" in ot_l or "four-sided bar" in ot_l or "_hh_" in rec_id.lower() or ident.startswith("Hh"):
        return "bar_hh"
    # 5. Flat page tablets (Hi)
    if (
        "(hi)" in ot_l
        or "tablette" in ot_l
        or "probable tablet" in ot_l
        or "_hi_" in rec_id.lower()
        or ident.startswith("Hi")
    ):
        return "tablet_hi"
    # 6. Direct-object sealings & noduli (Hb/Hc/Hd/I)
    if (
        cat == "empreintes"
        or any(
            tok in ot_l
            for tok in (
                "(i)",
                "(hb)",
                "(hc)",
                "(hd)",
                "nodule",
                "boulette",
                "scellé",
                "cône",
                "rondelle",
                "roundel",
                "nodulus",
                "pastille",
                "pendule",
                "impression",
                "direct sealing",
                "combination nodule",
                "peson",
            )
        )
        or "_i_" in rec_id.lower()
        or ident.startswith(("Hb", "Hc", "Hd", "I "))
    ):
        return "direct_sealing_or_nodulus"
    # 7a. Seals for writing: 3-/4-/8-sided prisms
    if (
        any(tok in ot_l for tok in ("prisme", "prism", "4rpr", "3epr", "barre à 4 faces (s)", "four-sided seal"))
        or re.search(r"s[ _]\(?\d/[348]\)?", ot_l)
        or re.search(r"_s_\d_[348]_", rec_id.lower())
    ):
        return "seal_writing_prism"
    # 7b. Seals for writing: Petschafte / single-face stamp seals
    if (
        any(tok in ot_l for tok in ("cachet", "petschaft", "foliate", "stamp seal"))
        or "s (1/1)" in ot_l
        or "s 1/1" in ot_l
        or "_s_1_1_" in rec_id.lower()
        or ident.startswith("S (1/1)")
    ):
        return "seal_writing_petschaft"
    # 7c. Other writing seals (discs, gables, amygdaloids, cushions, cylinders)
    if (
        cat == "sceaux"
        or "(s)" in ot_l
        or any(tok in ot_l for tok in ("cylindre", "cylinder", "discoïde", "gable", "amygdalo", "cube", "cushion", "sceau"))
    ):
        return "seal_writing_other"
    # Archival fragments (Hx)
    if (
        "(hx)" in ot_l
        or "_hx_" in rec_id.lower()
        or "archival document fragment" in ot_l
        or "(me 96/" in ot_l
        or "(me 97/" in ot_l
    ):
        return "archival_fragment_hx"
    # Vessels / votives (Ya, Yb, Yc, bronze axe)
    if (
        any(
            tok in ot_l
            for tok in (
                "(ya)",
                "(yb)",
                "(yc)",
                "vase",
                "pithos",
                "tesson",
                "assiette",
                "offrandes",
                "potter's wheel",
                "amphora",
                "axe",
                "vessel",
            )
        )
        or cat == "autres"
    ):
        return "vessel_or_votive_y"
    return "unclassified"


def classify_seal_group(rec: dict, support_class: str, obj_rec: dict | None = None) -> str | None:
    """Classify a seal into Anastasiadou (2025) MSG / HDG / MWS (None for clay/non-seals)."""
    if obj_rec:
        for key in ("anastasiadou_2025_seal_group", "anastasiadou_2025_group", "seal_group"):
            if obj_rec.get(key):
                return str(obj_rec[key]).upper()
        if "anastasiadou_2025_seal_group" in obj_rec:
            return None
    if not support_class.startswith("seal_"):
        return None
    rec_id = str(rec.get("id") or "")
    mat = str(rec.get("material") or "")
    notes_blob = " ".join(
        [mat, str(rec.get("object_type") or ""), " ".join(rec.get("provenance_notes") or [])]
    )
    if rec_id in MWS_SEAL_IDS or "malia workshop subgroup" in notes_blob.lower() or "pseudo-jasper" in notes_blob.lower():
        return "MWS"
    if support_class == "seal_counting_archanes":
        return "COUNTING"
    if HARD_STONE_RE.search(mat) or HARD_STONE_RE.search(str(rec.get("object_type") or "")):
        return "HDG"
    if SOFT_STONE_RE.search(mat) or SOFT_STONE_RE.search(str(rec.get("object_type") or "")):
        return "MSG"
    return None


def matches_seal_filter(
    rec: dict,
    support_class: str,
    seal_group: str | None,
    mode: str,
    obj_rec: dict | None = None,
) -> bool:
    if mode == "all":
        return True
    if mode == "per_scrivere":
        if obj_rec and (obj_rec.get("civitillo_2023_semiotic") or {}).get("seal_function"):
            return obj_rec["civitillo_2023_semiotic"]["seal_function"] == "per_scrivere"
        return support_class in {"seal_writing_petschaft", "seal_writing_prism", "seal_writing_other"}
    if mode == "per_contare":
        if obj_rec and (obj_rec.get("civitillo_2023_semiotic") or {}).get("seal_function"):
            return obj_rec["civitillo_2023_semiotic"]["seal_function"] == "per_contare"
        return support_class == "seal_counting_archanes"
    if mode == "prism":
        ot_l = str(rec.get("object_type") or "").lower()
        return support_class == "seal_writing_prism" or (support_class == "seal_counting_archanes" and "prism" in ot_l)
    if mode == "petschaft":
        return support_class == "seal_writing_petschaft"
    if mode == "hdg":
        return seal_group == "HDG"
    if mode == "msg":
        return seal_group == "MSG"
    if mode == "mws":
        return seal_group == "MWS"
    if mode == "clay":
        return support_class in {
            "crescent_ha",
            "medallion_he",
            "blade_leaf_hf_hg",
            "bar_hh",
            "tablet_hi",
            "direct_sealing_or_nodulus",
            "archival_fragment_hx",
        }
    return False


def build_3d_audit_entry(rec: dict, support_class: str, manifest: dict) -> dict:
    """Join ERC INSCRIBE 3D models, acquisition metrology, and DBAS-CHS/MUSINT II links for a record."""
    rec_id = str(rec.get("id") or "")
    cms_norm = normalize_cms_ref(rec.get("cms_ref"))
    models = []
    for m in manifest.get("models", []):
        if (rec_id and rec_id in (m.get("chic_record_matches") or [])) or (
            cms_norm and normalize_cms_ref(m.get("cms_ref")) == cms_norm
        ):
            models.append(m)
    is_seal_or_nodule = support_class.startswith("seal_") or support_class in {
        "crescent_ha",
        "direct_sealing_or_nodulus",
    }
    proto_key = "seal_or_nodule" if is_seal_or_nodule else "clay_bar_or_tablet"
    return {
        "has_inscribe_3d_model": bool(models),
        "inscribe_models": models,
        "metrology_protocol": METROLOGY_PROTOCOLS[proto_key],
        "external_databases": {
            "inscribe_3d_viewer": EXTERNAL_3D_DATABASES["inscribe_3d_viewer"],
            "dbas_chs": EXTERNAL_3D_DATABASES["dbas_chs"] if support_class.startswith("seal_") else None,
            "musint_ii": EXTERNAL_3D_DATABASES["musint_ii"],
        },
    }


def field_rows(sign: dict, field: str) -> list:
    """A comparanda list; 109 records store null in the LLM-opinion fields."""
    return sign.get(field) or []


def comparanda_for(sign: dict) -> dict:
    return {
        "ch_sign": sign["id"],
        "label": sign.get("label"),
        "comparanda_status": sign.get("comparanda_status"),
        "scholarly": {
            "linear_a": sign.get("scholarly_linear_a_comparanda", []),
            "linear_b": sign.get("scholarly_linear_b_comparanda", []),
            "phoenician": sign.get("scholarly_phoenician_comparanda", []),
            "egyptian": sign.get("scholarly_egyptian_comparanda", []),
            "phaistos_disc": sign.get("scholarly_phaistos_disc_comparanda", []),
            "anatolian_hieroglyphs": sign.get("scholarly_anatolian_hieroglyphic_comparanda", []),
        },
        "llm_opinion": {
            "visual": sign.get("llm_visual_comparanda_opinion", []),
            "phaistos_disc": sign.get("llm_phaistos_disc_visual_opinion", []),
            "rationale": sign.get("llm_palaeographic_rationale"),
        },
        PD_FIELD: field_rows(sign, PD_FIELD),
        AH_OVERLAP_FIELD: field_rows(sign, AH_OVERLAP_FIELD),
        "anatolian_overlap_audit": sign.get("anatolian_overlap_audit"),
    }


def main(argv: list[str] | None = None) -> int:
    """Exit 2 with the file's name when a data file is not in the checkout."""
    try:
        _run(argv)
    except NotInCheckout as e:
        print(f"stopped: {e}", file=sys.stderr)
        return 2
    return 0


def _run(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Lookup Cretan Hieroglyphic signs and CH->Linear A correspondences.")
    parser.add_argument("sign", nargs="?", help="CH sign id, e.g. CH_042 or CH 042")
    parser.add_argument("--linear-a", dest="linear_a", help="Linear A sign, e.g. AB08")
    parser.add_argument("--list", action="store_true", help="List all staged CH signs")
    parser.add_argument("--source-manifest", action="store_true", help="Print source manifest")
    parser.add_argument("--comparanda", action="store_true", help="Print cross-script comparanda for a CH sign")
    parser.add_argument("--target-system", help="Filter comparanda by target system, e.g. Egyptian or Phaistos Disc")
    parser.add_argument("--llm-opinion-only", action="store_true", help="Return only LLM visual-opinion comparanda")
    parser.add_argument("--scholarly-only", action="store_true", help="Return only source-backed/scholarly comparanda")
    parser.add_argument("--completion-audit", action="store_true", help="Summarize metadata completion status")
    parser.add_argument("--source-blocked", action="store_true", help="List source-blocked CH fields and comparanda")
    parser.add_argument("--chic-row", help="Lookup an imported CHIC inscription/object row by id")
    parser.add_argument(
        "--3d",
        dest="three_d",
        metavar="CHIC_NNN",
        help="Lookup ERC INSCRIBE 3D models for a CHIC record id (or --3d all for the manifest)",
    )
    parser.add_argument(
        "--missing-sounds",
        dest="missing_sounds",
        metavar="MODE_OR_SOUND",
        help="Query CH missing sound values vs Linear A: 'all', 'missing', 'unverified', 'covered', or a sound value",
    )
    parser.add_argument(
        "--support",
        metavar="SUPPORT",
        help=(
            "Filter inscriptions/objects by Civitillo 8-class support class "
            "(e.g. crescent_ha, bar_hh, seal_writing_prism, seal_writing_petschaft, seal_counting_archanes, or 'list')"
        ),
    )
    parser.add_argument(
        "--seal-filter",
        dest="seal_filter",
        choices=SEAL_FILTER_CHOICES,
        help="Filter inscriptions/objects by seal/clay role (all, per_scrivere, per_contare, prism, petschaft, hdg, msg, mws, clay)",
    )
    parser.add_argument(
        "--3d-audit",
        dest="three_d_audit",
        action="store_true",
        help="Join ERC INSCRIBE 3D models, metrology protocols, and DBAS-CHS/MUSINT II links for matched records",
    )
    args = parser.parse_args(argv)

    if args.missing_sounds:
        ms = load("cretan_hieroglyphic_missing_sound_values.json")
        q = args.missing_sounds.strip().lower()
        if q == "all":
            print(json.dumps(ms, indent=2, ensure_ascii=False))
            return
        status_map = {
            "missing": {"MISSING_NO_ACTIVE_CH_SIGN"},
            "unverified": {"UNVERIFIED_HYPOTHESIS_ONLY", "COARSE_MERGED_WITH_DU", "COARSE_ONLY_TU_DU"},
            "covered": {"COVERED_EXPANDED14"},
        }
        if q in status_map:
            rows = [r for r in ms["values"] if r["ch_coverage_status"] in status_map[q]]
            print(
                json.dumps(
                    {"query": q, "summary": ms["summary"], "count": len(rows), "values": rows},
                    indent=2,
                    ensure_ascii=False,
                )
            )
            return
        hits = [
            r
            for r in ms["values"]
            if r["sound_value"].lower() == q or q in [a.lower() for a in r["linear_a_signs"]]
        ]
        print(json.dumps({"query": q, "matched": hits}, indent=2, ensure_ascii=False))
        return

    signs = load("cretan_hieroglyphic_signs.json")["records"]
    inscriptions = load("cretan_hieroglyphic_inscriptions.json")
    objects = load_optional("cretan_hieroglyphic_objects.json", {"status": "ABSENT", "records": []})
    obj_index = build_object_index(objects)

    if args.source_manifest:
        print(json.dumps(load("cretan_hieroglyphic_source_manifest.json"), indent=2, ensure_ascii=False))
        return
    if args.three_d:
        manifest = load("inscribe_3d_models.json")
        if args.three_d.lower() == "all":
            print(json.dumps(manifest, indent=2, ensure_ascii=False))
            return
        hits = [m for m in manifest["models"] if args.three_d in m.get("chic_record_matches", [])]
        print(
            json.dumps(
                {
                    "query": args.three_d,
                    "license": manifest["license"],
                    "models": hits or [],
                    "status": "ok" if hits else "no_3d_model_matched (5 manifest entries carry only CMS refs—try --3d all)",
                },
                indent=2,
                ensure_ascii=False,
            )
        )
        return
    if args.completion_audit:
        required = [
            "metadata_completion_status",
            "scholarly_linear_a_comparanda",
            "scholarly_linear_b_comparanda",
            "scholarly_egyptian_comparanda",
            "scholarly_phaistos_disc_comparanda",
            "llm_visual_comparanda_opinion",
            "llm_phaistos_disc_visual_opinion",
            "source_blocked_fields",
        ]
        summary = {
            "sign_records_total": len(signs),
            "completed_sign_records": sum(1 for s in signs if s.get("metadata_completion_status")),
            "missing_required_by_sign": {
                s["id"]: [field for field in required if field not in s]
                for s in signs
                if any(field not in s for field in required)
            },
            "inscription_rows": len(inscriptions.get("records", [])),
            "inscription_status": inscriptions.get("status"),
            "object_rows": len(objects.get("records", [])),
            "object_status": objects.get("status"),
        }
        print(json.dumps(summary, indent=2, ensure_ascii=False))
        return
    if args.source_blocked:
        blocked = []
        for sign in signs:
            rows = []
            rows.extend(sign.get("source_blocked_fields", []))
            for field in [
                "scholarly_egyptian_comparanda",
                "scholarly_phaistos_disc_comparanda",
                "scholarly_phoenician_comparanda",
            ]:
                for rec in sign.get(field, []):
                    if rec.get("relationship_type") in {"source_blocked", "rejected_parallel"}:
                        rows.append({"field": field, **rec})
            if rows:
                blocked.append({"ch_sign": sign["id"], "label": sign.get("label"), "blocked_or_rejected": rows})
        print(json.dumps(blocked, indent=2, ensure_ascii=False))
        return
    if args.chic_row:
        wanted = args.chic_row
        manifest = load("inscribe_3d_models.json") if args.three_d_audit else None
        hits = []
        datasets = [("inscriptions", inscriptions)]
        if objects.get("records"):
            datasets.append(("objects", objects))
        for dataset_name, dataset in datasets:
            for row in dataset.get("records", []):
                ids = {str(row.get(k, "")) for k in ["id", "source_id", "object_id"]}
                if wanted in ids:
                    item = dict(row)
                    item["_dataset"] = dataset_name
                    if manifest is not None:
                        obj_rec = obj_index.get(str(row.get("id") or ""))
                        sc = classify_support_class(row, obj_rec)
                        item["support_class"] = sc
                        item["seal_group"] = classify_seal_group(row, sc, obj_rec)
                        item["three_d_audit"] = build_3d_audit_entry(row, sc, manifest)
                    hits.append(item)
        if hits:
            print(json.dumps(hits, indent=2, ensure_ascii=False))
        else:
            print(
                json.dumps(
                    {
                        "query": wanted,
                        "status": "not_imported_or_source_blocked",
                        "inscription_status": inscriptions.get("status"),
                        "object_status": objects.get("status"),
                        "acquisition_requirements": {
                            "inscriptions": inscriptions.get("source_acquisition_queue")
                            or inscriptions.get("source_blocked", {}),
                            "objects": objects.get("source_blocked", {}),
                        },
                    },
                    indent=2,
                    ensure_ascii=False,
                )
            )
        return

    if args.support or args.seal_filter or args.three_d_audit:
        manifest = load("inscribe_3d_models.json") if args.three_d_audit else None
        recs = inscriptions.get("records", [])
        obj_src = (
            "cretan_hieroglyphic_objects.json"
            if obj_index
            else "fallback:cretan_hieroglyphic_inscriptions.json"
        )
        if args.support and args.support.strip().lower() == "list":
            counts = Counter(
                classify_support_class(r, obj_index.get(str(r.get("id") or "")))
                for r in recs
            )
            print(
                json.dumps(
                    {
                        "object_metadata_source": obj_src,
                        "total_inscriptions": len(recs),
                        "support_class_counts": dict(sorted(counts.items())),
                    },
                    indent=2,
                    ensure_ascii=False,
                )
            )
            return

        wanted_support = args.support.strip().lower() if args.support else None
        matched = []
        for rec in recs:
            rec_id = str(rec.get("id") or "")
            obj_rec = obj_index.get(rec_id)
            sc = classify_support_class(rec, obj_rec)
            sg = classify_seal_group(rec, sc, obj_rec)
            if (
                wanted_support
                and wanted_support != "all"
                and sc.lower() != wanted_support
                and wanted_support not in sc.lower()
            ):
                continue
            if args.seal_filter and not matches_seal_filter(rec, sc, sg, args.seal_filter, obj_rec):
                continue
            entry = {
                "id": rec_id,
                "object_type": rec.get("object_type"),
                "material": rec.get("material"),
                "site": rec.get("site"),
                "support_class": sc,
                "seal_group": sg,
                "cms_ref": rec.get("cms_ref"),
                "sign_sequences": [s.get("sequence") for s in rec.get("sign_sequences") or []],
            }
            if obj_rec:
                if obj_rec.get("santamaria_2025"):
                    entry["santamaria_2025"] = obj_rec["santamaria_2025"]
                if obj_rec.get("civitillo_2023_semiotic"):
                    entry["civitillo_2023_semiotic"] = obj_rec["civitillo_2023_semiotic"]
                if obj_rec.get("ferrara_weingarten_2022_tinkering"):
                    entry["ferrara_weingarten_2022_tinkering"] = obj_rec["ferrara_weingarten_2022_tinkering"]
            if manifest is not None:
                audit = build_3d_audit_entry(rec, sc, manifest)
                if not args.support and not args.seal_filter and not audit["has_inscribe_3d_model"]:
                    continue
                entry["three_d_audit"] = audit
            matched.append(entry)

        payload = {
            "filters": {
                "support": args.support,
                "seal_filter": args.seal_filter,
                "three_d_audit": bool(args.three_d_audit),
            },
            "object_metadata_source": obj_src,
            "count": len(matched),
            "records": matched,
        }
        if manifest is not None:
            payload["three_d_manifest_summary"] = {
                "total_models": manifest.get("model_count", len(manifest.get("models", []))),
                "matched_inscriptions_with_3d": sum(
                    1 for r in matched if r.get("three_d_audit", {}).get("has_inscribe_3d_model")
                ),
                "external_databases": EXTERNAL_3D_DATABASES,
                "license": manifest.get("license"),
            }
        print(json.dumps(payload, indent=2, ensure_ascii=False))
        return

    if args.list:
        for sign in signs:
            las = ",".join(c["linear_a_sign"] for c in sign.get("linear_a_correspondences", []))
            print(f'{sign["id"]}\t{sign.get("label") or ""}\t{sign.get("douros_pua") or ""}\t{las}')
        return
    if args.linear_a:
        hits = [
            s
            for s in signs
            if any(c.get("linear_a_sign") == args.linear_a for c in s.get("linear_a_correspondences", []))
        ]
        print(json.dumps(hits, indent=2, ensure_ascii=False))
        return
    if args.target_system:
        target = args.target_system.lower()
        hits = []
        scholarly_fields = [
            "scholarly_linear_a_comparanda",
            "scholarly_linear_b_comparanda",
            "scholarly_phoenician_comparanda",
            "scholarly_egyptian_comparanda",
            "scholarly_phaistos_disc_comparanda",
            "scholarly_anatolian_hieroglyphic_comparanda",
        ]
        llm_fields = ["llm_visual_comparanda_opinion", "llm_phaistos_disc_visual_opinion"]
        fields = []
        if not args.llm_opinion_only:
            fields.extend(scholarly_fields)
        if not args.scholarly_only:
            fields.extend(llm_fields)
        for sign in signs:
            matches = []
            for field in fields:
                for rec in field_rows(sign, field):
                    if rec.get("target_system", "").lower() == target:
                        item = dict(rec)
                        item["field"] = field
                        matches.append(item)
            if target == AH_TARGET and not args.scholarly_only and not args.llm_opinion_only:
                for rec in field_rows(sign, AH_OVERLAP_FIELD):
                    matches.append({**rec, "field": AH_OVERLAP_FIELD})
            # Disc correspondence rows carry no target_system: scholarly rows (Table 7.1 and Davis 2026)
            # count as scholarly, the project's own bridge rows show only without a filter, and none are LLM opinion.
            if target == PD_TARGET and not args.llm_opinion_only:
                allowed_pd_sources = (*SCHOLARLY_PD_SOURCES, PROJECT_BRIDGE_SOURCE)
                for rec in field_rows(sign, PD_FIELD):
                    if rec.get("source") not in allowed_pd_sources:
                        print(
                            f"{sign['id']}: unclassified {PD_FIELD} source {rec.get('source')!r}; "
                            f"expected one of {allowed_pd_sources!r}",
                            file=sys.stderr,
                        )
                        sys.exit(2)
                    if args.scholarly_only and rec.get("source") == PROJECT_BRIDGE_SOURCE:
                        continue
                    matches.append({**rec, "field": PD_FIELD})
            if matches:
                hits.append({"ch_sign": sign["id"], "label": sign.get("label"), "matches": matches})
        print(json.dumps(hits, indent=2, ensure_ascii=False))
        return
    if args.sign:
        wanted = normalize_ch_sign(args.sign)
        hits = [s for s in signs if normalize_ch_sign(s["id"]) == wanted]
        if not hits:
            print(json.dumps({"error": "not_found", "query": args.sign}, indent=2, ensure_ascii=False))
            sys.exit(1)
        sign = hits[0]
        if args.comparanda:
            data = comparanda_for(sign)
            if args.scholarly_only:
                data.pop("llm_opinion", None)
            if args.llm_opinion_only:
                data.pop("scholarly", None)
            print(json.dumps(data, indent=2, ensure_ascii=False))
            return
        print(json.dumps(sign, indent=2, ensure_ascii=False))
        return
    parser.print_help()


if __name__ == "__main__":
    sys.exit(main())
