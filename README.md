# QUAYVEIL
### Can an encrypted warning arrive in time?

A cart approaches a junction hidden by containers. A fixed sensor observes a crossing vehicle. One timely warning can reserve a gentle stop. Can a remote service that scores encrypted features justify its delay?

**QV1 • 1.0.0 • 26 December 2026 • synthetic research only**

[Study overview](https://walidsharif.com/research/quayveil/) · [Paper and supplement on Zenodo](https://doi.org/10.5281/zenodo.25649096) · [Replay a crossing on Hugging Face](https://huggingface.co/spaces/walidsharif-dev/quayveil) · [Synthetic dataset on Kaggle](https://www.kaggle.com/datasets/walidsharifdev/quayveil-robot-crossings)

In 2,048 paired encounters the local rule completed **54 more clean crossings** than the encrypted service. A clean trip clears by 6.5 seconds without hard braking or footprint contact. The comparison uses every trip including timeouts. In the matched remote comparison both methods voted the same way in all encounters, but 83 positive replies lost their chance to intervene at the encrypted service’s delivery time.

| Policy | Clean / 2,048 | Rate | Contacts | Hard braking |
|---|---:|---:|---:|---:|
| A · Cart only | 1,171 | 57.18% | 90 | 860 |
| B · Roadside rule | 1,688 | 82.42% | 48 | 215 |
| C · Local temporal network | 1,717 | 83.84% | 30 | 184 |
| D · Conventional service | 1,701 | 83.06% | 32 | 205 |
| E · Encrypted service | 1,634 | 79.79% | 39 | 277 |
| F · Conventional score at E timing | 1,634 | 79.79% | 39 | 277 |

The primary E minus B contrast is **−2.64 percentage points**, paired layout bootstrap 95% interval **−4.39 to −0.93**. A conservative excess-contact upper bound of +30.16 points leaves the +1-point screen unresolved. The 64 synthetic layouts do not support a safety claim. The local neural result is exploratory. See the [protocol](docs/PROTOCOL.md), [review](docs/REVIEW.md) and [prior evidence](docs/PRIOR-ART.md).

![Differences by layout. The encrypted service trailed the local rule on 39 layouts, led on 17 and tied on eight.](artifacts/layout-effect.svg)

The protocol file retains its original heading to preserve the pre-test digest. The study used a local lock and had no public preregistration.

## Reproduce the evidence

Use Linux x86-64, Python 3.12 and a fresh environment. The commands below start at the repository root. The quick path includes genuine CKKS computation in a separate process, then regenerates the primary table from archived measurements.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python lock.py
python -m unittest discover -s tests -v
python -m quayveil.secure
python isolated.py
python -m quayveil.run one
python -m quayveil.analyse data/test.csv.gz rerun
python -I docs/independent_check.py data/test.csv.gz
python figures.py
```

The pilot fixture P000-11 checks a positive, timely warning and a one-millisecond-late refusal under the same state. Setup and computing times depend on your machine. The fixture expects a response within 600 ms including simulated transit. The recorded analysis always uses archived times. The separate fresh run below writes to a new path and never replaces the original observations.

```sh
python -m quayveil.run test 64 rerun/new-measurements
python -m quayveil.analyse rerun/new-measurements/test.csv.gz rerun/fresh-analysis
python replays.py
python explore.py
python figures.py
```

Use a different empty measurement directory for every fresh run. The start marker prevents accidental repeats. A new run generates new keys, loads and timings. Compare rates without requiring byte equality. The final three commands use the archived run. To recreate training, work on a disposable copy, run `python -m quayveil.train` and compare its model with the archived one. The [Kaggle dataset](https://www.kaggle.com/datasets/walidsharifdev/quayveil-robot-crossings) supplies the sensor tracks and labels for the training and evaluation splits. Floating point differences can change the model digest. Preserve the original lock.

## Inspect a disagreement

```python
import pandas as pd
m = pd.read_csv("data/test.csv.gz")
r = m.set_index("id").loc["T004-02"]
print(r[["cutoff", "D_ms", "E_ms", "E_warn", "C_success", "E_success"]])
```

T004-02 has a 150 ms cut-off. Its encrypted reply was positive and arrived at 177.6 ms in the simulated link. T000-16 shows the converse effect of an unnecessary stop. The five interactive traces are selected by the first eligible ID for each condition in replays.py. Never use those five selected cases to estimate frequency.

## Boundaries

A trained causal encoder runs locally. CKKS protects 16 features for the last affine operation only. The cryptographic operations ran on one CPU host with a public-only worker. The paired conventional arm also gives that worker corresponding plaintext in this synthetic benchmark. This experiment measures utility, with no end-to-end confidentiality assurance. The 50 Mbit/s link, propagation, queue and loss are simulated. No live network or robot was used.

Read the [trust model](docs/TRUST.md), [model card](docs/MODEL-CARD.md), [data dictionary](docs/DATA-DICTIONARY.md), [environment](docs/ENVIRONMENT.md) and [rights inventory](docs/RIGHTS.md). No field or safety validation was performed. This package is independent of the author's other research software. AI assistance was used for development, experiments, writing and internal checking. External peer review has not taken place.

## Contents

- `quayveil/` contains the simulator, training, separate evaluator, policy timing and primary analysis.
- `data/` contains all pilot, test and challenge outcomes, the setup measurements and start markers. Each input record is regenerated from the fixed stream identifiers.
- `artifacts/` contains the pre-test lock, neural model, results, sensitivity tables, figures and five replay records.
- `docs/` provides the evidence review, protocol, references, implementation notes and independent arithmetic check.

Report a discrepancy with the version, scenario ID, environment and minimal reproduction steps. Exclude data from any real deployment. Keep proposed protocol amendments distinct from QV1.

## QV1 rights and authorship

MIT covers the original QV1 code and notebook source. CC BY 4.0 covers the original paper, figures, synthetic data, results tables and the QV1 model, including scaling and calibration. Third-party components retain their own terms.

Walid Sharif proposed combining robotics and deep learning with encrypted computation. He directed the project and was its sole human contributor. He developed the six interpretations with AI assistance. OpenAI ChatGPT and Codex developed the experimental design, wrote and ran the simulation and model-training code, analysed the results, produced the figures and interfaces, and drafted and revised the manuscript. AI also helped formulate the interpretations. A separate AI reviewer recalculated the main table from archived observations. This was an internal check. No external peer review has taken place.

## Citation

Walid Sharif (2026). [How encrypted inference and communication delay affect braking decisions at blind crossings in a simulated container terminal](https://doi.org/10.5281/zenodo.25649096). Working paper, Revision 2. Zenodo. DOI [**10.5281/zenodo.25649096**](https://doi.org/10.5281/zenodo.25649096). [ORCID 0009-0008-0214-3095](https://orcid.org/0009-0008-0214-3095).

The DOI identifies the working paper and its supplement. When reproducing the benchmark, also cite this repository, software version 1.0.0 and the specific commit used. See [CITATION.cff](CITATION.cff).
