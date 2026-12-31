# 7G Multi-Medium Backhaul and Self-Scaling CDN Simulator

This project explores how a mobile user's application session could remain continuous while packets travel over a changing mixture of microwave, HF, satellite, mobile, Wi-Fi, and drone-relay links. It combines variable-MTU packetization and reassembly with adaptive transport selection and demand-driven edge-cache placement.

The CDN direction is inspired by Milan Nikolic's University of Bern master's thesis, [*Gezora: A Self-Scalable Content Distribution Network* (2010)](Ni10.pdf). The repository includes the thesis PDF for reference. This simulator is an independent educational implementation, not a reproduction of the thesis or an operational 7G network.

## Publications

The research material is split into **four focused papers** rather than one
combined document, so each can be reviewed on its own terms:

- **Paper A — [`Markdown`](docs/paper-layering-testbed.md) · [`PDF`](docs/paper-layering-testbed.pdf)**:
  *When Do Protocol Layers Commute? A Pre-Registered, Cross-Fidelity Study of
  Encapsulation Ordering.* Four frozen rounds
  (P1–P17) at three fidelities: six of seven initial predictions confirmed, five
  real-stack predictions confirmed, 17 of 18 in the failure-prone round
  (Brier 0.083), and six of six in the replay-window follow-up (Brier 0.054) —
  34 of 36 scored predictions, with both refutations explained. A post-hoc
  native Linux 6.8.0-155-generic replication leaves all verdicts unchanged and
  meets the frozen two-kernel clause for the tested veth/nftables stacks.
- **Paper B — [`Markdown`](docs/paper-bio-control-limits.md) · [`PDF`](docs/paper-bio-control-limits.pdf)**:
  *Why Fair-Queueing Beats the Fick Principle.* The negative result on
  bio-inspired control, written as a self-contained methods-and-results paper: the
  five controllers and their parameters, the frozen expectations, the energy model,
  the break-even thresholds, and the detector campaign. A post-hoc equivalence
  audit bounds the nulls (OEF–static −1.83 pp, 95 % CI −7.68 to +4.02 pp; TOST
  at ±2 pp fails), and an instrumented replay traces the 48.2 % combined-arm
  collapse to 175 false pre-attack edits rather than a mysterious interaction.

### Paper figures

Paper A carries seven figures and Paper B carries seven, all generated from the
committed CSVs by [`tools/generate_paper_figures.py`](tools/generate_paper_figures.py).
Every plotted value is asserted against the claim the text makes about it before the
figure is drawn, and the full list of plotted numbers with their source files is in
[`figures/figure-data-manifest.md`](figures/figure-data-manifest.md).

| Paper A | Paper B |
|---|---|
| [Fig. 1 — layer orderings](figures/paperA_fig1_stack_comparison.pdf) | [Fig. 1 — goodput over time](figures/paperB_fig1_goodput_timeseries.pdf) |
| [Fig. 2 — wire bytes per ordering](figures/paperA_fig2_wire_bytes.pdf) | [Fig. 2 — peak burst speed](figures/paperB_fig2_peak_burst.pdf) |
| [Fig. 3 — verdict heatmap](figures/paperA_fig3_verdict_heatmap.pdf) | [Fig. 3 — compiler break-even](figures/paperB_fig3_breakeven.pdf) |
| [Fig. 4 — integrity scope vs NAT](figures/paperA_fig4_integrity_scope.pdf) | [Fig. 4 — energy audit](figures/paperB_fig6_energy_audit.pdf) |
| [Fig. 5 — quantised sizing (P9, P10)](figures/paperA_fig5_quantised_sizing.pdf) | [Fig. 5 — discrete packet bound](figures/paperB_fig5_discrete_boundary.pdf) |
| [Fig. 6 — decapsulation and middlebox state (P13, P14)](figures/paperA_fig6_decapsulation.pdf) | [Fig. 6 — detector trade-off](figures/paperB_fig7_detector_tradeoff.pdf) |
| [Fig. 7 — replay window (P16, P17)](figures/paperA_fig7_replay_window.pdf) | [Fig. 7 — results overview](figures/paperB_fig8_results_overview.pdf) |

```powershell
py tools\extract_arm_timeseries.py            # verify + write the per-tick goodput trace
py tools\generate_paper_figures.py --output-dir figures
```

`tools/extract_arm_timeseries.py` exists because the committed CSVs contain no
per-arm time series: the controller-campaign runner computes one in memory for a PNG
and discards it. The extractor re-runs the frozen harness on the committed seed set
and refuses to write the trace unless all 150 recomputed aggregate rows reproduce
`results/m4/final_benchmark_raw.csv`; the record is
[`results/m4/timeseries_reproduction.md`](results/m4/timeseries_reproduction.md).
The simulated program-chair review that drove the first revision, and the fixes it
produced, is [`docs/m15-self-review.md`](docs/m15-self-review.md); the
external-referee report on both papers, with the disposition of every point, is
[`docs/peer-review-papers-a-b.md`](docs/peer-review-papers-a-b.md).

<!-- Paper C links back to this README from its Reproducibility section
     (docs/paper-crmr.tex, footnote to ../README.md). -->
- **Paper C — [`LaTeX`](docs/paper-crmr.tex) · [`PDF`](docs/paper-crmr.pdf)**:
  *Complex-Rotation Manifold Routing: Continuous Phase Control for DDoS
  Isolation in Name-Based Networks.* Continuous rotation of the DDMR metric over
  30 paired seeds: 84 % lower peak reconfiguration (1.00 to 0.157) at a 2.4-point
  sustained CDR gap, zero-dimensional H₀ isolation rather than H₁ holes, and
  the burst-duration boundary that separates sustained attacks from flapping.
  The post-hoc audit defines the 84 % as a routed-share target change (not a FIB
  write count), finds realized flow-migration peaks of 0.188/0.193, and shows
  that non-manifold linear-ramp and scalar-EMA controls attain 98.95/96.55 %
  and 98.53/94.66 % CDR against CRMR's 97.24/86.79 % (sustained/flapping) with
  lower p95 and about 40–69× less modeled control CPU. Recomputing the manifold
  every tick recovers 9.29 flapping CDR points, while dense H0 scales with
  exponent 2.11 and takes 636 ms at 5,000 flows.
- **Paper D — [`Markdown`](docs/paper-common-mode.md) · [`PDF`](docs/paper-common-mode.pdf) · [`short position`](docs/paper-common-mode-short.md) · [`short PDF`](docs/paper-common-mode-short.pdf)**:
  *Stochastic Modeling of Common-Mode Failures in Multi-Tenant Cloud
  Architectures: A Monte-Carlo Break-Even Analysis Anchored in 15 Public
  Postmortems.* Nine architectures over ten incident classes, 2,000
  paired replications per cell (180,000 arm-runs) and 500 thirty-day campaigns,
  with the stochastic model, thresholds and decision rule frozen before the engine
  existed. Tenant isolation contains a tenant gateway fault (99.20 %) but not a
  shared identity or AI failure; SRLG-disjoint multipath survives a conduit
  failure that a three-path shared-conduit set does not; a one-way boundary with a
  tested fallback holds 90 % under an AI failure; the isolation-multipath
  interaction is +41.51 points; and a global cooperative controller is itself a
  common-mode carrier. Over 30 days the shared control plane accounts for 61–98 %
  of dependency-driven unavailability for the arms that require it. The
  comparison is simulated, not a production measurement; a break-even analysis and
  a Sobol decomposition report how far each conclusion is from its stipulated
  operating point, and the paper says explicitly that these are model checks, not
  empirical support.

### Paper status at 0.3.0 review draft

| Paper | Status | Evidence type |
|---|---|---|
| A | ready for external review at the release commit; not submitted | three-fidelity Linux tests, 34/36 scored predictions (P1–P17), Brier 0.0833 (round 2) and 0.0542 (round 3) |
| B | scoped model-check / negative result; not submitted | flow-level simulation |
| C | scoped model study; not submitted | flow-level simulation with a real persistent-homology library |
| D | model-check study with break-even analysis; empirical anchor is the postmortem study (frame and two blind LLM coding passes done, no author C1/C3, no verdicts); not submitted | stipulated flow-level simulation |

No paper has been peer reviewed. The native-kernel replication is recorded in
[`results/native-6.8.0-155-generic/README.md`](results/native-6.8.0-155-generic/README.md);
its status and scope are stated in that addendum. The
postmortem study has a frozen frame and two blind LLM coding passes but no author
C1 and no C3, so it carries no verdict; see
[`docs/TASKS-STATUS.md`](docs/TASKS-STATUS.md) and the release audit.

**Review package:** [`review request`](docs/review-request-paperA.md) ·
[`release notes`](docs/RELEASE-NOTES-0.2.0.md) ·
[`release audit`](docs/RELEASE-AUDIT.md) ·
[`venue checklist`](docs/venue-checklist.md) ·
[`Zenodo metadata`](.zenodo.json).

The PDFs are generated from the sources: A, B, D and the short D position paper
from their Markdown with pandoc + XeLaTeX, and C from its LaTeX source with
pdfLaTeX.

Papers A and B are rebuilt from the repository root with:

```powershell
pandoc --from=markdown+tex_math_single_backslash-implicit_figures --standalone --table-of-contents --toc-depth=3 --shift-heading-level-by=-1 --metadata lang=en-US --variable documentclass=article --variable fontsize=11pt --variable geometry:margin=1in --variable linestretch=1.15 --variable colorlinks=true --variable linkcolor=blue --variable urlcolor=blue --include-in-header=docs\7g-backhaul-author.tex --output docs\paper-layering-testbed.tex docs\paper-layering-testbed.md
cd docs
xelatex --enable-installer --interaction=nonstopmode --halt-on-error paper-layering-testbed.tex
xelatex --enable-installer --interaction=nonstopmode --halt-on-error paper-layering-testbed.tex
```

and the same three commands with `paper-bio-control-limits` in place of
`paper-layering-testbed`. The `-implicit_figures` extension is deliberate: the
figures are placed inline so that the bold `**Figure N.**` caption paragraph in
the Markdown is the only caption, rather than a generated float caption followed by
the real one. The `.tex`, `.aux`, `.log` and `.toc` byproducts are not committed.


The long-horizon vision remains in
[`docs/7g-backhaul-vision-paper.md`](docs/7g-backhaul-vision-paper.md).

## What is modeled

- **Stable application session:** one session ID and byte stream are preserved as fragments use different links.
- **Mixed transport:** fragments can be striped across Microwave, HF, Satellite, Mobile, Wi-Fi, and drone-relay links without treating the change of medium as a new application session.
- **Variable MTU:** each link advertises a current MTU and encapsulation overhead; fragments are sized to fit, and the receiver reassembles by byte offset, even when fragments arrive out of order.
- **Radio handover and IP mobility models:** signal hysteresis/time-to-trigger controls make-before-break cell changes while a simulated IP anchor preserves the session address.
- **Carrier bonding and congestion control:** fragments are scheduled over available media; per-link AIMD pacing reacts to delivery feedback.
- **Authenticated sessions:** optional expiring HMAC-signed credentials can gate transport sessions.
- **Adaptive transport:** an online reward learner explores MTU sizes per link; a failed fragment is retried using another medium.
- **Q-learning routing:** a tabular agent adjusts routing weights from outcomes while masking unavailable media.
- **Self-scaling CDN:** regional request demand and content popularity drive cache placement, warming, and eviction.
- **Acceleration-aware scaling:** the request-rate predictor uses velocity and acceleration to forecast demand and can provision a regional cache before the raw request-count threshold is reached.
- **Kubernetes-inspired edge scaling:** a forecast-aware model computes bounded cache-pod replica targets and reports when modeled demand exceeds configured cluster capacity.
- **Multicloud AI placement:** an explainable scheduler ranks configured AI datacenters by latency, egress estimate, accelerator load/capacity, availability, and optional latency SLO.
- **Active-active peer mesh:** traffic is proportionally distributed over multiple available paths using capacity, cost, congestion forecasts, and congestion velocity/acceleration.
- **Cache defenses:** trusted content manifests reject digest mismatches; an NPU-inspired anomaly score blocks low-reuse, high-novelty cache admissions.
- **Quantum-assisted resources:** a separate qubit-frame/key-buffer abstraction can supply modeled key material without treating quantum links as byte-carrying media.
- **Cooperative multibackhaul policy:** coordinates classical mesh routing, per-route payload MTU, demand-driven cache placement, and optional quantum-resource reservations.
- **Real local packet demo:** an opt-in UDP loopback command sends and verifies actual socket datagrams; it is separate from the network-medium simulation.
- **Optional ONNX inference:** a caller-supplied model can run through an explicitly selected ONNX Runtime execution provider; inference fails if profiling detects CPU or other-provider fallback.
- **Telemetry and crisis simulation:** environment load, pressure, losses, storms, and solar flares are surfaced in the simulation dashboard.

## Important limitation

“No handover or break” is the goal at the application-session abstraction, not a guarantee of zero packet delay or loss in real mobile networks. Radio handover, carrier bonding, IP mobility, congestion control, and authentication are represented by protocol-inspired simulator models; they do not interoperate with live radio/carrier infrastructure or provide production-grade security. The quantum link is only a simulated key-resource abstraction: it does not carry classical bytes or implement QKD. The Q-learning implementation is a real tabular RL algorithm in this toy environment, not deployment-grade RL. Practical seamlessness requires standards-based integrations, compatible endpoints, and field testing.

## Scientific status

This repository is an early-stage, single-author research prototype for
hypothesis generation. It is not a peer-reviewed contribution and not evidence
that the proposed architecture outperforms deployed 6G systems. “7G” is a
project codename, not a standardized generation, and the work does **not**
cover the directions that dominate post-6G research (THz communication,
light-wave backhaul, AI-native air interface, integrated sensing). That
divergence, item by item, is documented in
[docs/positioning-7g.md](docs/positioning-7g.md).

### External cross-validation (first results)

The transport model has now been compared, seed by seed, with an independent
packet-level implementation in **ns-3.49** for a two-path handover scenario.
The full method, configuration and reproduction commands are in
[docs/external-validation.md](docs/external-validation.md).

| Scenario | Metric | ns-3.49 | model v0.1 (queue-free) | model v0.2 (FIFO, shipped) |
| --- | --- | --- | --- | --- |
| Nominal dual-path | delivery / p95 delay | 99.862 % / 26.230 ms | 99.850 % / 26.228 ms | 99.850 % / 26.228 ms |
| Handover + overload | delivery / p95 delay | 93.231 % / 150.150 ms | 99.756 % / 26.228 ms | 93.221 % / 147.496 ms |

The queue-free abstraction was accurate while links were lightly loaded and
badly wrong when a handover pushed 12 Mbit/s onto an 8 Mbit/s path: it
over-reported delivery by 6.5 percentage points and under-reported p95 delay by
a factor of 5.7. The corrected model — a bounded FIFO drop-tail queue per link,
now in [simulation/link_queue.py](simulation/link_queue.py) — reproduces the
reference to within 0.01 points of delivery and 1.8 % of p95 delay.

What remains unvalidated is stated plainly in the same document: wireless
media have no PHY/MAC/fading model, the transport is a UDP constant-bit-rate
stream rather than TCP/MPTCP, and the CDN, cloud, multicloud, quantum and
routing-agent modules have no external counterpart at all. The Python/SimPy
benchmarks still use stipulated link, traffic, queue and failure models and
have not been calibrated against operational traces. The deterministic policy
benchmarks use finite-difference velocity and acceleration extrapolation; a
separate ONNX MLP is trained on synthetic telemetry and is not the predictor
used for the paired cooperative benchmark.

### Policy comparison after correcting the benchmark design

The earlier vision benchmark shared one allocation function across reactive and
predictive policies and gave the "proposed" arm different cache gains, so its
goodput differences could not be attributed to prediction. The corrected
benchmark ([tools/benchmark_fair.py](tools/benchmark_fair.py)) gives every arm
its own allocator instance, holds cache gains constant inside each comparison,
and ablates pressure prediction and cache prediction separately over 30 paired
seeds per scenario.

The result is negative for the core predictive mechanism: pressure forecasting
slightly **reduces** delivered goodput in all four scenarios (−1.31 Mbit/s in
the urban flash crowd, −0.11, −0.06 and −0.004 Mbit/s elsewhere; 95 % intervals
exclude zero), while predictive cache scaling accounts for the small gains and
cost reductions. The repository therefore does not claim a predictive-scheduling
advantage; the earlier claim is retracted in the paper.

The separate cooperative path/cloud benchmark tests deterministic activation,
pre-warming and selective-duplication policies; it does not implement trained
distributed AI or live Kubernetes/multicloud control.

### Coupled congestion control: Reno, LIA and OLIA

The simulator now includes a window-level coupled congestion-control model
(`simulation/congestion.py`): uncoupled Reno, plus LIA (RFC 6356) and OLIA (the
published Khalili et al. rule). It is not a TCP implementation — no ACK packets,
slow start, retransmission or MPTCP schedulers — so the comparison is
model-level:

```powershell
py tools\benchmark_congestion_control.py --output-dir figures
```

On a two-path flow (20 Mbit/s / 5 ms and 8 Mbit/s / 25 ms, 8 paired seeds),
Reno and LIA both saturate both paths and are indistinguishable in total
goodput (LIA − Reno = −0.0008 Mbit/s, 95 % CI [−0.0013, −0.0003]); OLIA reaches
1.345 Mbit/s (4.8 % of capacity) less than LIA, because the long-RTT path
remains the "max window" path so its coupling term is zero and drop-tail
halving keeps it below the bandwidth-delay product. The paper reports this as a
model-level, testable finding; it is not MPTCP conformance evidence.

## Role-fluid multipath paradigm (current direction)

The repository's original framing — predictive scheduling and forecast-assisted
cache warming — measured a *consequence* of the underlying idea rather than the
idea itself. The paradigm now implemented is different: **a node has no fixed
role**. At any moment it may be a router, a server/cache, or a load balancer,
and the role is a control variable chosen continuously. Because a path
terminates at a node that may become a server, path selection and role selection
are one optimisation — something MPTCP cannot express, because its endpoints
are fixed by the connection.

The multipath protocol that carries this is governed by two rules, each with a
physical analogue:

- **gradient flow** (water overflowing a river): flow splits over candidate
  paths in proportion to a potential gradient and spills onto alternatives when
  a path is full — a local rule with memory, no forecast;
- **boundary coefficients** (seismic waves crossing the crust): at each medium
  boundary the transmitted fraction is bounded by the MTU ratio and the
  reflected part is requeued, making heterogeneous fragmentation a first-class
  term in the potential.

The model and its first results are in
[docs/role-fluid-paradigm.md](docs/role-fluid-paradigm.md); run it with:

```powershell
py tools\benchmark_role_fluid.py --output-dir figures --replicates 6 --seed 2026
```

The first results are reported as a **negative result for the naive
controller**: on a six-node heterogeneous topology the local rule delivers less
and costs more than a sensible static role design (flash crowd: 95.90 % vs
99.65 % delivery, $15.44 vs $12.48), because it keeps switching while the static
design pre-warms two edge caches. A centralised controller with the true
objective is much cheaper ($8.90) and delivers 99.34 % in that scenario, but in
the steady and outage scenarios it delivers less than the static design
(99.38 %/99.41 % vs 99.85 %) because it is myopic and will not invest in a cache
it cannot foresee using.

Serving is now a finite resource rather than a free local termination: each
node has a 0.10–0.35 GB cache against a 0.5 GB working set, a hit ratio that
warms over 8 s and caps what serving can deliver (3.9–20.1 % mean hit across arms), and a
cached copy at a core node still traverses the downstream path. What the
experiment establishes is conditional: damping is mandatory (undamped share
oscillation 0.29–0.46 falls to 0.022–0.034 at λ = 0.5), a role **dwell timer**
is required because a one-tick signal cannot evaluate a role with a warm-up
cost, and churn trades against delivery (15.8 switches / 95.20 % / $15.83 at zero
hysteresis, 6.8 switches / 97.90 % / $13.20 at 0.02 $, 1.0 switch / 91.66 % /
$10.18 at 0.05 $). The earlier claim that instability peaks at *moderate* path
heterogeneity was an artifact of the cache-free model and is withdrawn. The
paradigm is therefore not demonstrated — the conditions it needs are identified.

### Protocol specification and ns-3 cross-validation

The paradigm's protocol now exists and has been cross-checked externally.
[`docs/rfmp-protocol.md`](docs/rfmp-protocol.md) specifies **RFMP v0.1**: data
and ACK formats, the sender's weighted scheduling and path state, the receiver's
reordering buffer with deadline, the ACK clock, the failure detector, the
role-transition procedure and the MTU boundary rule.
[`simulation/rfmp.py`](simulation/rfmp.py) and
[`validation/ns3/rfmp-role-transition.cc`](validation/ns3/rfmp-role-transition.cc)
implement that specification independently, and
[`docs/rfmp-validation.md`](docs/rfmp-validation.md) reports the paired
comparison on scenario RT1 (scripted `forward` → `serve` → `forward` epochs with
a 100 ms overlap at each boundary).

All five acceptance criteria fixed before the run pass, with the largest
residual at 1.6 µs:

| Metric | ns-3.49 | Python | Δ |
| --- | ---: | ---: | ---: |
| In-order delivery (%) | 100.0000 | 100.0000 | 0.0000 |
| Duplicate rate (%) | 0.9901 | 0.9901 | 0.0000 |
| Transition gap at 6 s / 12 s (ms) | 0.79 / 0.88 | 0.79 / 0.88 | ≤ 0.0003 |
| p95 reorder stall (ms) | 16.3128 | 16.3122 | +0.0006 |
| Mean delivery delay (ms) | 15.5617 | 15.5601 | +0.0016 |

A transition does not interrupt the stream: the in-order release gap is one
packet interval, and the cost appears as a 16.3 ms reorder stall — inside the
predicted 20 ms drain bound of the slower path, with duplicates from the overlap
fully suppressed.

```bash
NS3_DIR=~/ns-3-dev SEEDS=5 ./validation/ns3/run-rfmp.sh
py -3 -m validation.run_rfmp_experiment \
    --ns3-csv output/validation/rfmp_ns3.csv --seeds 1 2 3 4 5 \
    --output-dir output/validation
```

A second scenario, **RT2**, removes the warm-cache assumption: the serving
node starts cold, its hit ratio ramps linearly from 0 to 1 over 8 s, and hits
and misses are sourced exclusively by `X` and `O`. Both implementations agree to
four decimals on the served fraction (37.5167 %, the exact mean of the ramp),
with zero duplicates and transition gaps of 5.7 ms / 10.7 ms: a cold cache turns
the transition from a switch into a ramp instead of losing the stream.

What this validates: the transition mechanics, reordering, duplicate
suppression, the scheduling/boundary rules and the cache-aware split. What it
does not: the role-*selection* policy (the epochs are scripted), the ACK clock
and failure detector (not exercised), wireless physics, and congestion control.
The cache is a stipulated linear warm-up with no eviction or popularity curve.
Closing the loop between the protocol and the controller is the next experiment.

## Dual-role nodes: continuous α (new concept)

The role-fluid work above treats a role as a discrete state. The dual-role
experiment makes the split continuous: `α ∈ [0, 1]` is the fraction of a node's
resource committed to **serving** from a warm cache, and `1 − α` is the
fraction committed to **forwarding / load balancing**. Every node reallocates
`α` from local pressure, its velocity and its acceleration; the separated
baseline fixes interior nodes at `α = 0` (pure balancers) and edge nodes at
`α = 1` (pure servers), the proxy-based architectural split.

The claim and acceptance tests are frozen in
[docs/dual-role.md](docs/dual-role.md) before the comparison; results are in
[docs/dual-role-results.md](docs/dual-role-results.md).

The main claim is **refuted**. At the separated arm's first sub-95 % load
(`L* = 1.4 ×` nominal), the fluid arm's goodput is 3.7 % higher (threshold 5 %)
and its p95 latency is 2.23 × the separated baseline (threshold ≤ 1.5 ×). The
controller does improve the delivered fraction through the middle of the sweep
(98.2 % vs 95.8 % at 1.3 ×), but it pays a latency cost and degrades faster
above 1.7 ×. An exploratory DDoS flood at `E2` is also negative: the
pressure-maximising rule serves the attack and starves forwarding to an
unattacked target (`E3`: 92.1 % vs 98.8 %). The model cannot distinguish
attack from legitimate demand and implements no scrubbing or rate limiting;
this is **not** a DDoS defence. The result is reported as a refutation, not
tuned away.

```powershell
py -3 tools\benchmark_dual_role.py --output-dir figures --replicates 12 --seed 2026
py -3 tools\plot_dual_role.py --input-dir figures --output-dir figures
```

Figures: `dual_role_alpha.png` (α and 1−α over the flash crowd),
`dual_role_throughput.png` (goodput and delivery vs load),
`dual_role_latency_cdf.png`, `dual_role_stability.png` and
`dual_role_ddos.png` (delivery by target under the flood).

The follow-up claim in [docs/attack-aware.md](docs/attack-aware.md) tests
whether authenticated name-class admission — the service-layer analogue of the
layering testbed's integrity-scope finding — fixes that failure. It is also
**refuted as stated**: at 50 % flood leakage all-target legitimate delivery
falls below 95 % and the `E3` gain is only 1.73 pp; even with perfect flood
rejection the `E3` gain is 4.91 pp, missing the pre-registered 5 pp bar by
0.09 pp. The sweep does yield the useful condition: the filter must reject
about 80 % of the flood to keep every target at ≥ 95 % in this topology. See
[docs/attack-aware-results.md](docs/attack-aware-results.md). The RFMP loop is
still not closed; this remains a flow-level controller.

A further pre-registered test asks whether **negative** velocity and
acceleration — the receding side of a flood — can drive capacity release back
to forwarding. On a trapezoidal flood, signing the trend terms is also
**refuted**: `E3` legitimate delivery in the decay window falls from 93.07 % to
82.99 % (−10.08 pp against a required +2 pp), steady-state delivery loses
1.10 pp (limit 1 pp), and the shorter `α` recovery is degenerate because the
controller never commits much in the first place. The finite-difference trend
flips sign at every control step, reintroducing role churn. See
[docs/signed-trends.md](docs/signed-trends.md) and
[docs/signed-trends-results.md](docs/signed-trends-results.md).

## SDN mapping: Software-Defined CDN and Backhaul

[docs/sdn-mapping.md](docs/sdn-mapping.md) maps the concepts onto the SDN
stack. The continuous `α` split is a control-plane decision executed by the
data plane over a southbound `set_alpha` instruction; authenticated name-class
admission is a control-plane application enforced at the data plane; signed
trends are control-plane analytics; RFMP role epochs are southbound role
transitions; the layered authentication scope constrains which fields the
controller may act on. The document lists the additional components for an
**SD-CDN** (name/content controller, replica placement, cache controller,
admission, role/α, telemetry, origin policy) and for an **SD-BH** (link-state
collector, path/TE, epoch orchestrator, tunnel manager, admission, SLO
controller, telemetry), with the interfaces between them.

`simulation/sdn_plane.py` implements the minimal control-plane/data-plane
split: `FloodAwareController` turns a northbound flood policy into
`SouthboundMessage` instructions and `SDNDualRoleSimulation` applies them. The
pre-registered claim is **confirmed**: steady delivery is unchanged (99.24 %),
and under the DDoS flood the SDN override delivers 99.07 % to the unattacked
`E3` versus 92.08 % for local control (+6.99 pp). It does not reduce total
attack congestion (64.86 % vs 64.91 %); protection comes from keeping `E3`'s
serving capacity pinned, not from dropping attack volume. The alert is
stipulated perfect, only `set_alpha` is implemented, and RFMP epochs remain
scripted. See [docs/sdn-results.md](docs/sdn-results.md).

## Surgical, rate-controlled state updates

[docs/surgical-rate-controlled.md](docs/surgical-rate-controlled.md) supplies the
layer the vision paper leaves unspecified: the **control law** that maps the
observation layer (pressure `p`, velocity `dp/dt`, acceleration `d²p/dt²`) to
changes in a node's state vector `S = (α, queue policy, FIB overrides)`.

The prior dual-role controller already consumed velocity and acceleration, but
applied them **globally** to `α` on every node. The claim tested here is
therefore not "kinematics versus no kinematics" but *localised, rate-capped
actuation* versus *global actuation* built from the same observations. Discrete
edits are bounded by a per-node token bucket; continuous knobs move through a
double integrator with explicit speed and acceleration caps; hysteresis is a
pressure test, because a sustained flood has zero acceleration and high pressure.

`simulation/surgical/` implements the 100-node three-medium fabric (SimPy, not
ns-3), the EMA and α-β kinematic monitors, weighted-fair-queueing plus drop-tail
substrate, and eleven arms: two baselines, four ablations, a confound control,
two composability arms and the savant arm.

[docs/surgical-results.md](docs/surgical-results.md) reports **840 runs, 30 paired
seeds**, and the testbed partially refutes its own thesis:

- **H1 refuted** (2 of 4 clauses). The surgical arm holds a **1.08** p95 ratio
  against Baseline B's 1.57 and recovers 11 goodput points, but legitimate
  goodput is 84.6 %, not > 95 %, and Baseline B never starves the fabric to 2.2×.
- **The confound control matters most.** `static_isolation` — per-flow fair
  queueing always on, no sensing at all — reaches 86.5 %. Most of H1's gain is
  queue isolation, a pre-existing deployment practice; what the trigger buys is
  **state economy** (45 edits and 12 isolated classes versus 215 and 215).
- **H2 supported in part.** Sustained state-change rate falls to 21 % of Baseline
  B with 68× fewer edits, but peak burst speed is *not* capped — a per-node
  limiter cannot bound a synchronous multi-router edit.
- **H3 inconclusive**: the reassembly buffer never left 0 kB, so the MTU-mismatch
  deadlock mechanism never engaged. Not claimed.
- **H4 (savant, compensatory hyper-specialisation)**: see
  [docs/savant-hyper-specialisation.md](docs/savant-hyper-specialisation.md).
  Swept over `α_target`, affected-name delivery is an inverted U with its
  optimum at **α → 0.85** (56.7 %), beating Kubernetes (22.4 %) and VDR
  (22.4 %); beyond the threshold it collapses to 37.5 % with a **4.09×** p95
  ratio. Neighbour spillover is negative at every gain, so the cascade is
  shared rather than relocated — the predicted cost, confirmed. It still
  loses to the smooth rate-controlled arm on all four axes.

```bash
py tools/benchmark_surgical.py --replicates 30
py tools/plot_surgical.py
```

## Layered-protocol testbed (P1–P17)

The repository contains a three-fidelity testbed for encapsulated stacks, run in
three frozen rounds. P1–P7
([predictions](docs/layering-predictions.md), [results](docs/layering-results.md))
were tested in an executable model, SimPy and a Linux namespace/TUN data plane
under `tc netem`; six are confirmed and P5 is refuted at Linux, with the cause
(a payload normalisation that changes the fragment count) explained rather than
removed. P8–P12
([predictions](docs/layering-real-stack-predictions.md),
[results](docs/layering-real-stack-results.md)) run kernel WireGuard, IPsec
AH/ESP and nftables NAT, and all twelve cases are confirmed. P13–P16
([predictions](docs/layering-real-stack-predictions-round2.md),
[results](docs/layering-real-stack-results-round2.md)) are a deliberately
failure-prone round: 17 of 18 predictions confirmed, P16d refuted by a
mis-specified reordering depth, Brier 0.083. A round-3 follow-up (P17) adds a
rate-limited depth band, an exact captured-and-reinjected ESP boundary at
`window - 1` and `window`, and explicit legacy/ESN mode recording; all six
predictions are confirmed (Brier 0.054), so the scored total is 34 of 36. It is
reported separately in
[`docs/layering-real-stack-results-round3.md`](docs/layering-real-stack-results-round3.md)
and summarised in the paper.
The testbed measures size, delivery and authentication acceptance only, and
makes no cryptographic security claim. Reproduction commands are in
[REPLICATION.md](REPLICATION.md).

## The name fabric: DNS-independence as one operation

The strongest version of the paradigm is not "no DNS". It is that **resolution
and forwarding are one operation**: a request carries its name, and the same
potential field that allocates flow and selects roles decides where it goes.
Nothing completes before the first packet moves, so no TTL sits between a role
change and the requests that follow it.

**This is not a new architecture.** Resolution collapsed into forwarding is the
ICN/NDN model (Zhang et al., 2014; RFC 8677); the fabric here implements it
rather than inventing it. The reported comparison is a like-for-like model
result: 28.7 s at a 30 s DNS TTL against 35.7 ms with name-based forwarding,
under one topology and one load point. The figures are model outputs, not packet
measurements. [docs/name-fabric.md](docs/name-fabric.md) specifies the
architecture and reports the full result set and its limits.

`simulation/name_fabric.py` implements that fabric with two name classes:
self-certifying digests for immutable content (poisoning structurally
impossible) and signed service descriptors for role-fluid services (forgery
risk that attestation reduces). Run it with:

```powershell
py tools\benchmark_name_fabric.py --output-dir figures
```

Five pre-registered experiments, and what they measured:

- **The floor removed:** a service moving between edge nodes is observed by
  clients in 28.7 s at a 30 s DNS TTL, versus 35.7 ms with gradient
  resolution — link-limited, as predicted. The absolute 10 ms threshold
  pre-registered for the gradient **failed** (the new instance sits behind a
  saturated 80 Mbit/s link); it is reported as a failure rather than moved.
- **Poisoning by name class:** immutable 0.000 %, service descriptors 95.4 %,
  14.9 %, 2.0 %, 0.18 % as attestation strengthens, DNSSEC 0 % versus 3.25 %
  without. The service curve is the honest residual — and its probabilities are
  stipulated, not a measurement of a real signature scheme.
- **Interest flooding versus query flooding:** the pending table sustains
  ~25× the load of a 5 000 QPS resolver per node under these defaults, which
  contradicts the "root tier is the weak point" narrative and is driven by
  stipulated capacities, not by a structural advantage.
- **Tail latency:** gradient p99 is 22.7 ms, a cached DNS answer 22.5 ms, and a
  DHT 217 ms — the DHT lowers the mean and raises the floor.
- **The gateway seam:** external requests cost ~2× an internal one even at an
  idle gateway, and its p95 reaches 71 ms at a 50 % external share.

What this does **not** establish: the 28.7 s and 35.7 ms figures are outputs of
the resolution model, not a packet-level run; no cross-validation of the
name-carrying path yet (the RFMP harness is the vehicle), no bootstrap model, no
name-table memory bound, and no sensitivity analysis. The gateway is measured,
not solved: one undefended hop, no failover. See
[docs/name-fabric.md](docs/name-fabric.md).

### Community status

As of this release there are no external issues, pull requests, forks or
citations; the project has not been peer reviewed or independently replicated.
The artifacts needed for others to test it — replication guide, issue forms,
citation metadata — are in place: [REPLICATION.md](REPLICATION.md),
[CITATION.cff](CITATION.cff) and
[docs/community-engagement.md](docs/community-engagement.md). Research
directions now include wireless and trace-based validation, MPTCP LIA/OLIA
comparisons, independent review and replication, and the two resilience axes —
isolation (tenant, provider, control-plane, physical one-way) and multipath
self-scaling on cooperative backhaul — for AI-dependent networks. The argument is
in [docs/isolation-concentration-multipath.md](docs/isolation-concentration-multipath.md);
the frozen protocol is
[docs/common-mode-predictions.md](docs/common-mode-predictions.md) and the
30-seed results are in
[docs/common-mode-results.md](docs/common-mode-results.md). See the
[vision paper](docs/7g-backhaul-vision-paper.md) for the staged evaluation
plan.

## Topological NDN (T-NDN) versus NLSR, FSR and a fisheye overlay

M10 tests whether a forwarding plan built on name-space topological invariants
can shrink the FIB and shorten reconvergence after a link failure. The plan
([`simulation/topology.py`](simulation/topology.py),
[`simulation/tndn_router.py`](simulation/tndn_router.py)) computes persistent
homology — persistent `H0` name clusters and one `H1` loop — from name
distances alone, installs one FIB entry per persistent cluster plus a loop-free
alternate for each cluster on the loop, and repairs locally when a neighbour
stops advertising.

Over 30 paired seeds (100 nodes, failure at t = 30 s), T-NDN needs **38.2 FIB
entries** versus 140 for the fisheye overlay, 779.8 for FSR-NDN and 9 900 for
NLSR, and reconverges in **0.31 s** versus 2.97 s, 15.48 s and 1.24 s, at
100 % CDR (NLSR 99.92 %). Persistent homology costs 21.7 ms per FIB build —
2.4 % of the 924 ms it saves. **H13 is supported under the frozen scenario**,
with two caveats reported in the results: a prefix-aggregating NLSR would need
only 19.8 entries (beating T-NDN), and with equal 200 ms detection the 20 %
convergence margin holds on 15/30 seeds. The RTT-only baseline follows Milić
and Braun (LCN 2009).

Results, sensitivities and the Bern lineage: [docs/tndn.md](docs/tndn.md).
Frozen design: [docs/tndn-predictions.md](docs/tndn-predictions.md).

## DDMR: dynamic dimensionality manifold routing under a DDoS shockwave

M11 extends T-NDN with a four-axis state vector — name prefix, latency, jitter
and a local rate anomaly — and lets the filtration dimension expand from 1 to 4
when the anomaly crosses a threshold, and contract again when it falls. The
anomaly is computed from local telemetry only, with no attack schedule or attack
flag in the detector. Homology comes from the real `ripser` library
(Vietoris–Rips, `maxdim=1`).

Under a 500 requests/s botnet aimed at the same prefix block as 40 % of the
legitimate traffic (t = 30–45 s, 100 nodes, 30 paired seeds), DDMR keeps the
legitimate CDR in the attack window at **99.51 %** against **73.74 %** for static
T-NDN — a **+25.77 point** gain, with p95 latency slightly lower (124.1 ms
versus 132.5 ms). The 4-D homology costs **2.59 J**, against **15.57 J** of
prevented-loss energy; the break-even is 3.32 mJ per prevented request, so the
energy clause would refute H14 below that value. The dimension expands at
30.2 s and collapses at 50.3 s on average — after the attack, never during it
(0 early collapses in 30 seeds). The 4-D complex produces intermittent `H1`
loops (8.2 % of shock epochs); the isolation itself uses the `H0` component
split, and the results say so.

Results: [docs/ddmr.md](docs/ddmr.md). Frozen design:
[docs/ddmr-predictions.md](docs/ddmr-predictions.md).

## CRMR: complex-rotation manifold routing (paper)

The CRMR paper ([docs/paper-crmr.pdf](docs/paper-crmr.pdf), source
[docs/paper-crmr.tex](docs/paper-crmr.tex)) replaces DDMR's discrete 1D-to-4D jump
with a continuous rotation ψ(t) = R(t)·e^{iθ(t)} of the metric family, driven only
by the local anomaly. Legitimate traffic migrates to a replica with probability
sin²θ, so reconfiguration is spread over the rotation instead of one tick.

Over 30 paired seeds (2030–2059), under a sustained DDoS CRMR keeps the
legitimate CDR at **97.24 %** against 99.68 % for discrete DDMR and 73.82 % for
static T-NDN, while cutting the peak per-tick reconfiguration share from 1.00 to
**0.157** (84 %). Under a 3 s flapping attack the rotation cannot complete inside
a burst and the CDR cost is **11.2 points**; a burst-duration sweep locates the
boundary (worst at ~2 s, the controller's settling time; 5.6 points at 15 s).
Persistent homology separates the attack as an **H0 component**; β1 is zero
throughout, so the isolation is zero-dimensional, not a hole. Four-dimensional
homology costs 3.31 J against 14.08 J of prevented-loss energy (break-even
4.7 mJ per prevented request).

**Goal-3 post-hoc audit (does not change the frozen V1 verdict):**
non-manifold anomaly-only controls with the same theoretical 0.157 peak —
a linear ramp and a scalar EMA — reach 98.95/96.55 % and 98.53/94.66 % CDR
(sustained/flapping) versus CRMR's 97.24/86.79 %, with lower p95 and modeled
CPU energy near 0.002 J/run versus 0.11–0.14 J. The reported peak is a
theoretical share change; realized primary-to-replica flow migrations peak at
0.188/0.193 and vary by seed. Recomputing the phase manifold every tick lifts
flapping CDR from 86.79 to 96.08 % (+9.29 points), leaving the linear ramp
0.47 points ahead. Dense H0 pairwise work scales with fitted exponent 2.11
(636 ms at 5,000 flows versus 0.023 ms for an O(N) per-flow threshold).
See [`results/crmr-goal3/report.md`](results/crmr-goal3/report.md) and
[`results/crmr-goal3/scaling_report.md`](results/crmr-goal3/scaling_report.md).

**V2 (post-hoc, exploratory; the V1 verdict and default are unchanged):**
the fixed-scale H0 partition is single linkage, and across all 951 phase-active
manifold epochs on the 30 seeds the V1 ripser labels are identical to a
lightweight union–find threshold graph (β1 = 0 in all 951). Replacing the
runtime ripser call cuts estimated partitioner-kernel energy by 33× (3.30 →
0.10 J per sustained run; the end-to-end modeled CPU including the scalar
update is 0.11–0.14 J). DBSCAN minPts=1 is identical; DBSCAN minPts=4 and k-means
(with oracle k=β0) give no material gain. An exploratory ω∈{1,3,6,10} rad/s ×
ζ∈{0.5,1,2} sweep finds that faster rotation does not recover the flapping CDR
(ω=10 gives peak churn 1.00), while slower/more damped cells are
non-dominated: (ζ=2, ω=3) reaches 89.79% CDR at 0.083 peak churn versus the
frozen 86.79% at 0.157. Stealth tests are negative: jitter-mimicking and
low-rate distributed bots reduce CRMR's attack TPR to ≈0 and its CDR gain over
static to at most 4.3 points. A small 24-node SimPy packet-level model (finite
shared PIT, 1 s Interest lifetime, bounded queues, aggregation; **not ndnSIM**)
reproduces the CDR ordering at PIT capacity 256 (sustained CRMR 96.90% vs DDMR
99.65%, static 29.08%; flapping 85.78% vs 99.55%, static 30.05%) but shows a
large CRMR p95 latency tail and loss of protection when the PIT is starved.
The submitted Eq. (3) sigmoid with slope s was a typesetting error; the frozen
code and corrected equation use a clipped-linear phase target with thresholds
0.20/0.80. Details and commands:
[docs/crmr-v2-amendment.md](docs/crmr-v2-amendment.md).

The paper reports the trade rather than a free win: continuity buys reconfiguration
smoothness and pays for it under bursts shorter than the rotation. Figures and
per-seed CSVs are in `figures/crmr_*`; the frozen protocol is
[docs/crmr-predictions.md](docs/crmr-predictions.md); the simulator is
[`simulation/crmr.py`](simulation/crmr.py) and
[`simulation/crmr_scenario.py`](simulation/crmr_scenario.py). V2 figures are
`figures/crmr_v2_*`; V2 tools are `tools/benchmark_crmr_partitions.py`,
`benchmark_crmr_energy.py`, `benchmark_crmr_pareto.py`,
`benchmark_crmr_adversarial.py` and `benchmark_crmr_packet.py`.

## Isolation and multipath under common-mode failure (MC-H16–MC-H20)

A continuous-time Monte Carlo simulation for the two resilience axes: nine arms
(concentration, shared-fate multipath, SRLG-disjoint multipath, tenant isolation,
independent control, one-way boundary with tested or untested fallback, global
cooperative controller, and an isolation-only fallback arm) over ten incident
classes — link, conduit SRLG, full backhaul cut, provider control plane, identity,
AI endpoint, tenant gateway, controller plus link, and AI plus link. 2,000 paired
replications per cell (180,000 arm-runs) plus 500 thirty-day campaigns; every
dependency fails and recovers as a stochastic process, demand and capacity are
stochastic processes, and the decision rule is a pre-registered 95 % interval.

All five hypotheses pass under the frozen model, nominal and Bonferroni:

- **H16** — tenant isolation turns a tenant-shared gateway failure from 0 % to
  **99.20 %** [98.82, 99.54], but does nothing for an identity failure (0 % vs 0 %).
- **H17** — three paths over one conduit fail together (A2: **0 %** under the
  conduit failure), while three SRLG-disjoint paths survive (**99.08 %**); under an
  independent link failure multipath is 99.04 % and the single path is 0 %.
- **H18** — a one-way boundary with a tested fallback holds **90.00 %** under an AI
  control-plane failure against 0 % without it, at a 9.81-point normal-operation
  cost.
- **H19** — the isolation-by-multipath interaction is **+41.51 points**
  [41.27, 41.75] under the combined AI + link failure (A6 89.98 %, A9 48.48 %,
  A3 0 %, A1 0 %).
- **H20** — the global cooperative controller is a new common-mode carrier: A5
  (local) is 99.64 % and A8 (global) is 0 % under controller + primary-link
  failure.

Over a 30-day campaign the shared control plane accounts for 61–98 % of
dependency-driven unavailability for the arms that require it and 0 % for the
one-way arms; congestion accounts for most of the remaining loss on the
single-path arms.

Results: [docs/common-mode-mc-results.md](docs/common-mode-mc-results.md). Frozen
Monte Carlo protocol: [docs/common-mode-mc-predictions.md](docs/common-mode-mc-predictions.md).
Deterministic reference results: [docs/common-mode-results.md](docs/common-mode-results.md);
reference protocol: [docs/common-mode-predictions.md](docs/common-mode-predictions.md).
Argument: [docs/isolation-concentration-multipath.md](docs/isolation-concentration-multipath.md).
Research note: [docs/common-mode-resilience.md](docs/common-mode-resilience.md).
Paper: [docs/paper-common-mode.md](docs/paper-common-mode.md) ·
[PDF](docs/paper-common-mode.pdf).

```bash
py -3 tools/benchmark_common_mode_mc.py --replications 2000
py -3 tools/benchmark_common_mode_mc.py --sensitivity --sensitivity-points 25 --sensitivity-replications 500
py -3 tools/benchmark_common_mode_mc.py --sobol
py -3 tools/benchmark_common_mode_mc.py --two-factor
py -3 tools/make_common_mode_mc_figures.py
py -3 -m unittest tests.test_common_mode_mc -v
```

The simulator is [`simulation/common_mode.py`](simulation/common_mode.py), the
benchmark is [`tools/benchmark_common_mode.py`](tools/benchmark_common_mode.py)
and the tests are [`tests/test_common_mode.py`](tests/test_common_mode.py). The
run/extend guide is
[docs/common-mode-testbed.md](docs/common-mode-testbed.md).

## M3: runnable models and paired-seed CSVs

The executable models live in `simulation/surgical/` (topology, baselines,
kinematic monitor, rate-limited controller, AES-GCM boundary layering) and
`simulation/savant/` (compensatory hyper-specialisation with starvation
accounting). The frozen pre-registration is
[docs/surgical-predictions.md](docs/surgical-predictions.md).

```bash
py run_m3_experiments.py                 # 30 seeds -> results/m3/*.csv + summary + PNG
py -m unittest discover -s tests         # CI-equivalent
```

M3 produces bare numbers only; interpretation is in the M4 benchmark below and
the M5 report.

## M4: OEF compensation and multidimensional kinematic baselining

M4 replaces the 1D scalar trigger with two classical, biologically-inspired
controllers, each motivated by — but not derived from — a published biological
analogy:

- **OEF (oxygen extraction fraction)** — the Fick principle
  `CMRO2 = CBF · OEF · Ca`, mapped to *legitimate goodput = total throughput ×
  extraction fraction × payload*. When the CBF monitor sees delivered
  throughput collapse, the OEF actuator raises the legitimate class's WFQ
  weight, rate-limited by a double integrator. Analogy:
  [docs/homeostasis-biological-topology.md](docs/homeostasis-biological-topology.md).
- **MKB (multidimensional kinematic baselining)** — the network state is a 4D
  vector `S = [CBF, OEF, Queue_Depth, Drop_Rate]`; a surgical edit fires only
  when the Euclidean magnitude of the vector acceleration `‖A − EMA(A)‖`
  exceeds an adaptive threshold. Analogy:
  [docs/marder-goaillard-cross-correlation.md](docs/marder-goaillard-cross-correlation.md).

The controllers live in
[`simulation/oef_controller.py`](simulation/oef_controller.py) and
[`simulation/mkb_controller.py`](simulation/mkb_controller.py);
[`run_m4_experiments.py`](run_m4_experiments.py) executes the benchmark.

### The definitive benchmark (M4-Execution)

Five arms, 30 paired seeds (the M3 `default_rng(2026)` seed set), one 60 s
scenario — 30 s steady traffic, a 10 s massive DDoS spike at t = 30, then 20 s
of recovery:

| arm | mechanism |
| --- | --- |
| `static_isolation` | per-flow fair queueing, always on (the 86.5 % confound) |
| `m3_surgical_1d` | 1D scalar-EMA trigger + surgical isolation |
| `m4_oef` | Fick OEF actuator on the 1D base |
| `m4_mkb` | 4D vector trigger, OEF actuator disabled |
| `m4_combined` | OEF + MKB together |

```powershell
py run_m4_experiments.py    # 30 seeds -> results/m4/*.csv + 3 PNGs + summary
```

### Verdicts (paired t-tests, no tuning)

| hypothesis | verdict | evidence |
| --- | --- | --- |
| **H5** OEF beats static_isolation at > 92 % goodput | **REFUTED** | 0.8465 vs 0.8648 (paired p = 0.527) |
| **H6** MKB caps the peak burst speed | **REFUTED** | 218.4 vs 222.0 units/s (paired p = 0.891) |

The honest bottom line: per-flow fair queueing remains the best known controller
for this DDoS scenario. OEF's CBF-drop trigger never fires — a flood *raises*
total delivered throughput rather than lowering it — so the Fick premise fails.
MKB's apparent 3.7 units/s "cap" is statistically indistinguishable from noise.
`m4_combined` is significantly **worse** (goodput 0.482 vs 0.846, p < 0.0001):
the OEF weight changes feed back into the 4D vector and trip the trigger ~175
times during steady traffic.

### The three figures (mean ± 95 % CI, 30 seeds)

![CBF (total throughput) rises and OEF stays low during the flood — the Fick premise does not hold](results/m4/oef_vs_goodput.png)

![Peak burst state-change speed: the 1D limiter, the MKB vector trigger and the combined arm](results/m4/peak_burst_cap.png)

![Transit drop rate (starvation cost) over time](results/m4/oef_starvation.png)

### Supporting evidence

- **Starvation threshold.** Forcing OEF to maximum and sweeping the WFQ weight
  1×–16× leaves goodput (0.846–0.853) and transit drop (0.095–0.099) flat — no
  destructive threshold exists because the mechanism never engages.
- **Computational overhead.** The 4D vector math costs ~135× the 1D limiter per
  control tick; OEF state tracking ~40× — the "curse of dimensionality" is real.
- **Degeneracy index** (Marder & Goaillard): 102/150 (68 %) of OEF-weight × seed
  configurations exceed 90 % goodput, but this is seed routing variance, not the
  flat OEF sweep.
- **Compensatory distance** (Marder & Goaillard): the OEF actuator moves the 4D
  state *farther* from its baseline (0.0343) than the no-OEF vector trigger
  (0.0149) — OEF perturbs the state without improving goodput.

Full numbers, paired t-tests, Cohen's d and the conclusion are in
[`results/m4/m4_summary.md`](results/m4/m4_summary.md); the raw per-seed data is
[`results/m4/final_benchmark_raw.csv`](results/m4/final_benchmark_raw.csv) and
[`results/m4/starvation_sweep_raw.csv`](results/m4/starvation_sweep_raw.csv).

## M5: Cognitive Stack Compiler (H7) + EWMA Kinematics (H8)

M5 runs two parallel experiments.

**M5.1 (H8) — EWMA-smoothed kinematics.** `simulation/mkb_controller.py` gains
an `EwmaMkbController` that applies a separate EWMA to the velocity (`alpha`)
and acceleration (`beta`) vectors and a Random Early Redirection band at 80 %
of the trigger floor. Against the raw 1D and raw 4D controllers it is
**refuted**: EWMA smoothing does not cap the peak burst (223.9 vs 189.7 units/s
for the raw 4D) because the synchronous surgical edit dominates, and RER
engaged only 6 times. Detection latency stays within the 15 % budget.

![Peak burst state-change speed](results/m5/ewma_burst_cap.png)

**M5.2 (H7) — Cognitive Stack Compiler.** [`simulation/llm_compiler.py`](simulation/llm_compiler.py)
is a mocked deterministic LLM Oracle that compiles an encapsulation-layer
ordering from network telemetry; [`simulation/guardrails.py`](simulation/guardrails.py)
validates the ordering against the P1/P5/P3 commutation rules frozen in
[docs/layering-predictions.md](docs/layering-predictions.md) and forces the
canonical stack on any violation.

```powershell
py run_m5_experiments.py    # 30 seeds -> results/m5/*.csv + 2 PNGs + summary
```

Three arms — a static ISO order, a hand-written greedy heuristic, and the
guardrailed LLM compiler — compile a stack for a Fiber → Microwave → Satellite
boundary sequence. The result is honest: the compiler **beats the static order**
on wire bytes (−42 %, p ≪ 0.05) but **does not beat the greedy heuristic**
(the LLM adds generality and guardrail safety, not decision quality); the
guardrail caught every hallucinated proposal and kept auth acceptance at 100 %.

![Wire bytes per phase and arm](results/m5/llm_overhead_savings.png)

The Oracle decision time is measured but is sub-millisecond because the Oracle
is a mock; a real LLM must be benchmarked separately before any latency claim.

## M6: Energy-aware evaluation

[`simulation/energy.py`](simulation/energy.py) adds a stipulated energy model
(1e-7 J/byte transmission, 1e-9 J/cycle CPU, 5 J per surgical edit, 20 J per
LLM call — nothing is a hardware measurement). [`run_m6_experiments.py`](run_m6_experiments.py)
re-audits every controller on total energy and energy-return-on-investment.

```powershell
py run_m6_experiments.py    # 30 seeds -> results/m6/*.csv + 3 PNGs + summary
```

The honest verdicts:

- **H9 (EWMA energy) — REFUTED.** m5_ewma_mkb consumes *more* churn energy than
  the raw 4D (257.7 vs 239.7 J) because the EWMA arm edits more, not less.
- **H10 (LLM EROI) — REFUTED.** The compiler saves ~2e-4 J of transmission but
  spends 60 J on inference: EROI ≈ 3e-6. At the stipulated rates the LLM only
  breaks even once a flow saves ~200 MB of wire.
- **H11 (static baseline) — CONFIRMED.** static_isolation has zero runtime churn
  (918.2 J total) and is the cheapest arm under the shockwave, with its one-time
  per-flow setup reported separately.

## M7: Dual-band (LPF + HPF) filtering for DDoS protection

[`simulation/filters.py`](simulation/filters.py) adds the dual-band filter
(LPF = EWMA baseline, HPF = raw − LPF residual, dynamic k-sigma threshold) and
[`simulation/dual_band_controller.py`](simulation/dual_band_controller.py) wires
it to the surgical/RER actuators. [`run_m7_experiments.py`](run_m7_experiments.py)
compares it against raw MKB and a single-LPF baseline on 30 paired seeds.

```powershell
py run_m7_experiments.py    # 30 seeds -> results/m7/*.csv + 3 PNGs + summary
```

The honest verdicts:

- **H13 (dual-band detection) — REFUTED.** The dual-band filter detects fastest
  (0.20 s vs 0.22 s LPF-only, 1.51 s raw MKB) but with **115 false positives**
  over 30 seeds (vs 6 for LPF-only, 0 for raw MKB). Its dynamic k-sigma threshold
  adapts down during quiet periods and is crossed by isolated Poisson batch
  arrivals — the jitter cost is reported, not tuned away.
- **H14 (protection efficacy) — REFUTED.** The false positives drive churn to
  988 J (vs 238 J for raw MKB) and cut legitimate goodput to 0.66, below the
  >0.90 target. The single-LPF baseline (fixed threshold) is the best arm:
  0.915 goodput with only 6 false positives.

## Repository structure

```text
7g-backhaul-simulation/
├── .github/
│   ├── ISSUE_TEMPLATE/
│   │   ├── bug_report.md
│   │   ├── replication_report.yml      # Replication attempt form
│   │   └── validation_challenge.yml    # Model-fidelity challenge form
│   ├── PULL_REQUEST_TEMPLATE.md
│   └── workflows/ci.yml
├── backhaul_sim/
│   ├── __init__.py
│   ├── __main__.py
│   ├── cli.py
│   ├── engine.py
│   └── models.py
├── docs/
│   ├── 7g-backhaul-author.tex    # Paper author and formatting metadata
│   ├── 7g-backhaul-vision-paper.md  # Research vision, methods, results, and limitations
│   ├── 7g-backhaul-vision-paper.tex # Generated LaTeX source
│   ├── 7g-backhaul-vision-paper.pdf # Generated paper
│   ├── architecture.md           # System model and assumptions
│   ├── community-engagement.md   # Engagement status, collaboration offer
│   ├── discoverability.md        # KPI definitions and repository topics
│   ├── external-validation.md    # ns-3 cross-validation report (scenario S1)
│   ├── multicloud-kubernetes.md  # Cloud and Kubernetes model boundaries
│   ├── name-fabric.md            # DNS-independence: resolution as forwarding
│   ├── peer-mesh.md              # Mesh routing and cache-defense model
│   ├── positioning-7g.md         # What the "7G" codename does and does not claim
│   ├── quantum-cooperative-backhaul.md # Quantum-resource abstraction
│   ├── real-packet-and-npu.md    # UDP demo and optional inference guide
│   ├── rfmp-protocol.md          # RFMP v0.1 protocol specification
│   ├── rfmp-validation.md        # Role-transition cross-validation report
│   ├── role-fluid-paradigm.md    # Role-fluid paradigm, model and first results
│   ├── dual-role.md              # Continuous serve/balance claim and scenarios
│   ├── dual-role-results.md      # Dual-role comparison, refutation and DDoS
│   ├── attack-aware.md           # Pre-registered authenticated-admission claim
│   ├── attack-aware-results.md   # Classifier sweep and its refutation
│   ├── signed-trends.md          # Pre-registered signed velocity/acceleration claim
│   ├── signed-trends-results.md  # Signed-trend refutation and role-churn finding
│   ├── sdn-mapping.md            # SDN stack mapping, SD-CDN and SD-BH components
│   ├── sdn-results.md            # SDN role-override comparison
│   ├── surgical-rate-controlled.md # Frozen H1-H4 control-law pre-registration
│   ├── surgical-predictions.md   # Frozen surgical hypothesis/tolerance table
│   ├── surgical-results.md       # 840-run surgical benchmark results
│   ├── savant-hyper-specialisation.md # H4 savant gain sweep
│   ├── oef-mkb.md                # OEF + MKB controller notes (M4)
│   ├── homeostasis-biological-topology.md # Fick/homeostasis theory mapping
│   ├── marder-goaillard-cross-correlation.md # Degeneracy/homeostasis mapping
│   ├── kinematics-filtering.md   # Raw-derivative noise + alpha-beta-gamma/RER (H8)
│   ├── kalman-filtering-foundation.md # Kalman correlation (EWMA/ABG/MKB as steady-state)
│   ├── kalman-filtering-internal-review.md # Internal review of the Kalman foundation doc
│   ├── break-even-analysis.md    # Stipulated-constant break-even thresholds (M5/M6)
│   ├── paper-layering-testbed.md # Paper A: pre-registered rewrite tests (P1-P17)
│   ├── paper-layering-testbed.pdf # Paper A PDF (pandoc + XeLaTeX)
│   ├── paper-bio-control-limits.md # Paper B: fair-queueing beats the Fick principle
│   ├── paper-bio-control-limits.pdf # Paper B PDF (pandoc + XeLaTeX)
│   ├── paper-crmr.tex            # Paper C: complex-rotation manifold routing
│   ├── paper-crmr.pdf            # Paper C PDF (pdfLaTeX)
│   ├── paper-common-mode.md      # Paper D: isolation/multipath common-mode study
│   ├── paper-common-mode.pdf     # Paper D PDF (pandoc + XeLaTeX)
│   ├── isolation-concentration-multipath.md # Position paper: one risk, two mitigations
│   ├── common-mode-mc-predictions.md # Frozen Monte Carlo protocol (MC-H16-MC-H20)
│   ├── common-mode-mc-results.md # Monte Carlo results, campaign and sensitivity
│   ├── common-mode-predictions.md # Frozen H16-H20 protocol and scenario (reference model)
│   ├── common-mode-results.md    # H16-H20 30-seed flow-level reference results
│   ├── common-mode-testbed.md    # Run and extend the isolation/multipath testbed
│   ├── common-mode-resilience.md # Research note: isolation and multipath axes
│   ├── kinematic-fabric.md       # Role-fluid kinematic fabric in ns-3
│   ├── ip46-services.md          # IPv4 vs IPv6 overhead and agnostic services
│   ├── layering-predictions.md   # Frozen P1-P7 encapsulation predictions
│   ├── layering-results.md       # Three-fidelity layering classification
│   ├── layering-results.generated.md # Machine-generated layering report
│   ├── layering-real-stack-predictions.md # Frozen P8-P12 real-stack predictions
│   ├── layering-real-stack-results.md # P8-P12 status (20 runs/case, all confirmed)
│   ├── layering-real-stack-predictions-round2.md # Frozen P13-P16 predictions (fail-able)
│   └── layering-real-stack-results-round2.md # P13-P16 status, dispositions and Brier score
├── figures/
│   ├── 7g_fabric_tick_0.png
│   ├── 7g_fabric_tick_1.0.png
│   ├── 7g_fabric_tick_2.0.png
│   ├── 7g_fabric_tick_3.0.png
│   ├── 7g_fabric_tick_4.0.png
│   ├── 7g_fabric_tick_5.0.png
│   ├── 7g_fabric_tick_6.0.png
│   ├── 7g_fabric_tick_7.0.png
│   ├── 7g_fabric_tick_8.0.png
│   ├── 7g_fabric_tick_9.0.png
│   ├── brain_inspired_cooperative_benchmark.csv
│   ├── brain_inspired_cooperative_benchmark.png
│   ├── brain_inspired_cooperative_effects.png
│   ├── brain_inspired_cooperative_replicates.csv
│   ├── brain_inspired_cooperative_resources.png
│   ├── brain_inspired_cooperative_timeseries.png
│   ├── congestion_benchmark_paired_differences.csv # Reno/LIA/OLIA paired contrasts
│   ├── congestion_benchmark_replicates.csv # Per-seed congestion-control runs
│   ├── congestion_benchmark_summary.csv  # Reno/LIA/OLIA arm means
│   ├── name_fabric_flooding.csv  # Flooding thresholds
│   ├── name_fabric_gateway.csv   # Gateway seam cost
│   ├── name_fabric_latency.csv   # Strategy latency distributions
│   ├── name_fabric_poisoning.csv # Poisoning acceptance by name class
│   ├── name_fabric_transition.csv # Transition observation floor
│   ├── ns3_s1_replicates.csv     # ns-3 runs for cross-validation scenario S1
│   ├── public_safety_benchmark_summary.csv
│   ├── public_safety_multimedia_qos.png
│   ├── public_safety_overflow_timeseries.png
│   ├── role_fluid_cost_calibration.csv # Potential cost-weight calibration sweep
│   ├── role_fluid_hysteresis.csv # Churn versus responsiveness sweep
│   ├── role_fluid_paired.csv     # Paired controller differences
│   ├── role_fluid_per_seed.csv   # Per-seed role-fluid runs
│   ├── rfmp_comparison.csv       # ns-3 versus Python RFMP comparison
│   ├── rfmp_ns3_replicates.csv   # ns-3 RFMP role-transition runs
│   ├── rfmp_python_replicates.csv # Python RFMP role-transition runs
│   ├── role_fluid_stability.csv  # Damping versus latency-spread sweep
│   ├── role_fluid_summary.csv    # Role-fluid controller means
│   ├── s1_ns3_comparison.csv     # Paired ns-3 versus model differences
│   ├── s1_python_replicates.csv  # Python model runs for scenario S1
│   ├── telemetry_dashboard.png
│   ├── vision_benchmark_cache.png
│   ├── vision_benchmark_continuity.png
│   ├── vision_benchmark_cost.png
│   ├── vision_benchmark_goodput.png
│   ├── vision_benchmark_latency.png
│   ├── vision_benchmark_summary.csv
│   ├── vision_benchmark_urban_timeseries.png
│   ├── vision_fair_paired.csv    # Controlled-benchmark paired differences
│   ├── dual_role_summary.csv     # Dual-role arm means and intervals
│   ├── dual_role_per_seed.csv    # Paired-seed dual-role runs
│   ├── dual_role_sweep.csv       # Delivered load sweep
│   ├── dual_role_verdict.csv     # Frozen acceptance tests at L*
│   ├── dual_role_alpha_trace.csv # Alpha per node and tick
│   ├── dual_role_stability.csv   # Mean |delta alpha| per tick
│   ├── dual_role_latency_cdf.csv # Volume-weighted latency quantiles
│   ├── dual_role_ddos.csv        # Delivery by target under the flood
│   ├── dual_role_alpha.png
│   ├── dual_role_throughput.png
│   ├── dual_role_latency_cdf.png
│   ├── dual_role_stability.png
│   ├── dual_role_ddos.png
│   ├── attack_aware_summary.csv  # Admission arms and legitimate delivery
│   ├── attack_aware_sweep.csv    # Delivery vs classifier leakage
│   ├── attack_aware_verdict.csv  # Pre-registered admission tests
│   ├── attack_aware_ddos.png     # Legitimate delivery vs false-negative rate
│   ├── signed_trends_summary.csv # Signed vs positive trend arm means
│   ├── signed_trends_verdict.csv # Pre-registered signed-trend tests
│   ├── signed_trends_alpha.csv   # Mean E2 alpha trace
│   ├── signed_trends_alpha.png
│   ├── sdn_summary.csv           # SDN/local/separated arm means
│   ├── sdn_verdict.csv           # Pre-registered SDN tests
│   ├── sdn_control.png
│   ├── surgical_h1_headline.png
│   ├── surgical_h2_state_change.png
│   ├── surgical_h3_boundary.png
│   ├── surgical_h4_savant.png
│   ├── surgical_h4_gain_sweep.png
│   ├── surgical_summary.csv
│   ├── surgical_verdict.csv
│   ├── ip46_overhead.png         # IPv4 vs IPv6 overhead
│   ├── ip46_agnostic.png         # IPv6-agnostic service behaviour
│   └── vision_fair_summary.csv   # Controlled-benchmark arm means
├── models/
│   ├── congestion_forecast.npz   # Synthetic model weights
│   └── congestion_forecast.onnx  # Exported congestion forecaster
├── simulation/
│   ├── analytics.py              # Historical KPI CSV logger
│   ├── carrier_bonding.py        # Byte allocation over available media
│   ├── cdn.py                    # Demand learning and regional caches
│   ├── channels.py               # Heterogeneous link definitions
│   ├── congestion.py             # Per-link AIMD congestion control
│   ├── continuity.py             # MTU adaptation and fragment reassembly
│   ├── cooperative.py            # Coordinated mesh, demand, and quantum policy
│   ├── environment.py            # Link conditions and stochastic disasters
│   ├── learning.py               # Masked tabular Q-learning
│   ├── mesh.py                   # Peer mesh and cache defenses
│   ├── mobility.py               # Handover and stable simulated IP binding
│   ├── npu_inference.py          # Optional ONNX provider inference checks
│   ├── orchestration.py          # Simulated edge scaling and AI site placement
│   ├── name_fabric.py            # Name-based forwarding, name classes and attacks
│   ├── packet_io.py              # Real UDP loopback framing and payload verification
│   ├── packet_demo.py            # Local packet transfer and optional inference CLI
│   ├── pretraining.py            # Synthetic congestion forecaster training and ONNX export
│   ├── quantum.py                # Quantum resource and qubit-frame capacity model
│   ├── link_queue.py             # Bounded FIFO drop-tail queue (validated model)
│   ├── rfmp.py                   # RFMP v0.1 Python discrete-event reference
│   ├── router.py                 # Soft path allocation
│   ├── role_fluid.py             # Role-fluid potential-field model and controllers
│   ├── dual_role.py              # Continuous alpha serve/balance model and DDoS scenario
│   ├── common_mode.py            # Flow-level isolation/multipath common-mode testbed (H16-H20)
│   ├── sdn_plane.py              # Southbound messages and SDN role-override policy
│   ├── oef_controller.py         # Fick-principle OEF controller (H5)
│   ├── mkb_controller.py         # 4D kinematic baselining controller (H6)
│   ├── guardrails.py             # P1-P5 commutation guardrails (M5)
│   ├── llm_compiler.py           # Mocked LLM Oracle + stack compiler (M5)
│   ├── energy.py                 # Stipulated energy accounting (M6)
│   ├── filters.py                # Dual-band LPF + HPF filters (M7)
│   ├── dual_band_controller.py   # Dual-band surgical/RER controller (M7)
│   ├── surgical/                 # SimPy 100-node fabric, baselines, surgical controller
│   ├── savant/                   # Compensatory hyper-specialisation (H4)
│   ├── layering/                 # Typed C/E/T/F/S codec, stacks and survival model
│   ├── security.py               # HMAC session credential model
│   ├── telemetry.py              # INT-style telemetry
│   └── trends.py                 # Velocity/acceleration forecasting
├── tools/
│   ├── benchmark_brain_inspired.py # Event-driven multipath and multicloud study
│   ├── benchmark_congestion_control.py # Reno vs MPTCP LIA vs OLIA comparison
│   ├── benchmark_fair.py         # Independent-policy (ablation) benchmark
│   ├── benchmark_role_fluid.py   # Role-fluid paradigm comparison and sweeps
│   ├── benchmark_sensitivity.py  # Paired one-factor-at-a-time sensitivity sweeps
│   ├── benchmark_name_fabric.py  # Five name-fabric experiments
│   ├── benchmark_dual_role.py    # Continuous alpha comparison, sweep and DDoS
│   ├── plot_dual_role.py         # Alpha, throughput, latency, stability, DDoS plots
│   ├── benchmark_attack_aware.py # Authenticated admission vs classifier leakage
│   ├── plot_attack_aware.py      # Legitimate delivery vs false-negative rate
│   ├── benchmark_signed_trends.py # Signed vs positive trend on a shaped flood
│   ├── plot_signed_trends.py     # Alpha and decay-delivery plots
│   ├── benchmark_sdn.py          # SDN role-override comparison
│   ├── plot_sdn.py               # Delivery-by-target and steady-state plots
│   ├── benchmark_vision.py       # CDN, handover, and backhaul policy studies
│   ├── benchmark_common_mode.py  # H16-H20 isolation/multipath paired-seed run
│   ├── benchmark_surgical.py     # 840-run surgical kinematic benchmark
│   ├── plot_surgical.py          # Surgical H1-H4 figures
│   ├── plot_fabric.py            # Role-fluid kinematic fabric figures
│   ├── plot_ip46.py              # IPv4 vs IPv6 overhead figures
│   └── validation_io.py          # Normalize and compare simulator/testbed results
├── validation/
│   ├── ns3/
│   │   ├── README.md             # ns-3 build and run instructions
│   │   ├── rfmp-role-transition.cc # RFMP role-transition reference
│   │   ├── s1-multipath-handover.cc # ns-3 reference implementation
│   │   ├── role-fluid-fabric.cc  # Role-fluid kinematic fabric reference
│   │   ├── ip46-fabric.cc        # IPv4/IPv6 agnostic-service reference
│   │   ├── run-rfmp.sh           # Build and run the RFMP reference
│   │   ├── run-s1.sh             # Build and run the S1 reference
│   │   ├── run-fabric.sh         # Build and run the kinematic fabric
│   │   ├── run-ip46.sh           # Build and run the IP4/IP6 reference
│   │   └── s1_mapping.json       # Metric mapping for validation_io
│   ├── rfmp/rt1_mapping.json     # RT1 metric mapping for validation_io
│   ├── run_rfmp_experiment.py    # RFMP comparison report
│   ├── run_s1_experiment.py      # Python side + paired comparison report
│   ├── layering/                 # Layering runners, classifier and committed CSVs
│   ├── linux_layering/           # Two-netns TUN relay and tc-netem harness
│   ├── real_stack/               # P8-P12 harness (namespaces, capture, gates, verdict CSV)
│   ├── round2/                   # P13-P16 harness (ECN mangler, ESP-in-UDP, depth gates)
│   └── scenario_s1.py            # Shared scenario spec and Python models
├── tests/
│   ├── test_backhaul_sim.py
│   ├── test_brain_inspired_benchmark.py
│   ├── test_cloud_orchestration.py
│   ├── test_congestion_control.py
│   ├── test_continuity.py
│   ├── test_fair_benchmark.py
│   ├── test_link_queue.py
│   ├── test_mesh.py
│   ├── test_name_fabric.py
│   ├── test_packet_io.py
│   ├── test_protocol_models.py
│   ├── test_quantum_backhaul.py
│   ├── test_rfmp.py
│   ├── test_role_fluid.py
│   ├── test_dual_role.py
│   ├── test_common_mode.py
│   ├── test_sdn_plane.py
│   ├── test_layering_codec.py
│   ├── test_layering_linux.py
│   ├── test_layering_properties.py
│   ├── test_layering_report.py
│   ├── test_layering_scenarios.py
│   ├── test_layering_simpy.py
│   ├── test_validation_workflow.py
│   ├── test_surgical.py
│   ├── test_m3_baselines.py
│   ├── test_oef_mkb.py
│   ├── test_m4_controllers.py
│   ├── test_savant.py
│   ├── test_layering_aes.py
│   ├── test_m5.py
│   ├── test_energy.py
│   ├── test_m7_filters.py
│   ├── test_real_stack.py
│   ├── test_round2.py
│   └── test_vision_benchmark.py
├── CITATION.cff                  # Citation metadata (CFF 1.2.0)
├── GOAL.md                       # Current testbed goal and milestone status
├── REPLICATION.md                # How to replicate and report results
├── run_m3_experiments.py         # M3 paired-seed runner -> results/m3/
├── run_m4_experiments.py         # M4-Execution OEF/MKB benchmark -> results/m4/
├── run_m5_experiments.py         # M5 Cognitive Stack Compiler benchmark -> results/m5/
├── run_m6_experiments.py         # M6 energy-aware evaluation -> results/m6/
├── run_m7_experiments.py         # M7 dual-band filtering -> results/m7/
├── results/
│   ├── m3/                       # 30-seed M3 CSVs, summary and PNG
│   ├── m4/                       # M4 benchmark outputs
│   │   ├── final_benchmark_raw.csv
│   │   ├── starvation_sweep_raw.csv
│   │   ├── m4_summary.md
│   │   ├── oef_vs_goodput.png
│   │   ├── peak_burst_cap.png
│   │   └── oef_starvation.png
│   ├── m5/                       # M5 CSVs, summary and PNGs
│   ├── m6/                       # M6 CSVs, summary and PNGs
│   ├── m7/                       # M7 CSVs, summary and PNGs
│   └── m4_summary.md             # M4 summary copy at results root
├── Ni10.pdf
├── LICENSE
├── CONTRIBUTING.md
├── Dockerfile
├── docker-compose.yml
├── main.py
├── pyproject.toml
├── requirements.txt
├── .gitattributes
└── .gitignore
```

## Installation

```bash
git clone https://github.com/mixic/7g-backhaul-simulation.git
cd 7g-backhaul-simulation
pip install -r requirements.txt
```

## Execution

Install dependencies and run the combined continuity, cache-scaling, and environment simulation:

```bash
pip install -r requirements.txt
python main.py
```

The output includes a byte-stream transfer across media, CDN cache decisions, demand rate and acceleration, simulated edge scaling and AI datacenter placement, an active-active peer-mesh routing/cache example, and a live transport telemetry table. Dashboard PNGs are written to `figures/`.
Historical network and transfer metrics are appended to `output/network_history.csv`.

The Kubernetes and multicloud features are simulation models, not deployment
adapters. See [docs/multicloud-kubernetes.md](docs/multicloud-kubernetes.md)
for the modeled policies, cost assumptions, and integration boundaries.
The mesh routing and cache security abstractions are described in
[docs/peer-mesh.md](docs/peer-mesh.md).
The quantum-assisted architecture and classical/quantum MTU distinction are
described in [docs/quantum-cooperative-backhaul.md](docs/quantum-cooperative-backhaul.md).
The loopback packet test and optional ONNX inference prerequisites and limits are
documented in [docs/real-packet-and-npu.md](docs/real-packet-and-npu.md).
The long-horizon planetary backhaul and orbital AI edge vision is presented in
[docs/7g-backhaul-vision-paper.md](docs/7g-backhaul-vision-paper.md).
The paper proposes a typed temporal topology model to coordinate across
standardized OSI/protocol layers, while retaining existing packet
encapsulation and defining testable hypotheses for predictability, security,
and interoperability.
Download the typeset [paper PDF](docs/7g-backhaul-vision-paper.pdf) or use the
[LaTeX source](docs/7g-backhaul-vision-paper.tex).
The paper now includes a chapter on AI- and NPU-assisted TCP transport
optimization, distinguishing router packet-processing hardware from neural
inference hardware and documenting congestion-control and deployment limits.
Its related-work section cites closely matching heterogeneous-MPTCP, video
scheduling, reinforcement-learning, and real-time multipath-media studies;
it treats them as component precedents, not proof that the full proposed
network/content/cloud combination is novel.

The paper's synthetic policy comparison can be regenerated with:

```powershell
py tools\benchmark_vision.py --output-dir figures --replicates 30 --seed 2026
```

This writes the summary CSV and comparison plots into `figures/`. The plot
labels distinguish a single-path reference, a reactive multipath baseline
(6G-oriented), and the proposed predictive-cooperative policy. These are
experiment-specific simulated policies, not 5G/6G/7G standards
implementations or measurements of deployed networks.

> **Superseded comparison.** This benchmark shares one allocation function
> between the reactive and predictive multipath policies and gives the
> "proposed" arm different cache gains, so its goodput differences cannot be
> attributed to prediction. It is kept for continuity of the paper's earlier
> figures only. The controlled replacement is `tools/benchmark_fair.py`,
> which gives every arm its own allocator instance, holds cache gains constant
> inside each comparison, and ablates pressure prediction against cache
> prediction over 30 paired seeds.

The controlled benchmark is run with:

```powershell
py tools\benchmark_fair.py --output-dir figures --replicates 30 --seed 2026
```

Its conclusion is that pressure prediction does not improve delivered goodput
(it slightly reduces it); the measured gains come from predictive cache
scaling. The published results are committed as
`figures/vision_fair_summary.csv` and `figures/vision_fair_paired.csv`, and the
per-seed data is regenerated by the command above. Methodology, the side-by-side
architecture comparison, results, figures, and limitations are documented in
the paper.
The same command also generates a public-safety handover study comparing
single-path switching, reactive multipath, predictive overflow multipath, and
predictive multipath with selective media assist. Its real-time multimedia
KPIs include on-time video-frame and audio-packet delivery, frame delay, audio
delay variation, total video stall, longest freeze, explicit handover
interruption, duplicate-packet ratio, and mean duplicated-media payload rate.
The media-assist overhead is reported both as duplicate packets relative to
original packets and as Mbps of duplicated payload; the packet ratio is not a
capacity percentage. Results are in
`figures/public_safety_benchmark_summary.csv` and
`figures/public_safety_multimedia_qos.png`.

The separate cooperative path/cloud failure study can be run with:

```powershell
py tools\benchmark_brain_inspired.py --output-dir figures --replicates 20 --seed 2026
```

This SimPy event-driven abstraction queues individual real-time media packets
on finite-buffer path servers, serializes them at modeled link rates, applies
path propagation delay/jitter/loss, and reconstructs each video frame from
four required segments against a 150 ms deadline. Audio packets have a 50 ms
deadline. Aggregate bulk demand remains a per-second fluid load used to
estimate cross-traffic pressure and service capacity; bulk packets are not
simulated individually. The cloud model includes region health and replica
startup delays, but does not run Kubernetes or a cloud provider.

The six matched policy arms separate reactive routing, predictive path
activation, cloud pre-warming, and selective media duplication. Three paired
scenario profiles cover nominal load, peak demand, and correlated terrestrial
outage with slower setup/startup. Output CSV rows contain means, marginal
intervals, and paired differences from the reactive baseline; generated plots
are `figures/brain_inspired_cooperative_benchmark.png` and
`figures/brain_inspired_cooperative_resources.png`, plus
`figures/brain_inspired_cooperative_effects.png` with paired effect intervals,
`figures/brain_inspired_cooperative_timeseries.png` with paired-seed
load/capacity and frame-QoS timelines around injected faults. These are still synthetic
simulation results, not trained distributed AI, a measured 6G baseline, or
evidence of deployed-network superiority. The zero-recovery points are
explicitly marked; they mean the modeled QoS target was already met at the
failure instant. Capacity-time and duplicate payload are resource costs, not
benefits by themselves.

The simulator can replay a measured, one-second demand and path-telemetry
trace from a CSV with exactly 240 samples for each configured path. Required
columns are `second,critical_mbps,bulk_mbps,path,capacity_mbps,delay_ms,loss_probability`.
Each second must have one row for `fiber`, `cellular`, `microwave`, and
`satellite`; traffic values must agree across the four rows. Rates and
capacities are Mbps, delay is milliseconds, and loss is a probability from
0 to 1. This replays sampled demand, capacity, delay, and loss, but still
applies the benchmark's configured outage schedule, synthetic queue/jitter
model, cloud behavior, and media workload. It is not packet-for-packet trace
replay or a measured testbed emulation.

```powershell
py tools\benchmark_brain_inspired.py --measured-trace data\measured_network.csv --output-dir figures\trace_run --replicates 20 --seed 2026
```

Every benchmark run also writes `brain_inspired_cooperative_replicates.csv`
with paired-seed, run-level metrics. Explore one-factor-at-a-time sensitivity
to demand, link capacity/delay/loss, setup/startup delay, and forecast horizon:

```powershell
py tools\benchmark_sensitivity.py --scenario nominal --parameter path_capacity_scale --replicates 20 --seed 2026 --output figures\sensitivity.csv
```

The sensitivity CSV reports per-case means and normal-approximation 95%
intervals plus paired deltas against each parameter's default setting. It
does not quantify uncertainty in the model form and is not a substitute for
global sensitivity analysis. Expand `--scenario` and `--parameter` to cover
additional conditions; runtime grows with the number of cases and replicates.

### ns-3 cross-validation experiment (scenario S1)

The first external cross-check is implemented end to end: the same
two-path handover scenario is modelled in this repository and in ns-3.49, and
the metrics are compared seed by seed. Results and interpretation are in
[docs/external-validation.md](docs/external-validation.md). To reproduce:

```bash
# Reference implementation (Linux or WSL with a C++17 toolchain and ns-3.49)
NS3_DIR=~/ns-3-dev SEEDS=8 ./validation/ns3/run-s1.sh

# Python models, normalization and the paired comparison report
py -3 -m validation.run_s1_experiment \
    --ns3-csv output/validation/ns3_s1.csv \
    --seeds 1 2 3 4 5 6 7 8 \
    --output-dir output/validation
```

The experiment is small on purpose: a fixed-rate UDP stream over two paths
(20 Mbit/s / 5 ms and 8 Mbit/s / 25 ms), a 100-packet FIFO buffer per path, and
a four-second outage of the primary path. Both implementations use the same
smooth weighted round-robin rule, so packet-to-path assignment must match
exactly — a check that would fail on any divergence in scheduling or handover
logic. Replicate-level results are committed as
`figures/ns3_s1_replicates.csv`, `figures/s1_python_replicates.csv` and
`figures/s1_ns3_comparison.csv`.

For comparison with ns-3, OMNeT++/INET, Linux MPTCP, or an authorized
testbed, normalize run-level metrics to the same units and align scenario,
policy, and seed. Export simulator replicates, then normalize external
measurements with a JSON mapping:

```powershell
py -m tools.validation_io export-simulation --input figures\brain_inspired_cooperative_replicates.csv --output figures\python_normalized.csv
py -m tools.validation_io normalize-external --input results\external_runs.csv --mapping results\mapping.json --source ns3 --output figures\ns3_normalized.csv
py -m tools.validation_io compare --left figures\python_normalized.csv --right figures\ns3_normalized.csv --output figures\crosscheck.csv
```

The mapping JSON names the external CSV columns for `scenario`, `policy`,
and `seed`; `metrics` maps canonical metric names to `{ "column": "...",
"unit": "..." }`. Optional `policy_values` maps external policy labels to
the corresponding simulator label. The comparison only includes matched
scenario/policy/seed/metric tuples, requires at least two matched seed pairs,
reports unmatched rows, and rejects unit mismatches. MPTCP
congestion controls such as LIA and OLIA must be exercised by an actual
MPTCP-capable implementation or simulator module; the current media-queue
abstraction does not implement TCP congestion windows, ACK behavior, or
MPTCP schedulers.

Example `mapping.json` for an external run that implements the same reactive
policy:

```json
{
  "scenario": "scenario_name",
  "policy": "policy_name",
  "seed": "run_id",
  "metrics": {
    "video_frames_on_time_percent": {
      "column": "video_ontime_percent",
      "unit": "percent"
    },
    "p95_video_frame_delay_ms": {
      "column": "p95_frame_delay_ms",
      "unit": "ms"
    }
  }
}
```

Only map policy labels when they represent the same policy. To compare LIA
with OLIA, compare the separate externally normalized policy records directly:

```powershell
py -m tools.validation_io compare --left results\lia_normalized.csv --right results\olia_normalized.csv --left-policy LIA --right-policy OLIA --output results\lia_vs_olia.csv
```

Do not relabel either algorithm as the Python reactive policy.

For testbed runs, record the same scenario and policy identifiers, random
seed or run identifier, KPI definitions, and units. Preserve raw timestamped
measurements separately; summarize repeat-level values into the mapped
external CSV before normalization. The adapters enable analysis, but do not
configure routers, launch external simulators, or provide a live testbed.

The default 20-seed results attribute most nominal video-QoS improvement to
prepared cloud capacity: prepared-cloud-only gains 8.24 percentage points in
video on-time delivery over the reactive baseline, while predictive paths
alone gain 0.13 points. In the modeled correlated outage, prepared cloud
improves video on-time delivery from 87.70% to 98.00%; selective duplication
in the full cooperative arm reduces p95 delay among reconstructed frames
from about 129 ms to 33 ms at 5.52% duplicate-payload overhead. These effects
are conditional on the synthetic model and do not establish that the overall
design outperforms real 6G or any deployed network.

To rebuild the paper from the Markdown source with Pandoc and MiKTeX, run these
commands from the repository root in PowerShell:

```powershell
pandoc --from=markdown+tex_math_single_backslash --standalone --table-of-contents --toc-depth=3 --shift-heading-level-by=-1 --metadata lang=en-US --variable documentclass=article --variable fontsize=11pt --variable geometry:margin=1in --variable linestretch=1.15 --variable colorlinks=true --variable linkcolor=blue --variable urlcolor=blue --include-in-header=docs\7g-backhaul-author.tex --output docs\7g-backhaul-vision-paper.tex docs\7g-backhaul-vision-paper.md
pdflatex --enable-installer --interaction=nonstopmode --halt-on-error --output-directory=docs docs\7g-backhaul-vision-paper.tex
pdflatex --enable-installer --interaction=nonstopmode --halt-on-error --output-directory=docs docs\7g-backhaul-vision-paper.tex
```

Run the local UDP packet demonstration independently of the simulation:

```bash
python -m simulation.packet_demo --payload-size 64000 --max-datagram-bytes 1200
```

An optional hardware-provider inference run requires a compatible ONNX model,
the vendor runtime, and an available NPU. A small congestion forecasting model
can be pretrained from synthetic telemetry with the optional ONNX exporter; it
must be calibrated using measured data before operational use. See the linked
guide for instructions and limitations.

## Key performance indicators

- **Session continuity:** successful byte-stream reconstructions / completed transfer attempts
- **Goodput:** application payload bits delivered per simulated elapsed time
- **Retry rate:** fallback or retransmission attempts per delivered fragment
- **Cache hit ratio:** cache hits / requests observed
- **Per-link state:** routing allocation, load, pressure, MTU, estimated loss, and latency

CSV fields, units, and suggested GitHub discovery topics are described in [docs/discoverability.md](docs/discoverability.md).

## Demand acceleration model

For a sampled metric `x`, the estimator computes:

```text
velocity      v = (x[t] - x[t-1]) / Δt
acceleration  a = (x[t] - 2*x[t-1] + x[t-2]) / Δt²
forecast      x[t+H] = x[t] + v*H + 0.5*a*H²
```

The generic estimator can be used for request rate, throughput, or latency. Cache scale-up currently uses the forecasted recent request rate. Positive throughput growth could inform capacity pre-provisioning; increasing latency velocity/acceleration could become an early route-shift signal. The current demo does not yet feed those two metrics into routing decisions.

## Thesis connection

The design builds on the thesis's self-scalable CDN direction: observe regional request demand, identify popular content, route requests to regional surrogates, and grow cache capacity as demand changes. See the [architecture note](docs/architecture.md) for the model, assumptions, and limitations.

## Hybrid GPU / ns-3 pre-flight harness

The reproducible multi-tier evaluation harness is in
[`scenario_schema.yaml`](scenario_schema.yaml),
[`gpu_sweep_runner.py`](gpu_sweep_runner.py),
[`ns3_calibration_report.md`](ns3_calibration_report.md) and
[`parity_audit_summary.md`](parity_audit_summary.md). It freezes the seed,
TOST-margin, topology and energy/state-price ledger before execution. Tier 1
runs CuPy bootstrap ensembles on the NVIDIA GPU; Tier 2 runs an 8-process
ns-3.49 S1 packet calibration on the same 30-seed ledger; Tier 3 (Sionna) is
recorded as unavailable rather than simulated; Tier 4 audits the committed
Linux-namespace wire/middlebox evidence. The GPU tier is an empirical
bootstrap over frozen per-seed outcomes, not a replacement packet simulator.

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements-hybrid.txt
.venv\Scripts\python.exe gpu_sweep_runner.py
```

The ns-3 worker-pool command and the reproduced Tier 1/Tier 2 delta table are
in [`ns3_calibration_report.md`](ns3_calibration_report.md).

## Run tests

```bash
python -m unittest discover -s tests -v
```

## Contribution guide

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Bug report template](.github/ISSUE_TEMPLATE/bug_report.md)
- [CI workflow](.github/workflows/ci.yml)
- [Suggested GitHub topics and KPI definitions](docs/discoverability.md)

## License

This project is licensed under the GNU General Public License v3.0 or later. See [LICENSE](LICENSE).
