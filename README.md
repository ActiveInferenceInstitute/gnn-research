# What a reproducible experiment can establish about independent evidence

**gnn-research** · 10.5281/zenodo.25247794 (reserved) · daniel@activeinference.institute

[Manuscript source](docs/manuscript/) · [Reproduction](docs/release.md) · [Evidence](evidence/) · [Methods hub](https://github.com/ActiveInferenceInstitute/gnn-research)

This public baseline preserves the earlier synthetic experiments. Use `PYTHON=python3.15 sh run.sh check` from this directory. The same checks support Python 3.14. Numerical replay and full Lean verification have separate dependency requirements.

## Historical results and design notes

Earlier names and branch identifiers describe the original controls. Current work uses [main](https://github.com/ActiveInferenceInstitute/gnn-research) and the [contribution guide](docs/HANDOFF.md).


## Independent validation

Edition 9 retains the earlier studies and adds independent generation and evaluation. The [summary](evidence/validation-summary.json) lists every new estimate and the source ledgers. Each stress observation shares a random label with its mechanism observation. All evidence is synthetic. The PDF identifiers remain reserved and unpublished.

Use `python3.15 edition/release.py --help` to inspect the portable release controls.


## Inference edition

[Posterior and shift estimates](evidence/inference.json) · [Shared method](packages/gnn_research/METHODS.md)

The paired model estimates win, tie and loss probabilities and jointly reweights score and recovery. Mechanism and stress share random seeds. The separate inference distribution contains JAX and RxInfer adapters, retained receipts and audits. The reference replay remains independent of either numerical runtime.

## Domain edition

[Registry](registry-v2.json) · [Paired methods](docs/paired.md) · [Manuscript](docs/manuscript/README.md)

Run `PYTHON=python3.15 sh run.sh check`. The v1 registry and prompts are preserved for historical receipt verification.

Run `python3.15 locate.py 07 second` to resolve a study. The edition directory contains authoring tools. Export shared methods with `scripts/export_methods.py`. Use the v2 registry for checkout identities.

## Earlier controls and provenance

The following historical descriptions retain initial study identifiers and proposals. No publication or remote deployment is implied.

GNN research program

## Generative edition

Read the [study protocol](docs/generative.md) and [shared methods](packages/gnn_research/METHODS.md). Run `sh run.sh quick` for a local integrity check and two replays. Use `sh run.sh evidence` for the full experiment and tests on Python 3.14 or 3.15. The independent study, reserved DOI and synthetic evidence are unpublished. The earlier controls below remain available.


Ten applications of [Generalized Notation Notation](https://github.com/ActiveInferenceInstitute/Generalized_Notation_Notation), one standards and coordination project, and one independent benchmark. The application teams can begin concurrently. Each owns a synthetic numerical control and a proposed domain study.

**[Copy the twelve Codex prompts](docs/HANDOFF.md)** · [Standards](STANDARDS.md) · [Program handoff](docs/HANDOFF.md) · [Deferred studies 11–30](BACKLOG.md)

| ID | Owner repository | Assignment | Details |
|---|---|---|---|
| H | gnn-research | Research coordination, model standards and parallel Codex work plans for ten GNN applications | Brief |
| B | gnn-benchmarks | Independent numerical checks for Active Inference Institute GNN research models | Brief |
| 01 | gnn-swarm-choice | Honeybee nest choice under correlated recruitment signals | Brief |
| 02 | gnn-replication | Replication design with overlapping samples and finite budgets | Brief |
| 03 | gnn-proof-repair | Cost-aware sequential diagnosis and verified Lean proof repair | Brief |
| 04 | gnn-ensemble-music | Tempo, delayed cues and changing leadership in musical ensembles | Brief |
| 05 | gnn-supply-chains | Order amplification and information sharing across supply chains | Brief |
| 06 | gnn-transients | Budgeted astronomical follow-up of fading transient sources | Brief |
| 07 | gnn-ant-labor | Task switching and reserve labor in ant colonies | Brief |
| 08 | gnn-causal-discovery | Causal graph discovery under a finite intervention budget | Brief |
| 09 | gnn-transit | Bus holding and passenger transfers with delayed arrival information | Brief |
| 10 | gnn-precedent | Time-locked retrieval of legal precedent with partial evidence | Brief |

## Dispatch from this checkout

```sh
sh run.sh
python3 dispatch.py --export output/tasks
```

Use Python 3.14 or later. The export writes task files to a new directory. It never starts a worker, edits siblings or sends a message. With sibling checkouts, use `python3 dispatch.py --siblings ..` and run the benchmark separately. The program coordinates research work. gnn-orchestrate remains the runtime for routed model experiments.

## Audit reference receipts

Give `dispatch.py` a directory containing one `<repository>.json` file per domain. The JSON matrix reports an observation date and distinguishes missing files, rejected envelopes, structurally valid receipts awaiting evidence, and independently verified receipts.

```sh
python3 dispatch.py --check-receipts output/receipts
python3 scripts/paper_data.py
```

The audit exits 1 until all ten rows have qualifying benchmark evidence. The second command reproduces the [fixture-only status matrix](evidence/fixture-status.json) dated 2026-12-15. The matrix contains three absent, three invalid and four unverified fixture receipts. For a checkout-grounded audit, supply a pinned report produced by the independent benchmark in combined mode. [Audit and replay instructions](docs/methods.md) · [Reference JSON Schema](schemas/reference-v1.schema.json)

## Integration order

All assignments start with their local fixture. H owns compatibility and B owns independent numerical checks. First collect the ten reference receipts, then review domain experiments individually. Preserve negative results, unsupported cases and the difference between simulation and measurement. No large-scale study has been completed by these starter controls.

## Model analysis

Can receipt availability and report integrity be inferred from one completion flag?

Across 160 audit runs, 10 were complete. In 110 incomplete runs the other nine rows remained verified. In 40 runs none of those nine retained verification. Rotating the affected case repeats some identical controls. Cell counts describe design coverage.

Regenerate the [crossed conditions](evidence/model-study.json) with `python3.15 scripts/model_study.py`. [Compare the status truth table](tests/test_model_study.py).

## Follow-up analysis

How far does one defect in a linked benchmark report propagate?

All 10 constructed rows passed intact and 10 passed at tolerance. Expectation drift left 9 passing and excess deviation left 9. A duplicate case left 0 passing and a stale report pin left 0. The report and receipts are constructed fixtures that exercise the join under assumed pins.

Regenerate just this [analysis](evidence/robustness.json) with `sh run.sh robustness`. The [calculation](scripts/robustness.py) and [tests](tests/test_robustness.py) accompany the results. Run `sh run.sh evidence` for both the original pilot and the follow-up. Use `git diff --exit-code -- evidence` to check the regenerated records.

## Independent research edition

**Auditing Synthetic Reference Receipts Across Ten GNN Studies**

The offline audit accepted all ten intact envelopes, rejected all eleven mutations and promoted zero fixture receipts. These constructed controls exercise evidence classification, with checkout certification and scientific validity outside their scope.

[Methods](docs/methods.md) · [Read or build the manuscript](docs/manuscript/README.md) · [Measured inputs](evidence/pilot.json) · [Future deposit](docs/release.md)

```sh
mkdir -p output
sh run.sh check
sh run.sh evaluate
sh run.sh evidence
# After setting up the pinned renderer
sh run.sh paper
```

This is a local draft. Organization links to planned projects describe destinations. No sibling checkout is required for the local study.

## Publication review

[Manuscript source and build](docs/manuscript/README.md) · [Model experiment](scripts/model_study.py) · [Detailed results](evidence/model-study.json)

Can receipt availability and report integrity be inferred from one completion flag?

Across 160 audit runs, 10 were complete. In 110 incomplete runs the other nine rows remained verified. In 40 runs none of those nine retained verification. Rotating the affected case repeats some identical controls. Cell counts describe design coverage.

Regenerate the model analysis with `sh run.sh model`. Run `sh run.sh evidence` to rebuild the study records and `sh run.sh check` for the independent checks. Both reading editions use the same numbered displays. See [release notes](docs/release.md) before citing this unreleased draft.

## Publication edition and independent checks

The additional experiment is **Pinned report replay by age**. [Read the claim register](docs/claims.md) alongside the [machine-readable measurements](evidence/extension.json). The sixth figure displays this comparison. Use the following commands from the repository root with Python 3.14 or 3.15.

```sh
python3 scripts/extension.py
python3 -I -S scripts/integration.py
PYTHON=python3 sh run.sh check
```

[Integration evidence](evidence/integration.json) is derived from the [locked extracts](integration/sources.json). The included sources and licenses permit the numerical checks without a network connection. The original v1 measurements continue to use their frozen reader. The publication checks apply a separate, explicit annotation overlay. Unmapped local roles stay visible. The program’s separate Lean package documents the exact statements, dependency setup and proof audit.

Equations use stable labels, and the renderer assigns numbers to labeled definitions, propositions and examples. Refer to their labels in prose. The PDF and portable HTML are checked together before delivery. All images originate from the study's drawing code on white canvases.

### Rebuilding the validated renderer

Use a dedicated checkout of docxology/template at `12312ca8697d00a375b902d3e7a8867c4e3e3781`. Before running the render commands, apply `scripts/validation.patch` from this repository with `git apply --index` in that checkout and commit the staged changes locally. The paper builder checks for source tree `a926c272c2ecc1e93a66f886ad8de2033c505ce7`. The patch adds exact numbered-block lookup and retains the sign of typographical minus characters during evidence checks. This copy is sufficient regardless of upstream acceptance. Never apply this patch to the study itself.

## Domain assumptions and independent checks

Run `python3 scripts/domain_check.py` to regenerate [the domain study](evidence/domain-check.json). Read [the proof notes](formal/README.md) with [the claim register](docs/claims.md). Run `sh run.sh evidence` to recompute the full set of reports, run the tests and compare the working tree with the stored evidence using `git diff --exit-code -- evidence`.
