# Audit histories

## A controlled model of production histories

A synthetic design defines a binary target. A producer reports it correctly with probability 0.86. An independent calculation succeeds with probability 0.93. Both draws are conditionally independent given the target. With probability 0.60 the second calculation instead depends on the first. The dependence is either an input shared by both methods or direct reuse of the result. In the held-out setting three in four dependent histories conceal the link. In the other histories a uniform draw among eight entries gives five intact entries and one each for a wrong tree pin, altered parent and absent parent. These are experimental frequencies chosen to exercise failure cases.

Each visible node names a role, a revision, a source tree, a command, parent digests, an answer and a receipt. Hashing the design allows a legitimate shared input. Content hashes and deterministic revision tokens model a registry supplied by an operator. We assume that registry is fixed before a decision. The synthetic strings do not authenticate the operator.

::: {#def:eligible .definition title="Eligible comparison"}
An audit accepts correctly exactly when the producer and the independent evaluator agree, both derivations are intact and neither consumed the other's answer or an unapproved common calculation. Two independent but erroneous calculations can satisfy this criterion.
:::

The rule in [@def:eligible] targets evidence of a comparison. A separate endpoint records agreement on an incorrect target. The simplest gate accepts equality. The next checks terminal pins and distinct identities. The third walks both dependency paths, rejects missing or cyclic ancestry and requires separate calculations rooted in the allowed design. If $L$ and $R$ are their ancestor sets and $D$ is the permitted design, its overlap test is

$$
(L \cap R) \setminus D = \varnothing .
$$ {#eq:ancestry}

The gate sees the recorded graph only. The evaluator retains the true history. The executable microcase constructs a pair of graphs with the same nodes, values and digests under an independent calculation and concealed reuse. Disclosure of a common input changes this result.

::: {#prop:history-collision .proposition title="An error floor for an ambiguous record"}
Suppose the probability masses of eligible and ineligible histories yielding one particular record are $u$ and $v$. Any rule accepting that record with probability $a$ incurs at least the smaller mass in errors.
:::

For [@prop:history-collision], the contribution of that record to expected error is

$$
u(1-a)+va \geq \min(u,v), \qquad 0 \leq a \leq 1 .
$$ {#eq:collision}

The expression is a convex combination. Choosing the more likely class reaches the bound. The Lean proof also verifies that disclosing additional ancestors preserves an existing rejection witness when the permitted set stays fixed. Neither result requires a cryptographic collision. The same bytes have two possible causal explanations.

An ancestry audit can locate a reusable source when it is named. A second evaluation team would need separate control of expected values, a record of permitted common inputs and an observation of how missing inputs are handled. Those choices enter the interpretation of the result as directly as the numerical tolerance.

For empirical validation, commission two independent implementations of an unfamiliar, public calculation. Freeze the data and tolerance before teams begin. An external custodian would retain access logs and inject disclosed, hidden and absent inputs into blinded duplicates of the same tasks. Compare false acceptance and false rejection by task family, withholding complete families until the final audit. A failure of the ancestry gate on a fully disclosed common input would contradict its implementation claim. A hidden link disclosed only by a custodian tests the value of an additional observation. No such external custody records enter the present experiment.

## Small independent check

Use a target of one and two matching outputs. Both terminal digests pass. A shared calculation is disqualifying when present in both parent sets. Replace the hidden route of computation with a separate visible branch carrying the same bytes. Equality of the entire graph with an honestly independent record follows by construction. This is a counterexample to identification from public records.
