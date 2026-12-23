# Developer guide

[Project entry](../README.md) · [Contribute](HANDOFF.md) · [Working agreement](../AGENTS.md) · [Program standards](https://github.com/ActiveInferenceInstitute/gnn-research/blob/main/STANDARDS.md)

Run the offline checks from the root with `PYTHON=python3.15 sh run.sh check` and `PYTHON=python3.14 sh run.sh check`. Git and a POSIX shell are required. The reference path works from this checkout alone. See [the paper](../paper/gnn-research.pdf) and [the build guide](manuscript/README.md) for the separate rendering prerequisites.

[Reference schema](../schemas/reference-v1.schema.json) · [Audit methods and replay](methods.md) · [Observed fixture status](../evidence/fixture-status.json) · [Future-study promotion gates](../BACKLOG.md)

The audit works with pre-existing v1 producers. To check compatibility from sibling checkouts, `python3 dispatch.py --siblings ..` reads each domain's tracked expected envelope. For a receipt audit, collect explicit receipts and use `--check-receipts` with the independent benchmark report and its pins. A fixture-only audit has no basis for promotion, even if the supplied records are structurally valid.

## Reproduction and publication

[Study methods](methods.md) · [Paper and build instructions](manuscript/README.md) · [Release checklist](release.md) · [Pilot data](../evidence/pilot.json) · [Change log](../CHANGELOG.md)
