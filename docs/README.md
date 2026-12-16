# Developer guide

[Project entry](../README.md) · [Codex handoff](HANDOFF.md) · [Working agreement](../AGENTS.md) · [Program standards](https://github.com/ActiveInferenceInstitute/gnn-research/blob/main/STANDARDS.md)

Run the offline gate with `sh run.sh` on Python 3.12 or later. Use `uv run --frozen --offline python -m unittest discover -s tests` for a locked environment. No credentials, network or sibling clone are required. The initial scope is an offline research control. No public release or independent replication has been certified.

[Reference schema](../schemas/reference-v1.schema.json) · [Audit methods and replay](methods.md) · [Observed fixture status](../evidence/fixture-status.json) · [Deferred promotion gates](../BACKLOG.md)

The audit works with pre-existing v1 producers. To check compatibility from sibling checkouts, `python3 dispatch.py --siblings ..` reads each domain's tracked expected envelope. For a receipt audit, collect explicit receipts and use `--check-receipts` with the independent benchmark report and its pins. A fixture-only audit has no basis for promotion, even if the supplied records are structurally valid.

## Reproduction and publication

[Study methods](methods.md) · [Paper and build instructions](manuscript/README.md) · [Release checklist](release.md) · [Pilot data](../evidence/pilot.json) · [Change log](../CHANGELOG.md)
