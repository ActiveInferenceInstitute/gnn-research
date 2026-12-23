"""The frozen registry and the standard-library reference contract."""

import json
import math
import re
from pathlib import Path
from typing import Any

ORGANIZATION = "ActiveInferenceInstitute"
REFERENCE_SCHEMA = "gnn-research/reference-v1"
ASSIGNMENT_IDS = ["H", "B", *(f"{number:02}" for number in range(1, 11))]
SHARED = {"H": ("gnn-research", "program-v1"), "B": ("gnn-benchmarks", "benchmark-v1")}
REPOSITORY = re.compile(r"gnn-[a-z0-9]+(?:-[a-z0-9]+)*")
SHA256 = re.compile(r"[0-9a-f]{64}")
GIT_SHA = re.compile(r"(?:[0-9a-f]{40}|[0-9a-f]{64})")
ENVELOPE_KEYS = {"schema", "repository", "case", "stage", "source_sha256", "metrics"}
VALUE_METRICS = {"repeat_net", "fresh_net", "stop_net"}
FILTER_METRICS = {"first_posterior", "prediction", "last_posterior", "sequence_probability"}


def _unique_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON key: {key}")
        result[key] = value
    return result


def _reject_constant(value: str) -> None:
    raise ValueError(f"Non-finite JSON number: {value}")


def load_json(raw: bytes) -> Any:
    """Decode UTF-8 JSON without lossy duplicate-key or special-number handling."""
    return json.loads(
        raw.decode("utf-8"),
        object_pairs_hook=_unique_keys,
        parse_constant=_reject_constant,
    )


def verify_registry(plan: Any, future_studies: Any) -> None:
    fields = {"id", "repo", "branch", "brief", "prompt"}
    if not isinstance(plan, list):
        raise ValueError("Registry must be an array")
    for task in plan:
        if (
            not isinstance(task, dict)
            or task.keys() != fields
            or any(not isinstance(task[key], str) or not task[key].strip() for key in fields)
        ):
            raise ValueError("Invalid assignment record")
    for key in ("id", "repo", "branch"):
        if len({task[key] for task in plan}) != len(plan):
            raise ValueError(f"Duplicate {key}")
    if [task["id"] for task in plan] != ASSIGNMENT_IDS:
        raise ValueError("Unexpected assignment set or order")
    for task in plan:
        assignment, repo = task["id"], task["repo"]
        if not REPOSITORY.fullmatch(repo):
            raise ValueError(f"Invalid repository for {assignment}")
        if assignment in SHARED:
            expected_repo, case = SHARED[assignment]
            if repo != expected_repo:
                raise ValueError(f"Wrong shared scope for {assignment}")
        else:
            case = f"{assignment}-{repo.removeprefix('gnn-')}"
        if task["branch"] != f"codex/{case}":
            raise ValueError(f"Wrong branch for {assignment}")
        expected_brief = f"https://github.com/{ORGANIZATION}/{repo}/blob/main/docs/HANDOFF.md"
        if task["brief"] != expected_brief:
            raise ValueError(f"Wrong canonical handoff for {assignment}")
        if not task["prompt"].startswith(f"Work only in {ORGANIZATION}/{repo}, on codex/{case} "):
            raise ValueError(f"Wrong scoped prompt for {assignment}")
    if (
        not isinstance(future_studies, list)
        or any(not isinstance(item, dict) or type(item.get("rank")) is not int for item in future_studies)
        or [item["rank"] for item in future_studies] != list(range(11, 31))
    ):
        raise ValueError("Future-study set changed")


def verify_reference(envelope: Any, task: dict[str, str]) -> None:
    if not isinstance(envelope, dict) or envelope.keys() != ENVELOPE_KEYS:
        raise ValueError("Wrong reference envelope fields")
    if envelope["schema"] != REFERENCE_SCHEMA:
        raise ValueError("Unsupported reference schema")
    if envelope["repository"] != task["repo"] or envelope["case"] != task["branch"][6:]:
        raise ValueError("Reference repository or case differs from registry")
    if envelope["stage"] != "synthetic":
        raise ValueError("Reference stage must be synthetic")
    digest = envelope["source_sha256"]
    if not isinstance(digest, str) or not SHA256.fullmatch(digest):
        raise ValueError("Malformed source digest")
    metrics = envelope["metrics"]
    names = VALUE_METRICS if task["id"] in {"01", "02", "03"} else FILTER_METRICS
    if not isinstance(metrics, dict) or metrics.keys() != names:
        raise ValueError("Wrong metric fields for reference case")
    for value in metrics.values():
        if type(value) is int:
            continue
        if type(value) is not float or not math.isfinite(value):
            raise ValueError("Metrics must be finite JSON numbers")


def within_root(root: Path, *parts: str) -> Path:
    """Resolve an input formed from validated registry names under the selected root."""
    path = root.joinpath(*parts)
    try:
        resolved = path.resolve()
    except RuntimeError as error:
        raise ValueError("Input path cannot be resolved") from error
    if not resolved.is_relative_to(root):
        raise ValueError(f"Input path escapes selected directory: {'/'.join(parts)}")
    return path
