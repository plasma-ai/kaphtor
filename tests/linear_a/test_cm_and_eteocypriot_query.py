"""Tests for tools/linear_a/cm_query.py and tools/linear_a/eteocypriot_query.py.

Unit tests run against inline tmp_path fixtures (zero dependency on shipped data/).
Data-marked tests verify shipped data/ane/cypro-minoan/ and data/ane/ig-xv-1-cypriot/.

Attribution: di Mino
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from tools.linear_a import cm_query, eteocypriot_query


def _run_json(mod, argv: list[str], capsys) -> tuple[int, dict]:
    rc = mod.main(argv + ["--json"])
    out = capsys.readouterr().out
    return rc, json.loads(out)


# ---------------------------------------------------------------------------
# Unit tests (inline fixtures, fresh-clone safe)
# ---------------------------------------------------------------------------


@pytest.mark.unit
def test_cm_query_unit_fixtures_and_t5_withheld_unread(tmp_path: Path, monkeypatch, capsys):
    cm_dir = tmp_path / "cypro-minoan"
    cm_dir.mkdir(parents=True)

    (cm_dir / "catalogue.json").write_text(
        json.dumps({"RASH Atab 004": {"site": "RASH", "subcorpus": "CM 3", "script": "CM 3"}}),
        encoding="utf-8",
    )
    (cm_dir / "translations.json").write_text(
        json.dumps(
            {
                "sign_values": {
                    "001": {"value": "we", "tier": "CANDIDATE", "evidence": "Hurrian ew-"},
                    "035": {"value": "we₂", "tier": "SPECULATIVE", "evidence": "experimental we"},
                },
                "translations": {
                    "RASH Atab 004": {
                        "record_id": "cm:##215",
                        "status": "incomplete",
                        "confidence": "CANDIDATE",
                        "source": "di Mino",
                        "translation": "Son of the king.",
                        "words": [
                            {"line": "A.01", "cypro_minoan": "051-028", "values": ["pi", "nu"], "reading": "binu", "confidence": "PROBABLE", "gloss": "son"},
                            {"line": "A.06", "cypro_minoan": None, "values": [], "reading": None, "confidence": None, "gloss": None},
                        ],
                    }
                },
            }
        ),
        encoding="utf-8",
    )
    (cm_dir / "lexicon.json").write_text(
        json.dumps(
            {
                "stats": {"total_entries": 1, "by_kind": {"lexical": 1}, "with_eteocypriot_comparanda": 1},
                "entries": [
                    {
                        "entry_id": "cm_lex_035",
                        "entry_kind": "lexical",
                        "cypro_minoan": "035-001",
                        "values": "we₂-we",
                        "reading": "wewe",
                        "gloss": "sample",
                        "tier": "CANDIDATE",
                        "language_affiliation": "proto_eteocypriot",
                        "subcorpora": ["CM 1"],
                        "attestations": [{"siglum": "RASH Atab 004"}],
                        "eteocypriot_comparanda": [{"forms": ["a-na"], "note": "sample link"}],
                    }
                ],
            }
        ),
        encoding="utf-8",
    )
    (cm_dir / "onomasticon.json").write_text(
        json.dumps({"stats": {"total_names": 0, "by_name_type": {}, "cross_site": 0}, "entries": []}),
        encoding="utf-8",
    )
    (cm_dir / "grammar_hypotheses.json").write_text(
        json.dumps({"hypotheses": [{"id": "cm_gram_1", "tier": "PROBABLE", "area": "syntax", "label": "test"}]}),
        encoding="utf-8",
    )
    (cm_dir / "grid.json").write_text(
        json.dumps(
            {
                "ruled_sign_count": 2,
                "unvalued_sign_count": 1,
                "global_empty_cells": ["pe"],
                "allograph_pairs": [],
                "subcorpus_grids": {"CM 3": {"we": ["001", "035"]}},
            }
        ),
        encoding="utf-8",
    )

    monkeypatch.setattr(cm_query, "CM_DIR", cm_dir)
    monkeypatch.setattr(cm_query, "CATALOGUE_PATH", cm_dir / "catalogue.json")
    monkeypatch.setattr(cm_query, "TRANSLATIONS_PATH", cm_dir / "translations.json")
    monkeypatch.setattr(cm_query, "SIGN_VALUES_PATH", cm_dir / "sign_values.json")
    monkeypatch.setattr(cm_query, "LEXICON_PATH", cm_dir / "lexicon.json")
    monkeypatch.setattr(cm_query, "ONOMASTICON_PATH", cm_dir / "onomasticon.json")
    monkeypatch.setattr(cm_query, "GRAMMAR_PATH", cm_dir / "grammar_hypotheses.json")
    monkeypatch.setattr(cm_query, "GRID_PATH", cm_dir / "grid.json")
    monkeypatch.setattr(cm_query, "UNREAD_PATH", cm_dir / "unread_words.json")

    rc, st = _run_json(cm_query, ["status"], capsys)
    assert rc == 0
    assert st["catalogue_texts"] == 1
    assert st["ruled_sign_values"] == 2
    assert st["unvalued_signs"] == 1
    assert st["unread"] is None

    # ASCII subscript folding: we2 -> 035; base we -> 001 + 035
    rc, vals = _run_json(cm_query, ["values", "we2"], capsys)
    assert rc == 0
    assert [v["sign"] for v in vals["values"]] == ["035"]

    rc, vals_base = _run_json(cm_query, ["values", "we"], capsys)
    assert rc == 0
    assert {v["sign"] for v in vals_base["values"]} == {"001", "035"}

    # Unread layer withheld -> exits 2 with "stopped:" on stderr
    rc_u = cm_query.main(["unread"])
    err = capsys.readouterr().err
    assert rc_u == 2
    assert "stopped:" in err
    assert "unread_words.json" in err

    # Unread word in translation renders [group not reproduced] safely
    rc_t = cm_query.main(["translation", "RASH Atab 004"])
    out = capsys.readouterr().out
    assert rc_t == 0
    assert "[group not reproduced]" in out


@pytest.mark.unit
def test_ec_unit_glued_linebreaks_punctuation_and_bilingual_filter(tmp_path: Path, monkeypatch, capsys):
    ig_path = tmp_path / "records.jsonl"
    rows = [
        {
            "record_id": "ig-xv-1:3",
            "designation": "IG XV 1, 3",
            "number": 3,
            "place": "Amathus",
            "date": "4.Jh.",
            "support": "Platte",
            "editions": [
                {
                    "part": None,
                    "language_label": "Eteocypriot (unclassified)",
                    "language_label_basis": "source_label",
                    "script_label": "Cypriot syllabic",
                    "text": "wi-ti-l\u0323e\u0323-ra-nu | ta-na | mu-no-ti \u2190a-i-lo | ko-to-u | mu-no-ti",
                }
            ],
            "translations": [],
        },
        {
            "record_id": "ig-xv-1:246",
            "designation": "IG XV 1, 246",
            "number": 246,
            "place": "Marion",
            "date": "5.Jh.",
            "support": "Gefäß",
            "editions": [
                {
                    "part": None,
                    "language_label": "Eteocypriot (unclassified)",
                    "language_label_basis": "source_label",
                    "script_label": "Cypriot syllabic",
                    "text": "o | pi-to.",
                }
            ],
            "translations": [],
        },
        {
            "record_id": "ig-xv-1:150",
            "designation": "IG XV 1, 150",
            "number": 150,
            "place": "Kurion",
            "date": "6.Jh.",
            "support": "Gefäß",
            "editions": [
                {
                    "part": "I",
                    "language_label": "Cypriot Greek",
                    "language_label_basis": "source_script",
                    "script_label": "Cypriot syllabic",
                    "text": "o-na-si-lo-se.",
                },
                {
                    "part": "II",
                    "language_label": "Eteocypriot (unclassified)",
                    "language_label_basis": "source_label",
                    "script_label": "Cypriot syllabic",
                    "text": "la-lo-ro-ma-po-sa",
                },
            ],
            "translations": [],
        },
    ]
    ig_path.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")

    monkeypatch.setattr(eteocypriot_query, "IG_RECORDS_PATH", ig_path)
    monkeypatch.setattr(eteocypriot_query, "CM_LEXICON_PATH", tmp_path / "missing_lex.json")
    monkeypatch.setattr(eteocypriot_query, "CM_GRAMMAR_PATH", tmp_path / "missing_gram.json")

    rc, d3 = _run_json(eteocypriot_query, ["document", "ICS 192"], capsys)
    assert rc == 0
    assert "ko-to-u" in d3["parsed_tokens"]
    assert d3["parsed_tokens"].count("mu-no-ti") == 2

    rc, d246 = _run_json(eteocypriot_query, ["document", "246"], capsys)
    assert rc == 0
    assert "pi-to" in d246["parsed_tokens"]

    # IG XV 1, 150 (Greek syllabic + EC syllabic) is NOT a digraphic bilingual
    rc, bi = _run_json(eteocypriot_query, ["bilinguals"], capsys)
    assert rc == 0
    assert bi["total"] == 0

    rc, bi_all = _run_json(eteocypriot_query, ["bilinguals", "--include-other-parts"], capsys)
    assert rc == 0
    assert bi_all["total"] == 1


# ---------------------------------------------------------------------------
# Shipped data tests (@pytest.mark.data)
# ---------------------------------------------------------------------------


@pytest.mark.data
def test_cm_shipped_data_queries_and_t5_gate(capsys):
    rc, st = _run_json(cm_query, ["status"], capsys)
    assert rc == 0
    assert st["catalogue_texts"] == 263
    assert st["ruled_sign_values"] == 72
    assert st["unvalued_signs"] == 28
    assert st["translations_total"] == 98
    assert st["lexicon"]["total_entries"] == 387
    assert st["onomasticon"]["total_names"] == 95
    assert st["grammar_hypotheses"] == 22
    assert st["unread"] is None

    # unread must stop with exit 2 (T5 withheld)
    rc_u = cm_query.main(["unread"])
    err = capsys.readouterr().err
    assert rc_u == 2
    assert "stopped:" in err

    # Lexicon + EC comparanda + ASCII subscript folding
    rc, lex = _run_json(cm_query, ["lexicon", "--eteocypriot", "--limit", "5"], capsys)
    assert rc == 0
    assert lex["total"] == 40

    rc_w2, lex_w2 = _run_json(cm_query, ["lexicon", "we2", "--limit", "0"], capsys)
    assert rc_w2 == 0
    assert lex_w2["total"] >= 15

    # Grid subcommand
    rc_g, gd = _run_json(cm_query, ["grid"], capsys)
    assert rc_g == 0
    assert gd["ruled_sign_count"] == 72
    assert gd["unvalued_sign_count"] == 28
    assert len(gd["global_empty_cells"]) == 14
    assert len(gd["allograph_pairs"]) == 14

    # Token concordance
    rc_tk, tk = _run_json(cm_query, ["token", "pi-nu", "--exact", "--contexts"], capsys)
    assert rc_tk == 0
    assert tk["occurrences_total"] >= 10

    # Render all 98 shipped translations cleanly in text mode
    all_trans = json.loads(cm_query.TRANSLATIONS_PATH.read_text(encoding="utf-8"))["translations"]
    for sig in sorted(all_trans):
        assert cm_query.main(["translation", sig]) == 0
        out = capsys.readouterr().out
        assert f"=== {sig}" in out

    # Search with --limit 0 joins onomasticon via lexicon_ref
    rc_s, srch = _run_json(cm_query, ["search", "102-073-004-097", "--limit", "0"], capsys)
    assert rc_s == 0
    assert srch["counts"]["lexicon"] >= 1
    assert srch["counts"]["onomasticon"] >= 1


@pytest.mark.data
def test_ec_shipped_data_queries_and_cm_links(capsys):
    rc, st = _run_json(eteocypriot_query, ["status"], capsys)
    assert rc == 0
    assert st["parts_total"] == 27
    assert st["witnesses_total"] == 26
    assert st["bilingual_parts"] == 3
    assert st["records_with_other_parts"] == 4
    assert st["cm_lexicon_comparanda_entries"] == 40
    assert st["cm_grammar_comparanda_hypotheses"] == 18

    # True bilinguals = IG XV 1, 1, 2, 7
    rc, bi = _run_json(eteocypriot_query, ["bilinguals"], capsys)
    assert rc == 0
    assert {r["ig_number"] for r in bi["bilinguals"]} == {"IG XV 1, 1", "IG XV 1, 2", "IG XV 1, 7"}

    # Tokenization checks on IG XV 1, 3, 5, 7, 246
    rc, d3 = _run_json(eteocypriot_query, ["document", "ICS 192"], capsys)
    assert rc == 0
    assert "ko-to-u" in d3["parsed_tokens"]
    assert d3["parsed_tokens"].count("mu-no-ti") == 2

    rc, d5 = _run_json(eteocypriot_query, ["document", "ICS 194"], capsys)
    assert rc == 0
    for tok in ("a-pi-ma", "a-na", "i-mi-ka-ni", "o-i-te", "e-ne-mi-na"):
        assert tok in d5["parsed_tokens"]

    rc, d246 = _run_json(eteocypriot_query, ["document", "246"], capsys)
    assert rc == 0
    assert "pi-to" in d246["parsed_tokens"]

    # IG XV 1, 16 (A and B) returns exit 2 ambiguity
    rc_16, amb16 = _run_json(eteocypriot_query, ["document", "IG XV 1, 16"], capsys)
    assert rc_16 == 2
    assert amb16["error"] == "ambiguous_id"
    assert len(amb16["matches"]) == 2

    # Suffix filter -o-ti catches -Co-ti forms
    rc_suf, sufs = _run_json(eteocypriot_query, ["tokens", "--suffix", "o-ti", "--top", "30"], capsys)
    assert rc_suf == 0
    toks = {row["token"] for row in sufs["tokens"]}
    assert {"a-li-o-ti", "mu-no-ti", "ka-i-li-po-ti"}.issubset(toks)
    assert sufs["total"] >= 15

    # CM <-> EC cross-links
    rc_ln, links = _run_json(eteocypriot_query, ["cm-links", "a-na"], capsys)
    assert rc_ln == 0
    assert links["cm_lexicon_total"] >= 1
    assert links["cm_grammar_total"] >= 1
