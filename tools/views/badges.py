"""The README's badges as SVG files in `assets/badges/`, and the README block that shows them.

    python -m tools.views.badges --data DIR [--check | --write | --print] [--backups DIR]
    uv run --with fonttools python -m tools.views.badges --glyphs [--check | --write] [--backups DIR]

Each count is read from `stats.json` in the data folder, the one stored copy of the headline counts; the Cretan
Hieroglyphic lexicon, which stats.json does not carry, is counted in its own file. Every letter, digit and sign is an
outlined path from `assets/badges/glyphs.json`, so GitHub, which shows a repository SVG as an image with no font to
hand, draws each badge as written. The badges in README order carry the signs of the libation formula on IO Za 2,
A-TA-I-*301-WA-JA · JA-DI-KI-TU, one each, with the word divider before the first sign of a word after the first.

`--check`, the default, writes nothing and exits 1 naming each stale file and the command that rewrites them.
`--write` copies each file it replaces or removes into `--backups` (by default `tools.paths.BACKUPS`, outside the
repository), then writes the badges and the README block. `--print` prints the badges as JSON and touches no file.
`--glyphs` checks or rewrites the glyph table from the fonts in `assets/fonts/`; it alone needs fontTools. Input that
cannot be read (a file missing or not JSON, a key missing, a count that is not a whole number, a character with no
glyph) stops with exit 2, naming the file or the cause.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
import unicodedata
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    __package__ = "tools.views"

from ..core.safe_write import backup_file, write_atomic
from ..paths import BACKUPS, REPO, NotInCheckout, require

BADGES = REPO / "assets" / "badges"
FONTS = REPO / "assets" / "fonts"
README = REPO / "README.md"
GLYPHS = "glyphs.json"
SRC = "assets/badges"  # the badges' folder as the README names it
CH_LEXICON = Path("cretan-hieroglyphic") / "cretan_hieroglyphic_lexicon.json"
BEGIN, END = "<!-- BEGIN kaphtor:badges -->", "<!-- END kaphtor:badges -->"

H = 20                 # badge height, px
PAD, GAP = 4.0, 4.0    # inside each field at both ends; between the sign and the label
SIGN_BOX = 11.0        # each sign is scaled to fit an 11 px square
DIVIDER = 3.2          # the room the word divider takes before a sign
UNIT_GAP = 3.0         # between a count and its unit
UPPER, LOWER, DIGITS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ", "abcdefghijklmnopqrstuvwxyz", "0123456789"
# The three runs of text, by role: font file, pixel size, tracking (px), and the characters the glyph table holds.
# Labels are capitals in JetBrains Mono Medium, like the banner's eyebrow; a monospace keeps every count tabular.
RUNS = {
    "label": ("JetBrainsMono-Medium.ttf", 9.0, 0.3, " -" + UPPER),
    "value": ("JetBrainsMono-SemiBold.ttf", 10.5, 0.0, " ,-./" + DIGITS + UPPER + LOWER),
    "unit": ("JetBrainsMono-Medium.ttf", 8.5, 0.0, " " + LOWER),
}
SIGN_FONT = "NotoSansLinearA-Regular.ttf"
CAP = 0.73  # JetBrains Mono's cap height as a share of the pixel size: a run is centred on it

# The banner's ground and lamp light, and the fired clay of the tablets.
CARBON = "#0b0a08"        # the label field, the banner's ground
LABEL_EDGE = "#29231c"    # its 1 px edge, so it keeps its shape on GitHub's dark page
TABLET = "#3a3229"        # the value field of a count
TABLET_UNLIT = "#221d18"  # the value field of a fixed badge (licences, DOI)
LAMP = "#f7ebd1"          # a lit sign and a count
GLOW = "#f2b55e"          # the lit sign's halo, saffron
STONE = "#b5a993"         # label text and the divider
UNLIT_SIGN = "#a8987c"
UNIT = "#c9bba1"          # the unit after a count
FIXED = "#cbbfa8"         # the text of a fixed badge
LAMP_FILTER = (f'<filter id="lamp" x="-60%" y="-60%" width="220%" height="220%" color-interpolation-filters="sRGB">'
               f'<feGaussianBlur in="SourceAlpha" stdDeviation="1.15" result="b"/><feFlood flood-color="{GLOW}" '
               f'flood-opacity=".8"/><feComposite in2="b" operator="in" result="g"/><feMerge><feMergeNode in="g"/>'
               f'<feMergeNode in="SourceGraphic"/></feMerge></filter>')

# IO Za 2 line 1 (GORILA V 18-19) as Linear A sign names, word by word; GORILA restores ME and U-NA-KA-NA from the
# formula. Badge n carries sign n.
FORMULA = (
    ("AB008", "AB059", "AB028", "A301", "AB054", "AB057"),  # A-TA-I-*301-WA-JA
    ("AB057", "AB007", "AB067", "AB069"),                   # JA-DI-KI-TU
    ("AB057", "AB031", "AB031", "AB060", "AB013"),          # JA-SA-SA-RA-[ME]
    ("AB010", "AB006", "AB077", "AB006", "AB041"),          # [U-NA-KA-NA]-SI
    ("AB028", "AB039", "AB006", "AB080"),                   # I-PI-NA-MA
)


@dataclass(frozen=True)
class Spec:
    """A badge as the manifest names it: a count read from the counts by a dotted key, or fixed text."""
    key: str             # the file, assets/badges/<key>.svg
    label: str           # as the alt text gives it; the badge prints it in capitals
    href: str            # where the README links it
    count: str = ""      # dotted key into the counts
    text: str = ""       # fixed text, for a badge the gate does not count
    unit: str = ""       # printed after the count
    alt_unit: str = ""   # said after the count in the alt text and the <title>


MANIFEST = (
    Spec("corpus", "corpus", "wiki/linear-a/inscriptions/_index.md", count="corpus.records", unit="records",
         alt_unit="records"),
    Spec("translations", "translations", "wiki/linear-a/inscriptions/_index.md", count="translations.complete"),
    Spec("lexicon", "lexicon", "wiki/linear-a/words/_index.md", count="lexicon.entries", alt_unit="entries"),
    Spec("names", "names", "wiki/linear-a/words/_index.md", count="names"),
    Spec("semitic-roots", "Semitic roots", "wiki/semitic-roots/_index.md", count="semitic_roots"),
    Spec("sign-values", "sign values", "wiki/linear-a/signs/_index.md", count="sign_values.total"),
    Spec("ch-lexicon", "CH lexicon", "wiki/aegean/cretan-hieroglyphic/lexicon_index.md",
         count="cretan_hieroglyphic.lexicon", alt_unit="entries"),
    Spec("code", "code", "LICENSE", text="Apache-2.0"),
    Spec("data", "data", "LICENSE-CC-BY-4.0", text="CC BY 4.0"),
    Spec("doi", "DOI", "https://doi.org/10.5281/zenodo.24375016", text="10.5281/zenodo.24375016"),
)
GATE_BEFORE = 7  # GitHub's own gate badge opens the second row, before the eighth badge
GATE = ('<a href="https://github.com/plasma-ai/kaphtor/actions/workflows/gate.yml"><img alt="gate" '
        'src="https://github.com/plasma-ai/kaphtor/actions/workflows/gate.yml/badge.svg"></a>')


@dataclass(frozen=True)
class Badge:
    key: str
    label: str
    href: str
    value: str     # as printed: "1,719", "Apache-2.0"
    unit: str
    alt: str       # the accessible name: the README alt, the <title> and the aria-label
    lit: bool      # a count the gate keeps current, lit; fixed text, unlit
    sign: str      # the Linear A sign name it carries
    divider: bool  # whether the word divider stands before its sign


class MissingGlyph(ValueError):
    """A character or sign the glyph table does not hold."""


class NeedsFontTools(RuntimeError):
    """--glyphs was asked for without fontTools."""


def num(v: float) -> str:
    """A coordinate as the badges write it: two decimals at most, no trailing zeros."""
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def attr(text: str) -> str:
    return escape(text, {'"': "&quot;"})


def signs() -> list[tuple[str, bool]]:
    """The formula's signs in order, each with whether the divider stands before it."""
    return [(sign, w > 0 and i == 0) for w, word in enumerate(FORMULA) for i, sign in enumerate(word)]


def counts(data: Path) -> dict[str, Any]:
    """The counts the badges read: stats.json in the data folder `data`, with the Cretan Hieroglyphic lexicon's
    entries added as cretan_hieroglyphic.lexicon."""
    stats = json.loads(require(data / "stats.json", "stats.json").read_text(encoding="utf-8"))
    ch = json.loads(require(data / CH_LEXICON, CH_LEXICON.name).read_text(encoding="utf-8"))["entries"]
    return {**stats, "cretan_hieroglyphic": {"lexicon": len(ch)}}


def lookup(values: dict[str, Any], dotted: str) -> int:
    """The whole number at the dotted key; KeyError when a key is missing, ValueError when it is not a count."""
    value: Any = values
    for part in dotted.split("."):
        value = value[part]
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError(f"{dotted} is {value!r}, not a count")
    return value


def badges(values: dict[str, Any], manifest: tuple[Spec, ...] = MANIFEST) -> list[Badge]:
    """The manifest's badges with their values read from `values`, each carrying its sign of the formula."""
    order = signs()
    if len(manifest) > len(order):
        raise ValueError(f"{len(manifest)} badges but {len(order)} signs in the formula: extend FORMULA")
    out = []
    for spec, (sign, divider) in zip(manifest, order):
        value = f"{lookup(values, spec.count):,}" if spec.count else spec.text
        alt = f"{spec.label}: {value}" + (f" {spec.alt_unit}" if spec.alt_unit else "")
        out.append(Badge(spec.key, spec.label, spec.href, value, spec.unit, alt, bool(spec.count), sign, divider))
    return out


def edge(key: str, right: float) -> list[tuple[float, float]]:
    """The broken right edge of a tablet: five points whose insets come from sha256(key), the same on every run and
    different on every badge."""
    h = hashlib.sha256(key.encode()).digest()
    ys = (0, 3 + h[0] % 3, 8 + h[1] % 4, 13 + h[2] % 3, H)
    return [(right - 0.4 - (h[3 + i] % 24) / 10, y) for i, y in enumerate(ys)]


class Canvas:
    """One badge: each glyph outlined once in <defs> and placed with <use>."""

    def __init__(self, glyphs: dict[str, Any]) -> None:
        self.glyphs = glyphs
        self.defs: dict[str, str] = {}
        self.filters: list[str] = []
        self.body: list[str] = []

    def glyph(self, role: str, ch: str) -> tuple[float, str]:
        try:
            advance, d = self.glyphs["runs"][role]["glyphs"][ch]
        except KeyError:
            raise MissingGlyph(f"{GLYPHS} has no {role} glyph for {ch!r}: add it to RUNS and rewrite the table with "
                               "--glyphs --write") from None
        return advance, d

    def sign(self, code: str) -> dict[str, Any]:
        try:
            return self.glyphs["signs"][code]
        except KeyError:
            raise MissingGlyph(f"{GLYPHS} has no sign {code}: rewrite the table with --glyphs --write") from None

    def width(self, role: str, text: str) -> float:
        if not text:
            return 0.0
        return sum(self.glyph(role, ch)[0] for ch in text) + RUNS[role][2] * (len(text) - 1)

    def text(self, role: str, text: str, x: float, mid: float, fill: str) -> None:
        """Set `text` from x, centred on the line `mid` by its cap height."""
        uses = []
        for ch in text:
            advance, d = self.glyph(role, ch)
            if d:
                gid = f"{role[0]}{ord(ch):x}"
                self.defs.setdefault(gid, d)
                uses.append(f'<use href="#{gid}" x="{num(x)}"/>')
            x += advance + RUNS[role][2]
        if uses:
            baseline = mid + CAP * RUNS[role][1] / 2
            self.body.append(f'<g fill="{fill}" transform="translate(0 {num(baseline)})">{"".join(uses)}</g>')

    def svg(self, alt: str, width: int) -> str:
        defs = "".join(self.filters) + "".join(f'<path id="{k}" d="{d}"/>' for k, d in self.defs.items())
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{H}" viewBox="0 0 {width} {H}" '
                f'role="img" aria-label="{attr(alt)}"><title>{escape(alt)}</title><defs>{defs}</defs>'
                f'{"".join(self.body)}</svg>\n')


def draw(b: Badge, glyphs: dict[str, Any]) -> tuple[str, int]:
    """The SVG of one badge and its width: the banner's black ground on the left with the badge's sign, lit for a
    count, and a fired-clay tablet on the right, its far edge broken."""
    c = Canvas(glyphs)
    label = b.label.upper()
    lw, nw, uw = c.width("label", label), c.width("value", b.value), c.width("unit", b.unit)
    s = c.sign(b.sign)
    x = PAD + (DIVIDER if b.divider else 0)
    seam = math.ceil(x + s["w"] + GAP + lw + PAD)
    value_x = seam + PAD + 0.5
    width = math.ceil(value_x + nw + (UNIT_GAP + uw if uw else 0) + PAD + 2.5)
    c.body.append(f'<path fill="{CARBON}" stroke="{LABEL_EDGE}" d="M3 .5H{seam}V19.5H3Q.5 19.5 .5 17V3Q.5 .5 3 .5Z"/>')
    points = [(seam, 0), *edge(b.key, width), (seam, H)]
    c.body.append(f'<path fill="{TABLET if b.lit else TABLET_UNLIT}" d="M'
                  + "L".join(f"{num(px)} {num(py)}" for px, py in points) + 'Z"/>')
    if b.lit:
        c.filters.append(LAMP_FILTER)
    if b.divider:
        c.body.append(f'<circle cx="{num(PAD + 0.9)}" cy="10" r=".85" fill="{STONE}"/>')
    glow = ' filter="url(#lamp)"' if b.lit else ""
    c.body.append(f'<path fill="{LAMP if b.lit else UNLIT_SIGN}"{glow} transform="translate({num(x - s["x"])} '
                  f'{num(H / 2 + s["h"] / 2 + s["y"])})" d="{s["d"]}"/>')
    c.text("label", label, x + s["w"] + GAP, H / 2, STONE)
    c.text("value", b.value, value_x, H / 2, LAMP if b.lit else FIXED)
    if b.unit:
        c.text("unit", b.unit, value_x + nw + UNIT_GAP, H / 2, UNIT)
    return c.svg(b.alt, width), width


def block(made: list[Badge]) -> str:
    """The README lines between the markers: the badges in order, GitHub's gate badge opening the second row."""
    lines = []
    for i, b in enumerate(made):
        if i == GATE_BEFORE:
            lines += ["  <br>", f"  {GATE}"]
        lines.append(f'  <a href="{attr(b.href)}"><img alt="{attr(b.alt)}" src="{SRC}/{b.key}.svg"></a>')
    return "\n".join(lines)


def splice(readme: str, inner: str) -> str:
    """The README with the lines between its badge markers replaced by `inner`; ValueError unless each marker stands
    once, BEGIN first."""
    if readme.count(BEGIN) != 1 or readme.count(END) != 1 or readme.index(BEGIN) > readme.index(END):
        raise ValueError(f"README.md: needs one {BEGIN} and, after it, one {END}")
    head, rest = readme.split(BEGIN)
    return f"{head}{BEGIN}\n{inner}\n{END}{rest.split(END)[1]}"


def files(data: Path, folder: Path, readme: Path) -> tuple[dict[Path, str], list[tuple[Badge, int]]]:
    """Every file the badges write, with its text, and each badge with its width."""
    glyphs = json.loads(require(folder / GLYPHS, GLYPHS).read_text(encoding="utf-8"))
    made = badges(counts(data))
    drawn = [(b, *draw(b, glyphs)) for b in made]
    out = {folder / f"{b.key}.svg": text for b, text, _ in drawn}
    out[readme] = splice(require(readme, readme.name).read_text(encoding="utf-8"), block(made))
    return out, [(b, width) for b, _, width in drawn]


def glyph_table(fonts: Path) -> dict[str, Any]:
    """The glyph table from the fonts in `fonts`: each run's characters with their advance and outline in pixels
    (y down, baseline at 0), and each sign of the formula scaled to fit SIGN_BOX with its box."""
    try:
        from fontTools.pens.boundsPen import BoundsPen
        from fontTools.pens.svgPathPen import SVGPathPen
        from fontTools.pens.transformPen import TransformPen
        from fontTools.ttLib import TTFont
    except ImportError:
        raise NeedsFontTools("--glyphs needs fontTools: uv run --with fonttools python -m tools.views.badges "
                             "--glyphs") from None

    def outline(glyphset: Any, name: str, scale: float) -> str:
        pen = SVGPathPen(glyphset, ntos=num)
        glyphset[name].draw(TransformPen(pen, (scale, 0, 0, -scale, 0, 0)))
        return pen.getCommands()

    runs = {}
    for role, (file, px, _, chars) in RUNS.items():
        font = TTFont(require(fonts / file, file))
        glyphset, cmap = font.getGlyphSet(), font.getBestCmap()
        scale = px / font["head"].unitsPerEm
        runs[role] = {"font": file, "px": px, "glyphs": {
            ch: [round(font["hmtx"][cmap[ord(ch)]][0] * scale, 4), outline(glyphset, cmap[ord(ch)], scale)]
            for ch in chars}}
    font = TTFont(require(fonts / SIGN_FONT, SIGN_FONT))
    glyphset, cmap = font.getGlyphSet(), font.getBestCmap()
    table_signs = {}
    for code in dict.fromkeys(sign for sign, _ in signs()):
        name = cmap[ord(unicodedata.lookup(f"LINEAR A SIGN {code}"))]
        pen = BoundsPen(glyphset)
        glyphset[name].draw(pen)
        xmin, ymin, xmax, ymax = pen.bounds
        scale = min(SIGN_BOX / (ymax - ymin), SIGN_BOX / (xmax - xmin))
        table_signs[code] = {"d": outline(glyphset, name, scale), "w": round((xmax - xmin) * scale, 3),
                             "h": round((ymax - ymin) * scale, 3), "x": round(xmin * scale, 3),
                             "y": round(ymin * scale, 3)}
    return {"description": "Outlines for the README badges (tools/views/badges.py), from the fonts in assets/fonts/ "
                           "under the SIL Open Font License 1.1. Rewrite with --glyphs --write.",
            "runs": runs, "signs": table_signs}


def fix_command(data: Path) -> str:
    """The command that rewrites the badges from the data folder `data` (resolved), named from the repository root."""
    folder = data.relative_to(REPO) if data.is_relative_to(REPO) else data
    return f"python -m tools.views.badges --data {folder} --write"


def shown(path: Path) -> str:
    return str(path.relative_to(REPO)) if path.is_relative_to(REPO) else str(path)


def main(argv: list[str] | None = None) -> int:
    """Exit 0 when the badges are current or rewritten, 1 when one is stale, and 2, printing `stopped: <file or
    cause>`, when the input cannot be read."""
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--data", type=Path, help="the folder holding the Linear A data files")
    parser.add_argument("--glyphs", action="store_true", help="check or rewrite the glyph table (needs fontTools)")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="report only; the default")
    mode.add_argument("--write", action="store_true", help="rewrite what is stale")
    mode.add_argument("--print", action="store_true", help="print the badges as JSON and touch no file")
    parser.add_argument("--badges", type=Path, default=BADGES, help="the badges' folder (default: assets/badges)")
    parser.add_argument("--readme", type=Path, default=README, help="the README (default: README.md)")
    parser.add_argument("--fonts", type=Path, default=FONTS, help="the fonts' folder, for --glyphs")
    parser.add_argument("--backups", type=Path, default=BACKUPS, help="where --write copies a file first")
    args = parser.parse_args(argv)
    if not args.glyphs and args.data is None:
        parser.error("--data is required")

    try:
        if args.glyphs:
            target = args.badges / GLYPHS
            fresh = {target: json.dumps(glyph_table(args.fonts), ensure_ascii=False, indent=1) + "\n"}
            made: list[tuple[Badge, int]] = []
            fix = "uv run --with fonttools python -m tools.views.badges --glyphs --write"
        else:
            data = args.data.resolve()
            fresh, made = files(data, args.badges, args.readme)
            fix = fix_command(data)
    except (NotInCheckout, NeedsFontTools) as e:
        return _stopped(str(e))
    except json.JSONDecodeError as e:  # a ValueError, so caught first
        return _stopped(f"a file is not JSON: {e}")
    except KeyError as e:
        return _stopped(f"a key the badges read is missing: {e}")
    except ValueError as e:
        return _stopped(str(e))

    if args.print:
        if args.glyphs:
            sys.stdout.write(next(iter(fresh.values())))
        else:
            row = sum(w for _, w in made[:GATE_BEFORE]) + 4 * (GATE_BEFORE - 1)
            listed = [{"key": b.key, "alt": b.alt, "width": w, "sign": b.sign, "divider": b.divider} for b, w in made]
            sys.stdout.write(json.dumps({"badges": listed, "first_row_px": row}, ensure_ascii=False, indent=2) + "\n")
        return 0
    stale = [p for p, text in fresh.items() if not p.is_file() or p.read_text(encoding="utf-8") != text]
    extra = [] if args.glyphs else sorted(p for p in args.badges.glob("*.svg") if p not in fresh)
    if not stale and not extra:
        print("badges: current")
        return 0
    names = [shown(p) for p in stale] + [f"{shown(p)} (not in the manifest)" for p in extra]
    if not args.write:
        print(f"badges: stale: {', '.join(names)}; rewrite with {fix}")
        return 1
    for path in stale:
        if path.exists():
            backup_file(path, args.backups)
        path.parent.mkdir(parents=True, exist_ok=True)
        write_atomic(path, fresh[path])
    for path in extra:
        backup_file(path, args.backups)
        path.unlink()
    print(f"badges: rewrote {', '.join(names)}; the old files are in {args.backups}")
    return 0


def _stopped(message: str) -> int:
    print(f"stopped: {message}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
