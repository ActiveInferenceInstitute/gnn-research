import json
import unittest
from pathlib import Path

from scripts.extension import recompute


class TemporalReceiptStudyTests(unittest.TestCase):
    def test_exhaustive_factorial_and_boundary(self):
        raw = recompute()
        trials = json.loads(raw)["scenarios"]
        self.assertEqual(len(trials), 24)
        self.assertEqual(len({(r["observed_at"], r["pin_matches"]) for r in trials}), 24)
        for row in trials:
            expected = 10 if row["pin_matches"] and row["age_days"] >= 0 else 0
            self.assertEqual(row["verified"], expected)
            self.assertEqual(
                row["verified_under_30_day_policy"], expected if row["age_days"] <= 30 else 0,
            )
        self.assertEqual(raw, Path("evidence/extension.json").read_bytes())
