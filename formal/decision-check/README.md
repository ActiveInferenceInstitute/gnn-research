# Decision checks for twenty paired studies

The [study statements](interpretations.json) describe the conditions under which an additional action improves a specified score. The [receipt](receipt.json) records 47 domain theorems, four shared lemmas and the axiom dependencies of 34 upstream declarations. The underlying decision theory comes from [FEP_Formal, revision be32b8e6](https://github.com/ActiveInferenceInstitute/fep_formal/tree/be32b8e6daf0eeed1972381a26e863d8ae6eb629). The [joint risk margins](upstream/specs/mathematical-foundations/JointRiskMargins.lean) result permits asymmetric channels and reports of probability zero. The [binary observation](upstream/specs/mathematical-foundations/BinaryObservation.lean) result provides a closed form when the prior and channel are symmetric.

## Replay from this directory

Place the ten domain repositories as siblings under one directory. Use the revisions specified by the release. The checker imports trusted study evaluators for small fixed examples. It generates no new study labels, creates no repository data and uses no network service. Python 3.14 and 3.15 support the numerical controls.

~~~sh
python3.15 -I -B test_packet.py
python3.15 -I -B check.py --repositories /path/to/siblings --quick
python3.15 -I -B check.py --repositories /path/to/siblings --exported \
  --packages /path/to/lean/.lake/packages
~~~

The quick check reconciles the stored axiom inventory, dependency pins, source digests and study statements. It reruns the decision examples and two exact upstream enumerations. Only the final command compiles Lean. Omit `--exported` to work from an earlier source-compatible checkout without the formal exports. With that flag the script also compares each `formal/Integrated.lean` and `formal/integrated-obligations.json` against its copy here.

For the full check, provide Elan with Lean 4.37.0 installed, Git and the nine package checkouts with compiled objects at the [pinned revisions](upstream/lean/lake-manifest.json). To prepare a cache on a connected machine, check out the linked FEP_Formal revision in a separate directory and run the following from its Lean project.

~~~sh
cd lean
lake exe cache get
lake build FepSketches.decision_risk
~~~

Use the resulting absolute `.lake/packages` path. This proof environment is separate from the earlier Lean 4.36 study packet. The checker compiles its own FEP_Formal sources and the ten domain modules in a fresh temporary directory. The dependency binaries and installed toolchain are trusted prerequisites. The SHA-256 inventory detects drift relative to this release. Verify the release revision before trusting its contents.

## Interpreting the checks

Every [domain module](domains/) states both its algebraic reduction and its range of application. The associated obligations bind seven files per study, covering the model, design, settings, operators, independent evaluator, JAX policy and intervention. Proofs apply to the stated mathematical assumptions. The checker does not establish implementation equivalence, validity of the synthetic world or performance in observed populations.

For example, the supply report threshold assumes a fair terminal demand state and exactly two orders. Its break-even accuracy of 0.64 applies to the effective report about that state. A noisy earlier snapshot may undergo further state changes before fulfillment. For transit, the two adjacent waiting intervals hold the outer endpoints fixed. The full corridor includes downstream effects. The proof-repair results concern the modeled effort and invalidation costs. They do not assert that an arbitrary Lean candidate passes the kernel.

The [scorer controls](controls.py) use small, deliberately constructed cases, including shorter horizons, extreme settings and decisions outside the fitted policies. They check tie behavior, reversed comparisons, clipped intervals and exact decision boundaries. Receipt values record the target numbers after comparison at absolute and relative tolerances of one trillionth. These examples have no inferential weight in the held-out comparisons.

## Attribution

The unchanged extracts in [upstream](upstream/) retain their original relative paths and [CC BY 4.0 license](upstream/LICENSE). Credit Daniel Ari Friedman, FEP_Formal, [concept DOI](https://doi.org/10.5281/zenodo.19699233). The separate decision bridge, domain arguments and replay code are contributions to this research collection.
