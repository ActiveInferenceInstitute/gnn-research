# What a reproducible experiment can establish about independent evidence

[Read the paper](paper/gnn-research.pdf) · [Manuscript source](docs/manuscript/) · [Reproduce the work](docs/release.md) · [Evidence](evidence/) · [Contribute](docs/HANDOFF.md) · [Source on main](https://github.com/ActiveInferenceInstitute/gnn-research/tree/main)

Daniel Ari Friedman · Active Inference Institute · [daniel@activeinference.institute](mailto:daniel@activeinference.institute)

**Preprint** · [DOI 10.5281/zenodo.25579761](https://doi.org/10.5281/zenodo.25579761) · [Concept DOI 10.5281/zenodo.25247793](https://doi.org/10.5281/zenodo.25247793) · [Source release v2026.12.23.1](https://github.com/ActiveInferenceInstitute/gnn-research/tree/v2026.12.23.1) · [Zenodo record 25579761](https://zenodo.org/records/25579761) · [alphaXiv AI Track discussion](https://www.alphaxiv.org/abs/2612.reproducible-experiment-independent-evidence) · [Exploratory analysis](exploratory/) · [Offline HTML](paper/gnn-research.html)

For software citations, use the [GNN release index](https://github.com/ActiveInferenceInstitute/.github/blob/main/standards/gnn-releases.md) and the [core archive](https://doi.org/10.5281/zenodo.25306355). For an exact replay, follow the original engine revisions recorded with each result. The calendar date groups releases and does not override those pins.

This repository coordinates twenty paired simulation studies across ten domains. It also asks how much a successful replay reveals about the independence of the checks. The [methods](docs/methods.md) explain the audit model. The [independent benchmarks](https://github.com/ActiveInferenceInstitute/gnn-benchmarks) reconstruct results from the underlying records.

## Study directory

| ID | Repository | Primary study | Second study |
|---|---|---|---|
| 01 | [gnn-domain-bees](https://github.com/ActiveInferenceInstitute/gnn-domain-bees) | [Copied recruitment and physical quorum](https://github.com/ActiveInferenceInstitute/gnn-domain-bees/blob/main/studies/primary/discussion.md) | [Adaptive foraging under patch turnover](https://github.com/ActiveInferenceInstitute/gnn-domain-bees/blob/main/studies/second/discussion.md) |
| 02 | [gnn-domain-replication-design](https://github.com/ActiveInferenceInstitute/gnn-domain-replication-design) | [Priced and delayed overlap audits](https://github.com/ActiveInferenceInstitute/gnn-domain-replication-design/blob/main/studies/primary/discussion.md) | [Registry-aware multisite replication](https://github.com/ActiveInferenceInstitute/gnn-domain-replication-design/blob/main/studies/second/discussion.md) |
| 03 | [gnn-domain-proof-repair](https://github.com/ActiveInferenceInstitute/gnn-domain-proof-repair) | [Stale probes and repair abstention](https://github.com/ActiveInferenceInstitute/gnn-domain-proof-repair/blob/main/studies/primary/discussion.md) | [Transitive proof maintenance](https://github.com/ActiveInferenceInstitute/gnn-domain-proof-repair/blob/main/studies/second/discussion.md) |
| 04 | [gnn-domain-music](https://github.com/ActiveInferenceInstitute/gnn-domain-music) | [Tempo forecasting under delayed and missing cues](https://github.com/ActiveInferenceInstitute/gnn-domain-music/blob/main/studies/primary/discussion.md) | [Harmonic inference after modulation](https://github.com/ActiveInferenceInstitute/gnn-domain-music/blob/main/studies/second/discussion.md) |
| 05 | [gnn-domain-supply-chains](https://github.com/ActiveInferenceInstitute/gnn-domain-supply-chains) | [Report timing against the replenishment clock](https://github.com/ActiveInferenceInstitute/gnn-domain-supply-chains/blob/main/studies/primary/discussion.md) | [Expiry and substitution in replenishment](https://github.com/ActiveInferenceInstitute/gnn-domain-supply-chains/blob/main/studies/second/discussion.md) |
| 06 | [gnn-domain-astronomy](https://github.com/ActiveInferenceInstitute/gnn-domain-astronomy) | [Scheduling with delayed photometry](https://github.com/ActiveInferenceInstitute/gnn-domain-astronomy/blob/main/studies/primary/discussion.md) | [Transient prevalence under spectroscopic selection](https://github.com/ActiveInferenceInstitute/gnn-domain-astronomy/blob/main/studies/second/discussion.md) |
| 07 | [gnn-domain-ants](https://github.com/ActiveInferenceInstitute/gnn-domain-ants) | [Encounter quality and reserve activation](https://github.com/ActiveInferenceInstitute/gnn-domain-ants/blob/main/studies/primary/discussion.md) | [Trail allocation after route disruption](https://github.com/ActiveInferenceInstitute/gnn-domain-ants/blob/main/studies/second/discussion.md) |
| 08 | [gnn-domain-causal-discovery](https://github.com/ActiveInferenceInstitute/gnn-domain-causal-discovery) | [Audit-conditioned causal discovery](https://github.com/ActiveInferenceInstitute/gnn-domain-causal-discovery/blob/main/studies/primary/discussion.md) | [Encouragement under latent confounding](https://github.com/ActiveInferenceInstitute/gnn-domain-causal-discovery/blob/main/studies/second/discussion.md) |
| 09 | [gnn-domain-transit](https://github.com/ActiveInferenceInstitute/gnn-domain-transit) | [Transfer holding with successor uncertainty](https://github.com/ActiveInferenceInstitute/gnn-domain-transit/blob/main/studies/primary/discussion.md) | [Headway holding against demand-induced bunching](https://github.com/ActiveInferenceInstitute/gnn-domain-transit/blob/main/studies/second/discussion.md) |
| 10 | [gnn-domain-case-law](https://github.com/ActiveInferenceInstitute/gnn-domain-case-law) | [Time-locked retrieval across query families](https://github.com/ActiveInferenceInstitute/gnn-domain-case-law/blob/main/studies/primary/discussion.md) | [Historical validity under supersession](https://github.com/ActiveInferenceInstitute/gnn-domain-case-law/blob/main/studies/second/discussion.md) |

Use the current repository names for checkouts. Earlier aliases in the [registry](registry-v2.json) identify archived records. Each domain runs on its own. Keep sibling directories side by side for a cross-repository audit.

The [shared package](packages/gnn_research/) contains the reference methods and their tests. To check an offline consumer, run `python3.15 scripts/export_public.py ../gnn-domain-bees`. The [exporter](scripts/export_public.py) checks 58 locked files, including the shared [public runner](packages/gnn_round/), executor, native inference specifications and Lean sources. Apply changes to an unregistered successor with `--apply`. The exporter rejects source drift, conflicting local edits and modifications to frozen studies. An existing file, including `run.sh` or a newly exported file, must match either the incoming version or a digest in the consumer's existing locks. Only `methods.lock.json` and `round.lock.json` may be replaced without a prior digest, after the old entries are checked. The earlier `export_methods.py` command delegates to the same checks.

[Formal verification](formal/decision-check/) covers the conditional decision results. The [independent audit](https://github.com/ActiveInferenceInstitute/gnn-benchmarks/blob/main/scripts/independent_public.py) checks recorded observations and paired estimates separately.


## Run the offline checks

Use Python 3.14 or 3.15, Git and a POSIX shell. Run the commands from the repository root. Only execute trusted local study components.

```sh
export PYTHON=python3.15
sh run.sh quick
sh run.sh check
PYTHON=python3.14 sh run.sh check
```

## Inspect and compare existing records

```sh
python3.15 locate.py 07 second
python3.15 dispatch.py --siblings ..
python3.15 dispatch.py --export output/tasks
```

The first command resolves a study. The second needs all sibling checkouts. The last writes local task records to a new directory. It launches no worker. Use `dispatch.py --check-receipts` with independently produced benchmark evidence for the historical controls. An audit of fixture files alone cannot establish independent reproduction.

[Validation summary](evidence/validation-summary.json) · [Receipt standards](STANDARDS.md) · [Paired methods](docs/paired.md) · [Developer guide](docs/README.md)

## Earlier controls and reproduction notes

[Study protocol](docs/generative.md) · [Shared methodology](packages/gnn_research/METHODS.md) · [Claims](docs/claims.md) · [Build the paper](docs/manuscript/README.md) · [License](LICENSE)

The original controls retain their historical model names and file identifiers. The new study protocols use separate records. The [developer guide](docs/README.md) covers the original fixtures.

### Model analysis

Can receipt availability and report integrity be inferred from one completion flag?

Across 160 audit runs, 10 were complete. In 110 incomplete runs the other nine rows remained verified. In 40 runs none of those nine retained verification. Rotating the affected case repeats some identical controls. Cell counts describe design coverage.

Regenerate the [crossed conditions](evidence/model-study.json) with `python3.15 scripts/model_study.py`. [Compare the status truth table](tests/test_model_study.py).

### Follow-up analysis

How far does one defect in a linked benchmark report propagate?

All 10 constructed rows passed intact and 10 passed at tolerance. Expectation drift left 9 passing and excess deviation left 9. A duplicate case left 0 passing and a stale report pin left 0. The report and receipts are constructed fixtures that exercise the join under assumed pins.

Regenerate just this [analysis](evidence/robustness.json) with `sh run.sh robustness`. The [calculation](scripts/robustness.py) and [tests](tests/test_robustness.py) accompany the results. Run `sh run.sh evidence` for both the original pilot and the follow-up. Use `git diff --exit-code -- evidence` to check the regenerated records.

Reproduce the model comparison with `sh run.sh model`. Use `sh run.sh robustness` for sensitivity analysis. The [extension](evidence/extension.json), [integration checks](evidence/integration.json) and [assumption checks](evidence/domain-check.json) record different parts of the audit. Read the [public baseline and citation notes](docs/release.md) before interpreting them.
