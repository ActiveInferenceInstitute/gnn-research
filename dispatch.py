"""List parallel assignments, export task prompts or inspect local evidence."""

import argparse
import json
from datetime import UTC, date, datetime
from pathlib import Path

from contract import load_json, verify_reference, verify_registry, within_root
from receipts import BenchmarkPin, check_receipts

ROOT = Path(__file__).resolve().parent
PLAN = load_json((ROOT / "registry.json").read_bytes())
FUTURE_STUDIES = load_json((ROOT / "later.json").read_bytes())


def verify(plan: list[dict[str, str]]) -> None:
    verify_registry(plan, FUTURE_STUDIES)


def inspect_siblings(root: Path, task: dict[str, str]) -> None:
    name = task["repo"]
    current = load_json((ROOT / "registry-v2.json").read_bytes())["repositories"]
    row = next(r for r in current if r["id"] == task["id"])
    if row["historical"] != name or row["branch"] != task["branch"]:
        raise ValueError("Historical identity drift")
    if (root / row["repository"]).exists():
        if row["repository"] != name and (root / name).exists():
            raise ValueError("Ambiguous alias")
        name = row["repository"]
    for path in ("docs/HANDOFF.md", "AGENTS.md", "run.sh", "README.md"):
        sibling_file = within_root(root, name, path)
        if not sibling_file.is_file():
            raise FileNotFoundError(sibling_file)
    if task["id"].isdigit():
        expected = within_root(root, name, "tests/expected.json")
        verify_reference(load_json(expected.read_bytes()), task)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--export", type=Path, help="Write one task per file in a new directory")
    parser.add_argument(
        "--siblings", type=Path, help="Read local sibling files without executing them",
    )
    parser.add_argument(
        "--check-receipts", type=Path, help="Print a read-only JSON receipt status matrix",
    )
    parser.add_argument("--benchmark-report", type=Path, help="Independent B evaluation report")
    parser.add_argument("--benchmark-revision", help="Trusted full benchmark evaluator commit")
    parser.add_argument("--benchmark-report-sha256", help="Trusted digest of the exact B report")
    parser.add_argument("--observed-on", type=date.fromisoformat, help="Audit date in YYYY-MM-DD")
    parser.add_argument("--fixture-only", action="store_true", help="Forbid evidence promotion")
    args = parser.parse_args()
    pins = (args.benchmark_report, args.benchmark_revision, args.benchmark_report_sha256)
    if args.check_receipts is None and (any(pins) or args.observed_on or args.fixture_only):
        parser.error("Evidence options require --check-receipts")
    if any(pins) and not all(pins):
        parser.error("Supply the report, evaluator revision and report SHA-256 together")
    verify(PLAN)
    if args.check_receipts is not None:
        if args.export or args.siblings:
            parser.error("--check-receipts is a separate read-only mode")
        pin = BenchmarkPin(*pins) if all(pins) else None
        result = check_receipts(
            PLAN,
            args.check_receipts,
            args.observed_on or datetime.now(UTC).date(),
            pin=pin,
            fixture_only=args.fixture_only,
        )
        print(json.dumps(result, indent=2, sort_keys=True))
        return 0 if result["complete"] else 1
    if args.export:
        args.export.mkdir(parents=True, exist_ok=False)
    for task in PLAN:
        name = task["repo"]
        if args.siblings:
            inspect_siblings(args.siblings.resolve(), task)
        if args.export:
            (args.export / f"{task['id']}-{name}.md").write_text(
                task["prompt"] + "\n", encoding="utf-8"
            )
        print(task["id"], name, task["branch"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
