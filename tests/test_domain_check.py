import unittest

from scripts.domain_check import ROOT, build, recompute


class DomainCheckTests(unittest.TestCase):
    def test_agreement_and_pin_controls(self):
        measures = build()["measures"]
        rows = measures["arms"]
        self.assertGreater(abs(measures["substitute_value"] - measures["baseline_value"]),
                           measures["absolute_tolerance"])
        self.assertEqual([row["verified_rows"] for row in rows], [10, 9, 10, 0, 9])
        self.assertEqual(rows[2]["report_sha256"], rows[3]["report_sha256"])
        self.assertEqual(rows[2]["pin_matches"], True)
        self.assertEqual(rows[3]["report_state"], "rejected")

    def test_success_claim_cannot_hide_a_deviation(self):
        rows = build()["measures"]["arms"]
        declared, inconsistent = rows[1], rows[4]
        self.assertEqual(declared["focal_reason"], "Benchmark reported numerical_failure")
        self.assertEqual(inconsistent["reported_status"], "success")
        self.assertTrue(inconsistent["pin_matches"])
        self.assertEqual(inconsistent["report_state"], "loaded")
        self.assertEqual(inconsistent["focal_reason"], "Incomplete or inconsistent benchmark evidence")
        self.assertEqual(inconsistent["expected_value"], declared["expected_value"])
        self.assertEqual(inconsistent["producer_value"], declared["producer_value"])

    def test_saved_evidence(self):
        self.assertEqual(recompute(), (ROOT / "evidence/domain-check.json").read_bytes())
