import json
import subprocess
import sys
import tempfile
import unittest
from datetime import date
from hashlib import sha256
from pathlib import Path

from contract import FILTER_METRICS
from dispatch import PLAN, ROOT
from receipts import BenchmarkPin, check_receipts

DATE = date(2026, 12, 15)


def encode(value: object) -> bytes:
    return (json.dumps(value, sort_keys=True) + "\n").encode("utf-8")


def fixture() -> dict:
    return {
        "schema": "gnn-research/reference-v1",
        "repository": "gnn-swarm-choice",
        "case": "01-swarm-choice",
        "stage": "synthetic",
        "source_sha256": "c" * 64,
        "metrics": {"repeat_net": 0, "fresh_net": 0, "stop_net": 0},
    }


def successful_case(envelope: dict) -> dict:
    identity = {k: v for k, v in envelope.items() if k != "metrics"}
    scores = {k: {"expected": v, "observed": v, "tolerance": 1e-12, "deviation": 0}
              for k, v in envelope["metrics"].items()}
    verdict = {"status": "success", "reason": None, "observed_identity": identity, "metrics": scores}
    digest = sha256(encode(envelope)).hexdigest()
    layer = verdict | {"sha256": digest}
    return verdict | {
        "case": identity["case"], "repository": identity["repository"],
        "expected_identity": identity, "source_sha256": identity["source_sha256"],
        "receipt_sha256": digest, "checkout_revision": "a" * 40, "checkout_dirty": False,
        "fixture": verdict, "receipt": layer,
        "checkout": {"revision": "a" * 40, "dirty": False, "status": "success",
                     "source_sha256": identity["source_sha256"], "reason": None,
                     "example": layer},
    }


class ReceiptTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.receipt = self.root / "gnn-swarm-choice.json"
        self.raw = encode(fixture())
        self.report = {
            "schema": "gnn-benchmarks/evaluation-v1",
            "mode": "checkout_and_receipts",
            "evaluator_revision": "b" * 40,
            "evaluator_version": "1.0.0",
            "evaluator_dirty": False,
            "observed_at": "2026-12-15T12:00:00Z",
            "tolerance": 1e-12,
            "cases": [successful_case(fixture())],
        }

    def pin(self) -> BenchmarkPin:
        path = self.root / "benchmark.json"
        raw = encode(self.report)
        path.write_bytes(raw)
        return BenchmarkPin(path, "b" * 40, sha256(raw).hexdigest())

    def check(self, pin=None, *, fixture_only=False):
        return check_receipts(PLAN, self.root, DATE, pin=pin, fixture_only=fixture_only)

    def test_missing_directory_and_empty_receipts(self):
        for root in (self.root, self.root / "missing"):
            with self.subTest(root=root.name):
                report = check_receipts(PLAN, root, DATE)
                self.assertEqual(report["counts"]["absent"], 10)
                self.assertFalse(report["complete"])

    def test_partial_receipts_and_benchmark_report(self):
        self.receipt.write_bytes(self.raw)
        report = self.check()
        self.assertEqual(report["counts"], {
            "absent": 9, "invalid": 0, "unverified": 1, "externally_verified": 0,
        })
        report = self.check(self.pin())
        self.assertEqual(report["counts"]["externally_verified"], 1)
        self.assertEqual(report["rows"][0]["checkout_revision"], "a" * 40)
        self.assertFalse(report["complete"])

    def test_malformed_digest_and_stale_schema(self):
        for replacement in (
            {"source_sha256": "../escape"}, {"schema": "gnn-research/reference-v0"},
        ):
            with self.subTest(replacement=replacement):
                self.receipt.write_bytes(encode(fixture() | replacement))
                self.assertEqual(self.check()["counts"]["invalid"], 1)

    def test_modified_report_fails_pin(self):
        self.receipt.write_bytes(self.raw)
        pin = self.pin()
        pin.path.write_bytes(pin.path.read_bytes() + b" ")
        report = self.check(pin)
        self.assertIn("digest", report["benchmark"]["reason"])
        self.assertEqual(report["counts"]["unverified"], 1)

    def test_raw_receipt_mismatch(self):
        self.receipt.write_bytes(self.raw + b" ")
        report = self.check(self.pin())
        self.assertEqual(report["counts"]["unverified"], 1)
        self.assertIn("receipt digest", report["rows"][0]["reason"])

    def test_dirty_wrong_mode_bad_identity_old_or_failed_report(self):
        self.receipt.write_bytes(self.raw)
        for field, value in (
            ("mode", "fixtures"),
            ("mode", "checkout"),
            ("mode", "receipts"),
            ("evaluator_dirty", True),
            ("evaluator_revision", "c" * 40),
            ("schema", "gnn-benchmarks/evaluation-v0"),
            ("observed_at", "2026-12-16T12:00:00Z"),
        ):
            with self.subTest(field=field, value=value):
                base = self.report
                self.report = self.report | {field: value}
                self.assertEqual(self.check(self.pin())["counts"]["unverified"], 1)
                self.report = base
        row = self.report["cases"][0]
        for field, value in (
            ("checkout_dirty", True),
            ("observed_identity", None),
            ("source_sha256", "d" * 64),
            ("status", "numerical_failure"),
            ("reason", "unexpected failure"),
        ):
            with self.subTest(field=field, value=value):
                self.report["cases"] = [row | {field: value}]
                self.assertEqual(self.check(self.pin())["counts"]["unverified"], 1)

    def test_short_success_summary_cannot_certify_a_case(self):
        self.receipt.write_bytes(self.raw)
        row = self.report["cases"][0]
        for key in ("fixture", "receipt", "checkout", "expected_identity", "metrics"):
            with self.subTest(missing=key):
                self.report["cases"] = [{k: v for k, v in row.items() if k != key}]
                self.assertEqual(self.check(self.pin())["counts"]["unverified"], 1)

    def test_mismatched_layers_and_metric_records_fail_closed(self):
        self.receipt.write_bytes(self.raw)
        faults = [
            ("checkout", "revision", "c" * 40),
            ("checkout", "dirty", True),
            ("checkout", "example", None),
            ("fixture", "status", "invalid"),
            ("receipt", "sha256", "f" * 64),
            ("receipt", "metrics", {}),
        ]
        for layer, field, value in faults:
            with self.subTest(layer=layer, field=field):
                row = json.loads(encode(successful_case(fixture())))
                row[layer][field] = value
                self.report["cases"] = [row]
                self.assertEqual(self.check(self.pin())["counts"]["unverified"], 1)
        for wrong in (True, 0.8, -2, "0"):
            row = successful_case(fixture())
            row["metrics"]["repeat_net"]["observed"] = wrong
            self.report["cases"] = [row]
            self.assertEqual(self.check(self.pin())["counts"]["unverified"], 1)
        self.report["tolerance"] = 0.01
        self.report["cases"] = [successful_case(fixture())]
        self.assertEqual(self.check(self.pin())["counts"]["unverified"], 1)

    def test_duplicate_benchmark_case_fails_closed(self):
        self.receipt.write_bytes(self.raw)
        self.report["cases"] *= 2
        report = self.check(self.pin())
        self.assertEqual(report["counts"]["unverified"], 1)
        self.assertIn("Duplicate", report["benchmark"]["reason"])

    def test_fixture_mode_cannot_promote_valid_receipt(self):
        self.receipt.write_bytes(self.raw)
        report = self.check(self.pin(), fixture_only=True)
        self.assertEqual(report["mode"], "fixtures")
        self.assertEqual(report["counts"]["unverified"], 1)

    def test_receipt_symlink_outside_selected_directory(self):
        with tempfile.TemporaryDirectory() as other:
            artifact = Path(other) / "source.json"
            artifact.write_bytes(self.raw)
            self.receipt.symlink_to(artifact)
            self.assertEqual(self.check()["counts"]["invalid"], 1)

    def test_cli_complete_audit_and_later_missing_receipt(self):
        cases = []
        for task in PLAN[2:]:
            observed = fixture() | {
                "repository": task["repo"], "case": task["branch"][6:],
            }
            if task["id"] >= "04":
                observed["metrics"] = dict.fromkeys(FILTER_METRICS, 0)
            raw = encode(observed)
            path = self.root / f"{task['repo']}.json"
            path.write_bytes(raw)
            cases.append(successful_case(observed))
        self.report["cases"] = cases
        pin = self.pin()
        command = [
            sys.executable, str(ROOT / "dispatch.py"),
            "--check-receipts", str(self.root), "--observed-on", DATE.isoformat(),
            "--benchmark-report", str(pin.path), "--benchmark-revision", pin.revision,
            "--benchmark-report-sha256", pin.sha256,
        ]
        before = subprocess.run(command, check=False, capture_output=True, timeout=10)
        self.assertEqual(before.returncode, 0, before.stderr)
        output = json.loads(before.stdout)
        self.assertEqual(output["counts"]["externally_verified"], 10)
        self.assertEqual([row["id"] for row in output["rows"]], [t["id"] for t in PLAN[2:]])
        self.assertEqual(output["observed_on"], DATE.isoformat())
        self.assertEqual(output["benchmark"]["report_sha256"], pin.sha256)
        (self.root / "gnn-precedent.json").unlink()
        after = subprocess.run(command, check=False, capture_output=True, timeout=10)
        self.assertEqual(after.returncode, 1, after.stderr)
        self.assertEqual(json.loads(after.stdout)["rows"][-1]["status"], "absent")
