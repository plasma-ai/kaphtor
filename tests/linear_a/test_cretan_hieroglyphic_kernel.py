"""CI guard tests for models/cretan-hieroglyphic-kernel/."""
from __future__ import annotations

import json
import re
import sys
from itertools import pairwise
from pathlib import Path

import pytest

sys.dont_write_bytecode = True

REPO = Path(__file__).resolve().parents[2]
KERNEL_DIR = REPO / "models" / "cretan-hieroglyphic-kernel"
LEDGER_PATH = KERNEL_DIR / "runs" / "ch-kernel-ledger.json"

if str(KERNEL_DIR) not in sys.path:
    sys.path.insert(0, str(KERNEL_DIR))

import ch_kernel


@pytest.mark.data
def test_cretan_hieroglyphic_kernel_ledger_matches_shipped_inputs() -> None:
    """Pinned run ledger must match SHA-256 hashes of all 12 shipped kaphtor input files."""
    assert LEDGER_PATH.exists(), f"Missing pinned run ledger: {LEDGER_PATH}"
    assert ch_kernel.main(["check", "--ledger", str(LEDGER_PATH)]) == 0


@pytest.mark.data
def test_cretan_hieroglyphic_kernel_policy_calibration_and_counts() -> None:
    """Policy guardrails, Linear B calibration gate, View A/D counts, and holdout must match pinned ledger."""
    ledger = json.loads(LEDGER_PATH.read_text(encoding="utf-8"))
    pol = ledger["manifest"]["policy"]
    assert pol["merge_into_linear_a"] is False
    assert pol["promotion_allowed"] is False
    assert pol["exp24_status"] == "EXPLORATORY"
    assert pol["chic_doubtful_signs"] == "end_the_reading"

    # 279 / 164 / 255 before a group with a sign CHIC prints in italics, as doubtful, gave no word; 226 / 134 / 33
    # before PE Hh 017 a opened with a lost sign, [•]-080-057-070 (Tsipopoulou & Hallager 2010, 72); 225 / 32
    # before PK_S_484, Younger's Seal 484, was excluded as a second publication of CHIC_289; 223 / 133 / 29 before
    # PE He 011 a ended in a lost sign, 061-013-[•] (Tsipopoulou & Hallager 2010, 77).
    counts = ledger["corpora_counts"]
    assert counts["exp14_core_signs"] == 16
    assert counts["exp24_exploratory_signs"] == 25
    assert counts["ch_all_non_emblem_types"] == 222
    assert counts["ch_clay_types"] == 132
    assert counts["ch_chic_types"] == 202
    assert counts["ch_post_chic_types"] == 28

    # Linear B calibration gate must pass cleanly
    lb_gate = ledger["ch_calibrate"]["linear_b_full_gate"]
    assert lb_gate["pass"] is True
    assert lb_gate["winner"] == "greek"
    assert lb_gate["greek_p_M"] <= 0.05

    # View A zero-phonetics polarity. 24 transitions (10 pre), 3/10 and 5/10 mapped prefixes before CMS VI Add. 2 a
    # read 049-034-056 as CMS VI.2 (695) prints it, with 049 before 034-056. 25 (14 suf), 6/14 and 7/14 mapped
    # suffixes before PK_S_484 left the corpus, and with it the -092 of 034-056-092 beside 034-056.
    va = ledger["ch_test_i"]["view_a_raw_polarity_all"]
    assert va["n_transitions"] == 24
    assert va["n_pre"] == 11
    assert va["n_suf"] == 13
    assert va["pre_rate"] == 0.4583

    # View D projected bound-affix morphology (strict core & exploratory Exp24)
    vd14 = ledger["ch_test_i"]["view_d_raw_affix_proj_exp14"]
    vd24 = ledger["ch_test_i"]["view_d_raw_affix_proj_exp24"]
    assert vd14["winner_joint_cv"] == "semitic"
    assert vd14["mapped_pre_affix_tokens"] == "4/11"
    assert vd14["mapped_suf_affix_tokens"] == "6/13"
    assert vd24["winner_joint_cv"] == "semitic"
    assert vd24["mapped_pre_affix_tokens"] == "6/11"
    assert vd24["mapped_suf_affix_tokens"] == "7/13"

    # CH-Test L3 corruption curve: on the strict 16-sign core, LA bigram z, exact LA word hits, and Semitic
    # margin all fall strictly at every corruption level (0% -> 10% -> 20% -> 30%).
    l3_14 = ledger["ch_test_l3"]["exp14_corruption_curve"]
    z_14 = [row["mean_la_bigram_z"] for row in l3_14]
    hits_14 = [row["mean_exact_la_word_hits"] for row in l3_14]
    margins_14 = [row["test_i_mean_semitic_margin"] for row in l3_14]
    assert all(a > b for a, b in pairwise(z_14))
    assert all(a > b for a, b in pairwise(hits_14))
    assert all(a > b for a, b in pairwise(margins_14))

    # CHIC -> Post-CHIC out-of-sample holdout. Before 025=te entered the core, Exp24 read 6 post-CHIC types
    # (1/6 exact LA hits, z=+1.73, p=0.0430); adding PE_Hh_016 d (025-056-005 -> te-du-za) gives 7 readable types.
    holdout = ledger["ch_holdout"]
    assert holdout["chic_train_types"] == 202
    assert holdout["post_chic_holdout_types"] == 28
    assert holdout["post_chic_exp24_exact_la_hits"] == "1/7"
    assert holdout["post_chic_bigram_z"] == 1.5
    assert holdout["post_chic_bigram_p"] == 0.0709

    # Honest negative controls must remain surfaced
    assert len(ledger["honest_negative_controls"]) >= 6

    # The guards (--role-gate, --small-corpus-guard) read the corpus the counts above read, doubt rule included
    assert ledger["ch_role_gate"]["slices"]["baseline_all"]["n_types"] == counts["ch_all_non_emblem_types"]
    # (sign counts 86 / 52 when the signs CHIC prints in italics are read as certain; 82 / 87 distinct signs
    # before PE Hh 017 a opened with a lost sign, since 080 stood in no other word; 81 before CMS VI Add. 2 b read
    # 057-005-031 as CMS VI.2 (696) prints it, since 055 stands in no other word but italic ones)
    zipf = ledger["ch_small_corpus_guard"]["corazza_2024_zipf_tail_ablation"]
    assert (zipf["total_distinct_signs"], zipf["signs_retained_ge_threshold"]) == (80, 43)


@pytest.mark.data
def test_cretan_hieroglyphic_kernel_sanitized_public_files() -> None:
    """No private filesystem paths or internal run labels may leak into models/cretan-hieroglyphic-kernel/."""
    forbidden = re.compile(
        r"/Users/|Thera-Knossos-Minos-Paper|kaphtor-bologna-vetting|Desktop/Plasma|\.claude/skills|"
        r"ancient-near-east-research|/tmp/|\bgm\d+\b|\bg3[0-9]\b|Go Minoan #|\bsrc_\d{3}\b|Phase 6|Phase 2\.1",
        re.IGNORECASE,
    )
    for path in KERNEL_DIR.rglob("*"):
        if path.is_file() and "__pycache__" not in path.parts:
            text = path.read_text(encoding="utf-8")
            m = forbidden.search(text)
            assert m is None, f"Forbidden internal string {m.group(0)!r} found in {path}"
