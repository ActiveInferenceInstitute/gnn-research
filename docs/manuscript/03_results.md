# Results

## A hidden source survives a complete trace

In the development regime both terminal gates made 44 errors among 64 histories. The ancestry gate resolved all 44. In held-out evaluation the agreement, pin and ancestry gates made 90, 82 and 65 errors, respectively. The transition from pins to ancestry corrected 17 decisions, left 111 unchanged and worsened none. The mean paired difference was −0.13281 with standard error 0.03011 errors per audit.

All 65 remaining errors involved a concealed dependency. The graph test eliminated the declared defects in these worlds while its absolute error rose to 0.50781. The realized rate reflects the simulated prevalence of concealment and the gate's decision to trust a complete graph. The theoretical minimum in [@eq:collision] could be lower for a skeptical gate. Rejection of every case would discard the 28 eligible comparisons in the held-out set.

The wrong-answer endpoint tells a different story. Agreement on an incorrect target occurred in 11 held-out worlds. A copied correct answer can be useful for reproducing a computation while failing the independence criterion.

All ten intact receipts passed structural validation offline. The accepted set included the three information-value envelopes and all seven filter envelopes. No fixture advanced to externally verified. The mixed scenario distributed cases across three open states.

| Receipt status | Intact fixture set | Mixed fixture set | Trigger in mixed set |
|---|---:|---:|---|
| Absent | 0 | 3 | Input file omitted |
| Invalid | 0 | 3 | Malformed digest, duplicate key or stale schema |
| Unverified | 10 | 4 | Intact envelope with no eligible benchmark row |
| Externally verified | 0 | 0 | Fixture audit disallows promotion |
| Total assignments | 10 | 10 | Fixed domain registry |

All eleven targeted mutations produced invalid rows. The decoder rejected three malformed serializations. Four envelopes failed the schema, identity, stage or digest requirement. Four metric records failed on a boolean, numeric string, exponent that overflowed to infinity, or extra metric. Each mutation changed one input at a time in the same reference case. The three classes therefore measure distinct rejection surfaces without mixing failures from separate studies.

The file-location control accepted the regular receipt and the link whose destination was inside the receipt directory. It rejected the external link even though the destination contained identical bytes. Successful structural classification requires the same evidence directory boundary for all assignments. The fixture matrix and rejection states are stored in the reproducible JSON evidence.

| Constructed report condition | Verified fixture rows out of 10 | Unverified fixture rows |
|---|---:|---:|
| Intact | 10 | 0 |
| One expectation disagrees across layers | 9 | 1 |
| One deviation exactly at tolerance | 10 | 0 |
| One deviation above tolerance | 9 | 1 |
| Duplicate benchmark case | 0 | 10 |
| Stale report pin | 0 | 10 |

The cross-layer expectation disagreement and the above-tolerance deviation each left only the selected case unverified. The exact-boundary example passed all rows. With a duplicate benchmark case or a stale report pin, all ten structurally valid receipts became unverified because the report was rejected before case matching. The verified status in this table describes a constructed report join.

## Local and shared failures

Across 160 audit runs, 10 were complete. In 110 incomplete runs the other nine rows remained verified. In 40 runs none of those nine retained verification. The focal row was absent in 40 runs, invalid in 40, structurally valid but unverified in 70, and verified in 10. Receipt reserialization retained the same parsed numbers but lost the matching byte digest. Only the stale report pin removed verification from the unaffected rows. The same pattern held for both control families.

![Layer-level defects affect the selected case while duplicate identity and stale report pins invalidate the whole constructed report.](figures/panel-5.png){#fig:panel5 width=94% fig-alt="verified fixture rows. Intact 10, Expectation drift 9, At tolerance 10, Above tolerance 9, Duplicate case 0, Stale report pin 0."}

## Age and byte identity

Ten of the 24 combinations verified every row. Twelve digest-mismatch runs failed the shared report check, and both matching-pin runs at age $-1$ failed on the date. With a matching pin, the age-zero reports verified at both midnight and 23:59:59 UTC. The oldest replay, aged 365 days, verified all ten rows at both times. The counterfactual 30-day cap preserved six complete runs and withheld four that otherwise passed, all at ages 31 or 365 days.

::: {#ex:end-of-day-replay .example title="End-of-day replay"}
For the fixed audit day 2000-01-01, a report stamped at 23:59:59 UTC the same day passed even though the audit's clock time is unspecified. Moving that timestamp to midnight of 2000-01-02 and matching the new digest rejected the report. The accepting transition occurred at the day boundary in [@prop:receipt-replay].
:::

The per-trial UTC timestamps, report digests and reasons are recorded in the replay evidence (`evidence/extension.json`).

![Correctly pinned reports first pass on the audit day. With all other evidence held fixed, reports still pass at 365 days.](figures/panel-6.png){#fig:panel6 width=94% fig-alt="verified fixture rows. -1 d 0, 0 d 10, 1 d 10, 30 d 10, 31 d 10, 365 d 10."}

## Shared expectations under a changed pin

The baseline, producer-only change, coherent substitution with a new pin, and the same substitution with the original pin yielded 10, 9, 10 and 0 verified rows, respectively. The producer-only arm forwarded a failure already declared by the benchmark. In the fifth audit every layer claimed success. The hub accepted the report pin but rejected the inconsistent metric under its own evidence check. Nine other rows still verified. The two coherent arms used byte-identical reports, so their different outcomes isolate the supplied pin. The baseline and re-pinned substitution have equal completion flags even though the metric differs by 0.25 nats. Both use fixture-derived values. The independent and shared production processes in [@prop:receipt-independence] are the abstract cases distinguished in the proof.
