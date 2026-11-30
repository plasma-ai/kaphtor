#!/usr/bin/env python3
"""Read-only lookup CLI for kaphtor's open Anatolian & Hittite/Luwian datasets.

Queries:
- monuments  : data/ane/hittite-monuments/monuments.json (CC BY 4.0, HMSI)
- iecor      : data/ane/anatolian-lexica/iecor_anatolian.json (CC BY 4.0, IE-CoR v1.1)
- emotions   : data/ane/anatolian-lexica/anatolian_emotions.json (CC BY 4.0, Molina & Uvarova 2026)
- tlhdig       : data/ane/hittite-open-lexicon/tlhdig_lemmas.jsonl (CC BY 4.0, TLHdig 0.4)
- sturtevant   : data/ane/hittite-open-lexicon/sturtevant_1936_glossary.jsonl (Public Domain, Sturtevant 1936)
- palac        : data/ane/palac-anatolian-contact/palac_contact_records.jsonl (CC BY 4.0, ERC PALaC)
- luwian-sites : data/ane/luwian-site-atlas/luwian_sites.jsonl (CC BY 4.0, LuwianSiteAtlas)
- cms-seals    : data/ane/cms-chic-seals/cms_chic_seals.jsonl (Open metadata pointers, DAI Arachne / CMS Heidelberg)
- seals        : data/share-alike/bonus-scriba/names_in_seals.json (CC BY-SA 3.0, BONUS_SCRIBA)
- hdn          : data/share-alike/hittite-divine-names/hdn_{list,attestations}.jsonl (CC BY-SA 4.0, Cammarosano 2018)

Never reads or mutates Linear A data or language-identification kernels.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.paths import ANE_DATA, SHARE_ALIKE, NotInCheckout, require


def canonical_hittite_stem(form: str) -> str:
    """Normalize a Hittite/Anatolian form to a diacritic-folded ASCII match stem."""
    s = unicodedata.normalize("NFC", form).strip()
    s = re.sub(r"^\(\s*:\s*\)\s*", "", s)
    s = re.sub(r"^:\s*", "", s)
    s = re.sub(r"^\[|\]$", "", s)
    s = re.sub(r"^(?:\([A-ZŠḪṬṢÀÁÈÉÌÍÙÚ₀-₉0-9./]+\)\s*|[A-ZŠḪṬṢÀÁÈÉÌÍÙÚ₀-₉0-9./]{2,}\s*(?=[a-zšḫāēīū]))+", "", s)
    s = re.sub(r"^[ᵈᵐᶠ°]", "", s)
    nfkd = unicodedata.normalize("NFKD", s.lower())
    s = "".join(c for c in nfkd if not unicodedata.category(c).startswith("M"))
    s = s.replace("(", "").replace(")", "").replace("j", "y")
    s = re.split(r"\s*/+\s*", s)[0]
    return re.sub(r"[^a-z0-9]", "", s)


def _load_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def load_tlhdig_lemmas(ane_base: Path | None = None) -> list[dict]:
    root = ane_base if ane_base is not None else ANE_DATA
    path = require(root / "hittite-open-lexicon" / "tlhdig_lemmas.jsonl", "hittite-open-lexicon (tlhdig)")
    return _load_jsonl(path)


def load_sturtevant(ane_base: Path | None = None) -> list[dict]:
    root = ane_base if ane_base is not None else ANE_DATA
    path = require(root / "hittite-open-lexicon" / "sturtevant_1936_glossary.jsonl", "hittite-open-lexicon (sturtevant)")
    return _load_jsonl(path)


def load_hdn_list(sa_base: Path | None = None) -> list[dict]:
    root = sa_base if sa_base is not None else SHARE_ALIKE
    path = require(root / "hittite-divine-names" / "hdn_list.jsonl", "hittite-divine-names (list)")
    return _load_jsonl(path)


def load_hdn_attestations(sa_base: Path | None = None) -> list[dict]:
    root = sa_base if sa_base is not None else SHARE_ALIKE
    path = require(root / "hittite-divine-names" / "hdn_attestations.jsonl", "hittite-divine-names (attestations)")
    return _load_jsonl(path)


def load_monuments(ane_base: Path | None = None) -> dict:
    root = ane_base if ane_base is not None else ANE_DATA
    path = require(root / "hittite-monuments" / "monuments.json", "hittite-monuments")
    return json.loads(path.read_text(encoding="utf-8"))


def load_iecor(ane_base: Path | None = None) -> dict:
    root = ane_base if ane_base is not None else ANE_DATA
    path = require(root / "anatolian-lexica" / "iecor_anatolian.json", "anatolian-lexica (iecor)")
    return json.loads(path.read_text(encoding="utf-8"))


def load_emotions(ane_base: Path | None = None) -> dict:
    root = ane_base if ane_base is not None else ANE_DATA
    path = require(root / "anatolian-lexica" / "anatolian_emotions.json", "anatolian-lexica (emotions)")
    return json.loads(path.read_text(encoding="utf-8"))


def load_seals(sa_base: Path | None = None) -> dict:
    root = sa_base if sa_base is not None else SHARE_ALIKE
    path = require(root / "bonus-scriba" / "names_in_seals.json", "bonus-scriba")
    return json.loads(path.read_text(encoding="utf-8"))


def load_palac(ane_base: Path | None = None) -> list[dict]:
    root = ane_base if ane_base is not None else ANE_DATA
    path = require(root / "palac-anatolian-contact" / "palac_contact_records.jsonl", "palac-anatolian-contact")
    return _load_jsonl(path)


def load_luwian_sites(ane_base: Path | None = None) -> list[dict]:
    root = ane_base if ane_base is not None else ANE_DATA
    path = require(root / "luwian-site-atlas" / "luwian_sites.jsonl", "luwian-site-atlas")
    return _load_jsonl(path)


def load_cms_seals(ane_base: Path | None = None) -> list[dict]:
    root = ane_base if ane_base is not None else ANE_DATA
    path = require(root / "cms-chic-seals" / "cms_chic_seals.jsonl", "cms-chic-seals")
    return _load_jsonl(path)


def _match_query(rec: dict, query: str | None) -> bool:
    if not query:
        return True
    return query.casefold() in json.dumps(rec, ensure_ascii=False).casefold()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_stats = sub.add_parser("stats", help="Show summary counts across all open Anatolian Phase 2 datasets")
    p_stats.add_argument("--json", action="store_true")

    p_mon = sub.add_parser("monuments", help="Query Hittite & Luwian stone monuments (HMSI)")
    p_mon.add_argument("query", nargs="?", help="Case-insensitive substring filter")
    p_mon.add_argument("--luwian-only", action="store_true")
    p_mon.add_argument("--period", help="Filter by period substring (e.g. Empire, Neo-Hittite)")
    p_mon.add_argument("--limit", type=int, default=30)
    p_mon.add_argument("--json", action="store_true")

    p_seals = sub.add_parser("seals", help="Query BONUS_SCRIBA hieroglyphic seal personal names")
    p_seals.add_argument("query", nargs="?", help="Case-insensitive substring filter")
    p_seals.add_argument("--with-reading", action="store_true", help="Only rows with explicit hieroglyphic readings")
    p_seals.add_argument("--limit", type=int, default=30)
    p_seals.add_argument("--json", action="store_true")

    p_ie = sub.add_parser("iecor", help="Query IE-CoR v1.1 Anatolian core vocabulary")
    p_ie.add_argument("query", nargs="?", help="Case-insensitive substring filter")
    p_ie.add_argument("--language", choices=["Luvian", "Luwian", "Hittite"], help="Restrict to Luvian/Luwian or Hittite")
    p_ie.add_argument("--limit", type=int, default=30)
    p_ie.add_argument("--json", action="store_true")

    p_em = sub.add_parser("emotions", help="Query Molina & Uvarova (2026) Anatolian emotion etymologies")
    p_em.add_argument("query", nargs="?", help="Case-insensitive substring filter")
    p_em.add_argument("--luwian-only", action="store_true")
    p_em.add_argument("--limit", type=int, default=30)
    p_em.add_argument("--json", action="store_true")

    p_tlh = sub.add_parser("tlhdig", help="Query TLHdig 0.4 tablet-attested Anatolian lemmas (CC BY 4.0)")
    p_tlh.add_argument("query", nargs="?", help="Substring or diacritic-folded stem query")
    p_tlh.add_argument("--language", help="Filter by language (Hittite, Cuneiform Luwian, Palaic, Hurrian, Hattic)")
    p_tlh.add_argument("--limit", type=int, default=30)
    p_tlh.add_argument("--json", action="store_true")

    p_st = sub.add_parser("sturtevant", help="Query Sturtevant (1936) Public Domain Hittite Glossary")
    p_st.add_argument("query", nargs="?", help="Substring or diacritic-folded stem query")
    p_st.add_argument("--limit", type=int, default=30)
    p_st.add_argument("--json", action="store_true")

    p_hdn = sub.add_parser("hdn", help="Query Cammarosano (2018) Hittite Divine Names v0.2 (CC BY-SA 4.0)")
    p_hdn.add_argument("query", nargs="?", help="Substring or diacritic-folded stem query")
    p_hdn.add_argument("--attestations", action="store_true", help="Search the 4,382-row attestation table instead of the general list")
    p_hdn.add_argument("--writing", choices=["phon", "sum", "akk"], help="Filter by writing type")
    p_hdn.add_argument("--limit", type=int, default=30)
    p_hdn.add_argument("--json", action="store_true")

    p_pal = sub.add_parser("palac", help="Query ERC PALaC Anatolian contact-linguistics working data (CC BY 4.0)")
    p_pal.add_argument("query", nargs="?", help="Case-insensitive substring filter")
    p_pal.add_argument("--section", type=int, help="Filter by PALaC section_index")
    p_pal.add_argument("--limit", type=int, default=30)
    p_pal.add_argument("--json", action="store_true")

    p_lsa = sub.add_parser("luwian-sites", help="Query LuwianSiteAtlas Western Anatolian Bronze Age sites (CC BY 4.0)")
    p_lsa.add_argument("query", nargs="?", help="Case-insensitive substring filter")
    p_lsa.add_argument("--province", help="Filter by Turkish province substring")
    p_lsa.add_argument("--limit", type=int, default=30)
    p_lsa.add_argument("--json", action="store_true")

    p_cms = sub.add_parser("cms-seals", help="Query DAI/CMS Heidelberg Cretan Hieroglyphic seal metadata pointers")
    p_cms.add_argument("query", nargs="?", help="Case-insensitive substring filter")
    p_cms.add_argument("--georeferenced-only", action="store_true", help="Only rows with coordinates")
    p_cms.add_argument("--limit", type=int, default=30)
    p_cms.add_argument("--json", action="store_true")

    args = parser.parse_args(argv)
    try:
        if args.cmd == "stats":
            tlh_man = json.loads(require(ANE_DATA / "hittite-open-lexicon" / "MANIFEST.json", "hittite-open-lexicon").read_text(encoding="utf-8"))
            hdn_man = json.loads(require(SHARE_ALIKE / "hittite-divine-names" / "MANIFEST.json", "hittite-divine-names").read_text(encoding="utf-8"))
            pal_man = json.loads(require(ANE_DATA / "palac-anatolian-contact" / "MANIFEST.json", "palac-anatolian-contact").read_text(encoding="utf-8"))
            lsa_man = json.loads(require(ANE_DATA / "luwian-site-atlas" / "MANIFEST.json", "luwian-site-atlas").read_text(encoding="utf-8"))
            cms_man = json.loads(require(ANE_DATA / "cms-chic-seals" / "MANIFEST.json", "cms-chic-seals").read_text(encoding="utf-8"))
            out = {
                "hittite_monuments": load_monuments()["summary"],
                "iecor_anatolian": load_iecor()["summary"],
                "anatolian_emotions": load_emotions()["summary"],
                "bonus_scriba_seals": load_seals()["summary"],
                "tlhdig_lemmas": tlh_man["summary"]["tlhdig_lemmas"],
                "sturtevant_1936": tlh_man["summary"]["sturtevant_1936"],
                "hittite_divine_names": hdn_man["summary"],
                "palac_anatolian_contact": pal_man["summary"],
                "luwian_site_atlas": lsa_man["summary"],
                "cms_chic_seals": cms_man["summary"],
            }
            if args.json:
                print(json.dumps(out, ensure_ascii=False, indent=2))
            else:
                print(f"HMSI Monuments (CC BY 4.0): {out['hittite_monuments']['total_monuments']} total ({out['hittite_monuments']['luwian_inscribed']} Luwian)")
                print(f"IE-CoR Anatolian (CC BY 4.0): {out['iecor_anatolian']['total_forms']} forms ({out['iecor_anatolian']['by_language']})")
                print(f"Anatolian Emotions (CC BY 4.0): {out['anatolian_emotions']['total_entries']} entries ({out['anatolian_emotions']['with_luwian']} with Luwian)")
                print(f"TLHdig 0.4 Lemmas (CC BY 4.0): {out['tlhdig_lemmas']['total_lemmas']} lemmas ({out['tlhdig_lemmas']['by_language']})")
                print(f"Sturtevant 1936 (Public Domain): {out['sturtevant_1936']['total_entries']} entries ({out['sturtevant_1936']['lexemes']} lexemes)")
                print(f"ERC PALaC Contact (CC BY 4.0): {out['palac_anatolian_contact']['total_records']} rows ({out['palac_anatolian_contact']['sections']} sections)")
                print(f"LuwianSiteAtlas (CC BY 4.0): {out['luwian_site_atlas']['total_sites']} sites ({out['luwian_site_atlas']['distinct_provinces']} provinces)")
                print(f"CMS CHIC Seals (DAI metadata): {out['cms_chic_seals']['total_seals']} seals ({out['cms_chic_seals']['georeferenced']} georeferenced)")
                print(f"BONUS_SCRIBA Seals (CC BY-SA 3.0): {out['bonus_scriba_seals']['total_attestations']} attestations ({out['bonus_scriba_seals']['distinct_owner_names']} owners)")
                print(f"Cammarosano HDN 0.2 (CC BY-SA 4.0): {out['hittite_divine_names']['general_list_entries']} DNs ({out['hittite_divine_names']['attestation_rows']} attestations)")
            return 0

        if args.cmd == "monuments":
            rows = load_monuments()["monuments"]
            if args.luwian_only:
                rows = [r for r in rows if r["has_luwian"]]
            if args.period:
                pq = args.period.casefold()
                rows = [r for r in rows if any(pq in p.casefold() for p in r["periods"])]
            hits = [r for r in rows if _match_query(r, args.query)]
        elif args.cmd == "seals":
            rows = load_seals()["attestations"]
            if args.with_reading:
                rows = [r for r in rows if r["hieroglyphic_readings"]]
            hits = [r for r in rows if _match_query(r, args.query)]
        elif args.cmd == "iecor":
            rows = load_iecor()["forms"]
            if args.language:
                target_lang = "Luvian" if args.language == "Luwian" else args.language
                rows = [r for r in rows if r["language"] == target_lang]
            hits = [r for r in rows if _match_query(r, args.query)]
        elif args.cmd == "emotions":
            rows = load_emotions()["entries"]
            if args.luwian_only:
                rows = [r for r in rows if r["has_luwian"]]
            hits = [r for r in rows if _match_query(r, args.query)]
        elif args.cmd == "tlhdig":
            rows = load_tlhdig_lemmas()
            if args.language:
                lq = args.language.casefold()
                rows = [r for r in rows if lq in r["language"].casefold() or lq == r["language_code"].casefold()]
            q_stem = canonical_hittite_stem(args.query) if args.query else ""
            hits = [
                r for r in rows
                if not args.query
                or _match_query(r, args.query)
                or (q_stem and any(q_stem in mk for mk in r.get("match_keys", [])))
            ]
        elif args.cmd == "sturtevant":
            rows = load_sturtevant()
            q_stem = canonical_hittite_stem(args.query) if args.query else ""
            hits = [
                r for r in rows
                if not args.query
                or _match_query(r, args.query)
                or (q_stem and any(q_stem in mk for mk in r.get("match_keys", [])))
            ]
        elif args.cmd == "palac":
            rows = load_palac()
            if args.section is not None:
                rows = [r for r in rows if r.get("section_index") == args.section]
            hits = [r for r in rows if not args.query or args.query.casefold() in (r.get("search_text") or "").casefold() or _match_query(r, args.query)]
        elif args.cmd == "luwian-sites":
            rows = load_luwian_sites()
            if args.province:
                pq = args.province.casefold()
                rows = [r for r in rows if pq in (r.get("province") or "").casefold()]
            hits = [r for r in rows if _match_query(r, args.query)]
        elif args.cmd == "cms-seals":
            rows = load_cms_seals()
            if args.georeferenced_only:
                rows = [r for r in rows if r.get("lat") is not None and r.get("lon") is not None]
            hits = [r for r in rows if _match_query(r, args.query)]
        else:  # hdn
            rows = load_hdn_attestations() if args.attestations else load_hdn_list()
            if args.writing:
                rows = [r for r in rows if r.get("writing") == args.writing]
            q_stem = canonical_hittite_stem(args.query) if args.query else ""
            hits = [
                r for r in rows
                if not args.query
                or _match_query(r, args.query)
                or (q_stem and q_stem in (r.get("canonical_stem") or ""))
                or (q_stem and any(q_stem in mk for mk in r.get("match_keys", [])))
            ]
    except NotInCheckout as exc:
        print(str(exc), file=sys.stderr)
        return 2

    shown = hits[: args.limit] if args.limit > 0 else hits
    if args.json:
        print(json.dumps({"count": len(hits), "shown": len(shown), "records": shown}, ensure_ascii=False, indent=2))
        return 0

    print(f"Matched {len(hits)} record(s)" + (f" (showing {len(shown)})" if len(shown) < len(hits) else "") + ":")
    for r in shown:
        if args.cmd == "monuments":
            print(f"  {r['id']:9s} {r['name'] or ''}: {', '.join(r['periods'])} | langs={','.join(r['languages']) or '-'} | {r['url'] or ''}")
        elif args.cmd == "seals":
            rd = f" [{'; '.join(r['hieroglyphic_readings'])}]" if r["hieroglyphic_readings"] else ""
            print(f"  {r['id']} {r['owner_name'] or '(anon)'} ({r['archive_or_corpus'] or '?'} {r['seal_number'] or '?'}) {r['title_primary'] or ''}{rd}")
        elif args.cmd == "iecor":
            print(f"  {r['id']:14s} [{r['language']}] {r['concept'] or ''}: {r['form']} ({r['gloss'] or ''})")
        elif args.cmd == "emotions":
            print(f"  {r['id']} {r['lemma'] or ''} [{r['domain'] or ''}]: {r['translation'] or ''} | luw={r['forms'].get('luwian', '-')}")
        elif args.cmd == "tlhdig":
            print(f"  {r['id']} [{r['language_code']}] {r['lemma']}: {r['gloss_de'] or '(no gloss)'} | docs={r['doc_count']} tokens={r['token_count']}")
        elif args.cmd == "sturtevant":
            print(f"  {r['id']} {r['headword']} (p. {r['printed_page']}): {r['meaning']}")
        elif args.cmd == "palac":
            snippet = (r.get("search_text") or "")[:120]
            print(f"  {r['id']} [s{r.get('section_index'):02d}] {snippet}")
        elif args.cmd == "luwian-sites":
            print(f"  {r['id']:8s} {r.get('name') or ''} ({r.get('province') or '-'}/{r.get('district') or '-'}) {r.get('site_url') or ''}")
        elif args.cmd == "cms-seals":
            print(f"  {r['id']} {r.get('title') or ''} ({r.get('locality') or r.get('place_name') or '-'}) | {r.get('arachne_url') or ''}")
        elif args.attestations:
            print(f"  {r['id']} {r['dn_normalized']} ({r['epithet'] or '-'}): {r['occurrences_and_notes']}")
        else:
            corresp = f" = {', '.join(r['readings_correspondences'])}" if r["readings_correspondences"] else ""
            print(f"  {r['id']} [{r['writing']}] {r['dn']}{corresp} (att={r['attestation_rows']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
