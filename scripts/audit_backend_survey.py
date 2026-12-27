"""Offline arithmetic and coverage audit of one GNN survey, outside study scoring."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
from collections import Counter
from pathlib import Path
from statistics import median
from typing import Any


def number(x: Any) -> float:
    if type(x) not in (float, int) or not math.isfinite(x):
        raise ValueError("Expected a finite real measurement")
    return float(x)


def series(values: Any, steps: int) -> list[float]:
    if not isinstance(values, list) or len(values) != steps:
        raise ValueError("Mismatched diagnostic horizon")
    return [number(v) for v in values]


def check_energy(energy: dict[str, Any], steps: int) -> dict[str, float]:
    """Check F and G decompositions without pooling native signs or index sets."""
    if energy.get("units") != "nats" or energy["family"] not in ("categorical", "gaussian"):
        raise ValueError("Unsupported energy convention")
    f, kl, nll, surprise, gap, entropy = (
        series(energy[name], steps)
        for name in (
            "vfe",
            "complexity",
            "expected_negative_log_likelihood",
            "predictive_surprisal",
            "posterior_kl_gap",
            "posterior_entropy",
        )
    )
    errors = []
    for i in range(steps):
        if min(kl[i], gap[i]) < -1e-8:
            raise ValueError("Negative KL term")
        if energy["family"] == "categorical" and min(nll[i], surprise[i], entropy[i]) < -1e-8:
            raise ValueError("Negative categorical cost or entropy")
        errors.extend(
            (abs(f[i] - math.fsum((kl[i], nll[i]))), abs(f[i] - math.fsum((surprise[i], gap[i]))))
        )
    keys = ("efe_by_action", "risk", "ambiguity", "information_gain")
    if any(k in energy for k in keys):
        if energy["family"] != "categorical" or any(k not in energy for k in keys):
            raise ValueError("Incomplete or unexpected action diagnostics")
        tables = [energy[k] for k in keys]
        if any(not isinstance(t, list) or len(t) != steps for t in tables):
            raise ValueError("Inconsistent action horizon")
        width = len(tables[0][0])
        if not width:
            raise ValueError("Empty action set")
        for t in range(steps):
            g, r, a, info = (series(table[t], width) for table in tables)
            if min(*r, *a, *info) < -1e-8:
                raise ValueError("Negative risk, ambiguity or information")
            errors.extend(abs(g[i] - math.fsum((r[i], a[i]))) for i in range(width))
    if max(errors) > 1e-8:
        raise ValueError("Energy decomposition mismatch")
    return {"max_abs_identity_error": max(errors), "max_kl_gap": max(gap)}


def audit(report: dict[str, Any]) -> dict[str, Any]:
    if report.get("schema") != "gnn.backend_survey/v1" or not report.get("run_id"):
        raise ValueError("Expected one versioned GNN survey")
    frameworks = report["frameworks"]
    count = report["model_count"]
    if (
        not isinstance(frameworks, list)
        or not frameworks
        or len(set(frameworks)) != len(frameworks)
        or type(count) is not int
        or count < 1
    ):
        raise ValueError("Invalid survey dimensions")
    models: dict[str, tuple[str, str]] = {}
    seen = set()
    by_backend: dict[str, Counter[str]] = {fw: Counter() for fw in frameworks}
    diagnostics = []
    times: dict[str, list[float]] = {fw: [] for fw in frameworks}
    for row in report["rows"]:
        model, fw, status = row["model_id"], row["framework"], row["status"]
        key = (model, fw)
        if not model or key in seen or fw not in by_backend:
            raise ValueError("Duplicate or foreign survey cell")
        seen.add(key)
        ident = (row["source"], row["source_sha256"])
        if not re.fullmatch("[a-f0-9]{64}", ident[1]) or ident != models.setdefault(model, ident):
            raise ValueError("Inconsistent source identity")
        if status not in {
            "posterior",
            "unsupported",
            "render_failed",
            "not_run",
            "failed",
            "invalid",
            "timed_out",
            "skipped",
            "structural",
            "executed",
        }:
            raise ValueError("Unknown cell status")
        by_backend[fw][status] += 1
        if status != "posterior":
            if "energy" in row or "views" in row:
                raise ValueError("Non-posterior cell claimed evidence")
            continue
        if not row.get("views") or not re.fullmatch("[a-f0-9]{64}", row["artifact_sha256"]):
            raise ValueError("Missing posterior receipt")
        if row.get("seconds") is not None:
            seconds = number(row["seconds"])
            if seconds < 0:
                raise ValueError("Negative elapsed time")
            times[fw].append(seconds)
        if "energy" in row:
            if len(row["views"]) != 1:
                raise ValueError("Ambiguous filter view")
            view = next(iter(row["views"].values()))
            steps = view["steps"]
            if type(steps) is not int or steps < 1 or view["family"] != row["energy"]["family"]:
                raise ValueError("Inconsistent energy view")
            result = check_energy(row["energy"], steps)
            diagnostics.append(dict(model_id=model, framework=fw, steps=steps, **result))
    if len(models) != count or len(seen) != len(frameworks) * count:
        raise ValueError("Incomplete model by backend grid")
    if dict(Counter(r["status"] for r in report["rows"])) != report["counts"]:
        raise ValueError("Incorrect survey counts")
    return {
        "schema": "gnn-research.survey-audit/v1",
        "run_id": report["run_id"],
        "model_count": count,
        "cell_count": len(seen),
        "counts": by_backend,
        "filter_checks": diagnostics,
        "posterior_median_seconds": {k: median(v) if v else None for k, v in times.items()},
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("survey", type=Path)
    args = parser.parse_args()
    try:
        raw = args.survey.read_bytes()
        output = audit(json.loads(raw))
        output["survey_sha256"] = hashlib.sha256(raw).hexdigest()
        print(json.dumps(output, allow_nan=False, indent=2, sort_keys=True))
    except (OSError, ValueError, TypeError, KeyError, ArithmeticError, AttributeError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
