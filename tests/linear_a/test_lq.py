"""lq, the SQL views over the Linear A data: what each command shows, and a dataset not in the checkout named.

lq runs as a user would run it (a subprocess from the repo root). The unit tests point KAPHTOR_DATA at a folder
written inline; the data test reads the shipped lexicon. Nothing here writes to data/.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

pytest.importorskip("duckdb")

ROOT = Path(__file__).resolve().parents[2]
LQ = ROOT / "tools" / "linear_a" / "lq.py"

LEXICON = {"entries": [
    {"word": "KU-RO", "reading": "kullu", "root": "k-l-l", "meaning": "total", "confidence": "CONFIRMED",
     "tags": ["administrative", "noun"], "language_layer": "semitic", "semantic_field": "administrative",
     "attestations": ["HT13"]},
    {"word": "KI-RO", "reading": "kīlu", "root": "k-y-l", "meaning": "deficit", "confidence": "PROBABLE",
     "tags": ["administrative", "noun"], "language_layer": "semitic", "semantic_field": "administrative",
     "attestations": []},
]}
ONOMASTICON = {"entries": [
    {"token": "KU-PA₃-NU", "type": "personal_name", "affiliation": "semitic", "reading": "Kubānu",
     "meaning": "a name", "frequency": 4},
]}
CORPUS = {"HT13": {"name": "HT13", "site": "Haghia Triada", "support": "Tablet", "context": "LMIB",
                   "transliteratedWords": ["KA-U-DE-TA", "KU-RO"]}}
CORPUS["HT6b"] = {"name": "HT6b", "site": "Haghia Triada", "support": "Tablet", "context": "LMIB",
                  "scribe": "HT Scribe 17", "scribe_part": "lines 1–3", "scribe_gorila": "17 HT (a, b.1-3) ; 18 HT (b. 4-6)",
                  "scribe_also": [{"scribe": "HT Scribe 18", "part": "lines 4–6"}], "transliteratedWords": ["KU-RO"]}
CORPUS["HT17"] = {"name": "HT17", "site": "Haghia Triada", "support": "Tablet", "context": "LMIB",
                  "scribe": "HT Scribe 18", "scribe_doubt": True, "transliteratedWords": ["RA-TI-SE", "KU-RO"]}
TRANSLATIONS = {"translations": {"HT13": {
    "translation": "Wine from Kaudeta; total 130.", "confidence": "PROBABLE",
    "words": [{"linear_a": "KA-U-DE-TA", "meaning": "a place name"}, {"linear_a": "KU-RO", "gloss": "total"}],
}}}
UNREAD = {"entries": [
    {"word": "A-DA-KI", "note": "Legible. No reading.", "status": "unread", "attestations": ["HT85a"]},
    {"word": "]-TI", "note": "Not readable: the first sign is lost.", "status": "unread", "attestations": ["HT9"]},
]}


def run(*args: str, data: Path | None = None) -> subprocess.CompletedProcess:
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
    env.pop("KAPHTOR_DATA", None)
    if data is not None:
        env["KAPHTOR_DATA"] = str(data)
    return subprocess.run([sys.executable, str(LQ), *args], cwd=ROOT, env=env, capture_output=True, text=True,
                          timeout=120)


def json_documents(text: str) -> list:
    """The JSON arrays lq prints one after another."""
    decoder, out, i = json.JSONDecoder(), [], 0
    while (i := text.find("[", i)) != -1:
        value, i = decoder.raw_decode(text, i)
        out.append(value)
    return out


@pytest.fixture
def data(tmp_path):
    folder = tmp_path / "linear-a"
    folder.mkdir()
    for name, content in [("lexicon", LEXICON), ("onomasticon", ONOMASTICON), ("corpus", CORPUS),
                          ("translations", TRANSLATIONS), ("unread_words", UNREAD)]:
        (folder / f"{name}.json").write_text(json.dumps(content, ensure_ascii=False), encoding="utf-8")
    return tmp_path


def test_word_searches_the_lexicon_and_the_onomasticon(data):
    done = run("--json", "word", "KU", data=data)
    assert done.returncode == 0, done.stderr
    lexicon, onomasticon = json_documents(done.stdout)
    assert [r["word"] for r in lexicon] == ["KU-RO"]
    assert [r["token"] for r in onomasticon] == ["KU-PA₃-NU"]


def test_output_is_utf8_under_an_ascii_locale(data):
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "KAPHTOR_DATA": str(data),
           "LC_ALL": "C", "LANG": "C", "PYTHONUTF8": "0"}
    env.pop("PYTHONIOENCODING", None)
    done = subprocess.run([sys.executable, str(LQ), "--json", "word", "KU"], cwd=ROOT, env=env,
                          capture_output=True, timeout=120)
    assert done.returncode == 0, done.stderr.decode("utf-8", "replace")
    _, onomasticon = json_documents(done.stdout.decode("utf-8"))
    assert [r["token"] for r in onomasticon] == ["KU-PA₃-NU"]


def test_raw_sql_runs_without_the_sql_command(data):
    done = run("SELECT count(*) AS n FROM lexicon WHERE confidence = 'PROBABLE'", "--json", data=data)
    assert done.returncode == 0, done.stderr
    assert json.loads(done.stdout) == [{"n": 1}]


def test_inscription_shows_the_confidence_and_each_word(data):
    done = run("inscription", "ht13", data=data)
    assert done.returncode == 0, done.stderr
    assert "Confidence:  PROBABLE" in done.stdout
    assert "KA-U-DE-TA" in done.stdout and "→ a place name" in done.stdout and "→ total" in done.stdout


def test_unread_counts_each_verdict(data):
    done = run("unread", "--verdict", "all", data=data)
    assert done.returncode == 0, done.stderr
    assert done.stdout.splitlines()[0].startswith("no_reading 1 | not_readable 1 | not_a_word 0")


def test_scribe_lists_each_scribe_with_its_records(data):
    done = run("scribe", "--json", data=data)
    assert done.returncode == 0, done.stderr
    assert json.loads(done.stdout) == [
        {"scribe": "HT Scribe 17", "documents": 1, "doubtful": 0, "site": "Haghia Triada"},
        {"scribe": "HT Scribe 18", "documents": 2, "doubtful": 1, "site": "Haghia Triada"}]


def test_scribe_with_a_label_shows_the_records_their_parts_and_shared_words(data):
    done = run("scribe", "ht 18", data=data)
    assert done.returncode == 0, done.stderr
    assert "HT Scribe 18: 2 records" in done.stdout
    assert "[lines 4–6; also HT Scribe 17]" in done.stdout and "[GORILA V: 17 HT (a, b.1-3) ; 18 HT (b. 4-6)]" in done.stdout
    assert "KU-RO" in done.stdout.split("Words on two or more of these records:")[1]


def test_scribe_with_a_label_gives_each_source_and_who_agrees_or_disputes_with_their_records(data):
    path = data / "linear-a" / "corpus.json"
    corpus = json.loads(path.read_text(encoding="utf-8"))
    corpus["HT6b"] |= {"scribe_source": "GORILA V, 83", "scribe_agrees": ["Montecchi 2019, 68"]}
    corpus["HT17"] |= {"scribe_source": "Younger 2023", "scribe_disputes": ["Schoep 2002, 169"]}
    path.write_text(json.dumps(corpus, ensure_ascii=False), encoding="utf-8")
    second = run("scribe", "ht 18", data=data).stdout
    assert "\nSource: GORILA V, 83 (HT6b)\n" in second and "\nSource: Younger 2023 (HT17)\n" in second
    assert "\nDisputes: Schoep 2002, 169 (HT17)\n" in second and "Agrees:" not in second
    assert "\nAgrees: Montecchi 2019, 68 (HT6b)\n" in run("scribe", "ht 17", data=data).stdout


def test_scribe_with_no_match_says_so(data):
    done = run("scribe", "KH 54", data=data)
    assert done.returncode == 1 and "No scribe matching 'KH 54'" in done.stderr


def test_a_view_whose_file_is_not_in_the_checkout_is_named(data):
    for query, dataset in [("SELECT * FROM signs", "sign_values.json"),
                           ("SELECT * FROM semitic_roots", "semitic_roots.json")]:
        done = run("sql", query, data=data)
        assert done.returncode == 2, (query, done.stdout, done.stderr)
        assert f"{dataset} is not in this checkout" in done.stderr, done.stderr


def test_a_missing_lexicon_is_named(tmp_path):
    done = run("word", "KU", data=tmp_path)
    assert done.returncode == 2, (done.stdout, done.stderr)
    assert "lexicon.json is not in this checkout" in done.stderr


@pytest.mark.data
def test_lq_reads_the_shipped_lexicon():
    entries = json.loads((ROOT / "data" / "linear-a" / "lexicon.json").read_text(encoding="utf-8"))["entries"]
    done = run("--json", "sql", "SELECT count(*) AS n FROM lexicon")
    assert done.returncode == 0, done.stderr
    assert json.loads(done.stdout) == [{"n": len(entries)}]


@pytest.mark.data
def test_lq_reads_one_row_per_shipped_root():
    roots = json.loads((ROOT / "data" / "semitic-roots" / "semitic_roots.json").read_text(encoding="utf-8"))["roots"]
    done = run("--json", "sql", "SELECT count(*) AS n, count(DISTINCT id) AS ids FROM semitic_roots")
    assert done.returncode == 0, done.stderr
    assert json.loads(done.stdout) == [{"n": len(roots), "ids": len(roots)}]
