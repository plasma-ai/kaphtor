#!/usr/bin/env python3
"""Query Palace of Nestor IV (Bennett et al. 2025): texts, apparatus, hands, find spots, introduction, pages.

    pon4_query.py doc "Fn 867"                       # a tablet by any number it has had
    pon4_query.py word pe-re-ku [--prefix] [--raw] [--hand 1]
    pon4_query.py text "change of size" [--scope apparatus|intro|meta|plans|figure|all]
    pon4_query.py hand 41
    pon4_query.py findspot --room 99
    pon4_query.py page 18 [--image DIR]              # a printed page: 18, or xxvi in the introduction
    pon4_query.py status

Add --json for records, --limit N for longer lists. Read-only. The book is under CC BY-NC 4.0, so this repository ships
none of its text: build_pon4_index.py makes the index on this machine from the publisher's free PDFs, by default in
CACHE/pon4/. PON4_INDEX_PATH names another location. `page --image` needs poppler's pdftoppm.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sqlite3
import subprocess
import sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    __package__ = "tools.linear_a"

from ..core.pon4 import clean, siglum_key
from ..paths import CACHE

INDEX = Path(os.environ.get("PON4_INDEX_PATH") or
             Path(os.environ.get("PON4_PDF_DIR") or CACHE / "pon4") / "pon4.sqlite")
STATES = {"intact": "whole", "supralinear": "whole, part written above the line", "damaged": "whole, signs damaged",
          "broken": "broken at an edge", "restored": "partly restored", "erased": "erased", "apparatus": "in the apparatus"}


def connect(path: Path = INDEX) -> sqlite3.Connection:
    if not path.exists():
        print(f"No index at {path}. Build it: uv run --with pymupdf tools/linear_a/build_pon4_index.py", file=sys.stderr)
        raise SystemExit(2)
    db = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    db.row_factory = sqlite3.Row
    return db


def rows(db: sqlite3.Connection, sql: str, *args) -> list[dict]:
    return [dict(r) for r in db.execute(sql, args)]


def find_documents(db: sqlite3.Connection, name: str) -> list[dict]:
    """Every tablet a number has meant, present sigla first; former numbers can belong to more than one."""
    hits = rows(db, "SELECT doc_id, alias, kind FROM aliases WHERE alias_key=?", siglum_key(name))
    own = [h for h in hits if h["kind"] in ("siglum", "number")]
    return own or hits


def document(db: sqlite3.Connection, doc_id: str) -> dict:
    d = rows(db, "SELECT d.*, p.printed, p.part, p.pdf_page FROM documents d JOIN pages p USING(page_order) WHERE doc_id=?", doc_id)[0]
    d["fields"] = json.loads(d["fields"])
    d["lines"] = rows(db, "SELECT line_id, face, label, raw, parent_line_id FROM lines WHERE doc_id=? ORDER BY seq", doc_id)
    d["apparatus"] = rows(db, "SELECT face, line_ref, raw FROM apparatus WHERE doc_id=? ORDER BY seq", doc_id)
    d["components"] = rows(db, "SELECT formerly, year_comp, photo, find_spot, joined FROM components WHERE doc_id=?", doc_id)
    d["joined_numbers"] = rows(db, "SELECT alias, kind FROM aliases WHERE doc_id=? AND kind IN ('join','quasi-join') AND alias LIKE '% %'", doc_id)
    d["uncertain_hand"] = bool(rows(db, "SELECT 1 FROM index_entries WHERE index_num=3 AND doc_id=? AND uncertain=1", doc_id))
    for k in ("seq", "page_order"):
        d.pop(k)
    return d


def print_document(d: dict) -> None:
    group = f"{d['class']}({d['set_num']})" if d["set_num"] else d["class"]
    print(f"PY {group} {d['num']}   ({d['hands']})   PoN IV, {d['printed']}   [{d['part']}, PDF p. {d['pdf_page']}]")
    if d["uncertain_hand"]:
        print("  The hand is uncertain (italic in the index of hands).")
    for j in d["joined_numbers"]:
        print(f"  Includes {j['alias']} ({j['kind']}).")
    face = ""
    for ln in d["lines"]:
        if ln["face"] != face:
            face = ln["face"]
            print(f"  {face}")
        print(f"  {ln['label']:>5}  {ln['raw']}" + ("   (written above the next line)" if ln["parent_line_id"] else ""))
    if d["apparatus"]:
        print("  Apparatus")
        for n in d["apparatus"]:
            print("    " + " ".join(x for x in (n["face"], n["line_ref"]) if x) + f"  {n['raw']}")
    for key, value in d["fields"].items():
        print(f"  {key}: {value}")
    for c in d["components"]:
        print("  Piece: " + " · ".join(str(c[k]) for k in ("year_comp", "formerly", "find_spot", "joined") if c[k]))


def word_hits(db: sqlite3.Connection, form: str, prefix: bool = False, raw: bool = False, hand: str | None = None) -> list[dict]:
    if raw:
        where, arg = "instr(t.raw, ?) > 0", form
    else:
        form = clean(form)
        kind = "t.type='ideogram' AND t.base" if form == form.upper() and re.search(r"[A-Z*]", form) else "t.clean"
        where, arg = f"{kind} GLOB ?", glob_escape(form) + ("*" if prefix else "")
    hits = rows(db, f"""SELECT t.doc_id, l.face, l.label, t.raw, t.clean, t.status, t.tier, d.hands, p.printed, l.raw AS line, NULL AS note
        FROM tokens t JOIN lines l ON l.line_id=t.line_id JOIN documents d ON d.doc_id=t.doc_id JOIN pages p ON p.page_order=l.page_order
        WHERE {where}
        UNION ALL
        SELECT t.doc_id, a.face, a.line_ref, t.raw, t.clean, t.status, t.tier, d.hands, p.printed, NULL, a.raw
        FROM tokens t JOIN apparatus a ON a.note_id=t.note_id JOIN documents d ON d.doc_id=t.doc_id JOIN pages p ON p.page_order=a.page_order
        WHERE {where}""", arg, arg)
    if hand:
        docs = {r["doc_id"] for r in hand_rows(db, hand)}
        hits = [h for h in hits if h["doc_id"] in docs]
    exact = clean(form)
    return sorted(hits, key=lambda h: (h["clean"] != exact if prefix else False, h["tier"], int(h["doc_id"].split()[1])))


def glob_escape(text: str) -> str:
    return re.sub(r"([*?\[])", r"[\1]", text)


def hand_rows(db: sqlite3.Connection, hand: str) -> list[dict]:
    """The index of hands (733-737). 41, 'H 41' and 'Hand 41' read alike; 'Class iv' and a stylus group (S149) also work."""
    name = re.sub(r"^(?:H|Hand)\s*(?=\d)", "", hand.strip(), flags=re.IGNORECASE)
    got = rows(db, "SELECT i.key, i.grp, i.doc_id, i.uncertain, i.qualifier, p.printed FROM index_entries i JOIN pages p USING(page_order) "
                   "WHERE i.index_num=3")
    if re.match(r"^S\d", name, re.IGNORECASE):
        return [r for r in got if (r["grp"] or "").upper() == name.upper()]
    if re.match(r"^(class|c)\s*[iv]+$", name, re.IGNORECASE):
        name = "Class " + re.search(r"[iv]+$", name, re.IGNORECASE)[0].lower()
        return [r for r in got if r["key"] == name or r["key"].endswith(f"({name})")]
    return [r for r in got if name in r["key"].split(" (")[0].replace("Hand ", "").split("/")]


def text_hits(db: sqlite3.Connection, phrase: str, scope: str, limit: int) -> tuple[int, list[dict]]:
    query = '"' + phrase.replace('"', " ") + '"'
    where = "prose MATCH ?" + ("" if scope == "all" else " AND scope=?")
    args = [query] + ([] if scope == "all" else [scope])
    total = db.execute(f"SELECT COUNT(*) FROM prose WHERE {where}", args).fetchone()[0]
    return total, rows(db, f"""SELECT f.scope, f.ref, p.printed, s.section, snippet(prose, 0, '«', '»', ' … ', 40) AS text
        FROM prose f JOIN pages p USING(page_order) LEFT JOIN passages s ON f.scope IN ('intro','plans') AND s.passage_id=CAST(f.ref AS INTEGER)
        WHERE {where.replace('scope', 'f.scope')} ORDER BY rank LIMIT ?""", *args, limit)


def page_text(db: sqlite3.Connection, printed: str) -> dict | None:
    found = rows(db, "SELECT * FROM pages WHERE printed=?", printed.strip().lower())
    if not found:
        return None
    p = found[0]
    n = p["page_order"]
    p["documents"] = [r["doc_id"] for r in rows(db, "SELECT DISTINCT doc_id FROM lines WHERE page_order=? UNION "
                                                    "SELECT doc_id FROM documents WHERE page_order=?", n, n)]
    p["passages"] = rows(db, "SELECT section, kind, text FROM passages WHERE page_order=?", n)
    p["figures"] = rows(db, "SELECT label, caption, kind, doc_id FROM figures WHERE page_order=?", n)
    return p


def render(db: sqlite3.Connection, page: dict, folder: Path) -> Path:
    names = {"part-1": "part-1-documents-1-616.pdf", "part-2": "part-2-documents-622-1589.pdf"}
    source = Path(db.execute("SELECT value FROM meta WHERE key='pdf_dir'").fetchone()[0]) / names[page["part"]]
    folder.mkdir(parents=True, exist_ok=True)
    stem = folder / f"pon4-p{page['printed']}"
    subprocess.run(["pdftoppm", "-r", "150", "-png", "-singlefile", "-f", str(page["pdf_page"]), "-l", str(page["pdf_page"]),
                    str(source), str(stem)], check=True)
    return stem.with_suffix(".png")


def show(records: list[dict], line, limit: int) -> None:
    for r in records[:limit]:
        print(line(r))
    if len(records) > limit:
        print(f"showing {limit} of {len(records)}; raise --limit", file=sys.stderr)


def main(argv: list[str] | None = None) -> int:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--json", action="store_true")
    common.add_argument("--limit", type=int, default=40)
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("doc", parents=[common]).add_argument("name")
    w = sub.add_parser("word", parents=[common])
    w.add_argument("form")
    w.add_argument("--prefix", action="store_true", help="also words that begin with it")
    w.add_argument("--raw", action="store_true", help="match the printed string, brackets and underdots included")
    w.add_argument("--hand")
    t = sub.add_parser("text", parents=[common])
    t.add_argument("phrase")
    t.add_argument("--scope", default="all", choices=["apparatus", "intro", "meta", "plans", "figure", "all"])
    sub.add_parser("hand", parents=[common]).add_argument("name")
    f = sub.add_parser("findspot", parents=[common])
    f.add_argument("spot", nargs="?", help="a find spot as printed, or its beginning: 8.2380")
    f.add_argument("--room", help="8, 99, SW ...; x where the room is unknown")
    p = sub.add_parser("page", parents=[common])
    p.add_argument("printed")
    p.add_argument("--image", type=Path, metavar="DIR", help="also save the page as a PNG in DIR")
    sub.add_parser("status", parents=[common])
    args = ap.parse_args(argv)
    db = connect()

    if args.cmd == "doc":
        found = find_documents(db, args.name)
        docs = [document(db, i) for i in dict.fromkeys(h["doc_id"] for h in found)]
        if args.json:
            print(json.dumps(docs, ensure_ascii=False, indent=1))
        else:
            for d in docs:
                kinds = {h["kind"] for h in found if h["doc_id"] == d["doc_id"]}
                if not kinds & {"siglum", "number"}:
                    print(f"{args.name}: now {d['doc_id']} ({', '.join(sorted(kinds))})")
                print_document(d)
        if not docs:
            print(f"No tablet under {args.name}.", file=sys.stderr)
        return 0 if docs else 1

    if args.cmd == "status":
        info = {r["key"]: r["value"] for r in rows(db, "SELECT * FROM meta")}
        info.update({t: db.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
                     for t in ("documents", "lines", "tokens", "apparatus", "components", "passages", "pages")})
        print(json.dumps(info, ensure_ascii=False, indent=1))
        return 0

    if args.cmd == "page":
        page = page_text(db, args.printed)
        if not page:
            print(f"No printed page {args.printed}.", file=sys.stderr)
            return 1
        if args.image:
            page["image"] = str(render(db, page, args.image))
        if args.json:
            print(json.dumps(page, ensure_ascii=False, indent=1))
            return 0
        print(f"PoN IV, {page['printed']}   [{page['part']}, PDF p. {page['pdf_page']}]" + (f"\n{page['image']}" if args.image else ""))
        for doc_id in page["documents"]:
            print_document(document(db, doc_id))
        for s in page["passages"]:
            print(f"\n[{s['section']}] {s['text']}")
        for g in page["figures"]:
            print(f"  {g['label']}" + (f"  {g['caption']}" if g["caption"] else f"  (photograph: {g['doc_id']})"))
        return 0

    total = None
    if args.cmd == "word":
        found = word_hits(db, args.form, args.prefix, args.raw, args.hand)
        line = lambda r: (f"PY {r['doc_id']}{' ' + r['face'].lower() if r['face'] else ''}{r['label'] or ''}  {r['raw']}  "
                          f"[{STATES[r['status']]}]  ({r['hands']}; {r['printed']})\n      {r['line'] or r['note']}")
    elif args.cmd == "text":
        total, found = text_hits(db, args.phrase, args.scope, args.limit)
        line = lambda r: f"{r['scope']}  {r['section'] or r['ref']}  ({r['printed']})\n      {r['text']}"
    elif args.cmd == "hand":
        found = hand_rows(db, args.name)
        line = lambda r: (f"{r['doc_id']}  {r['key']}, {r['grp']}" + (" (uncertain)" if r["uncertain"] else "")
                          + (f"  ({r['qualifier']})" if r["qualifier"] else ""))
    else:
        if not (args.spot or args.room):
            ap.error("findspot needs a spot or --room")
        where, arg = ("room=? COLLATE NOCASE", args.room) if args.room else ("find_spot LIKE ?||'%'", args.spot)
        found = rows(db, f"SELECT doc_id, year_comp, find_spot, joined FROM components WHERE {where} ORDER BY find_spot, rowid", arg)
        line = lambda r: f"{r['find_spot']}  {r['doc_id']}  {r['year_comp'] or ''}  {r['joined'] or ''}".rstrip()
    if args.json:
        print(json.dumps(found[:args.limit], ensure_ascii=False, indent=1))
        if (total or len(found)) > args.limit:
            print(f"showing {args.limit} of {total or len(found)}; raise --limit", file=sys.stderr)
    else:
        show(found, line, args.limit)
        if total and total > len(found):
            print(f"showing {len(found)} of {total}; raise --limit", file=sys.stderr)
    if not found:
        print("Nothing found.", file=sys.stderr)
    return 0 if found else 1


if __name__ == "__main__":
    raise SystemExit(main())
