"""Test receipt joins under fixed and coherently substituted numerical expectations."""

import json
import sys
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from dispatch import PLAN
from receipts import BENCHMARK_SCHEMA, BenchmarkPin, check_receipts
from scripts.paper_data import encode, receipt
from scripts.robustness import AUDIT_DAY, SYNTHETIC_EVALUATOR, TOLERANCE, case

METRIC = "repeat_net"
SUBSTITUTE = 0.25


def build():
    envelopes = [receipt(task) for task in PLAN if task["id"].isdigit()]
    recipient = envelopes[0]["repository"] + ".json"
    baseline = envelopes[0]["metrics"][METRIC]
    rows = []
    # The system temp dir keeps the tracked evidence/ tree untouched when the
    # gate runs this probe (tests/test_domain_check.py calls build()).
    with TemporaryDirectory() as directory:
        root = Path(directory)
        path = root / "benchmark.json"
        for envelope in envelopes[1:]:
            (root / (envelope["repository"] + ".json")).write_bytes(encode(envelope))
        for label, replace_receipt, replace_expected, repin in (
            ("baseline", False, False, True),
            ("producer_only", True, False, True),
            ("producer_and_expected", True, True, True),
            ("shared_expectation_old_pin", True, True, False),
            ("inconsistent_success", True, False, True),
        ):
            target = deepcopy(envelopes[0])
            if replace_receipt:
                target["metrics"][METRIC] = SUBSTITUTE
            (root / recipient).write_bytes(encode(target))
            verdict = case(target)
            if replace_receipt and not replace_expected:
                report_value = verdict["metrics"][METRIC]
                report_value.update(expected=baseline, deviation=abs(SUBSTITUTE - baseline))
                verdict.update(status="numerical_failure", reason="Outside frozen tolerance")
                verdict["receipt"].update(
                    status="numerical_failure", reason="Outside frozen tolerance",
                    metrics=deepcopy(verdict["metrics"]),
                )
                reference_row = case(envelopes[0])
                verdict["fixture"] = reference_row["fixture"]
                verdict["checkout"] = reference_row["checkout"]
                if label == "inconsistent_success":
                    # Keep observed data and their new hashes, but declare
                    # success with the old expectation in every layer.
                    verdict = case(target)
                    for layer in (verdict, verdict["fixture"], verdict["receipt"],
                                  verdict["checkout"]["example"]):
                        layer["metrics"][METRIC].update(
                            expected=baseline, deviation=abs(SUBSTITUTE - baseline)
                        )
            report = {
                "schema": BENCHMARK_SCHEMA, "mode": "checkout_and_receipts",
                "evaluator_revision": SYNTHETIC_EVALUATOR,
                "evaluator_version": "constructed",
                "evaluator_dirty": False,
                "observed_at": AUDIT_DAY.isoformat() + "T00:00:00Z",
                "tolerance": TOLERANCE,
                "cases": [verdict, *map(case, envelopes[1:])],
            }
            raw = encode(report)
            digest = sha256(raw).hexdigest()
            if label == "baseline":
                original_digest = digest
            path.write_bytes(raw)
            pin = BenchmarkPin(path, SYNTHETIC_EVALUATOR, digest if repin else original_digest)
            audit = check_receipts(PLAN, root, AUDIT_DAY, pin=pin)
            rows.append({
                "arm": label, "reported_status": verdict["status"], "producer_value": target["metrics"][METRIC],
                "expected_value": verdict["metrics"][METRIC]["expected"],
                "report_sha256": digest, "pin_matches": pin.sha256 == digest,
                "report_state": audit["benchmark"]["state"],
                "verified_rows": audit["counts"]["externally_verified"],
                "focal_status": audit["rows"][0]["status"], "focal_reason": audit["rows"][0]["reason"],
            })
    return {
        "question": "Does agreement across report layers identify an independent numerical expectation?",
        "finding": "A declared failure and an inconsistent success each left nine verified rows. A coherent substitution in the producer and expectation retained all ten with a new matching pin. The original pin withheld all ten.",
        "limitation": "All values and report layers are constructed. This tests the information available to the hub and does not measure benchmark independence in practice.",
        "measures": {"metric": METRIC, "baseline_value": baseline, "substitute_value": SUBSTITUTE,
                     "absolute_tolerance": TOLERANCE, "arms": rows},
    }


def recompute():
    return (json.dumps(build(), indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


if __name__ == "__main__":
    (ROOT / "evidence/domain-check.json").write_bytes(recompute())
