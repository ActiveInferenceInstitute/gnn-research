# When does a parameter change alter the policy comparison?

The 20 exploratory analyses reuse 10,240 recorded public labels. There are 180 parameter cells and 92,160 paired evaluations. The repeated settings on a label are dependent. None adds a participant, field observation or independent draw.

Each study follows its own prespecified factor from stress to restoration. Integer settings visit each admissible count in that interval. Continuous settings include three equally spaced interior points. We selected one additional assumption for each study after seeing earlier results and repeated the sweep at that value. The added grids are exploratory. Scores, their units and the directions of improvement retain the original definitions.

## Results

Positive gain favors the proposal. The interaction is the restoration effect under the alternative assumption minus the restoration effect in the original context. The restoration effect compares endpoint gains for the same label. We compute each interaction on a label before averaging and divide its sample standard deviation by the square root of 512. Parentheses show this Monte Carlo standard error. These comparisons describe the chosen generators. There is no multiplicity adjustment or empirical calibration.

| Study | Factor | Second assumption | Interaction (SE) | Unit |
| --- | --- | --- | --- | --- |
| [01.primary](https://github.com/ActiveInferenceInstitute/gnn-domain-bees/tree/main/exploratory) | `hesitation` | `quorum_high` from 6 to 5 | -0.003418 (0.0026728) | fraction of swarms with timely quorum at superior site |
| [01.second](https://github.com/ActiveInferenceInstitute/gnn-domain-bees/tree/main/exploratory) | `sampling` | `retention` from 0.73 to 0.9 | 0 (0.0078773) | nectar units foregone per interval |
| [02.primary](https://github.com/ActiveInferenceInstitute/gnn-domain-replication-design/tree/main/exploratory) | `audit_delay` | `audit_price` from 0.07 to 0.0 | 0.0021094 (0.0070203) | net deployment utility per funding decision |
| [02.second](https://github.com/ActiveInferenceInstitute/gnn-domain-replication-design/tree/main/exploratory) | `publish_negative` | `policy_publish_negative` from 0.3 to 0.9 | 0.36387 (0.026153) | net deployment utility per multisite replication |
| [03.primary](https://github.com/ActiveInferenceInstitute/gnn-domain-proof-repair/tree/main/exploratory) | `budget` | `stale_rate` from 0.9 to 0.25 | 0.051953 (0.0084845) | net audited repair units per task |
| [03.second](https://github.com/ActiveInferenceInstitute/gnn-domain-proof-repair/tree/main/exploratory) | `omission_rate` | `edge_rate` from 0.62 to 0.95 | -0.043394 (0.0085796) | recheck charge plus invalidity penalty per proof |
| [04.primary](https://github.com/ActiveInferenceInstitute/gnn-domain-music/tree/main/exploratory) | `cue_loss` | `late_delay` from 7 to 2 | -0.048975 (0.011873) | milliseconds of next beat period error |
| [04.second](https://github.com/ActiveInferenceInstitute/gnn-domain-music/tree/main/exploratory) | `note_error` | `retention` from 0.76 to 0.93 | -0.05485 (0.0059153) | fraction of chord events assigned the wrong tonal center |
| [05.primary](https://github.com/ActiveInferenceInstitute/gnn-domain-supply-chains/tree/main/exploratory) | `lead` | `persistence` from 0.78 to 0.92 | 0.50391 (0.71229) | inventory and report cost per replenishment episode |
| [05.second](https://github.com/ActiveInferenceInstitute/gnn-domain-supply-chains/tree/main/exploratory) | `acceptance` | `capacity` from 7 to 8 | 0 (0) | lost-sales and waste cost per shop episode |
| [06.primary](https://github.com/ActiveInferenceInstitute/gnn-domain-astronomy/tree/main/exploratory) | `release_delay` | `capacity` from 2 to 1 | 0 (0) | classification, abstention and exposure loss per queue |
| [06.second](https://github.com/ActiveInferenceInstitute/gnn-domain-astronomy/tree/main/exploratory) | `faint_follow` | `rapid_efficiency` from 0.5 to 0.7 | -0.0036691 (0.00058523) | squared prevalence error per survey field |
| [07.primary](https://github.com/ActiveInferenceInstitute/gnn-domain-ants/tree/main/exploratory) | `sparse` | `removal` from 3 to 2 | 0.038686 (0.010148) | task ticks plus deployment cost per tick |
| [07.second](https://github.com/ActiveInferenceInstitute/gnn-domain-ants/tree/main/exploratory) | `retention` | `probe_noise` from 0.12 to 0.25 | 0.017972 (0.0018912) | resource units foregone per tick |
| [08.primary](https://github.com/ActiveInferenceInstitute/gnn-domain-causal-discovery/tree/main/exploratory) | `accuracy` | `model_compliance` from 0.62 to 0.22 | 0.0097656 (0.027989) | graph misclassification loss per campaign |
| [08.second](https://github.com/ActiveInferenceInstitute/gnn-domain-causal-discovery/tree/main/exploratory) | `outcome_confounding` | `first_stage` from 0.12 to 0.22 | 0.007996 (0.0038957) | squared effect error per sample |
| [09.primary](https://github.com/ActiveInferenceInstitute/gnn-domain-transit/tree/main/exploratory) | `successor_capacity` | `message_accuracy` from 0.85 to 0.55 | -5.127 (1.6782) | accrued passenger-seconds per interchange episode |
| [09.second](https://github.com/ActiveInferenceInstitute/gnn-domain-transit/tree/main/exploratory) | `demand` | `through` from 5 to 0 | -2133.8 (45.054) | platform and holding passenger-seconds per corridor |
| [10.primary](https://github.com/ActiveInferenceInstitute/gnn-domain-case-law/tree/main/exploratory) | `clue_accuracy` | `assumed_accuracy` from 0.82 to 0.64 | -0.27539 (0.055233) | net fictional citation credits per query |
| [10.second](https://github.com/ActiveInferenceInstitute/gnn-domain-case-law/tree/main/exploratory) | `lag` | `withheld_rate` from 0.35 to 0.0 | 0.26953 (0.030212) | retrieval error with invalid-authority penalty |

## Distinguishing mechanisms

- Earlier departures in the quorum study change 218 score pairs without changing a single policy record. The policies still encounter different physical occupancy at the deadline.
- Changing release time in transient follow-up changes 366 observations and 12 score pairs at capacity two. Neither policy gains an advantage. The full 16,384-path calculation agrees in every cell.
- At the shorter supplier lead time of three periods and persistence 0.92, the sampled mean is negative. Propagating the binary conditional state law gives positive expected savings. The difference matters when selecting an ordering rule.
- Lowering demand shifts the relative value of headway holding in opposite directions depending on the cost to through riders. Both profiles reuse the same segment travel times.

These mechanisms require different evidence. An altered generator can change observations, an observation can change an output, and an output can change the score. Equal shifts to both scores can leave the gain fixed. The code compares the complete policy output, which may include beliefs and clocks. The stronger interpretation of a changed physical action requires inspecting that study's operator.

## Reproduction

Place trusted domain checkouts beside this checkout. Run each study in its own isolated process with Python 3.14 or 3.15. No network or third-party package is needed. The public ledger, draw and protocol must match the historical SHA-256 commitments before the model executes.

```sh
python3.15 -I -B exploratory/test_sensitivity.py
for repo in ../gnn-domain-*; do
  for key in primary second; do
    python3.15 -I -B exploratory/sensitivity.py "$repo" "$key" --check "$repo/exploratory/$key.json" || exit 1
  done
done
```

Use `--smoke` without `--check` for the first four published labels and no finite-support calculations. Omit both flags to print the complete JSON to standard output. The executable never rewrites a prior result.

## Reading the machine evidence

Each study records its factor levels, contexts, policies and units. A cell contains the ordered row digest, gain with standard error, count of distinct policy records between arms and number of nonzero gains. Within-context contrasts compare to the first factor value. Between-context contrasts compare the alternative to the original at fixed factor value. Changed counts distinguish generated state, observation, either policy output, either score, paired gain and strict reversals. Exact equality uses canonical JSON for state, observations and outputs and numeric equality for scores. Tiny numerical changes count. A label keeps the initial pseudorandom stream fixed, although changes to control flow may consume it differently.

Four studies also expose bounded-law checks. The overlap audit sums utility over the weighted population. The ordering model propagates each binary report to terminal demand. The substitution model visits jointly reachable inventories. The transient scheduler sums over classes, weather and potential photometry. These checks concern the specified finite laws. A nonzero sample difference alone cannot establish an expected advantage.
