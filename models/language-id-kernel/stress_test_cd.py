"""Stress-test battery for Kernels D (Pre-Linguistic Anchors) and C (Liturgical Cohesion).

Requires SIGNATURE.txt (signed 2026-11-22).
Runs:
  1. Kernel D Leave-One-Anchor-Out (10,000 grid permutations each) + Trade-Loanword Drop ablation.
  2. Kernel C on IO Za 2 alone, Full 33-inscription Libation Formula Family (undamaged distinct types),
     and Formula Family excluding IO Za 2's 7 words (2,000 grid permutations each).

Writes full JSON output to runs/stress-test-cd-2026-11-22.json.

Attribution: di Mino
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
PC = HERE
sys.path.insert(0, str(HERE / "render"))

import anchors_d as ad  # noqa: E402
import c_align as a     # noqa: E402
import c_render as r    # noqa: E402
import liturgy_c as lc  # noqa: E402

SIGNATURE = HERE / "SIGNATURE.txt"


def main() -> int:
    if not SIGNATURE.is_file():
        print("REFUSED: SIGNATURE.txt missing.", file=sys.stderr)
        return 2

    t0 = time.time()
    tables = r.load_tables()
    sign_table = a.load_signs()
    signs = {k for k in sign_table.values() if isinstance(k, tuple)}

    # ---- 1. Kernel D Stress Tests (10,000 grid perms each) ----
    d_runs = {}
    subsets: list[tuple[str, list[tuple[str, str]]]] = [("FULL_8", ad.LINEAR_A_ANCHORS_STRICT)]
    for idx, (form, concept) in enumerate(ad.LINEAR_A_ANCHORS_STRICT):
        subsets.append((f"DROP_{form}", [x for j, x in enumerate(ad.LINEAR_A_ANCHORS_STRICT) if j != idx]))
    # Trade-loanword ablation: drop A-KA-NU, KU-NI-SU, KA-DI (3 classic Levantine trade terms)
    trade3 = {"A-KA-NU", "KU-NI-SU", "KA-DI"}
    subsets.append(("DROP_3_TRADE_LOANS", [x for x in ad.LINEAR_A_ANCHORS_STRICT if x[0] not in trade3]))
    # Arithmetic only (KU-RO, KI-RO)
    subsets.append(("ARITHMETIC_ONLY_2", [x for x in ad.LINEAR_A_ANCHORS_STRICT if x[1] in ("TOTAL", "DEFICIT")]))

    print("=== Kernel D Stress Tests (B=10,000 consonant-grid permutations) ===", flush=True)
    for label, anc in subsets:
        res = ad.run_battery(anc, tables, sign_table, signs, n_perm=10000, seed=20261122)
        sem = res["languages"]["semitic"]
        runner_lang = max(("greek", "anatolian", "hurrian"), key=lambda l: res["languages"][l]["ll"])
        dll = sem["ll"] - res["languages"][runner_lang]["ll"]
        d_runs[label] = {
            "n_anchors": len(anc),
            "winner": res["winner"],
            "sem_ll": sem["ll"],
            "runner_up": runner_lang,
            "dLL": round(dll, 3),
            "sem_z": sem["z_perm"],
            "sem_p": sem["p_perm"],
        }
        print(
            f"  {label:20s} (n={len(anc)}) | winner={res['winner']:9s} | dLL={dll:+6.2f} (vs {runner_lang:9s}) "
            f"| Z_perm={sem['z_perm']:+6.2f} | p_perm={sem['p_perm']:.5f}",
            flush=True,
        )

    # ---- 2. Kernel C Stress Tests (2,000 grid perms each) ----
    all_fam = lc.FORMULA_FAMILY_39
    non_ioza2_fam = lc.FORMULA_FAMILY_EXCL_32
    lms_c, bg_c, def_bg_c = lc.build_inflected_models(k_types=3000, conv="plene")
    c_targets = [
        ("IO_ZA_2_7", lc.IO_ZA_2_STRICT),
        ("CORE_RECURRING_4", lc.CORE_RECURRING_4),
        ("FORMULA_FAMILY_ALL", all_fam),
        ("FORMULA_FAMILY_EXCL_IOZA2", non_ioza2_fam),
    ]
    c_runs = {}
    print(f"\n=== Kernel C Stress Tests (K={lms_c['semitic'].n_types} size-locked, B=2,000 grid perms) ===", flush=True)
    for label, forms in c_targets:
        res_s = lc.eval_slice(
            label, forms, lms_c, bg_c, def_bg_c, sign_table, n_perm=2000, perm_mode="full12", seed=20261218
        )
        c_runs[label] = res_s
        print(
            f"  {label:26s} (n={res_s['n_types']:2d}) | winner={res_s['winner']:9s} "
            f"| SemM={res_s['sem_margin_bits']:+6.2f}b Z={res_s['z_sem_margin']:+5.2f} "
            f"| pSemM={res_s['p_sem_margin']:.5f} pMaxM={res_s['p_max_margin']:.5f} pL1WO={res_s['p_l1wo_margin']:.5f}",
            flush=True,
        )

    out_path = HERE / "runs" / "stress-test-cd-2026-11-22.json"
    record = {
        "seconds": round(time.time() - t0, 1),
        "kernel_d_stress": d_runs,
        "kernel_c_stress": c_runs,
        "formula_family_types": all_fam,
    }
    out_path.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nWrote {out_path} in {record['seconds']}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
