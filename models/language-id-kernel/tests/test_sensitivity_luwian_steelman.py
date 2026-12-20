"""Unit tests for sensitivity_luwian_steelman.py (open-data Luwian steelman study)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

KERNEL_DIR = Path(__file__).resolve().parents[1]
if str(KERNEL_DIR) not in sys.path:
    sys.path.insert(0, str(KERNEL_DIR))
if str(KERNEL_DIR / "render") not in sys.path:
    sys.path.insert(0, str(KERNEL_DIR / "render"))

import anchors_d as ad                 # noqa: E402
import c_render as r                   # noqa: E402
import lid                             # noqa: E402
import sensitivity_luwian_steelman as sls  # noqa: E402

LEDGER = KERNEL_DIR / "runs" / "luwian-steelman-sensitivity-2026-11-30.json"


def test_open_anatolian_inputs_load_and_cover_all_ten_concepts() -> None:
    tables, signs = r.load_tables(), lid.sign_keys()
    seals = sls.load_bonus_scriba_names(tables, signs)
    hdn = sls.load_hdn_names(tables, signs)
    assert len(seals) >= 200
    assert len(hdn) >= 700

    rows = sls.load_open_anatolian_lexicon_rows()
    assert len(rows) >= 9000

    # Frozen baseline anchors remain untouched
    assert len(ad.LINEAR_A_ANCHORS_STRICT) == 8


@pytest.mark.data
def test_steelman_open_study_calibrates_and_matches_pinned_ledger() -> None:
    pinned = json.loads(LEDGER.read_text(encoding="utf-8"))
    assert pinned["_meta"]["frozen_baselines_unchanged"] is True

    # Fast smoke check on live scoring functions (B=100 perms)
    tables, signs = r.load_tables(), lid.sign_keys()
    kh = sls.run_kernel_h_steelman(tables, signs, n_perm=100)
    assert kh["fortified_high_budget"]["budget_per_arm"] == 982
    assert kh["fortified_high_budget"]["bits"]["luwian_seals_plus_hdn"] < kh["fortified_high_budget"]["bits"]["anatolian_hittite_proxy"]
    assert kh["fortified_split_arms"]["winner"] == "levant_semitic"

    kj = sls.run_kernel_j_open_steelman(tables, signs, n_perm=100)
    assert kj["open_anatolian_concepts_covered"] == 10
    # 63 clean hits after removing 'finished|complete|end' antonym false positives from DEFICIT (was 67)
    assert kj["open_anatolian_total_hits"] == 63
    # Linear B calibration must identify Greek first and register Anatolian as IE cousin runner-up
    lb = kj["batteries"]["LB_ANCHORS_EXT9_calibration"]
    assert lb["winner"] == "greek"
    assert lb["runner_up"] == "anatolian"
    # Linear A must identify Semitic first while open Anatolian fails concept shuffle
    la9 = kj["batteries"]["LA_DEDUP_9"]
    assert la9["winner"] == "semitic"
    assert la9["languages"]["anatolian"]["p_concept"] > 0.5

    # Pinned ledger hashes still match current shipped files
    assert pinned["_meta"]["bonus_scriba_sha256"] == sls._sha256(sls.BONUS_SCRIBA)
    assert pinned["_meta"]["hdn_list_sha256"] == sls._sha256(sls.HDN_LIST)
    assert pinned["_meta"]["tlhdig_lemmas_sha256"] == sls._sha256(sls.TLHDIG_LEMMAS)
