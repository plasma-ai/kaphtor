"""The record wiki's Anatolian pages: every Unicode 18.0.0 Anatolian (Luwian) Hieroglyphic sign
(data/ane/anatolian-hieroglyphs/signary.json) and every Hittite & Luwian stone monument / inscription from HMSI
(data/ane/hittite-monuments/monuments.json), cross-referenced against LuwianSiteAtlas when present.

Each set is optional: a data folder without its files gets no pages. Strictly comparative Anatolian reference—never
merged into Linear A data or language-identification kernels.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from .markdown import escape as esc
from .markdown import link, table
from .model import natural, slug
from .render import _page, collect

AN = "wiki/anatolian"
HIERO = f"{AN}/hieroglyphs"
MON = f"{AN}/monuments"


def _read_json(path: Path) -> dict | None:
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def _read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def _norm_place(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", name.casefold()).strip()


def _hiero_path(sign: dict) -> str:
    cat = slug(sign.get("category_code") or "other").upper()
    return f"{HIERO}/{cat}/{slug(sign['id'])}"


def _mon_path(mon: dict) -> str:
    num = mon.get("object_id")
    name = f"HMSI_{num:03d}" if isinstance(num, int) else slug(mon["id"])
    return f"{MON}/{name}"


def _mon_title(mon: dict) -> str:
    num = mon.get("object_id")
    base = (mon.get("name") or mon["id"]).strip()
    return f"{base} (HMSI {num})" if isinstance(num, int) else base


def _join(values) -> str:
    if not values:
        return ""
    if isinstance(values, list):
        return ", ".join(str(v) for v in values if v not in (None, ""))
    return str(values)


# ---------------------------------------------------------------- Anatolian Hieroglyphs (583 signs)

def hieroglyphs(ane_folder: Path) -> dict[str, str]:
    data = _read_json(ane_folder / "anatolian-hieroglyphs" / "signary.json")
    if not data:
        return {}
    signs = data.get("signs") or []
    if not signs:
        return {}

    out: list[tuple[str, str]] = []
    by_cat: dict[tuple[str, str], list[dict]] = {}

    for s in sorted(signs, key=lambda r: natural(r["id"])):
        cat_code = (s.get("category_code") or "other").upper()
        cat_name = s.get("category") or "Uncategorized"
        by_cat.setdefault((cat_code, cat_name), []).append(s)

        syl = _join(s.get("syllabic_values"))
        logosyl = _join(s.get("logosyllabic_values"))
        logograms = _join(s.get("logograms"))
        numerals = _join(s.get("numeral_values"))
        funcs = _join(s.get("functions"))

        summary_val = syl or logosyl or logograms or numerals or "unannotated"
        fields = {
            "title": f"{s['id']} ({s.get('laroche_ref') or s['id']})",
            "desc": f"Anatolian Hieroglyph {s['id']} ({s.get('unicode')}, category {cat_code}: {cat_name}): {summary_val}.",
            "tags": ["anatolian", "anatolian-hieroglyphs", "luwian", "sign", f"cat-{cat_code.lower()}"],
            "kind": "anatolian_hieroglyph",
            "id": s["id"],
            "sign": s["id"],
            "value": summary_val if summary_val != "unannotated" else None,
        }

        record_rows = [
            [label, esc(val)]
            for label, val in (
                ("Sign ID", s["id"]),
                ("Laroche / Hawkins ref", s.get("laroche_ref")),
                ("Unicode", s.get("unicode")),
                ("Unicode name", s.get("unicode_name")),
                ("Category", f"{cat_code}: {cat_name}"),
                ("Functions", funcs),
                ("Syllabic values", syl),
                ("Logosyllabic values", logosyl),
                ("Logograms", logograms),
                ("Numeral values", numerals),
            )
            if val
        ]
        body = ["## Sign", ""] + table(["Field", "Value"], record_rows) + [""]
        glyph = s.get("glyph") or ""
        if glyph:
            body += ["```text", glyph, "```", ""]

        aliases = s.get("pieoffice_aliases") or {}
        alias_rows = [
            [label, esc(_join(vals))]
            for label, vals in (
                ("UCD annotations", s.get("ucd_annotations")),
                ("UCD notes", s.get("ucd_notes")),
                ("UCD cross-references", s.get("ucd_cross_refs")),
                ("Catalog notes", s.get("catalog_notes")),
                ("pieoffice logographic aliases", aliases.get("logographic")),
                ("pieoffice syllabic aliases", aliases.get("syllabic")),
                ("pieoffice numeric/punct aliases", aliases.get("numeric_or_punct")),
                ("pieoffice sign codes", aliases.get("sign_codes")),
                ("LuwianType macros", s.get("luwiantype_macros")),
            )
            if vals
        ]
        if alias_rows:
            body += ["## Annotations and encoding", ""] + table(["Field", "Value"], alias_rows) + [""]

        if s.get("sources"):
            body += ["## Sources", ""] + [f"- {esc(src)}" for src in s["sources"]] + [""]

        out.append(_page(_hiero_path(s), fields, body))

    # Index by Laroche thematic category
    cat_rows = []
    for (cat_code, cat_name), group in sorted(by_cat.items()):
        links = ", ".join(link(_hiero_path(s), esc(s["id"])) for s in group)
        cat_rows.append([esc(cat_code), esc(cat_name), str(len(group)), links])
    out.append(
        _page(
            f"{HIERO}/by_category",
            {
                "title": "Anatolian Hieroglyphs by category",
                "desc": f"All {len(signs)} Unicode 18.0.0 Anatolian (Luwian) Hieroglyphic signs grouped by Laroche thematic category (A–M).",
                "tags": ["anatolian", "anatolian-hieroglyphs", "index"],
                "kind": "anatolian_index",
            },
            table(["Code", "Category", "Signs", "Inventory"], cat_rows) + [""],
        )
    )
    return collect(out)


# ---------------------------------------------------------------- HMSI Monuments & Inscriptions (163 monuments)

def monuments(ane_folder: Path) -> dict[str, str]:
    data = _read_json(ane_folder / "hittite-monuments" / "monuments.json")
    if not data:
        return {}
    rows_in = data.get("monuments") or []
    if not rows_in:
        return {}

    lsa_by_name: dict[str, dict] = {}
    for site in _read_jsonl(ane_folder / "luwian-site-atlas" / "luwian_sites.jsonl"):
        key = _norm_place(site.get("name") or "")
        if key and key not in lsa_by_name:
            lsa_by_name[key] = site

    out: list[tuple[str, str]] = []
    by_period: dict[str, list[dict]] = {}
    luwian_list: list[dict] = []

    for m in sorted(rows_in, key=lambda r: (r.get("object_id") or 0, natural(r["id"]))):
        title = _mon_title(m)
        periods = m.get("periods") or ["Unspecified"]
        for p in periods:
            by_period.setdefault(p, []).append(m)
        if m.get("has_luwian"):
            luwian_list.append(m)

        langs = _join(m.get("languages")) or "unspecified"
        mtypes = _join(m.get("monument_types")) or "monument"
        coords = (
            f"{m['latitude']}, {m['longitude']}"
            if m.get("latitude") is not None and m.get("longitude") is not None
            else ""
        )
        fields = {
            "title": title,
            "desc": f"Hittite/Anatolian monument {title}: {mtypes}, {', '.join(periods)}; languages: {langs}.",
            "tags": ["anatolian", "monument", "luwian"] if m.get("has_luwian") else ["anatolian", "monument", "hittite"],
            "kind": "anatolian_monument",
            "id": m["id"],
            "site": m.get("name"),
            "period": ", ".join(periods),
        }

        rec_rows = [
            [label, esc(val)]
            for label, val in (
                ("HMSI ID", m["id"]),
                ("Name", m.get("name")),
                ("Periods", _join(m.get("periods"))),
                ("Monument types", _join(m.get("monument_types"))),
                ("Languages", _join(m.get("languages"))),
                ("Hieroglyphic Luwian inscribed", "yes" if m.get("has_luwian") else "no"),
                ("Coordinates (lat, lon)", coords),
                ("Coordinate accuracy", m.get("coordinate_accuracy")),
                ("Museum", m.get("museum")),
                ("Dimensions (cm)", m.get("dimensions_cm")),
                ("In situ", str(m["in_situ"]) if m.get("in_situ") is not None else ""),
                ("Reference URL", m.get("url")),
            )
            if val
        ]
        body = ["## Record", ""] + table(["Field", "Value"], rec_rows) + [""]

        lsa = lsa_by_name.get(_norm_place(m.get("name") or ""))
        if lsa:
            lsa_rows = [
                [label, esc(val)]
                for label, val in (
                    ("LuwianSiteAtlas ID", lsa.get("id")),
                    ("Site name", lsa.get("name")),
                    ("Province / District", f"{lsa.get('province') or ''} / {lsa.get('district') or ''}".strip(" /")),
                    ("Bibliography", lsa.get("reference_sources")),
                    ("GeoNames URL", lsa.get("geonames_url")),
                    ("Luwian Studies URL", lsa.get("site_url")),
                )
                if val
            ]
            body += ["## LuwianSiteAtlas cross-reference", ""] + table(["Field", "Value"], lsa_rows) + [""]

        body += [
            "## Source",
            "",
            "- Tayfun Bilgin, *Hittite Monuments Site Index (HMSI)*, Zenodo (`10.5281/zenodo.7755994`), CC BY 4.0.",
            "",
        ]
        out.append(_page(_mon_path(m), fields, body))

    # Index by period
    period_rows = [
        [
            esc(p),
            str(len(items)),
            ", ".join(link(_mon_path(m), esc(m.get("name") or m["id"])) for m in items),
        ]
        for p, items in sorted(by_period.items())
    ]
    out.append(
        _page(
            f"{MON}/by_period",
            {
                "title": "Anatolian monuments by period",
                "desc": f"All {len(rows_in)} HMSI Hittite and Neo-Hittite stone monuments grouped by historical period.",
                "tags": ["anatolian", "monument", "index"],
                "kind": "anatolian_index",
            },
            table(["Period", "Monuments", "Sites"], period_rows) + [""],
        )
    )

    # Dedicated index of Hieroglyphic Luwian inscribed monuments
    luw_rows = [
        [
            link(_mon_path(m), esc(_mon_title(m))),
            esc(_join(m.get("periods"))),
            esc(_join(m.get("monument_types"))),
            esc(_join(m.get("languages"))),
            esc(m.get("museum") or ""),
        ]
        for m in luwian_list
    ]
    out.append(
        _page(
            f"{MON}/luwian_inscribed",
            {
                "title": "Hieroglyphic Luwian inscribed monuments",
                "desc": f"All {len(luwian_list)} HMSI stone monuments carrying Hieroglyphic Luwian inscriptions.",
                "tags": ["anatolian", "monument", "luwian", "index"],
                "kind": "anatolian_index",
            },
            table(["Monument", "Period", "Type", "Languages", "Museum"], luw_rows) + [""],
        )
    )
    return collect(out)


def descs(ane_folder: Path) -> dict[str, str]:
    """Folder -> desc for Anatolian wiki indexes created by the build."""
    h_data = _read_json(ane_folder / "anatolian-hieroglyphs" / "signary.json")
    m_data = _read_json(ane_folder / "hittite-monuments" / "monuments.json")
    if not h_data and not m_data:
        return {}
    out: dict[str, str] = {
        AN: "Comparative Anatolian script and epigraphic records: Unicode 18.0.0 Anatolian (Luwian) Hieroglyphic signs and HMSI Hittite/Luwian monuments.",
    }
    if h_data and h_data.get("signs"):
        signs = h_data["signs"]
        out[HIERO] = (
            f"All {len(signs)} Unicode 18.0.0 Anatolian (Luwian) Hieroglyphic signs (U+14400–U+14646), "
            "filed by Laroche thematic category (A–M) with phonetic values, logograms, and encoding aliases."
        )
        seen: dict[str, str] = {}
        for s in signs:
            code = (s.get("category_code") or "other").upper()
            seen.setdefault(code, s.get("category") or "Uncategorized")
        for code, cname in sorted(seen.items()):
            out[f"{HIERO}/{code}"] = f"Anatolian Hieroglyphic signs in Laroche category {code}: {cname}."
    if m_data and m_data.get("monuments"):
        mons = m_data["monuments"]
        luw = sum(1 for m in mons if m.get("has_luwian"))
        out[MON] = (
            f"All {len(mons)} Hittite and Neo-Hittite stone monuments ({luw} Hieroglyphic Luwian-inscribed) from HMSI "
            "(Zenodo 10.5281/zenodo.7755994), with period, coordinates, museum, and LuwianSiteAtlas links."
        )
    return out


def pages(ane_folder: Path) -> dict[str, str]:
    """Path -> text for every Anatolian wiki page supported by data/ane/."""
    ane = Path(ane_folder)
    return collect([*hieroglyphs(ane).items(), *monuments(ane).items()])
