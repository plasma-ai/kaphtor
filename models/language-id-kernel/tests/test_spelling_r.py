"""Independent tiny-table oracle and regression checks for Test R."""

import itertools
import json
import sys
import unittest
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import spelling_r as r


class TestTables(unittest.TestCase):
    def test_against_exhaustive_subsets(self):
        edges = [(0, 0), (0, 1), (1, 2), (2, 0), (2, 2)]
        scores = [[1, 0, -1], [0, 1, 0], [-1, 1, 1]]
        expected = {}
        for draw in itertools.combinations(itertools.product(range(3), repeat=2), 5):
            if [sum(i == k for i, j in draw) for k in range(3)] != [2, 1, 2]:
                continue
            if [sum(j == k for i, j in draw) for k in range(3)] != [2, 1, 2]:
                continue
            s = sum(scores[i][j] for i, j in draw)
            expected[s] = expected.get(s, 0) + 1
        self.assertGreater(sum(expected.values()), 1)
        self.assertEqual(r.histogram(edges, scores), expected)

    def test_fixed_and_duplicate(self):
        scores = [[1, 0], [0, 1]]
        edges = [(0, 0), (1, 1)]
        self.assertEqual(r.histogram(edges, scores), {0: 1, 2: 1})
        self.assertEqual(r.histogram(edges, scores, fixed=True), {2: 1})
        with self.assertRaises(ValueError):
            r.histogram(edges + edges, scores)

    def test_inclusive_tail(self):
        self.assertEqual(r.tail(0, {-1: 2, 0: 3, 1: 1}), Fraction(2, 3))

    def test_holm_monotone(self):
        self.assertEqual(
            r.holm([Fraction(1, 100), Fraction(1, 100), Fraction(9, 10)]),
            [Fraction(3, 100), Fraction(3, 100), Fraction(9, 10)],
        )

    def test_cdli_clean(self):
        self.assertEqual(
            list(r.cdli_forms("1. da-ri2-da ki-ki-na# _i-da-da_ LU\n2. %sux a-da-ra\n3. gi-gi-na")),
            ["DA-RI-DA", "KI-KI-NA"],
        )
        self.assertEqual(r.atf_word("ba-da-ru12"), "PA-DA-RU")
        self.assertEqual(r.atf_word("a-ri2-szu"), "A-RI-SU")
        self.assertIsNone(r.atf_word("di-in-gir"))


class TestRelease(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(r.INPUT.read_text())
        cls.out = r.calculate(cls.data)

    def test_reproduce(self):
        self.assertEqual(self.out, json.loads(r.RESULT.read_text()))
        self.assertEqual(len(self.out["screen"]), 30)
        self.assertEqual(len(self.out["readings"]), 12)
        self.assertEqual(len(self.out["paired"]), 26)
        self.assertEqual(len(self.out["checks"]), 4)
        # Only the two full-sample reading tails repeat the screen.
        self.assertEqual(len(self.out["joint"]), 30 + (12 - 2) + 26 + 4)
        self.assertNotIn("readings/fixed/all", self.out["joint"])
        self.assertAlmostEqual(self.out["joint"]["screen/fixed/EbDA"], 0.03893868864935167)
        self.assertAlmostEqual(self.out["paired"]["fixed/LinearB"]["p"], 0.307103, places=6)

    def test_margins_and_sign_of_paired_scores(self):
        for rule in ("fixed", "variable"):
            focal = self.out["screen"][rule + "/EbDA"]
            for rival in set(r.PANELS) - {"EbDA"}:
                key = rule + "/" + rival
                other = self.out["screen"][key]
                diff = self.out["paired"][key]
                self.assertEqual(diff["tables"], focal["tables"])
                self.assertEqual(diff["observed"], focal["observed"] - other["observed"])
                self.assertAlmostEqual(diff["expected"], focal["expected"] - other["expected"])
                self.assertEqual(
                    sum(int(v) for v in diff["histogram"].values()), int(diff["tables"])
                )
        self.assertEqual(self.out["checks"]["fixed/no_mergers"]["observed"], 7)
        self.assertEqual(self.out["checks"]["fixed/CDLI_Ebla"]["observed"], 7)
        self.assertEqual(self.out["checks"]["fixed/no_DA"]["n"], 206)

    def test_known_values(self):
        a = self.out["screen"]["fixed/EbDA"]
        self.assertEqual((a["n"], a["observed"]), (225, 17))
        self.assertAlmostEqual(a["expected"], 9.22568459998668)
        self.assertAlmostEqual(a["p"], 0.0006084170101461198)
        self.assertAlmostEqual(a["adjusted"], 0.01825251030438359)
        self.assertAlmostEqual(self.out["readings"]["fixed/whole"]["adjusted"], 0.06328612717958)
        self.assertEqual(self.out["paired"]["fixed/LinearB"]["observed"], 7)
        self.assertEqual(self.out["readings"]["variable/both"]["observed"], 30)
        self.assertEqual(self.out["checks"]["fixed/no_TY2"]["observed"], 16)
        self.assertEqual(self.out["screen"]["fixed/all"]["observed"], 53)

    def test_bad_mask(self):
        obj = json.loads(r.INPUT.read_text())
        obj["blocks"]["fixed"][0]["cells"][0][0] = -1
        with self.assertRaises(ValueError):
            r.calculate(obj)
