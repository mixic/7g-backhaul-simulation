# CRMR V2 amendment and exploratory results

**Status: exploratory and post hoc.** This document records the analyses added
after the review of the submitted CRMR paper. It is not a time-stamped
pre-registration. Single-seed probes were used to debug the new code before the
full runs. The original protocol in `crmr-predictions.md`, its seeds
2030--2059, its default gains (zeta = 1, omega = 3) and its H15 verdict are
unchanged. No V2 result enters that verdict.

Reproduce the V2 tables with the `.venv` Python (or any environment created
from `requirements.txt`):

```powershell
.venv\Scripts\python.exe tools\benchmark_crmr.py --output-dir output\v1-repro
.venv\Scripts\python.exe tools\benchmark_crmr_partitions.py --output-dir figures --workers 10
.venv\Scripts\python.exe tools\benchmark_crmr_energy.py --output-dir figures
.venv\Scripts\python.exe tools\benchmark_crmr_pareto.py --output-dir figures --workers 10
.venv\Scripts\python.exe tools\benchmark_crmr_adversarial.py --output-dir figures --workers 10
.venv\Scripts\python.exe tools\benchmark_crmr_packet.py --output-dir figures --workers 10
```

`benchmark_crmr.py` stays on the V1 ripser path deliberately. The quality
benchmark runs seeds in parallel and therefore does not use its wall-clock
timing. Energy is measured separately and sequentially by
`benchmark_crmr_energy.py` on 92 actual phase-active clouds (7 interleaved
repeats each) at the stipulated 15 W CPU power.

## 1. H0 is single linkage: equivalence, baselines and energy

### Correction to Eq. (3): there is no sigmoid steepness s

The submitted Eq. (3) wrote a logistic target
`theta* = (pi/2) sigma((A-A0)/s)`. That equation is not what generated the
numbers. The frozen code in `simulation/crmr.py:phase_target` and the frozen
prediction document both use a clipped-linear target:

```
theta* = (pi/2) * clip((A - 0.20) / (0.80 - 0.20), 0, 1)
```

No parameter `s` exists in the code or pre-registration; the slope between the
thresholds is `(pi/2)/(0.80-0.20) = 2.618 rad` per unit anomaly. V2 corrects
the equation and Table 1 rather than inventing a value for `s`.

### Mathematical and empirical equivalence

At a single scale epsilon, the H0 part of a Vietoris--Rips filtration is the
connected-component partition of the graph joining pairs at distance at most
epsilon; it is the single-linkage partition at that threshold. The full
filtration is only needed to ask about H1.

The V2 runtime `simulation.crmr.compute_phase_manifold` therefore defaults to
`method="h0"`: pairwise distances -> threshold graph -> vectorised union--find.
The submitted path is retained as `method="ripser"` for the offline H1 audit
and for exact V1 reproduction.

All 30 evaluation seeds, both regimes, every phase-active manifold call:

| Regime | Seeds | Phase-active ticks (theta > 0.05) | Manifold epochs | Identical label vectors | H1 nonzero |
|---|---:|---:|---:|---:|---:|
| flapping | 30 | 9,786 | 542 | 542 / 542 | 0 |
| sustained | 30 | 6,914 | 409 | 409 / 409 | 0 |

Raw per-epoch rows are in `figures/crmr_v2_partition_audit.csv`; the summary is
`figures/crmr_v2_equivalence.csv`. The old submitted count of 7,289
"phase-active epochs" is not reproduced by this audit; the correct counts are
the 951 phase-active manifold epochs and 16,700 active control ticks above.

### Downstream clustering baselines (CRMR arm, 30 paired seeds)

All methods run inside the same CRMR loop with the same phase controller,
centroids construction, anomaly monitor and routing rule.
DBSCAN uses the same `eps = epsilon(theta)`; minPts = 1 is exactly connected
components, while minPts = 4 is a different density rule. DBSCAN noise points
become singleton components so every flow still has a routing decision.
k-means receives the generous oracle `k = beta_0` of the H0 partition.

| Method | CDR sustained (%) | CDR flapping (%) | Peak churn (both) | Energy sustained (J/run) | Energy flapping (J/run) |
|---|---:|---:|---:|---:|---:|
| H0 union--find (V2 runtime) | 97.242 +/- 0.312 | 86.789 +/- 0.478 | 0.157 | 0.0997 | 0.1310 |
| ripser H0+H1 (V1) | 97.242 +/- 0.312 | 86.789 +/- 0.478 | 0.157 | 3.2973 | 4.3317 |
| DBSCAN minPts=1 | 97.242 +/- 0.312 | 86.789 +/- 0.478 | 0.157 | 0.1284 | 0.1739 |
| DBSCAN minPts=4 | 97.359 +/- 0.242 | 86.885 +/- 0.518 | 0.157 | 0.1129 | 0.1532 |
| k-means, k = beta_0 | 97.228 +/- 0.315 | 86.627 +/- 0.484 | 0.157 | 4.2857 | 5.5929 |

The three single-linkage-equivalent rows are identical in every reported
performance metric. Paired CDR differences from H0 union--find:

- DBSCAN minPts=4: sustained `+0.118 +/- 0.157` points, flapping
  `+0.097 +/- 0.188`.
- k-means: sustained `-0.014 +/- 0.016`, flapping `-0.162 +/- 0.196`.

None is a material gain; the oracle-k k-means is not even an independent
selector. The evidence does not show that the TDA framing adds operational
value beyond single linkage. The honest description is distance-threshold
single linkage driven by a continuous metric phase, with persistent homology
retained only as an offline negative H1 check.

Energy falls 33 x: the V2 sequential microbenchmark measures 0.483 ms/call
for union--find versus 15.984 ms/call for ripser (flapping clouds), and
0.487 versus 16.124 ms/call (sustained). Multiplying by measured calls per run
(18.067 flapping, 13.633 sustained) and 15 W gives the per-run values above.
This is a CPU-time energy estimate, not a power-meter measurement. The offline
H1 audit is still a real ripser cost but is not charged to the per-decision
online loop. Files: `crmr_v2_partition_summary.csv`,
`crmr_v2_partition_per_seed.csv`, `crmr_v2_energy_summary.csv`,
`crmr_v2_energy_per_cloud.csv`, `crmr_v2_partition_energy.pdf`.

## 2. Exploratory omega / zeta Pareto frontier

Requested sweep: omega in {1, 3, 6, 10} rad/s at zeta = 1. We also ran
zeta in {0.5, 1, 2} crossed with those omegas: 12 cells, the frozen 30
evaluation seeds, 3 s flapping regime, 360 runs. Bootstrap 95% CIs are over
seeds; non-dominated is descriptive (higher CDR, lower peak churn).

| zeta | omega | CDR (%) [95% CI] | peak churn [95% CI] | non-dominated |
|---:|---:|---|---:|:---:|
| 0.5 | 1 | 85.92 [85.42, 86.44] | 0.0880 [0.0864, 0.0912] | |
| 0.5 | 3 | 85.77 [85.07, 86.46] | 0.3641 [0.2923, 0.4489] | |
| 0.5 | 6 | 86.93 [85.84, 88.06] | 0.6279 [0.5788, 0.6822] | |
| 0.5 | 10 | 87.35 [86.20, 88.50] | 1.0000 | |
| 1.0 | 1 | 89.65 [89.23, 90.09] | 0.0521 [0.0514, 0.0532] | yes |
| 1.0 | 3 | 86.79 [86.35, 87.28] | 0.1570 | frozen V1 default |
| 1.0 | 6 | 87.39 [86.55, 88.22] | 0.4228 [0.3636, 0.4926] | |
| 1.0 | 10 | 87.39 [86.31, 88.55] | 1.0000 | |
| 2.0 | 1 | 89.64 [89.17, 90.08] | 0.0241 [0.0240, 0.0244] | yes |
| 2.0 | 3 | 89.79 [89.19, 90.44] | 0.0834 [0.0814, 0.0854] | yes |
| 2.0 | 6 | 85.01 [83.72, 86.50] | 0.9667 [0.9519, 0.9804] | |
| 2.0 | 10 | 87.05 [85.80, 88.37] | 1.0000 | |

Findings: at zeta = 1, raising omega from 3 to 10 recovers only 0.60 CDR
points while peak churn rises from 0.157 to 1.000 (equal to DDMR). A faster
rotation therefore does not rescue the flapping loss; it erases the smoothing.
The frozen default is not Pareto-optimal in this grid. The non-dominated
cells are (1,1), (2,1) and (2,3). The last is 3.00 CDR points above the frozen
default while roughly halving peak churn (0.0834 versus0.157), still 8.19
points below DDMR. This is a post-hoc lead for a fresh confirmatory hold-out,
not a new default. `zeta=2, omega=6` is especially poor (TV churn 91.0), so
"more damping" is not a blanket rule.

Files: `crmr_v2_pareto_per_seed.csv`, `crmr_v2_pareto_summary.csv`,
`crmr_v2_pareto.pdf`.

## 3. Adversarial robustness: the security boundary is real

All four variants keep the total offered attack rate at 500/s, the same
physical bot access nodes, topology, capacity, control law and 30 paired
evaluation seeds:

| Model | Per-flow setup |
|---|---|
| default (V1) | 20 bot flows, 25/s each, jitter 10 + Exp(mean 30 ms) |
| jitter mimic | 20 bot flows, 25/s each, legitimate Exp(mean 2 ms) jitter |
| low-rate distributed | 1,000 virtual bot flows, 0.5/s average each, V1 jitter |
| joint mimic | 1,000 virtual flows, 0.5/s average, legitimate jitter |

TPR is the fraction of attack requests in attack windows nearest to a
flagged attack component while the phase is active; FPR is the same for
legitimate requests (the router's actual rule, not a new trained classifier).

| Adversary | CRMR CDR sustained / flapping (%) | CRMR TPR s / f | CRMR FPR s / f | DDMR CDR s / f (%) |
|---|---|---:|---:|---:|
| default | 97.24 / 86.79 | 0.8657 / 0.3501 | 0.00176 / 0.00074 | 99.68 / 97.98 |
| jitter mimic | 75.33 / 77.89 | 0 / 0 | 0 / 0 | 73.95 / 74.20 |
| low-rate distributed | 75.58 / 77.87 | 0.00017 / 0.00015 | 0.00041 / 0.00011 | 74.44 / 73.94 |
| joint mimic | 75.55 / 77.86 | 0 / 0 | 0 / 0 | 73.72 / 73.91 |

Static CDR is 73.82/73.93 for the default and jitter-mimic streams and
73.71/73.63 for low-rate/joint streams. The negative result is central:
legitimate-like jitter defeats the jitter condition; thousand-flow low-rate bots
keep per-flow rate below the anomaly floor; joint mimic defeats both. The
phase still rotates on aggregate load, but without an attack component to hold
on primary it redistributes attack traffic as well. CRMR's gain over static
falls from 23.4/12.9 points to at most 4.3 points, and TPR to zero or 0.0002.
The valid security claim is only the specified high-rate/high-jitter adversary.
Adaptive adversaries were not evaluated.

Files: `crmr_v2_adversarial_summary.csv`,
`crmr_v2_adversarial_per_seed.csv`, `crmr_v2_adversarial.pdf`.

## 4. Packet-level model: finite PIT, lifetime, queues and aggregation

This is a SimPy discrete-event packet model on a smaller logical topology, not
ns-3/ndnSIM. 24 nodes: 16 legitimate access nodes + 4 bot access nodes, a
gateway, one primary + two replicas. 400 virtual legitimate flows (200/s
total) and 20 bot flows (500/s) share one attacked block/name prefix.
The gateway has one shared finite PIT, default 256 entries (sensitivity
64/128/256/512), Interest lifetime 1 s. Each instance has a bounded 128-Interest
FIFO and deterministic 5 ms service (200/s). The control loop, telemetry and
routing are the frozen CRMR/DDMR ones; CRMR uses the V2 H0 kernel. Ten
independent RNG runs per arm and regime (seeds 2030--2039).

Main results (mean):

| Regime | Arm | CDR (%) | p95 (ms) | Peak churn |
|---|---|---:|---:|---:|
| sustained | static | 29.08 | 639.9 | 0 |
| sustained | DDMR | 99.65 | 42.4 | 1.000 |
| sustained | CRMR | 96.90 | 535.2 | 0.157 |
| flapping | static | 30.05 | 639.9 | 0 |
| flapping | DDMR | 99.55 | 170.9 | 1.000 |
| flapping | CRMR | 85.78 | 637.6 | 0.157 |

At PIT capacity 256 the delivery ordering and the smooth-vs-discrete
flapping exchange reproduce the fluid result. The absolute levels are not
one-to-one: the packet topology has only one attacked block, so static is near
the fluid attacked-prefix floor rather than the 20-block overall CDR. The
fluid claim of unchanged p95 latency does not survive: packet CRMR pays a large
legitimate tail while the phase ramp queues Interests behind the attack.
Smoothing control churn does not smooth packet latency.

Flapping CDR versus PIT capacity (CRMR / DDMR / static):

| PIT entries | CRMR | DDMR | static |
|---:|---:|---:|---:|
| 64 | 58.23 | 42.17 | 29.77 |
| 128 | 68.76 | 45.63 | 30.05 |
| 256 | 85.78 | 99.55 | 30.05 |
| 512 | 87.59 | 99.55 | 30.05 |

PIT exhaustion below 256 entries hurts both controllers; the ranking can
reverse, so the smooth controller is not robust to a starved PIT. Interest
aggregation is protective: when all attack Interests share one name, about
5.4k--7.5k aggregation hits per run occur, static CDR rises to ~99%, and all
arms deliver ~100%. The main scenario therefore uses unique, non-aggregatable
attack names. A real ndnSIM/ns-3 study with content-store and retransmission
behaviour remains open.

Files: `crmr_v2_packet_summary.csv`, `crmr_v2_packet_per_seed.csv`,
`crmr_v2_packet_capacity_summary.csv`,
`crmr_v2_packet_capacity_per_seed.csv`,
`crmr_v2_packet_aggregation_summary.csv`,
`crmr_v2_packet_aggregation_per_seed.csv`, `crmr_v2_packet.pdf`.

## 5. Scope of V2

No V1 number, verdict, seed or default was changed. The confirmatory result
stands as submitted. V2 adds a corrected equation, an equivalent and much
cheaper implementation, a negative clustering-value result, a measured
gain frontier, a negative stealth-robustness result, and a qualified
packet-level check. It does not provide an ndnSIM result, an adaptive-attacker
analysis, or a new confirmatory default.
