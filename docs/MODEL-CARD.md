# QV1 | Local conflict predictor

**Intended use** — Compare forecast quality and the timing of simulated braking advice. A positive prediction requests an earlier gentle stop. A separate controller still checks visible hazards. This research model has no authority over a real robot.

## What the model learns

The target is an overlap of nominal paths if the robot keeps its initial speed. It is fixed before the policy responds. A correct prediction may still arrive too late or lead to a trip that exceeds the crossing deadline.

The input is an 8 × 8 history ending at the trigger, with one reading every 150 ms. Training-set channel statistics standardise position, speed, track age, missingness and geometry. A 16-unit tanh projection feeds two causal residual blocks with lag sets {0, 1, 2} and {0, 2, 4}. The final feature vector therefore uses **the newest seven samples**, covering 0.90 s. The first row of the 1.05 s input does not directly enter the last activation. It can still influence a held observation or fitted scaling. A 16-to-1 affine layer gives a raw score. Validation-fitted logistic calibration converts it to a probability.

There are 1,729 neural parameters before calibration. The encrypted path evaluates only the final affine operation. The browser experiment runs the conventional model.

## Fitting and selection

- Fit 20 epochs of Adam on 5,040 training cases. Hold layout families apart. Test outcomes do not drive model selection.
- Calibrate on 1,024 validation cases. Seeds 17, 29 and 47 gave validation Brier scores of 0.10008, 0.09917 and 0.09957. Select seed 29. Shared validation for calibration and selection can favour optimistic validation results.
- Search 17 thresholds from 0.10 through 0.90 and 17 rule margins from 0 to 3.2 m. Minimise misses plus half the false positives. First minimum wins. Warn at probability ≥ 0.25. The selected rule margin is 0 m.
- A lower score has no advisory authority. No separate uncertainty model is fitted. Training and evaluation are entirely synthetic.

## Held-out forecasting

There were 706 nominal conflicts in 2,048 unseen-layout encounters. Metrics compare predictions before reply loss and expiry. AP is average precision. ECE uses ten equal-width probability bins. Smaller Brier and ECE are preferable. The deterministic rule produces no calibrated probabilities.

| Predictor | Brier | AP | ECE | Precision | Recall |
| --- | ---: | ---: | ---: | ---: | ---: |
| Temporal model | 0.0958 | 0.8854 | 0.0261 | 0.6885 | 0.9363 |
| Latest sample repeated, seed 29 | 0.1352 | 0.7386 | 0.0256 | 0.6620 | 0.8626 |
| Logistic regression, whole window | 0.1623 | 0.6124 | 0.0822 | 0.5885 | 0.8244 |
| Logistic regression, latest sample | 0.1784 | 0.5376 | 0.1482 | 0.6396 | 0.7918 |
| Velocity rule | — | — | — | 0.6733 | 0.8584 |

Source files are `artifacts/models.csv`, `model.json` and `summary.json`. The history ablation used one seed, while the full model used selection among three. The logistic baselines use their own fitted probabilities. These differences limit attribution to architecture alone.

## From prediction to operation

The local neural policy produced 1,717 clean finishes, the local rule 1,688 and encrypted scoring 1,634. The primary encrypted-minus-rule result was −2.64 percentage points with a paired 95% layout bootstrap interval of −4.39 to −0.93 points. This fails the practical benefit requirement. The conservative excess contact bound also leaves the risk criterion unresolved.

Consider on-site inference first when local licensing permits it. For a mandatory external service, assess actual link capacity, context setup, endpoint trust and repeatability before any next simulation. The demonstration supplies the weights and therefore cannot demonstrate that a vendor needs to withhold them. There is no evidence here of deployment cost savings or certified safety.

The simulator uses simple geometry, a single advisory, scripted behaviour classes and idealised estimates after visibility. Empty lanes have a sentinel. Acceleration histories can reveal the traffic generator's behaviour class. Generalisation to new traffic rules, sensor types and physical yards is unknown. The speed editor changes one input and neither remeasures encryption nor simulates a new closed-loop encounter.

## Weight distribution

CC BY 4.0 covers the QV1 model weights, feature scaling, calibration and settings distributed with this model. This licence applies to QV1 only. This record identifies the original model file by SHA-256.

`3ad75f63ee99d5ec6b18addd304e1099bc801bea163d30caa20fca2b4ac18edd`

Walid Sharif, QUAYVEIL QV1 (2026), https://orcid.org/0009-0008-0214-3095. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
