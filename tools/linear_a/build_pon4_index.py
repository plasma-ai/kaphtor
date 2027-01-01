#!/usr/bin/env python3
"""Build a local SQLite index of Palace of Nestor IV (Bennett et al. 2025) from the PDFs' text layer.

    uv run --with pymupdf tools/linear_a/build_pon4_index.py            # build, check, then swap in
    uv run --with pymupdf tools/linear_a/build_pon4_index.py --check-only

Lockwood Press gives the book free at https://lockwoodpressonline.com/index.php/ebooks/catalog/book/94 (DOI
10.5913/2025825), under CC BY-NC 4.0; rights to the depicted antiquities belong to the Hellenic Ministry of Culture.
This repository ships none of it. Save the two parts in CACHE/pon4/, or in the folder PON4_PDF_DIR names, as

    part-1-documents-1-616.pdf
    part-2-documents-622-1589.pdf

The index is written beside them as pon4.sqlite, or at PON4_INDEX_PATH, never into the repository. An index that fails a check is left as pon4.sqlite.tmp, and the one in place is untouched.

Type sizes carry the layout: 12 pt transcription, 10 pt apparatus, 9 pt measurements, joins and find spots. A bold or
semibold 12 pt siglum opens a document. Part 1 repeats the front-matter PDF, so only parts 1 and 2 are read.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sqlite3
import sys
from collections import Counter
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    __package__ = "tools.linear_a"

from ..core.pon4 import SYLLABLE, clean, siglum_key, tokens
from ..paths import CACHE

PDF_DIR = Path(os.environ.get("PON4_PDF_DIR") or CACHE / "pon4")
INDEX = Path(os.environ.get("PON4_INDEX_PATH") or PDF_DIR / "pon4.sqlite")
PARTS = {"part-1": "part-1-documents-1-616.pdf", "part-2": "part-2-documents-622-1589.pdf"}
FRONT_PAGES = 77          # part 1, PDF pages 1-77
TITLE_PAGE_1 = 78
DOC_PAGES_2 = (11, 367)   # part 2, documents
CONCORDANCE = (369, 375)
CLASS_INDEX = (376, 385)
HAND_INDEX = (386, 390)
MIN_COVERAGE = 0.98
NO_TEXT_PRINTED = {"Xn 1509", "Xn 1518"}  # inner fragments, no surface preserved

HEAD = re.compile(r"^\W{0,3}([A-Z][a-z])\W*?(?:\((\d+)\))?\W* (\d+)\s*$")
RUNNING = re.compile(r"^(THE PALACE OF NESTOR IV|PHOTOGRAPHS, TEXTS, AND APPARATUS|INDICES|FIND SPOTS|TABLES OF SIGNS|INTRODUCTION"
                     r"|PREFACE|ACKNOWLEDGMENTS|BIBLIOGRAPHY|REFERENCES|ABBREVIATIONS)$")
LABEL = re.compile(r"^(\.(?:\d+[A-Za-z]?|[A-Za-zα-ω]))(?=[\s\[⟦]|$)~?\s*")
FACE = re.compile(r"^(Recto|Verso|Latus \w+|Fragmentum separatum|Margo \w+)( originalis)?$")
HANDS = re.compile(r"^\(\s*(?:S\d|H |H\d|C[iv]|—|\?)")
PHOTO = re.compile(r"^(?:E\. ?S\.|M\. ?L\.) .*photo|^Drawing\b")
NOTE_FACE = re.compile(r"^(Recto|Verso|Latus \w+|Lat\. \w+\.)(?=\s)\s*")
NOTE_LINE = re.compile(r"^(\.(?:\d+|[A-Za-zα-ω])[\w.\-–,]*(?: ff?\.)?)\s+")
CONTENTS = re.compile(r"^(.*\S)\s+(?:[ivxl]+|\d+)$")
FIELD = re.compile(r"(Dimensions|Condition|Fabric|Format|Fingerprints|Color|Comparanda|Correspondence|Prior Publication"
                   r"|Prior Publicaton|NAM|Hand|Classification|Note|Publication):")
SIGLA = re.compile(r"\b([A-Z][a-z])(?:\(\d+\))? (\d+)")
APP_WORD = re.compile(rf"(?<![\w-])-?{SYLLABLE}(?:-{SYLLABLE})+-?(?![\w-])")

SCHEMA = """
CREATE TABLE meta(key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE pages(page_order INTEGER PRIMARY KEY, printed TEXT, part TEXT, pdf_page INTEGER, section TEXT, images INTEGER);
CREATE TABLE documents(doc_id TEXT PRIMARY KEY, seq INTEGER, siglum TEXT, class TEXT, set_num TEXT, num INTEGER, hands TEXT,
  join_formula TEXT, fields TEXT, page_order INTEGER);
CREATE TABLE aliases(alias_key TEXT, alias TEXT, doc_id TEXT, kind TEXT);
CREATE TABLE lines(line_id INTEGER PRIMARY KEY, doc_id TEXT, seq INTEGER, face TEXT, label TEXT, parent_line_id INTEGER,
  raw TEXT, clean TEXT, page_order INTEGER);
CREATE TABLE tokens(doc_id TEXT, line_id INTEGER, note_id INTEGER, pos INTEGER, raw TEXT, clean TEXT, type TEXT, base TEXT,
  status TEXT, tier INTEGER);
CREATE TABLE apparatus(note_id INTEGER PRIMARY KEY, doc_id TEXT, seq INTEGER, face TEXT, line_ref TEXT, raw TEXT, page_order INTEGER);
CREATE TABLE components(doc_id TEXT, siglum TEXT, formerly TEXT, frg TEXT, year_comp TEXT, photo TEXT, find_spot TEXT, room TEXT,
  joined TEXT);
CREATE TABLE passages(passage_id INTEGER PRIMARY KEY, section TEXT, kind TEXT, text TEXT, page_order INTEGER);
CREATE TABLE index_entries(index_num INTEGER, key TEXT, grp TEXT, class TEXT, num INTEGER, status TEXT, target INTEGER,
  uncertain INTEGER, qualifier TEXT, doc_id TEXT, page_order INTEGER);
CREATE TABLE figures(label TEXT, caption TEXT, kind TEXT, doc_id TEXT, page_order INTEGER);
CREATE VIRTUAL TABLE prose USING fts5(text, scope UNINDEXED, ref UNINDEXED, page_order UNINDEXED,
  tokenize="unicode61 remove_diacritics 2");
CREATE INDEX t_clean ON tokens(clean); CREATE INDEX t_base ON tokens(base); CREATE INDEX t_line ON tokens(line_id);
CREATE INDEX l_doc ON lines(doc_id); CREATE INDEX a_key ON aliases(alias_key); CREATE INDEX c_spot ON components(find_spot);
"""


def page_rows(page) -> list[dict]:
    """The page's rows in reading order. Pieces on one baseline are one row; bold and plain never mix."""
    rows: list[dict] = []
    for block in page.get_text("dict")["blocks"]:
        for line in block.get("lines", []):
            spans = [s for s in line["spans"] if s["text"].strip("\x08")]
            if not spans or not "".join(s["text"] for s in spans).strip("\x08 \t"):
                continue
            upright = abs(line["dir"][0]) > 0.5
            ox, oy = spans[0]["origin"]
            base, x = (oy, ox) if upright else (ox, -oy)
            bold = any(re.search(r"[BZ]I?$", s["font"]) for s in spans if s["text"].strip())
            chars = [(c, s["font"].endswith("I"), x0) for s in spans
                     for c, x0 in zip(s["text"], [s["origin"][0] if upright else -s["origin"][1]] * len(s["text"])) if c != "\x08"]
            sizes = Counter()
            for s in spans:
                sizes[round(s["size"])] += len(s["text"].strip())
            last = rows[-1] if rows else None
            if last and last["upright"] == upright and abs(last["base"] - base) < 3.5 and last["bold"] == bold:
                last["pieces"].append((x, chars))
                last["sizes"].update(sizes)
            else:
                rows.append({"upright": upright, "base": base, "bold": bold, "pieces": [(x, chars)], "sizes": sizes})
    for r in rows:
        r["pieces"].sort(key=lambda p: p[0])
        r["x"] = r["pieces"][0][0]
        r["size"] = r["sizes"].most_common(1)[0][0]
        r["chars"] = []
        for i, (_, chars) in enumerate(r["pieces"]):
            r["chars"] += ([(" ", False, 0)] if i else []) + chars
        r["text"] = "".join(c for c, _, _ in r["chars"]).strip()
        r["italic"] = sum(it for c, it, _ in r["chars"] if c.strip()) > 0.6 * sum(bool(c.strip()) for c, _, _ in r["chars"])
        r["n"] = sum(bool(c.strip()) for c, _, _ in r["chars"])
    return rows


def columns(row: dict, header: list[tuple[float, str]]) -> dict[str, str]:
    cells: dict[str, str] = {}
    run: list[tuple[float, str]] = []
    for _, chars in row["pieces"]:
        for c, _, x in chars:
            if run and run[-1][0] == x:
                run[-1] = (x, run[-1][1] + c)
            else:
                run.append((x, c))
    for x, text in run:
        name = [n for hx, n in header if hx <= x + 3]
        if name and text.strip():
            cells[name[-1]] = (cells.get(name[-1], "") + " " + text.replace("\t", " ")).strip()
    return {k: " ".join(v.split()) for k, v in cells.items()}


class Builder:
    def __init__(self, db: sqlite3.Connection):
        self.db = db
        self.doc: dict | None = None
        self.docs: list[dict] = []
        self.page = 0
        self.assigned: Counter = Counter()
        self.total: Counter = Counter()
        self.unassigned: list[tuple[int, str]] = []
        self.section = self.title = ""
        self.contents: set[str] = set()
        self.in_contents = False
        self.buffer, self.buffer_page, self.open_kind, self.scope = "", 0, None, "intro"
        self.key = self.bold_key = self.grp = self.cls = None
        self.unclosed: int | None = None

    def put(self, table: str, **row) -> int:
        cur = self.db.execute(f"INSERT INTO {table}({','.join(row)}) VALUES({','.join('?' * len(row))})", list(row.values()))
        return cur.lastrowid

    def take(self, row: dict) -> None:
        self.assigned[self.page] += row["n"]

    # pages ------------------------------------------------------------------------------------------------------------
    def start_page(self, part: str, pdf_page: int, page, section: str) -> list[dict]:
        self.page += 1
        rows, printed = [], None
        for r in page_rows(page):
            m = re.fullmatch(r"\[\s*([ivxl]+|\d+)\s*\]", r["text"])
            if m:
                printed = m[1]
            elif not (RUNNING.match(r["text"]) and r["upright"] and r["base"] < 60):  # the running head, not a title
                rows.append(r)
                self.total[self.page] += r["n"]
        self.put("pages", page_order=self.page, printed=printed, part=part, pdf_page=pdf_page, section=section,
                 images=len(page.get_images()))
        return rows

    # documents --------------------------------------------------------------------------------------------------------
    def document_page(self, rows: list[dict]) -> None:
        for r in rows:
            head = HEAD.match(r["text"]) if r["bold"] and r["size"] == 12 else None
            if head:
                self.close_document()
                self.doc = {"class": head[1], "set": head[2], "num": int(head[3]), "hands": None, "text": [], "app": [],
                            "meta": [], "page": self.page}
            elif r["bold"] and re.fullmatch(r"[\d ,–+\[\]a-z.()]+", r["text"]):
                self.put("figures", label=r["text"], caption=None, kind="photo", doc_id=None, page_order=self.page)
            elif self.figure(r):
                pass
            elif self.doc and r["size"] == 12 and self.doc["hands"] is None and not self.doc["text"] and HANDS.match(r["text"]):
                self.doc["hands"] = r["text"].strip("() ")
            elif self.doc and r["size"] in (12, 10, 9):
                r["page"] = self.page
                part = "meta" if PHOTO.match(r["text"]) else {12: "text", 10: "app", 9: "meta"}[r["size"]]
                self.doc[part].append(r)
            else:
                self.unassigned.append((self.page, r["text"][:80]))
                continue
            self.take(r)

    def figure(self, r: dict) -> bool:
        m = re.match(r"^((?:Figure|Table) \d+)[.,]\s*(.*)", r["text"])
        if m and r["size"] >= 10:
            self.put("figures", label=m[1], caption=m[2], kind=m[1].split()[0].lower(), doc_id=None, page_order=self.page)
            self.put("prose", text=r["text"], scope="figure", ref=m[1], page_order=self.page)
        return bool(m)

    def close_document(self) -> None:
        d, self.doc = self.doc, None
        if not d:
            return
        siglum = f"{d['class']} {d['num']}"
        doc_id = siglum
        lines, face = [], ""
        for r in d["text"]:
            text = r["text"]
            named = FACE.match(text)
            if named:
                face = text
                continue
            label = ""
            m = LABEL.match(text)
            if m:
                label, text = m[1], text[m.end():]
            xs = [x for c, _, x in r["chars"]]
            lines.append({"face": face, "label": label, "raw": " ".join(text.replace("\t", "  ").split("\n")).strip(),
                          "page": r["page"], "xs": xs})
        fields, joined, comps = self.meta(d["meta"], siglum)
        self.put("documents", doc_id=doc_id, seq=len(self.docs), siglum=siglum, **{"class": d["class"]}, set_num=d["set"], num=d["num"],
                 hands=d["hands"], join_formula=joined, fields=json.dumps(fields, ensure_ascii=False), page_order=d["page"])
        self.docs.append(d)
        for key, value in fields.items():
            self.put("prose", text=f"{key}: {value}", scope="meta", ref=doc_id, page_order=d["page"])
        self.text(doc_id, lines)
        self.apparatus(doc_id, d["app"])
        self.names(doc_id, siglum, fields, joined, comps)

    def text(self, doc_id: str, lines: list[dict]) -> None:
        ids = []
        for seq, ln in enumerate(lines):
            ids.append(self.put("lines", doc_id=doc_id, seq=seq, face=ln["face"], label=ln["label"], parent_line_id=None,
                                raw=ln["raw"], clean=clean(ln["raw"]), page_order=ln["page"]))
        for i, ln in enumerate(lines):
            words = tokens(ln["raw"])
            above = ln["label"] == ".a" and i + 1 < len(lines) and lines[i + 1]["face"] == ln["face"] \
                and not re.fullmatch(r"\.[b-f]", lines[i + 1]["label"])
            if above:
                self.db.execute("UPDATE lines SET parent_line_id=? WHERE line_id=?", (ids[i + 1], ids[i]))
                ends = [w for w in words if w["type"] == "syllabic" and w["clean"].startswith("-")]
                starts = [w for w in tokens(lines[i + 1]["raw"]) if w["type"] == "syllabic" and w["clean"].endswith("-")]
                if ends and len(ends) == len(starts):
                    for n, (a, b) in enumerate(zip(starts, ends)):
                        tier = max(1, a["tier"], b["tier"])
                        self.put("tokens", doc_id=doc_id, line_id=ids[i + 1], pos=100 + n, raw=a["raw"] + b["raw"].lstrip("-"),
                                 clean=a["clean"] + b["clean"][1:], type="syllabic", base=None,
                                 status="supralinear" if tier == 1 else (a if a["tier"] >= b["tier"] else b)["status"], tier=tier)
            for n, w in enumerate(words):
                self.put("tokens", doc_id=doc_id, line_id=ids[i], pos=n, **w)

    def apparatus(self, doc_id: str, rows: list[dict]) -> None:
        notes: list[dict] = []
        face, start = "", 0.0
        for r in rows:
            text = r["text"]
            on_face = NOTE_FACE.match(text)
            if on_face:
                face, text = on_face[1], text[on_face.end():]
            m = NOTE_LINE.match(text)
            if m or on_face or not notes or r["x"] < start + 10:  # a note runs on with a deeper indent
                start = r["x"]
                notes.append({"face": face, "ref": m[1].rstrip(",") if m else "", "raw": text[m.end():] if m else text,
                              "words": [], "page": r["page"]})
            else:
                joiner = "" if notes[-1]["raw"].endswith("\u00ad") else " "
                notes[-1]["raw"] = notes[-1]["raw"].rstrip("\u00ad") + joiner + text
            # sign readings are set in italics; a match needs one italic letter, which keeps English hyphens out
            letters = [(c, it) for c, it, _ in r["chars"]]
            plain = "".join(c for c, _ in letters)
            flat, back = [], []
            for i, c in enumerate(plain):
                if clean(c):
                    flat.append(clean(c))
                    back.append(i)
                elif c.isspace() or c in ",?":
                    flat.append(" ")
                    back.append(i)
            for w in APP_WORD.finditer("".join(flat)):
                if any(letters[back[i]][1] for i in range(w.start(), w.end())):
                    notes[-1]["words"].append((w[0], plain[back[w.start()]:back[w.end() - 1] + 1]))
        for seq, n in enumerate(notes):
            text = " ".join(n["raw"].replace("\t", " ").split())
            nid = self.put("apparatus", doc_id=doc_id, seq=seq, face=n["face"], line_ref=n["ref"], raw=text, page_order=n["page"])
            self.put("prose", text=clean(text), scope="apparatus", ref=f"{doc_id}{n['ref']}", page_order=n["page"])
            for pos, (word, raw) in enumerate(n["words"]):
                self.put("tokens", doc_id=doc_id, note_id=nid, pos=pos, raw=raw, clean=word, type="syllabic", base=None,
                         status="apparatus", tier=4)

    def meta(self, rows: list[dict], siglum: str) -> tuple[dict, str | None, list[dict]]:
        prose, table, header = [], [], []
        for r in rows:
            if re.match(r"^Class\s", r["text"]) and "Formerly" in r["text"]:
                spans: dict[float, str] = {}
                for c, _, x in r["chars"]:
                    spans[x] = spans.get(x, "") + c
                header = sorted((x, " ".join(t.split())) for x, t in spans.items() if t.strip())
            elif PHOTO.match(r["text"]) or (header and re.match(r"^E\. ?S\.", r["text"])):
                prose.append("Photographs: " + r["text"])
            elif header:
                table.append(columns(r, header))
            else:
                prose.append(r["text"])
        text = " ".join(" ".join(prose).replace("\u2003", " ").replace("\t", " ").split())
        parts = FIELD.split("@" + text)
        joined = parts[0][1:].strip() or None
        fields: dict[str, str] = {}
        for key, value in zip(parts[1::2], parts[2::2]):
            key = key.replace("Publicaton", "Publication")
            photo = re.search(r"Photographs: (.*)$", value)
            if photo:
                fields["Photographs"] = photo[1].strip()
                value = value[:photo.start()]
            fields[key] = (fields.get(key, "") + " " + value).strip()
        comps = []
        for c in table:
            cls = re.match(r"^([A-Z][a-z])?\s*(\d+)?", c.get("Class", ""))
            spot = c.get("Find Spots", "")
            room = re.match(r"^\(?([\w]+?)(?=[.\s,)]|$)", spot)
            row = {"doc_id": siglum, "siglum": f"{cls[1]} {cls[2]}" if cls[1] and cls[2] else None, "formerly": c.get("Formerly"),
                   "frg": c.get("No. Frg."), "year_comp": c.get("Year/Comp."), "photo": c.get("A. F. Photo"),
                   "find_spot": spot or None, "room": room[1] if room else None, "joined": c.get("Joined")}
            comps.append(row)
            self.put("components", **row)
        return fields, joined, comps

    def names(self, doc_id: str, siglum: str, fields: dict, joined: str | None, comps: list[dict]) -> None:
        seen = set()

        def alias(name: str, kind: str) -> None:
            key = siglum_key(name)
            if key and (key, doc_id) not in seen:
                seen.add((key, doc_id))
                self.put("aliases", alias_key=key, alias=name, doc_id=doc_id, kind=kind)

        alias(siglum, "siglum")
        alias(siglum.split()[1], "number")
        if joined and "+" in joined:
            for n in re.findall(r"(?<![\d.])(\d{1,4})(?= (?:dextra|sinistra|media|superior|inferior|supra|infra|a\b|b\b)|[\s+\]]|$)", joined):
                alias(f"{siglum[:2]} {n}", "component")
        for c in comps:
            for cls, n in SIGLA.findall(c["formerly"] or ""):
                alias(f"{cls} {n}", "former")
            ex = re.search(r"ex ([A-Z][a-z])\b(?! \d)", c["formerly"] or "")
            if ex and c["siglum"]:
                alias(f"{ex[1]} {c['siglum'].split()[1]}", "former")
        for cls, n in SIGLA.findall(fields.get("Prior Publication", "")):
            alias(f"{cls} {n}", "prior publication")

    # prose and indices -------------------------------------------------------------------------------------------------
    def prose_page(self, rows: list[dict], scope: str) -> None:
        if not rows:
            return
        margin = min(r["x"] for r in rows)
        for r in rows:
            self.take(r)
            if self.figure(r):
                continue
            text = " ".join(r["text"].split())
            if text in ("TABLE OF CONTENTS", "LIST OF FIGURES"):
                self.in_contents = text == "TABLE OF CONTENTS"
            listed = CONTENTS.match(text) if self.in_contents else None
            if listed:
                self.contents.add(listed[1])
            title = 12 <= r["size"] <= 14 and (r["bold"] or r["size"] == 14 or (text in self.contents and not r["italic"])) and len(text) < 90
            under = r["italic"] and r["size"] == 12 and scope == "intro" and re.fullmatch(r"[A-Z][\w-]+(?: [A-Z][a-z])?:?", text)
            if (title or under) and not listed:
                self.flush_passage()
                if title:
                    self.title = self.section = text
                else:
                    self.section = f"{self.title}: {text.rstrip(':')}"
                continue
            kind = "footnote" if r["size"] <= 10 and not r["bold"] else "paragraph"
            fresh = r["x"] > margin + 8 or (kind == "footnote" and re.match(r"^\d{1,3}\s", text))
            if self.open_kind != kind or fresh:
                self.flush_passage()
                self.buffer, self.buffer_page = text, self.page
            else:
                self.buffer = self.buffer[:-1] + text if self.buffer.endswith("-") else f"{self.buffer} {text}"
            self.open_kind, self.scope = kind, scope

    def flush_passage(self) -> None:
        if self.buffer:
            pid = self.put("passages", section=self.section, kind=self.open_kind, text=self.buffer, page_order=self.buffer_page)
            self.put("prose", text=self.buffer, scope=self.scope, ref=str(pid), page_order=self.buffer_page)
        self.buffer, self.open_kind = "", None

    def concordance_page(self, rows: list[dict]) -> None:
        for r in rows:
            self.take(r)
        text = "\n".join(r["text"] for r in rows)
        text = text[text.index("in the notes.") + 13:] if "in the notes." in text else text
        for m in re.finditer(r"(?:([\[(])(\d+)[\])]\s+([A-Z][a-z])\s+(\d+))|(\d+)\.?\s+(\*|[A-Z][a-z](?:/[A-Z][a-z])?(?=\s|$))", text):
            status = {"(": "join", "[": "quasi-join"}.get(m[1]) or ("absent" if m[6] == "*" else "active")
            for cls in (m[3] or m[6]).split("/"):  # 616 is listed as An/Un
                self.put("index_entries", index_num=1, key=None, grp=None, **{"class": None if cls == "*" else cls},
                         num=int(m[2] or m[5]), status=status, target=int(m[4]) if m[4] else None, uncertain=0,
                         qualifier=None, doc_id=None, page_order=self.page)

    def assignment_page(self, rows: list[dict], number: int) -> None:
        """Index 2 (by class) and Index 3 (by hand): document numbers, set in italics where the assignment is in doubt."""
        for r in rows:
            self.take(r)
            text = r["text"]
            hand = number == 3 and re.match(r"^(Hand|Class) \S+.*:$", text)  # Hand 93 is not in bold
            if r["size"] > 12 or r["bold"] or hand:
                if r["bold"] or hand:
                    self.key, self.grp, self.cls = text.replace(", continued", "").strip(": "), None, None
                    if r["bold"]:
                        self.bold_key = self.key
                    else:  # Hands 91 and 93 stand under Class iv
                        self.key = f"{self.key} ({self.bold_key})"
                    if number == 2:
                        self.cls = self.key if re.fullmatch(r"[A-Z][a-z]", self.key) else None
                continue
            if not self.key:
                continue
            if number == 2 and re.search(r"\b(Tablets?|Fragments?|Labels?|Sealings?|Nodules?|Records?)\b", text):
                self.grp = text
                continue
            letters = [(c, it) for c, it, _ in r["chars"]]
            plain = "".join(c for c, _ in letters)
            m = re.match(r"\s*(S\d+\w?|Others?):", plain)
            start = m.end() if m else 0
            if m:
                self.grp = m[1]
            elif self.unclosed is not None and ")" in plain:  # the row above ended inside a parenthesis
                start = plain.index(")") + 1
                self.db.execute("UPDATE index_entries SET qualifier=qualifier||' '||? WHERE rowid=?",
                                (plain[:start - 1].strip(), self.unclosed))
            self.unclosed = None
            for t in re.finditer(r"\([^)]*\)?|([A-Z][a-z])(?:\(\d+\))?(?=\s)|(\d+)(\.[\dA-Za-z–.]+)?", plain[start:]):
                if t[1]:
                    self.cls = t[1]
                elif t[2] and self.cls:
                    at = start + t.start()
                    q = re.match(r"\s*\(([^)]*)\)?", plain[start + t.end():])
                    row = self.put("index_entries", index_num=number, key=self.key, grp=self.grp, **{"class": self.cls},
                                   num=int(t[2]), status="listed", target=None, uncertain=int(letters[at][1]),
                                   qualifier=" ".join(filter(None, (t[3], q and q[1].strip()))) or None, doc_id=f"{self.cls} {t[2]}", page_order=self.page)
                    if q and not q[0].endswith(")"):
                        self.unclosed = row

    def finish(self) -> None:
        known = {r[0] for r in self.db.execute("SELECT doc_id FROM documents")}
        # a find-spot table can run on under the next tablet's heading; rows with a misprinted class stay where they are
        for rowid, doc, siglum in self.db.execute("SELECT rowid, doc_id, siglum FROM components WHERE siglum<>doc_id").fetchall():
            if siglum in known and siglum.split()[1] != doc.split()[1]:
                self.db.execute("UPDATE components SET doc_id=? WHERE rowid=?", (siglum, rowid))
        # one tablet edited as two records (An 616 and Un 616) has one description
        for doc, num in self.db.execute("SELECT doc_id, num FROM documents WHERE fields='{}'").fetchall():
            twin = self.db.execute("SELECT fields FROM documents WHERE num=? AND fields<>'{}'", (num,)).fetchone()
            if twin:
                self.db.execute("UPDATE documents SET fields=? WHERE doc_id=?", (twin[0], doc))
        for rowid, status, cls, num, target in self.db.execute(
                "SELECT rowid, status, class, num, target FROM index_entries WHERE index_num=1").fetchall():
            if status == "absent":
                continue
            doc = f"{cls} {target or num}"
            self.db.execute("UPDATE index_entries SET doc_id=? WHERE rowid=?", (doc, rowid))
            if target and doc in known:
                self.db.execute("DELETE FROM aliases WHERE doc_id=? AND alias_key IN (?, ?)", (doc, f"{cls.lower()} {num}", str(num)))
                for key in (f"{cls} {num}", str(num)):
                    self.put("aliases", alias_key=siglum_key(key), alias=key, doc_id=doc, kind=status)
        for rowid, label, page in self.db.execute("SELECT rowid, label, page_order FROM figures WHERE kind='photo'").fetchall():
            n = re.match(r"\d+", label)
            hit = n and self.db.execute("SELECT doc_id FROM documents WHERE num=? AND ABS(page_order-?)<=3", (int(n[0]), page)).fetchone()
            if hit:
                self.db.execute("UPDATE figures SET doc_id=? WHERE rowid=?", (hit[0], rowid))


def build(pdf_dir: Path, db: sqlite3.Connection) -> Builder:
    import pymupdf
    db.executescript(SCHEMA)
    b = Builder(db)
    p1, p2 = (pymupdf.open(pdf_dir / PARTS[p]) for p in ("part-1", "part-2"))
    for i in range(p1.page_count):
        front, title = i < FRONT_PAGES, i + 1 == TITLE_PAGE_1
        rows = b.start_page("part-1", i + 1, p1[i], "introduction" if front else "title pages" if title else "documents")
        if front:
            b.prose_page(rows, "intro")
        elif title:
            for r in rows:
                b.take(r)
        else:
            b.flush_passage()
            b.document_page(rows)
    for i in range(p2.page_count):
        n = i + 1
        section = ("documents" if DOC_PAGES_2[0] <= n <= DOC_PAGES_2[1] else "index 1" if CONCORDANCE[0] <= n <= CONCORDANCE[1]
                   else "index 2" if CLASS_INDEX[0] <= n <= CLASS_INDEX[1] else "index 3" if HAND_INDEX[0] <= n <= HAND_INDEX[1]
                   else "plans and tables" if n > HAND_INDEX[1] else "title pages")
        if n == DOC_PAGES_2[1] + 1:
            b.close_document()
            b.section = b.title = "Find spots and tables of signs"
        rows = b.start_page("part-2", n, p2[i], section)
        if section == "documents":
            b.document_page(rows)
        elif section == "index 1":
            b.concordance_page(rows)
        elif section in ("index 2", "index 3"):
            if n in (CLASS_INDEX[0], HAND_INDEX[0]):
                b.key = b.grp = b.cls = None
            b.assignment_page(rows, int(section[-1]))
        elif section == "plans and tables":
            b.prose_page(rows, "plans")
        else:
            for r in rows:
                b.take(r)
    b.flush_passage()
    b.finish()
    for name in PARTS.values():
        path = pdf_dir / name
        b.put("meta", key=name, value=hashlib.sha256(path.read_bytes()).hexdigest())
    b.put("meta", key="pdf_dir", value=str(pdf_dir))
    b.put("meta", key="citation", value="Bennett, Melena, Nakassis, Olivier and Palaima 2025, The Palace of Nestor at Pylos IV")
    b.put("meta", key="licence", value="CC BY-NC 4.0")
    return b


def check(db: sqlite3.Connection, b: Builder | None = None) -> list[str]:
    """Problems that stop the swap. An empty list means the index is whole."""
    bad: list[str] = []
    one = lambda q, *a: db.execute(q, a).fetchone()[0]
    active = {r[0] for r in db.execute("SELECT class||' '||num FROM index_entries WHERE index_num=1 AND status='active'")}
    docs = {r[0] for r in db.execute("SELECT doc_id FROM documents")}
    if active != docs:
        bad.append(f"concordance and documents differ: only in the concordance {sorted(active - docs)}, only as text {sorted(docs - active)}")
    nums = [r[0] for r in db.execute("SELECT num FROM index_entries WHERE index_num=1 ORDER BY num")]
    if sorted(set(nums)) != list(range(1, 1590)) or len(nums) != 1590:  # 616 stands twice, as An and as Un
        bad.append(f"concordance numbers: {len(nums)} read, missing {sorted(set(range(1, 1590)) - set(nums))[:20]}, "
                   f"repeated {[n for n, c in Counter(nums).items() if c > 1][:20]}")
    lost = db.execute("SELECT class, num, doc_id FROM index_entries WHERE index_num=1 AND target IS NOT NULL "
                      "AND doc_id NOT IN (SELECT doc_id FROM documents)").fetchall()
    if lost:
        bad.append(f"joined numbers with no document: {lost}")
    other = db.execute("SELECT DISTINCT doc_id, siglum FROM components WHERE siglum IS NOT NULL AND siglum<>doc_id "
                       "AND siglum IN (SELECT doc_id FROM documents)").fetchall()
    if other:
        bad.append(f"find-spot rows under another document: {other[:10]}")
    empty = [r[0] for r in db.execute("SELECT doc_id FROM documents WHERE doc_id NOT IN (SELECT doc_id FROM lines)")]
    if set(empty) != NO_TEXT_PRINTED:
        bad.append(f"documents with no text: {empty}")
    if one("SELECT COUNT(*) FROM documents WHERE fields='{}'"):
        bad.append("documents with no measurements: " + str([r[0] for r in db.execute("SELECT doc_id FROM documents WHERE fields='{}'")]))
    for number, what in ((2, "class"), (3, "hand")):
        listed = {r[0] for r in db.execute("SELECT DISTINCT doc_id FROM index_entries WHERE index_num=?", (number,))}
        if listed != docs:
            bad.append(f"index by {what} and documents differ: only in the index {sorted(listed - docs)[:20]}, "
                       f"only as text {sorted(docs - listed)[:20]}")
    strange = Counter(c for (w,) in db.execute("SELECT clean FROM tokens WHERE type='syllabic'") for c in w
                      if not re.match(r"[a-z\d*•-]", c))
    if strange:
        bad.append(f"characters outside the transliteration alphabet: {strange}")
    printed = [r[0] for r in db.execute("SELECT printed FROM pages WHERE printed GLOB '[0-9]*' ORDER BY page_order")]
    if [int(p) for p in printed] != sorted({int(p) for p in printed}):
        bad.append("printed page numbers are not in order")
    if b:
        low = [(p, f"{b.assigned[p] / n:.0%}") for p, n in b.total.items() if n and b.assigned[p] / n < MIN_COVERAGE]
        if low:
            bad.append(f"pages below {MIN_COVERAGE:.0%} coverage: {low[:20]} {b.unassigned[:12]}")
    return bad


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check-only", action="store_true", help="check the index in place; build nothing")
    args = ap.parse_args()
    if args.check_only:
        if not INDEX.exists():
            print(f"No index at {INDEX}", file=sys.stderr)
            return 1
        problems = check(sqlite3.connect(f"file:{INDEX}?mode=ro", uri=True))
        print("\n".join(problems) or "index whole")
        return bool(problems)
    missing = [n for n in PARTS.values() if not (PDF_DIR / n).exists()]
    if missing:
        print(f"Not found in {PDF_DIR}: {', '.join(missing)}. Download the book (address in this file's "
              "docstring) or set PON4_PDF_DIR.", file=sys.stderr)
        return 2
    tmp = INDEX.with_name(INDEX.name + ".tmp")
    tmp.unlink(missing_ok=True)
    db = sqlite3.connect(tmp)
    b = build(PDF_DIR, db)
    db.commit()
    problems = check(db, b)
    for table in ("documents", "lines", "tokens", "apparatus", "components", "passages", "index_entries", "figures", "aliases", "pages"):
        print(f"{table:14} {db.execute(f'SELECT COUNT(*) FROM {table}').fetchone()[0]:>7,}")
    print(f"coverage       {sum(b.assigned.values()) / sum(b.total.values()):>7.2%}")
    db.close()
    if problems:
        print("\nNot swapped in:\n- " + "\n- ".join(problems), file=sys.stderr)
        return 1
    os.replace(tmp, INDEX)
    print(f"-> {INDEX}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
