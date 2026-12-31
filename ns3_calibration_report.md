# Hybrid GPU / ns-3 calibration report

## Run identity

| Item | Value |
|---|---|
| Frozen configuration | [`scenario_schema.yaml`](scenario_schema.yaml) |
| Schema file SHA-256 | `7e58f334aedce02c5ac2f8ad5563e62a0d7a72c7f3916878123c548c00d62207` |
| Canonical config hash | `b0486e154f662bbb2d66bde29879b12de8d6743dcdb55b6c33d911507b29bb19` |
| GPU tier | NVIDIA GeForce RTX 5060, 7.9 GiB, CuPy 14.3.0 |
| GPU ensemble | 50,000 bootstrap draws per test, 19 tests, 950,000 draws; 2.73 s for the bootstrap loops |
| Packet tier | ns-3.49, WSL2 Ubuntu 26.04, Linux 6.18.58.1-microsoft-standard-WSL2 |
| ns-3 worker pool | 8 concurrent processes, 60 S1 runs (30 seeds × 2 scenarios) |
| Seeds | Tier 1 and Tier 2 both use seeds `1..30` for S1; the trilogy studies use their committed ledgers |
| Frozen input hashes | Verified before execution against the 13 hashes in `scenario_schema.yaml` |
| Primary summary table | [`raw_results.parquet`](raw_results.parquet) |
| Raw GPU draws | [`results/hybrid/gpu_bootstrap_draws.parquet`](results/hybrid/gpu_bootstrap_draws.parquet) |
| S1 raw evidence | [`results/hybrid/ns3_s1.csv`](results/hybrid/ns3_s1.csv), [`results/hybrid/ns3_s1_timing.csv`](results/hybrid/ns3_s1_timing.csv), two Python policy CSVs |

The GPU tier is an **empirical bootstrap and break-even sweep over frozen
per-seed outcomes**, not a new packet simulator. The original bio-control and
CRMR measurements come from the repository's SimPy/control-plane campaigns. The
GPU tier resamples those committed per-seed records with
`cupy.random.default_rng`, computes 90%/95% bootstrap intervals, and reports
paired-t p-values with Holm adjustment within the pre-declared test families.
The ns-3 tier is the independent packet-level reference for S1. The Linux
namespace tier is audited from committed observations; it was not rerun by this
harness.

## Tier 1 versus Tier 2: S1 handover calibration

The table uses the 30 paired seeds in the frozen ledger. Deltas are
**ns-3 minus Python**; the 95% interval is the GPU bootstrap percentile
interval of the paired delta. "FIFO" is the bounded 100-packet per-path model;
"queue-free" is the repository's v0.1 transport abstraction with no queue.

| Metric | ns-3.49 | Python FIFO (v0.2) | Delta | 95% bootstrap CI | TOST margin | Holm TOST p | TOST verdict |
|---|---:|---:|---:|---:|---:|---:|---|
| Packet delivery (%) | 93.238 | 93.246 | −0.008 | [−0.021, +0.005] | ±0.5 pp | 7.0e-34 | PASS |
| p95 one-way delay (ms) | 150.150 | 147.496 | +2.654 | [+2.653, +2.654] | ±3.0 ms | 7.6e-73 | PASS |
| Goodput (Mbit/s) | 11.189 | 11.190 | −0.001 | — | not tested | — | — |

Queue-free model against the same packet reference:

| Metric | ns-3.49 | Python queue-free (v0.1) | Delta | 95% bootstrap CI | TOST margin | Holm TOST p | TOST verdict |
|---|---:|---:|---:|---:|---:|---:|---|
| Packet delivery (%) | 93.238 | 99.787 | −6.549 | [−6.562, −6.536] | ±0.5 pp | 1.0 | FAIL |
| p95 one-way delay (ms) | 150.150 | 26.228 | +123.922 | [+123.922, +123.922] | ±3.0 ms | 1.0 | FAIL |
| Goodput (Mbit/s) | 11.189 | 11.974 | −0.786 | — | not tested | — | — |

Direct queue-free minus FIFO effect in the Python model, using the same seeds:

| Metric | Queue-free − FIFO | 95% bootstrap CI | TOST margin | Holm TOST p | TOST verdict |
|---|---:|---:|---:|---:|---|
| Packet delivery (%) | +6.541 | [+6.536, +6.546] | ±0.5 pp | 1.0 | FAIL |
| p95 one-way delay (ms) | −121.268 | [−121.268, −121.268] | ±3.0 ms | 1.0 | FAIL |

The earlier 8-seed published calibration reported a +6.526 pp queue-free
delivery overstatement and a +2.654 ms FIFO p95 gap. The 30-seed run gives
+6.541 pp and +2.654 ms, so the published mechanism is reproduced rather than
merely asserted. The nominal (no-handover) scenario is 99.870% delivery in
ns-3 versus 99.863% in either Python variant.

### Interpretation and zero-unexplained-divergence check

- The queue-free model's 6.549 pp delivery excess and 123.9 ms delay
  understatement are **explained** by its absent buffer; they are not an
  unexplained Tier 1/Tier 2 disagreement.
- Adding the 100-packet bounded FIFO moves the Python model to within 0.008 pp
  of ns-3 delivery and 2.654 ms of ns-3 p95 delay. Both FIFO comparisons pass
  their pre-declared TOST margins after Holm adjustment.
- This is wired point-to-point UDP traffic. It is not a wireless
  PHY/MAC/fading validation, not TCP/MPTCP, and not a kernel forwarding-plane
  measurement.
- No Sionna/TensorFlow environment is installed and the selected scenario has
  no aerial/orbital channel; Tier 3 was not run.

## Tier 1 GPU ensemble summary

All 19 tests are in [`raw_results.parquet`](raw_results.parquet). The table
below lists the decisive rows. `p_holm` is the Holm-adjusted two-sided paired-t
p-value; `TOST p (Holm)` is the Holm-adjusted two-sided TOST p-value. The new
CRMR margins (±2 pp sustained, ±5 pp flapping) are exploratory harness margins,
not claims of prior pre-registration.

| Test | Mean | 95% bootstrap CI | p | p Holm | TOST margin | TOST p | TOST p Holm | TOST after Holm |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| Bio E1 OEF − static goodput (pp) | −1.830 | [−7.580, +3.433] | 0.5274 | 1.0 | ±2.0 pp | 0.4765 | 0.4899 | fail |
| Bio E2 4-D − 1-D peak speed (units/s) | −3.660 | [−54.90, +47.58] | 0.8912 | 1.0 | ±10% = 22.204 | 0.2450 | 0.4899 | fail |
| Bio factorial goodput interaction (pp) | −32.639 | [−37.32, −27.39] | 2.3e-13 | 2.3e-13 | — | — | — | — |
| Bio factorial false-positive edits | +175.133 | [+164.87, +185.40] | 1.7e-24 | 3.5e-24 | — | — | — | — |
| CRMR linear ramp − CRMR, sustained CDR (pp) | +1.710 | [+1.426, +2.002] | 2.5e-12 | 5.0e-12 | ±2.0 pp | 0.0304 | 0.0911 | fail |
| CRMR linear ramp − CRMR, flapping CDR (pp) | +9.760 | [+9.244, +10.219] | 1.9e-26 | 1.2e-25 | ±5.0 pp | 1.0 | 1.0 | fail |
| CRMR scalar EMA − CRMR, sustained CDR (pp) | +1.290 | [+1.001, +1.588] | 2.4e-09 | 2.4e-09 | ±2.0 pp | 3.2e-05 | 1.3e-04 | pass |
| CRMR scalar EMA − CRMR, flapping CDR (pp) | +7.874 | [+7.369, +8.316] | 3.5e-24 | 1.7e-23 | ±5.0 pp | 1.0 | 1.0 | fail |
| S1 ns-3 − Python FIFO, delivery (pp) | −0.008 | [−0.021, +0.005] | 0.2502 | 0.2502 | ±0.5 pp | 1.4e-34 | 7.0e-34 | pass |
| S1 ns-3 − Python FIFO, p95 (ms) | +2.654 | [+2.653, +2.654] | 5.8e-99 | 2.3e-98 | ±3.0 ms | 1.3e-73 | 7.6e-73 | pass |
| S1 ns-3 − Python queue-free, delivery (pp) | −6.549 | [−6.562, −6.536] | 9.2e-67 | 1.8e-66 | ±0.5 pp | 1.0 | 1.0 | fail |

The reported published p-values remain **unadjusted nominal** values. The Holm
columns are the new harness's within-family adjustments, not retroactive
corrections of the trilogy's primary tests.

### Break-even bands

The deterministic grid is [`results/hybrid/break_even_grid.csv`](results/hybrid/break_even_grid.csv);
the heatmap is [`results/hybrid/break_even_heatmap.svg`](results/hybrid/break_even_heatmap.svg).
The CSV reproduces the earlier audit's keys: with setup excluded and state
priced at zero, the all-arm `E_churn` crossover is **0.2433 J/edit** (OEF, not
the 4-D arm, is the binding competitor); the state-price crossover is
**0.9373 J per installed entry** at 5 J/edit; charging static's 1,071 J setup
once gives **1,989.0 J** versus **1,118.9 J** for OEF.

The bootstrap of the ratio-of-means `E_churn` threshold gives a mean of
0.2345 J/edit with a 95% interval of [−0.0884, +0.4778]. This interval crosses
zero because it is a small-sample ratio statistic; the grid's deterministic
0.2433 J/edit point estimate remains the value used in the paper and parity
report. The state-price bootstrap is [0.8172, 1.0445] with mean 0.9374, and
the setup-inclusive static total is [1,948.4, 2,029.4] J with mean 1,989.0 J.

## Worker-pool accounting

The per-seed GNU-time log is [`results/hybrid/ns3_s1_timing.csv`](results/hybrid/ns3_s1_timing.csv).
It contains 60 binary invocations and excludes build time. Summed per-process
wall time is 6.87 s (mean 0.1145 s), user CPU is 6.52 s (mean 0.1087 s), and
system CPU is 0.02 s (mean 0.0003 s). The pool used eight concurrent workers;
each process wrote its own CSV, and the parent assembled them only after all
workers exited.

## Reproduce

```powershell
# Windows GPU tier, from a fresh virtualenv
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements-hybrid.txt
$env:CUPY_CACHE_DIR = (Join-Path $PWD ".cache\cupy")
.venv\Scripts\python.exe gpu_sweep_runner.py
```

```bash
# Linux/WSL packet tier; run from the repository root in WSL
NS3_DIR=$HOME/ns-3-dev SEEDS=30 PARALLEL=8 \
  OUT=/mnt/c/Users/Milan/Projects/7g-backhaul-simulation/output/hybrid/ns3_s1.csv \
  bash validation/ns3/run-s1-parallel.sh
python3 -m validation.run_s1_experiment \
  --ns3-csv output/hybrid/ns3_s1.csv \
  --seeds 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24 25 26 27 28 29 30 \
  --output-dir output/hybrid
```

The Windows S1 Python model writes the same policy CSV names used by
`gpu_sweep_runner.py` when run in the project virtual environment from the
repository root. The ns-3 tree must be configured with the minimal S1 module
set documented in [`validation/ns3/README.md`](validation/ns3/README.md);
namespace execution for Tier 4 requires root and is not part of this harness.
