"""Regenerate measurable fixture-only audit controls for the manuscript."""
import json
import sys
from datetime import date
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from contract import FILTER_METRICS, REFERENCE_SCHEMA, VALUE_METRICS, verify_reference  # noqa: E402
from dispatch import PLAN, verify  # noqa: E402
from receipts import STATUSES, check_receipts  # noqa: E402

DATE = date(2026, 12, 15)


def encode(value: object) -> bytes:
    return (json.dumps(value, sort_keys=True, indent=2) + "\n").encode("utf-8")


def receipt(task: dict[str, str]) -> dict:
    names = VALUE_METRICS if int(task["id"]) <= 3 else FILTER_METRICS
    source = f"Hub contract fixture for {task['repo']}\n".encode("utf-8")
    return {
        "schema": REFERENCE_SCHEMA,
        "repository": task["repo"],
        "case": task["branch"][6:],
        "stage": "synthetic",
        "source_sha256": sha256(source).hexdigest(),
        "metrics": {name: 0 for name in sorted(names)},
    }


def audit(root: Path) -> dict:
    return check_receipts(PLAN, root, DATE, fixture_only=True)


def variant_groups(task: dict[str, str]) -> dict[str, dict[str, bytes]]:
    control = receipt(task)
    metrics = control["metrics"]
    return {
        "JSON decoding": {
            "Duplicate nested key": b'{"metrics": {"repeat_net": 0, "repeat_net": 1}}',
            "Truncated JSON": encode(control)[:-4],
            "Non-JSON NaN": encode(control | {"metrics": metrics | {"repeat_net": float("nan")}}),
        },
        "Envelope identity": {
            "Wrong repository": encode(control | {"repository": "gnn-replication"}),
            "Stale schema": encode(control | {"schema": "gnn-research/reference-v0"}),
            "Malformed digest": encode(control | {"source_sha256": "x" * 64}),
            "Wrong stage": encode(control | {"stage": "empirical"}),
        },
        "Metric fields": {
            "Wrong type boolean": encode(control | {"metrics": metrics | {"repeat_net": True}}),
            "Wrong type string": encode(control | {"metrics": metrics | {"repeat_net": "0"}}),
            "Overflow to infinity": encode(control).replace(
                b'"repeat_net": 0', b'"repeat_net": 1e999',
            ),
            "Unexpected metric": encode(control | {"metrics": metrics | {"unexpected": 0}}),
        },
    }


def measure() -> tuple[dict, dict]:
    verify(PLAN)
    projects = [task for task in PLAN if task["id"].isdigit()]
    with TemporaryDirectory() as folder:
        root = Path(folder)
        receipt_paths = [root / f"{task['repo']}.json" for task in projects]
        for path, task in zip(receipt_paths, projects, strict=True):
            envelope = receipt(task)
            verify_reference(envelope, task)
            path.write_bytes(encode(envelope))
        valid = audit(root)
        for path in receipt_paths[7:]:
            path.unlink()
        receipt_paths[4].write_bytes(encode(receipt(projects[4]) | {"source_sha256": "x" * 64}))
        receipt_paths[5].write_bytes(b'{"schema":"gnn-research/reference-v1","schema":"v0"}')
        receipt_paths[6].write_bytes(encode(receipt(projects[6]) | {"schema": "v0"}))
        status = audit(root)

        first = receipt_paths[0]
        mutations = {}
        for group, variants in variant_groups(projects[0]).items():
            mutations[group] = {}
            for name, raw in variants.items():
                first.write_bytes(raw)
                mutations[group][name] = audit(root)["rows"][0]["status"]

        raw = encode(receipt(projects[0]))
        layout = {}
        first.write_bytes(raw)
        layout["Regular file"] = audit(root)["rows"][0]["status"]
        first.rename(root / "inside.json")
        first.symlink_to("inside.json")
        layout["Inside link"] = audit(root)["rows"][0]["status"]
        first.unlink()
        with TemporaryDirectory() as other:
            outside = Path(other) / "outside.json"
            outside.write_bytes(raw)
            first.symlink_to(outside)
            layout["Outside link"] = audit(root)["rows"][0]["status"]

    family_ranges = {"Information value": valid["rows"][:3], "Bayesian filter": valid["rows"][3:]}
    family = {
        name: sum(row["status"] == "unverified" for row in rows)
        for name, rows in family_ranges.items()
    }
    panels = [
        {
            "title": "Mixed fixture receipt status",
            "unit": "receipts",
            "labels": ["Absent", "Invalid", "Unverified", "Verified"],
            "values": [status["counts"][key] for key in STATUSES],
            "caption": "Four receipts passed structure checks and zero had checkout evidence.",
        },
        {
            "title": "Accepted intact reference shapes",
            "unit": "receipts",
            "labels": list(family),
            "values": list(family.values()),
            "caption": "The structural validator accepted all ten intact fixtures in two families.",
        },
        {
            "title": "Rejected individual mutations",
            "unit": "mutations",
            "labels": list(mutations),
            "values": [sum(s == "invalid" for s in group.values()) for group in mutations.values()],
            "caption": "Each decoding, identity or metric defect produced an invalid row.",
        },
        {
            "title": "Accepted receipt by file location",
            "unit": "receipts",
            "labels": list(layout),
            "values": [int(s == "unverified") for s in layout.values()],
            "caption": "The audit rejected a link to identical bytes outside the directory.",
        },
    ]
    pilot = {
        "title": "Auditing Synthetic Reference Receipts Across Ten GNN Studies",
        "short": "GNN Receipt Audit",
        "question": (
            "Can one registry track whether all receipts are present and which have "
            "independent evidence?"
        ),
        "findings": (
            "The offline audit accepted all ten intact envelopes, rejected all eleven mutations "
            "and promoted zero fixture receipts."
        ),
        "limits": (
            "These constructed controls exercise evidence classification, with checkout "
            "certification and scientific validity outside their scope."
        ),
        "panels": panels,
        "synthetic_fixture_only": True,
        "raw": {
            "mixed_counts": status["counts"],
            "intact_counts": valid["counts"],
            "mutations": mutations,
            "file_layout": layout,
        },
    }
    return pilot, status


def main() -> None:
    pilot, status = measure()
    (ROOT / "evidence" / "pilot.json").write_bytes(encode(pilot))
    (ROOT / "evidence" / "fixture-status.json").write_bytes(encode(status))
    print(f"Fixture status {status['counts']}")


if __name__ == "__main__":
    main()
