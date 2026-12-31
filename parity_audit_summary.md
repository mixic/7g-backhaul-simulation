# Parity audit summary — hybrid GPU / ns-3 harness

## Bottom line

The harness is executable on this host and the shared-scenario divergence is
accounted for. Tier 1 ran on the RTX 5060 with CuPy: 19 tests, 50,000 bootstrap
draws per test, 950,000 draws total. Tier 2 ran ns-3.49 on 30 paired seeds with
an 8-process worker pool: 60 S1 runs. The bounded-FIFO Python model matches
ns-3 within the frozen TOST margins after Holm adjustment (`−0.008 pp`
delivery, `+2.654 ms` p95); the queue-free model misses by `−6.549 pp` and
`+123.922 ms`, which is exactly the explained buffer effect. There is **no
unexplained divergence in the only scenario shared by Tiers 1 and 2**.

The GPU tier is an empirical bootstrap over frozen per-seed outcomes plus a
break-even grid, not a new packet simulator. Tier 3 (Sionna) is not installed
and was not run. Tier 4 is an audit of committed Linux-namespace evidence, not
a new root/kernel rerun. Those boundaries are part of the result.

## Provenance

| Item | Exact identity |
|---|---|
| Trilogy evidence commit | `8ecbdf5c04c41d74ad573e1df72bd01b41f1c5e7` |
| Trilogy release tag | `trilogy-preflight-0.3.0-r2` |
| Harness artifact commit | `fb33ca3eb1ff0920cea2bb41ad6baa86fbac2566` |
| Frozen schema | [`scenario_schema.yaml`](scenario_schema.yaml) |
| Schema file SHA-256 | `7e58f334aedce02c5ac2f8ad5563e62a0d7a72c7f3916878123c548c00d62207` |
| Canonical schema SHA-256 | `b0486e154f662bbb2d66bde29879b12de8d6743dcdb55b6c33d911507b29bb19` |
| GPU runner SHA-256 | `6ddaa5c2639f4f55976de29d23bea9085476dc037f7ddbeb394efe3deae53134` |
| GPU bootstrap draws SHA-256 | `ab34c399fc83c6e80f07872055fdbb672f2f63a6097fe173717341f3c5f3fb8b` |
| `raw_results.parquet` SHA-256 | `9fe746dd6f25cd5defb0377026f59f30fb4ef94c19d0666116f913233f590781` |

The GPU summary and seed records are in
[`raw_results.parquet`](raw_results.parquet); all 950,000 bootstrap draws are in
[`results/hybrid/gpu_bootstrap_draws.parquet`](results/hybrid/gpu_bootstrap_draws.parquet).
The run-specific device memory and bootstrap wall time are recorded in
[`results/hybrid/gpu_run_manifest.json`](results/hybrid/gpu_run_manifest.json).
The two `.parquet` files were rerun twice and retained identical SHA-256
digests; the run manifest intentionally changes with wall-time/memory conditions.

## Claim-to-evidence map

The "tier" column names the tier that produced the original claim and the tier
that re-evaluated it here. The publishable trilogy numbers retain their original
scope; the GPU rows are bootstrap uncertainty checks over their frozen seed
rows, not new physics.

| Headline or negative result | Exact value | Tier | Raw artifact and check | Caveat carried with it |
|---|---|---|---|---|
| Bio E1: static versus OEF goodput | 86.48% vs 84.65%; −1.83 pp; paired p = 0.527; 95% CI [−7.68, +4.02] pp; TOST at ±2 pp p = 0.476 (6.69 pp passing margin) | Original SimPy; Tier 1 GPU bootstrap | `results/m4/final_benchmark_raw.csv`; `results/bio-control-hardening/equivalence.csv`; `raw_results.parquet` `bio_e1_goodput` | Non-rejection, **not equivalence** at the declared ±2 pp margin. One finite-buffer SimPy model; published p-values are unadjusted nominal. |
| Bio E2: 4-D burst cap | 218.4 vs 222.0 units/s; −3.66; p = 0.891; 95% CI [−57.89, +50.57]; TOST at ±10% p = 0.245; 48.72 units/s passing margin | Original SimPy; Tier 1 GPU bootstrap | `results/m4/final_benchmark_raw.csv`; `raw_results.parquet` `bio_e2_peak_speed` | The trigger does not cap the peak; non-rejection, not equivalence. |
| Bio factorial interaction | Goodput −32.64 pp (95% CI [−37.90, −27.38]); false-positive edits +175.1 (95% CI [164.2, 186.0]) | Original SimPy; Tier 1 GPU bootstrap | `results/bio-control-hardening/factorial_interaction.csv`; `raw_results.parquet` `bio_interaction_goodput`, `bio_interaction_fp_edits` | Post hoc, 1-D limiter is the neither arm; a closed-loop statistical interaction, not two independent mechanisms. |
| Bio static energy accounting | `E_churn` all-arm break-even 0.2433 J/edit; state price 0.9373 J/entry at 5 J/edit; setup-inclusive static 1,989.0 J versus 1,118.9 J for OEF | Original negative result re-evaluated by Tier 1 grid | `results/m6/m6_exp1_raw.csv`; `results/hybrid/break_even_grid.csv`; `raw_results.parquet` `bio_e5_*` | Setup is excluded from frozen E5; state is priced at zero there. With setup charged once, E5 is false. The bootstrap ratio CI crosses zero and is retained as a caution. |
| CRMR versus non-manifold controls | CRMR 97.24/86.79% CDR; linear ramp 98.95/96.55%; scalar EMA 98.53/94.66%; realized migration 0.188/0.193 versus ramp 0.2212/0.2254 | Original 30-seed control-plane study; Tier 1 GPU bootstrap | `results/crmr-goal3/baseline_per_seed.csv`; `raw_results.parquet` `crmr_*` | CRMR has the lower realized migration peak but loses on CDR/p95/modeled CPU; the manifold is not necessary. New ±2/±5 pp TOST margins are exploratory, not published pre-registration. |
| CRMR union-find energy | 33× partitioner-kernel reduction: 3.30→0.10 J sustained; 4.33→0.13 J flapping | Original CPU microbenchmark; Tier 1 recomputation | `figures/crmr_v2_energy_per_cloud.csv`; `figures/crmr_v2_partition_per_seed.csv`; `results/crmr-goal3/energy_33x_check.csv` | Partitioner-call energy only; end-to-end modeled CPU is 0.11–0.14 J; not a power-meter measurement. |
| Layering prediction tally | 34 of 36; Brier 0.0833 and 0.0542 | Tier 4 kernel + deterministic table generator | `validation/*/results/verdicts.csv`; `calibration.md`; `docs/paper-tables/tables.md`; `python tools/make_paper_tables.py --check --stdout` | WSL2 one-kernel history, veth links, one nftables implementation; native replication subject to two compatibility addenda. |
| WireGuard and AH/NAT boundary | P10 −4/+12 B; P8a AH-through-NAT 0% with 100% no-NAT control | Tier 4 Linux namespaces (committed evidence) | `validation/real_stack/results/observations.csv`; 20 runs per case; table generator invariants | Not rerun by this harness; Linux root required. No physical NIC, IPv6, or second NAT. |
| S1 Tier 1/Tier 2 packet calibration | FIFO delta −0.008 pp delivery, +2.654 ms p95; queue-free delta −6.549 pp, +123.922 ms | Tier 2 ns-3 versus Tier 1 Python surrogate, CPU-parallel | `results/hybrid/ns3_s1.csv`; Python S1 CSVs; `results/hybrid/ns3_s1_timing.csv` | Wired point-to-point UDP; not wireless PHY/MAC, not TCP/MPTCP, not kernel forwarding. Queue-free divergence is explained by the missing buffer. |
| 7G vision §10.1 / 6.5 pp | Pressure forecasting has no goodput gain; queue-free transport overstates delivery by 6.5 pp | Companion only | `docs/7g-backhaul-vision-paper.md` at `8ecbdf5`; §10.1 and §9 | Not a trilogy result; §§16–18 are gated, fail-closed overlay experiments. |
| Common-mode corpus | 14 of 15 coded incidents in shared control planes | Companion only | `docs/m16-incident-corpus.md`, `docs/paper-common-mode.md` at `8ecbdf5` | Descriptive 15-incident result; not an adjudicated 88-incident result and not a rate estimate. Repository common-mode copy is complete; circulated excerpt is the truncated item. |

## Scope limits and non-claims

- Tier 1 is a **Monte Carlo bootstrap/ensemble evaluator**. It does not create
  new packet-level trajectories, does not replace the SimPy experiments, and
  does not convert a non-rejection into equivalence.
- Tier 2 is one wired two-path S1 scenario. It calibrates the queue-free and
  bounded-FIFO transport models; it is not a wireless or kernel validation.
- Tier 3 was not run: Sionna/TensorFlow is absent and the selected common
  scenario has no aerial/orbital link. No wireless prior is claimed.
- Tier 4 was not rerun: the committed Linux-namespace evidence is audited and
  its reproduction commands are recorded, but this harness did not have a
  recorded root kernel run. It remains the authoritative auditable tier for
  the wire/middlebox checks.
- The new CRMR equivalence margins and the new four-test S1 family are harness
  choices frozen in `scenario_schema.yaml`; they are exploratory and do not
  rewrite the published paper's primary results.
- Published p-values remain unadjusted nominal values. The harness's Holm
  adjustments are within-family and reported separately.
- S1's queue-free values are an intentionally uncalibrated boundary, not a
  competing claim. The FIFO model is the calibrated transport variant.

## Verification

The frozen inputs were hashed before execution. The GPU runner rejects a
mismatched hash, a changed seed ledger, or a missing S1 artifact. The GPU
summary and bootstrap draws were byte-identical across two reruns. The ns-3
run and the Python S1 run both covered seeds 1–30 and produced 60 and 60
handover/nominal records respectively.

| Verification | Result |
|---|---|
| Frozen input hashes | 13/13 match |
| GPU-CPU tier seed parity | 30/30 S1 seeds; committed ledgers matched |
| GPU bootstrap determinism | `raw_results.parquet` and `gpu_bootstrap_draws.parquet` unchanged across reruns |
| S1 FIFO delivery TOST after Holm | PASS, p = 7.0e-34 |
| S1 FIFO p95 TOST after Holm | PASS, p = 7.6e-73 |
| S1 queue-free TOST | FAIL for delivery and p95, as expected from absent buffering |
| Tier 3 | NOT RUN |
| Tier 4 | COMMITTED EVIDENCE AUDITED, NOT RERUN |
