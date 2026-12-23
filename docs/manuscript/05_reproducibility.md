# Reproducibility

## Held-out comparison

The preassigned contrast in [@fig:panel7] subtracts the mean for `pinned` from the mean for `ancestry` within matched worlds. The endpoints measure incorrect decisions per audit. The ordered ledgers retain ties and the scores of the alternative policies; the mixed and held-out contrasts are also retained in `evidence/generative.json` and the per-world records in `evidence/trials.jsonl` and `evidence/evaluator.jsonl`. Apparent differences across the opening figures and this comparison may reflect different environments or different outcome definitions, so the contrast is defined on the matched held-out worlds only. In that comparison the pinned mean was 0.640625, the ancestry mean 0.5078125 and the agreement mean 0.703125; the paired ancestry-minus-pinned difference was −0.1328125 with standard error 0.0301144 (17 favourable, 111 tied and 0 adverse worlds).

## Evidence and proof scope

Use Python 3.14 or 3.15 from the repository root. Run `sh run.sh quick` for receipt integrity and two world replays, and `sh run.sh evidence` to evaluate both environments and the earlier controls; then run `git diff --exit-code -- evidence` to confirm that the regenerated records match the committed evidence. Run `sh run.sh check` under both interpreters to exercise the test suite and registry table. The independent examples and proposed field checks are documented in `docs/generative.md`. Join the two trial files on phase and seed; each scenario defines a controlled population, and the results cannot estimate variability across choices of simulator. The held-out paired contrast is recorded in `evidence/generative.json`; the exploratory margins and interactions are recorded separately in `exploratory/`.

Table [@tbl:evidence-map] maps the principal commands to the records they check or regenerate and states the scope of each record. The mapping keeps the frozen evidence, the exploratory analyses and the formal checks distinguishable.

| Evidence or output | Command or source | Scope |
|:--|:--|:--|
| `evidence/generative.json`, `evidence/trials.jsonl`, `evidence/evaluator.jsonl` | `sh run.sh quick`; `gnn_research.simulation` | Controlled provenance-gate simulation over 64 development and 128 held-out worlds |
| `evidence/pilot.json`, `evidence/fixture-status.json` | `python3.15 scripts/paper_data.py` | Structural, mixed-inventory, mutation and file-location fixture controls |
| `evidence/robustness.json` | `python3.15 scripts/robustness.py` | Constructed report-fault join conditions |
| `evidence/model-study.json` | `python3.15 scripts/model_study.py` | 160-run factorial audit with repeated intact rotations |
| `evidence/extension.json` | `python3.15 scripts/extension.py` | Calendar-age and pin replay controls |
| `evidence/domain-check.json` | `python3.15 scripts/domain_check.py` | Shared-expectation arms and hub consistency check |
| `evidence/integration.json` | `python3.15 scripts/integration.py` | Provenance integration record and upstream revisions |
| `evidence/public-summary.json`, `evidence/validation-summary.json`, `evidence/inference.json` | Retained public paired records | Prospective stress and restoration summaries, validation ties and posterior replay |
| `exploratory/margins.json`, `exploratory/interactions.json` | `exploratory/sensitivity.py` with trusted domain checkouts | Post hoc margins and two-factor diagnostics on reused public labels |
| `formal/Domain.lean`, `formal/recovery-check/RecoveryMargins.lean` | Formal check scripts and Lean toolchain | Finite-probability projection and conditional recovery/deletion proofs |
| `docs/manuscript/figures/*.png`, `figure_registry.json` | `scripts/illustrate.py` | Deterministic figures, captions, alt text and cover generated from evidence JSON |

: Evidence files, commands and their interpretive scope. {#tbl:evidence-map}

The versioned GNN reader [@gnnsoftware], ontology export [@ontologyvfive] and finite-law routines [@fepsoftware] are authenticated locally. Here the imported tools check the shared infrastructure. The experimental object is an audit process or observation channel rather than an application graph. The Lean module `formal/Domain.lean` states the assumptions of the mathematical results, and its proofs cover the stated identities and implications. The recovery-weight and deletion bounds are checked separately in `formal/recovery-check/`: the Python checks link exact rational constants and witness sums to the released scores, while the Lean kernel checks the generic inequalities and record-specific statements. Simulation accuracy, implementation fidelity and correspondence with observations require separate checks. A local rendering environment and the separate proof environment are required only for those additional checks.

## Posterior replay

The paired inference record (`evidence/inference.json`) preserves the arm order, phase counts, predictive probabilities and seed-level shift summaries. The shared implementation uses the Python standard library. The distribution includes separately audited JAX and RxInfer runs, together with their software versions and numerical tolerances [@jaxteam; @bagaev2023]. These are numerical consistency checks on recorded worlds and counts; they do not replace the generator assumptions or resolve a shared event-timing error.

## Reproducing the independent comparison

The validation summary records the study identifiers and content digests of the underlying ledgers. Run the independent benchmark script against the restored sibling repositories to check the signed gains, shifts, tie counts and posterior summaries. The evidence archive includes the source of each validator. The public repository retains the independent benchmark and the earlier controls; keep recovery differences in their original units and use the common seed order when computing uncertainty.

## Public protocol and evidence

Access the [public repository](https://github.com/ActiveInferenceInstitute/gnn-research). The paper uses simulated observations. The original controls, independent validation and prospective replication have different draw records and must be analysed separately. Results include ties and adverse comparisons. The DOI on the cover identifies this preprint. The public repository retains a dated copy of the original reservation. The registration index links the twenty protocols to their public commits; the prospective draw record and protocol digests are retained alongside the evidence. Use the independent public checker in the benchmark repository to recompute the summaries from the domain ledgers.

## Sensitivity analysis and source access

Use [the versioned source](https://github.com/ActiveInferenceInstitute/gnn-research/tree/v2026.12.23.1) to reproduce the figures. The `exploratory` directory records the additional analysis. The [formal checks](https://github.com/ActiveInferenceInstitute/gnn-research/tree/v2026.12.23.1/formal/recovery-check) separate calculations on recorded scores from conditional statements proved in Lean. The earlier experiments retain their own labels, protocols and numerical checks. The figure-generation and offline-edition pipeline is deterministic; see [the manuscript build guide](https://github.com/ActiveInferenceInstitute/gnn-research/blob/v2026.12.23.1/docs/manuscript/README.md) for the pinned renderer tree, the `TEMPLATE_ROOT` requirement and the commands for inspecting `output/pdf/gnn-research_combined.pdf`, `output/offline.html` and the build receipts.

## Authorship and AI assistance

Daniel Ari Friedman is the named author. Codex and Sol assisted with code, numerical analysis, formalisation, literature review, figures and writing. This is a preprint. The computational checks do not constitute independent peer review.
