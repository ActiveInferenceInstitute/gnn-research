# Scope of the Lean check

Does agreement across report layers identify an independent numerical expectation?

The paper-specific module `Domain.lean` uses `FepSketches.finite_probability`. The checked declarations are `status_channel_equal`, `status_law_equal`, `gate_does_not_identify_independence`.

The empirical scope of the executable check is narrower than a claim about real-world performance. All values and report layers are constructed. This tests the information available to the hub and does not measure benchmark independence in practice.

## Reproduction

Run `python3 scripts/domain_check.py` from the repository root and compare `evidence/domain-check.json` to the committed version. Run `python3 -m unittest discover -s tests -p test_domain_check.py` for independent boundary cases.

For the separate proof audit, extract `Program/Proofs/PaidRead.zip` from the local restart and follow its README. Use a local copy of the dependencies pinned in `lean/lake-manifest.json`. Compare `formal/Domain.lean` to `PaidRead/lean/Domains/gnn-research.lean` byte for byte. Run `sh check.sh` from the extracted `PaidRead` folder. The verifier reports the axioms used by every theorem. No Mathlib installation is required for the standard numerical comparisons.
