# Methods and replay

The hub keeps the assignment registry and the numerical interface for ten GNN controls. It validates evidence structure and completeness. The independent benchmark in `gnn-benchmarks` determines agreement with the numerical controls. Domain model implementations and the runtime stay in their respective repositories.

## Offline audit

Run from the repository root with Python 3.14 or 3.15; `run.sh` refuses older
interpreters and `pyproject.toml` declares `requires-python = ">=3.14"`.

```sh
PYTHON=python3.14 sh run.sh
PYTHON=python3.15 sh run.sh
python3.15 scripts/paper_data.py
```

The gate validates the twelve assignments (H, B and 01–10) and the exact ordered future-study set 11–30. It tests malformed inputs, receipt state transitions and the combination of B evidence with local envelopes without importing or running domain code. The hub uses canonical repository slugs from the registry as filenames. Path resolution rejects inputs whose links escape the selected directory. The decoder rejects duplicate keys at all depths, even where text decoders might otherwise overwrite the earlier value.

The last command generates the [fixture matrix](../evidence/fixture-status.json) with observation date 2026-12-15. Its receipts use digests of ordinary fixture strings and dummy metric values for shape checks. The [pilot data](../evidence/pilot.json) include measurement counts for intact shapes, mixed completeness, single-mutation checks and path handling. Checkout revision fields are available only when qualifying checkout evidence exists. Use `--fixture-only` to enforce this boundary on a new fixture run.

## Checkout-grounded audit

Prepare a receipt directory with the exact stdout bytes from a controlled run of each domain's `reference.py`, e.g. `gnn-swarm-choice.json`. Use reviewed, clean domain checkouts at the intended immutable commits. Preserve the command, stdout, revision and environment identity for each capture. Have the benchmark owner independently evaluate the same receipt directory alongside those checkouts. From the benchmark root:

```sh
python3 benchmark.py --siblings /path/to/checkouts \
  --receipts /path/to/receipts --report /path/to/benchmark.json
```

Obtain the full evaluator commit and the report SHA-256 from the trusted custodian, such as from the archive manifest. For a report the operator generated and controls, `git rev-parse HEAD` in the benchmark checkout supplies its revision and `shasum -a 256 /path/to/benchmark.json` supplies the digest. Replay in the hub root with both pins.

```sh
python3 dispatch.py --check-receipts /path/to/receipts \
  --benchmark-report /path/to/benchmark.json \
  --benchmark-revision "$benchmark_revision" \
  --benchmark-report-sha256 "$benchmark_report_sha256" \
  --observed-on "$audit_utc_date" > receipt-status.json
```

The CLI emits a JSON matrix ordered by active domain ID. The default date is the current UTC date and an explicit date makes archived inputs replayable. The report cannot claim observation after the selected date. Exit status 0 means all ten rows are externally verified, 1 leaves at least one case open, and 2 indicates CLI usage error. The evidence audit reads the given files and writes its result to stdout. Its `--check-receipts` mode is separate from `--export` and `--siblings`.

| Status | Condition |
|---|---|
| `absent` | No receipt file under the expected name. |
| `invalid` | A present file failed reading, parsing, path containment, envelope validation or registry identity. |
| `unverified` | Structurally valid receipt with no matching eligible B verdict. A benchmark rejection, missing row, wrong mode, dirty checkout or digest mismatch leaves it here. |
| `externally_verified` | The pinned combined-mode B report accepted this exact receipt and bound it to a matching clean checkout at a full revision. |

The report must use `gnn-benchmarks/evaluation-v1` and `checkout_and_receipts` mode. H checks the exact report SHA-256 and clean evaluator revision, indexes case rows by registry identity, and compares the successful row's source digest, exact receipt digest and all five identity fields. Benchmark top-level faults leave the local receipts unverified. A partial report allows its individually eligible rows to advance. The hub checks the fixture, committed example, live receipt and summary records for consistent identities, successful statuses, revisions and metric tables. Every reported deviation must agree with the stated values and fit the frozen absolute tolerance. The receipt observations must match the supplied bytes after decoding. B alone computes the model expectations. A summary row cannot substitute for the underlying results. The audit's successful rows provide full checkout commit identifiers and canonical repository commit URLs. These identify immutable Git objects even when local-only commits are unavailable through GitHub. Retain the report bytes so the top-level report SHA-256 can be checked.

## Limits and extension

The pinned hash protects integrity relative to a trusted pin source. It does not authenticate a report supplied by an unknown party. The report binds the observed receipt bytes, source bytes and named checkout and evaluator revisions. Proving the receipt was generated in a fresh run requires separate execution custody. A verified receipt confirms agreement on the frozen synthetic reference for that case. It does not certify the wider experiment, parameter choices, parser compatibility or an empirical conclusion.

IDs 11–30 have a dependency statement and a proposed study-specific go/no-go gate. Promotion needs independent truth or a comparator, a named owner, a fixed comparison budget and an explicit program decision. Scope, interfaces and runtime behavior can be revised in later reviewed changes.

## Scope of a failed join

A generic value or filtering control determines which metrics a receipt must contain. Neither vocabulary proves that the reported numbers agree. The collection model factors eligibility into one report-wide switch and one indicator per case. An omitted case or byte mismatch should affect one indicator. A stale report should disable all of them. File absence and malformed content take precedence for the focal row even when the switch is off.

Run `python3.13 scripts/model_study.py`. Inspect `evidence/model-study.json` by case and by condition. Repeated intact runs test positional symmetry. The 160 rows exhaust the declared design, with no independent estimate of defect probability.
