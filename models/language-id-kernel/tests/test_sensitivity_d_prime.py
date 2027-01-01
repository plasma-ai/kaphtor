"""Unit tests for sensitivity_d_prime.py (exploratory Kernel D' sensitivity ladder)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import anchors_d as ad
import c_align as a
import sensitivity_d_prime as sd

LEDGER = Path(sd.__file__).resolve().parent / "runs/kernel-d-sensitivity-2026-11-27.json"


def test_check_refuses_a_ledger_that_differs(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(sd, "run_all", lambda **_: {"tiers": {}})
    ledger = tmp_path / "ledger.json"
    monkeypatch.setattr(sys, "argv", ["sensitivity_d_prime.py", "--check", str(ledger)])
    ledger.write_text(json.dumps({"tiers": {}}, indent=2) + "\n", encoding="utf-8")
    assert sd.main() == 0
    ledger.write_text(json.dumps({"tiers": {"D_BASE_8": {}}}, indent=2) + "\n", encoding="utf-8")
    assert sd.main() == 1
    assert "DRIFT" in capsys.readouterr().err


def test_clean_tiers_exclude_kapa_and_respect_strict_lb():
    sign_table = a.load_signs()
    for name, anc, pa3_folded, _ in sd.TIERS:
        if name != "D_EXT_13_WITH_KAPA":
            assert all(w != "KA-PA" for w, _ in anc), f"KA-PA leaked into clean tier {name}"
        if not pa3_folded:
            for w, _ in anc:
                ks = a.keys(w, sign_table)
                assert all(isinstance(k, tuple) and len(k) == 2 for k in ks), f"Non-strict sign in {name}: {w}"
    # K-free subsets must hold zero K-series signs
    st_pa3 = dict(sign_table)
    st_pa3["PA3"] = ("P", "a")
    for w, _ in sd.D_DROPK_STRICT_4 + sd.D_DROPK_PA3_6:
        ks = a.keys(w.replace("₃", "3"), st_pa3)
        assert all(k[0] != "K" for k in ks), f"K-series sign leaked into {w}"


def test_sensitivity_ladder_reproduces_and_beats_rivals():
    res = sd.run_all(n_perm=200, seed=20261122)
    assert res["_meta"]["synsets"] == "anchors_d.SYNSETS"
    assert len(res["_meta"]["anchors_d_sha256"]) == 64

    t = res["tiers"]
    # Exact match to Kernel D. The normalized likelihood moved it from 11.7169, and kados and aganni from 13.5845.
    assert abs(t["D_BASE_8"]["delta_ll"] - 12.3741) < 1e-3

    # The margins do not depend on n_perm, so every tier must match the ledger that its page prints
    pinned = json.loads(LEDGER.read_text(encoding="utf-8"))["tiers"]
    assert set(t) == set(pinned)
    for name, tier in pinned.items():
        for key in ("winner", "runner_up", "delta_ll", "bf"):
            assert t[name][key] == tier[key], (name, key)
        assert t[name]["winner"] == "semitic"
        assert t[name]["languages"]["semitic"]["p_perm"] <= 0.05, name
    # Strict-LB ablations hold without PA3 or KA-PA
    assert t["D_STRICT_9"]["bf"] > 250_000
    assert t["D_STRICT_9"]["languages"]["semitic"]["p_perm"] <= 0.01
    assert t["D_NO_LOANS_STRICT_6"]["bf"] > 1000
    # The eight anchors are those signed; each slot has 4 to 7 words, the same number in every rival
    assert len(ad.LINEAR_A_ANCHORS_STRICT) == 8
    for concept, by_lang in ad.SYNSETS.items():
        sizes = {lang: len(words) for lang, words in by_lang.items()}
        assert all(4 <= n <= 7 for n in sizes.values()), (concept, sizes)
        assert len({n for lang, n in sizes.items() if lang != "semitic"}) == 1, (concept, sizes)
