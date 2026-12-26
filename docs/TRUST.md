# QV1 | Scope of the encrypted computation

The experiment times two branches of one local benchmark. It assumes the evaluator follows the specified calculation. The following flow describes the E branch and the paired D control in the actual harness.

```mermaid
flowchart TD
  A["Operator sensor history"] --> B["Local encoder"]
  B --> C["E · Encrypt features"]
  B --> D["D · Readable features"]
  C --> W["Shared worker process"]
  D --> W
  W --> E["E · Encrypted score"]
  W --> F["D · Readable score"]
  E --> G["Operator decrypts"]
  G --> H["Local decision"]
  F --> H
  H --> I["Simulated controller"]
  J["Onboard observations"] --> I
```

**The worker sees the same synthetic embedding in plaintext through D.** D and E share a spawned interpreter and use the same synthetic examples in random order. The E operation is an actual encrypted dot product plus bias with no secret key at the worker. Process separation and arithmetic correctness can be checked. This paired harness cannot demonstrate confidentiality of the study examples from that worker. The conventional branch also makes a second timing measurement on an already active process.

| Party | Available information |
| --- | --- |
| Operator process | Synthetic histories, local encoder, scores, calibration, threshold, public material and fresh in-memory secret key |
| Worker | Fixed 16 weights and bias, public evaluation context, E ciphertexts, D plaintext embeddings and scores, operation order, timing and sizes |
| Simulation | Discrete warnings and reply clocks, full scripted paths for scoring and the controller's permitted observations |
| Archive reader | Synthetic cases, frozen model, conventional probabilities, warnings, timings and outcomes. No keys or raw decrypted E scores |

`quayveil/secure.py` creates a fresh TenSEAL context per run, exports public evaluation material without a secret key, spawns the worker and checks the process ID and key status. The test setup took approximately 3.98 s and serialised 34,070,520 bytes of public context. Both costs are excluded from per-encounter timing. The median E request plus reply used 569,691 bytes across all encounters. This excludes any transport framing.

Only a local process pipe carried messages. Queueing, propagation, loss and serial transfer were modelled. No external service or authenticated network was exercised. A separate service implementation would require its own authenticated channel, separated control environment, key handling, trust review and validation. No property of a dishonest evaluator, endpoint compromise, traffic analysis, model secrecy or physical safety is established. See the [TenSEAL project](https://github.com/OpenMined/TenSEAL) and [Microsoft SEAL security guidance](https://github.com/microsoft/SEAL/blob/main/SECURITY.md).

## Decision table

Apply the first matching condition. An independent local emergency response retains priority regardless of advice.

| Condition | Disposition | Result |
| --- | --- | --- |
| Advisory disabled | disabled | Onboard control |
| Lost exchange, invalid score or invalid age | missing | Onboard control |
| Reply age exceeds the last eligible tick, including a negative budget | expired | Onboard control |
| Valid timely negative or below threshold | low | Onboard control |
| Valid timely positive, including equality at the cut-off | accepted | Reserve the final gentle braking tick |

The helper can also classify an explicit low-confidence flag as uncertain. QV1 has no independently fitted confidence estimator. The measured path uses the probability threshold. Tick duration is 50 ms with 100 ms actuation lag. A negative budget has no feasible intervention. A late response does not imply a collision.

For paired binary interventions let X denote an E–F difference and Y an F–D difference. If neither occurs or both occur, E and D agree. Exactly one difference means E and D disagree. Thus the count of E–D differences equals count(X) + count(Y) − 2 count(X and Y). The observed counts were 0 + 83 − 0 = 83. F uses D's warning and E's delivery clock and loss. No threshold flips were observed. These counts check decisions. They do not bound numerical error.

## Additional functional isolation check

After the main run, isolated.py started a fresh process for an E-only test of the first 20 pilot records. No plaintext comparison vector was provided to this new worker. All 20 warnings matched conventional local results and satisfied the 0.001 logit tolerance. This is a separate correctness check and does not change any held-out measurement or the paired-worker limitation.
