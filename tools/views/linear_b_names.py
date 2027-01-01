"""The record wiki's Linear B names section: every active intact name of
`data/share-alike/linear-b/linear_b_onomasticon.json`, filed by language layer, with cross-cutting guides for kinds,
prosopographical strata, morphological registries, undeciphered signs, read-only Linear A counterparts, and an Aegean
find-site map.

Linear B is a strictly firewalled comparative control layer (`merge_into_linear_a: false`): Linear A readings never
auto-assign Linear B `language_affiliation`. No verbatim prose from closed handbooks (DMic I–II, DMic Suplemento 2020,
Killen 2024, Nakassis 2013, Ventris & Chadwick 1956, `linearb.xyz`) is written—only structured citation pointers,
analytical codes, DAMOS telemetry (CC BY-NC-SA 4.0, Aurora 2015), and `di Mino` comparative curations (CC BY 4.0).

The section links only to itself, so it can be lifted out whole as a standalone wiki mount. Folder names are ASCII.
"""
from __future__ import annotations

import ast
import json
import re
from collections import Counter
from pathlib import Path

from .markdown import escape as esc
from .markdown import link, paragraphs, table
from .model import natural, slug
from .render import _page, collect

ROOT = "wiki/linear-b-names"
GUIDE = f"{ROOT}/guide"

# language_affiliation -> (folder, display title)
LAYERS = {
    "mycenaean_greek": ("mycenaean-greek", "Mycenaean Greek"),
    "aegean": ("aegean", "Aegean"),
    "anatolian": ("anatolian", "Anatolian"),
    "cypriot": ("cypriot", "Cypriot"),
    "semitic": ("semitic", "Semitic"),
    "egyptian": ("egyptian", "Egyptian"),
    "hurrian": ("hurrian", "Hurrian"),
    "unknown": ("unanalyzed", "Unanalyzed"),
}

LAYER_NOTE = {
    "mycenaean_greek": "Linear B names assigned to Mycenaean Greek by the handbooks or curated adjudication.",
    "aegean": "Linear B names assigned to the Aegean substrate layer.",
    "anatolian": "Linear B names assigned to an Anatolian language or documented Graeco-Anatolian contact.",
    "cypriot": "Linear B names assigned to a Cypriot or Cypro-Minoan onomastic layer.",
    "semitic": "Linear B names assigned to a Semitic personal name, ethnonym, or loan layer.",
    "egyptian": "Linear B names assigned to an Egyptian personal name or ethnonym.",
    "hurrian": "Linear B names assigned to a Hurrian personal name or name element.",
    "unknown": "Active intact Linear B names with no assigned language layer yet, sharded alphabetically.",
}

# name_categories -> (page name, singular, plural, list title)
KINDS = {
    "personal_name": ("people", "personal name", "personal names", "People"),
    "place_name": ("places", "place name", "place names", "Places"),
    "ethnonym": ("peoples", "ethnonym", "ethnonyms", "Peoples"),
    "theonym": ("gods", "divine name", "divine names", "Gods"),
    "patronymic": ("patronymics", "patronymic", "patronymics", "Patronymics"),
    "ox_name": ("oxen", "ox name", "ox names", "Ox names"),
    "uncertain_name": ("uncertain", "uncertain name", "uncertain names", "Uncertain names"),
}

# Site code -> display name (Mycenaean archives)
SITE_NAMES = {
    "KN": "Knossos",
    "PY": "Pylos",
    "TH": "Thebes",
    "MY": "Mycenae",
    "TI": "Tiryns",
    "KH": "Khania",
    "MI": "Midea",
    "EL": "Eleusis",
    "MA": "Malia",
    "IK": "Iklaina",
    "VOL": "Volos",
    "HV": "Hagios Vasileios",
    "ARM": "Armenoi",
    "SI": "Siana",
}

# Prosopographical slices -> (page slug, display title, concise description)
STRATA = {
    "kn_da_dg": (
        "kn_da_dg",
        "Knossos Da–Dg shepherds",
        "Personal names and toponyms on the Knossos Da–Dg flock records (Ilievski 1992; Firth 2016; Civitillo 2025).",
    ),
    "kn_rct": (
        "kn_rct",
        "Knossos Room of the Chariot Tablets",
        "Personal names in the early Knossos Room of the Chariot Tablets archive (Driessen 2000; Firth 2016).",
    ),
    "kn_ap": (
        "kn_ap",
        "Knossos Ap textile women",
        "Women's names on the Knossos Ap textile personnel tablets (Baumbach 1983; Firth 2016).",
    ),
    "kn_ak": (
        "kn_ak",
        "Knossos Ak textile workshops",
        "Names and toponyms on the Knossos Ak textile workgroup tablets (Killen 1972; Firth 2016).",
    ),
    "kn_collectors": (
        "kn_collectors",
        "Knossos collectors",
        "High-status Mycenaean collector names across the Knossos livestock and textile series (Olivier 2001; Firth 2016).",
    ),
    "kn_d_dual_role": (
        "kn_d_dual_role",
        "Knossos dual-role collector-shepherds",
        "Individuals recorded in both collector and shepherd roles on Knossos D-series tablets (Civitillo 2025).",
    ),
    "py_an": (
        "py_an",
        "Pylos An personnel",
        "Names attested on the Pylos An personnel and coastal-watcher tablets (Nakassis 2013).",
    ),
    "py_cn": (
        "py_cn",
        "Pylos Cn livestock",
        "Names attested on the Pylos Cn herding and livestock tablets (Nakassis 2013).",
    ),
    "py_jn": (
        "py_jn",
        "Pylos Jn bronzesmiths",
        "Names of bronzesmiths attested on the Pylos Jn bronze-allotment tablets (Nakassis 2013).",
    ),
}

# 17 scholarship-vetted morphological registries -> (title, description)
MORPHOLOGY = {
    "aegean_to_anthroponym": (
        "Aegean -to anthroponyms",
        "Personal names ending in the Pre-Hellenic -to suffix analyzed by Jiménez Delgado (2024).",
    ),
    "aegean_ssos_sa_suffix": (
        "Aegean -ssos / -sa suffix",
        "Toponyms and names bearing the Aegean -so / -sa (-ssos / -ssa) suffix.",
    ),
    "greek_poetic_compound": (
        "Greek poetic compounds",
        "Bimorphemic Mycenaean Greek heroic and poetic compound personal names (García Ramón 2011).",
    ),
    "foreign_ethnic_immigrant": (
        "Foreign ethnics and immigrants",
        "Personal names derived from foreign ethnics or Mediterranean place names (Nikoloudis 2024).",
    ),
    "aegean_mo_series": (
        "Aegean -mo series",
        "Non-Greek personal names and toponyms built on the Aegean -mo formation.",
    ),
    "graeco_anatolian_interchange": (
        "Graeco-Anatolian interchange",
        "Names attesting bidirectional Mycenaean Greek and Anatolian contact (Merlin & Obrador-Cursach 2025; Gális 2026).",
    ),
    "aegean_to_so_alternation": (
        "Aegean -to / -so alternation",
        "Names showing the Aegean dental-sibilant (-to / -so) suffix alternation.",
    ),
    "aegean_to_toponym": (
        "Aegean -to toponyms",
        "Cretan and Aegean place names formed with the Aegean -to suffix.",
    ),
    "aegean_u_stem": (
        "Aegean -u stems",
        "Pre-Hellenic personal names in -u documented in Linear B (Jiménez Delgado 2024).",
    ),
    "aegean_ta_anthroponym": (
        "Aegean -ta anthroponyms",
        "Non-Greek personal names ending in -ta across Knossos and the mainland.",
    ),
    "la_u_to_lb_o_thematization": (
        "Linear A -u to Linear B -o thematization",
        "Linear B -o stems paired with Linear A -u stems through Mycenaean thematization.",
    ),
    "minoan_disyllabic_i_stem": (
        "Minoan disyllabic -i stems",
        "Short disyllabic names in -i concentrated in the Knossos archive (Firth 2016).",
    ),
    "pastoral_occupational_name": (
        "Pastoral occupational names",
        "Names derived from Greek herding, flock, or animal-colour vocabulary (Džukeska 2024).",
    ),
    "aegean_zo_za_suffix": (
        "Aegean -zo / -za suffix",
        "Non-Greek names exhibiting the Aegean palatalized -zo / -za suffix.",
    ),
    "aegean_daro_maro": (
        "Aegean -daro / -maro series",
        "Names built with the recurring Aegean -da-ro and -ma-ro finals.",
    ),
    "aegean_ntho_toponym": (
        "Aegean -nthos toponyms",
        "Place names formed with the classic Aegean -nthos suffix.",
    ),
    "minoan_reduplicated_name": (
        "Minoan reduplicated names",
        "Reduplicated personal names typical of the Minoan-Cretan onomastic stratum.",
    ),
}

GREEK_CERTAINTY_LABEL = {
    "unhedged": "Unhedged Greek",
    "hedged": "Hedged Greek",
    "footnote_only": "Footnote only",
    "none": "No Greek etymology",
}

TIER_LABEL = {
    "CONFIRMED": "Confirmed",
    "PROBABLE": "Probable",
    "CANDIDATE": "Candidate",
    "SPECULATIVE": "Speculative",
    "UNANALYZED": "Unanalyzed",
}

RAW_URL = re.compile(r"\s*\(?https?://[^\s)\]]+\)?")

# printed under every table of DAMOS figures on a name page
DAMOS_LICENCE = ("The figures above are DAMOS's (Database of Mycenaean at Oslo, F. Aurora, University of Oslo), under "
                 "CC BY-NC-SA 4.0, for non-commercial use.")

HOW_TO = """## A firewalled control layer

These pages list the **active intact** proper names of the Mycenaean Linear B archives—compiled from the
five-authority union of *Diccionario Micénico* (DMic I–II, 1985–1993), *Suplemento al Diccionario Micénico* (2020),
Killen's *New Documents in Mycenaean Greek* Glossary (2024), Ventris & Chadwick (1956), and `linearb.xyz`, joined to
DAMOS occurrence telemetry and Nakassis's *Individuals and Society in Mycenaean Pylos* (2013).

Linear B stays strictly firewalled from Linear A: nothing in it merges into the Linear A record, and Linear A readings
never auto-assign a Linear B name's language layer. Exact and stem-level overlaps with Linear A stay read-only on
{overlaps}, while competing etymologies stay labeled `Rival:`.

## Layers and standing

- **Language layer** is set only by an explicit handbook classification or curated adjudication. Footnote-only
  multilingual mentions in DMic stay in **Unanalyzed** until adjudicated.
- **Greek certainty** is graded into **Unhedged Greek** (unqualified handbook Greek etymology), **Hedged Greek**
  (qualified Greek proposal), **Footnote only** (mentioned only in apparatus), and **No Greek etymology** (the
  zero-Greek floor used in Knossos vs. Pylos substrate benchmarks).
- **Standing** marks the tier of the classification (`Confirmed`, `Probable`, `Candidate`, `Speculative`, or
  `Unanalyzed`).

## Ways across the record

- {kinds}: people, places, peoples (ethnonyms), gods, patronymics, ox names, and uncertain names.
- {strata}: Knossos and Pylos prosopographical slices (`Da–Dg`, `RCT`, `Ap`, `Ak`, collectors, dual-role
  collector-shepherds, `An`, `Cn`, `Jn`).
- {morphology}: 17 scholarship-vetted morphological and contact registries.
- {undeciphered}: names carrying undeciphered Linear B signs (`*18`–`*89`), heavily concentrated at Knossos.
- {map}: the Aegean archives plotted by find site and language layer.
- {ledger}: every classified or compared active intact name in one table.

## Sources and licence

No verbatim prose from closed handbooks ships here—DMic I–II, DMic Suplemento 2020, Killen 2024, Nakassis 2013,
Ventris & Chadwick 1956, and `linearb.xyz` appear strictly as structured citation pointers (work, lemma, printed page,
and analytical codes).

The pages of this section print DAMOS figures, so `wiki/linear-b-names/` as a whole is under CC BY-NC-SA 4.0, for
non-commercial use; the parts below that are ours stay available under CC BY 4.0 on their own.

- **CC BY 4.0:** onomasticon schema, comparative tags, and `di Mino` curations (`data/share-alike/linear-b/linear_b_name_etymologies.json`).
- **CC BY-NC-SA 4.0:** DAMOS occurrence counts, tablet series, administrative domains, scribal hands, and tablet
  attestations—Aurora, F. (2015), "DAMOS (Database of Mycenaean at Oslo). Annotating a fragmentarily attested
  language", *Procedia - Social and Behavioral Sciences* 198, 21–31 (University of Oslo). For non-commercial use."""


def _count(n: int, one: str, many: str | None = None) -> str:
    return f"{n:,} {one if n == 1 else many or one + 's'}"


def _clean_text(text: str) -> str:
    """Remove bare off-list URLs from notes while keeping the surrounding bibliographic reference."""
    cleaned = RAW_URL.sub("", text or "")
    cleaned = re.sub(r"\s{2,}", " ", cleaned).strip()
    return cleaned


def _format_hand(hand: str) -> str:
    """Normalize stringified DAMOS hand lists such as \"['H117', 'H132']\" into 'H117 / H132'."""
    s = str(hand).strip()
    if s.startswith("[") and s.endswith("]"):
        try:
            parsed = ast.literal_eval(s)
            if isinstance(parsed, list):
                return " / ".join(str(x).strip() for x in parsed if str(x).strip())
        except (SyntaxError, ValueError):
            pass
    return s


def _site_name(code: str) -> str:
    return SITE_NAMES.get(code, code)


def _data_file(data_folder: Path) -> Path:
    return Path(data_folder).parent / "share-alike" / "linear-b" / "linear_b_onomasticon.json"


def aff(entry: dict) -> str:
    key = str(entry.get("language_affiliation") or "unknown").lower().replace("-", "_").replace(" ", "_")
    if key not in LAYERS:
        raise ValueError(f"{entry['token']}: no Linear B names folder for affiliation {entry.get('language_affiliation')!r}")
    return key


def is_substantive(entry: dict) -> bool:
    """True when an entry carries an assigned language layer, curated etymology, compared forms, or a Linear A counterpart."""
    etym = entry.get("etymology") or {}
    return (
        aff(entry) != "unknown"
        or bool(entry.get("compared_forms"))
        or bool(entry.get("la_counterpart"))
        or bool(etym.get("primary_proposal"))
    )


def shard_of(token: str) -> str:
    """Alphabetical shard for Unanalyzed entries: 'star' for *NN openings, else first ASCII lowercase letter."""
    if token.startswith("*"):
        return "star"
    for ch in token.lower():
        if "a" <= ch <= "z":
            return ch
    return "other"


class LinearBNames:
    """Active intact Linear B onomasticon entries with paths, layers, shards, kinds, strata, and morphology."""

    def __init__(self, entries: list[dict]):
        self.entries = sorted(
            (e for e in entries if e.get("intact") is True and not e.get("suppressed_in_dmic_supl_2020")),
            key=lambda e: natural(slug(e["token"])),
        )
        self.by_token = {e["token"]: e for e in self.entries}
        self._shards: list[str] = sorted({shard_of(e["token"]) for e in self.entries if aff(e) == "unknown"})

    @property
    def unanalyzed_shards(self) -> list[str]:
        return self._shards

    def path(self, entry: dict) -> str:
        a = aff(entry)
        folder = LAYERS[a][0]
        if a == "unknown":
            return f"{ROOT}/{folder}/names/{shard_of(entry['token'])}/{slug(entry['token'])}"
        return f"{ROOT}/{folder}/names/{slug(entry['token'])}"

    def link(self, entry: dict) -> str:
        return link(self.path(entry), esc(entry["token"]))

    def of_layer(self, affiliation: str) -> list[dict]:
        return [e for e in self.entries if aff(e) == affiliation]

    def of_shard(self, shard: str) -> list[dict]:
        return [e for e in self.entries if aff(e) == "unknown" and shard_of(e["token"]) == shard]

    def of_kind(self, category: str) -> list[dict]:
        return [e for e in self.entries if category in (e.get("name_categories") or [])]

    def of_stratum(self, slice_key: str) -> list[dict]:
        return [e for e in self.entries if slice_key in (e.get("prosopographical_slices") or [])]

    def of_morphology(self, tag: str) -> list[dict]:
        return [e for e in self.entries if tag in (e.get("morphological_tags") or [])]


def load(data_folder: Path) -> LinearBNames | None:
    src = _data_file(data_folder)
    if not src.exists():
        return None
    raw = json.loads(src.read_text(encoding="utf-8"))
    if raw.get("policy") != "citations_only_no_closed_prose":
        raise ValueError(f"{src}: unexpected closed-source policy {raw.get('policy')!r}")
    manifest_path = src.with_name("MANIFEST.json")
    if manifest_path.exists():
        mf = json.loads(manifest_path.read_text(encoding="utf-8"))
        if (mf.get("policy") or {}).get("merge_into_linear_a") is not False:
            raise ValueError(f"{manifest_path}: Linear B firewall requires merge_into_linear_a == false")
    entries = raw.get("entries") or []
    return LinearBNames(entries) if entries else None


def _short_sites(sites: list[str], limit: int = 3) -> str:
    named = [_site_name(s) for s in sites]
    if len(named) <= limit:
        return ", ".join(named)
    return f"{', '.join(named[:limit])} and {len(named) - limit} more"


def _kind_phrase(entry: dict) -> str:
    cats = [c for c in (entry.get("name_categories") or []) if c in KINDS]
    if not cats:
        return "name"
    primary = KINDS[cats[0]][1]
    gender = entry.get("gender")
    if cats[0] == "personal_name" and gender in ("male", "female"):
        return f"{gender} {primary}"
    return primary


def _gloss(entry: dict) -> str:
    etym = entry.get("etymology") or {}
    if etym.get("primary_proposal"):
        return _clean_text(etym["primary_proposal"])
    cands = entry.get("greek_candidates") or []
    if cands and entry.get("greek_certainty") in ("unhedged", "hedged"):
        return ", ".join(cands[:3])
    return ""


def _page_desc(entry: dict, layer: str) -> str:
    kind = _kind_phrase(entry)
    sites = entry.get("sites") or []
    where = f" at {_short_sites(sites, 2)}" if sites else ""
    tier = TIER_LABEL.get(entry.get("confidence_tier") or "UNANALYZED", "Unanalyzed")
    g_label = GREEK_CERTAINTY_LABEL.get(entry.get("greek_certainty") or "none", "No Greek etymology")
    etym = entry.get("etymology") or {}
    proposal = _clean_text(etym.get("primary_proposal") or "")
    if proposal:
        short = proposal.split(" (", 1)[0].strip()
        if len(short) > 65:
            short = short[:62].rsplit(" ", 1)[0] + "…"
        return f"Linear B {kind}{where}: {short}. {layer}, {tier}."
    cands = entry.get("greek_candidates") or []
    if cands and entry.get("greek_certainty") in ("unhedged", "hedged"):
        return f"Linear B {kind}{where} ({g_label}: {', '.join(cands[:2])}). {layer}."
    return f"Linear B {kind}{where}. {layer}; {g_label}."


def _authorities_rows(auth: dict) -> list[list[str]]:
    rows: list[list[str]] = []
    dmic = auth.get("dmic")
    if isinstance(dmic, dict):
        vol, pg = dmic.get("volume") or "", dmic.get("page")
        ref = f"Vol. {vol}, p. {pg}" if vol and pg else (f"Vol. {vol}" if vol else (f"p. {pg}" if pg else ""))
        lemma = dmic.get("lemma") or ""
        tags = []
        if dmic.get("body_family_tags"):
            tags.append("body: " + ", ".join(dmic["body_family_tags"]))
        if dmic.get("footnote_family_tags"):
            tags.append("apparatus: " + ", ".join(dmic["footnote_family_tags"]))
        detail = "; ".join(p for p in (f"s.v. {lemma}" if lemma else "", ref, "; ".join(tags)) if p)
        rows.append(["DMic I–II", esc(detail)])
    supl = auth.get("dmic_supl_2020")
    if isinstance(supl, dict):
        parts = []
        if supl.get("lemma"):
            parts.append(f"s.v. {supl['lemma']}")
        if supl.get("page"):
            parts.append(f"p. {supl['page']}")
        if supl.get("action"):
            parts.append(str(supl["action"]).replace("_", " "))
        if supl.get("is_rewrite"):
            parts.append("Nueva redacción")
        if supl.get("body_family_tags"):
            parts.append("body: " + ", ".join(supl["body_family_tags"]))
        if supl.get("footnote_family_tags"):
            parts.append("apparatus: " + ", ".join(supl["footnote_family_tags"]))
        rows.append(["DMic Supl. 2020", esc("; ".join(parts))])
    k24 = auth.get("killen_2024")
    if isinstance(k24, dict) and k24.get("page"):
        rows.append(["Killen 2024", esc(f"Glossary, p. {k24['page']}")])
    nak = auth.get("nakassis_2013")
    if isinstance(nak, dict):
        parts = []
        if nak.get("entry_number"):
            parts.append(f"#{nak['entry_number']}")
        if nak.get("page"):
            parts.append(f"p. {nak['page']}")
        if nak.get("certainty_grade"):
            parts.append(str(nak["certainty_grade"]))
        rows.append(["Nakassis 2013", esc(", ".join(parts))])
    vc = auth.get("vc1956")
    if isinstance(vc, dict):
        parts = []
        if vc.get("page_printed"):
            parts.append(f"p. {vc['page_printed']}")
        if vc.get("section"):
            parts.append(re.sub(r"\s*[—–]\s*", "—", str(vc["section"])))
        rows.append(["Ventris & Chadwick 1956", esc(", ".join(parts))])
    lbx = auth.get("linearb_xyz")
    if isinstance(lbx, dict):
        # the works linearb.xyz cites for the name; its agreement_status is a curation code, not a citation
        src_labels = lbx.get("source_labels")
        if isinstance(src_labels, dict) and src_labels:
            rows.append(["linearb.xyz", esc(", ".join(sorted(str(k) for k in src_labels)))])
        elif lbx.get("agreement_status"):
            rows.append(["linearb.xyz", "listed"])
    lit = [x for x in (auth.get("literature") or []) if x]
    if lit:
        rows.append(["Literature", esc("; ".join(lit))])
    return rows


def name_page(lb: LinearBNames, entry: dict) -> tuple[str, str]:
    a = aff(entry)
    folder, layer = LAYERS[a]
    cats = [c for c in (entry.get("name_categories") or []) if c in KINDS]
    tier_raw = entry.get("confidence_tier") or "UNANALYZED"
    tier = TIER_LABEL.get(tier_raw, tier_raw)
    g_cert = entry.get("greek_certainty") or "none"
    g_label = GREEK_CERTAINTY_LABEL.get(g_cert, g_cert)
    etym = entry.get("etymology") or {}
    token = entry["token"]
    glyph = entry.get("unicode") or ""
    substantive = is_substantive(entry)

    fields = {
        "title": token,
        "desc": _page_desc(entry, layer),
        "tags": ["linear-b-names", folder, *[c.replace("_", "-") for c in cats]],
        "kind": "lb_name",
        "form": token,
        "language_affiliation": a,
        "confidence_tier": tier_raw,
        "greek_certainty": g_cert,
        "substantive": substantive,
        "sites": entry.get("sites") or [],
    }

    body: list[str] = []
    proposal = _clean_text(etym.get("primary_proposal") or "")
    meaning = _clean_text(etym.get("meaning") or "")
    if proposal:
        lead = f"**{esc(proposal)}**"
        if meaning and meaning.lower() not in proposal.lower():
            lead += f" · {esc(meaning)}"
        if glyph:
            lead += f" · `{glyph}`"
        body += [lead, ""]
    else:
        cands = entry.get("greek_candidates") or []
        cand_part = f" ({g_label}: {esc(', '.join(cands[:4]))})" if cands and g_cert in ("unhedged", "hedged") else f" ({g_label})"
        body += [f"{esc(_kind_phrase(entry).capitalize())}{cand_part}" + (f" · `{glyph}`" if glyph else "") + ".", ""]

    kind_links = ", ".join(link(f"{GUIDE}/kinds/{KINDS[c][0]}", KINDS[c][1].capitalize()) for c in cats) or "Name"
    rows: list[list[str]] = [["Kind", kind_links]]
    if entry.get("gender"):
        rows.append(["Gender", esc(str(entry["gender"]).capitalize())])
    if glyph:
        rows.append(["Linear B script", f"`{glyph}`"])
    rows.append(["Language layer", link(f"{ROOT}/{folder}/_index", layer)])
    rows.append(["Standing", esc(tier)])
    rows.append(["Greek certainty", esc(g_label)])
    if entry.get("greek_candidates"):
        rows.append(["Greek candidates", esc(", ".join(entry["greek_candidates"][:8]))])
    if entry.get("consonantal_skeleton"):
        skel = str(entry["consonantal_skeleton"]).replace("`", "'").replace("|", "\\|")
        rows.append(["Consonantal skeleton", f"`{skel}`"])
    if etym.get("root"):
        rows.append(["Root or stratum", esc(_clean_text(etym["root"]))])
    if entry.get("prosopographical_slices"):
        s_links = [
            link(f"{GUIDE}/strata/{STRATA[s][0]}", STRATA[s][1]) if s in STRATA else esc(s)
            for s in entry["prosopographical_slices"]
        ]
        rows.append(["Strata", ", ".join(s_links)])
    if entry.get("morphological_tags"):
        m_links = [
            link(f"{GUIDE}/morphology/{slug(t)}", MORPHOLOGY[t][0]) if t in MORPHOLOGY else esc(t)
            for t in entry["morphological_tags"]
        ]
        rows.append(["Morphology", ", ".join(m_links)])
    if entry.get("undeciphered_signs"):
        u_str = ", ".join(entry["undeciphered_signs"])
        rows.append(["Undeciphered signs", f"{esc(u_str)} ({link(f'{GUIDE}/undeciphered_signs', 'all undeciphered-sign names')})"])
    body += table(["Field", "Value"], rows) + [""]

    notes = _clean_text(etym.get("notes") or "")
    if notes:
        body += ["## Note", "", paragraphs(notes), ""]

    rivals = [_clean_text(r) for r in (etym.get("rivals") or []) if _clean_text(r)]
    if rivals:
        body += ["## Rival readings", ""] + [f"- {esc(r)}" for r in rivals] + [""]

    compared = entry.get("compared_forms") or []
    if compared:
        c_rows = []
        for c in compared:
            note_text = _clean_text(c.get("note") or "")
            pr = c.get("project_reading")
            if isinstance(pr, dict) and pr.get("reading"):
                pr_meta = ", ".join(p for p in (pr.get("confidence"), pr.get("type")) if p)
                pr_head = f"Project reading ({pr_meta}): {pr['reading']}" if pr_meta else f"Project reading: {pr['reading']}"
                if pr.get("meaning"):
                    pr_head += f"—{_clean_text(pr['meaning'])}"
                if pr.get("source"):
                    pr_head += f" ({_clean_text(pr['source'])})"
                note_text = f"{note_text} {pr_head}".strip() if note_text else pr_head
            c_rows.append([
                esc(c.get("language") or ""),
                esc(c.get("form") or ""),
                esc(c.get("status") or ""),
                esc(_clean_text(c.get("source") or "")),
                esc(_clean_text(c.get("attribution") or "")),
                esc(note_text),
            ])
        body += ["## Compared forms", ""] + table(["Language", "Form", "Status", "Source", "Attribution", "Note"], c_rows) + [""]

    la = entry.get("la_counterpart")
    if isinstance(la, dict) and la.get("la_token"):
        la_rows = [
            ["Linear A token", esc(la["la_token"])],
            ["Match type", esc(str(la.get("match_type") or "").replace("_", " "))],
            ["Linear A type", esc(str(la.get("la_type") or "").replace("_", " "))],
            ["Linear A affiliation", esc(str(la.get("la_affiliation") or "").lower())],
        ]
        if la.get("la_sites"):
            la_rows.append(["Linear A sites", esc(", ".join(la["la_sites"]))])
        body += [
            "## Linear A counterpart",
            "",
            f"Read-only cross-link ({link(f'{GUIDE}/linear_a_overlaps', 'all Linear A overlaps')}). Linear A readings never auto-assign Linear B language affiliation.",
            "",
        ] + table(["Field", "Value"], la_rows) + [""]

    nak = (entry.get("authority_citations") or {}).get("nakassis_2013")
    if isinstance(nak, dict):
        n_rows: list[list[str]] = []
        if nak.get("entry_number"):
            n_rows.append(["Entry", esc(f"#{nak['entry_number']} (p. {nak.get('page') or ''})")])
        if nak.get("greek_rendering"):
            n_rows.append(["Greek rendering", esc(nak["greek_rendering"])])
        if nak.get("certainty_grade"):
            n_rows.append(["Certainty grade", esc(nak["certainty_grade"])])
        di = nak.get("distinct_individuals")
        if isinstance(di, dict):
            parts = [f"{k}: {v}" for k, v in di.items() if v is not None]
            if parts:
                n_rows.append(["Distinct individuals", esc(", ".join(parts))])
        if nak.get("roles"):
            n_rows.append(["Roles", esc(", ".join(r.replace("_", " ") for r in nak["roles"]))])
        if nak.get("places"):
            n_rows.append(["Places", esc(", ".join(nak["places"]))])
        if nak.get("provinces"):
            n_rows.append(["Provinces", esc(", ".join(nak["provinces"]))])
        if n_rows:
            body += ["## Pylos prosopography (Nakassis 2013)", ""] + table(["Field", "Value"], n_rows) + [""]

    # DAMOS attestations (CC BY-NC-SA 4.0)
    sites = entry.get("sites") or []
    site_counts = entry.get("site_counts") or {}
    site_display = ", ".join(
        f"{_site_name(s)} ({site_counts[s]})" if s in site_counts else _site_name(s) for s in sites
    ) or "none recorded"
    attest = entry.get("attestations") or []
    shown_att = attest[:20]
    att_text = ", ".join(shown_att) + (f" and {len(attest) - len(shown_att)} more" if len(attest) > len(shown_att) else "")
    att_rows: list[list[str]] = [
        ["Occurrences", f"{entry.get('frequency', 0)} ({entry.get('source_verified_count', 0)} DAMOS/PTT3 verified)"],
        ["Sites", esc(site_display)],
    ]
    if entry.get("tablet_series"):
        att_rows.append(["Tablet series", esc(", ".join(entry["tablet_series"]))])
    if entry.get("administrative_domains"):
        att_rows.append(["Administrative domains", esc(", ".join(d.replace("_", " ") for d in entry["administrative_domains"]))])
    hands = [_format_hand(h) for h in (entry.get("scribal_hands") or []) if _format_hand(h)]
    if hands:
        att_rows.append(["Scribal hands", esc(", ".join(dict.fromkeys(hands)))])
    if att_text:
        att_rows.append(["Tablets", esc(att_text)])
    body += ["## Attestations (DAMOS)", ""] + table(["Field", "Value"], att_rows) + ["", DAMOS_LICENCE, ""]

    auth_rows = _authorities_rows(entry.get("authority_citations") or {})
    if auth_rows:
        body += ["## Authorities", ""] + table(["Work", "Citation"], auth_rows) + [""]

    return _page(lb.path(entry), fields, body)


def _guide_page(name: str, title: str, desc: str, tag: str, body: list[str], folder: str = GUIDE) -> tuple[str, str]:
    return _page(f"{folder}/{name}", {"title": title, "desc": desc, "tags": ["linear-b-names", tag], "kind": "lb_guide"}, body)


def how_to() -> tuple[str, str]:
    body = HOW_TO.format(
        kinds=link(f"{GUIDE}/kinds/_index", "Kinds of name"),
        strata=link(f"{GUIDE}/strata/_index", "Prosopographical strata"),
        morphology=link(f"{GUIDE}/morphology/_index", "Morphological registries"),
        undeciphered=link(f"{GUIDE}/undeciphered_signs", "Names with undeciphered signs"),
        overlaps=link(f"{GUIDE}/linear_a_overlaps", "Linear A overlaps"),
        map=link(f"{GUIDE}/map", "Aegean by find site"),
        ledger=link(f"{GUIDE}/ledger", "Classified ledger"),
    ).split("\n")
    return _guide_page(
        "how_to",
        "How to read a Linear B name page",
        "What the language layers, Greek certainty grades, strata, firewall, and dual licence mean in Linear B Names.",
        "guide",
        body,
    )


def ledger_page(lb: LinearBNames) -> tuple[str, str]:
    mine = [e for e in lb.entries if is_substantive(e)]
    rows = [
        [
            lb.link(e),
            esc(_gloss(e)),
            link(f"{ROOT}/{LAYERS[aff(e)][0]}/_index", LAYERS[aff(e)][1]),
            esc(", ".join(KINDS[c][1] for c in (e.get("name_categories") or []) if c in KINDS)),
            esc(TIER_LABEL.get(e.get("confidence_tier") or "UNANALYZED", "Unanalyzed")),
            esc(", ".join(e.get("sites") or [])),
        ]
        for e in mine
    ]
    intro = (
        f"Every active intact Linear B name carrying a language-layer assignment, curated etymology, source-level "
        f"comparison, or read-only Linear A counterpart ({_count(len(mine), 'name')}). The remaining "
        f"{_count(len(lb.entries) - len(mine), 'unanalyzed name')} stand alphabetically under "
        f"{link(f'{ROOT}/unanalyzed/names/_index', 'Unanalyzed names')}."
    )
    return _guide_page(
        "ledger",
        "Classified ledger",
        "Every classified or compared Linear B name in one table: proposal, layer, kind, standing, and sites.",
        "ledger",
        [intro, "", *table(["Name", "Proposal or Greek comparison", "Layer", "Kind", "Standing", "Sites"], rows)],
    )


def kind_pages(lb: LinearBNames) -> list[tuple[str, str]]:
    out = []
    for cat, (name, one, many, title) in KINDS.items():
        mine = lb.of_kind(cat)
        if not mine:
            continue
        layers = Counter(aff(e) for e in mine)
        sites = Counter(s for e in mine for s in (e.get("sites") or []))
        summary = [
            f"{_count(len(mine), one, many)} across the active intact Linear B onomasticon.",
            "",
            *table(
                ["Field", "Value"],
                [
                    ["Count", f"{len(mine):,}"],
                    ["Layers", ", ".join(f"{LAYERS[a][1]} {c:,}" for a, c in layers.most_common())],
                    ["Chief sites", ", ".join(f"{_site_name(s)} {c:,}" for s, c in sites.most_common(6))],
                ],
            ),
            "",
        ]
        # For large personal_name (2,143), list all substantive names in the table and point to Unanalyzed shards
        if len(mine) > 600:
            shown = [e for e in mine if is_substantive(e)]
            summary += [
                f"## Classified and compared {many} ({len(shown):,})",
                "",
                (f"The remaining {len(mine) - len(shown):,} unanalyzed {many} are browsable alphabetically under "
                 f"{link(f'{ROOT}/unanalyzed/names/_index', 'Unanalyzed names')}."),
                "",
            ]
        else:
            shown = mine
            summary += [f"## All {many}", ""]
        rows = [
            [
                lb.link(e),
                esc(_gloss(e)),
                link(f"{ROOT}/{LAYERS[aff(e)][0]}/_index", LAYERS[aff(e)][1]),
                esc(GREEK_CERTAINTY_LABEL.get(e.get("greek_certainty") or "none", "")),
                esc(", ".join(e.get("sites") or [])),
            ]
            for e in shown
        ]
        summary += table(["Name", "Proposal or Greek comparison", "Layer", "Greek certainty", "Sites"], rows)
        out.append(
            _guide_page(
                name,
                f"Linear B {title.lower()}",
                f"Active intact Linear B {many} filed across every language layer and Mycenaean archive.",
                "kind",
                summary,
                f"{GUIDE}/kinds",
            )
        )
    return out


def strata_pages(lb: LinearBNames) -> list[tuple[str, str]]:
    out = []
    for key, (name, title, desc) in STRATA.items():
        mine = lb.of_stratum(key)
        if not mine:
            continue
        cert = Counter(e.get("greek_certainty") or "none" for e in mine)
        layers = Counter(aff(e) for e in mine)
        zero_greek = cert["none"]
        no_body = cert["none"] + cert["footnote_only"]
        meta_rows = [
            ["Names", f"{len(mine):,}"],
            ["Zero-Greek floor (`none`)", f"{zero_greek:,} ({100.0 * zero_greek / len(mine):.1f}%)"],
            ["Without body Greek (`none` + footnote)", f"{no_body:,} ({100.0 * no_body / len(mine):.1f}%)"],
            ["Layers", ", ".join(f"{LAYERS[a][1]} {c:,}" for a, c in layers.most_common())],
        ]
        rows = [
            [
                lb.link(e),
                esc(_gloss(e)),
                link(f"{ROOT}/{LAYERS[aff(e)][0]}/_index", LAYERS[aff(e)][1]),
                esc(GREEK_CERTAINTY_LABEL.get(e.get("greek_certainty") or "none", "")),
                str(e.get("frequency", 0)),
            ]
            for e in mine
        ]
        body = [
            desc,
            "",
            *table(["Metric", "Value"], meta_rows),
            "",
            "## Names in this stratum",
            "",
            *table(["Name", "Proposal or Greek comparison", "Layer", "Greek certainty", "Freq"], rows),
        ]
        out.append(_guide_page(name, title, desc, "stratum", body, f"{GUIDE}/strata"))
    return out


def morphology_pages(lb: LinearBNames) -> list[tuple[str, str]]:
    out = []
    for tag, (title, desc) in MORPHOLOGY.items():
        mine = lb.of_morphology(tag)
        if not mine:
            continue
        rows = [
            [
                lb.link(e),
                esc(_gloss(e)),
                link(f"{ROOT}/{LAYERS[aff(e)][0]}/_index", LAYERS[aff(e)][1]),
                esc(", ".join(e.get("sites") or [])),
                esc(GREEK_CERTAINTY_LABEL.get(e.get("greek_certainty") or "none", "")),
            ]
            for e in mine
        ]
        body = [
            f"{desc} ({_count(len(mine), 'active intact name')}).",
            "",
            *table(["Name", "Proposal or Greek comparison", "Layer", "Sites", "Greek certainty"], rows),
        ]
        out.append(_guide_page(slug(tag), title, desc, "morphology", body, f"{GUIDE}/morphology"))
    return out


def overlaps_page(lb: LinearBNames) -> tuple[str, str]:
    mine = [e for e in lb.entries if isinstance(e.get("la_counterpart"), dict) and e["la_counterpart"].get("la_token")]
    rows = [
        [
            lb.link(e),
            esc(e["la_counterpart"]["la_token"]),
            esc(str(e["la_counterpart"].get("match_type") or "").replace("_", " ")),
            link(f"{ROOT}/{LAYERS[aff(e)][0]}/_index", LAYERS[aff(e)][1]),
            esc(str(e["la_counterpart"].get("la_affiliation") or "").lower()),
            esc(", ".join(e.get("sites") or [])),
        ]
        for e in mine
    ]
    body = [
        (f"All {_count(len(mine), 'active intact Linear B name')} sharing an exact or stem-level form with the Linear A "
         "record. Cross-links are strictly read-only: Linear A readings never auto-assign Linear B language layers."),
        "",
        *table(["Linear B", "Linear A counterpart", "Match", "Linear B layer", "Linear A layer", "Linear B sites"], rows),
    ]
    return _guide_page(
        "linear_a_overlaps",
        "Linear A overlaps",
        "Active intact Linear B names with a read-only exact or stem-level counterpart in Linear A.",
        "overlaps",
        body,
    )


def undeciphered_page(lb: LinearBNames) -> tuple[str, str]:
    mine = [e for e in lb.entries if e.get("undeciphered_signs")]
    kn_count = sum(1 for e in mine if "KN" in (e.get("sites") or []))
    pct = 100.0 * kn_count / len(mine) if mine else 0.0
    rows = [
        [
            lb.link(e),
            esc(", ".join(e["undeciphered_signs"])),
            link(f"{ROOT}/{LAYERS[aff(e)][0]}/_index", LAYERS[aff(e)][1]),
            esc(", ".join(KINDS[c][1] for c in (e.get("name_categories") or []) if c in KINDS)),
            esc(", ".join(e.get("sites") or [])),
        ]
        for e in mine
    ]
    body = [
        (f"Active intact Linear B names containing undeciphered signs (`*18`–`*89`): {_count(len(mine), 'name')}, "
         f"with {kn_count} ({pct:.1f}%) attested at Knossos (compare Judson 2020 on Knossos's concentration of "
         "undeciphered signs in proper names)."),
        "",
        *table(["Name", "Undeciphered signs", "Layer", "Kind", "Sites"], rows),
    ]
    return _guide_page(
        "undeciphered_signs",
        "Names with undeciphered signs",
        "Active intact Linear B names carrying undeciphered syllabograms (*18 to *89), concentrated at Knossos.",
        "undeciphered",
        body,
    )


def pages(data_folder: Path) -> dict[str, str]:
    lb = load(data_folder)
    if not lb or not lb.entries:
        return {}
    from . import linear_b_map
    return collect([
        *(name_page(lb, e) for e in lb.entries),
        how_to(),
        ledger_page(lb),
        *kind_pages(lb),
        *strata_pages(lb),
        *morphology_pages(lb),
        overlaps_page(lb),
        undeciphered_page(lb),
        linear_b_map.page(lb),
    ])


def assets(data_folder: Path) -> dict[str, str]:
    lb = load(data_folder)
    if not lb or not lb.entries:
        return {}
    from . import linear_b_map
    return {f"{GUIDE}/{linear_b_map.IMAGE}": linear_b_map.svg(lb)}


def descs(data_folder: Path) -> dict[str, str]:
    """Folder -> desc for Linear B Names indexes (no counts, written once)."""
    lb = load(data_folder)
    if not lb or not lb.entries:
        return {}
    out = {
        ROOT: (
            "Firewalled control layer of Mycenaean Linear B proper names (people, places, peoples, gods, patronymics, "
            "ox names, and uncertain names), filed by language layer with prosopographical strata and comparative guides."
        ),
        GUIDE: (
            "Guide to the Linear B onomasticon: how to read a page, Aegean find-site map, kinds, strata, morphology, "
            "Linear A overlaps, and classified ledger."
        ),
        f"{GUIDE}/kinds": "Linear B people, places, peoples, gods, patronymics, ox names, and uncertain names across every language layer.",
        f"{GUIDE}/strata": "Knossos and Pylos prosopographical slices (Da–Dg, RCT, Ap, Ak, collectors, dual-role, An, Cn, Jn).",
        f"{GUIDE}/morphology": "Vetted morphological and Graeco-Anatolian contact registries across the Linear B onomasticon.",
    }
    for a, (folder, layer) in LAYERS.items():
        if not lb.of_layer(a):
            continue
        out[f"{ROOT}/{folder}"] = LAYER_NOTE[a]
        out[f"{ROOT}/{folder}/names"] = f"Active intact {layer} Linear B names, one page each."
        if a == "unknown":
            for sh in lb.unanalyzed_shards:
                label = "an undeciphered sign (*NN)" if sh == "star" else f"the letter {sh.upper()}"
                out[f"{ROOT}/{folder}/names/{sh}"] = f"Unanalyzed active intact Linear B names opening with {label}."
    return dict(sorted(out.items()))


def titles(data_folder: Path) -> dict[str, str]:
    lb = load(data_folder)
    if not lb or not lb.entries:
        return {}
    out = {
        ROOT: "Linear B Names",
        GUIDE: "Guide",
        f"{GUIDE}/kinds": "Kinds of name",
        f"{GUIDE}/strata": "Prosopographical strata",
        f"{GUIDE}/morphology": "Morphological registries",
    }
    for a, (folder, layer) in LAYERS.items():
        if not lb.of_layer(a):
            continue
        out[f"{ROOT}/{folder}"] = layer
        out[f"{ROOT}/{folder}/names"] = f"{layer} names"
        if a == "unknown":
            for sh in lb.unanalyzed_shards:
                out[f"{ROOT}/{folder}/names/{sh}"] = "*NN" if sh == "star" else sh.upper()
    return dict(sorted(out.items()))


def _top_sites(entries: list[dict], top: int = 4) -> str:
    c = Counter(s for e in entries for s in (e.get("sites") or []))
    return esc(", ".join(f"{_site_name(s)} {n:,}" for s, n in c.most_common(top)))


def _layer_summary(lb: LinearBNames, affiliation: str) -> str:
    mine = lb.of_layer(affiliation)
    cats = Counter(c for e in mine for c in (e.get("name_categories") or []) if c in KINDS)
    cert = Counter(e.get("greek_certainty") or "none" for e in mine)
    tiers = Counter(TIER_LABEL.get(e.get("confidence_tier") or "UNANALYZED", "Unanalyzed") for e in mine)
    la_count = sum(1 for e in mine if e.get("la_counterpart"))
    comp_count = sum(1 for e in mine if e.get("compared_forms"))
    rows = [
        ["Active intact names", f"{len(mine):,}"],
        ["Kinds", ", ".join(f"{KINDS[k][2 if c != 1 else 1]} {c:,}" for k, c in cats.most_common())],
        ["Greek certainty", esc(", ".join(f"{GREEK_CERTAINTY_LABEL.get(k, k)} {v:,}" for k, v in cert.most_common()))],
        ["Standing", esc(", ".join(f"{k} {v:,}" for k, v in tiers.most_common()))],
        ["Chief sites", _top_sites(mine, 5)],
    ]
    if comp_count:
        rows.append(["With compared forms", f"{comp_count:,}"])
    if la_count:
        rows.append(["With Linear A counterpart", f"{la_count:,}"])
    return "\n".join(table(["Field", "Value"], rows))


def summaries(data_folder: Path) -> dict[str, str]:
    lb = load(data_folder)
    if not lb or not lb.entries:
        return {}
    cats = Counter(c for e in lb.entries for c in (e.get("name_categories") or []) if c in KINDS)
    layers = [(a, folder, layer, lb.of_layer(a)) for a, (folder, layer) in LAYERS.items() if lb.of_layer(a)]
    kn_pns = [e for e in lb.entries if "personal_name" in (e.get("name_categories") or []) and "KN" in (e.get("sites") or [])]
    py_pns = [e for e in lb.entries if "personal_name" in (e.get("name_categories") or []) and "PY" in (e.get("sites") or [])]
    kn_zero = sum(1 for e in kn_pns if e.get("greek_certainty") == "none")
    py_zero = sum(1 for e in py_pns if e.get("greek_certainty") == "none")
    kn_pct = 100.0 * kn_zero / len(kn_pns) if kn_pns else 0.0
    py_pct = 100.0 * py_zero / len(py_pns) if py_pns else 0.0
    ratio = (kn_pct / py_pct) if py_pct else 0.0

    site_count = len({s for e in lb.entries for s in (e.get("sites") or [])})
    mapped_count = sum(1 for e in lb.entries if e.get("sites"))
    siteless_count = len(lb.entries) - mapped_count
    intro = (
        f"The Mycenaean Linear B archives attest {_count(len(lb.entries), 'active intact name')} "
        f"({mapped_count:,} localized across {_count(site_count, 'site')}, plus {siteless_count:,} handbook entries "
        f"without DAMOS site assignments); Knossos personal names show a {kn_pct:.1f}% zero-Greek floor vs. "
        f"{py_pct:.1f}% at Pylos—a {ratio:.2f}× substrate ratio. Compiled as a firewalled control layer from the "
        "five-authority union (DMic I–II, DMic Suplemento 2020, Killen 2024, Ventris & Chadwick 1956, `linearb.xyz`), "
        "DAMOS telemetry (CC BY-NC-SA 4.0), Nakassis (2013) Pylos prosopography, and the corrected Pylos readings of "
        "*The Palace of Nestor* IV (Bennett et al. 2025), with Linear A readings strictly quarantined."
    )
    by_layer = table(
        ["Layer", "Names", "Compared", "LA overlap", "Chief sites"],
        [
            [
                link(f"{ROOT}/{folder}/_index", layer),
                f"{len(mine):,}",
                f"{sum(1 for e in mine if e.get('compared_forms')):,}",
                f"{sum(1 for e in mine if e.get('la_counterpart')):,}",
                _top_sites(mine, 3),
            ]
            for _, folder, layer, mine in layers
        ],
    )
    by_kind = table(
        ["Kind", "Names", "Layers"],
        [
            [
                link(f"{GUIDE}/kinds/{name}", title),
                f"{cats[k]:,}",
                ", ".join(
                    f"{LAYERS[a][1]} {c:,}"
                    for a, c in Counter(aff(e) for e in lb.entries if k in (e.get("name_categories") or [])).most_common()
                ),
            ]
            for k, (name, _, _, title) in KINDS.items()
            if cats[k]
        ],
    )
    start = (
        f"Start with the {link(f'{GUIDE}/_index', 'Guide')}: {link(f'{GUIDE}/how_to', 'how to read a page')}, "
        f"the {link(f'{GUIDE}/map', 'Aegean map by find site')}, {link(f'{GUIDE}/kinds/_index', 'kinds of name')}, "
        f"{link(f'{GUIDE}/strata/_index', 'prosopographical strata')}, {link(f'{GUIDE}/morphology/_index', 'morphological registries')}, "
        f"{link(f'{GUIDE}/linear_a_overlaps', 'Linear A overlaps')}, {link(f'{GUIDE}/undeciphered_signs', 'undeciphered signs')}, "
        f"and the {link(f'{GUIDE}/ledger', 'classified ledger')}."
    )
    out = {ROOT: "\n".join([intro, "", *by_layer, "", *by_kind, "", start])}
    for a, folder, _, _ in layers:
        out[f"{ROOT}/{folder}"] = _layer_summary(lb, a)
    return out
