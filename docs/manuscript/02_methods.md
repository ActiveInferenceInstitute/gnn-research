# Methods

## Design at a glance

The study combines four linked designs rather than one pooled experiment. Table [@tbl:design] states their questions, units, conditions, information boundaries, outcomes and sample sizes so that the primary contrast and the exploratory extensions remain distinct. All fixtures and worlds are synthetic; no field observations enter any row.

| Component | Question | Unit of analysis | Arms or conditions | Information boundary | Primary outcome and uncertainty | Sample sizes |
|:--|:--|:--|:--|:--|:--|:--|
| Provenance-gate simulation | Can a declared-input graph distinguish reproduction from a copied answer? | Matched world and audit record | Agreement, pinned and ancestry gates; development and held-out regimes | Recorded graph only; hidden common source unobserved | Incorrect decisions per audit; paired standard error over worlds | 64 development and 128 held-out worlds |
| Fixture and report audit | Which receipt, report and file defects change verification scope? | Study envelope, report and receipt file | Intact, mixed inventory, 11 single mutations, three file locations, six report faults and five expectation arms | Fixture-only; no sibling execution; operator-supplied pins | Receipt status and verified rows out of 10; deterministic coverage | 10 study cases; 160 factorial runs; six report conditions; five expectation arms |
| Temporal replay | Does a pinned report verify as the audit day advances? | Report bytes, pin and audit day | Ages $-1$, 0, 1, 30, 31 and 365 days at two UTC clock times; matching or mismatched pin; 30-day counterfactual | Producer timestamp and audit date; no trusted clock | Verified rows out of 10; exact boundary comparisons | 24 age-by-clock-by-pin combinations |
| Prospective paired replication | Does restoring one stress factor change the policy comparison? | Matched label reused as a world | Mechanism, stress and restoration phases; 20 studies, two per domain | Same admissible observation interface for both policies; label reuse across phases | Signed paired gain in study units; Monte Carlo standard error over 512 labels; no pooled effect | 20 studies at 512 labels; 40 main settings; 20,480 primary pairs; exploratory 180 cells and 92,160 paired evaluations |

: Design at a glance for the four linked evidence streams. {#tbl:design}

## A controlled model of production histories

The provenance-gate simulation defines a binary target. A producer reports it correctly with probability 0.86. An independent calculation succeeds with probability 0.93. Both draws are conditionally independent given the target. With probability 0.60 the second calculation instead depends on the first; the dependence is either an input shared by both methods or direct reuse of the result. In the held-out setting three in four dependent histories conceal the link. In the remaining histories a uniform draw among eight entries gives five intact entries and one each for a wrong tree pin, an altered parent and an absent parent. These are experimental frequencies chosen to exercise failure cases, not estimates from a population.

Each visible node names a role, a revision, a source tree, a command, parent digests, an answer and a receipt. Hashing the design allows a legitimate shared input. Content hashes and deterministic revision tokens model a registry supplied by an operator. We assume that registry is fixed before a decision, and the synthetic strings do not authenticate the operator. Figure [@fig:design] places this simulation alongside the prospective paired design described below.

::: {#def:eligible .definition title="Eligible comparison"}
An audit accepts correctly exactly when the producer and the independent evaluator agree, both derivations are intact and neither consumed the other's answer or an unapproved common calculation. Two independent but erroneous calculations can satisfy this criterion.
:::

The rule in [@def:eligible] targets evidence of a comparison; a separate endpoint records agreement on an incorrect target. The simplest gate accepts equality. The next checks terminal pins and distinct identities. The third walks both dependency paths, rejects missing or cyclic ancestry and requires separate calculations rooted in the allowed design. If $L$ and $R$ are their ancestor sets and $D$ is the permitted design, the overlap test in [@eq:ancestry] is

$$
(L \cap R) \setminus D = \varnothing .
$$ {#eq:ancestry}

The gate sees the recorded graph only. The evaluator retains the true history. The executable microcase constructs a pair of graphs with the same nodes, values and digests under an independent calculation and concealed reuse; disclosure of a common input changes this decision. To state the simulation's estimands without ambiguity, we distinguish gate errors from wrong-target agreement.

::: {#def:gate-errors .definition title="Gate errors and wrong-target agreement"}
For a matched world let $E\in\{0,1\}$ indicate that the eligible event holds and let $\hat E_g\in\{0,1\}$ be gate $g$'s recorded decision. The gate error is $\mathbf{1}\{\hat E_g\neq E\}$, so a false acceptance of a dependent history and a false rejection of an eligible comparison both count. The paired contrast between two gates is the mean within-world difference of their error indicators over the matched worlds. A wrong-target agreement is the event that the agreement gate accepts while the producer's reported answer differs from the realised binary target.
:::

::: {#prop:history-collision .proposition title="An error floor for an ambiguous record"}
Suppose the probability masses of eligible and ineligible histories yielding one particular record are $u$ and $v$. Any rule accepting that record with probability $a$ incurs at least the smaller mass in errors.
:::

For [@prop:history-collision], the contribution of that record to expected error in [@eq:collision] is

$$
u(1-a)+va \geq \min(u,v), \qquad 0 \leq a \leq 1 .
$$ {#eq:collision}

The expression is a convex combination. Choosing the more likely class reaches the bound. The Lean development in `formal/Domain.lean` proves this lower bound together with the statement that disclosing additional ancestors preserves an existing rejection witness when the permitted set stays fixed. Neither result requires a cryptographic collision; the same bytes can have two possible causal explanations. The collision is between hidden production histories, not between hash values.

## File-level controls

The next checks isolate the earlier question of where a defect propagates. Their experimental units are edited files and reports, and we analyse them separately from the generated histories. A constructed envelope carries a schema identifier, repository, branch-derived case, synthetic stage, SHA-256 of the GNN bytes and a map of declared metric names to finite numbers. The audit classifies each case as absent, invalid, unverified or externally verified and never promotes fixture evidence.

We report three structural controls. First, ten intact envelopes spanning two reference families test shape coverage. Second, a mixed inventory removes three files and replaces three with a malformed digest, a duplicate member or a stale schema. Third, a one-case mutation sweep independently applies eleven decoding, identity and metric errors, and a file-location sweep compares a regular receipt with an internal link to identical bytes and a link outside the selected directory. Every script run observes a fixed fixture date and prohibits evidence promotion. The fixture design requires no stochastic sampling or inference over a population; it measures implementation properties under specified inputs. The four frontmatter plates summarise these controls in [@fig:panel1], [@fig:panel2], [@fig:panel3] and [@fig:panel4].

## Registry and reference envelope

The ordered launch registry defines twelve unique assignments: the hub, the benchmark and ten domain studies. The two shared projects have distinct owners in the sense of repository scope. Domain identifiers run from 01 through 10 and determine the prefix of their branch and case labels. Twenty future-study proposals occupy identifiers 11 through 30. The two sets are checked independently, so a proposed study cannot silently add a receipt obligation by entering the active registry.

The envelope is described in JSON Schema Draft 2020-12 and verified offline by a standard-library reader. It contains an interface version, repository, branch-derived case, synthetic stage, SHA-256 of the GNN bytes and a map of declared metric names to numbers. JSON duplicate members are rejected during decoding; RFC 8259 highlights the interoperability problem when object members share a name [@hutton2022schema; @bray2017json]. Registry membership and the resolution of filesystem links are additional runtime checks.

For the information-value family, the named outputs are the net values of sampling a repeat, sampling from a fresh source and stopping. Conceptually, for action $a$ with outcome $Y_a$, fixed current observations $D$ and latent state $X$, the net value in [@eq:m72809c283e40] is

$$
V(a) = H(X \mid D) - \mathbb{E}_{Y_a \mid D,a}\left[H(X \mid D,Y_a,a)\right] - c(a).
$$ {#eq:m72809c283e40}

This expression leaves the observation model, including the probability of copying the previous signal, to the domain project and independent benchmark. The filter family has four scalar summaries drawn from a fixed observe-predict-observe sequence. With prior $\pi$, observation likelihood matrices $A$ and transition matrix $B$, filtering starts with $p_0(x) \propto A_{0x}\pi_x$, predicts $\widehat p_1(x') = \sum_x B_{x'x}p_0(x)$ and updates $p_1(x') \propto A_{1x'}\widehat p_1(x')$. Sequence probability is the product of the two normalising constants. The hub checks the declared metric vocabulary for each family; the benchmark performs the absolute-error comparison and keeps the details of those calculations. Exact metric names and tolerances are frozen in the reference interface rather than inferred from the receipt under test.

## Status rule

The observation date accompanies every audit. For an expected case $i$, let $R_i$ denote the receipt bytes and $s(R_i)$ their SHA-256 digest. Let $b_i$ be a row in an eligible benchmark report. The hub advances a structurally valid receipt when the report records success and binds the receipt and model according to the rule in [@eq:m46c63e61c40c], namely

$$
\mathrm{external}_i =
\mathrm{valid}(R_i)
\land \mathrm{eligible}(b_i)
\land [s(R_i) = b_i.\mathrm{receipt\_sha256}]
\land [I(R_i)=I(b_i)],
$$ {#eq:m46c63e61c40c}

where $I$ comprises the five nonmetric envelope fields. The source digest also matches the expected model digest reported by the benchmark. Eligibility requires the supplied report digest, the evaluator revision, combined checkout-and-receipt mode, clean checkouts and the named case's success verdict. Each success must include aligned fixture, checkout example and receipt subrecords. The hub checks reported observations, deviations and tolerances for consistency; the benchmark supplies the numerical expectations. For a read-only audit, presence and structural validity come from the selected directory, while trust in the report producer and the provenance of the supplied pins come from the operator. The matrix uses concepts of provenance entities and generating activities, while its JSON encoding is specific to this program [@moreau2013prov].

## Report linkage and rejection scope

A separate constructed report supplies one successful benchmark row for each intact envelope. Each row has separate records for the fixture, checkout example and receipt evidence. All three start with zero in every declared metric. We alter the first information-value case's repeat net value, measured in nats, and recompute the report pin for each variant except the stale-pin control. In the disagreement variant, we set the fixture expectation and observation to $10^{-12}$ nats, leaving its stated deviation at zero and the other layers unchanged. For the boundary variants, we instead change the checkout example's observation and deviation together to $10^{-12}$ or $2\times10^{-12}$ nats. Report-wide controls append a duplicate case row or add one trailing space after hashing. The outcome is the number of receipts classified as externally verified in the constructed join, and we also record which cases retain that status.

## Joint failure model

For the two reference families we distinguish three quantities. The control predicts numerical outputs, the benchmark measures agreement, and the hub determines which comparisons can be attributed to the supplied bytes. Write $G$ for report-wide eligibility and $L_i$ for the conjunction of all receipt and case checks for row $i$. Let $n$ count the ten domain cases in the registry, excluding the hub and benchmark. We predict the verified count $K$ and completion flag $C$ by [@eq:mfcc0985ee717]:

$$
K = G \sum_{i=1}^{n} L_i,\qquad C = \mathbf{1}\{K=n\}.
$$ {#eq:mfcc0985ee717}

::: {#def:failure-scope .definition title="Local and report-wide verification loss"}
Given the indicators $G$ and $L_1,\ldots,L_n$ of [@eq:mfcc0985ee717], a defect is *case-local* when $G=1$ and exactly one case indicator $L_i$ changes from 1 to 0; verification is then lost locally and the other $n-1$ rows retain their status. A defect is *report-wide* when $G=0$, so every case becomes unverified regardless of the local indicators and the verification loss is global. A run is complete exactly when $C=1$, which cannot distinguish a local defect from a report-wide one.
:::

The factorial audit crosses an intact, missing, malformed or whitespace-modified receipt with an intact report, an omitted case, a dirty checkout or a stale report pin. Each cell rotates through every registry position, giving $10\times4\times4=160$ runs. A missing or malformed file retains that classification even when the report is rejected. For each focal case we examine both its classification and the count of other verified rows. The model fails if a case-local defect changes another row, or if any row passes against a stale pin. The audit script reruns the actual join for every cell with zero-valued synthetic controls; rotations of the intact condition are repeated controls.

## Report observation days

::: {#def:report-age .definition title="Calendar age of pinned evidence"}
For a report $R$ with a parsed UTC timestamp, let $d_R$ be its UTC calendar day. For audit day $d$, the recorded age is $a(R,d)=d-d_R$ in days. Eligibility in the temporal dimension requires $a(R,d)\geq 0$.
:::

The audit's date input has no hour or minute, so two times of day can have equal age under [@def:report-age]. For an otherwise eligible report and fixed receipt files, write $J_i(R)$ for the per-case join predicate and $M(R,p)$ for the match between the report bytes and pinned digest $p$. Then the verified-row count is given by [@eq:receipt-temporal-gate]:

$$
N(R,p,d) = \mathbf{1}\{M(R,p)\}\,\mathbf{1}\{a(R,d)\geq 0\}
                 \sum_{i=1}^{10}\mathbf{1}\{J_i(R)\}.
$$ {#eq:receipt-temporal-gate}

::: {#prop:receipt-replay .proposition title="Replay is monotone in the audit day"}
For fixed report bytes, pins and receipt inputs, increasing $d$ can only preserve or increase the verified-row count. In the accepted region, age alone cannot change the result. By [@eq:receipt-temporal-gate], the two predicates that involve the pin and per-case evidence are constant in $d$. The day predicate is a step function that switches on at $d_R$. If an independent freshness policy imposed $a\leq L$, the same artifact would instead have a finite acceptance interval ending at $d_R+L$.
:::

The script holds the report rows, evaluator revision and receipts fixed. It sets report time to either 00:00:00 or 23:59:59 UTC at ages $-1, 0, 1, 30, 31, 365$ days, then runs the actual audit against matching and mismatching digests. A counterfactual 30-day policy is calculated from the observed v1 count with the same inputs. The cap tests a policy distinction and supplies no estimate of an optimal freshness window.

## Shared numerical expectations

We hold the other nine cases fixed and compare five staged audits through the actual audit. The control uses the fixture's zero-valued repeat net. The producer-only arm changes that metric to 0.25 nats in the receipt, retains the original expectation and explicitly reports numerical failure. A separate arm labels every layer successful, with current receipt and example hashes, but retains the original expectation and the out-of-tolerance deviation; this arm tests the hub's own consistency check. The shared-expectation arm places 0.25 nats in all corresponding observations and expectations, recomputes the receipt, example and report digests, and uses the newly matching pin. Its stale-pin control supplies exactly the same updated artifacts under the original digest. The expected ordering is one local failure in the producer-only arm, ten matching rows under the shared expectation, and global withholding with the old pin.

::: {#prop:receipt-independence .proposition title="A completion flag cannot identify independent production"}
Two production processes can yield the same passing completion flag, one with an independent expectation and one with a shared expectation. The gate therefore has no decision function that recovers independence from that bit across both cases.
:::

The two records witnessing [@prop:receipt-independence] can have different digests. The specific equality is in the reported completion status. Inspecting a digest establishes the identity of a recorded artifact relative to a trusted pin; the origin of a value inside that artifact is an additional question. The Lean theorems `status_channel_equal`, `status_law_equal` and `gate_does_not_identify_independence` in `formal/Domain.lean` check the finite-probability projection and the non-existence of such a decision function.

## Independent simulation protocol

The validation protocol separates the aims, data-generating mechanisms, estimands, methods and performance measures [@morris2019simulation]. A second implementation draws each world. Both policies receive the same admissible observations. A second evaluator reconstructs charges and recovery from the realised decisions. The experiment shares model assumptions and policy definitions with the earlier study. The prospective replication then commits its twenty protocols and scoring rules before fresh labels are drawn; the public declaration precedes the first draw, and no outcome-dependent stopping rule is used.

Let $g_{ic}$ be the score gain for world $i$ in condition $c$, oriented so that a benefit is positive. Each label is reused across the mechanism and stress conditions, and a single-factor restoration reuses the same label again. The unit of uncertainty is the paired world. For $n=512$ we estimate the change in effect and its Monte Carlo variance by [@eq:m5e24285ad9e2]:

$$
d_i = g_{i,S}-g_{i,M}, \qquad
\widehat{\Delta}=\frac{1}{n}\sum_{i=1}^{n}d_i, \qquad
\widehat{\mathrm{Var}}(\widehat{\Delta}) =
\frac{\sum_{i=1}^{n}(d_i-\widehat{\Delta})^2}{n(n-1)}.
$$ {#eq:m5e24285ad9e2}

This estimator retains within-label dependence. Differences between settings can combine several changes to the world law; sensitivity checks using development labels isolate particular changes. Uncertainty about a real population or a misspecified simulator is outside this calculation. The registered primary estimate is the mean stress gain with its paired standard error; secondary outcomes are the mechanism estimate, the stress-minus-mechanism shift and the recovery difference in original recovery units. For a diagnostic run that restores one factor of the stress setting to its mechanism value, the paired restoration contrast and its Monte Carlo standard error are given in [@eq:pairedrestore]:

$$
d_i = g_i(r)-g_i(s), \qquad
\bar d=\frac{1}{n}\sum_i d_i, \qquad
\mathrm{SE}(\bar d)=\sqrt{\frac{\sum_i(d_i-\bar d)^2}{n(n-1)}}.
$$ {#eq:pairedrestore}

The effect in [@eq:pairedrestore] measures how the policy comparison changes. A positive value can arise even when both policies deteriorate. Parentheses report paired standard errors; a tie means equal utility on one label, and the tie count in [@tbl:stress-restoration] includes ties on which the full reference outputs differ, including differences in reported probabilities. Ties, wins, losses, action changes and changes with equal utility are reported separately, and no pooled effect is computed across domains because units differ. Exploratory diagnostics selected after the registered outcomes reuse the public labels; they add no independent draw and are labelled as exploratory throughout. Figure [@fig:design] gives the evidence flow for both the gate simulation and the paired design.

![Design and evidence flow for the provenance-gate simulation and the prospective paired replication.](figures/design.png){#fig:design width=94% fig-alt="Two-panel design and evidence-flow schematic. Left: provenance-gate simulation over 64 development and 128 held-out worlds with producer accuracy 0.86, recheck accuracy 0.93 and dependence probability 0.6; held-out errors are agreement 90 of 128, pinned 82 of 128 and ancestry 65 of 128, with all 65 ancestry errors concealed and paired ancestry-minus-pinned difference −0.13281 errors per audit (SE 0.030114). Right: prospective paired design with 20 studies across 10 domains, 512 matched labels per study across mechanism, stress and restoration, 20,480 primary pairs across 40 settings, 7,918 tied scores, 2,340 changed tied-score pairs, 6 all-tie settings and 4 sign reversals; exploratory grid has 180 cells and 92,160 paired evaluations."}
