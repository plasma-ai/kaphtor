"""Tests for the deterministic zero-LLM Linear A sign auditor & unread-sign narrower."""
from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

import pytest

from tools.core import sign_audit_core as sac
from tools.linear_a import sign_audit as cli
from tools.paths import CACHE, DATA


@pytest.mark.unit
def test_parse_cv_value_and_grid_dedup():
    assert sac.parse_cv_value("ḤA") == ("ḥ", "a")
    assert sac.parse_cv_value("/lu/") == ("l", "u")
    assert sac.parse_cv_value("/ṯu/, /zu/") == ("ṯ", "u")
    assert sac.parse_cv_value("ʿA") == ("ʿ", "a")
    assert sac.parse_cv_value("IN") == ("n", "i")
    assert sac.parse_cv_value("AU") == ("w", "a")
    assert sac.parse_cv_value("A") == (None, "a")

    rej = {"*301": [{"value": "se", "reason": "Goal 11 failed"}]}
    grid = sac.build_candidate_grid("*301", rejected_values=rej, extra_candidates=["ḤA", "QI"])
    labels = [c.label for c in grid]
    assert len(grid) >= 70
    assert len({(c.consonant, c.vowel) for c in grid}) == len(grid)
    se_cell = next(c for c in grid if c.label == "SE")
    assert se_cell.rejected_reason == "Goal 11 failed"
    assert "ḤA" in labels


@pytest.mark.unit
def test_loso_quarantines_coupled_words():
    """Words containing a second non-conventional sign must return None so they never enter primary LOSO scoring."""
    registry = {}
    cand = sac.CandidateCV(label="ṬA", consonant="ṭ", vowel="a", series="T")
    # DA-SI-*118 has only strict-LB signs beside *118 -> accepted
    rs_clean = sac.loso_word_readings("DA-SI-*118", "*118", cand, registry)
    assert rs_clean is not None
    assert rs_clean[0][-1] == ("ṭ", "a")
    # *21F-*118 has a second proposed sign (*21F) -> quarantined (None)
    assert sac.loso_word_readings("*21F-*118", "*118", cand, registry) is None


@pytest.mark.unit
def test_alternation_frames_and_fisher_combine():
    dummy_ctx = SimpleNamespace(
        intact_word_docs={
            "DU-*314-RE": ["KOZa1"],
            "DU-PU2-RE": ["PKZa11"],
            "A-TA-I-*301-WA-JA": ["IOZa2"],
            "A-TA-I-NA-WA-JA": ["SYN1"],
        },
        intact_word_sites={
            "DU-*314-RE": ["Kophinas"],
            "DU-PU2-RE": ["Palaikastro"],
            "A-TA-I-*301-WA-JA": ["Iouktas"],
            "A-TA-I-NA-WA-JA": ["Iouktas"],
        },
    )
    alts = sac.find_alternation_frames(dummy_ctx, "*314")  # type: ignore[arg-type]
    assert alts["n_alternations"] == 1
    assert alts["partner_signs"]["PU2"] == 1
    assert alts["pairs"][0]["cross_site_only"] is True

    # Fisher combine sanity: two independent p=0.05 combine well below 0.05
    p_comb = sac.fisher_combine([0.05, 0.05])
    assert p_comb is not None and p_comb < 0.02


@pytest.mark.unit
def test_cli_refuses_writing_into_data_dir(tmp_path: Path):
    with pytest.raises(ValueError, match="inside"):
        cli._write_outputs(DATA / "linear-a", "bad", {"mode": "test"})
    jp, mp = cli._write_outputs(tmp_path, "ok", {"mode": "test", "seed": 1})
    assert jp.exists() and mp.exists()


@pytest.mark.data
def test_anti_circularity_firewall_never_opens_lexicon(monkeypatch: pytest.MonkeyPatch):
    """Blind context initialization & sign audit MUST NEVER read lexicon.json, translations.json, or onomasticon.json."""
    if not (CACHE / "root_index.sqlite").exists():
        pytest.skip("root_index.sqlite not built yet")

    forbidden = {"lexicon.json", "translations.json", "onomasticon.json"}
    orig_read_text = Path.read_text
    orig_read_bytes = Path.read_bytes

    def guarded_read_text(self: Path, *args, **kwargs):
        assert self.name not in forbidden, f"ANTI-CIRCULARITY VIOLATION: opened {self}"
        return orig_read_text(self, *args, **kwargs)

    def guarded_read_bytes(self: Path, *args, **kwargs):
        assert self.name not in forbidden, f"ANTI-CIRCULARITY VIOLATION: opened {self}"
        return orig_read_bytes(self, *args, **kwargs)

    monkeypatch.setattr(Path, "read_text", guarded_read_text)
    monkeypatch.setattr(Path, "read_bytes", guarded_read_bytes)

    ctx = sac.build_audit_context(enable_ane=False)
    dossier = sac.audit_single_sign(ctx, "*314", proposed_value="ḤA", n_perm=20, top_k_deep=2)
    assert dossier["sign"] == "*314"
    assert dossier["phonemic_sweep"]["n_strict_lb_words"] >= 2
    assert dossier["phonemic_sweep"]["proposed_summary"] is not None


@pytest.mark.data
def test_calibration_gate_passes():
    if not (CACHE / "root_index.sqlite").exists():
        pytest.skip("root_index.sqlite not built yet")
    ctx = sac.build_audit_context(enable_ane=False)
    cal = sac.run_calibration_gate(ctx, n_perm=30, seed=sac.DEFAULT_SEED)
    assert cal["gate_1_lb_roc_separation"]["pass"] is True
    assert cal["gate_2_corazza_fraction_properness"]["pass"] is True
    assert cal["overall_pass"] is True
