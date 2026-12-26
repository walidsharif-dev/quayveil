# QUAYVEIL | Prior evidence and study rationale

Targeted review • 26 December 2026 • Perth, Australia

## The decision this study can inform

A yard operator already has a view around the corner through a fixed sensor. Does sending a learned representation to a service for encrypted scoring improve completed crossings enough to justify the delay? The first comparison is against a simple rule using the same sensor. A second, commercially important comparison is against running the identical predictor on site. The assumption that a supplier requires remote scoring remains unverified. Demand would need separate evidence.

Several parts of this proposal have strong precedents. Lyu, Wen and Wu (2021) examined delayed crossing warnings. Solnør, Petrovic and Fossen (2023) tested encrypted guidance on a vessel. Wang et al. (2026) studied private formation control with collision avoidance. Hasan and Vassilev (2026) compared encrypted and conventional perception fusion, and discussed the remaining question of how perception affects driving decisions. These precedents preclude a broad claim to have invented private robotic decision-making.

The narrower contribution to test is a **paired account of when the warning changes an action and whether that action changes a trip**. The test follows each encounter from a fixed observation through a deadline, a local braking decision and a crossing outcome. It compares conventional scores at their normal arrival times and at the exact times recorded for encrypted scores. No equivalent combination of these controls and this outcome was located in the targeted search. Establishing priority would require a more extensive review.

## Closest comparisons

| Study | Task and information boundary | What was timed | Action and outcome | Implication for QUAYVEIL |
|---|---|---|---|---|
| [Lyu, Wen and Wu (2021)](https://doi.org/10.3390/ijerph18041520) | Roadside infrastructure warns drivers about cross traffic. The experiment tests motion compensation without encrypted scoring. | Their simulator estimated a warning delay of about 0.2 s by comparing video frames. | Twenty drivers experienced three crossing scenarios. The authors compared effective warnings and collisions. | A simple geometric predictor is a substantive baseline. Driver response and this robot’s actuator lag differ. |
| [Narksri et al. (2021)](https://doi.org/10.3390/electronics10040411) | An onboard planner estimates whether hidden vehicles could see the approaching vehicle. | Closed-loop simulation updated vehicle motion every 0.1 s. The simulation step is distinct from network latency. | Sensor placement altered sight lines and deceleration at occluded intersections. | Hold the physical controller and view geometry fixed across arms. Report outcomes by layout. |
| [Lei et al. (2022)](https://doi.org/10.1007/978-3-031-19824-3_19) | SyncNet aligns asynchronous features exchanged by cooperating agents. The contribution addresses feature timing. | Experiments vary the age of collaborators’ information. | Delayed shared information can degrade detection relative to local perception. The evaluation concerns detection quality. | Keep an onboard-only arm. Check the action after a prediction, since an accurate prediction can expire. |
| [Solnør, Petrovic and Fossen (2023)](https://doi.org/10.1109/TVT.2023.3237892) | A remote service computes guidance from encrypted position and waypoints. The service knows segment bearings. | The study considers computational delay and includes field runs with a remote host connected over 4G. | A surface vessel followed paths between waypoints in field experiments. | A real deployment has already succeeded at a different control task. Its timing budget cannot be imported into a crossing. |
| [Takanashi et al. (2025)](https://doi.org/10.1109/TCST.2025.3577536) | The authors use encrypted signals and controller parameters for bilateral robotic manipulation. | Their [2023 manuscript](https://arxiv.org/abs/2302.13709), section V, compares control computation with the sampling period. | Physical arms demonstrated posture synchronisation and force feedback. | Computational feasibility depends on the task. Count all stages that occur before the cart acts. |
| [Hasan and Vassilev (2026)](https://arxiv.org/abs/2607.19146) | Sarus combines encrypted statistics from several detectors. A server aggregates ciphertext and a vendor recovers detections. | Section 5.2 separates building the payload, aggregation and reconstruction as spatial occupancy changes. | Coverage on KITTI is the main perception outcome. The paper leaves integration into closed-loop decisions for future study. | Direct precedent for encrypted perception and a plaintext comparison. QUAYVEIL scores one fixed sensor’s representation and studies subsequent braking. |
| [Wang et al. (2026)](https://doi.org/10.1016/j.automatica.2026.113081) | Homomorphic protocols let cooperating agents infer relative spatial relations while protecting initial states. | The publisher abstract describes theory and numerical experiments. It provides no comparable communication deadline. | A distributed formation controller addresses convergence and collision avoidance under speed limits. | The privacy boundary and control law differ. Claim only the measured advisory behaviour. |
| [Minear, Haggart and Khan (2026)](https://doi.org/10.1109/ICNC68183.2026.11417009) | A comparative simulation studies protection of cooperative perception messages on a cellular vehicle network. | The network model includes congestion and fragmentation of large messages. | Under those settings, large encrypted messages incurred severe delivery delays. The study evaluates message delivery. | A bytes-over-bandwidth calculation can miss fragment loss, retries and congestion. This is a material threat to favourable timing claims. |

## What could overturn a conclusion?

1. **A useful sensor can disguise a weak service.** If the learned local predictor and a roadside rule offer comparable outcomes, a gain over onboard sensing alone cannot justify the outside service. Compare estimated utility, implementation cost and the vendor constraint separately.
2. **A correct forecast may change nothing.** Track the fixed conflict label, the proposed warning, its acceptance, the actual braking response and the eventual trip separately. Count late positive warnings and needless stops. A collision-free trip can still fail the trip deadline.
3. **The clock can decide the result.** Replaying conventional scores at encrypted delivery times isolates the timing difference for this pair of systems, provided acceptance, validity and controller rules remain the same. Even when both warnings are accepted, different intervention times may change the trajectory. Do not count binary disagreements as the entire timing effect.
4. **Rare events make safety claims fragile.** A small or zero observed contact difference can coexist with a wide risk bound. Check the number of independently generated families supporting the bound. No human or physical equipment was exposed to this simulation, so no field reliability claim follows.
5. **Transport assumptions may dominate the conclusion.** A link that misses the deadline in a simple model deserves little confidence. A link that clears it still requires traces from a representative network. Avoid promising deployment latency from an in-process or interprocess run.

## Search record and scope

Public web searches, indexed manuscripts and publisher records were examined on 26 December 2026. The search began with four specified papers, followed citations and public code links, and added comparisons for roadside warning, encrypted vehicle guidance, message delivery and multi-agent control. The following queries identify the main search paths. The final two used full-text arXiv search.

- `"Sarus" "privacy-preserving" fusion homomorphic encryption Hasan Vassilev conference 2026 github`
- `"Cyber-Secure Teleoperation" four channel encrypted bilateral control DOI Takanashi time lag`
- `"Latency-Aware Collaborative Perception" DOI ECCV 2022 Springer`
- `"homomorphic encryption" "collision avoidance" vehicle autonomous encrypted collision risk assessment vehicles kinematic obstacle privacy robot real-time`
- `"homomorphic encryption" "intersection" collision warning CKKS ITS event urgency latency vehicle risk prediction`
- `infrastructure assisted collision avoidance delay V2X blind intersection braking vehicle detection warning reaction latency automated intersection robotic risk benchmark`
- `site:github.com homomorphic encrypted vehicle cooperative perception collision warning neural CKKS`
- `site:github.com latency aware cooperative perception detection delay sensor V2X Syncnet simulator`
- `'homomorphic encryption' vehicle crossing collision prediction CKKS braking latency`
- `encrypted robotic path collision warnings privacy-preserving cooperative perception vehicle delay obstacle inference prediction`

Studies were included if they directly informed at least one of the crossing decision, delay control, encrypted robotic action or limits of wireless delivery. Preference went to primary papers with experiments, publisher records and author-maintained repositories. Billing, general transport privacy surveys and papers limited to training data protection were set aside. Encrypted spacecraft manoeuvre optimisation appeared in the search but does not address ground crossing deadlines. The comparison is purposive. It does not exhaust non-English sources, subscription indexes, unpublished work or patents.

### Versions and public implementations

- **Sarus.** [NIST’s record](https://www.nist.gov/publications/sarus-privacy-preserving-multi-vendor-perception-fusion-homomorphic-encryption) identifies the 21 July 2026 arXiv work. The [CSRC catalogue](https://csrc.nist.gov/pubs/other/2026/07/21/sarus-privacy-preserving-multi-vendor-perception-f/final) lists it as “Other” and links the arXiv DOI. No separate peer-reviewed version was verified. The [public repository](https://github.com/mhasan08/sarus) describes paired conventional and CKKS fusion paths, a check for a public-only evaluator and the remaining visibility of timing and payload metadata.
- **SyncNet.** The [ECCV 2022 paper](https://www.ecva.net/papers/eccv_2022/papers_ECCV/papers/136920315.pdf) links to [MediaBrain-SJTU/SyncNet](https://github.com/MediaBrain-SJTU/SyncNet). Its instructions cover V2X-Sim 2.0 and separate baseline and latency-aware tests. The two public research repositories were reviewed as documentation snapshots only. No commit was incorporated or benchmark result reproduced from either project.
- **Encrypted teleoperation.** The [journal record](https://www.researchportal.office.uec.ac.jp/esploro/outputs/journalArticle/Cyber-Secure-Teleoperation-With-Encrypted-Four-Channel-Bilateral/991002583071707421) supersedes the original publication date for bibliographic purposes. The technical description here refers to the openly accessible 2023 manuscript.
- **Implementation.** The local package metadata identified [TenSEAL 0.3.16](https://pypi.org/project/tenseal/0.3.16/). For any future run consult the pinned environment as well as [Microsoft SEAL's security guidance](https://github.com/microsoft/SEAL/blob/main/SECURITY.md). Keep numerical decryption outputs with the trusted operator. Do not expose an arbitrary ciphertext-processing service. No claim of production assurance follows from a library round trip.
- **Method references.** Bai, Kolter and Koltun (2018, v2) describe temporal convolutional networks. Cheon et al. (2017) and Benaissa et al. (2021, v2) document approximate encrypted arithmetic and its tensor implementation. Hoeffding (1963) supplies a conservative bound for sums of independent bounded quantities. Independence must be justified at the layout level.

## References

Bai, S., Kolter, J.Z. and Koltun, V. (2018) ‘An empirical evaluation of generic convolutional and recurrent networks for sequence modeling’, *arXiv*, 1803.01271v2. [Preprint](https://arxiv.org/abs/1803.01271v2).

Benaissa, A., Retiat, B., Cebere, B. and Belfedhal, A.E. (2021) ‘TenSEAL: A library for encrypted tensor operations using homomorphic encryption’, *ICLR Workshop on Distributed and Private Machine Learning*. [Author manuscript](https://arxiv.org/abs/2104.03152v2).

Cheon, J.H., Kim, A., Kim, M. and Song, Y.S. (2017) ‘Homomorphic encryption for arithmetic of approximate numbers’, *Advances in Cryptology – ASIACRYPT 2017*, part I, pp. 409–437. [DOI](https://doi.org/10.1007/978-3-319-70694-8_15).

Hasan, M. and Vassilev, A. (2026) ‘Sarus: Privacy-preserving multi-vendor perception fusion via homomorphic encryption’, *arXiv*, 2607.19146. [Preprint DOI](https://doi.org/10.48550/arXiv.2607.19146).

Hoeffding, W. (1963) ‘Probability inequalities for sums of bounded random variables’, *Journal of the American Statistical Association*, 58(301), pp. 13–30. [DOI](https://doi.org/10.1080/01621459.1963.10500830).

Lei, Z., Ren, S., Hu, Y., Zhang, W. and Chen, S. (2022) ‘Latency-aware collaborative perception’, *Computer Vision – ECCV 2022*, part XXXII, pp. 316–332. [DOI](https://doi.org/10.1007/978-3-031-19824-3_19).

Lyu, N., Wen, J. and Wu, C. (2021) ‘Novel time-delay side-collision warning model at non-signalized intersections based on vehicle-to-infrastructure communication’, *International Journal of Environmental Research and Public Health*, 18(4), 1520. [DOI](https://doi.org/10.3390/ijerph18041520).

Minear, M., Haggart, M. and Khan, J.A. (2026) ‘Beyond computation: A fragmentation-aware performance analysis of cryptographic schemes for real-time C-V2X cooperative perception’, *International Conference on Computing, Networking and Communications*, pp. 196–201. [DOI](https://doi.org/10.1109/ICNC68183.2026.11417009).

Narksri, P., Takeuchi, E., Ninomiya, Y. and Takeda, K. (2021) ‘Deadlock-free planner for occluded intersections using estimated visibility of hidden vehicles’, *Electronics*, 10(4), 411. [DOI](https://doi.org/10.3390/electronics10040411).

Solnør, P., Petrovic, S. and Fossen, T.I. (2023) ‘Towards oblivious guidance systems for autonomous vehicles’, *IEEE Transactions on Vehicular Technology*, 72(6), pp. 7067–7081. [DOI](https://doi.org/10.1109/TVT.2023.3237892).

Takanashi, H., Kosugi, A., Teranishi, K., Mizuya, T., Abe, K. and Kogiso, K. (2025) ‘Cyber-secure teleoperation with encrypted four-channel bilateral control’, *IEEE Transactions on Control Systems Technology*, 33(6), pp. 2163–2177. [DOI](https://doi.org/10.1109/TCST.2025.3577536).

Wang, H., Liu, J., Ge, S.S. and Li, D. (2026) ‘Privacy-preserving formation control for multi-agent systems with collision avoidance’, *Automatica*, 190, 113081. [DOI](https://doi.org/10.1016/j.automatica.2026.113081).
