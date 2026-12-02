#!/usr/bin/env python3
"""Read-only lookup CLI for kaphtor's open Egyptian & Coptic datasets.

Queries:
- sign       : data/ane/egyptian-hieroglyphs/unikemet_signs.jsonl (Unicode 18.0.0 UAX #57, Unicode-3.0 / CC BY 4.0)
- jsesh      : data/ane/jsesh-sign-descriptions/jsesh_signs.jsonl (JSesh signs_description.xml, CC BY 4.0)
- hieratic   : data/ane/hieratic-palaeography/hpdb_{correspondence,items}.jsonl (Tsukuba HPDB / Möller, CC BY 4.0)
- databases  : data/ane/egyptology-databases/egyptology_databases.jsonl (Zenodo 10691757, CC0 1.0)
- drat       : data/ane/drat-ritual-alchemical/drat_records.jsonl (Dufault 2022 DRAT, CC BY 4.0)
- kilani     : data/ane/kilani-group-writing/kilani_{attestations,groups,word_index}.jsonl (Kilani 2019, CC BY 4.0)
- coptic     : data/share-alike/coptic-lexicon/coptic_lemmas.jsonl (KELLIA / CDO v1.2, CC BY-SA 4.0)
- wiktionary : data/share-alike/wiktionary-egyptian/wiktionary_egyptian.jsonl (Kaikki.org, CC BY-SA 4.0)
- late       : data/share-alike/tla-late-egyptian-v19/{lemmas,sentences}.jsonl (TLA v19, CC BY-SA 4.0)
- demotic    : data/share-alike/tla-demotic-v18/{lemmas,sentences}.jsonl (TLA v18, CC BY-SA 4.0)
- ud         : data/share-alike/ud-egyptian-pc/ud_{lemmas,sentences}.jsonl (UD_Egyptian-PC, CC BY-SA 4.0)
- sae        : data/share-alike/sae-egyptian-glossary/sae_glossary.jsonl (SAW Leipzig SAE, CC BY-SA 4.0)
- amarna     : data/share-alike/amarna-cuneiform-egyptian/{amarna_egy_tagged_tokens,ea014_tokens}.jsonl (ORACC aemw/amarna, CC BY-SA 3.0)
- etym       : cross-layer trace via data/ane/oraec-coptic-etymologies/coptic_etymologies.jsonl (CC0 1.0)

Never reads or mutates Linear A data or language-identification kernels.
"""
from __future__ import annotations

import argparse
import json
import sys
import unicodedata
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.paths import ANE_DATA, SHARE_ALIKE, NotInCheckout, require


def _load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def _fold_egy(s: str | None) -> str:
    if not s:
        return ""
    s = unicodedata.normalize("NFC", s).lower().strip()
    for src, dst in (("i̯", "j"), ("ı͗", "j"), ("ȝ", "ꜣ"), ("ỉ", "j"), ("ꞽ", "j"), ("ḳ", "q"), ("ʿ", "ꜥ")):
        s = s.replace(src, dst)
    return s


def _fold_ascii(s: str | None) -> str:
    if not s:
        return ""
    s = _fold_egy(s)
    for src, dst in (("ꜣ", "a"), ("ꜥ", "a"), ("ḥ", "h"), ("ḫ", "x"), ("ẖ", "x"), ("š", "s"), ("ṯ", "t"), ("ḏ", "d")):
        s = s.replace(src, dst)
    nfkd = unicodedata.normalize("NFKD", s)
    return "".join(c for c in nfkd if not unicodedata.category(c).startswith("M"))


def load_unikemet(ane_base: Path | None = None) -> list[dict[str, Any]]:
    root = ane_base if ane_base is not None else ANE_DATA
    return _load_jsonl(require(root / "egyptian-hieroglyphs" / "unikemet_signs.jsonl", "egyptian-hieroglyphs"))


def load_jsesh(ane_base: Path | None = None) -> list[dict[str, Any]]:
    root = ane_base if ane_base is not None else ANE_DATA
    return _load_jsonl(require(root / "jsesh-sign-descriptions" / "jsesh_signs.jsonl", "jsesh-sign-descriptions"))


def load_hieratic(kind: str = "correspondence", ane_base: Path | None = None) -> list[dict[str, Any]]:
    root = ane_base if ane_base is not None else ANE_DATA
    fname = "hpdb_items.jsonl" if kind == "items" else "hpdb_correspondence.jsonl"
    return _load_jsonl(require(root / "hieratic-palaeography" / fname, f"hieratic-palaeography ({kind})"))


def load_databases(ane_base: Path | None = None) -> list[dict[str, Any]]:
    root = ane_base if ane_base is not None else ANE_DATA
    return _load_jsonl(require(root / "egyptology-databases" / "egyptology_databases.jsonl", "egyptology-databases"))


def load_oraec_etym(ane_base: Path | None = None) -> list[dict[str, Any]]:
    root = ane_base if ane_base is not None else ANE_DATA
    return _load_jsonl(require(root / "oraec-coptic-etymologies" / "coptic_etymologies.jsonl", "oraec-coptic-etymologies"))


def load_coptic(sa_base: Path | None = None) -> list[dict[str, Any]]:
    root = sa_base if sa_base is not None else SHARE_ALIKE
    return _load_jsonl(require(root / "coptic-lexicon" / "coptic_lemmas.jsonl", "coptic-lexicon"))


def load_wiktionary(sa_base: Path | None = None) -> list[dict[str, Any]]:
    root = sa_base if sa_base is not None else SHARE_ALIKE
    return _load_jsonl(require(root / "wiktionary-egyptian" / "wiktionary_egyptian.jsonl", "wiktionary-egyptian"))


def load_tla(stage: str, kind: str, sa_base: Path | None = None) -> list[dict[str, Any]]:
    root = sa_base if sa_base is not None else SHARE_ALIKE
    folder = "tla-late-egyptian-v19" if stage == "late" else "tla-demotic-v18"
    fname = "sentences.jsonl" if kind == "sentences" else "lemmas.jsonl"
    return _load_jsonl(require(root / folder / fname, f"{folder} ({kind})"))


def load_drat(ane_base: Path | None = None) -> list[dict[str, Any]]:
    root = ane_base if ane_base is not None else ANE_DATA
    return _load_jsonl(require(root / "drat-ritual-alchemical" / "drat_records.jsonl", "drat-ritual-alchemical"))


def load_kilani(kind: str = "attestations", ane_base: Path | None = None) -> list[dict[str, Any]]:
    root = ane_base if ane_base is not None else ANE_DATA
    fname = {
        "attestations": "kilani_attestations.jsonl",
        "groups": "kilani_groups.jsonl",
        "words": "kilani_word_index.jsonl",
    }[kind]
    return _load_jsonl(require(root / "kilani-group-writing" / fname, f"kilani-group-writing ({kind})"))


def load_ud(kind: str = "lemmas", sa_base: Path | None = None) -> list[dict[str, Any]]:
    root = sa_base if sa_base is not None else SHARE_ALIKE
    fname = "ud_sentences.jsonl" if kind == "sentences" else "ud_lemmas.jsonl"
    return _load_jsonl(require(root / "ud-egyptian-pc" / fname, f"ud-egyptian-pc ({kind})"))


def load_sae(sa_base: Path | None = None) -> list[dict[str, Any]]:
    root = sa_base if sa_base is not None else SHARE_ALIKE
    return _load_jsonl(require(root / "sae-egyptian-glossary" / "sae_glossary.jsonl", "sae-egyptian-glossary"))


def load_amarna(kind: str = "egy", sa_base: Path | None = None) -> list[dict[str, Any]]:
    root = sa_base if sa_base is not None else SHARE_ALIKE
    fname = "ea014_tokens.jsonl" if kind == "ea014" else "amarna_egy_tagged_tokens.jsonl"
    return _load_jsonl(require(root / "amarna-cuneiform-egyptian" / fname, f"amarna-cuneiform-egyptian ({kind})"))


def cmd_stats(args: argparse.Namespace) -> int:
    signs = load_unikemet()
    jsesh = load_jsesh()
    h_corr = load_hieratic("correspondence")
    h_items = load_hieratic("items")
    dbs = load_databases()
    drat = load_drat()
    kil_att = load_kilani("attestations")
    kil_grp = load_kilani("groups")
    kil_wi = load_kilani("words")
    etyms = load_oraec_etym()
    coptic = load_coptic()
    wikt = load_wiktionary()
    late_l = load_tla("late", "lemmas")
    late_s = load_tla("late", "sentences")
    dem_l = load_tla("demotic", "lemmas")
    dem_s = load_tla("demotic", "sentences")
    ud_l = load_ud("lemmas")
    ud_s = load_ud("sentences")
    sae = load_sae()
    am_egy = load_amarna("egy")
    am_ea14 = load_amarna("ea014")
    out = {
        "egyptian_hieroglyphs": {
            "signs": len(signs),
            "with_desc": sum(1 for r in signs if r.get("kEH_Desc")),
            "with_fval": sum(1 for r in signs if r.get("kEH_FVal")),
            "core_set_C": sum(1 for r in signs if r.get("kEH_Core") == "C"),
        },
        "jsesh_sign_descriptions": {
            "signs": len(jsesh),
            "with_values": sum(1 for r in jsesh if r.get("values")),
            "with_tags": sum(1 for r in jsesh if r.get("tags")),
        },
        "hieratic_palaeography": {
            "index_items": len(h_items),
            "correspondence_rows": len(h_corr),
        },
        "egyptology_databases": {
            "entries": len(dbs),
        },
        "drat_ritual_alchemical": {
            "recipes": len(drat),
            "distinct_manuscripts": sum(1 for r in drat if r.get("distinct_manuscript")),
        },
        "kilani_group_writing": {
            "attestations": len(kil_att),
            "with_semitic_refs": sum(1 for r in kil_att if r.get("sem_refs")),
            "groups": len(kil_grp),
            "word_index": len(kil_wi),
        },
        "oraec_coptic_etymologies": {
            "rows": len(etyms),
            "with_oraec_tla_id": sum(1 for r in etyms if r.get("oraec_tla_id")),
            "with_demotic_tla_id": sum(1 for r in etyms if r.get("demotic_tla_id")),
        },
        "coptic_lexicon": {
            "entries": len(coptic),
            "with_oraec_tla_link": sum(1 for r in coptic if r.get("oraec_tla_id") or r.get("demotic_tla_id")),
        },
        "wiktionary_egyptian": {
            "entries": len(wikt),
            "with_ipa": sum(1 for r in wikt if r.get("ipas")),
        },
        "tla_late_egyptian_v19": {
            "sentences": len(late_s),
            "lemmas": len(late_l),
        },
        "tla_demotic_v18": {
            "sentences": len(dem_s),
            "lemmas": len(dem_l),
        },
        "ud_egyptian_pc": {
            "sentences": len(ud_s),
            "lemmas": len(ud_l),
        },
        "sae_egyptian_glossary": {
            "articles": len(sae),
            "with_wb_refs": sum(1 for r in sae if r.get("wb_refs")),
        },
        "amarna_cuneiform_egyptian": {
            "egy_tagged_tokens": len(am_egy),
            "ea014_tokens": len(am_ea14),
        },
    }
    if args.json:
        print(json.dumps(out, indent=2, ensure_ascii=False))
    else:
        for k, v in out.items():
            print(f"{k}: {v}")
    return 0


def _as_list(val: Any) -> list[str]:
    if val is None:
        return []
    return val if isinstance(val, list) else [str(val)]


def cmd_sign(args: argparse.Namespace) -> int:
    signs = load_unikemet()
    hits: list[dict[str, Any]] = []
    q = (args.query or "").strip()
    q_up = q.upper()

    for r in signs:
        if args.fval:
            fv = _fold_egy(args.fval)
            fv_a = _fold_ascii(args.fval)
            vals = _as_list(r.get("kEH_FVal"))
            if not any(fv in _fold_egy(v) or fv_a in _fold_ascii(v) for v in vals):
                continue
        if args.desc and args.desc.lower() not in (r.get("kEH_Desc") or "").lower():
            continue
        if args.func and args.func.lower() not in (r.get("kEH_Func") or "").lower():
            continue
        if q:
            codes = {
                str(v).upper()
                for v in (
                    r.get("codepoint"),
                    r.get("kEH_UniK"),
                    r.get("kEH_JSesh"),
                    r.get("kEH_HG"),
                    r.get("kEH_Cat"),
                )
                if v
            }
            cp_hex = str(r.get("codepoint") or "").upper().removeprefix("U+")
            q_hex = q_up.removeprefix("U+")
            matched_cp = bool(cp_hex and q_hex and q_hex == cp_hex)
            if q != str(r.get("char") or "") and q_up not in codes and not matched_cp:
                continue
        hits.append(r)

    shown = hits[: args.limit]
    if args.json:
        print(json.dumps({"count": len(hits), "shown": len(shown), "results": shown}, indent=2, ensure_ascii=False))
    else:
        print(f"Matches: {len(hits)} (showing {len(shown)})")
        for r in shown:
            code = r.get("kEH_JSesh") or r.get("kEH_UniK") or r.get("codepoint")
            print(f"{r['char']}  {r['codepoint']}  [{code}]  fval={r.get('kEH_FVal')}  func={r.get('kEH_Func')}  desc={r.get('kEH_Desc')}")
    return 0


def cmd_jsesh(args: argparse.Namespace) -> int:
    rows = load_jsesh()
    q = (args.query or "").strip().upper()
    tag_q = (args.tag or "").strip().lower()
    val_q = (args.value or "").strip().lower()
    hits = []
    for r in rows:
        if q and (r.get("sign") or "").upper() != q:
            continue
        if tag_q and not any(tag_q in t.lower() for t in (r.get("tags") or [])):
            continue
        if val_q and not any(val_q in (v.get("transliteration") or "").lower() for v in (r.get("values") or [])):
            continue
        hits.append(r)
    shown = hits[: args.limit]
    if args.json:
        print(json.dumps({"count": len(hits), "shown": len(shown), "results": shown}, indent=2, ensure_ascii=False))
    else:
        print(f"JSesh matches: {len(hits)} (showing {len(shown)})")
        for r in shown:
            vals = [f"{v.get('transliteration')}({v.get('type')})" for v in (r.get("values") or [])]
            print(f"{r['sign']}  vals={vals}  tags={r.get('tags')}")
    return 0


def cmd_hieratic(args: argparse.Namespace) -> int:
    rows = load_hieratic("correspondence")
    q = (args.query or "").strip().upper()
    moller = (args.moller or "").strip().upper()
    hits = []
    for r in rows:
        if moller and str(r.get("moller_no") or "").upper() != moller:
            continue
        if q:
            codes = {
                str(r.get("gardiner_no") or "").upper(),
                str(r.get("jsesh") or "").upper(),
                str(r.get("mdc") or "").upper(),
                str(r.get("unicode_cp") or "").upper(),
                str(r.get("moller_no") or "").upper(),
                str(r.get("tsl_id") or "").upper(),
            }
            if q not in codes and q.lower() not in str(r.get("desc") or "").lower():
                continue
        hits.append(r)
    shown = hits[: args.limit]
    if args.json:
        print(json.dumps({"count": len(hits), "shown": len(shown), "results": shown}, indent=2, ensure_ascii=False))
    else:
        print(f"Hieratic HPDB matches: {len(hits)} (showing {len(shown)})")
        for r in shown:
            print(f"Möller={r.get('moller_no')}  Gardiner={r.get('gardiner_no')}  {r.get('unicode_char')} ({r.get('unicode_cp')})  TSL={r.get('tsl_id')}  {r.get('desc')}")
    return 0


def cmd_wiktionary(args: argparse.Namespace) -> int:
    rows = load_wiktionary()
    q = (args.query or "").strip()
    gloss_q = (args.gloss or "").strip().lower()
    q_egy = _fold_egy(q)
    q_asc = _fold_ascii(q)
    hits = []
    for r in rows:
        if args.ipa_only and not r.get("ipas"):
            continue
        if gloss_q and not any(gloss_q in g.lower() for g in (r.get("glosses") or [])):
            continue
        if q:
            w = str(r.get("word") or "")
            if not (q_egy == _fold_egy(w) or q_asc == _fold_ascii(w) or q.lower() == w.lower()):
                continue
        hits.append(r)
    shown = hits[: args.limit]
    if args.json:
        print(json.dumps({"count": len(hits), "shown": len(shown), "results": shown}, indent=2, ensure_ascii=False))
    else:
        print(f"Wiktionary Egyptian matches: {len(hits)} (showing {len(shown)})")
        for r in shown:
            ipas = [f"{x['ipa']} ({x.get('note') or ''})" for x in (r.get("ipas") or [])[:4]]
            print(f"{r.get('word')} [{r.get('pos')}]  glosses={(r.get('glosses') or [])[:3]}  ipa={ipas}")
    return 0


def cmd_databases(args: argparse.Namespace) -> int:
    rows = load_databases()
    q = (args.query or "").strip().lower()
    hits = [
        r for r in rows
        if not q or q in json.dumps(r, ensure_ascii=False).lower()
    ]
    shown = hits[: args.limit]
    if args.json:
        print(json.dumps({"count": len(hits), "shown": len(shown), "results": shown}, indent=2, ensure_ascii=False))
    else:
        print(f"Egyptology databases matches: {len(hits)} (showing {len(shown)})")
        for r in shown:
            print(f"- {r.get('Title')}  ({r.get('Author', '—')})  {r.get('Url', '')}")
    return 0


def cmd_coptic(args: argparse.Namespace) -> int:
    rows = load_coptic()
    hits: list[dict[str, Any]] = []
    q = unicodedata.normalize("NFC", (args.query or "").strip())
    ql = q.lower()
    tla_q = (args.tla_id or "").strip()

    for r in rows:
        if tla_q and str(r.get("oraec_tla_id") or "") != tla_q and str(r.get("demotic_tla_id") or "") != tla_q:
            continue
        if q:
            if (r.get("id") or "").lower() == ql:
                hits.append(r)
                continue
            orths = [unicodedata.normalize("NFC", o).lower() for f in (r.get("forms") or []) for o in (f.get("orth") or [])]
            glosses = [unicodedata.normalize("NFC", g).lower() for g in (r.get("en") or []) + (r.get("de") or [])]
            if not (any(ql in o for o in orths) or any(ql in g for g in glosses)):
                continue
        hits.append(r)

    shown = hits[: args.limit]
    if args.json:
        print(json.dumps({"count": len(hits), "shown": len(shown), "results": shown}, indent=2, ensure_ascii=False))
    else:
        print(f"Matches: {len(hits)} (showing {len(shown)})")
        for r in shown:
            en = "; ".join((r.get("en") or [])[:3])
            print(f"{r.get('id')}  {r.get('headword')}  tla={r.get('oraec_tla_id')}  dem={r.get('demotic_tla_id')}  en={en}")
    return 0


def cmd_tla(stage: str, args: argparse.Namespace) -> int:
    q = (args.query or "").strip()
    tla_q = (args.tla_id or "").strip()
    q_egy = _fold_egy(q)
    q_asc = _fold_ascii(q)

    if args.sentences:
        rows = load_tla(stage, "sentences")
        hits = []
        for r in rows:
            if tla_q:
                lids = {tok.split("|", 1)[0].strip() for tok in str(r.get("lemmatization") or "").split()}
                if tla_q not in lids:
                    continue
            if q:
                hay_t = _fold_egy(str(r.get("transliteration") or "") + " " + str(r.get("lemmatization") or ""))
                hay_g = str(r.get("translation") or "").lower()
                if not (q_egy in hay_t or q_asc in _fold_ascii(hay_t) or q.lower() in hay_g):
                    continue
            hits.append(r)
    else:
        rows = load_tla(stage, "lemmas")
        hits = []
        for r in rows:
            if tla_q and str(r.get("lemma_id") or "") != tla_q:
                continue
            if q:
                forms = [str(f) for f in (r.get("forms") or [])]
                if not (
                    str(r.get("lemma_id") or "") == q
                    or any(q_egy in _fold_egy(f) or q_asc in _fold_ascii(f) for f in forms)
                ):
                    continue
            hits.append(r)

    shown = hits[: args.limit]
    if args.json:
        print(json.dumps({"stage": stage, "mode": "sentences" if args.sentences else "lemmas", "count": len(hits), "shown": len(shown), "results": shown}, indent=2, ensure_ascii=False))
    else:
        print(f"Matches ({stage}): {len(hits)} (showing {len(shown)})")
        for r in shown:
            if args.sentences:
                print(f"[{r.get('dateNotBefore')}..{r.get('dateNotAfter')}] {r.get('transliteration')}  |  {r.get('translation')}")
            else:
                print(f"{r.get('lemma_id')}  {r.get('lemma_form')}  toks={r.get('token_count')}  sents={r.get('sentence_count')}  upos={r.get('upos_counts')}")
    return 0


def cmd_etym(args: argparse.Namespace) -> int:
    q = args.identifier.strip()
    if not q:
        print("error: identifier must be non-empty (e.g. C5 or 854495)", file=sys.stderr)
        return 2
    etyms = load_oraec_etym()
    coptic_by_id = {r["id"]: r for r in load_coptic() if r.get("id")}
    late_by_id = {str(r["lemma_id"]): r for r in load_tla("late", "lemmas")}
    dem_by_id = {str(r["lemma_id"]): r for r in load_tla("demotic", "lemmas")}

    matches = [
        e for e in etyms
        if q in {str(v) for v in (e.get("cdo_id"), e.get("oraec_tla_id"), e.get("demotic_tla_id")) if v}
    ]
    results = []
    for m in matches:
        cdo = m.get("cdo_id")
        egy = m.get("oraec_tla_id")
        dem = m.get("demotic_tla_id")
        cop = coptic_by_id.get(cdo) if cdo else None
        results.append({
            "concordance": m,
            "coptic": {
                "id": cop.get("id"),
                "headword": cop.get("headword"),
                "en": cop.get("en"),
                "de": cop.get("de"),
            } if cop else None,
            "tla_late_v19": late_by_id.get(str(egy)) if egy else None,
            "tla_demotic_v18": dem_by_id.get(str(dem)) if dem else None,
        })

    if args.json:
        print(json.dumps({"query": q, "count": len(results), "results": results}, indent=2, ensure_ascii=False))
    else:
        print(f"Etymology trace for {q}: {len(results)} match(es)")
        for item in results:
            c = item["coptic"] or {}
            print(f"  CDO={item['concordance']['cdo_id']} ({c.get('headword')}: {c.get('en')})  <--  ORAEC/TLA={item['concordance']['oraec_tla_id']}  |  Demotic={item['concordance']['demotic_tla_id']}")
    return 0


def cmd_drat(args: argparse.Namespace) -> int:
    rows = load_drat()
    q = (args.query or "").strip().lower()
    lang_q = (args.language or "").strip().lower()
    cat_q = (args.category or "").strip().lower()
    hits = []
    for r in rows:
        if lang_q and lang_q not in str(r.get("language") or "").lower():
            continue
        if cat_q and not any(cat_q in c.lower() for c in (r.get("categories") or [])):
            continue
        if q and q not in json.dumps(r, ensure_ascii=False).lower():
            continue
        hits.append(r)
    shown = hits[: args.limit]
    if args.json:
        print(json.dumps({"count": len(hits), "shown": len(shown), "results": shown}, indent=2, ensure_ascii=False))
    else:
        print(f"DRAT matches: {len(hits)} (showing {len(shown)})")
        for r in shown:
            print(f"{r.get('manuscript_recipe_id')} [{r.get('language')}] ({r.get('period')})  {r.get('recipe_title_or_outcome')}")
    return 0


def cmd_kilani(args: argparse.Namespace) -> int:
    kind = "groups" if args.groups else ("words" if args.words else "attestations")
    rows = load_kilani(kind)
    q = (args.query or "").strip()
    ql = q.lower()
    q_asc = _fold_ascii(q)
    hits = []
    for r in rows:
        if args.semitic_only and kind == "attestations" and not r.get("sem_refs"):
            continue
        if q:
            hay = json.dumps(r, ensure_ascii=False)
            if not (ql in hay.lower() or (q_asc and q_asc in _fold_ascii(hay))):
                continue
        hits.append(r)
    shown = hits[: args.limit]
    if args.json:
        print(json.dumps({"mode": kind, "count": len(hits), "shown": len(shown), "results": shown}, indent=2, ensure_ascii=False))
    else:
        print(f"Kilani ({kind}) matches: {len(hits)} (showing {len(shown)})")
        for r in shown:
            if kind == "groups":
                print(f"{r.get('group_hieroglyphs')}  = {r.get('group_value')}  refs={(r.get('appendix_a_ids') or [])[:6]}")
            elif kind == "words":
                print(f"{r.get('hieroglyphs')}  {r.get('transliteration')}  '{r.get('translation')}'  AppA={r.get('appendix_a_ids')}")
            else:
                print(f"{r.get('entry_id')}  {r.get('transliteration')}  {r.get('group_reading')}  {r.get('reconstructions')}  Cpt={r.get('coptic_forms')}  '{r.get('gloss')}'")
    return 0


def cmd_ud(args: argparse.Namespace) -> int:
    kind = "sentences" if args.sentences else "lemmas"
    rows = load_ud(kind)
    q = (args.query or "").strip()
    q_egy = _fold_egy(q)
    q_asc = _fold_ascii(q)
    hits = []
    for r in rows:
        if q:
            hay = str(r.get("text") or "") if kind == "sentences" else str(r.get("lemma") or "")
            if not (q_egy in _fold_egy(hay) or q_asc in _fold_ascii(hay)):
                continue
        hits.append(r)
    shown = hits[: args.limit]
    if args.json:
        print(json.dumps({"mode": kind, "count": len(hits), "shown": len(shown), "results": shown}, indent=2, ensure_ascii=False))
    else:
        print(f"UD_Egyptian-PC ({kind}) matches: {len(hits)} (showing {len(shown)})")
        for r in shown:
            if kind == "sentences":
                print(f"[{r.get('split')}] {r.get('sent_id')}: {r.get('text')}")
            else:
                print(f"{r.get('lemma')}  toks={r.get('token_count')}  upos={r.get('upos_counts')}")
    return 0


def cmd_sae(args: argparse.Namespace) -> int:
    rows = load_sae()
    q = (args.query or "").strip()
    ql = q.lower()
    q_asc = _fold_ascii(q)
    hits = []
    for r in rows:
        if q:
            hay = " ".join([
                str(r.get("slug") or ""),
                str(r.get("heading") or ""),
                " ".join(r.get("wb_refs") or []),
                str(r.get("text") or ""),
            ])
            if not (ql in hay.lower() or (q_asc and q_asc in _fold_ascii(hay))):
                continue
        hits.append(r)
    shown = hits[: args.limit]
    if args.json:
        print(json.dumps({"count": len(hits), "shown": len(shown), "results": shown}, indent=2, ensure_ascii=False))
    else:
        print(f"SAE Leipzig matches: {len(hits)} (showing {len(shown)})")
        for r in shown:
            print(f"{r.get('slug')}  heading={r.get('heading')}  wb={(r.get('wb_refs') or [])[:3]}")
    return 0


def cmd_amarna(args: argparse.Namespace) -> int:
    kind = "ea014" if args.ea014 else "egy"
    rows = load_amarna(kind)
    q = (args.query or "").strip().lower()
    hits = []
    for r in rows:
        if args.unlemmatized and kind == "ea014" and r.get("cf"):
            continue
        if q and q not in json.dumps(r, ensure_ascii=False).lower():
            continue
        hits.append(r)
    shown = hits[: args.limit]
    if args.json:
        print(json.dumps({"mode": kind, "count": len(hits), "shown": len(shown), "results": shown}, indent=2, ensure_ascii=False))
    else:
        print(f"Amarna Egyptian ({kind}) matches: {len(hits)} (showing {len(shown)})")
        for r in shown:
            if kind == "ea014":
                print(f"EA 014 {r.get('line_label') or ''} ({r.get('ref') or ''})  form={r.get('form')}  norm={r.get('norm')}  cf={r.get('cf')}  gw={r.get('gw')}  pos={r.get('pos')}")
            else:
                print(f"{r.get('designation')} {r.get('line_label') or ''} ({r.get('ref') or r.get('canonical_id')})  {r.get('cuneiform_form')} -> {r.get('norm')}  egy={r.get('egyptian_cf')} '{r.get('gloss')}'")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Read-only lookup across kaphtor's open Egyptian and Coptic datasets.")
    sub = p.add_subparsers(dest="cmd", required=True)

    p_stats = sub.add_parser("stats", help="Show counts across all open Egyptian and Coptic datasets.")
    p_stats.add_argument("--json", action="store_true")

    p_sign = sub.add_parser("sign", help="Look up Unicode 18.0.0 Unikemet Egyptian Hieroglyphs.")
    p_sign.add_argument("query", nargs="?", default="", help="Gardiner/JSesh code (N35), Unicode (U+13216), or glyph.")
    p_sign.add_argument("--fval", default="", help="Filter by Gardiner phonetic value (kEH_FVal).")
    p_sign.add_argument("--desc", default="", help="Filter by description substring (kEH_Desc).")
    p_sign.add_argument("--func", default="", help="Filter by functional role substring (kEH_Func).")
    p_sign.add_argument("--limit", type=int, default=20)
    p_sign.add_argument("--json", action="store_true")

    p_js = sub.add_parser("jsesh", help="Search JSesh Egyptian hieroglyph descriptions, phonetic values, and visual tags.")
    p_js.add_argument("query", nargs="?", default="", help="Gardiner/JSesh sign code (e.g. A1, G17).")
    p_js.add_argument("--tag", default="", help="Filter by JSesh visual tag (e.g. foreigner, seated).")
    p_js.add_argument("--value", default="", help="Filter by phonetic/ideographic value.")
    p_js.add_argument("--limit", type=int, default=20)
    p_js.add_argument("--json", action="store_true")

    p_hi = sub.add_parser("hieratic", help="Search Tsukuba Hieratische Paläographie DB (Möller 1909-36) concordances.")
    p_hi.add_argument("query", nargs="?", default="", help="Gardiner code, Möller number, Unicode, TSL ID, or description.")
    p_hi.add_argument("--moller", default="", help="Exact Möller number.")
    p_hi.add_argument("--limit", type=int, default=20)
    p_hi.add_argument("--json", action="store_true")

    p_wk = sub.add_parser("wiktionary", help="Search Wiktionary Ancient Egyptian lexicon (English glosses + dated IPA).")
    p_wk.add_argument("query", nargs="?", default="", help="Egyptian transliteration (e.g. pr, gp).")
    p_wk.add_argument("--gloss", default="", help="English gloss substring.")
    p_wk.add_argument("--ipa-only", action="store_true", help="Restrict to entries carrying reconstructed IPA.")
    p_wk.add_argument("--limit", type=int, default=20)
    p_wk.add_argument("--json", action="store_true")

    p_db = sub.add_parser("databases", help="Search the Ilin-Tomich & Konrad (2024) Egyptological databases catalog.")
    p_db.add_argument("query", nargs="?", default="", help="Keyword substring.")
    p_db.add_argument("--limit", type=int, default=20)
    p_db.add_argument("--json", action="store_true")

    p_cop = sub.add_parser("coptic", help="Search the Comprehensive Coptic Lexicon v1.2 (KELLIA/CDO).")
    p_cop.add_argument("query", nargs="?", default="", help="CDO ID (C5), Coptic form, or English/German gloss.")
    p_cop.add_argument("--tla-id", default="", help="Filter by joined ORAEC/TLA Earlier Egyptian or Demotic ID.")
    p_cop.add_argument("--limit", type=int, default=20)
    p_cop.add_argument("--json", action="store_true")

    for stage in ("late", "demotic"):
        ps = sub.add_parser(stage, help=f"Search TLA {'Late Egyptian v19' if stage == 'late' else 'Demotic v18'}.")
        ps.add_argument("query", nargs="?", default="", help="Transliteration, lemma ID, or German gloss (with --sentences).")
        ps.add_argument("--tla-id", default="", help="Exact TLA lemma ID.")
        ps.add_argument("--sentences", action="store_true", help="Search sentence rows instead of aggregated lemmas.")
        ps.add_argument("--limit", type=int, default=20)
        ps.add_argument("--json", action="store_true")

    p_etym = sub.add_parser("etym", help="Trace a CDO, Earlier Egyptian TLA, or Demotic TLA ID across layers.")
    p_etym.add_argument("identifier", help="CDO ID (e.g. C5), ORAEC/TLA ID (e.g. 854495), or Demotic ID.")
    p_etym.add_argument("--json", action="store_true")

    p_drat = sub.add_parser("drat", help="Search DRAT ritual and alchemical manuscripts/recipes (Dufault 2022).")
    p_drat.add_argument("query", nargs="?", default="", help="Keyword substring across recipe title, archive, or notes.")
    p_drat.add_argument("--language", default="", help="Filter by language (e.g. Hieratic, Demotic, Coptic, Greek).")
    p_drat.add_argument("--category", default="", help="Filter by recipe category (e.g. Alchemy, Healing).")
    p_drat.add_argument("--limit", type=int, default=20)
    p_drat.add_argument("--json", action="store_true")

    p_kil = sub.add_parser("kilani", help="Search Kilani (2019) Egyptian Group Writing vocalizations and syllabic groups.")
    p_kil.add_argument("query", nargs="?", default="", help="Transliteration, gloss, group reading, Semitic cognate, or Coptic form.")
    kil_mode = p_kil.add_mutually_exclusive_group()
    kil_mode.add_argument("--groups", action="store_true", help="Search the 63-row syllabic group index instead of Appendix A.")
    kil_mode.add_argument("--words", action="store_true", help="Search the 125-row word & toponym index.")
    p_kil.add_argument("--semitic-only", action="store_true", help="Restrict Appendix A to entries with Semitic cognate notes.")
    p_kil.add_argument("--limit", type=int, default=20)
    p_kil.add_argument("--json", action="store_true")

    p_ud = sub.add_parser("ud", help="Search UD_Egyptian-PC Earlier Egyptian (Pyramid & Coffin Texts) treebank.")
    p_ud.add_argument("query", nargs="?", default="", help="Earlier Egyptian lemma or sentence substring.")
    p_ud.add_argument("--sentences", action="store_true", help="Search sentences instead of aggregated lemmas.")
    p_ud.add_argument("--limit", type=int, default=20)
    p_ud.add_argument("--json", action="store_true")

    p_sae = sub.add_parser("sae", help="Search SAW Leipzig Science in Ancient Egypt medical/botanical/mineral glossary.")
    p_sae.add_argument("query", nargs="?", default="", help="Slug, Egyptian term, Wb ref, or German commentary substring.")
    p_sae.add_argument("--limit", type=int, default=20)
    p_sae.add_argument("--json", action="store_true")

    p_am = sub.add_parser("amarna", help="Search ORACC Amarna cuneiform-vocalized Egyptian tokens and EA 014 gift list.")
    p_am.add_argument("query", nargs="?", default="", help="Cuneiform form, Egyptian lemma, or gloss substring.")
    p_am.add_argument("--ea014", action="store_true", help="Search the 1,552-token EA 014 (P271097) gift inventory.")
    p_am.add_argument("--unlemmatized", action="store_true", help="With --ea014, restrict to unlemmatized candidate tokens.")
    p_am.add_argument("--limit", type=int, default=20)
    p_am.add_argument("--json", action="store_true")

    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if hasattr(args, "limit") and args.limit <= 0:
        parser.error("--limit must be a positive integer")
    try:
        if args.cmd == "stats":
            return cmd_stats(args)
        if args.cmd == "sign":
            return cmd_sign(args)
        if args.cmd == "jsesh":
            return cmd_jsesh(args)
        if args.cmd == "hieratic":
            return cmd_hieratic(args)
        if args.cmd == "wiktionary":
            return cmd_wiktionary(args)
        if args.cmd == "databases":
            return cmd_databases(args)
        if args.cmd == "coptic":
            return cmd_coptic(args)
        if args.cmd in ("late", "demotic"):
            return cmd_tla(args.cmd, args)
        if args.cmd == "etym":
            return cmd_etym(args)
        if args.cmd == "drat":
            return cmd_drat(args)
        if args.cmd == "kilani":
            return cmd_kilani(args)
        if args.cmd == "ud":
            return cmd_ud(args)
        if args.cmd == "sae":
            return cmd_sae(args)
        if args.cmd == "amarna":
            return cmd_amarna(args)
    except NotInCheckout as exc:
        print(f"stopped: {exc}", file=sys.stderr)
        return 2
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
