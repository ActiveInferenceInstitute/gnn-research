> Historical design background. Current repository names and contribution instructions are in the README.

# Research interface v1

## Ownership

H maintains these conventions and [the registry](registry.json). B owns [goldens and scoring](https://github.com/ActiveInferenceInstitute/gnn-benchmarks). Projects 01–10 own their own models, fixtures, code, papers and tests. No project writes another repository. Supporting engines remain separate dependencies. Use the existing [downstream adoption guide](https://github.com/ActiveInferenceInstitute/Generalized_Notation_Notation/blob/main/docs/gnn/integration/downstream_adoption.md).

## Offline numerical control

From a domain checkout, `python3 reference.py` emits one JSON object to stdout. The six required keys are `schema` equal to `gnn-research/reference-v1`, `repository` equal to the short repo name, `case` equal to the branch suffix without codex/, `stage` equal to `synthetic`, `source_sha256` over the exact GNN bytes, and `metrics` with finite JSON numbers. Disallow extra fields and duplicate keys. Compare absolute error at most 1e-12. Require the exact metric names for the registered case family. A compatible reader validates the [reference JSON Schema](schemas/reference-v1.schema.json), rejects duplicate member names during decoding and checks identity against the registry. A staged fixture is evidence of fixture compatibility only.

- 01–03 emit repeat_net, fresh_net and stop_net in nats. The prior already reflects a positive report. The probability of copying varies by case. The reference uses neutral outcome preferences, information gain minus explicit sampling cost, and a static latent state.
- 04–10 emit first_posterior, prediction, last_posterior and sequence_probability in probability units. A maps hidden state columns to observation rows. B maps prior columns to next-state rows for one passive action. Observe index 0, predict one step, observe index 1. These filters are deliberately small regression controls.

## Evidence status

H validates receipt completeness and identity without executing sibling code. B independently compares numbers. An externally verified receipt requires a pinned B report from combined checkout-and-receipt mode at a clean evaluator revision, plus a successful row with a clean full checkout revision, matching model identity and the SHA-256 over the exact receipt bytes. Record the UTC observation date. Preserve absent, invalid and unverified rows. [Replay the audit](docs/methods.md)

## Provenance and evolution

Keep the real GNN source, parser commit, parser-file digests and parsed record together. Regeneration is explicit. Make a new case ID when changing the scientific question. A new interface version needs parallel support and migration tests before breaking v1. Do not change an expected answer merely to match the implementation.

## Domain experiment record

Version the model, simulator and benchmark separately. Freeze independent test units, seeds and exclusions. Record UTC time, Git commit, dirty status, source digest, parser revision, input and configuration hashes, units, clock, horizon, prior, likelihood, transition, preference convention and cost scale. Separate the public observation stream from evaluator truth and unchosen outcomes. Log policy distributions, selected actions, ties, missing observations, timeouts and nondecisions. Use matched budgets and paired comparisons with uncertainty over independent units.

Grade every claim as proposed, parsed, synthetic control, simulated comparison, empirical evaluation or independently reproduced. Name the command and evidence for every upgrade. Preserve failure cases. Never infer general superiority from these control metrics. Respect dataset terms and use synthetic examples by default.
