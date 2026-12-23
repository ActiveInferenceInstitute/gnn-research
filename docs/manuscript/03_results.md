# Results

We report the primary held-out gate contrast first, then the structural and failure-scope controls, the temporal and expectation boundaries, and finally the prospective paired replication with its validation and null findings. Exploratory diagnostics are identified as such whenever they appear.

## Primary held-out contrast: ancestry reduces errors but not concealed dependencies

The primary provenance-gate comparison is the paired difference between the ancestry gate and the pinned gate over the 128 held-out worlds. In the development regime both terminal gates made 44 errors among 64 histories, and the ancestry gate resolved all 44. In held-out evaluation the agreement, pinned and ancestry gates made 90, 82 and 65 errors, respectively, corresponding to 0.703125 (SE 0.04054), 0.640625 (SE 0.04258) and 0.5078125 (SE 0.04436) incorrect decisions per audit. The transition from pins to ancestry corrected 17 decisions, left 111 unchanged and worsened none. The mean paired difference was −0.13281 errors per audit with paired standard error 0.03011, with 17 favourable, 111 tied and 0 adverse worlds under the error definition of [@def:gate-errors].

All 65 remaining ancestry errors involved a concealed dependency: the concealed-history rate was 0.5078125, equal to the ancestry error rate. The graph test eliminated the declared defects in these worlds while its absolute error rose from 0 in development to 0.50781 in the held-out phase, still below the pinned gate's 0.640625. That realised rate reflects the simulated prevalence of concealment and the gate's decision to trust a complete graph; the theoretical minimum in [@eq:collision] and [@prop:history-collision] could be lower for a skeptical gate, but rejecting every case would discard the 28 eligible comparisons in the held-out set (0.21875 of 128 worlds). The wrong-answer endpoint tells a different story: agreement on an incorrect target occurred in 11 held-out worlds (0.0859375, SE 0.02487). A copied correct answer can be useful for reproducing a computation while failing the independence criterion. In the executable microcase from [@fig:design], the clean and concealed graphs produced an observable collision (1), the shared-input case was falsely accepted by the pin gate (1) and was rejected once the common input was disclosed (0).

![Mean incorrect decisions per audit across the held-out worlds. Lower values are preferred. The first two rows form the paired comparison.](figures/panel-7.png){#fig:panel7 width=94% fig-alt="Mean incorrect decisions per audit across 128 held-out worlds, with ±1 standard error: pinned 0.64062 (82 of 128, SE 0.04258); ancestry 0.50781 (65 of 128, SE 0.04436); agreement 0.70312 (90 of 128, SE 0.04054). Paired ancestry-minus-pinned difference −0.13281 errors per audit (SE 0.030114; 17 favourable, 111 tied, 0 adverse worlds)."}

## Structural, mutation and file-location controls

All ten intact receipts passed structural validation offline: three information-value envelopes and all seven filter envelopes. No fixture advanced to externally verified, because the fixture audit disallows promotion. The mixed inventory distributed the ten assignments across three open states, with three absent files, three invalid files and four structurally valid but unverified envelopes, while zero became externally verified. Table [@tbl:receipt-status] gives the mutually exclusive counts for both fixture sets; the opening plates visualise the intact and mixed inventories in [@fig:panel1] and [@fig:panel2], the mutation sweep in [@fig:panel3] and the file-location control in [@fig:panel4].

| Receipt status | Intact fixture set | Mixed fixture set | Trigger in mixed set |
|:--|--:|--:|:--|
| Absent | 0 | 3 | Input file omitted |
| Invalid | 0 | 3 | Malformed digest, duplicate key or stale schema |
| Unverified | 10 | 4 | Intact envelope with no eligible benchmark row |
| Externally verified | 0 | 0 | Fixture audit disallows promotion |
| Total assignments | 10 | 10 | Fixed domain registry |

: Receipt status counts for the intact and mixed fixture inventories. {#tbl:receipt-status}

All eleven targeted mutations produced invalid rows. The decoder rejected three malformed serialisations (duplicate nested key, truncated JSON and non-JSON NaN). Four envelopes failed the schema, identity, stage or digest requirement (wrong repository, stale schema, malformed digest and wrong stage). Four metric records failed on a boolean, numeric string, exponent that overflowed to infinity or extra metric. Each mutation changed one input at a time in the same reference case, so the three classes measure distinct rejection surfaces without mixing failures from separate studies.

The file-location control accepted the regular receipt and the link whose destination was inside the receipt directory, leaving both structurally valid but unverified. It rejected the external link even though the destination contained identical bytes. Successful structural classification therefore requires the same evidence-directory boundary for all assignments; the exact per-run records are stored in `evidence/pilot.json` and `evidence/fixture-status.json`.

## Report faults and verification scope

In the constructed report join, intact and exact-tolerance conditions verified all ten rows, whereas an expectation disagreement and an above-tolerance deviation each left only the selected case unverified. A duplicate benchmark case or a stale report pin left zero verified rows because the report was rejected before case matching. Table [@tbl:report-faults] reports all six conditions, and [@fig:panel5] shows the contrast between local and report-wide faults.

| Constructed report condition | Verified fixture rows out of 10 | Unverified fixture rows |
|:--|--:|--:|
| Intact | 10 | 0 |
| One expectation disagrees across layers | 9 | 1 |
| One deviation exactly at tolerance | 10 | 0 |
| One deviation above tolerance | 9 | 1 |
| Duplicate benchmark case | 0 | 10 |
| Stale report pin | 0 | 10 |

: Constructed report conditions and verified fixture row counts. {#tbl:report-faults}

The cross-layer expectation disagreement and the above-tolerance deviation each left only the selected case unverified. The exact-boundary example passed all rows. With a duplicate benchmark case or a stale report pin, all ten structurally valid receipts became unverified because the report was rejected before case matching. The verified status in Table [@tbl:report-faults] describes a constructed report join, not benchmark independence in practice.

![Layer-level defects affect the selected case while duplicate identity and stale report pins invalidate the whole constructed report.](figures/panel-5.png){#fig:panel5 width=94% fig-alt="Verified fixture rows out of 10 by constructed report condition: Intact 10, Expectation drift 9, At tolerance 10, Above tolerance 9, Duplicate case 0, Stale report pin 0; deterministic constructed join under assumed pins."}

## Local and report-wide verification loss

The 160-run factorial audit separates a local defect from a global one. Across 160 audit runs, 10 were complete. In 110 incomplete runs the other nine rows remained verified, whereas in 40 runs none of those nine retained verification. The focal row was absent in 40 runs, invalid in 40, structurally valid but unverified in 70, and verified in 10. Receipt reserialisation retained the same parsed numbers but lost the matching byte digest. Only the stale report pin removed verification from the unaffected rows, matching the report-wide loss distinction in [@def:failure-scope]. The same pattern held for both control families.

The most informative negative result is the loss of information in the completion flag. It cannot distinguish a repair to one case from the need to recheck every case, as [@def:failure-scope] states: both a single failed local indicator and a failed report-wide switch return $C=0$. Reporting the eligibility of the shared report alongside each row separates these actions, even when the local file is also malformed. Repeated intact trials check for residual state after earlier perturbations; the registry order remains fixed and these repetitions contribute no additional independent observations of real defects. The mixed inventory shows the practical consequence of preserving an unverified state: four usable envelopes can move to numerical review while the owners of three malformed files and three missing files receive different follow-up actions.

## Age, byte identity and replay

Ten of the 24 age-by-clock-by-pin combinations verified every row, as summarised in [@fig:panel6]. Twelve digest-mismatch runs failed the shared report check, and both matching-pin runs at age $-1$ failed on the date. With a matching pin, the age-zero reports verified at both midnight and 23:59:59 UTC. The oldest replay, aged 365 days, verified all ten rows at both times. The counterfactual 30-day cap preserved six complete runs and withheld four that otherwise passed, all at ages 31 or 365 days.

::: {#ex:end-of-day-replay .example title="End-of-day replay"}
For the fixed audit day 2000-01-01, a report stamped at 23:59:59 UTC the same day passed even though the audit's clock time is unspecified. Moving that timestamp to midnight of 2000-01-02 and matching the new digest rejected the report. The accepting transition occurred at the day boundary in [@prop:receipt-replay].
:::

The per-trial UTC timestamps, report digests and reasons are recorded in `evidence/extension.json`. The result in [@ex:end-of-day-replay] follows from the calendar-day definition [@def:report-age] and the gate [@eq:receipt-temporal-gate]; the date boundary is therefore a property of the recorded day predicate, not an estimate of evidence freshness.

![Correctly pinned reports first pass on the audit day. With all other evidence held fixed, reports still pass at 365 days.](figures/panel-6.png){#fig:panel6 width=94% fig-alt="Verified fixture rows out of 10 by report age in UTC days: -1 d 0, 0 d 10, 1 d 10, 30 d 10, 31 d 10, 365 d 10. Matching pins verify all 10 rows from age 0 through 365 days at both 00:00:00 and 23:59:59 UTC, fail at age −1, mismatched pins verify 0 rows in all 12 runs, and a 30-day cap withholds ages 31 and 365 days."}

## Shared expectations under a changed pin

The baseline, producer-only change, coherent substitution with a new pin, the same substitution with the original pin, and the inconsistent-success arm yielded 10, 9, 10, 0 and 9 verified rows, respectively. The producer-only arm forwarded a failure already declared by the benchmark. In the fifth audit every layer claimed success, yet the hub accepted the report pin and rejected the inconsistent metric under its own evidence check; nine other rows still verified. The two coherent arms used byte-identical reports, so their different outcomes isolate the supplied pin. The baseline and re-pinned substitution have equal completion flags even though the metric differs by 0.25 nats. Both use fixture-derived values, and the independent and shared production processes in [@prop:receipt-independence] are the abstract cases distinguished in the Lean proof.

## Prospective paired replication

The prospective analysis reuses 512 fresh labels per study across twenty studies in ten domains. Each label defines a matched comparison under mechanism and stress conditions, while the diagnostic restoration changes one designated factor of the stress model back to its mechanism value and reuses the same label, giving the paired contrast in [@eq:pairedrestore]. The registered primary estimate is the study-specific stress mean paired gain with its paired standard error; no pooled effect is computed across domains because the units differ. Table [@tbl:stress-restoration] gives every study's stress gain, the change after restoring one factor and the number of ties. Values have domain-specific units and cannot be added across rows.

| Domain | Study | Stress (SE) | Change (SE) | Ties |
|:--|:--|--:|--:|--:|
| Bees | I | 0.02563 (0.00703) | 0.00708 (0.002885) | 419 |
| Bees | II | 0.4573 (0.01499) | 0.02953 (0.01182) | 10 |
| Replication design | I | 0 (0) | 0 (0) | 512 |
| Replication design | II | 0.4504 (0.02791) | −0.4717 (0.02776) | 268 |
| Proof repair | I | 0.3668 (0.01143) | −0.0668 (0.009519) | 22 |
| Proof repair | II | 0.163 (0.01075) | −0.01667 (0.009029) | 231 |
| Music | I | 0.7376 (0.02539) | 0.04909 (0.01107) | 0 |
| Music | II | 0.1003 (0.008685) | 0.09294 (0.007281) | 19 |
| Supply chains | I | 0 (0) | 0 (0) | 512 |
| Supply chains | II | 0 (0) | 0 (0) | 512 |
| Astronomy | I | 0 (0) | 0 (0) | 512 |
| Astronomy | II | 0.006412 (0.0009172) | 0.005858 (0.0008402) | 4 |
| Ants | I | 0.06072 (0.00752) | 0.009565 (0.00625) | 5 |
| Ants | II | 0.5837 (0.00095) | −0.2116 (0.0006262) | 0 |
| Causal discovery | I | −0.01758 (0.01691) | 0.1074 (0.02557) | 437 |
| Causal discovery | II | 0.2514 (0.00306) | −0.3015 (0.004412) | 0 |
| Transit | I | 4.336 (1.164) | 7.041 (2.04) | 493 |
| Transit | II | −1618 (225.1) | 140.9 (168.6) | 0 |
| Case law | I | 1.465 (0.1439) | 0.8965 (0.08403) | 245 |
| Case law | II | 0.1523 (0.06377) | −1.664 (0.0566) | 243 |

: Primary stress gain, single-factor restoration change and score ties for the twenty prospective studies. {#tbl:stress-restoration}

Among 20,480 primary pairs, 7,918 had equal scores. Of these, 2,340 had different recorded outputs. Across the 40 main settings, 6 yielded ties throughout, and restoring one factor reversed the sign of the estimated gain between the stress and restored settings in 4 studies. That reversal count is descriptive; it gives the same weight to a small uncertain crossing and a large change. Figure [@fig:ties] displays the tie and changed-output counts across phases, including the restored phase that is not part of the primary contrast.

![Score ties and changed recorded outputs across the twenty prospective studies and three phases. Each cell counts pairs out of 512 matched labels; changed ties count tied-score pairs whose full recorded outputs differed.](figures/ties.png){#fig:ties width=94% fig-alt="Two-block heatmap for 20 paired studies across mechanism, stress and restored phases, each cell out of 512 paired labels. The left block shows tied scores and the right block shows tied-score pairs whose complete recorded outputs differed. Across mechanism and stress, 7,918 of 20,480 primary pairs tied and 2,340 tied-score pairs changed outputs; 6 of 40 settings produced ties throughout and 4 of 40 reversed sign under restoration."}

Null and negative findings are part of the prospective record: six of the 40 main settings produced only ties, four stress settings had zero gain and zero recovery difference, and the four sign reversals include both large crossings and small shifts of an uncertain estimate. A null contrast does not establish model equivalence, and the paired standard error describes Monte Carlo variability over the fixed generator rather than uncertainty about field behaviour.

## Independent validation of recorded score ties

A separately implemented validation summary records the study identifiers and content digests of the underlying ledgers. Table [@tbl:validation-ties] reports score ties in its two mechanism and two stress settings for each domain. Each entry counts ties among 512 matched pairs; I and II denote distinct studies within the same domain. Comparing raw effect magnitudes between domains would mix incompatible units. In the scheduling example, the two arms agree across all 16,384 stress histories in `data/validation-design.json`; a numerical tie in one sample carries a weaker interpretation.

| Domain | I mechanism | I stress | II mechanism | II stress |
|:--|--:|--:|--:|--:|
| Bees | 438 | 420 | 4 | 22 |
| Replication design | 420 | 512 | 512 | 294 |
| Proof repair | 98 | 16 | 132 | 212 |
| Music | 0 | 0 | 14 | 13 |
| Supply chains | 0 | 512 | 0 | 512 |
| Astronomy | 323 | 512 | 0 | 2 |
| Ants | 5 | 8 | 0 | 0 |
| Causal discovery | 435 | 435 | 1 | 0 |
| Transit | 411 | 495 | 0 | 0 |
| Case law | 187 | 233 | 512 | 251 |

: Score ties in the independent validation record for the mechanism and stress settings, out of 512 matched pairs per entry. {#tbl:validation-ties}

## What the evidence supports—and what it does not

The evidence supports several bounded statements. Within the synthetic production-history model, the ancestry gate reduces held-out decisions relative to terminal pins by 0.13281 errors per audit, and the reduction is accompanied by a failure concentrated entirely in histories whose common source was concealed. The receipt experiments show that structural validity, report eligibility and external verification are distinct states that can be measured separately; that a report-wide defect propagates to every row while a case-local defect leaves the other nine verified; that calendar age is monotone under fixed bytes and pins; and that byte-identical reports can receive different verdicts when the supplied pin differs. The shared-expectation arms and the Lean statement in [@prop:receipt-independence] show that a passing completion flag alone is consistent with independent and shared production. In the prospective record, the evidence supports the reported per-study paired estimates, the tie counts and the descriptive reversals under the stated synthetic generators.

The evidence does not establish empirical failure rates, benchmark independence in practice, or real-world validity of any domain model. All receipt and report values are constructed fixtures; all worlds are synthetic; the audit's timestamps are producer claims unless a trusted timestamp were supplied; and the graph gate observes only the recorded graph, so no local digest authenticates an undeclared input. The 40 main settings and 180 exploratory cells are reported without multiplicity adjustment or significance screening, and the exploratory and validation analyses reuse public labels rather than adding independent draws. The formal statements in `formal/Domain.lean` and `formal/recovery-check` concern the specified finite laws and recorded scores; they do not establish implementation fidelity, parser correctness or field validity. The evidence therefore supports a separation of observation access, decision rules and scoring, together with the specific negative findings above, rather than a general claim that reproducible agreement certifies independence.
