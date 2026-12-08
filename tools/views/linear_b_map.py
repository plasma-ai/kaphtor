"""The Linear B names section's map of the Aegean: `guide/aegean.svg`, plotting every active Mycenaean archive by
find site with proportional layer-coloured rings, and `guide/map`, the page that shows it with the site table and
Knossos vs. Pylos zero-Greek substrate comparison.

Coastline: Natural Earth, 1:50m land (public domain), clipped cleanly to the Aegean frame in `aegean_coast.json`.
Site positions: Pleiades / excavation coordinates. A site the map does not know stops the build.
"""
from __future__ import annotations

import json
import math
from collections import Counter, defaultdict
from pathlib import Path

from .linear_b_names import GUIDE, LAYERS, SITE_NAMES, LinearBNames, aff
from .markdown import escape as esc
from .markdown import table
from .render import _page

COAST = Path(__file__).with_name("aegean_coast.json")
IMAGE = "aegean.svg"

# Site code -> (latitude, longitude)
SITES = {
    "KN": (35.298, 25.163),   # Knossos
    "PY": (37.028, 21.695),   # Pylos (Ano Englianos)
    "TH": (38.321, 23.318),   # Thebes
    "MY": (37.731, 22.756),   # Mycenae
    "TI": (37.599, 22.800),   # Tiryns
    "KH": (35.516, 24.019),   # Khania
    "MI": (37.651, 22.842),   # Midea
    "EL": (38.041, 23.537),   # Eleusis
    "MA": (35.293, 25.492),   # Malia
    "IK": (36.996, 21.766),   # Iklaina
    "VOL": (39.361, 22.942),  # Volos (Dimini / Iolkos)
    "HV": (36.997, 22.469),   # Hagios Vasileios (Laconia)
    "ARM": (35.308, 24.462),  # Armenoi
}

COLORS = {
    "mycenaean_greek": "#89afd6",
    "pre_greek_minoan": "#e8e4dc",
    "anatolian": "#b499c1",
    "cypriot": "#d5a77b",
    "semitic": "#87bfab",
    "egyptian": "#d69897",
    "hurrian": "#aebf92",
    "unknown": "#6c6d75",
}

W, H, PAD, TOP, BOTTOM = 900, 620, 28, 30, 56
LON0, LON1, LAT0, LAT1 = 20.6, 26.8, 34.7, 39.9
COS_MID = math.cos(math.radians(37.3))
SCALE_X = (W - 2 * PAD) / ((LON1 - LON0) * COS_MID)
SCALE_Y = (H - TOP - BOTTOM) / (LAT1 - LAT0)
SCALE = min(SCALE_X, SCALE_Y)
OX = (W - (LON1 - LON0) * COS_MID * SCALE) / 2
OY = TOP + (H - TOP - BOTTOM - (LAT1 - LAT0) * SCALE) / 2


def xy(lat: float, lon: float) -> tuple[float, float]:
    return OX + (lon - LON0) * COS_MID * SCALE, OY + (LAT1 - lat) * SCALE


def by_site(lb: LinearBNames) -> dict[str, list[dict]]:
    """Site code -> active intact names attested there; ValueError for a site missing coordinates."""
    at: dict[str, list[dict]] = defaultdict(list)
    for e in lb.entries:
        for code in dict.fromkeys(e.get("sites") or []):
            at[code].append(e)
    unknown = sorted(set(at) - set(SITES))
    if unknown:
        noun = "site" if len(unknown) == 1 else "sites"
        raise ValueError(f"no place on the Aegean map for Linear B {noun}: {', '.join(unknown)}")
    return dict(at)


def _donut_arcs(cx: float, cy: float, r: float, counts: list[tuple[str, int]]) -> list[str]:
    """Proportional filled pie slices for a site's language layers."""
    total = sum(v for _, v in counts)
    if total <= 0:
        return []
    nonzero = [(k, v) for k, v in counts if v > 0]
    if len(nonzero) == 1:
        return [f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{COLORS[nonzero[0][0]]}" stroke="#0f1012" stroke-width="1"/>']
    out = []
    angle = -math.pi / 2
    for key, val in nonzero:
        sweep = 2 * math.pi * (val / total)
        x0, y0 = cx + r * math.cos(angle), cy + r * math.sin(angle)
        x1, y1 = cx + r * math.cos(angle + sweep), cy + r * math.sin(angle + sweep)
        large = 1 if sweep > math.pi else 0
        out.append(
            f'<path d="M {cx:.1f},{cy:.1f} L {x0:.1f},{y0:.1f} A {r:.1f},{r:.1f} 0 {large},1 {x1:.1f},{y1:.1f} Z" '
            f'fill="{COLORS[key]}" stroke="#0f1012" stroke-width="0.7"/>'
        )
        angle += sweep
    return out


def _site_nodes(at: dict[str, list[dict]]) -> list[dict]:
    """Each site with its true map position and a gently parted display centre so nearby sites never collide."""
    out = []
    for code in sorted(at, key=lambda c: (-len(at[c]), c)):
        sx, sy = xy(*SITES[code])
        n = len(at[code])
        # Area proportional to sqrt(n) for readable scaling from n=1 (r=4.5) to n=1,262 (r=32)
        r = max(4.5, min(34.0, 2.2 + 0.85 * math.sqrt(n)))
        out.append({"code": code, "name": SITE_NAMES.get(code, code), "entries": at[code], "sx": sx, "sy": sy, "x": sx, "y": sy, "r": r})
    for _ in range(250):
        for i, a in enumerate(out):
            for b in out[i + 1:]:
                dx, dy = b["x"] - a["x"], b["y"] - a["y"]
                d = math.hypot(dx, dy) or 0.01
                overlap = a["r"] + b["r"] + 8 - d
                if overlap > 0:
                    share = b["r"] ** 2 / (a["r"] ** 2 + b["r"] ** 2)
                    a["x"] -= dx / d * overlap * 0.5 * share
                    a["y"] -= dy / d * overlap * 0.5 * share
                    b["x"] += dx / d * overlap * 0.5 * (1 - share)
                    b["y"] += dy / d * overlap * 0.5 * (1 - share)
        for c in out:
            c["x"] += (c["sx"] - c["x"]) * 0.04
            c["y"] += (c["sy"] - c["y"]) * 0.04
            c["x"] = min(W - PAD - c["r"], max(PAD + c["r"], c["x"]))
            c["y"] = min(H - BOTTOM - c["r"], max(TOP + c["r"], c["y"]))
    return out


# Hand-tuned label offsets (dx, dy, anchor) for clean legibility on the 13 sites
LABEL_HINT = {
    "KN": (0, -1, "middle"),
    "PY": (-1, 0, "end"),
    "TH": (1, -0.5, "start"),
    "MY": (-1, -0.6, "end"),
    "TI": (1, 0.7, "start"),
    "MI": (1, -0.2, "start"),
    "KH": (-1, -0.5, "end"),
    "EL": (1, 0.3, "start"),
    "MA": (1, 0.2, "start"),
    "IK": (1, 0.6, "start"),
    "VOL": (1, 0.2, "start"),
    "HV": (1, 0.3, "start"),
    "ARM": (0, 1, "middle"),
}


def svg(lb: LinearBNames) -> str:
    """Dark-ground SVG map of Mycenaean Linear B archives, sized by active intact names and sliced by language layer."""
    at = by_site(lb)
    nodes = _site_nodes(at)
    order = list(COLORS)
    out = [
        (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
         'font-family="Inter, ui-sans-serif, system-ui, sans-serif">'),
        "<title>Active intact Linear B names across Mycenaean archives, by language layer</title>",
        f'<rect width="{W}" height="{H}" rx="8" fill="#0f1012"/>',
        ('<defs><clipPath id="frame">'
         f'<rect x="{OX:.1f}" y="{OY:.1f}" width="{(LON1 - LON0) * COS_MID * SCALE:.1f}" '
         f'height="{(LAT1 - LAT0) * SCALE:.1f}" rx="4"/></clipPath></defs>'),
        '<g clip-path="url(#frame)">',
    ]
    for ring in json.loads(COAST.read_text(encoding="utf-8")):
        points = " ".join(f"{x:.1f},{y:.1f}" for x, y in (xy(lat, lon) for lon, lat in ring))
        out.append(
            f'<polygon points="{points}" fill="#ffffff" fill-opacity="0.05" stroke="#ffffff" '
            'stroke-opacity="0.34" stroke-width="1" stroke-linejoin="round"/>'
        )
    for label, lat, lon in (("Aegean Sea", 37.25, 25.25), ("Sea of Crete", 36.12, 24.85), ("Ionian Sea", 36.60, 21.15)):
        x, y = xy(lat, lon)
        out.append(
            f'<text x="{x:.0f}" y="{y:.0f}" fill="#ffffff" fill-opacity="0.24" font-size="13" '
            f'font-style="italic" letter-spacing="2" text-anchor="middle">{label}</text>'
        )
    out.append("</g>")

    # Leader lines first (behind pie circles)
    for c in nodes:
        if math.hypot(c["x"] - c["sx"], c["y"] - c["sy"]) > 3:
            out.append(
                f'<line x1="{c["sx"]:.1f}" y1="{c["sy"]:.1f}" x2="{c["x"]:.1f}" y2="{c["y"]:.1f}" '
                'stroke="#ffffff" stroke-opacity="0.35" stroke-width="0.9"/>'
            )

    # Layer-sliced site circles
    for c in nodes:
        layer_counts = Counter(aff(e) for e in c["entries"])
        slices = [(k, layer_counts[k]) for k in order if layer_counts[k]]
        out += _donut_arcs(c["x"], c["y"], c["r"], slices)

    # True-site pins above pie circles so displaced neighbors (MA, IK) remain visible
    for c in nodes:
        if math.hypot(c["x"] - c["sx"], c["y"] - c["sy"]) > 3:
            out.append(
                f'<circle cx="{c["sx"]:.1f}" cy="{c["sy"]:.1f}" r="2.3" fill="#0f1012" stroke="#ffffff" '
                'stroke-opacity="0.85" stroke-width="1.1"/>'
            )

    # Labels for archives with >= 4 names (major & regional centers)
    for c in nodes:
        n = len(c["entries"])
        if n < 4:
            continue
        big = n >= 100
        size = 14.5 if big else 12.0
        hx, hy, anchor = LABEL_HINT.get(c["code"], (1, 0, "start"))
        gap = c["r"] + 7
        lx = c["x"] + hx * gap
        ly = c["y"] + (hy * gap if hy != 0 else size * 0.35)
        if hy > 0:
            ly += size * 0.75
        out.append(
            f'<text x="{lx:.1f}" y="{ly:.1f}" fill="#ffffff" fill-opacity="{0.94 if big else 0.72}" '
            'stroke="#0f1012" stroke-width="3.2" stroke-opacity="0.9" paint-order="stroke" '
            f'stroke-linejoin="round" font-size="{size}" font-weight="{500 if big else 400}" '
            f'text-anchor="{anchor}">{esc(c["name"])} <tspan fill-opacity="0.58">{n:,}</tspan></text>'
        )

    # Legend along the bottom, wrapping cleanly to a second row if needed
    totals = Counter(aff(e) for e in lb.entries)
    items = [(key, f"{LAYERS[key][1]} {totals[key]:,}") for key in order if totals[key]]
    widths = [24 + 7.0 * len(label) for _, label in items]
    rows_legend: list[list[tuple[str, str, float]]] = [[]]
    cur_w = 0.0
    for (key, label), w in zip(items, widths):
        if rows_legend[-1] and cur_w + w > W - 2 * PAD:
            rows_legend.append([])
            cur_w = 0.0
        rows_legend[-1].append((key, label, w))
        cur_w += w
    start_y = H - 16 - (len(rows_legend) - 1) * 18
    for row_idx, row_items in enumerate(rows_legend):
        x = float(PAD)
        y = start_y + row_idx * 18
        for key, label, w in row_items:
            out.append(f'<circle cx="{x + 4:.1f}" cy="{y - 4}" r="4.0" fill="{COLORS[key]}"/>')
            out.append(f'<text x="{x + 13:.1f}" y="{y}" fill="#ffffff" fill-opacity="0.82" font-size="11.5">{esc(label)}</text>')
            x += w
    return "\n".join([*out, "</svg>", ""])


def page(lb: LinearBNames) -> tuple[str, str]:
    at = by_site(lb)
    ordered = sorted(at, key=lambda c: (-len(at[c]), c))
    mapped = sum(1 for e in lb.entries if e.get("sites"))
    siteless = len(lb.entries) - mapped
    rows = []
    for code in ordered:
        mine = at[code]
        layers = Counter(LAYERS[aff(e)][1] for e in mine)
        pns = [e for e in mine if "personal_name" in (e.get("name_categories") or [])]
        pn_zero = sum(1 for e in pns if e.get("greek_certainty") == "none")
        zero_str = f"{pn_zero:,}/{len(pns):,} ({100.0 * pn_zero / len(pns):.1f}%)" if pns else "—"
        shown = sorted(
            mine,
            key=lambda e: (-(e.get("site_counts") or {}).get(code, 0), -e.get("frequency", 0), e["token"]),
        )[:5]
        more = len(mine) - len(shown)
        rows.append([
            esc(f"{SITE_NAMES.get(code, code)} ({code})"),
            f"{len(mine):,}",
            esc(zero_str),
            esc(", ".join(f"{layer} {k:,}" for layer, k in layers.most_common(3))),
            ", ".join(lb.link(e) for e in shown) + (f" and {more:,} more" if more > 0 else ""),
        ])

    body = [
        (f"Each archive disc is sized by its active intact names and sliced by language layer ({mapped:,} localized "
         f"names across {len(ordered)} sites; {siteless:,} additional active intact handbook entries carry no DAMOS "
         "site assignment). Archives with fewer than four names appear as unlabeled discs on the map and in full in "
         "the table below."),
        "",
        f"![Active intact Linear B names plotted across Mycenaean archives by language layer]({IMAGE})",
        "",
        "## Archives",
        "",
        *table(["Site", "Active intact names", "PN zero-Greek floor", "Leading layers", "Most attested at site"], rows),
        "",
        "## Sources",
        "",
        ("Coastline: Natural Earth, 1:50m land (public domain). Site coordinates: Pleiades and excavation reports. "
         "Name distributions: `data/share-alike/linear-b/linear_b_onomasticon.json` (DAMOS telemetry CC BY-NC-SA 4.0, "
         "Aurora 2015; schema and curations CC BY 4.0, di Mino)."),
        "",
    ]
    fields = {
        "title": "The Aegean by find site",
        "desc": (
            f"Map of {len(ordered)} Mycenaean Linear B archives ({mapped:,} localized active intact names), "
            "coloured by language layer with Cretan and mainland zero-Greek baselines."
        ),
        "tags": ["linear-b-names", "guide", "map"],
        "kind": "lb_guide",
    }
    return _page(f"{GUIDE}/map", fields, body)
