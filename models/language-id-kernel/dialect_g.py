"""Kernel G: a description of five variant spellings in the libation formula (common formula vs. PK Za 11, 10 and 12).

Four sign substitutions, each with a Northwest Semitic parallel (y- > ʾ- glide loss, *-aya > -ē monophthongization,
*ṯ > š/t, mimation expansion -MA -> -MI-NA), cover all five pairs; random bundles of four substitutions almost never do.

The result is descriptive and no test of significance. The four rules were written from the same five pairs they are
scored on, so a full score is expected, and `p_perm` measures how rarely a random bundle does as well as one chosen to
fit. One pair rests on a restored form. Without it there are four pairs and three rules. The null counts are nearly
all zero, so `z_perm` is no normal deviate. No rival language is scored.

Attribution: di Mino
"""
from __future__ import annotations

import argparse
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "render"))
import c_align as a  # noqa: E402

SIGNATURE = HERE / "SIGNATURE.txt"

# Common-formula and variant forms; U-NA-RU-KA-NA-SI is a restoration, attested nowhere in full
PALAIKASTRO_PAIRS: list[tuple[str, str, str]] = [
    ("JA-SA-SA-RA-ME", "A-SA-SA-RA-ME", "initial_glide_loss"),
    ("JA-DI-KI-TU", "A-DI-KI-TE-TE", "initial_glide_loss"),
    ("A-TA-I-*301-WA-JA", "A-TA-I-*301-WA-E", "diphthong_contraction"),
    ("U-NA-RU-KA-NA-SI", "U-NA-RU-KA-NA-TI", "interdental_isogloss"),
    ("I-PI-NA-MA", "I-PI-NA-MI-NA", "enclitic_expansion"),
]

# Written from the pairs above, each with its Northwest Semitic parallel (common form -> variant)
NWS_ISOGLOSS_RULES: set[tuple[tuple[str, str], tuple[str, str]]] = {
    (("J", "a"), ("", "a")),   # initial y- > ʾ- (Amarna Canaanite / Phoenician glide reduction)
    (("J", "a"), ("", "e")),   # *-aya > -ē monophthongization (Phoenician contraction)
    (("S", "i"), ("T", "i")),  # *ṯ > š vs. t (Canaanite/Phoenician interdental split)
    (("M", "a"), ("M", "i")),  # bound mimation vowel raising before -NA
}


def extract_diff_pairs(pairs: list[tuple[str, str, str]], sign_table: dict) -> list[tuple[tuple[str, str], tuple[str, str]]]:
    """Extract the first differing (central_key, pk_key) pair for each minimal pair."""
    diffs = []
    for c_word, pk_word, _ in pairs:
        ck = a.keys(c_word, sign_table)
        pk = a.keys(pk_word, sign_table)
        # Find differing sign positions (aligning from start if prefix differs, else from end)
        found = None
        for x, y in zip(ck, pk):
            if x != y and isinstance(x, tuple) and isinstance(y, tuple):
                found = (x, y)
                break
        if found is None and len(ck) != len(pk):
            for x, y in zip(reversed(ck), reversed(pk)):
                if x != y and isinstance(x, tuple) and isinstance(y, tuple):
                    found = (x, y)
                    break
        if found:
            diffs.append(found)
    return diffs


def run_dialect_test(n_perm: int = 10000, seed: int = 20261122) -> dict:
    sign_table = a.load_signs()
    valid_keys = sorted({k for k in sign_table.values() if isinstance(k, tuple)})
    diffs = extract_diff_pairs(PALAIKASTRO_PAIRS, sign_table)
    obs_hits = sum(d in NWS_ISOGLOSS_RULES for d in diffs)
    rule_size = len(NWS_ISOGLOSS_RULES)

    # Null: 10,000 random phonological rule bundles of exact size `rule_size` over valid CV keys
    rng = random.Random(seed)
    ge = 0
    perm_hits = []
    for _ in range(n_perm):
        # Draw rule_size random distinct ordered (k1 != k2) substitution rules
        rules = set()
        while len(rules) < rule_size:
            k1, k2 = rng.sample(valid_keys, 2)
            rules.add((k1, k2))
        h = sum(d in rules for d in diffs)
        perm_hits.append(h)
        if h >= obs_hits:
            ge += 1
    mean = sum(perm_hits) / len(perm_hits)
    sd = math.sqrt(sum((x - mean) ** 2 for x in perm_hits) / len(perm_hits)) or 1e-9
    return {
        "n_pairs": len(diffs),
        "rule_bundle_size": rule_size,
        "obs_hits": obs_hits,
        "perm_mean": round(mean, 5),
        "z_perm": round((obs_hits - mean) / sd, 3),
        "p_perm": round((1 + ge) / (n_perm + 1), 5),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n-perm", type=int, default=10000)
    args = ap.parse_args()
    if not SIGNATURE.is_file():
        print("REFUSED: SIGNATURE.txt missing.", file=sys.stderr)
        return 2
    res = run_dialect_test(n_perm=args.n_perm)
    print(
        f"=== Kernel G (libation-formula variants, B={args.n_perm}; descriptive, rules written from the pairs) ===\n"
        f"  hits={res['obs_hits']}/{res['n_pairs']} (rule_size={res['rule_bundle_size']}) "
        f"| perm_mean={res['perm_mean']:.5f} | Z_perm={res['z_perm']:+.2f} | p_perm={res['p_perm']:.5f}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
