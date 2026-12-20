"""Cut the shipped reference inputs of the ten-kernel suite from their full source files.

Each cut retains only the fields read by the kernels, under each source's open license:

  data/share-alike/greek/lsj_lb_keys.jsonl             LSJ headwords + Linear B keys (CC BY-SA 4.0)
  data/share-alike/greek/lsj_glosses.jsonl             LSJ Linear B keys + primary glosses (CC BY-SA 4.0)
  data/share-alike/greek/diodorus_1_5.jsonl            Perseus Diodorus Books 1-5 sections (CC BY-SA 4.0)
  data/share-alike/linear-b/linear_b_tokens.jsonl      PY/KN syllabic tokens, DAMOS-verified (CC BY-NC-SA 4.0)
  data/share-alike/ugaritic/eupt_tokens.jsonl          EUPT vocalized Ugaritic tokens (CC BY-SA 4.0)
  data/share-alike/hebrew/oshb_words.jsonl             OSHB pointed Hebrew/Aramaic words (CC BY 4.0)
  data/share-alike/latin/latinf_forms.jsonl            LiLa LatInfLexi inflected Latin forms (CC BY-SA 4.0)
  data/share-alike/anatolian/tlhdig_docs.jsonl         TLHdig 0.3 preserved docs: Hit/Luw/Hur/Hat/Bo-Akk (CC BY 4.0)
  data/share-alike/cuneiform/oracc_akkadian.jsonl      ORACC Old/Standard Babylonian CC0 docs (CC0 1.0)
  data/share-alike/cuneiform/oracc_sumerian.jsonl      ORACC ePSD2/ETCSRI Sumerian CC0 docs (CC0 1.0)
  data/share-alike/cuneiform/sumerian_epsd2_lexicon.jsonl  Clean vocalized Sumerian ePSD2 glossed lemmas (CC0 1.0)
  data/share-alike/oracc-ba-semitic/ba_semitic_admin_lexicon.jsonl  2nd-mill. BA admin Semitic lemmas (CC BY-SA 3.0)

--check compares what the sources give with the shipped files and writes nothing. Without it, an existing output
is never overwritten: move it aside first.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
LSJ_OUT = REPO / "data/share-alike/greek/lsj_lb_keys.jsonl"
LSJ_GLOSS_OUT = REPO / "data/share-alike/greek/lsj_glosses.jsonl"
DIODORUS_OUT = REPO / "data/share-alike/greek/diodorus_1_5.jsonl"
LINEAR_B_OUT = REPO / "data/share-alike/linear-b/linear_b_tokens.jsonl"
EUPT_OUT = REPO / "data/share-alike/ugaritic/eupt_tokens.jsonl"
OSHB_OUT = REPO / "data/share-alike/hebrew/oshb_words.jsonl"
LATIN_OUT = REPO / "data/share-alike/latin/latinf_forms.jsonl"
TLHDIG_OUT = REPO / "data/share-alike/anatolian/tlhdig_docs.jsonl"
ORACC_AKK_OUT = REPO / "data/share-alike/cuneiform/oracc_akkadian.jsonl"
ORACC_SUX_OUT = REPO / "data/share-alike/cuneiform/oracc_sumerian.jsonl"
EPSD2_LEX_OUT = REPO / "data/share-alike/cuneiform/sumerian_epsd2_lexicon.jsonl"
BA_SEM_LEX_OUT = REPO / "data/share-alike/oracc-ba-semitic/ba_semitic_admin_lexicon.jsonl"
TLH_CODES = ("Akk", "Hit", "Hur", "Hat", "Hattian", "Luw")
AKK_CODES = ("akk-x-oldbab", "akk-x-stdbab")
SITES = ("PY", "KN")
VERIFIED = "DAMOS_VERIFIED"


def _rows(path: Path):
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            yield json.loads(line)


def lsj_lines(source: Path) -> list[str]:
    """One line per LSJ entry, in source order: its id, its headword and its Linear B spelling."""
    out = []
    for row in _rows(source):
        slim = {"id": row["id"], "form_original": row.get("form_original"), "lb_key": row.get("lb_key")}
        out.append(json.dumps(slim, ensure_ascii=False))
    return out


def linear_b_lines(source: Path) -> list[str]:
    """One line per syllabic token of a Pylos or Knossos tablet, in source order."""
    out = []
    for row in _rows(source):
        if row["document_id"][:2] not in SITES or row["token_type"] != "syllabic":
            continue
        status = str(row.get("source_status", ""))
        slim = {
            "document_id": row["document_id"],
            "line_id": row["line_id"],
            "token_index": row["token_index"],
            "token_type": row["token_type"],
            "editorial_status": row.get("editorial_status"),
            "source_status": status,
            "token_normalized": row["token_normalized"] if status.startswith(VERIFIED) else "",
        }
        out.append(json.dumps(slim, ensure_ascii=False))
    return out


def _sha(lines: list[str]) -> str:
    return hashlib.sha256(("\n".join(lines) + "\n").encode("utf-8")).hexdigest()


def _emit(lines: list[str], out: Path, check: bool) -> int:
    digest = _sha(lines)
    if check:
        if not out.is_file():
            print(f"missing    {out.relative_to(REPO)}")
            return 1
        shipped = hashlib.sha256(out.read_bytes()).hexdigest()
        same = shipped == digest
        print(f"{'current' if same else 'differs':10} {out.relative_to(REPO)}  {len(lines)} rows  sha256 {digest}")
        return 0 if same else 1
    if out.exists():
        print(f"{out} exists; move it aside first (this script never overwrites).", file=sys.stderr)
        return 2
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "x", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print(f"wrote      {out.relative_to(REPO)}  {len(lines)} rows  sha256 {digest}")
    return 0


def diodorus_lines(source: Path) -> list[str]:
    """One line per Perseus TEI section of Diodorus Siculus Books 1-5: doc_id and plain Greek text."""
    out = []
    for div in ET.parse(source).getroot().iter():
        if div.tag.endswith("div") and div.get("subtype") == "section":
            base = div.get("{http://www.w3.org/XML/1998/namespace}base", "").rsplit(":", 1)[-1]
            text = " ".join("".join(div.itertext()).split())
            if text:
                out.append(json.dumps({"doc_id": f"diodorus:{base}.{div.get('n')}", "text": text}, ensure_ascii=False))
    return out


def eupt_lines(source: Path) -> list[str]:
    """One line per EUPT Ugaritic token: document, first location, and vocalized surface."""
    out = []
    for row in _rows(source):
        slim = {
            "document": row["document"],
            "locations": (row.get("locations") or [""])[:1],
            "surface": row["surface"],
        }
        out.append(json.dumps(slim, ensure_ascii=False))
    return out


def oshb_lines(source: Path) -> list[str]:
    """One line per OSHB Hebrew/Aramaic word: reference, morphology code, and pointed surface."""
    out = []
    for row in _rows(source):
        slim = {
            "reference": row["reference"],
            "morphology": row.get("morphology") or "H",
            "surface": row["surface"],
        }
        out.append(json.dumps(slim, ensure_ascii=False))
    return out


def latin_lines(source: Path) -> list[str]:
    """One line per LatInfLexi inflected form: lexeme and orthographic form."""
    out = []
    with open(source, encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            out.append(json.dumps({"lexeme": row["lexeme"], "orth_form": row["orth_form"]}, ensure_ascii=False))
    return out


def lsj_gloss_lines(source: Path) -> list[str]:
    """One line per glossed LSJ entry: lb_key and primary English meaning (<=120 chars)."""
    out = []
    for row in _rows(source):
        lb_key = row.get("lb_key")
        meaning = str(row.get("meaning") or "")[:120]
        if lb_key and meaning:
            out.append(json.dumps({"lb_key": lb_key, "meaning": meaning}, ensure_ascii=False))
    return out


def tlhdig_lines(source: Path) -> list[str]:
    """Grouped per (document_id, language) preserved transcriptions for Hittite/Luwian/Hurrian/Hattic/Bo-Akk."""
    grouped: dict[tuple[str, str], list[str]] = {}
    for row in _rows(source):
        lang = row.get("language")
        if lang in TLH_CODES and row.get("preserved") and row.get("trans"):
            grouped.setdefault((row["document_id"], lang), []).append(row["trans"])
    return [
        json.dumps({"document_id": doc_id, "language": lang, "words": words}, ensure_ascii=False)
        for (doc_id, lang), words in grouped.items()
    ]


def oracc_lines(source: Path, codes: tuple[str, ...]) -> list[str]:
    """Clean normalized tokens per CC0 ORACC document for the requested language codes."""
    out = []
    for row in _rows(source):
        if "CC0" not in str(row.get("license") or ""):
            continue
        toks = [
            {"lang": t["lang"], "norm": t["norm"]}
            for t in (row.get("tokens") or [])
            if t.get("lang") in codes and not t.get("damaged") and t.get("norm")
        ]
        if toks:
            out.append(json.dumps({"canonical_id": str(row["canonical_id"]), "tokens": toks}, ensure_ascii=False))
    return out


_SUX_FORM_OK = re.compile(r"[a-zšḫŋĝṭṣʾʿāēīōūâêîôû\- ]+")
_SUX_GLOSS_SKIP = frozenset({"0", "00", "1", "unmng", "x", "X", "n"})


def epsd2_lexicon_lines(source: Path) -> list[str]:
    """Unique clean vocalized Sumerian ePSD2 lemmas extracted from CC0 ORACC Sumerian documents."""
    lex: dict[str, str] = {}
    for row in _rows(source):
        if "CC0" not in str(row.get("license") or ""):
            continue
        for t in row.get("tokens") or []:
            if t.get("lang") != "sux" or t.get("damaged"):
                continue
            cf = str(t.get("cf") or "").strip()
            gw = str(t.get("gw") or t.get("sense") or "").strip()
            if not cf or not gw or gw in _SUX_GLOSS_SKIP:
                continue
            if not re.search(r"[a-zA-Z]{2,}", gw) or not _SUX_FORM_OK.fullmatch(cf):
                continue
            if cf not in lex:
                lex[cf] = gw
    return [
        json.dumps({"normalized": cf, "meaning": gw}, ensure_ascii=False)
        for cf, gw in sorted(lex.items())
    ]


_BA_PROPER_NAME_POS = frozenset(
    {"PN", "DN", "GN", "RN", "TN", "MN", "SN", "QN", "WN", "EN", "FN", "ON", "CN", "LN"}
)
_BA_FORBIDDEN_PERIOD = re.compile(
    r"(neo|achaemenid|hellenistic|seleucid|first millennium|late babylonian|parthian|persian|8th|9th|7th|6th)",
    re.I,
)
_BA_FORBIDDEN_LANG = ("akk-x-neoass", "akk-x-neobab", "akk-x-ltebab")
_BA_PURE_PROJECTS = frozenset(
    {
        "aemw/ugarit",
        "aemw/amarna",
        "aemw/myamarna",
        "aemw/alalakh/idrimi",
        "rimanum",
        "obta",
        "obmc",
        "nere",
        "dcclt/ebla",
        "dsst",
        "csik",
    }
)
_BA_ADMIN_PROJECTS = frozenset(
    {
        "rimanum",
        "obta",
        "aemw/ugarit",
        "aemw/amarna",
        "aemw/myamarna",
        "ckst",
        "csik",
        "kish",
    }
)
_BA_OPT_PAREN = re.compile(r"\(([a-zšḫṭṣʾʿāēīōūâêîôû]+)\)")
_BA_SUBSCRIPT_OR_DIGIT = re.compile(r"[0-9₀-₉]")


def _is_ba_doc(proj: str, period: str | None) -> bool:
    p = (period or "").strip()
    if p and _BA_FORBIDDEN_PERIOD.search(p):
        return False
    if p in ("", "None", "Unknown", "Uncertain"):
        return proj in _BA_PURE_PROJECTS or (proj.startswith("tcma/") and proj != "tcma/nineveh")
    return True


def _is_open_oracc_license(lic: str | None) -> bool:
    s = str(lic or "")
    if not s or "NC" in s or "ND" in s:
        return False
    return "CC0" in s or "CC BY-SA 3.0" in s


def _is_sumerogram_cf(cf: str) -> bool:
    if _BA_SUBSCRIPT_OR_DIGIT.search(cf):
        return True
    letters = [ch for ch in cf if ch.isalpha()]
    return not letters or any(ch.isupper() for ch in letters)


def _clean_akk_cf(cf: str) -> str:
    s = cf.strip().replace("’", "ʾ").replace("'", "ʾ")
    s = _BA_OPT_PAREN.sub(r"\1", s)
    if "/" in s:
        s = s.split("/", 1)[0].strip()
    return s.replace("h", "ḫ").replace("H", "Ḫ")


def _clean_gloss(text: str) -> str:
    return text.replace("\u00ad", "-").strip()


def ba_semitic_admin_lexicon_lines(oracc_dir: Path) -> list[str]:
    """2nd-millennium Bronze Age administrative Semitic lemmas from open ORACC + shipped Amarna Canaanite."""
    kernel_dir = str(Path(__file__).resolve().parent)
    if kernel_dir not in sys.path:
        sys.path.insert(0, kernel_dir)
    import lid  # noqa: PLC0415

    sources = [
        oracc_dir / "oracc_documents.jsonl",
        oracc_dir / "oracc_documents_supplement_aemw_myamarna.jsonl",
        oracc_dir / "oracc_documents_supplement_ckst_csik_ecut.jsonl",
        oracc_dir / "oracc_documents_supplement_kish_ria1.jsonl",
        REPO / "data/share-alike/oracc-levant/oracc_documents.jsonl",
    ]
    missing = [str(p) for p in sources if not p.is_file()]
    if missing:
        raise FileNotFoundError(f"Missing required ORACC source files: {', '.join(missing)}")

    seen_docs: set[tuple[str, str]] = set()
    table: dict[tuple[str, str, str], dict] = {}

    for src in sources:
        for d in _rows(src):
            if not _is_open_oracc_license(d.get("license")):
                continue
            proj = d.get("source_project") or ""
            in_tcma = proj.startswith("tcma/")
            if not (proj in _BA_ADMIN_PROJECTS or (in_tcma and proj != "tcma/laws")):
                continue
            doc_key = (proj, str(d.get("canonical_id") or d.get("id")))
            if doc_key in seen_docs:
                continue
            seen_docs.add(doc_key)
            if not _is_ba_doc(proj, d.get("period")):
                continue
            if proj == "aemw/myamarna" and str(d.get("genre") or "").lower() == "scholarly":
                continue

            for tok in d.get("tokens") or []:
                lg = tok.get("lang") or ""
                if not lg or lg.startswith(_BA_FORBIDDEN_LANG) or lg.startswith("uga"):
                    continue
                is_akk = lg.startswith("akk")
                is_qca = lg.startswith("qca")
                if not (is_akk or is_qca):
                    continue
                pos = str(tok.get("pos") or "")
                epos = str(tok.get("epos") or "")
                if pos in _BA_PROPER_NAME_POS or epos in _BA_PROPER_NAME_POS:
                    continue
                gw = _clean_gloss(str(tok.get("gw") or ""))
                sense = _clean_gloss(str(tok.get("sense") or ""))
                if (not gw and not sense) or (gw == "1" and sense in ("", "1")):
                    continue
                if gw == "(meaning unknown)" and sense in ("", "(meaning unknown)"):
                    continue
                if is_akk:
                    cf_orig = str(tok.get("cf") or "").strip()
                    if not cf_orig or _is_sumerogram_cf(cf_orig):
                        continue
                    cf_key = _clean_akk_cf(cf_orig)
                else:
                    norm = str(tok.get("norm") or "").strip().replace("’", "ʾ").replace("'", "ʾ")
                    if not norm or _is_sumerogram_cf(norm):
                        continue
                    cf_key = norm
                entry_key = (cf_key, gw, pos)
                slot = table.get(entry_key)
                if slot is None:
                    slot = {
                        "lang": "Akkadian" if is_akk else "Canaanite",
                        "senses": set(),
                        "projects": Counter(),
                        "freq": 0,
                    }
                    table[entry_key] = slot
                if sense and sense != "(meaning unknown)":
                    slot["senses"].add(sense)
                slot["projects"][proj] += 1
                slot["freq"] += 1

    existing_dehyphen = {(k[0].replace("-", ""), k[1], k[2]) for k in table}
    ac_path = REPO / "data/contact/amarna_canaanite.jsonl"
    if ac_path.is_file():
        for rec in _rows(ac_path):
            pos = str(rec.get("pos") or "")
            meaning = _clean_gloss(str(rec.get("meaning") or ""))
            if pos in _BA_PROPER_NAME_POS or not meaning or meaning == "(meaning unknown)":
                continue
            voc_keys = [
                k
                for k in (rec.get("match_keys") or [])
                if "{" not in k and not _is_sumerogram_cf(k) and lid.norm_segments(k) is not None
            ]
            if not voc_keys:
                continue
            voc = voc_keys[-1]
            entry_key = (voc, meaning, pos)
            if entry_key not in table and (voc.replace("-", ""), meaning, pos) not in existing_dehyphen:
                cnt = int(rec.get("instance_count", 1))
                table[entry_key] = {
                    "lang": "Canaanite",
                    "senses": set(),
                    "projects": Counter({"amarna_canaanite.jsonl": cnt}),
                    "freq": cnt,
                }
                existing_dehyphen.add((voc.replace("-", ""), meaning, pos))

    out: list[str] = []
    for (cf_key, gw, pos), info in sorted(table.items()):
        extra_senses = [s for s in sorted(info["senses"]) if s != gw]
        if gw and extra_senses:
            meaning = f"{gw} ({'; '.join(extra_senses)})"
        else:
            meaning = gw or "; ".join(sorted(info["senses"]))
        out.append(
            json.dumps(
                {
                    "normalized": cf_key,
                    "meaning": meaning,
                    "pos": pos,
                    "language": info["lang"],
                    "frequency": info["freq"],
                    "projects": dict(info["projects"].most_common(5)),
                },
                ensure_ascii=False,
            )
        )
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--lsj", type=Path, help="the full LSJ lexicon, one JSON object per line")
    ap.add_argument("--lsj-glosses", type=Path, help="cut slim LSJ glosses for Kernel J from the full LSJ lexicon")
    ap.add_argument("--linear-b", type=Path, help="the full Linear B token list, one JSON object per line")
    ap.add_argument("--diodorus", type=Path, help="Perseus TEI XML of Diodorus Siculus Books 1-5")
    ap.add_argument("--eupt", type=Path, help="the full EUPT Ugaritic tokens.jsonl")
    ap.add_argument("--oshb", type=Path, help="the full OSHB oshb_words.jsonl")
    ap.add_argument("--latin", type=Path, help="the full LiLa LatInfLexi-forms.csv")
    ap.add_argument("--tlhdig", type=Path, help="the full TLHdig words.jsonl (CC BY 4.0)")
    ap.add_argument("--oracc-akk", type=Path, help="the full ORACC oracc_documents.jsonl (CC0 Akkadian)")
    ap.add_argument("--oracc-sux", type=Path, help="the full ORACC Sumerian ePSD2/ETCSRI supplement (CC0)")
    ap.add_argument(
        "--oracc-ba-semitic",
        type=Path,
        help="directory of ORACC derived JSONLs to cut 2nd-millennium BA administrative Semitic lemmas",
    )
    ap.add_argument("--check", action="store_true", help="compare with the shipped files; write nothing")
    args = ap.parse_args()
    if not any(
        (
            args.lsj,
            args.lsj_glosses,
            args.linear_b,
            args.diodorus,
            args.eupt,
            args.oshb,
            args.latin,
            args.tlhdig,
            args.oracc_akk,
            args.oracc_sux,
            args.oracc_ba_semitic,
        )
    ):
        ap.error("give at least one input flag")
    rc = 0
    if args.lsj:
        rc |= _emit(lsj_lines(args.lsj), LSJ_OUT, args.check)
    if args.lsj_glosses:
        rc |= _emit(lsj_gloss_lines(args.lsj_glosses), LSJ_GLOSS_OUT, args.check)
    if args.linear_b:
        rc |= _emit(linear_b_lines(args.linear_b), LINEAR_B_OUT, args.check)
    if args.diodorus:
        rc |= _emit(diodorus_lines(args.diodorus), DIODORUS_OUT, args.check)
    if args.eupt:
        rc |= _emit(eupt_lines(args.eupt), EUPT_OUT, args.check)
    if args.oshb:
        rc |= _emit(oshb_lines(args.oshb), OSHB_OUT, args.check)
    if args.latin:
        rc |= _emit(latin_lines(args.latin), LATIN_OUT, args.check)
    if args.tlhdig:
        rc |= _emit(tlhdig_lines(args.tlhdig), TLHDIG_OUT, args.check)
    if args.oracc_akk:
        rc |= _emit(oracc_lines(args.oracc_akk, AKK_CODES), ORACC_AKK_OUT, args.check)
    if args.oracc_sux:
        rc |= _emit(oracc_lines(args.oracc_sux, ("sux",)), ORACC_SUX_OUT, args.check)
        rc |= _emit(epsd2_lexicon_lines(args.oracc_sux), EPSD2_LEX_OUT, args.check)
    if args.oracc_ba_semitic:
        rc |= _emit(ba_semitic_admin_lexicon_lines(args.oracc_ba_semitic), BA_SEM_LEX_OUT, args.check)
    return rc


if __name__ == "__main__":
    sys.exit(main())
