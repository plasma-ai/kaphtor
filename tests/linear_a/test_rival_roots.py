"""The rival-language root files hold keys and citations only, and give the competitor null (A15) the key spaces the
exported data was checked against: every entry keyed, key for key and entry number for entry number, and no field
beyond the form, the key and its citations. Each file's content is pinned whole, so any change to a form, a Sources
string or a Category fails here and must be made, with its reason, together with the new digest. Nothing here writes.
"""
import hashlib
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from tools.core import competitors

# key-space sizes and key -> entry-number digests of the export, equal to the private files' under names=False
# Hurrian 95 -> 94 (A23): the shared name categories add "ethnic", which takes out 89 Ḫurri
# Hurrian 94 -> 192 (129 -> 247 entries): +118 deduplicated open ORACC xhu lexical roots (#948-#1065) from
# data/share-alike/oracc-hurro-urartian/ (dcclt, aemw/amarna, aemw/ugarit; CC BY-SA 3.0)
# Hurrian 192 -> 184 (247 -> 228 entries): Laroche 1980 and Richter 2012 read by page; 19 rows out (12 duplicates
# of a row kept, 7 words in neither glossary), 1066 ewerni in and ORACC 963 everni out (one word); 11 keys of forms
# neither glossary gives for the row's sense leave, and pukl(u)-, pašš- and ušḫuni bring theirs
KEYS = {"luwian": 1441, "egyptian": 3011, "hurrian": 184, "hattic": 232}
DIGEST = {"luwian": "78731e68e654ed1e", "egyptian": "97a284651f89ab08", "hurrian": "d36e687d738bf564",
          "hattic": "e5011491095bb99e"}
# sha256 of each file as exported (first 16 hex digits)
FILE_SHA = {"luwian": "dfcd439570329a58", "egyptian": "ac231e1a4b6e939a", "hurrian": "6a62810be8df85da",
            "hattic": "b698b5c8184e7c9e"}
FIELDS = {
    "luwian": {"Number", "Proto-Luwian", "Consonantal_Root", "Analogue_Labels"},
    "egyptian": {"Number", "Middle_Egyptian", "Consonantal_Root", "Sources"},
    "hurrian": {"Number", "Hurrian", "Consonantal_Root", "Category", "Sources"},
    "hattic": {"Number", "Hattic", "Consonantal_Root", "Category", "Sources"},
}
SPECS = {s.name: s for s in competitors.COMPETITORS}
MISSING = [s.file for s in competitors.COMPETITORS if not (competitors.DATA_DIR / s.file).exists()]
pytestmark = [pytest.mark.data,
              pytest.mark.skipif(bool(MISSING), reason=f"{', '.join(MISSING)} not in this checkout")]


def rows(spec):
    return json.loads((competitors.DATA_DIR / spec.file).read_text(encoding="utf-8"))


def digest(space):
    pairs = sorted(["-".join(k), sorted(v)] for k, v in space.keys.items())
    return hashlib.sha256(json.dumps(pairs, ensure_ascii=False).encode()).hexdigest()[:16]


@pytest.mark.parametrize("name", sorted(KEYS))
def test_the_key_space_is_the_exported_one(name):
    space = competitors.load(SPECS[name], data_dir=competitors.DATA_DIR)
    assert len(space.keys) == KEYS[name]
    assert digest(space) == DIGEST[name]
    assert not space.dropped, space.dropped          # every entry gives a key


@pytest.mark.parametrize("name", sorted(KEYS))
def test_the_file_is_the_exported_one(name):
    data = (competitors.DATA_DIR / SPECS[name].file).read_bytes()
    assert hashlib.sha256(data).hexdigest()[:16] == FILE_SHA[name]


@pytest.mark.parametrize("name", sorted(KEYS))
def test_every_entry_has_exactly_the_shipped_fields(name):
    for e in rows(SPECS[name]):
        assert set(e) == FIELDS[name], (e["Number"], set(e) ^ FIELDS[name])


@pytest.mark.parametrize("name", sorted(KEYS))
def test_every_entry_says_where_it_is_cited(name):
    field = "Analogue_Labels" if name == "luwian" else "Sources"
    for e in rows(SPECS[name]):
        assert e[field], e["Number"]
