"""Cross receipt and report states while rotating the affected repository."""
import sys
from collections import Counter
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


def runs(directory: Path):
    envelopes = [receipt(t) for t in PLAN if t["id"].isdigit()]
    files = [directory / (r["repository"] + ".json") for r in envelopes]
    raw = [encode(e) for e in envelopes]
    for path, data in zip(files, raw, strict=True):
        path.write_bytes(data)
    report = {
        "schema": BENCHMARK_SCHEMA, "mode": "checkout_and_receipts",
        "evaluator_revision": SYNTHETIC_EVALUATOR, "evaluator_version": "constructed",
        "evaluator_dirty": False, "observed_at": AUDIT_DAY.isoformat() + "T00:00:00Z",
        "tolerance": TOLERANCE, "cases": [case(e) for e in envelopes],
    }
    source = directory / "report.json"
    for i, file in enumerate(files):
        for state in ("intact", "omitted", "dirty", "stale"):
            variant = deepcopy(report)
            if state == "omitted":
                variant["cases"].pop(i)
            if state == "dirty":
                item = variant["cases"][i]
                item["checkout_dirty"] = item["checkout"]["dirty"] = True
            data = encode(variant)
            source.write_bytes(data + (b" " if state == "stale" else b""))
            pin = BenchmarkPin(source, SYNTHETIC_EVALUATOR, sha256(data).hexdigest())
            for condition, blob in (("intact", raw[i]), ("missing", None),
                                    ("malformed", b"{"), ("reserialized", raw[i] + b" ")):
                if blob is None:
                    file.unlink()
                else:
                    file.write_bytes(blob)
                result = check_receipts(PLAN, directory, AUDIT_DAY, pin=pin)
                row = result["rows"][i]
                yield {
                    "case": row["case"], "report": state, "receipt": condition,
                    "target": row["status"], "complete": result["complete"],
                    "other_verified": sum(v["status"] == "externally_verified"
                                          for j, v in enumerate(result["rows"]) if j != i),
                }
        file.write_bytes(raw[i])


def recompute() -> bytes:
    with TemporaryDirectory() as tmp:
        rows = list(runs(Path(tmp)))
    counts = Counter(row["target"] for row in rows)
    global_loss = sum(row["other_verified"] == 0 for row in rows)
    local_loss = sum(row["other_verified"] > 0 and not row["complete"] for row in rows)
    return encode({
        "question": "Can receipt availability and report integrity be inferred from one completion flag?",
        "finding": (f"Across {len(rows)} audit runs, {sum(r['complete'] for r in rows)} were complete. "
                    f"In {local_loss} incomplete runs the other nine rows remained verified. "
                    f"In {global_loss} runs none of those nine retained verification."),
        "limitation": "Rotating the affected case repeats some identical controls. Cell counts describe design coverage.",
        "run_count": len(rows), "local_loss": local_loss, "global_loss": global_loss, "target_counts": counts, "runs": rows,
    })


if __name__ == "__main__":
    (ROOT / "evidence/model-study.json").write_bytes(recompute())
