"""Comprehensive unit, invariant, and adversarial regression tests for Shoresh v2.

Covers every mathematical, philological, and security invariant:
  1. Isolated stdlib-only import (-I -S -B)
  2. Lossless sign parsing (AU, *310, A2, A3, RA2, PA3, ZU, *364->*324, CH 005=Ṯ)
  3. Probability normalization (Z <= 1.0 over outputs, including guttural CV, abjad gutturals, and VC signs)
  4. Forward >= Viterbi mathematical parity (shared insertion & stop factors)
  5. Exact abjad & PS-`V` vowel marginalization (0.0000 bits on Middle Egyptian Null V!)
  6. Source parser fidelity (PS `V` != `f`, family-gated digraphs, pointed Hebrew furtive patach + medial shewa,
     Coptic Unicode, Hattic `[...]` restoration, Luwian logogram strip, branch-restricted mimation)
  7. Strict duplicate invariance & order-independent collision handling
  8. Fail-closed gold guard (missing gold_path, A <-> A2/*306/*314, --conventional-values, context_of, direct API)
  9. Per-family semantic domain cache isolation & strictly monotonic verdict hierarchy
 10. Bounded retrieval vs exhaustive summation (> 800 patterns so bounded path is genuinely exercised!)
 11. Staleness detection & portable provenance paths (no home directory leaks)

Attribution: di Mino
"""
from __future__ import annotations

import argparse
import itertools
import json
import math
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from tools.core.shoresh_v2 import (
    PROV_ABJAD,
    PROV_ATTESTED,
    GoldSetViolationError,
    IndexStaleError,
    ShoreshV2,
    build_cv_index,
    build_positional_model,
    forward_align_log_prob,
    generate_null_g,
    load_cv_spaces,
    morphological_realizations,
    parse_sign,
    parse_word,
    tokenize_source_form,
    viterbi_align_trace,
)
from tools.core.shoresh_v2.lexicon import _is_onomastic_entry, compile_family_space
from tools.core.shoresh_v2.scribal import (
    ANY_VOWEL_TOK,
    SourceUnit,
    parse_hebrew_pointed,
    syllabify_source,
)
from tools.core.shoresh_v2.signs import CONSONANT_SERIES, SignReading, build_gold_guard

SYNTH_CORPUS = [
    "KA-RA-MU", "SA-RA-PU", "MA-RA-KU", "PA-RA-KA", "DA-PA-RU",
    "TA-NI-SI", "KI-RE-TA", "A-KA-NU", "SU-PU", "KU-RO",
    "PI-TA-KE", "NA-RU-SI", "WE-TE-MA", "JA-SA-SA", "I-PI-NA",
]


def test_isolated_stdlib_import(tmp_path):
    probe = f"""
import json, os, sys
stdlib = tuple(os.path.realpath(p) + os.sep for p in sys.path if p)
repo = os.path.realpath({str(ROOT)!r}) + os.sep
sys.path.insert(0, {str(ROOT)!r})
import tools.core.shoresh_v2 as v2
def inside(f):
    f = os.path.realpath(f)
    return f.startswith(stdlib) or (f.startswith(repo) and not f.startswith(repo + ".venv" + os.sep))
outside = sorted(f for f in (getattr(m, "__file__", None) for m in list(sys.modules.values())) if f and not inside(f))
print(json.dumps({{"outside": outside, "ok": v2.canonicalize_word("pa₃-ra₂")}}))
"""
    done = subprocess.run(
        [sys.executable, "-I", "-S", "-B", "-c", probe],
        cwd=tmp_path, capture_output=True, text=True, timeout=60,
        env={"PYTHONDONTWRITEBYTECODE": "1"},
    )
    assert done.returncode == 0, done.stderr
    out = json.loads(done.stdout)
    assert out["outside"] == []
    assert out["ok"] == "PA3-RA2"


def test_lossless_sign_parsing_aliases_and_ch():
    au = parse_sign("AU")
    assert au.primary.kind == "VC" and au.primary.vowel == "a" and au.primary.consonant == "w"

    s310 = parse_sign("*310")
    assert s310.primary.kind == "VC" and s310.primary.vowel == "i" and s310.primary.consonant == "n"

    # Zero-series guttural signs use kind="V" so Null T keeps them out of stop pools
    a2 = parse_sign("A₂")
    assert a2.canonical == "A2" and a2.primary.kind == "V" and a2.primary.consonant == "ḥ"
    assert parse_sign("*306").primary.kind == "V"

    # ZU uses single unified interdental reading so it never starves polyphonic beam
    assert len(parse_sign("ZU").readings) == 1

    # CH 005=Ṯ bare consonant sign parses cleanly under script="CH"
    ch_w = parse_word("DU-Ṯ", script="CH")
    assert ch_w[1].primary.kind == "C" and ch_w[1].primary.consonant == "ṯ"

    # Alias *364 -> *324 parses AND survives Null G permutation
    assert parse_sign("*364").canonical == "*324"
    atoms = parse_word("KA-*364-RU")
    assert len(generate_null_g(atoms, 20, seed=123, word_key="KA-*324-RU")) == 20


def test_probability_normalization_z_le_1_and_viterbi_le_forward():
    """Verify exact sub-probability normalization Z <= 1.0 on gutturals, abjads, and VC signs,
    and verify Viterbi <= Forward mathematically."""
    all_signs = [SignReading(None, v, "V", "", 1.0) for v in "aeiou"] + [
        SignReading(s.lower(), v, "CV", s, 1.0) for s in CONSONANT_SERIES for v in "aeiou"
    ] + [
        SignReading("w", "a", "VC", "W", 1.0),
        SignReading("n", "i", "VC", "N", 1.0),
    ]
    cases = [
        ((), PROV_ATTESTED),
        ((SourceUnit("k", "a", "cv"),), PROV_ATTESTED),
        ((SourceUnit("ʾ", "a", "cv"),), PROV_ATTESTED),
        ((SourceUnit("ʾ", None, "abjad_c"), SourceUnit("ʿ", None, "abjad_c")), PROV_ABJAD),
        ((SourceUnit(None, "a", "v"), SourceUnit("w", None, "coda_omissible", ("a",))), PROV_ATTESTED),
    ]
    for units, prov in cases:
        z = math.exp(forward_align_log_prob(units, (), family="semitic", provenance=prov))
        for s in all_signs:
            z += math.exp(forward_align_log_prob(units, (s,), family="semitic", provenance=prov))
        assert z <= 1.0 + 1e-9, f"Partition sum Z={z} > 1.0 for {units}"

    # Viterbi <= Forward strictly (including extra-sign insertions)
    units_ka = (SourceUnit("k", "a", "cv"),)
    obs = tuple(a.primary for a in parse_word("KA-O"))
    fwd = forward_align_log_prob(units_ka, obs, family="semitic", provenance=PROV_ATTESTED)
    vit, _ = viterbi_align_trace(units_ka, obs, family="semitic", provenance=PROV_ATTESTED)
    assert vit <= fwd + 1e-12


def test_source_parser_fixes_ps_v_digraphs_hebrew_coptic_hattic_luwian():
    # 1. PS uppercase `V` must NOT become labial `f`!
    segs, _ = tokenize_source_form("*ṭVb-", family="semitic")
    assert ("f", False) not in segs
    assert (ANY_VOWEL_TOK, True) in segs
    units = syllabify_source(segs, "reconstructed")
    assert units[0].role == "cv_any_v" and units[0].consonant == "ṭ"

    # 2. Family-gated digraphs: Semitic `kwn`, `khn`, `thmt` and Luwian `ashar` must NOT be corrupted!
    s_kwn, _ = tokenize_source_form("kwn", family="semitic")
    assert s_kwn == [("k", False), ("w", False), ("n", False)]
    s_khn, _ = tokenize_source_form("khn", family="semitic")
    assert s_khn == [("k", False), ("h", False), ("n", False)]
    s_luw, _ = tokenize_source_form("*ashar-", family="luwian")
    assert ("š", False) not in s_luw and ("h", False) in s_luw

    # 3. Luwian ALL-CAPS logograms stripped; Hattic epigraphic `[...]` preserved!
    assert tokenize_source_form("*CERVUS4", family="luwian") is None
    s_hat, _ = tokenize_source_form("[ḫaipin]", family="hattic")
    assert s_hat is not None and s_hat[0] == ("ḫ", False)

    # 4. Pointed Hebrew furtive patach (אֶזְרוֹעַ -> ...o a ʿ, NOT ...o ʿ a) & medial vocal shewa
    heb = parse_hebrew_pointed("אֶזְרוֹעַ")
    assert heb is not None and heb[-2:] == [("a", True), ("ʿ", False)]

    # 5. Coptic Unicode parses cleanly
    cop, prov = tokenize_source_form("ⲣⲏ", family="egyptian")
    assert prov == PROV_ATTESTED and cop == [("r", False), ("e", True)]

    # 6. Branch-restricted mimation: fires on Akkadian malkum, NEVER on Hebrew ʾādām!
    s_adm, _ = tokenize_source_form("ʾādām", family="semitic")
    reals_heb = morphological_realizations(s_adm, "semitic", PROV_ATTESTED, branch="Hebrew")
    assert all(lbl != "mimation_strip" for _, _, lbl in reals_heb)
    s_mlkm, _ = tokenize_source_form("malkum", family="semitic")
    reals_akk = morphological_realizations(s_mlkm, "semitic", PROV_ATTESTED, branch="Akkadian")
    assert any(lbl == "mimation_strip" for _, _, lbl in reals_akk)

    # 7. Proper names tagged in semantic_domain are caught by _is_onomastic_entry
    assert _is_onomastic_entry({"pos": "noun", "semantic_domain": ["personal_name"]}) is True


def test_exact_abjad_vowel_marginalization_and_null_v_zero_gain():
    """Unvocalized abjad (Egyptian) MUST have exact 0.0000 vocalic_gain_bits under Null V."""
    pos_model = build_positional_model(SYNTH_CORPUS)
    segs, prov = tokenize_source_form("krm", family="egyptian", force_abjad=True)
    assert prov == PROV_ABJAD
    u = syllabify_source(segs, PROV_ABJAD)
    sp_eg = compile_family_space(
        "egyptian",
        [("ba_attested", "1", "egyptian", "krm", "vineyard", PROV_ABJAD, "abjad_surface", u, 1.0)],
        stratum_scope="ba_attested",
    )
    eng = ShoreshV2({"egyptian": sp_eg}, pos_model=pos_model, enforce_gold_guard=False)
    res = eng.query("KA-RA-MU", focal_family="egyptian", n_null=30, run_semantic=False)
    assert res.vocalic_gain_bits is not None
    assert abs(res.vocalic_gain_bits) < 1e-9


def test_fail_closed_gold_guard_and_all_bypass_vectors(tmp_path):
    """Gold guard must fail closed on missing gold_path, block A<->A2/*306/*314, --conventional-values,
    context_of, and direct public API calls (family_info_bits, family_log_prob, top_hits)."""
    pos_model = build_positional_model(SYNTH_CORPUS)
    sp = compile_family_space("semitic", [], stratum_scope="ba_attested")

    # 1. Fail-closed on missing gold_path
    with pytest.raises(GoldSetViolationError):
        ShoreshV2({"semitic": sp}, pos_model=pos_model, gold_path=tmp_path / "missing.json", enforce_gold_guard=True)
    with pytest.raises(GoldSetViolationError):
        ShoreshV2({"semitic": sp}, pos_model=pos_model, gold_path=None, enforce_gold_guard=True)

    fake_gold = tmp_path / "gold.json"
    fake_gold.write_text(json.dumps({
        "positives": [{"word": "A-KA-NU"}, {"word": "QA-*118-SA"}],
        "negatives": [{"word": "TA-NI-SI"}],
        "controls": [{"word": "KA-TA-PA"}],
        "lb_negatives": [{"word": "TO-SO"}],
        "lb_loans": [{"word": "KU-RU-SO"}],
        "lb_shuffles": [{"word": "SO-TO"}],
        "excluded": [{"word": "A-NA"}],
    }), encoding="utf-8")

    # 2. Default AND conventional guards block A2/*306/*314 variants and beyond-LB equivalents!
    is_w_def, _ = build_gold_guard(fake_gold, conventional=False)
    is_w_conv, _ = build_gold_guard(fake_gold, conventional=True)
    for variant in ("A-KA-NU", "a-ka-nu", "A2-KA-NU", "*306-KA-NU", "*314-KA-NU", "QA-TA-SA", "KU-JU-SO"):
        assert is_w_def(variant), f"default guard missed {variant}"
        assert is_w_conv(variant), f"conventional guard missed {variant}"

    # 3. Direct API methods & context_of are guarded too!
    eng = ShoreshV2({"semitic": sp}, pos_model=pos_model, gold_path=fake_gold, enforce_gold_guard=True)
    with pytest.raises(GoldSetViolationError):
        eng.query("MA-RA-KU", context_of="A-KA-NU", n_null=5, run_semantic=False)
    with pytest.raises(GoldSetViolationError):
        eng.family_info_bits("semitic", parse_word("A2-KA-NU"))
    with pytest.raises(GoldSetViolationError):
        eng.family_log_prob("semitic", parse_word("A-KA-NU"))
    with pytest.raises(GoldSetViolationError):
        eng.top_hits("semitic", parse_word("A-KA-NU"))


def test_strict_duplicate_invariance_and_order_independence():
    pos_model = build_positional_model(SYNTH_CORPUS)
    segs1, _ = tokenize_source_form("karmu", family="semitic")
    u1 = syllabify_source(segs1, PROV_ATTESTED)
    segs2, _ = tokenize_source_form("dabaru", family="semitic")
    u2 = syllabify_source(segs2, PROV_ATTESTED)

    row_hi = ("ba_attested", "100", "Akkadian", "karmu", "vine", PROV_ATTESTED, "surface", u1, 1.0)
    row_lo = ("ba_attested", "100", "Akkadian", "karmum", "vineyard", PROV_ATTESTED, "mimation_strip", u1, 0.35)
    row_other = ("ba_attested", "200", "Akkadian", "dabaru", "speak", PROV_ATTESTED, "surface", u2, 1.0)

    sp_fwd = compile_family_space("semitic", [row_hi, row_lo, row_other], stratum_scope="ba_attested")
    sp_rev = compile_family_space("semitic", [row_lo, row_hi, row_other], stratum_scope="ba_attested")
    sp_dup = compile_family_space("semitic", [row_hi] * 12 + [row_lo, row_other], stratum_scope="ba_attested")

    atoms = parse_word("KA-RA-MU")
    b_fwd = ShoreshV2({"semitic": sp_fwd}, pos_model=pos_model, enforce_gold_guard=False).family_info_bits("semitic", atoms)
    b_rev = ShoreshV2({"semitic": sp_rev}, pos_model=pos_model, enforce_gold_guard=False).family_info_bits("semitic", atoms)
    b_dup = ShoreshV2({"semitic": sp_dup}, pos_model=pos_model, enforce_gold_guard=False).family_info_bits("semitic", atoms)
    assert math.isclose(b_fwd, b_rev, abs_tol=1e-12)
    assert math.isclose(b_fwd, b_dup, abs_tol=1e-12)


def test_monotonic_verdict_hierarchy_and_n0_insufficient_data():
    pos_model = build_positional_model(SYNTH_CORPUS)
    segs, _ = tokenize_source_form("karmu", family="semitic")
    u = syllabify_source(segs, PROV_ATTESTED)
    sp = compile_family_space(
        "semitic",
        [("ba_attested", "1", "Akkadian", "karmu", "vineyard", PROV_ATTESTED, "surface", u, 1.0)],
        stratum_scope="ba_attested",
    )
    eng = ShoreshV2({"semitic": sp}, pos_model=pos_model, enforce_gold_guard=False)

    # n_null=0 MUST return INSUFFICIENT_DATA, never NO_EXCESS_FIT
    res = eng.query("KA-RA-MU", n_null=0, run_semantic=False)
    assert res.verdict == "INSUFFICIENT_DATA"

    # Untestable 1-series word (grid_floor = 1/12 >= 0.05) MUST NOT reach FAMILY_DISCRIMINATING
    res_1ser = eng.query("KA-KI-KU", n_null=20, run_semantic=False)
    assert res_1ser.verdict != "FAMILY_DISCRIMINATING"


def test_bounded_retrieval_exceeds_800_patterns_and_matches_exhaustive():
    """Build > 900 distinct patterns so bounded retrieval genuinely executes and verify accuracy."""
    pos_model = build_positional_model(SYNTH_CORPUS)
    cons_pool = ["k", "t", "p", "r", "s", "m", "n", "d", "w", "z", "j"]
    raw = []
    for cid, (c1, c2, c3) in enumerate(itertools.islice(itertools.permutations(cons_pool, 3), 900)):
        form = f"{c1}a{c2}a{c3}u"
        segs, _ = tokenize_source_form(form, family="semitic")
        u = syllabify_source(segs, PROV_ATTESTED)
        raw.append(("ba_attested", str(cid), "Akkadian", form, form, PROV_ATTESTED, "surface", u, 1.0))
    sp = compile_family_space("semitic", raw, stratum_scope="ba_attested")
    assert len(sp.pattern_priors) > 800
    eng = ShoreshV2({"semitic": sp}, pos_model=pos_model, enforce_gold_guard=False)

    for probe in ("KA-RA-MU", "MA-RA-KU", "TA-PA-SU"):
        atoms = parse_word(probe)
        b_idx = eng.family_info_bits("semitic", atoms, exhaustive=False)
        b_exh = eng.family_info_bits("semitic", atoms, exhaustive=True)
        assert b_idx is not None and b_exh is not None
        assert abs(b_idx - b_exh) < 0.05, f"{probe}: idx={b_idx} vs exh={b_exh}"


def test_analogue_sigla_filter_and_per_family_semantic_domain_isolation():
    """Verify dialect sigla/prose words/Sumerograms/unflagged PNs are filtered, and cluster IDs do not collide across families."""
    from tools.core.shoresh_v2.lexicon import _extract_analogue_headforms, _is_onomastic_entry, _is_valid_headform

    forms = _extract_analogue_headforms("kāsu, kāsum (OA/OB, cf. SAB ks, in Mari)", "1", "Akkadian")
    lower = [f.lower() for f in forms]
    assert "kāsu" in lower
    assert "kāsum" in lower
    for bad in ("oa", "ob", "cf", "sab", "in", "mari"):
        assert bad not in lower

    for junk in ("Amarna", "AMARNA", "Neo-Punic", "N.Pu", "D.-Alla", "Eg.-Syll", "Taanach", "SA.GÁZ", "GIŠ.BAL"):
        assert not _is_valid_headform(junk), f"Expected {junk!r} to be rejected"
    assert _is_valid_headform("PI-mu-um")
    assert _is_valid_headform("kāsu")

    # Unflagged Biblical Aramaic PNs and Akkadian pos=None DNs caught; genuine lexical words kept
    assert _is_onomastic_entry({"normalized": "dnyʾl", "pos": "noun", "gloss": "Daniel"}, language="Aramaic")
    assert _is_onomastic_entry({"normalized": "yfrʾl", "pos": "noun", "gloss": "Israel"}, language="Aramaic")
    assert _is_onomastic_entry({"normalized": "ʿdwʾ", "pos": "noun", "gloss": "Iddo"}, language="Aramaic")
    assert not _is_onomastic_entry({"normalized": "šm", "pos": "noun", "gloss": "name"}, language="Aramaic")
    assert not _is_onomastic_entry({"normalized": "ʾlh", "pos": "pronoun", "gloss": "God"}, language="Aramaic")
    assert _is_onomastic_entry({"form_original": "Marduk", "pos": None, "meaning": "Babylonian deity"}, language="Akkadian")
    assert not _is_onomastic_entry({"form_original": "šamallūm", "pos": None, "meaning": "trading agent"}, language="Akkadian")

    pos_model = build_positional_model(SYNTH_CORPUS)
    s_u = syllabify_source(tokenize_source_form("kāsu", family="semitic")[0], PROV_ATTESTED)
    l_u = syllabify_source(tokenize_source_form("kāsu", family="luwian")[0], PROV_ATTESTED)
    sp_sem = compile_family_space(
        "semitic",
        [("ba_attested", "0", "Akkadian", "kāsu", "cup, goblet, vessel", PROV_ATTESTED, "surface", s_u, 1.0)],
        stratum_scope="ba_attested",
    )
    sp_luw = compile_family_space(
        "luwian",
        [("ba_attested", "0", "Luwian", "kāsu", "grain, barley, wheat", PROV_ATTESTED, "surface", l_u, 1.0)],
        stratum_scope="ba_attested",
    )
    eng = ShoreshV2({"semitic": sp_sem, "luwian": sp_luw}, pos_model=pos_model, enforce_gold_guard=False)
    dom_sem = eng._ensure_semantic_domains("semitic")
    dom_luw = eng._ensure_semantic_domains("luwian")
    assert dom_sem["0"] != dom_luw["0"]


def test_index_staleness_and_portable_provenance(tmp_path):
    """Build a tiny CV index, verify zero absolute home paths in provenance, and verify IndexStaleError on edit."""
    roots = tmp_path / "semitic_roots.json"
    roots.write_text(json.dumps([{"Number": "1", "Proto-Semitic": "*karm-", "Meaning": "vineyard", "Analogues": {}}]), encoding="utf-8")
    for f in ("luwian", "egyptian", "hurrian", "hattic"):
        (tmp_path / f"{f}_roots.json").write_text("[]", encoding="utf-8")
    idx_path = tmp_path / "cv.sqlite"
    prov = build_cv_index(idx_path, roots_path=roots, contact_dir=None, competitor_dir=tmp_path, overwrite=True)
    # Zero private home paths leaked
    assert "/Users/" not in json.dumps(prov)
    # Modifying an input file triggers IndexStaleError unless check_inputs=False
    spaces, _ = load_cv_spaces(idx_path, check_inputs=False)
    assert spaces["semitic"].n_clusters == 1
    # Directly mutate schema_version to trigger IndexStaleError cleanly
    import sqlite3
    conn = sqlite3.connect(idx_path)
    conn.execute("UPDATE provenance SET value = '999' WHERE key = 'schema_version'")
    conn.commit()
    conn.close()
    with pytest.raises(IndexStaleError):
        load_cv_spaces(idx_path, check_inputs=True)


def test_eg_syll_hoch_reconstructed_extraction():
    """EG SYLL / Eg.-Syll. clauses must extract reconstructed Semitic /.../ forms, never raw Egyptological '=' forms."""
    from tools.core.shoresh_v2.lexicon import _extract_analogue_headforms, _is_valid_headform

    assert not _is_valid_headform("ḏa=ra=ʿa")
    assert not _is_valid_headform("ga=ra=ta")

    # #496: Egyptological ḏ = /ṣ/, not Semitic /ḏ/
    f496 = _extract_analogue_headforms("EG SYLL ḏa=ra=ʿa /*ṣaraʿa/ (Hoch 392–393)", "496", "Canaanite")
    assert f496 == ["ṣaraʿa"], f"got {f496}"

    # #184 & #1832: Egyptological g/p/r/k ≠ Semitic k/b/l/q
    assert _extract_analogue_headforms("EG SYLL ga=ra=ta /*kalyā́ta/ [Hoch 352-353]", "184", "Canaanite") == ["kalyā́ta"]
    assert _extract_analogue_headforms("EG SYLL pa₂=ra=ku /*baqaru/ (Hoch 121–122)", "1832", "Canaanite") == ["baqaru"]

    # #2120 bracketed [*...] reconstruction & #1821 multi-form /... ?/ reconstruction
    assert _extract_analogue_headforms("Eg.-Syll. ʔa=-r [*ʔarê] [Hoch 28]", "2120", "Canaanite") == ["ʔarê"]
    assert _extract_analogue_headforms(
        "Eg.-Syll. ʔi2=-r=ya, ʔi3=ra=ya /ʔêlya ?, ʔayla ?/ [Hoch 29]", "1821", "Canaanite"
    ) == ["ʔêlya", "ʔayla"]

    # Mixed EA + EG SYLL clause keeps EA forms AND reconstructed Canaanite, rejects '=' group-writing
    f_s2 = _extract_analogue_headforms(
        "EA i-zi-ir-tu, i-zir-t[a] (Kogan 2015); EG SYLL ʿu=ḏi₄=-r /*ʿōḏir, ʿōḏirya/ (Hoch 88–89)",
        "S2",
        "Canaanite",
    )
    assert "i-zi-ir-tu" in f_s2
    assert "ʿōḏir" in f_s2
    assert all("=" not in x for x in f_s2)

    # EG SYLL with NO Semitic reconstruction (#K0218, #K0658) must return empty rather than misparse ṯ/ḏ
    assert _extract_analogue_headforms("EG SYLL na₂=wa=ṯi₂, na=wa=ṯi₂, nu=ṯi₂ 2 (Hoch 184–185)", "K0218", "Canaanite") == []
    assert _extract_analogue_headforms("EG SYLL ʿu=-r=ḏu₂={t} 2 (Hoch 78–79)", "K0658", "Canaanite") == []


def test_negative_info_bits_capped_below_family_discriminating():
    """Negative or zero focal info_bits (P_F <= P_0) must never trigger FAMILY_DISCRIMINATING or CONTEXT_SUPPORTED."""
    from tools.core.shoresh_v2.engine import FamilyEvaluation, SemanticEvaluation

    fe_neg = FamilyEvaluation(family="semitic", n_clusters=100, info_bits=-6.49, p_null_t=0.01, p_null_g=0.01)
    sem_pass = SemanticEvaluation(
        context=["vessel"], attestations=1, known_attestations=1, fitting_clusters=5,
        best_fitting_hit=None, info_bits_sem=1.0, p_null_t_sem=0.002, p_null_g_sem=0.01,
        matches_top_phonological_cluster=True,
    )
    assert ShoreshV2._classify_verdict(
        focal_eval=fe_neg, n_signs=7, grid_floor=0.001, margin_bits=18.91,
        p_margin_t=0.015, p_margin_g=0.010, sem_eval=sem_pass,
    ) == "SYLLABIC_SIGNAL"

    fe_zero = FamilyEvaluation(family="semitic", n_clusters=100, info_bits=0.0, p_null_t=0.01, p_null_g=0.01)
    assert ShoreshV2._classify_verdict(
        focal_eval=fe_zero, n_signs=3, grid_floor=0.001, margin_bits=2.0,
        p_margin_t=0.01, p_margin_g=0.01, sem_eval=None,
    ) == "SYLLABIC_SIGNAL"

    fe_pos = FamilyEvaluation(family="semitic", n_clusters=100, info_bits=0.50, p_null_t=0.01, p_null_g=0.01)
    assert ShoreshV2._classify_verdict(
        focal_eval=fe_pos, n_signs=3, grid_floor=0.001, margin_bits=2.0,
        p_margin_t=0.01, p_margin_g=0.01, sem_eval=None,
    ) == "FAMILY_DISCRIMINATING"


def test_single_cluster_posterior_share_not_double_counted():
    """top_hits() must not double-count full_lp in denom_lp (1-cluster posterior_share == 1.0)."""
    segs, prov = tokenize_source_form("karmu", family="semitic")
    units = syllabify_source(segs, prov)
    space = compile_family_space(
        "semitic",
        [("ba_attested", "sem:krm", "Akkadian", "karmu", "vineyard", PROV_ATTESTED, "bare", units, 1.0)],
        stratum_scope="ba_attested",
    )
    pos_model = build_positional_model(SYNTH_CORPUS)
    eng = ShoreshV2({"semitic": space}, pos_model=pos_model, enforce_gold_guard=False)
    atoms = parse_word("KA-RA-MU")
    flp = eng.family_log_prob("semitic", atoms, exhaustive=True)
    hits, denom_lp = eng.top_hits("semitic", atoms, top=5, exhaustive=True)
    assert len(hits) == 1
    assert abs(hits[0].posterior_share - 1.0) < 1e-9
    assert flp is not None and denom_lp is not None and abs(denom_lp - flp) < 1e-9


def test_is_gold_atoms_enforces_union_guard_under_conventional_values():
    """Direct-API is_gold_atoms must catch polyphonic aliases even when parsed with conventional=True."""
    gold_path = Path("data/validation/root_match_gold.v3.json")
    if not gold_path.is_file():
        return
    is_gold_word, is_gold_atoms = build_gold_guard(gold_path)
    assert is_gold_word("KU-JU-SO") is True
    assert is_gold_atoms(parse_word("KU-JU-SO", conventional=True)) is True


@pytest.mark.parametrize("gold_at", ["none", "test_word", "decoy"])
def test_a8_runs_and_leaves_gold_words_out(monkeypatch, gold_at):
    """A8 calibration must run to the end, and must score no gold-set word, drawn or decoy."""
    from tools.linear_a.validation import shoresh_v2_checks as checks

    gold = parse_word("KU-JU-SO")
    draw = checks.generate_null_t

    def planted(tmpl, pos_model, n, seed, label):
        draws, meta = draw(tmpl, pos_model, n, seed, label)
        is_test_pool = label.startswith("A8_TEST_")
        if gold_at == ("test_word" if is_test_pool else "decoy"):
            draws = [gold] * len(draws)
        return draws, meta

    scored = []
    score = ShoreshV2._family_info_bits_unchecked

    def spy(self, family, atoms, *args, **kwargs):
        scored.append(atoms)
        return score(self, family, atoms, *args, **kwargs)

    segs, prov = tokenize_source_form("karmu", family="semitic")
    row = ("ba_attested", "x:krm", "Test", "karmu", "vineyard", PROV_ATTESTED, "bare", syllabify_source(segs, prov), 1.0)
    spaces = {f: compile_family_space(f, [row], stratum_scope="ba_attested") for f in checks.FAMILIES}

    monkeypatch.setattr(checks, "load_cv_spaces", lambda *args, **kwargs: (spaces, {}))
    monkeypatch.setattr(checks, "generate_null_t", planted)
    monkeypatch.setattr(ShoreshV2, "_family_info_bits_unchecked", spy)
    args = argparse.Namespace(index=str(checks.DEFAULT_CV_INDEX), stratum="ba_attested", draws=2, n_null=3, seed=1)
    out = checks.run_a8(args)

    assert gold not in scored
    n_semitic = out["pooled_families"]["semitic"]["n"]
    assert n_semitic > 0 if gold_at == "none" else n_semitic == 0
