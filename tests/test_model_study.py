"""Check the audit lattice against a separate truth table."""
import json
import unittest
from collections import Counter
from functools import lru_cache

from scripts.model_study import ROOT, recompute


@lru_cache
def study():
    return json.loads(recompute())


class ReceiptCrossTests(unittest.TestCase):
    def test_full_cartesian_product(self):
        cases = study()["runs"]
        self.assertEqual(len(cases), 160)
        pairs = Counter((r["report"], r["receipt"]) for r in cases)
        self.assertEqual(len(pairs), 16)
        self.assertEqual(set(pairs.values()), {10})
        self.assertEqual(len({(r["case"], r["report"], r["receipt"]) for r in cases}), 160)

    def test_fault_precedence_and_untouched_rows(self):
        for r in study()["runs"]:
            receipt = r["receipt"]
            expected = {"missing": "absent", "malformed": "invalid"}.get(
                receipt, "externally_verified" if receipt == r["report"] == "intact" else "unverified"
            )
            self.assertEqual(r["target"], expected)
            self.assertEqual(r["other_verified"], 0 if r["report"] == "stale" else 9)
            self.assertEqual(r["complete"], expected == "externally_verified")

    def test_controlled_outcome_counts(self):
        self.assertEqual(Counter(r["target"] for r in study()["runs"]),
                         dict(absent=40, invalid=40, unverified=70, externally_verified=10))
        self.assertEqual(study(), json.loads((ROOT / "evidence/model-study.json").read_bytes()))
