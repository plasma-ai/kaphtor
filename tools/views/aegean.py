"""The record wiki's Aegean pages: the Eteocretan inscriptions with their word analyses, the Phaistos Disc with a
page per sign, and the Cypro-Minoan catalogue (data/ane/cypro-minoan/) with a page per text and its indexes by site
and object type; it carries no transcription, and a statement in its source's own words shows as a pointer. A
translated text's page (translations.json) adds the reading word by word, with the sign group, line and Appendix A
page of each word read and no group for a word left unread, and an index lists the texts translated. Analytical
indexes render the read-word grammar hypotheses (grammar.md), lexicon (lexicon.md), onomasticon (onomasticon.md), and
72-sign aggregate syllabary grid (grid.md).

Each set is optional: a data folder without its files gets no pages. Transcriptions go in code blocks, since a
combining dot after `|` would attach to a table pipe. The disc's readings are EXPLORATORY, below the decipherment's
tiers, and say so. Process fields (`campaign_*`) and the files' own metadata (authors, versions, dates of editing)
are not rendered.
"""
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

from .markdown import escape as esc
from .markdown import link, table
from .model import doc_path, natural, slug, word_path
from .render import _page, _words, collect

# relationship_to_linear_a -> (the desc's name, the tag) of the control texts the Eteocretan file also holds.
CONTROLS = {"eteocypriote_control_only": ("Eteocypriot control", "eteocypriot")}
DISC_FIELDS = (("Site", "site"), ("Date", "date_range"), ("Other dates", "date_range_alternatives"),
               ("Material", "material"), ("Diameter (cm)", "dimensions_cm"), ("Technique", "technique"),
               ("Reading direction", "reading_direction"), ("Within a group", "within_group_direction"),
               ("Found", "discovery"), ("Held at", "current_location"), ("Signs", "total_signs"),
               ("Sign occurrences", "total_occurrences"), ("Groups", "group_count"), ("Licence", "data_license"))


def _read(folder: Path, name: str):
    path = folder / name
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def _value(value) -> str:
    if isinstance(value, (str, int, float)):
        return esc(value)
    if isinstance(value, list) and all(isinstance(v, str) for v in value):
        return esc("; ".join(value))
    if isinstance(value, dict) and all(isinstance(v, (str, int, float)) for v in value.values()):
        return esc("; ".join(f"{_words(k)} {v}" for k, v in value.items()))
    return esc(json.dumps(value, ensure_ascii=False))


def _ch_value_label(rec: dict) -> str:
    """A CH sign value as the sign pages and the index show it: /value/ (TIER), or "unassigned"."""
    if not rec.get("value"):
        return ""
    return "unassigned" if rec.get("tier") == "UNASSIGNED" else f"/{rec['value']}/ ({rec['tier']})"


def _ch_value_rows(entries: list | None) -> list[list[str]]:
    """Rows of a CH sign's `alternates` or `rejected` values: [value, evidence]."""
    return [[esc(e.get("value") or ""), _value(e.get("evidence") or "")] for e in entries or [] if isinstance(e, dict)]


def _pd_value_rows(entries: list | None) -> list[list[str]]:
    """Rows of a Phaistos Disc sign's `alternates` or `rejected` values: [value, source or "via ...", evidence]."""
    return [[esc(e.get("value") or ""),
             esc("; ".join(filter(None, (e.get("source"), e.get("via") and f"via {e['via']}")))),
             _value(e.get("evidence") or "")] for e in entries or [] if isinstance(e, dict)]


# ---------------------------------------------------------------- Eteocretan

def eteocretan(folder: Path) -> dict[str, str]:
    inscriptions = _read(folder, "eteocretan_inscriptions.json")
    if not inscriptions:
        return {}
    analyses = (_read(folder, "eteocretan_word_analysis.json") or {}).get("words", [])
    out = []
    for r in inscriptions["inscriptions"]:
        path = f"wiki/aegean/eteocretan/{slug(r['id'])}"
        status = r.get("status") or ""
        name, tag = CONTROLS.get(r.get("relationship_to_linear_a"), ("Eteocretan", "eteocretan"))
        fields = {"title": r.get("common_name") or r["id"],
                  "desc": f"{name} inscription, {r.get('site')}, {r.get('date')}; {_words(status).lower()}.",
                  "tags": ["aegean", tag, status.lower()], "kind": "eteocretan_inscription", "id": r["id"],
                  "site": r.get("site"), "status": status}
        rows = [[name, esc(r.get(key) or "")] for name, key in (
            ("Site", "site"), ("Object", "object_type"), ("Date", "date"), ("Script", "script"),
            ("Direction", "direction"), ("Relation to Linear A", "relationship_to_linear_a"), ("Status", "status"))]
        body = ["## Record", ""] + table(["Field", "Value"], rows) + [""]
        body += ["## Text", "", "```text", *(r.get("current_transliteration") or []), "```", ""]
        if r.get("greek_parallel_text"):
            body += ["Greek: " + esc(r["greek_parallel_text"]), ""]
        if r.get("gordon_transliteration"):
            body += ["Gordon's transliteration:", "", "```text", *r["gordon_transliteration"], "```", ""]
        readings = r.get("gordon_word_readings") or []
        if readings:
            body += ["## Gordon's readings", ""] + table(["Form", "Meaning", "Basis", "Constraint"], [
                [esc(w.get("form") or ""), esc(w.get("meaning") or ""), esc(w.get("basis") or ""),
                 esc(w.get("constraint") or "")] for w in readings]) + [""]
        words = [w for w in analyses if w.get("inscription_id") == r["id"]]
        if words:
            body += ["## Word analysis", ""] + table(["Form", "Gordon's meaning", "Root", "Basis", "Constraint",
                                                      "Status"], [
                [esc(w.get("form") or ""), esc(w.get("gordon_meaning") or ""), esc(w.get("root") or ""),
                 esc(w.get("basis") or ""), esc(w.get("constraint_type") or ""), esc(w.get("status") or "")]
                for w in words]) + [""]
        if r.get("source_refs"):
            body += ["## Sources", ""] + [f"- {esc(s)}" for s in r["source_refs"]] + [""]
        out.append(_page(path, fields, body))
    return collect(out)


# ---------------------------------------------------------------- Phaistos Disc

def sign_name(key: str, sign: dict) -> str:
    return f"PD{sign['number']:02d}" if isinstance(sign.get("number"), int) else slug(key)


def _sign_link(number: int, names: dict[int, str]) -> str:
    return link(f"wiki/aegean/phaistos_disc/signs/{names[number]}", str(number)) if number in names else str(number)


def phaistos(folder: Path) -> dict[str, str]:
    disc = _read(folder, "phaistos_disc.json")
    if not disc:
        return {}
    bridge = {b["pd_sign"]: b for b in (_read(folder, "phaistos_disc_sign_map.json") or {}).get("sign_bridge", [])
              if isinstance(b.get("pd_sign"), int)}
    signs = disc.get("signs") or {}
    names = {s["number"]: sign_name(k, s) for k, s in signs.items() if isinstance(s.get("number"), int)}
    groups = [g for side in ("side_A", "side_B") for g in (disc.get("transcription") or {}).get(side, [])]
    meta = disc.get("metadata") or {}
    out = []

    rows = [[name, _value(meta[key])] for name, key in DISC_FIELDS if meta.get(key) not in (None, "", [], {})]
    body = ["## Record", ""] + table(["Field", "Value"], rows) + [""]
    body += ["## Groups", "", ("The partial readings are EXPLORATORY: below the decipherment's confidence tiers, read "
                               "through the Phaistos and Linear A sign correspondences given, with their sources, on "
                               "each sign page."), ""]
    body += table(["Group", "Signs", "Oblique stroke", "Partial reading", "Coverage", "Confidence"], [
        [esc(g["group"]), " ".join(_sign_link(n, names) for n in g.get("signs") or []),
         "yes" if g.get("has_oblique_stroke") else "",
         esc((g.get("proposed_readings") or {}).get("partial_transliteration") or ""),
         f"{(g.get('proposed_readings') or {}).get('coverage_pct', 0)}%",
         esc((g.get("proposed_readings") or {}).get("confidence") or "")] for g in groups]) + [""]
    fields = {"title": "Phaistos Disc", "desc": f"The Phaistos Disc: {len(groups)} sign groups, readings EXPLORATORY.",
              "tags": ["aegean", "phaistos-disc"], "kind": "phaistos_disc"}
    out.append(_page("wiki/aegean/phaistos_disc/disc", fields, body))

    for key in sorted(signs, key=natural):
        sign = signs[key]
        name = sign_name(key, sign)
        number = sign.get("number")
        corr, b = sign.get("la_correspondence") or {}, bridge.get(number) or {}
        fields = {"title": f"PD {number}" if isinstance(number, int) else _words(key),
                  "desc": f"Phaistos Disc sign {number if isinstance(number, int) else _words(key)}, "
                          f"{(sign.get('name') or '').lower()}.",
                  "tags": ["aegean", "phaistos-disc", "sign"], "kind": "phaistos_sign", "sign": key,
                  "sign_number": number}
        unicode = str(sign.get("unicode", ""))
        glyph = chr(int(unicode[2:], 16)) if unicode.startswith("U+") else ""  # noqa: FURB166 (the prefix is "U+")
        rows = [["Name", esc(sign.get("name") or "")], ["Description", esc(sign.get("description") or "")],
                ["Unicode", esc(sign.get("unicode") or "")]]
        body = ["## Sign", ""] + table(["Field", "Value"], rows) + [""]
        if glyph:
            body += ["```text", glyph, "```", ""]
        bridge_rows = [[label, esc(value)] for label, value in (
            ("Linear A value", corr.get("la_value") or b.get("la_phonetic_value")),
            ("Linear A sign", corr.get("la_sign") or b.get("la_correspondent")),
            ("Cretan Hieroglyphic", corr.get("ch_intermediary") or b.get("ch_correspondent")),
            ("Confidence", corr.get("bridge_confidence") or b.get("bridge_confidence")),
            ("Basis", corr.get("bridge_basis") or b.get("bridge_basis"))) if value]
        if bridge_rows:
            body += ["## Bridge to Linear A", ""] + table(["Field", "Value"], bridge_rows) + [""]
        evidence = corr.get("evidence") or b.get("evidence") or []
        if evidence:
            body += ["### Evidence", ""] + [f"- {esc(e)}" for e in evidence] + [""]
        for heading, field in (("Alternate values", "alternates"), ("Rejected values", "rejected")):
            rows = _pd_value_rows(corr.get(field) or b.get(field))
            if rows:
                body += [f"### {heading}", ""] + table(["Value", "Source", "Evidence"], rows) + [""]
        found = [g["group"] for g in groups if number in (g.get("signs") or [])]
        if found:
            body += ["## Groups", "", f"In {len(found)} group(s): " + ", ".join(esc(g) for g in found) + ".", ""]
        out.append(_page(f"wiki/aegean/phaistos_disc/signs/{name}", fields, body))
    return collect(out)


# ---------------------------------------------------------------- Cypro-Minoan

CM = "wiki/aegean/cypro-minoan"
CM_FIELDS = (("identity", "Identity"), ("museum_no", "Museum number"), ("editions", "Editions"),
             ("findspot", "Findspot"), ("date", "Date"), ("dimensions", "Dimensions"), ("object", "Object"),
             ("document_form", "Document form"), ("hand", "Hand"), ("visual_evidence", "Visual evidence"))
CM_POINTER = "*the source's own words, not reproduced*"
CM_OTHER = "other"
# the key prints "Metal base" for Mvas, so its object decodes to "vas"; the texts under it are bowls (its type note)
CM_OBJECTS = {"vas": "vessel"}


def _cm_catalogue(folder: Path) -> dict | None:
    """The catalogue beside the Linear A folder, in the repository's layout: data/ane/cypro-minoan/."""
    return _read(Path(folder).parent / "ane" / "cypro-minoan", "catalogue.json")


def _cm_translations(folder: Path) -> dict:
    """The translated texts beside the catalogue, keyed by siglum; none without the file."""
    return (_read(Path(folder).parent / "ane" / "cypro-minoan", "translations.json") or {}).get("translations") or {}


def _cm_file(folder: Path, name: str) -> dict | None:
    """Read an optional Cypro-Minoan analytical JSON file beside catalogue.json."""
    return _read(Path(folder).parent / "ane" / "cypro-minoan", name)


def _cm_grammar_page(grammar: dict, catalogue: dict) -> tuple[str, str]:
    hyps = grammar.get("hypotheses") or []
    rows = []
    for h in hyps:
        sigs = []
        seen: set[str] = set()
        for ev in h.get("structural_evidence") or []:
            s = ev.get("siglum")
            if s and s not in seen:
                seen.add(s)
                sigs.append(link(_cm_path(s, catalogue[s]), esc(_cm_name(s, catalogue[s]))) if s in catalogue else esc(s))
        rows.append([
            esc(h["id"]),
            esc(h["area"]),
            esc(h["tier"]),
            esc(h["text_basis"]),
            esc(h["label"]),
            ", ".join(sigs),
            esc(h["proposed_function"]),
        ])
    body = [
        (f"{len(hyps)} tiered Cypro-Minoan grammatical, morphological, syntactic, phonological, orthographic, and "
         "subcorpus-isogloss hypotheses attested exclusively by ruled signs (T5 compliant; unvalued-sign hypotheses "
         "stay outside this repository). Strictly isolated from Linear A."),
        "",
        *table(["ID", "Area", "Tier", "Text basis", "Hypothesis", "Key texts", "Proposed function"], rows),
        "",
    ]
    return _page(f"{CM}/grammar", {
        "title": "Cypro-Minoan grammar hypotheses",
        "desc": "Tiered, falsifiable Cypro-Minoan morphological, syntactic, phonological, and orthographic hypotheses.",
        "tags": ["aegean", "cypro-minoan"], "kind": "cypro_minoan_index"}, body)


def _cm_lexicon_page(lexicon: dict, catalogue: dict) -> tuple[str, str]:
    entries = lexicon.get("entries") or []
    stems = [e for e in entries if e["entry_kind"] == "paradigm_stem"]
    lexical = [e for e in entries if e["entry_kind"] == "lexical"]
    names = [e for e in entries if e["entry_kind"] == "name_ref"]
    phonetic = [e for e in entries if e["entry_kind"] == "phonetic_entry"]

    def _att_links(atts: list[dict]) -> str:
        out_s: list[str] = []
        seen: set[str] = set()
        for a in atts:
            s = a.get("siglum")
            if s and s not in seen:
                seen.add(s)
                out_s.append(link(_cm_path(s, catalogue[s]), esc(_cm_name(s, catalogue[s]))) if s in catalogue else esc(s))
        return ", ".join(out_s[:4]) + (f" (+{len(out_s) - 4})" if len(out_s) > 4 else "")

    body = [
        (f"Language-neutral Cypro-Minoan lexicon covering {len(entries)} entries built exclusively from ruled signs: "
         f"{len(stems)} paradigm stems (`gloss: null` permitted), {len(lexical)} curated lexical entries, "
         f"{len(names)} onomastic references (see {link(f'{CM}/onomasticon', 'Cypro-Minoan onomasticon')}), "
         f"and {len(phonetic)} phonetic-only word types. Strictly isolated from Linear A."),
        "",
        "## Paradigm stems",
        "",
        *table(
            ["Stem", "Values", "Tier", "Affiliation", "Members", "Grammar refs", "Texts"],
            [[esc(e["reading"]), esc(e["values"]), esc(e["tier"] or ""), esc(e["language_affiliation"]),
              esc(", ".join(m["reading"] for m in e["paradigm_members"])),
              esc(", ".join(e["grammar_hypothesis_refs"])), _att_links(e["attestations"])] for e in stems],
        ),
        "",
        "## Curated lexical entries",
        "",
        *table(
            ["Reading", "Group", "Values", "Tier", "Affiliation", "Gloss", "Texts"],
            [[esc(e["reading"]), esc(e["cypro_minoan"]), esc(e["values"]), esc(e["tier"] or ""),
              esc(e["language_affiliation"]), esc(e["gloss"] or ""), _att_links(e["attestations"])] for e in lexical],
        ),
        "",
    ]
    return _page(f"{CM}/lexicon", {
        "title": "Cypro-Minoan lexicon",
        "desc": "Language-neutral Cypro-Minoan lexicon covering paradigm stems, curated lexical items, onomastic links, and read word types.",
        "tags": ["aegean", "cypro-minoan"], "kind": "cypro_minoan_index"}, body)


def _cm_onomasticon_page(onom: dict, lexicon: dict) -> tuple[str, str]:
    lex_by_id = {e["entry_id"]: e for e in (lexicon.get("entries") or [])}
    entries = onom.get("entries") or []
    rows = []
    for o in entries:
        le = lex_by_id.get(o["lexicon_ref"]) or {}
        rows.append([
            esc(o["normalized_name"]),
            esc(le.get("cypro_minoan") or ""),
            esc(le.get("values") or ""),
            esc(o["name_type"]),
            esc(o["language_affiliation"]),
            esc(", ".join(o["attestation_sites"])),
            esc(o["syntax_context"]),
            esc(o["caveats"]),
        ])
    body = [
        (f"Non-duplicating Cypro-Minoan onomasticon overlay ({len(entries)} names linked 1-to-1 to "
         f"{link(f'{CM}/lexicon', 'Cypro-Minoan lexicon')}), separating CM 3 Ugarit prosopography (`RASH Atab 004`) "
         "from Cyprus CM 1 clay balls, vessels, seals, cylinders, and CM 2 candidates."),
        "",
        *table(["Name", "Group", "Values", "Type", "Affiliation", "Sites", "Syntax context", "Caveats"], rows),
        "",
    ]
    return _page(f"{CM}/onomasticon", {
        "title": "Cypro-Minoan onomasticon",
        "desc": "Cypro-Minoan personal names, patronymics, gentilics, and toponym candidates linked 1-to-1 to the lexicon.",
        "tags": ["aegean", "cypro-minoan"], "kind": "cypro_minoan_index"}, body)


def _cm_grid_page(grid: dict) -> tuple[str, str]:
    sub_rows = []
    for sub, info in sorted((grid.get("subcorpus_grids") or {}).items()):
        filled = info.get("filled_cells") or {}
        empty = info.get("empty_cells") or []
        sub_rows.append([esc(sub), str(info.get("attested_ruled_signs", 0)), str(len(filled)),
                         str(len(empty)), esc(", ".join(empty))])
    allo_rows = [
        [esc(a["value"]), esc(", ".join(a["cm1_signs"])), esc(", ".join(a["cm2_signs"])),
         esc(", ".join(a["cm3_signs"])), esc(a["split_evidence"])]
        for a in (grid.get("allograph_pairs") or [])
    ]
    body = [
        f"Aggregate Cypro-Minoan syllabary coverage: **{grid['ruled_sign_count']} ruled signs** and "
        f"**{grid['unvalued_sign_count']} unvalued signs** (`{len(grid.get('global_empty_cells') or [])}` global "
        "empty `C x V` cells: " + esc(", ".join(grid.get("global_empty_cells") or [])) + "). "
        "Unvalued sign sequences stay outside this repository under T5.",
        "",
        "## Subcorpus grid coverage",
        "",
        *table(["Subcorpus", "Ruled signs", "Filled cells", "Empty cells", "Empty cell list"], sub_rows),
        "",
        "## Regional allograph splits",
        "",
        *table(["Value", "CM 1", "CM 2", "CM 3", "Split evidence"], allo_rows),
        "",
    ]
    return _page(f"{CM}/grid", {
        "title": "Cypro-Minoan syllabary grid",
        "desc": "Aggregate Cypro-Minoan C x V grid coverage across CM 1–3, global empty cells, and regional allograph pairs.",
        "tags": ["aegean", "cypro-minoan"], "kind": "cypro_minoan_index"}, body)


def _cm_rival(v: dict) -> str:
    """A rival of a word left unread ships without its reading, which would spell the group."""
    return (f"{v['proposer']}" + (f", {v['reading']}" if v.get("reading") else "")
            + (f", {v['gloss']}" if v.get("gloss") else "")
            + f" ({v['work']}, {v['page']})" + (f" [{v['note']}]" if v.get("note") else ""))


def _cm_reading(rec: dict) -> list[str]:
    """The Translation section: the translation, its source, tier and state, a row per word, then the notes."""
    words = rec["words"]
    rows = []
    for w in words:
        kind = ", ".join(filter(None, (w["reading_type"] and w["reading_type"].lower(), w["confidence"],
                                       "emended text" if w["text"] == "emended" else None)))
        rows.append([esc(w["line"] or ""), esc(w["page"]), esc(w["cypro_minoan"]) if w["cypro_minoan"] else "*not reproduced*",
                     esc("-".join(v or "?" for v in w["values"])), esc(w["reading"] or ""), esc(w["gloss"] or ""),
                     esc(kind), esc("; ".join(_cm_rival(v) for v in w["rivals"])), esc(w["note"] or "")])
    state = f"{rec['source']}'s reading, {rec['confidence']}, {rec['status'] or 'complete'}; {len(words)} words."
    body = ["## Translation", "", esc(rec["translation"]), "", esc(state), ""]
    body += table(["Line", "Page", "Group", "Values", "Reading", "Gloss", "Tier", "Rivals", "Note"], rows) + [""]
    for paragraph in (rec.get("notes") or "").split("\n\n"):
        body += [esc(paragraph), ""] if paragraph else []
    return body


def _cm_path(key: str, r: dict) -> str:
    return f"{CM}/{r['site_code'] or CM_OTHER}/{slug(key)}"


def _cm_where(cites: list[dict]) -> str:
    return "; ".join(c["work"] + (f" ({c['chapter']})" if c.get("chapter") else "")
                     + (f", {c['page']}" if c.get("page") else "") + (f", fig. {c['figure']}" if c.get("figure") else "")
                     + (f", table {c['table']}" if c.get("table") else "") for c in cites)


def _cm_name(key: str, r: dict) -> str:
    return r["siglum"] or key


def _cm_years(rng: list[int] | None) -> str:
    return f"{rng[0]}–{rng[1]} BCE" if rng else ""


def _cm_said(st: dict) -> str:
    return CM_POINTER if st.get("pointer") else esc(f"\"{st['text']}\"")


def _cm_dating(r: dict) -> tuple[list[list[str]], list[str]]:
    """The Date, Script and Subcorpus rows of the record table, a null field with its reason, a cite or a statement
    with its note; then the statements set against the lead, as a table of their own."""
    why, sources = r["null_reasons"], r["field_sources"]
    if r["period_code"] is None:
        rows = [["Date", esc(f"none: {why['period_code']}")]]
    else:
        years = (f"{_cm_years(r['date_range_bce'])} (Valério 2016, 39)" if r["date_range_bce"]
                 else f"no years: {why['date_range_bce']}")
        b = r["dating_basis"]
        rows = [["Date", esc(f"{r['period_code']} ({r['period_label']}), {years}; {r['dating_status']}, certainty "
                             f"{r['date_certainty']}; lead statement: {b['source']}, ") + _cm_said(b)
                 + esc(f" ({_cm_where(b['cites'])})" + (f"; {b['note']}" if b.get("note") else ""))]]
    for field, label in (("script", "Script"), ("subcorpus", "Subcorpus")):
        refs = "; ".join(_cm_where([c]) + (f" ({c['note']})" if c.get("note") else "")
                         for c in sources.get(field, []))
        rows.append([label, esc(f"none: {why[field]}" if r[field] is None
                                else "; ".join(filter(None, (r[field], refs))))])
    against = []
    if r["conflicts"]:
        against = ["Set against the lead statement:", ""] + table(["Statement", "Period", "Relation", "Source"], [
            [_cm_said(c) + (esc(f" ({c['note']})") if c.get("note") else ""),
             esc(", ".join(filter(None, (c["period_code"], _cm_years(c["date_range_bce"]))))),
             esc(c["relation"]), esc(f"{c['source']}; {_cm_where(c['cites'])}")] for c in r["conflicts"]]) + [""]
    return rows, against


def _cm_page(key: str, r: dict, reading: dict | None = None) -> tuple[str, str]:
    sources, t, e = r["field_sources"], r["hochymin_type"] or {}, r["edition"]
    number = r["corpus_no"] or ("none, outside Valério 2016, Appendix A" if r["witness"] else "none")
    rows = [["## number", esc(number)]]
    if r["site_code"]:
        place = f"{r['site']} ({r['site_code']}{'?' if r['site_queried'] else ''})" if r["site"] else r["site_code"]
        rows.append(["Site", esc("; ".join(filter(None, (place, _cm_where(sources.get("site", []))))))])
    a = r["site_authorities"]
    if a:
        ids = ", ".join(f"{name} {a[k]}" for k, name in (("pleiades", "Pleiades"), ("tm", "Trismegistos")) if a.get(k))
        rows.append(["Identity controls", esc(f"{ids or 'none'} (match: {a['match']})"
                                              + (f"; {a['note']}" if a.get("note") else ""))])
    if t:
        rows.append(["Object type", esc(f"{r['type_code']}, {t['gloss']}; {_cm_where(sources.get('hochymin_type', []))}"
                                        + (f". {t['note']}" if t.get("note") else ""))])
    dating, against = _cm_dating(r)
    rows += dating
    rows.append(["Status", esc(_words(r["inclusion_status"] or "outside Appendix A"))])
    if e["of_record"]:
        pages = e["appendix_a_pages"]
        span = (f", Appendix A, {pages[0]}–{pages[-1]}" if len(pages) > 1 else f", Appendix A, {pages[0]}") \
            if pages else ""
        rows.append(["Edition of record", esc(f"{e['of_record']}, transcribed in Valério 2016{span}; "
                                              + ("verified" if e["verified"] else "unverified"))])
    body = ["## Record", ""] + table(["Field", "Value"], rows) + [""] + against
    if e["of_record"] and not e["verified"] and e.get("verification_note"):
        body += [esc(e["verification_note"]), ""]
    if e.get("edition_note"):
        body += [esc(e["edition_note"]), ""]
    if r["siglum_note"]:
        body += [f"Siglum: {esc(r['siglum_note']['note'])} ({esc(_cm_where(r['siglum_note']['cites']))})", ""]
    if r["siglum_exception"]:  # its reason opens "No siglum: ..."
        x = r["siglum_exception"]
        body += [f"{esc(x['reason'])} ({esc(_cm_where(x['cites']))})", ""]
    if r["witness"]:
        w = r["witness"]
        body += [f"Outside Appendix A: {esc(w['what'])} ({esc(_cm_where(w['cites']))})", ""]
    if reading:
        body += _cm_reading(reading)
    present = [(field, label) for field, label in CM_FIELDS if r[field]]
    if present:
        body += ["## Metadata", ""]
        for field, label in present:
            body += [f"### {label}", ""] + table(["Statement", "Source", "Note"], [
                [(CM_POINTER if st.get("pointer") else esc(st["text"]))
                 + (esc(f" [{st['basis']}]") if st.get("basis") else "")
                 + (esc(f" (relayed from {st['relayed_from']})") if st.get("relayed_from") else ""),
                 esc(_cm_where(st["cites"])), esc(st.get("note") or "")] for st in r[field]]) + [""]
    missing = [label.lower() for field, label in CM_FIELDS if not r[field]]
    if missing:
        body += ["No held source states its " + ", ".join(missing) + ".", ""]
    beyond = " beyond the sign groups of the words read" if reading else ""
    body += [(f"No transcription is reproduced here{beyond}: Valério 2016, Appendix A transcribes the corpus under terms "
              "that allow private research use only, and the edition row names its pages."), ""]
    what = (t.get("object") or "").strip()
    what = CM_OBJECTS.get(what, what) or "object not decoded"
    place = f", {'perhaps ' if r['site_queried'] else ''}from {r['site']}" if r["site"] else ""
    number = r["corpus_no"] or ("outside Appendix A" if r["witness"] else _cm_name(key, r))
    fields = {"title": _cm_name(key, r),
              "desc": f"Cypro-Minoan text {number}, {what}{place}.",
              "tags": ["aegean", "cypro-minoan"], "kind": "cypro_minoan_text", "id": key,
              "site_code": r["site_code"], "type_code": r["type_code"]}
    return _page(_cm_path(key, r), fields, body)


def _cm_index(path: str, title: str, desc: str, head: list[str], groups: dict, cells) -> tuple[str, str]:
    rows = [[*cells(code, texts), str(len(texts)),
             ", ".join(link(_cm_path(k, r), esc(_cm_name(k, r))) for k, r in sorted(texts, key=lambda kr: natural(kr[0])))]
            for code, texts in sorted(groups.items(), key=lambda g: (g[0] is None, g[0] or ""))]
    fields = {"title": title, "desc": desc, "tags": ["aegean", "cypro-minoan"], "kind": "cypro_minoan_index"}
    return _page(path, fields, table([*head, "Texts", "Sigla"], rows) + [""])


def cypro_minoan(folder: Path) -> dict[str, str]:
    catalogue = _cm_catalogue(folder)
    if not catalogue:
        return {}
    translations = _cm_translations(folder)
    out = [_cm_page(key, r, translations.get(key)) for key, r in catalogue.items()]
    sites, types = {}, {}
    for key, r in catalogue.items():
        sites.setdefault(r["site_code"], []).append((key, r))
        types.setdefault(r["type_code"], []).append((key, r))

    def site_cells(code, texts):
        return [code or "(none)", esc(next((r["site"] for _, r in texts if r["site"]), ""))]

    def type_cells(code, texts):
        t = next((r["hochymin_type"] for _, r in texts if r["hochymin_type"]), None) or {}
        return [code or "(none)", esc(t.get("gloss") or ""), esc(t.get("material") or "")]
    out.append(_cm_index(f"{CM}/by_site", "Cypro-Minoan texts by site",
                         "The Cypro-Minoan texts grouped by the site code of their siglum, with the site it decodes to.",
                         ["Code", "Site"], sites, site_cells))
    out.append(_cm_index(f"{CM}/by_type", "Cypro-Minoan texts by object type",
                         "The Cypro-Minoan texts grouped by the HoChyMin type code of their siglum, with its object "
                         "and material.", ["Code", "Object", "Material"], types, type_cells))
    if translations:
        rows = [[link(_cm_path(k, catalogue[k]), esc(_cm_name(k, catalogue[k]))), esc(rec["confidence"]),
                 esc(rec["status"] or "complete"), str(len(rec["words"])), esc(rec["translation"])]
                for k, rec in sorted(translations.items(), key=lambda kr: natural(kr[0])) if k in catalogue]
        out.append(_page(f"{CM}/translated", {
            "title": "Cypro-Minoan texts translated",
            "desc": "The Cypro-Minoan texts with di Mino's reading, each with its tier, state, words and translation.",
            "tags": ["aegean", "cypro-minoan"], "kind": "cypro_minoan_index"},
            table(["Text", "Tier", "State", "Words", "Translation"], rows) + [""]))
    grammar = _cm_file(folder, "grammar_hypotheses.json")
    if grammar:
        out.append(_cm_grammar_page(grammar, catalogue))
    lexicon = _cm_file(folder, "lexicon.json")
    if lexicon:
        out.append(_cm_lexicon_page(lexicon, catalogue))
    onomasticon = _cm_file(folder, "onomasticon.json")
    if onomasticon and lexicon:
        out.append(_cm_onomasticon_page(onomasticon, lexicon))
    grid = _cm_file(folder, "grid.json")
    if grid:
        out.append(_cm_grid_page(grid))
    return collect(out)


# ---------------------------------------------------------------- Cretan Hieroglyphic

CH = "wiki/aegean/cretan-hieroglyphic"
CH_SIGN_RE = re.compile(r"(?<![A-Za-z0-9])(\*\d{3}(?:bis)?|\d{3})(?![A-Za-z0-9])")
CH_BUCKETS = {
    "KN": ("Knossos", "Knossos"),
    "MA": ("Malia", "Malia (Palace, Quartier Mu, and environs)"),
    "CR": ("Crete (unprovenanced)", "Crete (unprovenanced or uncertain provenance)"),
    "PE": ("Petras", "Petras"),
    "PYR": ("Pyrgos", "Pyrgos"),
    "ZA": ("Zakros", "Zakros"),
    "PK": ("Palaikastro", "Palaikastro"),
    "ARKH": ("Archanes", "Archanes"),
    "CMS": ("CMS seals", "CMS seals without site-specific CHIC code"),
    "MIRABELO": ("Mirabello", "Mirabello region"),
    "SITIA": ("Siteia", "Siteia"),
    "SAM": ("Samothrace", "Samothrace"),
    "LASITHI": ("Lasithi", "Lasithi"),
}


def _ch_sign_key(sign_id: str) -> str:
    s = str(sign_id).strip().replace("*", "").replace(" ", "_").upper()
    if s.startswith("CH_"):
        num, _, rest = s[3:].partition("_")
        digits = len(num) - len(num.lstrip("0123456789"))
        return "CH_" + num[:digits].zfill(3) + num[digits:] + (f"_{rest}" if rest else "")
    return slug(s).upper()


def _ch_sign_path(sign_id: str) -> str:
    return f"{CH}/signs/{_ch_sign_key(sign_id)}"


def _ch_bucket(rec: dict) -> str:
    raw = (rec.get("site_code") or "").strip().upper()
    raw = re.sub(r"[<>]", "", raw)
    raw = re.sub(r"\s*\(\?\)", "", raw).strip()
    if raw.startswith("MA/") or raw == "MA":
        return "MA"
    if raw in CH_BUCKETS:
        return raw
    return "other"


def _ch_inscr_path(rec: dict) -> str:
    return f"{CH}/inscriptions/{_ch_bucket(rec)}/{slug(rec['id'])}"


def _ch_lex_slug(word: str) -> str:
    cleaned = word.replace("*", "")
    return re.sub(r"[^A-Za-z0-9]+", "_", cleaned).strip("_")


def _la_corpus_key(siglum: str, la_corpus_keys: set[str]) -> str | None:
    """The corpus key a Linear A siglum names, spaces dropped ('SY Za 2' -> 'SYZa2'), then a line number
    ('HT 62+73.3' -> 'HT62+73'); None when neither is a key."""
    key = siglum.strip().replace(" ", "")
    if key in la_corpus_keys:
        return key
    key = re.sub(r"\.\d+$", "", key)
    return key if key in la_corpus_keys else None


def _ch_la_ref_link(token: str, la_corpus_keys: set[str], la_lex_words: set[str]) -> str:
    """A siglum linked to its inscription page, a Linear A word to its word page, anything else as text."""
    key = _la_corpus_key(token, la_corpus_keys)
    if key:
        return link(doc_path(key), esc(token))
    return link(word_path(token), esc(token)) if token in la_lex_words else esc(token)


def _ch_la_parallel_link(raw: str, la_corpus_keys: set[str], la_lex_words: set[str]) -> str:
    """Link a Linear A parallel to its word and inscription pages in wiki/linear-a/.

    The head, a word or a corpus key, links to its page: "A-JA 'the Living One' (SY Za 2, PE Zc 4)" and
    "IOZa14 (SI-RU-TE minimal pair)". Inside a parenthesis each siglum links to its inscription, and a piece that
    opens with a Linear A word links that word."""
    text = raw.strip()
    head_match = re.match(r"[^\s,;(]+", text)
    head = head_match.group(0) if head_match else ""
    out = [_ch_la_ref_link(head, la_corpus_keys, la_lex_words)] if head else []
    for part in re.split(r"(\([^()]*\))", text[len(head):]):
        if not (part.startswith("(") and part.endswith(")")):
            out.append(esc(part))
            continue
        pieces = []
        for piece in re.split(r"([,;]\s*)", part[1:-1]):
            first, sep, rest = piece.partition(" ")
            if _la_corpus_key(piece, la_corpus_keys) or not (first in la_lex_words or first in la_corpus_keys):
                pieces.append(_ch_la_ref_link(piece, la_corpus_keys, la_lex_words))
            else:
                pieces.append(_ch_la_ref_link(first, la_corpus_keys, la_lex_words) + sep + esc(rest))
        out.append("(" + "".join(pieces) + ")")
    return "".join(out)


def _ch_cms_lookup(folder: Path) -> dict[str, dict]:
    path = Path(folder).parent / "ane" / "cms-chic-seals" / "cms_chic_seals.jsonl"
    if not path.exists():
        return {}
    by_cms: dict[str, dict] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        title = row.get("title") or ""
        m = re.search(r"CMS\s+([A-Za-z0-9,.\s/-]+)$", title)
        if m:
            norm = re.sub(r"\s+", " ", m.group(1)).strip().casefold()
            by_cms.setdefault(norm, row)
    return by_cms


def _extract_ch_nums(rec: dict, known_nums: set[str]) -> list[str]:
    found: list[str] = []
    seen: set[str] = set()
    for seq in rec.get("sign_sequences") or []:
        text = seq.get("sequence") if isinstance(seq, dict) else str(seq)
        for m in CH_SIGN_RE.finditer(text or ""):
            num = m.group(1)
            if num in known_nums and num not in seen:
                seen.add(num)
                found.append(num)
    return found


def cretan_hieroglyphic(folder: Path) -> dict[str, str]:
    ch_dir = Path(folder) / "cretan-hieroglyphic"
    signs_doc = _read(ch_dir, "cretan_hieroglyphic_signs.json")
    if not signs_doc:
        return {}
    signs = signs_doc.get("records") or []
    if not signs:
        return {}

    inscr_doc = _read(ch_dir, "cretan_hieroglyphic_inscriptions.json") or {}
    inscriptions = inscr_doc.get("records") or []
    values_map = (_read(ch_dir, "cretan_hieroglyphic_sign_values.json") or {}).get("signs") or {}
    lex_doc = _read(ch_dir, "cretan_hieroglyphic_lexicon.json") or {}
    lex_entries = lex_doc.get("entries") or []
    tr_doc = _read(ch_dir, "cretan_hieroglyphic_translations.json") or {}
    tr_map = tr_doc.get("translations") or {}
    models_doc = _read(ch_dir, "inscribe_3d_models.json") or {}

    # Optional Linear A keys & words for verified cross-script wikilinks (never guesses broken targets)
    la_corpus_raw = _read(folder, "corpus.json") or {}
    la_corpus_keys = set(la_corpus_raw.keys()) if isinstance(la_corpus_raw, dict) else set()
    la_lex_raw = _read(folder, "lexicon.json") or {}
    la_lex_words = {e["word"] for e in (la_lex_raw.get("entries") or []) if isinstance(e, dict) and e.get("word")}
    models_by_chic: dict[str, list[dict]] = {}
    for mod in models_doc.get("models") or []:
        for cid in mod.get("chic_record_matches") or []:
            models_by_chic.setdefault(cid, []).append(mod)
    cms_by_ref = _ch_cms_lookup(folder)
    ah_signary = _read(Path(folder).parent / "ane" / "anatolian-hieroglyphs", "signary.json") or {}
    ah_path_by_id = {
        s["id"]: f"wiki/anatolian/hieroglyphs/{slug(s.get('category_code') or 'other').upper()}/{slug(s['id'])}"
        for s in (ah_signary.get("signs") or [])
        if isinstance(s, dict) and s.get("id")
    }

    disc = _read(folder, "phaistos_disc.json")
    pd_sign_names: dict[int, str] = {}
    if disc:
        pd_sign_names = {
            s["number"]: sign_name(k, s)
            for k, s in (disc.get("signs") or {}).items()
            if isinstance(s.get("number"), int)
        }

    sign_by_num: dict[str, dict] = {}
    for s in signs:
        num = str(s.get("ch_number") or "").strip()
        if num:
            sign_by_num[num.zfill(3) if num.isdigit() else num] = s
    known_nums = set(sign_by_num)

    # Pre-index sign -> attesting inscriptions & lexicon entries
    inscr_by_id: dict[str, dict] = {rec["id"]: rec for rec in inscriptions}
    inscr_by_sign: dict[str, list[dict]] = {}
    inscr_signs: dict[str, list[str]] = {}
    for rec in inscriptions:
        nums = _extract_ch_nums(rec, known_nums)
        inscr_signs[rec["id"]] = nums
        for n in nums:
            inscr_by_sign.setdefault(n, []).append(rec)

    lex_by_sign: dict[str, list[dict]] = {}
    lex_by_inscr: dict[str, list[dict]] = {}
    for entry in lex_entries:
        seq = str(entry.get("ch_sequence") or "")
        seen_s: set[str] = set()
        for m in CH_SIGN_RE.finditer(seq):
            n = m.group(1)
            if n in known_nums and n not in seen_s:
                seen_s.add(n)
                lex_by_sign.setdefault(n, []).append(entry)
        for att_id in entry.get("attestations") or []:
            lex_by_inscr.setdefault(att_id, []).append(entry)

    lex_slug_counts = Counter(_ch_lex_slug(e["word"]).casefold() for e in lex_entries)

    def lex_path(entry: dict) -> str:
        word_slug = _ch_lex_slug(entry["word"])
        if lex_slug_counts[word_slug.casefold()] > 1:
            seq_slug = re.sub(r"[^A-Za-z0-9]+", "_", str(entry.get("ch_sequence") or "")).strip("_")
            if seq_slug:
                return f"{CH}/lexicon/{word_slug}_{seq_slug}"
        return f"{CH}/lexicon/{word_slug}"

    out: list[tuple[str, str]] = []

    # 1. Individual Cretan Hieroglyphic sign pages (129 signs)
    for s in sorted(signs, key=lambda r: natural(_ch_sign_key(r["id"]))):
        key = _ch_sign_key(s["id"])
        num = str(s.get("ch_number") or "").strip()
        num3 = num.zfill(3) if num.isdigit() else num
        label = (s.get("label") or "").strip()
        val_rec = values_map.get(num3) or values_map.get(num) or {}
        cs = s.get("corpus_stats") or {}

        val_str = _ch_value_label(val_rec)
        fields = {
            "title": f"{key}: {label}" if label else key,
            "desc": (
                f"Cretan Hieroglyphic sign {key} ({label or 'unlabelled'}), "
                f"CHIC G-series PUA {s.get('douros_pua') or 'unmapped'}; "
                f"{cs.get('total_occurrences', 0)} corpus occurrences."
            ),
            "tags": ["aegean", "cretan-hieroglyphic", "sign"],
            "kind": "cretan_hieroglyphic_sign",
            "id": key,
            "sign": key,
            "value": val_rec.get("value"),
            "status": val_rec.get("tier"),
        }

        variants = s.get("douros_g_series_variants") or []
        if isinstance(variants, list):
            var_text = "; ".join(
                f"{v.get('glyph_name', '?')} ({v.get('pua_codepoint', '?')}, {v.get('variant_medium', '?')})"
                for v in variants
                if isinstance(v, dict)
            )
        elif isinstance(variants, dict):
            var_text = "; ".join(f"{k}: {v}" for k, v in variants.items())
        else:
            var_text = str(variants)

        fmv = s.get("fmv_2021_status")
        if isinstance(fmv, dict):
            parts = [str(fmv.get("status") or "")]
            if fmv.get("merged_from"):
                parts.append(f"merged from {', '.join(str(x) for x in fmv['merged_from'])}")
            if fmv.get("merged_into"):
                parts.append(f"merged into {fmv['merged_into']}")
            if fmv.get("source"):
                parts.append(str(fmv["source"]))
            fmv_text = "; ".join(p for p in parts if p)
        else:
            fmv_text = str(fmv or "")

        ik2 = s.get("functional_role_ik2") or {}
        ik2_role = ik2.get("predicted_role")
        ik2_str = (
            f"{ik2_role} (P_logo={ik2['p_logogram_lb_calibrated']:.3f}, {ik2.get('confidence', '')})"
            if ik2_role and ik2.get("p_logogram_lb_calibrated") is not None
            else (str(ik2_role) if ik2_role else "")
        )

        rec_rows = [
            [name, esc(val)]
            for name, val in (
                ("CHIC sign", key),
                ("CHIC number", num3),
                ("Visual label (CHIC p. 17)", label),
                ("Pictographic description", s.get("pictographic_description")),
                ("CHIC G-series PUA", s.get("douros_pua")),
                ("Seal / clay glyph variants", var_text),
                ("CHIC reference", s.get("chic_reference")),
                ("FMV 2021 status", fmv_text),
                ("Ferrara 2024 status", s.get("ferrara_2024_status")),
                ("Functional role (CH-IK2)", ik2_str),
                ("Proposed value (tiered)", val_str),
            )
            if val
        ]
        body = ["## Sign", ""] + table(["Field", "Value"], rec_rows) + [""]

        if cs:
            stat_rows = [
                ["Total occurrences", str(cs.get("total_occurrences", 0))],
                ["Seal / clay / other", f"{cs.get('seal_occurrences', 0)} / {cs.get('clay_occurrences', 0)} / {cs.get('other_occurrences', 0)}"],
                ["Initial / medial / final / sole", f"{cs.get('initial', 0)} / {cs.get('medial', 0)} / {cs.get('final', 0)} / {cs.get('sole', 0)}"],
                ["Positional rates (init / med / fin / sole)", f"{cs.get('p_init', 0):.2f} / {cs.get('p_med', 0):.2f} / {cs.get('p_fin', 0):.2f} / {cs.get('p_sole', 0):.2f}"],
            ]
            top_l = cs.get("top_left") or []
            top_r = cs.get("top_right") or []
            if top_l:
                stat_rows.append([
                    "Top left neighbours",
                    ", ".join(
                        (link(_ch_sign_path(f"CH_{x['ch_number']}"), esc(f"CH_{x['ch_number']}"))
                         if x.get("ch_number") in known_nums else esc(str(x.get("ch_number"))))
                        + f" ({x.get('count', 0)})"
                        for x in top_l[:6]
                    ),
                ])
            if top_r:
                stat_rows.append([
                    "Top right neighbours",
                    ", ".join(
                        (link(_ch_sign_path(f"CH_{x['ch_number']}"), esc(f"CH_{x['ch_number']}"))
                         if x.get("ch_number") in known_nums else esc(str(x.get("ch_number"))))
                        + f" ({x.get('count', 0)})"
                        for x in top_r[:6]
                    ),
                ])
            body += ["## Corpus distribution", ""] + table(["Metric", "Value"], stat_rows) + [""]

        if val_rec:
            val_rows = [
                [name, esc(val)]
                for name, val in (
                    ("Proposed value", val_rec.get("value")),
                    ("Tier", val_rec.get("tier")),
                    ("Pictograph note", val_rec.get("pictograph")),
                    ("Evidence", val_rec.get("evidence")),
                    ("Sources", _value(val_rec.get("sources")) if val_rec.get("sources") else ""),
                )
                if val
            ]
            body += ["## Proposed phonetic / logographic value", ""] + table(["Field", "Value"], val_rows) + [""]
            for heading, field in (("Alternate values", "alternates"), ("Rejected values", "rejected")):
                rows = _ch_value_rows(val_rec.get(field))
                if rows:
                    body += [f"### {heading}", ""] + table(["Value", "Evidence"], rows) + [""]

        la_corr = s.get("linear_a_correspondences") or []
        if la_corr:
            body += ["## Linear A correspondences", ""] + table(
                ["Linear A sign", "Confidence", "Basis", "Notes"],
                [
                    [
                        esc(c.get("linear_a_sign") or ""),
                        esc(c.get("confidence") or ""),
                        esc(c.get("basis") or ""),
                        esc(c.get("notes") or ""),
                    ]
                    for c in la_corr
                ],
            ) + [""]

        pd_corr = s.get("phaistos_disc_correspondences") or []
        if pd_corr:
            pd_rows = []
            for c in pd_corr:
                raw_pd = str(c.get("pd_sign") or "")
                m = re.search(r"(\d+)", raw_pd)
                pd_num = int(m.group(1)) if m else None
                pd_cell = (
                    link(f"wiki/aegean/phaistos_disc/signs/{pd_sign_names[pd_num]}", esc(raw_pd))
                    if pd_num in pd_sign_names
                    else esc(raw_pd)
                )
                pd_rows.append([
                    pd_cell,
                    esc(c.get("pd_name") or ""),
                    esc(c.get("confidence") or ""),
                    esc(c.get("source") or ""),
                    esc(c.get("basis") or ""),
                ])
            body += ["## Phaistos Disc comparanda", ""] + table(
                ["PD sign", "Name", "Confidence", "Source", "Basis"], pd_rows
            ) + [""]

        ah_overlaps = s.get("anatolian_hieroglyphic_overlaps") or []
        if ah_overlaps:
            ah_rows = []
            for ov in ah_overlaps:
                tid = str(ov.get("target_sign") or "")
                ah_link = (link(ah_path_by_id[tid], esc(tid)) if tid in ah_path_by_id else esc(tid)) if tid else ""
                vals = ", ".join((ov.get("target_logograms") or []) + (ov.get("target_syllabic_values") or []))
                vm = ov.get("visual_metrics") or {}
                sa = ov.get("structural_audit") or {}
                rc = ov.get("rivals_and_controls") or {}
                vlm_s = (
                    f"Rank {vm['blinded_vlm_rank']} ({vm.get('blinded_vlm_verdict', '')})"
                    if vm.get("blinded_vlm_rank")
                    else str(vm.get("blinded_vlm_verdict") or "")
                )
                ah_rows.append([
                    ah_link,
                    esc(vals or tid),
                    esc(ov.get("epistemic_tier") or ""),
                    esc(", ".join(ov.get("overlap_axes") or [])),
                    esc(vlm_s),
                    str(sa.get("bonus_scriba_seal_hits", 0)),
                    esc(rc.get("adjudication_rationale") or ""),
                ])
            body += ["## Anatolian Hieroglyphic comparanda & overlaps", ""] + table(
                ["AH sign", "Values", "Tier", "Axes", "Blinded VLM", "Seal hits", "Adjudication & controls"], ah_rows
            ) + [""]

        ah_sch = s.get("scholarly_anatolian_hieroglyphic_comparanda") or []
        if ah_sch:
            sch_rows = []
            for sc_row in ah_sch:
                tid = str(sc_row.get("target_sign") or "")
                ah_link = (link(ah_path_by_id[tid], esc(tid)) if tid in ah_path_by_id else esc(tid)) if tid else ""
                sch_rows.append([
                    ah_link,
                    esc(sc_row.get("relationship_type") or ""),
                    esc(sc_row.get("scholarly_standing") or ""),
                    esc(sc_row.get("source_label") or ""),
                    esc(sc_row.get("notes") or ""),
                ])
            body += ["## Scholarly Anatolian Hieroglyphic citations", ""] + table(
                ["AH sign", "Relationship", "Standing", "Source", "Notes"], sch_rows
            ) + [""]

        sign_lex = lex_by_sign.get(num3, [])
        if sign_lex:
            lex_rows = [
                [
                    link(lex_path(e), esc(e["word"])),
                    f"`{esc(e.get('ch_sequence') or '')}`",
                    f"Tier {e.get('tier', 0)} ({esc(e.get('confidence') or '')})",
                    esc(e.get("meaning") or ""),
                ]
                for e in sign_lex
            ]
            body += ["## Lexicon entries using this sign", ""] + table(
                ["Word", "Sequence", "Tier", "Meaning"], lex_rows
            ) + [""]

        attested = sorted(inscr_by_sign.get(num3, []), key=lambda r: natural(r["id"]))
        if attested:
            links = ", ".join(link(_ch_inscr_path(r), esc(r["id"])) for r in attested)
            body += ["## Inscriptions attesting this sign", "", f"Attested in {len(attested)} inscription(s): {links}.", ""]

        if s.get("notes"):
            body += ["## Notes", "", esc(s["notes"]), ""]

        out.append(_page(_ch_sign_path(key), fields, body))

    # 2. Individual Cretan Hieroglyphic inscription pages (387 inscriptions)
    by_bucket: dict[str, list[dict]] = {}
    by_category: dict[str, list[dict]] = {}
    for rec in sorted(inscriptions, key=lambda r: natural(r["id"])):
        bucket = _ch_bucket(rec)
        by_bucket.setdefault(bucket, []).append(rec)
        cat = (rec.get("category") or rec.get("corpus_layer") or "other").strip()
        by_category.setdefault(cat, []).append(rec)

        title = re.sub(r"\s+", " ", str(rec.get("common_name") or rec["id"])).strip()
        site_str = re.sub(r"\s+", " ", str(rec.get("site") or CH_BUCKETS.get(bucket, (bucket, bucket))[0])).strip()
        obj_str = re.sub(r"\s+", " ", str(rec.get("object_type") or "inscription")).strip()
        if len(obj_str) > 120:
            obj_str = obj_str[:117].rstrip() + "…"
        date_str = re.sub(r"\s+", " ", str(rec.get("date") or "date unspecified")).strip()
        fields = {
            "title": f"{rec['id']}—{title}" if title != rec["id"] else rec["id"],
            "desc": f"Cretan Hieroglyphic inscription {rec['id']} ({obj_str}), {site_str}, {date_str}.",
            "tags": ["aegean", "cretan-hieroglyphic", "inscription", bucket.lower()],
            "kind": "cretan_hieroglyphic_inscription",
            "id": rec["id"],
            "site": site_str,
            "period": rec.get("date"),
            "status": rec.get("review_status") or rec.get("transcription_confidence"),
        }

        rec_rows = [
            [name, esc(val)]
            for name, val in (
                ("ID", rec["id"]),
                ("CHIC number(s)", _value(rec.get("chic_numbers")) if rec.get("chic_numbers") else ""),
                ("Common name", rec.get("common_name")),
                ("Object type", rec.get("object_type")),
                ("Category / layer", cat),
                ("Material", rec.get("material")),
                ("Site", rec.get("site")),
                ("Site code", rec.get("site_code")),
                ("Date", rec.get("date")),
                ("Museum", rec.get("museum")),
                ("CMS reference", rec.get("cms_ref")),
                ("Edition / page ref", rec.get("edition_ref") or rec.get("page_ref")),
                ("Transcription confidence", rec.get("transcription_confidence")),
                ("Review status", rec.get("review_status")),
            )
            if val
        ]
        body = ["## Record", ""] + table(["Field", "Value"], rec_rows) + [""]

        seqs = rec.get("sign_sequences") or []
        if seqs:
            seq_rows = []
            for seq in seqs:
                if isinstance(seq, dict):
                    seq_rows.append([
                        esc(seq.get("face") or ""),
                        f"`{esc(seq.get('sequence') or '')}`" if seq.get("sequence") else "",
                        esc(seq.get("direction") or ""),
                        esc(seq.get("state") or ""),
                        esc(seq.get("reading") or seq.get("notes") or ""),
                    ])
                else:
                    seq_rows.append(["", f"`{esc(str(seq))}`", "", "", ""])
            body += ["## Sign sequences", ""] + table(["Face", "Sequence", "Direction", "State", "Notes / reading"], seq_rows) + [""]

        nums = inscr_signs.get(rec["id"], [])
        if nums:
            sign_links = ", ".join(
                link(_ch_sign_path(f"CH_{n}"), esc(f"CH_{n}"))
                + (f" ({esc(sign_by_num[n].get('label') or '')})" if sign_by_num[n].get("label") else "")
                for n in nums
            )
            body += ["## Signs attested", "", sign_links + ".", ""]

        tr_rec = tr_map.get(rec["id"])
        if tr_rec:
            tr_rows = [
                [name, esc(val)]
                for name, val in (
                    ("Tier", f"Tier {tr_rec.get('tier')} ({tr_rec.get('confidence') or ''})"),
                    ("Focus sequence", tr_rec.get("focus_sequence")),
                    ("Words", ", ".join(tr_rec.get("words") or [])),
                    ("Gloss", tr_rec.get("translation") or tr_rec.get("translation_gloss") or tr_rec.get("gloss")),
                    ("Notes", tr_rec.get("notes")),
                )
                if val
            ]
            if tr_rows:
                body += ["## Tiered reading / translation", ""] + table(["Field", "Value"], tr_rows) + [""]

        inscr_lex = lex_by_inscr.get(rec["id"], [])
        if inscr_lex:
            il_rows = [
                [
                    link(lex_path(e), esc(e["word"])),
                    f"`{esc(e.get('ch_sequence') or '')}`",
                    f"Tier {e.get('tier', 0)} ({esc(e.get('confidence') or '')})",
                    esc(e.get("meaning") or ""),
                ]
                for e in inscr_lex
            ]
            body += ["## Lexicon entries attested", ""] + table(
                ["Word", "Sequence", "Tier", "Meaning"], il_rows
            ) + [""]

        # External pointers: ERC INSCRIBE 3D models & CMS Arachne seals
        ext_rows = []
        for mod in models_by_chic.get(rec["id"], []):
            ext_rows.append(["ERC INSCRIBE 3D viewer", esc(mod.get("identification") or rec["id"]), esc(mod.get("inscribe_page") or "")])
        cms_raw = (rec.get("cms_ref") or "").strip()
        if cms_raw:
            cms_key = re.sub(r"^CMS\s+", "", cms_raw, flags=re.IGNORECASE)
            cms_key = re.sub(r"\s+", " ", cms_key).strip().casefold()
            cms_hit = cms_by_ref.get(cms_key)
            if cms_hit:
                ext_rows.append(["DAI / CMS Arachne", esc(cms_hit.get("title") or cms_raw), esc(cms_hit.get("arachne_url") or "")])
        if ext_rows:
            body += ["## External viewers and seal records", ""] + table(["Resource", "Label", "URL"], ext_rows) + [""]

        for heading, field_key in (
            ("Significance", "significance"),
            ("Scholarly debate", "scholarly_debate"),
            ("Apparatus", "apparatus"),
            ("Notes", "transcription_note"),
        ):
            val = rec.get(field_key)
            if val:
                body += [f"## {heading}", "", _value(val), ""]

        if rec.get("source"):
            body += ["## Source", "", _value(rec["source"]), ""]

        out.append(_page(_ch_inscr_path(rec), fields, body))

    # 2b. Individual Cretan Hieroglyphic lexicon pages (wiki/aegean/cretan-hieroglyphic/lexicon/<word>.md)
    for entry in lex_entries:
        word = entry["word"]
        seq = str(entry.get("ch_sequence") or "")
        tier = entry.get("tier", 0)
        conf = str(entry.get("confidence") or "")
        meaning = str(entry.get("meaning") or "")
        short_meaning = meaning if len(meaning) <= 130 else meaning[:127].rstrip() + "…"
        atts = entry.get("attestations") or []
        desc_meaning = short_meaning.rstrip(".")
        fields = {
            "title": f"{word} ({seq})",
            "desc": f"Cretan Hieroglyphic word {word} [{seq}], Tier {tier} {conf}: {desc_meaning}.",
            "tags": ["aegean", "cretan-hieroglyphic", "lexicon", conf.lower()] if conf else ["aegean", "cretan-hieroglyphic", "lexicon"],
            "kind": "cretan_hieroglyphic_word",
            "form": word,
            "tier": tier,
            "confidence": conf,
            "confidence_score": entry.get("confidence_score"),
            "reading": entry.get("reading"),
            "attestations": entry.get("attestation_count", len(atts)),
            "status": conf,
        }
        seq_parts = []
        for tok in seq.split("-"):
            if tok in known_nums:
                seq_parts.append(link(_ch_sign_path(f"CH_{tok}"), esc(f"CH_{tok}")))
            elif tok:
                seq_parts.append(esc(tok))
        seq_linked = " - ".join(seq_parts) if seq_parts else f"`{esc(seq)}`"
        ps = entry.get("proto_semitic")
        ps_str = f"{ps.get('form', '')} (ID {ps.get('id', '')})" if isinstance(ps, dict) else (str(ps) if ps else "")
        entry_rows = [
            [label, val]
            for label, val in (
                ("Headword", esc(word)),
                ("CH sequence", f"`{esc(seq)}` ({seq_linked})"),
                ("Sign-value basis", esc(entry.get("sign_value_basis") or "")),
                ("Proposed reading", esc(entry.get("reading") or "")),
                ("Meaning", esc(meaning)),
                ("Root", esc(entry.get("root") or "")),
                ("Proto-Semitic", esc(ps_str)),
                ("Tier / Confidence", f"Tier {tier} ({esc(conf)}, score {entry.get('confidence_score')})"),
                ("Semantic field", esc(entry.get("semantic_field") or "")),
                ("Language layer / family", esc(" / ".join(x for x in (entry.get("language_layer"), entry.get("language_family")) if x))),
            )
            if val
        ]
        body = ["## Entry", ""] + table(["Field", "Value"], entry_rows) + [""]

        cognates = entry.get("cognates") or {}
        if cognates:
            body += ["## Cognates & primary sources", ""] + table(
                ["Language", "Citation"], [[esc(lang), esc(cit)] for lang, cit in cognates.items()]
            ) + [""]

        rivals = entry.get("symmetric_rivals") or {}
        if rivals:
            body += ["## Symmetric multi-family rivals", ""] + table(
                ["Family", "Assessment"], [[esc(fam), esc(note)] for fam, note in rivals.items()]
            ) + [""]

        la_pars = entry.get("linear_a_parallels") or []
        if la_pars:
            la_links = ", ".join(_ch_la_parallel_link(p, la_corpus_keys, la_lex_words) for p in la_pars)
            body += ["## Linear A parallels", "", la_links + ".", ""]

        dets = entry.get("attestation_details") or []
        if dets:
            att_rows = [
                [
                    link(_ch_inscr_path(inscr_by_id[d["id"]]), esc(d["id"])) if d.get("id") in inscr_by_id else esc(d.get("id") or ""),
                    esc(d.get("site") or ""),
                    esc(d.get("object_type") or ""),
                    esc(d.get("material") or ""),
                    esc(d.get("face") or ""),
                    f"`{esc(d.get('raw_sequence') or '')}`" if d.get("raw_sequence") else "",
                ]
                for d in dets
            ]
            body += ["## Attestations", ""] + table(
                ["Inscription", "Site", "Object", "Material", "Face", "Sequence"], att_rows
            ) + [""]
        elif atts:
            att_links = ", ".join(
                link(_ch_inscr_path(inscr_by_id[aid]), esc(aid)) if aid in inscr_by_id else esc(aid)
                for aid in atts
            )
            body += ["## Attestations", "", att_links + ".", ""]

        if entry.get("note"):
            body += ["## Notes", "", esc(entry["note"]), ""]

        out.append(_page(lex_path(entry), fields, body))

    # 3. Indexes
    sign_idx_rows = []
    for s in sorted(signs, key=lambda r: natural(_ch_sign_key(r["id"]))):
        key = _ch_sign_key(s["id"])
        num = str(s.get("ch_number") or "").strip()
        num3 = num.zfill(3) if num.isdigit() else num
        val_rec = values_map.get(num3) or values_map.get(num) or {}
        val_str = _ch_value_label(val_rec)
        la_str = ", ".join(c.get("linear_a_sign") or "" for c in (s.get("linear_a_correspondences") or []) if c.get("linear_a_sign"))
        sign_idx_rows.append([
            link(_ch_sign_path(key), esc(key)),
            esc(s.get("label") or ""),
            esc(s.get("douros_pua") or ""),
            str((s.get("corpus_stats") or {}).get("total_occurrences", 0)),
            esc(val_str),
            esc(la_str),
        ])
    out.append(
        _page(
            f"{CH}/sign_index",
            {
                "title": "Cretan Hieroglyphic signary index",
                "desc": f"All {len(signs)} Cretan Hieroglyphic signs with CHIC p. 17 labels, exact G-series PUA codepoints, corpus frequencies, and Linear A correspondences.",
                "tags": ["aegean", "cretan-hieroglyphic", "index"],
                "kind": "cretan_hieroglyphic_index",
            },
            table(["Sign", "Label (CHIC p. 17)", "G-series PUA", "Occurrences", "Proposed value", "Linear A"], sign_idx_rows) + [""],
        )
    )

    site_rows = [
        [
            esc(bucket),
            esc(CH_BUCKETS.get(bucket, ("Other sites", "Other sites"))[0]),
            str(len(items)),
            ", ".join(link(_ch_inscr_path(r), esc(r["id"])) for r in items),
        ]
        for bucket, items in sorted(by_bucket.items())
    ]
    out.append(
        _page(
            f"{CH}/by_site",
            {
                "title": "Cretan Hieroglyphic inscriptions by site",
                "desc": f"All {len(inscriptions)} Cretan Hieroglyphic inscriptions grouped by site code.",
                "tags": ["aegean", "cretan-hieroglyphic", "index"],
                "kind": "cretan_hieroglyphic_index",
            },
            table(["Code", "Site", "Inscriptions", "Records"], site_rows) + [""],
        )
    )

    cat_rows = [
        [
            esc(cat),
            str(len(items)),
            ", ".join(link(_ch_inscr_path(r), esc(r["id"])) for r in items),
        ]
        for cat, items in sorted(by_category.items())
    ]
    out.append(
        _page(
            f"{CH}/by_category",
            {
                "title": "Cretan Hieroglyphic inscriptions by category",
                "desc": f"All {len(inscriptions)} Cretan Hieroglyphic inscriptions grouped by CHIC support category and corpus layer.",
                "tags": ["aegean", "cretan-hieroglyphic", "index"],
                "kind": "cretan_hieroglyphic_index",
            },
            table(["Category", "Inscriptions", "Records"], cat_rows) + [""],
        )
    )

    if lex_entries:
        lex_idx_rows = [
            [
                link(lex_path(e), esc(e["word"])),
                f"`{esc(e.get('ch_sequence') or '')}`",
                f"T{e.get('tier', 0)} {esc(e.get('confidence') or '')}",
                esc(e.get("reading") or "—"),
                esc(e.get("meaning") or ""),
                ", ".join(
                    link(_ch_inscr_path(inscr_by_id[aid]), esc(aid)) if aid in inscr_by_id else esc(aid)
                    for aid in (e.get("attestations") or [])[:4]
                ),
            ]
            for e in lex_entries
        ]
        out.append(
            _page(
                f"{CH}/lexicon_index",
                {
                    "title": "Cretan Hieroglyphic lexicon index",
                    "desc": f"All {len(lex_entries)} tiered Cretan Hieroglyphic word-level lexicon entries (Tier 3 PROBABLE to Tier 0 UNASSIGNED controls), linked to sign, inscription, and Linear A pages.",
                    "tags": ["aegean", "cretan-hieroglyphic", "lexicon", "index"],
                    "kind": "cretan_hieroglyphic_index",
                },
                [
                    "Strictly isolated from Linear A (`merge_into_linear_a: false`, `promotion_allowed: false`); ascending tier scale (`0 UNASSIGNED` → `4 CONFIRMED`).",
                    "",
                    *table(["Word", "Sequence", "Tier", "Reading", "Meaning", "Attestations"], lex_idx_rows),
                    "",
                ],
            )
        )

    if tr_map:
        tr_sorted = sorted(tr_map.items(), key=lambda kv: (-int(kv[1].get("tier") or 0), natural(kv[0])))
        tr_rows = [
            [
                link(_ch_inscr_path(inscr_by_id[rid]), esc(rid)) if rid in inscr_by_id else esc(rid),
                f"T{rec.get('tier', 0)} {esc(rec.get('confidence') or '')}",
                f"`{esc(rec.get('focus_sequence') or '')}`" if rec.get("focus_sequence") else "",
                esc(", ".join(rec.get("words") or [])),
                esc(rec.get("translation") or rec.get("translation_gloss") or rec.get("gloss") or ""),
            ]
            for rid, rec in tr_sorted
        ]
        out.append(
            _page(
                f"{CH}/translations",
                {
                    "title": "Cretan Hieroglyphic tiered translations",
                    "desc": f"All {len(tr_map)} tiered Cretan Hieroglyphic inscription readings and exploratory parses (Tier 3 PROBABLE to Tier 0 UNASSIGNED).",
                    "tags": ["aegean", "cretan-hieroglyphic", "translations", "index"],
                    "kind": "cretan_hieroglyphic_index",
                },
                [
                    "Ascending tier scale matching Linear A (`tier 0 UNASSIGNED` → `tier 4 CONFIRMED`); no CH reading mutates Linear A.",
                    "",
                    *table(["Inscription", "Tier", "Focus sequence", "Words", "Gloss"], tr_rows),
                    "",
                ],
            )
        )

    return collect(out)


def descs(folder: Path) -> dict[str, str]:
    """Folder -> the desc its `_index.md` takes when the build makes it."""
    out: dict[str, str] = {}
    if _read(folder, "phaistos_disc.json"):
        out["wiki/aegean/phaistos_disc"] = (
            "The Phaistos Disc transcription (61 sign groups, 45 distinct signs) and exploratory sign bridge to Linear A."
        )
        out["wiki/aegean/phaistos_disc/signs"] = (
            "One generated page for each of the 45 Phaistos Disc signs (PD01–PD45) plus the combining oblique stroke."
        )

    ch_dir = Path(folder) / "cretan-hieroglyphic"
    ch_signs = (_read(ch_dir, "cretan_hieroglyphic_signs.json") or {}).get("records") or []
    ch_inscr = (_read(ch_dir, "cretan_hieroglyphic_inscriptions.json") or {}).get("records") or []
    ch_lex = (_read(ch_dir, "cretan_hieroglyphic_lexicon.json") or {}).get("entries") or []
    ch_tr = (_read(ch_dir, "cretan_hieroglyphic_translations.json") or {}).get("translations") or {}
    if ch_signs:
        out[CH] = (
            f"The Cretan Hieroglyphic reference layer: {len(ch_signs)} sign pages with CHIC p. 17 labels and exact "
            f"G-series PUA mappings, {len(ch_inscr)} CHIC and post-CHIC inscriptions, {len(ch_lex)} lexicon entries, "
            f"{len(ch_tr)} tiered translations, and cross-linked indexes."
        )
        out[f"{CH}/signs"] = (
            f"All {len(ch_signs)} Cretan Hieroglyphic signs (CH_001–CH_309) with CHIC p. 17 visual labels, "
            "G-series PUA codepoints, corpus distributions, and attesting inscriptions."
        )
    if ch_lex:
        out[f"{CH}/lexicon"] = (
            f"All {len(ch_lex)} tiered Cretan Hieroglyphic lexicon entries (Tier 3 PROBABLE to Tier 0 UNASSIGNED controls), "
            "each cross-linked to component CH sign pages, CHIC/post-CHIC inscriptions, primary ANE sources, symmetric rivals, "
            "and verified Linear A parallels."
        )
    if ch_inscr:
        out[f"{CH}/inscriptions"] = (
            f"All {len(ch_inscr)} Cretan Hieroglyphic inscriptions (CHIC and post-CHIC finds), filed by site code "
            "with sign sequences linked back to every sign page."
        )
        for bucket in sorted({_ch_bucket(r) for r in ch_inscr}):
            label = CH_BUCKETS.get(bucket, ("other Cretan sites", "other Cretan and Aegean sites"))[1]
            out[f"{CH}/inscriptions/{bucket}"] = f"Cretan Hieroglyphic inscriptions from {label}."

    catalogue = _cm_catalogue(folder)
    if catalogue:
        out[CM] = ("The Cypro-Minoan texts, one catalogue page per text with its site, object type, edition of record "
                   "and the statements of held works with their pages, translated readings word by word, and indexes by "
                   "site, object type, grammar hypotheses, lexicon, onomasticon, and 72-sign grid.")
        for r in catalogue.values():
            code = r["site_code"]
            if code:
                place = next((x["site"] for x in catalogue.values() if x["site_code"] == code and x["site"]), None)
                out[f"{CM}/{code}"] = f"The Cypro-Minoan texts of {place}, site code {code}." if place else \
                    f"The Cypro-Minoan texts under the site code {code}."
            else:
                out[f"{CM}/{CM_OTHER}"] = ("The Cypro-Minoan texts with no site code, keyed by find name or by another "
                                           "script's siglum.")
    return out


def pages(folder: Path) -> dict[str, str]:
    """Path -> text for every Aegean page the folder's files support."""
    return collect([*eteocretan(Path(folder)).items(), *phaistos(Path(folder)).items(),
                    *cretan_hieroglyphic(Path(folder)).items(), *cypro_minoan(Path(folder)).items()])
