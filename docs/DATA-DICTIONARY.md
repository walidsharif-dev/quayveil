# QV1 data dictionary

**Observation unit** — One synthetic encounter at a single approach trigger. The same row contains six paired policies. The independent sampling unit for uncertainty is the layout family. No row represents a real operator, vehicle, incident or terminal.

| Split | Prefix | Families × encounters | Positive nominal conflicts | Purpose |
| --- | --- | ---: | ---: | --- |
| Training | R | 140 × 36 | 1,709 | Scaling and weight fitting |
| Validation | V | 32 × 32 | 342 | Calibration, seed, margin and cut-off selection |
| Pilot | P | 12 × 24 | 100 | Feasibility, endpoint and sample size |
| Test | T | 64 × 32 | 706 | Locked primary evaluation |
| Challenge | H | 12 × 24 | 92 | Separate exploratory exercise |

The generator in `quayveil/yard.py` supplies all splits. Only pilot, test and challenge have measured decision tables in `data/*.csv.gz`. The companion dataset exports observations and labels separately for every split. Key by `id`, never by row number across files. A family belongs to exactly one split. Traffic categories recur across splits.

## At the sensor trigger

The exported `tracks.csv.gz` has 69,504 rows, keyed by `id` and `offset_ms`. Order each group from −1,050 to 0 ms in 150 ms steps. All eight rows are available at the trigger. Input channels follow this exact order.

| Channel | Definition |
| --- | --- |
| y | Noisy truck centre position, metres along the crossing lane. Negative values approach from below. Empty lane uses −32 m |
| v_truck | Observed non-negative truck speed, m/s |
| age | Seconds since most recent observed sample |
| missing | 1 for held observation and 0 otherwise. Held values reuse the prior noisy reading |
| speed | Initial robot speed, m/s |
| d | Usable distance to the stop line, metres |
| sx, sy | Positive setbacks in metres. The obstructing region has x ≤ −sx and y ≤ −sy |

The companion `labels.csv.gz` has 8,688 unique IDs. It adds `layout`, `split` and `label`. The label is 1 when the truck centre occupies [−2.35, 2.35] m during the nominal crossing interval [(d+1.1)/speed, (d+5.3)/speed] seconds. This is a fixed reference-path overlap, distinct from simulated contact after a decision.

## Encounter records

The measured tables include identifiers, labels, geometry and simulator diagnostics. Use the observation channels above for prediction. Exclude traffic class, hidden state, future information, timings, advice and outcomes from model features.

| Columns | Meaning |
| --- | --- |
| id, layout, split | Unique encounter, cluster identifier, partition |
| sigma | Layout-specific noise scale, m. Velocity noise uses 1.5 times this numerical scale in m/s |
| traffic | empty, steady, near, stop_go, turn or accelerate. Turning is represented by staying outside the junction |
| y0, v0, wait | True starting centre position (m), speed (m/s), behaviour parameter (s). Hidden state. Empty y0 = −120 m |
| budget_ms, cutoff | Continuous ideal reply budget and final admissible 50 ms controller tick in ms. Cutoff −50 means no feasible tick |
| i, order, first | Zero-based within-split index, random measurement order and which remote condition ran first |
| feature_ms, C_prob | Measured encoding time and calibrated, conventional local neural probability |
| queue_ms, rtt_ms, loss | Modelled queue, round-trip propagation and shared exchange loss flag |
| label | Fixed nominal target defined above |

A is onboard only. B uses a roadside velocity rule. C runs the neural model locally. D evaluates the affine head in plaintext in a local worker. E scores an encrypted embedding. F applies D's warning at E's time and loss. Prefixes below stand for the corresponding arm letter.

| Suffix | Meaning |
| --- | --- |
| _warn, _valid | Positive warning before timing checks and finite score flag where applicable |
| _ms | Reply age in ms excluding tick alignment. Measured locally for B/C, combined with simulated transport for D/E/F. A uses 0 |
| _lost, _expired | Missing or invalid, and late among available replies. Expiry can affect a negative forecast |
| _schedule_ms | Additional wait until the next controller tick, 0 when exactly aligned |
| _accepted, _reason | Intervention flag and branch such as accepted, missing, expired, low or disabled |
| _finish, _visible | First clearance time in seconds and first line of sight in ms. Each uses −1 if absent by timeout |
| _hard, _contact | At least one hard braking tick with positive initial speed, and any swept rectangular overlap |
| _gap | Minimum sampled separation in m, set to zero for contact. Exclude empty lanes when interpreting distance |
| _success | Clears by 6.5 s without hard braking or contact. Timeout at 8 s is a failure |

The six outcome suffixes from finish through success also use prefixes `on` and `off`. They describe requesting advice at the last feasible tick versus leaving it disabled. A request cannot create a feasible stop when the budget is negative.

For D and E, `_request_B` and `_reply_B` are serialised bytes. Timing suffixes `_encrypt_ms`, `_serial_ms`, `_deserial_ms`, `_eval_ms`, `_decrypt_ms`, `_ipc_ms`, `_compute_ms` and `_decision_ms` record input preparation, combined serialisation, combined deserialisation, affine evaluation, output conversion, process exchange residual, total worker round trip and local finite/threshold checks. D uses conversion overhead only at the encryption and decryption stages. The total already includes the worker stages. To calculate reply age, add feature time, total round trip less IPC, decision time, queue, propagation and `_wire_ms`. The latter equals combined payload bytes × 8 / 50,000. Do not add stage times twice. The corresponding setup JSON separates one-time context and process costs.

## Derived files

- `artifacts/arms.csv` gives rates over all rows. count is clean finishes, finish is the fraction clearing by timeout, onTime ignores hard braking and contact, falseStop is the fraction accepting despite label 0, and latePositive counts expired positive warnings. Completion medians condition on finishing.
- `layouts.csv` reports layout-specific success differences and contact differences. without is the overall difference after excluding that layout. `contrasts.csv` uses proportions throughout. Multiply differences by 100 for percentage points.
- `models.csv` contains probability and classification metrics. `traffic.csv` shows scenario counts and rates. Its hard, contact and expired columns refer to E.
- `latency.csv` separates the first measured query from the 2,047 subsequent observations per arm. The summary uses all 2,048 encounters, including the first. Byte columns remain in bytes.
- `delay.csv` reports added delay and E minus B with paired layout intervals. Edited geometries use a conventional model forecast at recorded E timings. `yield.csv` recomputes the six success flags with alternate cross traffic and fixed decisions.
- `replays.json` stores five examples. Robot x is the front position in metres, truck y is its centre. Samples span 0–8 s at 50 ms spacing. `summary.json` stores primary, policy and disagreement results. `model.json` stores frozen parameters. `lock.json` records the private protocol lock.
