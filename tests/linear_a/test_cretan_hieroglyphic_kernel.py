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

    # 279 / 164 / 255 before a group with a sign CHIC prints in italics, as doubtful, gave no word.
    counts = ledger["corpora_counts"]
    assert counts["exp14_core_signs"] == 15
    assert counts["exp24_exploratory_signs"] == 24
    assert counts["ch_all_non_emblem_types"] == 226
    assert counts["ch_clay_types"] == 134
    assert counts["ch_chic_types"] == 202
    assert counts["ch_post_chic_types"] == 33

    # Linear B calibration gate must pass cleanly
    lb_gate = ledger["ch_calibrate"]["linear_b_full_gate"]
    assert lb_gate["pass"] is True
    assert lb_gate["winner"] == "greek"
    assert lb_gate["greek_p_M"] <= 0.05

    # View A zero-phonetics polarity
    va = ledger["ch_test_i"]["view_a_raw_polarity_all"]
    assert va["n_transitions"] == 24
    assert va["n_pre"] == 10
    assert va["n_suf"] == 14
    assert va["pre_rate"] == 0.4167

    # View D projected bound-affix morphology (strict core & exploratory Exp24)
    vd14 = ledger["ch_test_i"]["view_d_raw_affix_proj_exp14"]
    vd24 = ledger["ch_test_i"]["view_d_raw_affix_proj_exp24"]
    assert vd14["winner_joint_cv"] == "semitic"
    assert vd14["mapped_pre_affix_tokens"] == "3/10"
    assert vd14["mapped_suf_affix_tokens"] == "6/14"
    assert vd24["winner_joint_cv"] == "semitic"
    assert vd24["mapped_pre_affix_tokens"] == "5/10"
    assert vd24["mapped_suf_affix_tokens"] == "7/14"

    # CH-Test L3 corruption curve: on the strict core, LA bigram z and exact LA word hits fall at every level,
    # and the uncorrupted margin exceeds every corrupted one (the margin itself levels off after 10%).
    l3_14 = ledger["ch_test_l3"]["exp14_corruption_curve"]
    z_14 = [row["mean_la_bigram_z"] for row in l3_14]
    hits_14 = [row["mean_exact_la_word_hits"] for row in l3_14]
    margins_14 = [row["test_i_mean_semitic_margin"] for row in l3_14]
    assert all(a > b for a, b in pairwise(z_14))
    assert all(a > b for a, b in pairwise(hits_14))
    assert all(margins_14[0] > m for m in margins_14[1:])

    # CHIC -> Post-CHIC out-of-sample holdout
    holdout = ledger["ch_holdout"]
    assert holdout["chic_train_types"] == 202
    assert holdout["post_chic_holdout_types"] == 33
    assert holdout["post_chic_bigram_p"] <= 0.05

    # Honest negative controls must remain surfaced
    assert len(ledger["honest_negative_controls"]) >= 6

    # The guards (--role-gate, --small-corpus-guard) read the corpus the counts above read, doubt rule included
    assert ledger["ch_role_gate"]["slices"]["baseline_all"]["n_types"] == counts["ch_all_non_emblem_types"]
    # (sign counts 87 / 52 when the signs CHIC prints in italics are read as certain)
    zipf = ledger["ch_small_corpus_guard"]["corazza_2024_zipf_tail_ablation"]
    assert (zipf["total_distinct_signs"], zipf["signs_retained_ge_threshold"]) == (82, 43)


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
