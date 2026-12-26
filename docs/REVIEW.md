# QUAYVEIL QV1 | Independent table check

**Conclusion.** The archived test rows reproduce the primary table. Under the specified simulated link, the encrypted service produced 54 fewer clean crossings than the local rule. The data do not establish a contact-risk advantage or support a field trial on their own.

A separate AI reviewer wrote the analysis from the protocol and row definitions, checked the timing convention against the measurement code and then compared the recalculation with the project summary. This is an internal arithmetic and consistency check on a clean copy. It does not replicate the simulator, training, encryption or network measurements, and it carries no external peer review.

## Recalculation

Python 3.12.16 and NumPy 2.3.5 ran the following command in isolation. The script imports no project modules. Supply the unchanged compressed file from the reference repository. The script checks its SHA-256 digest before reading it.

```sh
python -I independent_check.py /path/to/quayveil/data/test.csv.gz
```

The 2,048 scheduled IDs appear exactly once across 64 layout families with 32 encounters each. A clean crossing requires a positive completion time at or below 6.50 seconds, no simulated contact and no hard braking. Every stored success flag matched this reconstruction. Arrival components summed to the recorded times after removing local interprocess overhead and adding the modelled transfer, queue and propagation delays.

| Arm | Clean | Rate | Contacts | Hard braking | Accepted | Late positives |
|---|---:|---:|---:|---:|---:|---:|
| A · Onboard only | 1,171 | 57.18% | 90 | 860 | 0 | 0 |
| B · Local rule | 1,688 | 82.42% | 48 | 215 | 789 | 111 |
| C · Local neural model | 1,717 | 83.84% | 30 | 184 | 848 | 112 |
| D · Conventional service | 1,701 | 83.06% | 32 | 205 | 821 | 126 |
| E · Encrypted service | 1,634 | 79.79% | 39 | 277 | 738 | 209 |
| F · Conventional score at E timing | 1,634 | 79.79% | 39 | 277 | 738 | 209 |

**Primary contrast.** E alone succeeded on 85 encounters and B alone on 139. Both succeeded on 1,549 and both failed on 275. The equal-family E minus B estimate was **−2.64 percentage points**, with a paired percentile interval of **−4.39 to −0.93**. I resampled the 64 sorted family differences with replacement 20,000 times using NumPy seed 5107. E led in 17 families, trailed in 39 and tied in 8. Leaving one family out gave estimates from −2.93 to −2.33 points. The lower limit missed the +2-point superiority requirement.

**Risk gate.** The observed contact difference was −0.44 percentage points. The protocol’s one-sided Hoeffding upper bound was +30.16 points. Its conservative allowance alone is +30.60 points at 64 independent families. This design has little ability to establish the +1-point contact criterion near zero. Failing that criterion leaves contact risk unresolved.

## Strongest qualifications

- **Causation.** E and D produced the same 960 positive flags. E accepted 83 fewer warnings. Seventy-five success flags differed, with 71 successes only for D and four only for E. Matching D to E’s timing and loss removed all disagreements in acceptance and outcomes. This supports a timing explanation for the D versus E gap under the fixed braking policy. Comparing B and E also changes the predictor. The available data establish agreement at one threshold. They cannot establish equality of numerical scores.
- **Deadlines.** Of E’s 209 delivered but late positives, 81 had no feasible braking tick and 31 required a reply at time zero. Among trips allowing a strictly positive response time, E had 97 late positives and D had 14. Charging all 209 to encryption would misstate the finding. Another 13 positive replies were lost in each remote arm. All accepted warnings reserve the same latest gentle-braking tick for a given encounter, so earlier replies cannot improve that response once accepted.
- **Generalisability.** Cross traffic was already visible at the trigger in 172 encounters. Restricting the retrospective count to 1,482 cases with an initially occluded vehicle and a positive time budget gave E 1,209 clean crossings, B 1,246 and C 1,272. Changing the completion limit to 6, 7 or 8 seconds left E below B. However, E gained a net 22 successes over B for accelerating traffic and lost 51 for steady traffic. These exploratory counts warn against treating the pooled estimate as universal.
- **Implementation.** The experiment uses one local worker for conventional and encrypted jobs. It sees the conventional embedding in the matched comparison, even though it lacks the secret key for encrypted scoring. This design measures paired timings on synthetic inputs. It cannot demonstrate privacy of an entire deployed service. A real comparative deployment would require isolation between the arms. The temporal model receives eight frames, but only the most recent seven directly influence the final output through the convolution taps. The same broad traffic behaviours recur across the data partitions.
- **Evidence trail.** All 14 input digests and the held-out ID digest matched the supplied lock. The local lock records 00:46:41.208 on 26 December 2026 in Perth. The test start marker follows 1.809 seconds later. This order is consistent with the described protocol. Neither file provides independent proof of the timestamp, earlier access history or absence of unrecorded experiments.

The accompanying `independent_result.json` records unrounded figures, the input digest, exclusions used only for exploratory checks and the disagreement counts.
