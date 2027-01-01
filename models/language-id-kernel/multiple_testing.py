"""Benjamini-Hochberg and Benjamini-Yekutieli q-values over the suite's Linear A p-values.

Two families are corrected apart:
  - across the tests: one p per test that scores rival languages and has a null, for Semitic on Linear A. A test that
    must clear several nulls enters with the largest of them. Test G scores no rival and Test L reruns D, I and J, so
    neither is counted.
  - within Test J: every tier by every language, each entered with the larger of its grid and concept p.

The p-values come from runs/, or from the named pages for E, F, H and I. BH assumes independent or positively dependent tests, BY any dependence.

Attribution: di Mino
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

RUNS = Path(__file__).resolve().parent / "runs"
ABCD_LEDGER = RUNS / "kaphtor-kernel-linear-a-2027-01-01.json"
B_LEDGER = RUNS / "kober-b-2027-01-01.json"
KL_LEDGER = RUNS / "kernels-kl-2027-01-01.json"
J_HARDENED_LEDGER = RUNS / "auto-anchors-j-hardened-2026-12-17.json"
J_SIX_FAMILY_LEDGER = RUNS / "auto-anchors-j-six-family-2026-12-20.json"
M_LEDGER = RUNS / "transfer-m-2026-12-21.json"

PAGE_P_VALUES = {
    "E": (0.208, "grid", "kernels/e-verbal-frames.md"),
    "F": (0.0001, "grid", "kernels/f-acrophony.md"),
    "H": (0.90, "COMMON8 grid, names only", "kernels/h-onomastics.md"),
    "I": (0.921, "family-wise margin, c12_v3", "kernels/i-morphology.md"),
}


def _load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def q_values(p_values: list[float], *, dependent: bool = False) -> list[float]:
    """Step-up q-values in input order: BH, or BY when `dependent`."""
    m = len(p_values)
    factor = sum(1 / i for i in range(1, m + 1)) if dependent else 1.0
    order = sorted(range(m), key=lambda i: p_values[i])
    out = [0.0] * m
    running = 1.0
    for rank in range(m, 0, -1):
        i = order[rank - 1]
        running = min(running, p_values[i] * m * factor / rank)
        out[i] = running
    return out


def across_tests() -> dict[str, tuple[float, str]]:
    """{test: (p, which null)} for Semitic on Linear A."""
    abcd = _load(ABCD_LEDGER)
    primary = abcd["primary_channels"]
    akkadian = _load(J_HARDENED_LEDGER)["linear_a_vessel_clean_8"]["languages"]["akkadian"]
    dedup = _load(KL_LEDGER)["kernel_k"]["stage_k2_accounting_lid"]["linear_a_accounting_pair_dedup"]
    transfer = _load(M_LEDGER)["m3_transfer"]["linear_a_transfer"]["akkadian_to_semitic_clean7_ultra29"]
    out = {
        "A": (primary["A_word_shape"]["p_perm"], "grid"),
        "B": (_load(B_LEDGER)["primary_channels"]["B_kober_trios"]["p_perm"], "grid, all legal reassignments"),
        "C": (abcd["supporting_channel"]["C_liturgy_ioza2"]["p_max_margin"], "max over families, IO Za 2"),
        "D": (primary["D_anchors"]["languages"]["semitic"]["p_perm"], "grid"),
        "J": (max(akkadian["p_perm_common8"], akkadian["p_concept"]), "grid and concept, CLEAN_8"),
        "K": (dedup["languages"]["semitic"]["p_perm"], "grid, KU-RO and KI-RO"),
        "M": (
            max(transfer["p_left"], transfer["p_right"], transfer["p_dom"], transfer["train_concept_shuffle"]["p_train"]),
            "all four, CLEAN_7 to ULTRA_29",
        ),
    }
    out |= {test: (p, null) for test, (p, null, _) in PAGE_P_VALUES.items()}
    return dict(sorted(out.items()))


def within_j(ledger: Path) -> dict[str, float]:
    """{'tier language': larger of the COMMON8 and concept p} for every Linear A tier of a Test J ledger."""
    data = _load(ledger)
    block = data["runs"]["uncapped"] if "runs" in data else data
    return {
        f"{tier.removeprefix('linear_a_')} {language}": max(d["p_perm_common8"], d["p_concept"])
        for tier, battery in block.items()
        if tier.startswith("linear_a_")
        for language, d in battery["languages"].items()
    }


def table() -> dict:
    tests = across_tests()
    families = {
        "across_tests": {k: p for k, (p, _) in tests.items()},
        "within_j_hardened": within_j(J_HARDENED_LEDGER),
        "within_j_six_family_uncapped": within_j(J_SIX_FAMILY_LEDGER),
    }
    return {
        name: {
            "m": len(ps),
            "rows": [
                {"name": k, "p": p, "q_bh": round(bh, 5), "q_by": round(by, 5)}
                for (k, p), bh, by in zip(
                    ps.items(), q_values(list(ps.values())), q_values(list(ps.values()), dependent=True), strict=True
                )
            ],
        }
        for name, ps in families.items()
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    out = table()
    if args.json:
        print(json.dumps(out, indent=2))
        return 0
    for name, family in out.items():
        print(f"\n=== {name} (m = {family['m']}) ===")
        for row in sorted(family["rows"], key=lambda r: r["p"]):
            print(f"  {row['name']:<32} p={row['p']:.5f}  q_BH={row['q_bh']:.4f}  q_BY={row['q_by']:.4f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
