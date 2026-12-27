# Contributing to gnn-research

Work from a clean checkout of [main](https://github.com/ActiveInferenceInstitute/gnn-research). Run `PYTHON=python3.15 sh run.sh check`, then repeat with Python 3.14. Check changes against the [model documentation](methods.md) and declared settings. The earlier repository identifiers are retained for digest verification. A study ID in a receipt is independent of the current branch name.

Use a new dated protocol for changes to a frozen input. Review code and parameters before releasing test labels. Keep failed runs and report negative findings. Confirm independent reproduction before replacing a generated result. See [reproduction](release.md) for the public evidence boundary.

## RxInfer 6.4.0 for new studies

The [2026-12-26 draft lock](../protocols/2026-12-26-rxinfer-6.4/methods.lock.json) pins a successor Julia worker and environment while reusing the canonical non-RxInfer methods. It is not a published methods release and does not introduce scientific results. Existing registrations and their replay still use the original lock and worker.

From the repository root with Julia **1.13.4** on `PATH` and the pinned dependencies already installed in the selected Julia depot, verify those package sources before running the successor directly on a synthetic batch. The worker runs only if depot verification succeeds:

```sh
rx="$PWD/protocols/2026-12-26-rxinfer-6.4/rx"
export JULIA_LOAD_PATH='@:@stdlib' JULIA_PKG_OFFLINE=true JULIA_PKG_SERVER=''
julia --startup-file=no --history-file=no --project="$rx" "$rx/verify_depot.jl" &&
  julia --startup-file=no --history-file=no --project="$rx" "$rx/worker.jl" <<'JSON'
{"rows":[{"study":"synthetic","phase":"example","wins":2,"losses":1,"ties":1,"shape":0.5}],"filters":[]}
JSON
```

To stage the draft, use a domain checkout with its existing `domain.json`, `methods.lock.json`, and `round.lock.json`, before it has any registered study. The second command checks the installed bytes without writing:

```sh
consumer=/path/to/unregistered-domain-checkout
python3.15 scripts/export_public.py "$consumer" --rxinfer-6-4 --apply
python3.15 scripts/export_public.py "$consumer" --rxinfer-6-4
```

Without `--rxinfer-6-4`, the exporter still selects the original locked methods. The exporter refuses to write to a checkout containing either `studies/*/protocol.json` or the legacy `studies/*/freeze.json`, including when switching back from the draft. Read-only checks remain available.

## Check a GNN survey offline

Run `python3.14 scripts/audit_backend_survey.py /path/to/report/survey.json`
for one trusted `gnn.backend_survey/v1` receipt. The standard-library checker
requires a complete grid, one source identity per model, consistent counts and
aligned filter diagnostics. It checks both reported decompositions of observed
F and the risk plus ambiguity identity for one-step G with absolute tolerance
1e-8 nats. It includes every refusal in the counts. Elapsed-time medians cover
only posterior cells with reported timings and include runtime startup.

The checker audits arithmetic and bookkeeping. It cannot authenticate the input,
validate raw emissions, reproduce inference or equate scores between models.
Keep each survey and its SHA-256 audit separate. These exploratory checks do
not enter registered scoring, methods exports, study assignments or paper results.

For a Stan cell with native conditional costs, the offline audit checks the
observation horizon, the sum against the negated conditional log likelihood,
the sampling schedule and the diagnostic thresholds. Read `stan_checks`
separately from `filter_checks`. An empty list means no eligible receipt.
A MAP entry has no draw count. A quick entry records a single-chain screen.
Only the diagnostic profile carries pointwise intervals and four-chain
checks. These checks verify reported arithmetic. Independent replication
still requires the input and draw files.

### Stage a passive binary control

The passive two-reading example declares five scalar probabilities. For a
fresh local comparison, materialize its A, B, C and D arrays in a separate
directory. The helper accepts the exact two-step equation block, preserves
zero probabilities and never evaluates arbitrary equations.

```sh
python3.15 scripts/stage_passive_control.py ../gnn-domain-astronomy/models/reference.gnn.md /tmp/astronomy-control
gnn survey /tmp/astronomy-control --frameworks jax,stan,thrml --stan-profile diagnostic --output-dir /tmp/astronomy-survey
```

Run the second command in a provisioned GNN environment. The derived file
identifies the source by digest. Keep the two hashes and outputs separate
from registered study evidence. The oracle enumerates all four latent paths
for observations zero then one under the only action. It reports both
filtered and smoothed state probabilities and negative log evidence in nats.
The THRML option requests that episode when support is strictly positive.
Other backends may simulate different observations or estimate parameters.
Compare to the oracle only after checking the actual episode, parameter law
and inference target. This projection excludes priced sensing and policy
choice.
