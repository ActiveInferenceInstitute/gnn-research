"""Independent small-vector enumeration and adverse examples for the certificate."""

from fractions import Fraction as Q
from itertools import combinations, product
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from sensitivity import classify, delete, render, cell  # noqa: E402


class Sensitivity(unittest.TestCase):
    def test_minimal_omissions(self):
        for n in range(2, 6):
            for vector in product(range(-2, 3), repeat=n):
                total = sum(vector)
                # Enumerate every nonempty retained subset, independent of sorting.
                expected = next(
                    (
                        n - k
                        for k in range(n, 0, -1)
                        if any(
                            sum(subset) * total <= 0
                            for subset in combinations(vector, k)
                        )
                    ),
                    None,
                )
                self.assertEqual(delete(vector)["count"], expected, vector)

    def test_weight_endpoints(self):
        for g, r in product(range(-2, 3), repeat=2):
            kind = classify(g, r)
            for t in (Q(0), Q(1, 4), Q(1), Q(3)):
                if kind == "proposal":
                    self.assertGreater(g - t * r, 0)
                elif kind == "baseline":
                    self.assertLess(g - t * r, 0)
                elif kind == "tie":
                    self.assertEqual(g - t * r, 0)
                elif kind == "recovery-only":
                    self.assertEqual(g - t * r, -t * r)
                else:
                    self.assertEqual(g - Q(g, r) * r, 0)
                    self.assertEqual(
                        g - t * r > 0, t > Q(g, r) if r < 0 else t < Q(g, r)
                    )

    def test_equal_corner(self):
        self.assertEqual(3 - 1 - 1 * (1 + 1), 0)
        self.assertGreater(3 - 1 - Q(999, 1000) * (1 + 1), 0)
        self.assertLess(3 - 1 - Q(1001, 1000) * (1 + 1), 0)

    def test_binary_residue(self):
        result = delete([Q(1), -Q(1), Q(1, 2**80)])
        self.assertEqual(result["count"], 1)
        self.assertEqual(result["total"], str(Q(1, 2**80)))

    def test_regeneration(self):
        data = json.loads((ROOT / "cells.json").read_bytes())
        original = (ROOT / "StudyMargins.lean").read_text()
        self.assertEqual(render(data), original)
        data["gnn-domain-bees"]["primary"]["phases"]["stress"]["gain"] = "1"
        self.assertNotEqual(render(data), original)

    def test_bad_score(self):
        row = dict(scores=[1, 3], recoveries=[0, 0], gain=2, recovery=0)
        with self.assertRaisesRegex(ValueError, "contrast"):
            cell([row] * 512, "min")


if __name__ == "__main__":
    unittest.main()
