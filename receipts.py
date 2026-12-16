"""Audit reference receipts against operator-pinned benchmark evidence."""

from dataclasses import dataclass
from datetime import date, datetime
from hashlib import sha256
from math import isfinite
from pathlib import Path
from typing import Any

from contract import (
    ASSIGNMENT_IDS,
    ENVELOPE_KEYS,
    GIT_SHA,
    ORGANIZATION,
    SHA256,
    load_json,
    verify_reference,
    within_root,
)

AUDIT_SCHEMA = "gnn-research/receipt-status-v1"
BENCHMARK_SCHEMA = "gnn-benchmarks/evaluation-v1"
BENCHMARK_REPO = "gnn-benchmarks"
STATUSES = ("absent", "invalid", "unverified", "externally_verified")
BENCHMARK_STATUSES = ("success", "missing", "incompatible", "invalid", "numerical_failure")


@dataclass(frozen=True)
class BenchmarkPin:
    path: Path
    revision: str
    sha256: str


def commit_url(repo: str, revision: str) -> str:
    return f"https://github.com/{ORGANIZATION}/{repo}/commit/{revision}"


def _commit(value: Any) -> bool:
    return isinstance(value, str) and bool(GIT_SHA.fullmatch(value)) and bool(value.strip("0"))


def _read_regular(path: Path) -> bytes:
    # A dangling path is absent. Other types, such as directories or FIFOs, are invalid.
    if not path.exists():
        raise FileNotFoundError(path)
    if not path.is_file():
        raise ValueError("Expected a regular file")
    return path.read_bytes()


def _benchmark(
    pin: BenchmarkPin | None, projects: list[dict[str, str]], observed_on: date, fixture_only: bool,
) -> tuple[dict[str, Any], dict[str, dict[str, Any]]]:
    if fixture_only:
        return {"state": "unused", "reason": "Fixture-only audit"}, {}
    if pin is None:
        return {"state": "absent", "reason": "No pinned report supplied"}, {}
    try:
        if not _commit(pin.revision) or not SHA256.fullmatch(pin.sha256):
            raise ValueError("Malformed benchmark pins")
        raw = _read_regular(pin.path)
        if sha256(raw).hexdigest() != pin.sha256:
            raise ValueError("Benchmark report digest differs from the pin")
        report = load_json(raw)
        if not isinstance(report, dict) or report.get("schema") != BENCHMARK_SCHEMA:
            raise ValueError("Unsupported benchmark report schema")
        if report.get("mode") != "checkout_and_receipts":
            raise ValueError("Benchmark report must cover both checkouts and receipts")
        if (
            report.get("evaluator_revision") != pin.revision
            or report.get("evaluator_dirty") is not False
        ):
            raise ValueError("Benchmark checkout is dirty or differs from the pinned revision")
        version = report.get("evaluator_version")
        timestamp = report.get("observed_at")
        if not isinstance(version, str) or not version.strip():
            raise ValueError("Missing benchmark evaluator version")
        if not isinstance(timestamp, str) or not timestamp.endswith("Z"):
            raise ValueError("Missing UTC benchmark observation time")
        if datetime.fromisoformat(timestamp).date() > observed_on:
            raise ValueError("Benchmark observation postdates the audit")
        if report.get("tolerance") != 1e-12:
            raise ValueError("Benchmark tolerance differs from the frozen v1 contract")
        cases = report.get("cases")
        if not isinstance(cases, list):
            raise ValueError("Benchmark cases must be an array")
        expected = {task["repo"]: task["branch"][6:] for task in projects}
        index: dict[str, dict[str, Any]] = {}
        for row in cases:
            repo = row.get("repository") if isinstance(row, dict) else None
            if (
                not isinstance(repo, str)
                or repo not in expected
                or row.get("case") != expected[repo]
            ):
                raise ValueError("Benchmark case differs from the registry")
            if repo in index:
                raise ValueError(f"Duplicate benchmark case for {repo}")
            if row.get("status") not in BENCHMARK_STATUSES:
                raise ValueError("Unknown benchmark case status")
            index[repo] = row
    except FileNotFoundError:
        return {"state": "absent", "reason": "Pinned report file is missing"}, {}
    except (ValueError, OSError, RecursionError) as error:
        return {"state": "rejected", "reason": str(error)}, {}
    return {
        "state": "loaded",
        "mode": report["mode"],
        "evaluator_revision": pin.revision,
        "evaluator_commit_url": commit_url(BENCHMARK_REPO, pin.revision),
        "evaluator_version": version,
        "observed_at": timestamp,
        "report_sha256": pin.sha256,
    }, index


def _number(value: Any) -> bool:
    return type(value) in (int, float) and abs(value) <= 1.7976931348623157e308 and isfinite(value)


def _consistent_success(result: dict, identity: dict, observations: dict, digest: str) -> bool:
    """Validate evidence links in B's report. B alone computes model expectations."""
    checkout = result.get("checkout")
    if not isinstance(checkout, dict) or result.get("expected_identity") != identity:
        return False
    if (
        checkout.get("revision") != result["checkout_revision"]
        or checkout.get("dirty") is not False
        or checkout.get("status") != "success"
        or checkout.get("reason", "missing") is not None
        or checkout.get("source_sha256") != identity["source_sha256"]
    ):
        return False
    receipt = result.get("receipt")
    example = checkout.get("example")
    if not isinstance(receipt, dict) or receipt.get("sha256") != digest:
        return False
    if not isinstance(example, dict) or not isinstance(example.get("sha256"), str):
        return False
    if not SHA256.fullmatch(example["sha256"]) or result.get("metrics") != receipt.get("metrics"):
        return False
    expected = {}
    for layer in (result.get("fixture"), example, receipt, result):
        if not isinstance(layer, dict) or layer.get("status") != "success":
            return False
        if layer.get("reason", "missing") is not None or layer.get("observed_identity") != identity:
            return False
        fields = layer.get("metrics")
        if not isinstance(fields, dict) or set(fields) != set(observations):
            return False
        for name, metric in fields.items():
            if not isinstance(metric, dict):
                return False
            keys = ("expected", "observed", "deviation", "tolerance")
            if not all(_number(metric.get(k)) for k in keys):
                return False
            if metric["expected"] != expected.setdefault(name, metric["expected"]):
                return False
            if metric["tolerance"] != 1e-12 or not 0 <= metric["deviation"] <= metric["tolerance"]:
                return False
            if abs(metric["observed"] - metric["expected"]) != metric["deviation"]:
                return False
            if layer is receipt and metric["observed"] != observations[name]:
                return False
    return True


def _join_evidence(
    envelope: dict[str, Any], digest: str, result: dict[str, Any] | None,
) -> dict[str, Any]:
    identity = {key: envelope[key] for key in ENVELOPE_KEYS - {"metrics"}}
    if result is None:
        reason = "No eligible benchmark case"
    elif result["status"] != "success":
        reason = f"Benchmark reported {result['status']}"
    elif result.get("reason") is not None:
        reason = "Benchmark success carries a failure reason"
    elif not _commit(result.get("checkout_revision")) or result.get("checkout_dirty") is not False:
        reason = "Missing or dirty benchmark source checkout"
    elif result.get("receipt_sha256") != digest:
        reason = "Benchmark receipt digest differs"
    elif result.get("source_sha256") != envelope["source_sha256"]:
        reason = "Benchmark source digest differs"
    elif result.get("observed_identity") != identity:
        reason = "Benchmark envelope identity differs"
    elif not _consistent_success(result, identity, envelope["metrics"], digest):
        reason = "Incomplete or inconsistent benchmark evidence"
    else:
        revision = result["checkout_revision"]
        return {
            "status": "externally_verified",
            "reason": None,
            "checkout_revision": revision,
            "checkout_commit_url": commit_url(envelope["repository"], revision),
        }
    return {"status": "unverified", "reason": reason}


def check_receipts(
    plan: list[dict[str, str]],
    root: Path,
    observed_on: date,
    *,
    pin: BenchmarkPin | None = None,
    fixture_only: bool = False,
) -> dict[str, Any]:
    """Validate receipt envelopes and join them by exact bytes to a pinned B verdict."""
    root = root.resolve()
    projects = [task for task in plan if task["id"].isdigit()]
    benchmark, evidence = _benchmark(pin, projects, observed_on, fixture_only)
    rows = []
    counts = dict.fromkeys(STATUSES, 0)
    for task in projects:
        repo = task["repo"]
        name = f"{repo}.json"
        row = {
            "id": task["id"], "repository": repo, "case": task["branch"][6:], "receipt": name,
        }
        try:
            raw = _read_regular(within_root(root, name))
            row["receipt_sha256"] = sha256(raw).hexdigest()
            envelope = load_json(raw)
            verify_reference(envelope, task)
        except FileNotFoundError:
            row.update(status="absent", reason="Receipt file is missing")
        except (ValueError, OSError, RecursionError) as error:
            row.update(status="invalid", reason=str(error))
        else:
            row["source_sha256"] = envelope["source_sha256"]
            row.update(_join_evidence(envelope, row["receipt_sha256"], evidence.get(repo)))
        counts[row["status"]] += 1
        rows.append(row)
    return {
        "schema": AUDIT_SCHEMA,
        "observed_on": observed_on.isoformat(),
        "mode": "fixtures" if fixture_only else "receipt-audit",
        "complete": counts["externally_verified"] == len(ASSIGNMENT_IDS) - 2,
        "benchmark": benchmark,
        "counts": counts,
        "rows": rows,
    }
