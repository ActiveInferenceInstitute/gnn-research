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

## AI assistance and review status

Daniel Ari Friedman is the proposed author. OpenAI Codex and Sol agents assisted with implementation, testing, analysis, figures and drafting. This working manuscript awaits author and subject-matter review. Its reserved identifier refers to an unpublished draft.
