"""The language identification suite reads all twelve shipped reference inputs from the checkout.

Guards the default paths (`LSJ`, `LSJ_GLOSSES`, `DIODORUS`, `LATIN`, `LINEAR_B`, `EUPT`, `OSHB`, `TLHDIG`,
`ORACC_DIR` Akkadian/Sumerian, `SUMERIAN_LEX`, `BA_SEMITIC_LEX`, and `ORACC_LEVANT_NAMES`/`KASSITE_NAMES`): each names
a shipped file, the readers return the locked counts, and the Greek speller is found without a path outside the
repository.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
KERNEL = REPO / "models/language-id-kernel"
sys.path.insert(0, str(KERNEL))
sys.path.insert(0, str(KERNEL / "render"))

import auto_anchors_j
import c_align
import c_render
import c_texts
import lid
import onomastics_h


def test_defaults_name_shipped_files():
    for path in (
        lid.LSJ,
        lid.DIODORUS,
        lid.LATIN,
        c_texts.LINEAR_B,
        c_texts.EUPT,
        c_texts.OSHB,
        c_texts.TLHDIG,
        lid.ORACC_DIR / "oracc_akkadian.jsonl",
        lid.ORACC_DIR / "oracc_sumerian.jsonl",
        auto_anchors_j.LSJ_GLOSSES,
        auto_anchors_j.SUMERIAN_LEX,
        auto_anchors_j.BA_SEMITIC_LEX,
        auto_anchors_j.HURRO_URARTIAN_LEX,
        auto_anchors_j.STURTEVANT_LEX,
        auto_anchors_j.TLHDIG_LEMMAS,
        auto_anchors_j.IECOR_ANATOLIAN,
        auto_anchors_j.ANATOLIAN_EMOTIONS,
        auto_anchors_j.WIKTIONARY_EGYPTIAN,
        onomastics_h.ORACC_LEVANT_NAMES,
        onomastics_h.KASSITE_NAMES,
    ):
        assert path.is_file(), path
        assert REPO in path.resolve().parents, f"{path} is outside the repository"


def test_diodorus_and_eupt_reader_counts():
    _, dio_stats = lid.diodorus_docs(lid.sign_keys())
    assert dio_stats == {"documents": 2465, "words": 81026, "left_out": 40531}
    ug = lid.segment_docs("ugaritic")
    assert len(ug) == 23
    assert sum(sum(w is not None for w in ws) for _, ws in ug) == 1618


def test_tlhdig_and_oracc_reader_counts():
    expected = {
        "hittite": (17631, 207306),
        "luwian": (140, 1054),
        "hurrian": (723, 9868),
        "hattic": (331, 2823),
        "akkadian_bo": (900, 15776),
        "akkadian": (1417, 72536),
        "sumerian": (1851, 7313),
    }
    for lang, (n_docs, n_clean) in expected.items():
        docs = lid.segment_docs(lang)
        assert len(docs) == n_docs, lang
        assert sum(sum(w is not None for w in ws) for _, ws in docs) == n_clean, lang


def test_kernel_j_and_h_shipped_lexica_and_names():
    with open(auto_anchors_j.LSJ_GLOSSES, encoding="utf-8") as fh:
        assert sum(1 for _ in fh) == 101410
    with open(auto_anchors_j.SUMERIAN_LEX, encoding="utf-8") as fh:
        assert sum(1 for _ in fh) == 3589
    with open(auto_anchors_j.BA_SEMITIC_LEX, encoding="utf-8") as fh:
        ba_rows = [json.loads(line) for line in fh]
    assert len(ba_rows) == 3984
    assert (
        hashlib.sha256(auto_anchors_j.BA_SEMITIC_LEX.read_bytes()).hexdigest()
        == "2e8ab55869a0adcd4291411e66e4317b97705253fe540b4d6fa50ca4e5a6e3e2"
    )
    assert all(
        not (r["language"] == "Akkadian" and "h" in r["normalized"].lower())
        and "(" not in r["normalized"]
        and "’" not in r["normalized"]
        and "'" not in r["normalized"]
        and r["meaning"] != "(meaning unknown)"
        for r in ba_rows
    )
    six_family_pins = (
        (
            auto_anchors_j.HURRO_URARTIAN_LEX,
            1029,
            "ebf76f45e4c33d0435f1d87e5a436e68f4dd6237ba4a3599b965230553cc6400",
        ),
        (
            auto_anchors_j.STURTEVANT_LEX,
            1516,
            "1239926a4f82409a2b4cf776e85224dfceab2dacf9ed02f741c9a4f6f9c8ed43",
        ),
        (
            auto_anchors_j.TLHDIG_LEMMAS,
            9367,
            "e16a552505cb01ab4c312397cf61eb0586e8b2eb3dcf66a1c17bd0e9af6e218f",
        ),
        (
            auto_anchors_j.IECOR_ANATOLIAN,
            216,
            "1798ac7f92552f8ff8b7b6da0d00f97e1f6018704489a150cf1a6c8888a789f2",
        ),
        (
            auto_anchors_j.ANATOLIAN_EMOTIONS,
            72,
            "0942af24376911485369fc9b765875c78110e014dda49076fa71a828b979ccfa",
        ),
        (
            auto_anchors_j.WIKTIONARY_EGYPTIAN,
            5459,
            "dda0359e0a31b7b8f4c88aab062082faac66dff2d2f5833f068b1e7f54b27490",
        ),
    )
    for path, expected_count, expected_sha in six_family_pins:
        assert hashlib.sha256(path.read_bytes()).hexdigest() == expected_sha, path
        if path.suffix == ".jsonl":
            with path.open(encoding="utf-8") as fh:
                assert sum(1 for line in fh if line.strip()) == expected_count, path
        else:
            obj = json.loads(path.read_text(encoding="utf-8"))
            assert len(obj.get("forms", obj.get("entries", obj))) == expected_count, path
    tables, signs = c_render.load_tables(), lid.sign_keys()
    assert len(onomastics_h.extract_structural_roster_names()) == 57
    assert len(onomastics_h.load_oracc_levant_names(tables, signs, max_n=2000)) == 1314
    assert len(onomastics_h.load_kassite_names(tables, signs, max_n=5000)) == 3795


def test_linear_b_reader_counts():
    words, left_out = c_texts.linear_b(c_align.load_signs())
    assert (len(words), left_out) == (7883, 5371)


def test_lsj_reader_counts():
    words, stats = lid.lsj_words(lid.sign_keys())
    assert stats == {"words": 116431, "left_out": 699}
    assert len(words) == 116431


def test_greek_speller_is_found_in_the_repository():
    keys = lid.greek_keys("χρυσός", lid.sign_keys())
    assert keys == (("K", "u"), ("R", "u"), ("S", "o"))


def test_linear_b_text_only_on_rows_verified_against_damos():
    with open(c_texts.LINEAR_B, encoding="utf-8") as fh:
        rows = [json.loads(line) for line in fh]
    assert len(rows) == 13254
    for row in rows:
        verified = row["source_status"].startswith("DAMOS_VERIFIED")
        assert bool(row["token_normalized"]) == verified, row
