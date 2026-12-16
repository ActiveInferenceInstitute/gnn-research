"""Exercise day-level causality and snapshot age under pinned report replay."""

import json
import sys
from datetime import datetime, time, timedelta
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from dispatch import PLAN
from receipts import BENCHMARK_SCHEMA, BenchmarkPin, check_receipts
from scripts.paper_data import encode, receipt
from scripts.robustness import AUDIT_DAY, SYNTHETIC_EVALUATOR, TOLERANCE, case

AGES = (-1, 0, 1, 30, 31, 365)
CLOCKS = (time(0, 0), time(23, 59, 59))


def build():
    envelopes = [receipt(task) for task in PLAN if task["id"].isdigit()]
    cases = [case(envelope) for envelope in envelopes]
    report = {
        "schema": BENCHMARK_SCHEMA,
        "mode": "checkout_and_receipts",
        "evaluator_revision": SYNTHETIC_EVALUATOR,
        "evaluator_version": "constructed",
        "evaluator_dirty": False,
        "tolerance": TOLERANCE,
        "cases": cases,
    }
    trials = []
    with TemporaryDirectory() as directory:
        root = Path(directory)
        path = root / "benchmark.json"
        for envelope in envelopes:
            (root / (envelope["repository"] + ".json")).write_bytes(encode(envelope))
        for age in AGES:
            for clock in CLOCKS:
                observed_at = datetime.combine(AUDIT_DAY - timedelta(days=age), clock)
                raw = encode(report | {"observed_at": observed_at.isoformat() + "Z"})
                digest = sha256(raw).hexdigest()
                path.write_bytes(raw)
                for matching in (True, False):
                    pin = BenchmarkPin(path, SYNTHETIC_EVALUATOR,
                                       digest if matching else sha256(raw + b" ").hexdigest())
                    audit = check_receipts(PLAN, root, AUDIT_DAY, pin=pin)
                    trials.append({
                        "age_days": age,
                        "observed_at": observed_at.isoformat() + "Z",
                        "report_sha256": digest,
                        "pin_matches": matching,
                        "benchmark_state": audit["benchmark"]["state"],
                        "reason": audit["benchmark"].get("reason"),
                        "verified": audit["counts"]["externally_verified"],
                        # Comparison only. The repository does not impose a maximum age.
                        "verified_under_30_day_policy": (
                            audit["counts"]["externally_verified"] if 0 <= age <= 30 else 0
                        ),
                    })
    comparable = [row for row in trials if row["pin_matches"] and row["observed_at"].endswith("T00:00:00Z")]
    return {
        "audit_day": AUDIT_DAY.isoformat(),
        "case_count": len(cases),
        "clock_unit": "UTC days",
        "scenarios": trials,
        "plot": {
            "title": "Pinned report replay by age",
            "unit": "verified fixture rows",
            "labels": [str(row["age_days"]) + " d" for row in comparable],
            "values": [row["verified"] for row in comparable],
            "caption": (
                "Correctly pinned reports first pass on the audit day. "
                "With all other evidence held fixed, reports still pass at 365 days."
            ),
        },
    }


def recompute():
    return (json.dumps(build(), indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


if __name__ == "__main__":
    (ROOT / "evidence/extension.json").write_bytes(recompute())
