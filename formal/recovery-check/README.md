# Recovery weights and deletion sensitivity

This post hoc analysis uses 20 public studies, each with 512 paired labels reused across mechanism, stress and restoration. It evaluates sensitivity of the recorded means. Pairs stay together, each setting is examined separately, and no new worlds are drawn. The complete [results](cells.json), [interpretations](interpretations.json), [baseline source hashes](baseline.json) and [claim review](REVIEW.md) accompany the proofs.

## Replay

Run from this directory with all twelve complete public repositories side by side. Supply their parent directory in place of `../../..` if needed.

~~~sh
python3.15 -I -B test_sensitivity.py
python3.15 -I -B check.py --quick --repositories ../../..
python3.15 -I -B check.py --repositories ../../.. --packages /path/to/lean/.lake/packages
~~~

The first command tests formulas on six controls, including exhaustive comparison with retained subsets for all 3,900 vectors of length two through five over the integers from −2 to 2. The second checks Git ancestry, 274 baseline objects, current protocol and ledger bytes, every contrast, threshold and deletion witness, and regenerates the exact Lean statements. It checks the recorded axiom inventory without compiling Lean. Python 3.14 also works.

The last command recompiles source in a temporary directory and audits all declarations. It requires Elan, Lean 4.37.0 and the nine compiled package checkouts pinned in [the upstream manifest](../decision-check/upstream/lean/lake-manifest.json). See [environment setup](../decision-check/README.md). Compilation trusts the installed toolchain and dependency binaries. No package manager is invoked during replay.

## Two questions

Let $g$ be the mean paired score difference oriented to favor the proposal when positive. Let $r$ be its mean recovery loss minus the baseline recovery loss. A weight $t$ converts one recovery unit to score units. The sensitivity contrast is $g-tr$. This is a hypothetical valuation. Some recovery measures share events with the score, so adding a debit may value those events twice.

1. **Which preferences survive any nonnegative weight?** A strict lead for every $t$ requires $g>0$ and $r\le 0$. With simultaneous additive errors bounded by $a,b$ and a maximum admissible weight $q$, the sharp test is $a<g$ and $q(r+b)<g-a$. Equality at either endpoint destroys a strict guarantee. These bounds describe a specified rectangle of perturbations. They carry no sampling confidence level.
2. **How many omissions can erase a strict sample lead?** Sign each pair’s score contribution $x_i$ in favor of the leading arm. For any nonnegative cap $z$, deleting at most $k$ pairs removes at most $kz+\sum_i\max(0,x_i-z)$. If this is less than the total, a strict lead survives. Take the largest contributions in descending order until their sum first reaches the total. The final contribution supplies a cap proving one fewer omission cannot suffice. Equal contributions use original row order. The witness digest covers the zero-based prefix indices as compact JSON. A count of zero denotes an initial tie. A null count means every nonempty retained subset preserves the sign. This stress test targets the most influential pairs and makes no claim about random missingness.

[RecoveryMargins.lean](RecoveryMargins.lean) proves both results, the closed endpoint counterexample and a stability bound for optimized two-action information value. Under fixed loss and prior, changing a finite channel perturbs observation value by at most the sum of absolute changes in its joint risk gaps. The paid-observation corollary deducts this bound and the largest additional recovery debit. It is conditional on the specified finite experiment. The 20 simulation workflows need not implement optimal two-action choices.

[StudyMargins.lean](StudyMargins.lean) checks 60 exact weight claims and the numerical inequalities for all 50 strict score comparisons. Python links these rational constants and witness sums to the release. The Lean kernel checks the inequalities and generic deletion theorem. The parser and Python implementations remain outside the proof. Recovery deletion counts are executable diagnostics. All arithmetic starts from the integer or binary64 values decoded from the stored arm scores, before rounding their contrasts. A residual smaller than measurement resolution can therefore affect the exact count. The astronomy example in the review illustrates this limit.

## Attribution and provenance

The extension imports `FEP.JointRiskMargins.value_eq` and its definitions from the [FEP_Formal source edition](https://github.com/ActiveInferenceInstitute/fep_formal/tree/be32b8e6daf0eeed1972381a26e863d8ae6eb629), credited to the Active Inference Institute under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). It uses the [unchanged bundled sources](../decision-check/upstream/) from that revision. The stability, sensitivity and deletion results here are additional statements. The receipt names each package revision and checks the axiom sets against propositional extensionality, classical choice and quotient soundness.
