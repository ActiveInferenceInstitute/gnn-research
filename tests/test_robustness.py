import json
import unittest

from scripts.paper_data import PLAN, receipt
from scripts.robustness import ROOT, case, measure


class ReportRobustnessTests(unittest.TestCase):
    def test_pinned_report_changes_have_local_or_global_scope(self):
        result = measure()
        self.assertEqual(result["panel"]["values"], [10, 9, 10, 9, 0, 0])
        intact, drift, edge, above, duplicate, stale = result["scenarios"]
        self.assertEqual(edge["verified_cases"], intact["verified_cases"])
        self.assertEqual(drift["verified_cases"], intact["verified_cases"][1:])
        self.assertEqual(above["verified_cases"], drift["verified_cases"])
        for scenario in (drift, above):
            self.assertEqual(scenario["report_state"], "loaded")
            self.assertEqual(scenario["counts"]["unverified"], 1)
        for scenario in (duplicate, stale):
            self.assertEqual(scenario["report_state"], "rejected")
            self.assertEqual(scenario["counts"]["unverified"], 10)
        self.assertEqual(result, json.loads((ROOT / "evidence" / "robustness.json").read_bytes()))

    def test_checkout_digest_tracks_each_observed_value(self):
        from hashlib import sha256

        from scripts.paper_data import encode

        example = receipt(PLAN[2])
        scenarios = measure()["scenarios"]
        for index, delta in ((0, 0), (2, 1e-12), (3, 2e-12)):
            example["metrics"]["repeat_net"] = delta
            self.assertEqual(scenarios[index]["example_sha256"], sha256(encode(example)).hexdigest())

    def test_fixture_layers_are_independent_objects(self):
        row = case(receipt(PLAN[2]))
        row["fixture"]["metrics"]["repeat_net"]["expected"] = 0.5
        self.assertEqual(row["receipt"]["metrics"]["repeat_net"]["expected"], 0)
        self.assertEqual(row["metrics"]["repeat_net"]["expected"], 0)
        self.assertEqual(row["checkout"]["example"]["metrics"]["repeat_net"]["expected"], 0)
