# Reproduction and interpretation

## Held-out comparison

The preassigned contrast in [@fig:panel7] subtracts the mean for `pinned` from the mean for `ancestry` within matched worlds. The endpoints measure incorrect decisions per audit. The ordered ledgers retain ties and the scores of the alternative policies. Apparent differences across the opening figures and this comparison may reflect different environments or different outcome definitions.

![Mean incorrect decisions per audit across the held-out worlds. Lower values are preferred. The first two rows form the paired comparison.](figures/panel-7.png){#fig:panel7 width=94% fig-alt="incorrect decisions per audit. pinned 0.64062, ancestry 0.50781, agreement 0.70312."}

## Evidence and proof scope

Use Python 3.14 or 3.15 from the repository root. Run `sh run.sh quick` for receipt integrity and two world replays. Run `sh run.sh evidence` to evaluate both environments and the earlier controls. The independent examples and proposed field checks are documented in `docs/generative.md`. The paired contrasts and their denominators are stored in `evidence/generative.json`. Join the two trial files on phase and seed. Each scenario defines a controlled population. The results cannot estimate variability across choices of simulator.

The versioned GNN reader [@gnnsoftware], ontology export [@ontologyvfive] and finite-law routines [@fepsoftware] are authenticated locally. Here the imported tools check the shared infrastructure. The experimental object is an audit process or observation channel rather than an application graph. The Lean module `formal/Domain.lean` states the assumptions of the mathematical results. Its proofs cover the stated identities and implications. Simulation accuracy, implementation fidelity and correspondence with observations require separate checks.

The shared comparison of reports keeps decoder error separate from the cost of collecting observations. The companion guide gives the derivations and the separate proofs. The implementation of each control remains in this repository. A local rendering environment and the separate proof environment are required only for those additional checks.

## Posterior replay

The paired inference record (`evidence/inference.json`) preserves the arm order, phase counts, predictive probabilities and seed-level shift summaries. The shared implementation uses the Python standard library. The distribution includes separately audited JAX and RxInfer runs, together with their software versions and numerical tolerances.

## Reproducing the independent comparison

The validation summary records the study identifiers and content digests of the underlying ledgers. Run the independent benchmark script against the restored sibling repositories to check the signed gains, shifts, tie counts and posterior summaries. The evidence archive includes the source of each validator.

## Public protocol and evidence

Access the [public repository](https://github.com/ActiveInferenceInstitute/gnn-research). The paper uses simulated observations. The original controls, independent validation and prospective replication have different draw records and must be analyzed separately. Results include ties and adverse comparisons. The DOI on the cover identifies this preprint. The public repository retains a dated copy of the original reservation.

The registration index links the twenty protocols to their public commits. Use the independent public checker in the benchmark repository to recompute the summaries from the domain ledgers. Keep recovery differences in their original units and use the common seed order when computing uncertainty.

## Sensitivity analysis and source access

Use [the versioned source](https://github.com/ActiveInferenceInstitute/gnn-research/tree/v2026.12.16) to reproduce the figures. The `exploratory` directory records the additional analysis. The [formal checks](https://github.com/ActiveInferenceInstitute/gnn-research/tree/v2026.12.16/formal/recovery-check) separate calculations on recorded scores from conditional statements proved in Lean. The earlier experiments retain their own labels, protocols and numerical checks.

## Authorship and AI assistance

Daniel Ari Friedman is the named author. Codex and Sol assisted with code, numerical analysis, formalization, literature review, figures and writing. This is a preprint. The computational checks do not constitute independent peer review.
