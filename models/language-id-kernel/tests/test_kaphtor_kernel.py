"""Unit tests for kaphtor_kernel.py (manifest, theta_95, Stouffer Z, and SIGNATURE.txt safety gate)."""
from __future__ import annotations

import math
import subprocess
import sys
from pathlib import Path

import kaphtor_kernel as kk


def test_percentile_and_stouffer():
    assert math.isclose(kk.percentile([0.1, 0.2, 0.3, 0.4, 0.5], 0.95), 0.48)
    assert math.isclose(kk.stouffer_z([3.0, 3.0, 3.0]), 3.0 * math.sqrt(3.0))


def test_manifest_covers_core_files():
    m = kk.build_manifest()
    assert any(k.endswith("kaphtor_kernel.py") for k in m)
    assert any(k.endswith("kober_b.py") for k in m)
    assert any(k.endswith("anchors_d.py") for k in m)
    assert all(len(v) == 64 for v in m.values())


def test_run_refuses_without_signature(tmp_path: Path, monkeypatch):
    monkeypatch.setattr(kk, "SIGNATURE", tmp_path / "NO_SIGNATURE.txt")
    rc = kk.cmd_run(n_perm_d=10, n_perm_ab=2, n_perm_c=2, draws=1)
    assert rc == 2


def test_run_refuses_each_calibration_that_calibrate_rejects(tmp_path: Path, monkeypatch):
    signature = tmp_path / "SIGNATURE.txt"
    signature.write_text("signed", encoding="utf-8")
    monkeypatch.setattr(kk, "SIGNATURE", signature)

    def reached_linear_a():
        raise AssertionError("Linear A was read after a failed calibration")

    monkeypatch.setattr(kk, "load_linear_a_strict_words", reached_linear_a)
    rival = {"ll": -25.0, "z_perm": 3.0, "p_perm": 0.01}
    good = {"ll": -11.0, "z_perm": 8.0, "p_perm": 0.0001}
    failures = (
        ("semitic", good),
        ("greek", good | {"p_perm": 0.002}),
        ("greek", good | {"ll": -21.0}),
        ("greek", good | {"z_perm": 4.0}),
    )
    for winner, greek in failures:
        languages = {"greek": greek, "semitic": rival, "anatolian": rival, "hurrian": rival}
        result = {"winner": winner, "languages": languages}
        monkeypatch.setattr(kk.ad, "run_battery", lambda *a, _r=result, **k: _r)
        assert kk.cmd_calibrate(n_perm_d=10) == 1
        assert kk.cmd_run(n_perm_d=10, n_perm_ab=2, n_perm_c=2, draws=1) == 3


def test_cli_manifest_and_calibrate_smoke():
    proc = subprocess.run(
        [sys.executable, str(kk.HERE / "kaphtor_kernel.py"), "calibrate", "--n-perm", "1000"],
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 0, proc.stderr
    assert "PASS=True" in proc.stdout
