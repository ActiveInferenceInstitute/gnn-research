"""Exercise report linkage and rejection scope using constructed evidence."""
import json
import sys
from copy import deepcopy
from datetime import date
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from dispatch import PLAN  # noqa: E402
from receipts import BENCHMARK_SCHEMA, BenchmarkPin, check_receipts  # noqa: E402
from scripts.paper_data import encode, receipt  # noqa: E402

TOLERANCE = 1e-12
AUDIT_DAY = date(2000, 1, 1)
SYNTHETIC_EVALUATOR = "b" * 40
SYNTHETIC_CHECKOUT = "a" * 40


def case(envelope: dict) -> dict:
    """Build one internally consistent success row from a known receipt."""
    identity = {key: value for key, value in envelope.items() if key != "metrics"}
    metrics = {
        name: {"expected": value, "observed": value, "tolerance": TOLERANCE, "deviation": 0}
        for name, value in envelope["metrics"].items()
    }
    verdict = {"status": "success", "reason": None, "observed_identity": identity, "metrics": metrics}
    digest = sha256(encode(envelope)).hexdigest()
    return {
        **deepcopy(verdict),
        "repository": identity["repository"],
        "case": identity["case"],
        "expected_identity": identity,
        "source_sha256": identity["source_sha256"],
        "receipt_sha256": digest,
        "checkout_revision": SYNTHETIC_CHECKOUT,
        "checkout_dirty": False,
        "fixture": deepcopy(verdict),
        "receipt": deepcopy(verdict) | {"sha256": digest},
        "checkout": {
            "revision": SYNTHETIC_CHECKOUT, "dirty": False, "status": "success", "reason": None,
            "source_sha256": identity["source_sha256"],
            "example": deepcopy(verdict) | {"sha256": digest},
        },
    }


def measure() -> dict:
    envelopes = [receipt(task) for task in PLAN if task["id"].isdigit()]
    report = {
        "schema": BENCHMARK_SCHEMA, "mode": "checkout_and_receipts",
        "evaluator_revision": SYNTHETIC_EVALUATOR, "evaluator_version": "constructed",
        "evaluator_dirty": False, "observed_at": AUDIT_DAY.isoformat() + "T00:00:00Z",
        "tolerance": TOLERANCE, "cases": [case(envelope) for envelope in envelopes],
    }

    def variants():
        yield "Intact", "All ten constructed success rows", deepcopy(report), False
        row = deepcopy(report)
        row["cases"][0]["fixture"]["metrics"]["repeat_net"].update(expected=TOLERANCE,
                                                                  observed=TOLERANCE)
        yield "Expectation drift", "First fixture layer expectation and observation set to the tolerance", row, False
        for label, delta in (("At tolerance", TOLERANCE), ("Above tolerance", 2 * TOLERANCE)):
            row = deepcopy(report)
            example = row["cases"][0]["checkout"]["example"]
            observed = deepcopy(envelopes[0])
            observed["metrics"]["repeat_net"] = delta
            example["metrics"]["repeat_net"].update(observed=delta, deviation=delta)
            example["sha256"] = sha256(encode(observed)).hexdigest()
            yield label, "First checkout example observation and deviation set to " + str(delta), row, False
        row = deepcopy(report)
        row["cases"].append(deepcopy(row["cases"][0]))
        yield "Duplicate case", "First case appended a second time", row, False
        yield "Stale report pin", "One trailing space added to the intact report after hashing", report, True

    observations = []
    with TemporaryDirectory() as folder:
        root = Path(folder)
        for envelope in envelopes:
            (root / (envelope["repository"] + ".json")).write_bytes(encode(envelope))
        path = root / "benchmark.json"
        for label, change, variant, stale_pin in variants():
            raw = encode(variant)
            path.write_bytes(raw + (b" " if stale_pin else b""))
            pin = BenchmarkPin(path, SYNTHETIC_EVALUATOR, sha256(raw).hexdigest())
            result = check_receipts(PLAN, root, AUDIT_DAY, pin=pin)
            observations.append({
                "label": label, "change": change,
                "example_sha256": variant["cases"][0]["checkout"]["example"]["sha256"], "report_state": result["benchmark"]["state"],
                "counts": result["counts"], "changed_case": result["rows"][0]["case"],
                "first_case_reason": result["rows"][0]["reason"],
                "verified_cases": [row["case"] for row in result["rows"]
                                   if row["status"] == "externally_verified"],
            })

    values = [row["counts"]["externally_verified"] for row in observations]
    intact, drift, boundary, above, duplicate, stale = values
    return {
        "question": "How far does one defect in a linked benchmark report propagate?",
        "finding": (
            f"All {intact} constructed rows passed intact and {boundary} passed at tolerance. "
            f"Expectation drift left {drift} passing and excess deviation left {above}. "
            f"A duplicate case left {duplicate} passing and a stale report pin left {stale}."
        ),
        "limitation": "The report and receipts are constructed fixtures that exercise the join under assumed pins.",
        "panel": {
            "title": "Scope of benchmark report faults", "unit": "verified fixture rows",
            "labels": [row["label"] for row in observations], "values": values,
            "caption": (
                "Layer-level defects affect the selected case while duplicate identity and stale report pins "
                "invalidate the whole constructed report."
            ),
        },
        "inputs": {
            "case_count": len(envelopes), "initial_metric_values": [0],
            "absolute_tolerance": TOLERANCE, "example_deviation_above_tolerance": 2 * TOLERANCE,
        },
        "scenarios": observations,
    }


def recompute() -> bytes:
    """Recompute the follow-up without changing the saved evidence."""
    result = measure()
    return (json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "evidence/robustness.json"
    target.write_bytes(recompute())
