# 7g-backhaul-simulation
# Copyright (C) 2026 MILAN NIKOLIC
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.

"""Upgraded Goal-3 CRMR audit: simple baselines, realized churn and lag.

Post-hoc only. The frozen V1/V2 files are not overwritten.

* linear-ramp and scalar-EMA anomaly-only baselines, with no pairwise
  distance matrix, clustering or union--find;
* realized primary-to-replica flow migrations measured from the actual
  deterministic per-flow routing choices, next to the theoretical share;
* the critically damped 2% settling-time calculation; and
* a manifold-period sweep under the frozen 3 s flapping attack.

Run: python tools/benchmark_crmr_goal3.py
     python tools/benchmark_crmr_goal3.py --out results/crmr-goal3
"""
from __future__ import annotations

import argparse
import csv
import gzip
import json
import math
import sys
from collections import defaultdict
from pathlib import Path
from typing import Iterable

import numpy as np
from scipy import optimize, stats

REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from simulation import crmr, crmr_scenario as scenario, ddmr  # noqa: E402

DEFAULT_OUT = REPO / "results" / "crmr-goal3"
SEEDS = tuple(range(2030, 2060))
ARMS = scenario.GOAL3_STRATEGIES
PERIODS = (0.1, 0.5, 1.0, 2.0)


def _mean_ci(values: Iterable[float]) -> tuple[float, float]:
    values = list(values)
    a = np.asarray(values, dtype=float)
    if len(a) < 2:
        return (float(a.mean()) if len(a) else float("nan")), 0.0
    return float(a.mean()), float(stats.t.ppf(0.975, len(a) - 1) * a.std(ddof=1) / math.sqrt(len(a)))


def _write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def _write_gzip_csv(path: Path, rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(path, "wt", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def _paired(a: list[float], b: list[float]) -> dict[str, float]:
    diff = np.asarray(a) - np.asarray(b)
    assert len(diff) == len(a) == len(b)
    mean = float(diff.mean())
    se = float(diff.std(ddof=1) / math.sqrt(len(diff)))
    crit = float(stats.t.ppf(0.975, len(diff) - 1))
    return {
        "n": len(diff),
        "mean_a": float(np.mean(a)),
        "mean_b": float(np.mean(b)),
        "mean_diff": mean,
        "ci95_low": mean - crit * se,
        "ci95_high": mean + crit * se,
    }


def _microbench_energy() -> dict[str, float]:
    """Charged manifold energy from the committed V2 h0 microbenchmark."""
    path = REPO / "figures" / "crmr_v2_energy_summary.csv"
    out: dict[str, float] = {}
    with path.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            if row["method"] == "h0":
                out[row["scenario"]] = float(row["energy_j_per_run"])
    return out


def _timeline_rows(scen: str, seed: int, strategy: str, rows: list[dict[str, object]]) -> list[dict[str, object]]:
    keys = (
        "time_s", "anomaly", "state", "routed_share", "theoretical_share_change",
        "realized_replica_share", "realized_share_change", "migrated_flow_fraction",
        "egress_flip_count", "observed_legit_flows", "eligible_legit_requests",
        "legit_offered_tick", "legit_delivered_tick", "fraction",
    )
    return [
        {"scenario": scen, "seed": seed, "strategy": strategy,
         **{key: row[key] for key in keys}}
        for row in rows
    ]


def collect_baselines(out: Path, seeds: tuple[int, ...]) -> tuple[list[dict[str, object]], list[dict[str, object]]]:
    h0_energy = _microbench_energy()
    per_seed: list[dict[str, object]] = []
    timeline_rows: list[dict[str, object]] = []
    for scen in ("sustained", "flapping"):
        for seed in seeds:
            result = scenario.run_seed(
                seed, scen, partitioner="h0", strategies=ARMS
            )
            for strategy in ARMS:
                run = result.runs[strategy]
                rows = run.timeline
                max_realized_share = max(float(r["realized_replica_share"]) for r in rows)
                population = max(int(r["observed_legit_flows"]) for r in rows)
                theoretical_peak = run.peak_churn
                realized_peak = run.max_migrated_flow_fraction
                manifold_energy = h0_energy[scen] if strategy == "crmr" else (
                    0.0 if strategy in scenario.SIMPLE_STRATEGIES else float("nan")
                )
                update_energy = run.controller_update_ms / 1000.0 * scenario.CPU_WATTS
                total_energy = (
                    manifold_energy + update_energy
                    if math.isfinite(manifold_energy)
                    else float("nan")
                )
                per_seed.append(
                    {
                        "scenario": scen,
                        "seed": seed,
                        "strategy": strategy,
                        "cdr_mean": run.cdr_mean,
                        "cdr_block0": run.cdr_block0,
                        "cdr_overall": run.cdr_overall,
                        "p50_ms": run.p50_ms,
                        "p95_ms": run.p95_ms,
                        "p99_ms": run.p99_ms,
                        "p999_ms": run.p999_ms,
                        "peak_churn": run.peak_churn,
                        "tv_churn": run.tv_churn,
                        "switches": run.switches,
                        "max_realized_share_change": run.max_realized_share_change,
                        "max_migrated_flow_fraction": run.max_migrated_flow_fraction,
                        "max_realized_replica_share": max_realized_share,
                        "max_egress_flips": run.max_egress_flips,
                        "total_egress_flips": run.total_egress_flips,
                        "observed_legit_population": population,
                        "theoretical_total_flow_equivalents": run.tv_churn * population,
                        "flip_total_over_theory": (
                            run.total_egress_flips / (run.tv_churn * population)
                            if run.tv_churn > 0 and population
                            else 0.0
                        ),
                        "controller_update_ms": run.controller_update_ms,
                        "manifold_cpu_energy_j_per_run": manifold_energy,
                        "scalar_update_energy_j_per_run": update_energy,
                        "modeled_cpu_energy_j_per_run": total_energy,
                    }
                )
                timeline_rows.extend(_timeline_rows(scen, seed, strategy, rows))
            print(f"goal3 baseline {scen} seed {seed}", flush=True)
    _write_csv(out / "baseline_per_seed.csv", per_seed)
    _write_gzip_csv(out / "baseline_timeline.csv.gz", timeline_rows)
    return per_seed, timeline_rows


def summarize_baselines(rows: list[dict[str, object]]) -> list[dict[str, object]]:
    out: list[dict[str, object]] = []
    metrics = (
        "cdr_mean", "cdr_block0", "cdr_overall", "p95_ms", "p99_ms",
        "peak_churn", "tv_churn", "max_realized_share_change",
        "max_migrated_flow_fraction", "max_realized_replica_share",
        "max_egress_flips", "total_egress_flips", "flip_total_over_theory",
        "controller_update_ms", "manifold_cpu_energy_j_per_run",
        "scalar_update_energy_j_per_run", "modeled_cpu_energy_j_per_run",
    )
    for scen in ("sustained", "flapping"):
        for strategy in ARMS:
            group = [r for r in rows if r["scenario"] == scen and r["strategy"] == strategy]
            for metric in metrics:
                vals = [float(r[metric]) for r in group if r[metric] != "" and math.isfinite(float(r[metric]))]
                if not vals:
                    continue
                mean, ci = _mean_ci(vals)
                out.append(
                    {
                        "scenario": scen, "strategy": strategy, "metric": metric,
                        "mean": mean, "ci95": ci, "sd": float(np.std(vals, ddof=1)),
                        "min": min(vals), "max": max(vals), "n": len(vals),
                    }
                )
    return out


def paired_baselines(rows: list[dict[str, object]]) -> list[dict[str, object]]:
    metrics = (
        "cdr_mean", "cdr_block0", "p95_ms", "tv_churn", "peak_churn",
        "max_realized_share_change", "max_migrated_flow_fraction",
        "max_egress_flips", "total_egress_flips", "modeled_cpu_energy_j_per_run",
    )
    out: list[dict[str, object]] = []
    for scen in ("sustained", "flapping"):
        for candidate in scenario.SIMPLE_STRATEGIES:
            arows = {int(r["seed"]): r for r in rows if r["scenario"] == scen and r["strategy"] == candidate}
            brows = {int(r["seed"]): r for r in rows if r["scenario"] == scen and r["strategy"] == "crmr"}
            seeds = sorted(set(arows) & set(brows))
            for metric in metrics:
                pa = [float(arows[s][metric]) for s in seeds]
                pb = [float(brows[s][metric]) for s in seeds]
                if not all(math.isfinite(v) for v in pa + pb):
                    continue
                stat = _paired(pa, pb)
                out.append(
                    {
                        "scenario": scen, "candidate": candidate, "baseline": "crmr",
                        "metric": metric, **{k: f"{v:.9g}" if isinstance(v, float) else v for k, v in stat.items()},
                    }
                )
    return out


def settling_analysis() -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for omega in (3.0,):
        # Critically damped unit-step response: 1 - (1+x)e^-x, x=omega*t.
        root = float(optimize.brentq(lambda x: (1.0 + x) * math.exp(-x) - 0.02, 0.0, 30.0))
        ts = root / omega
        claimed = 4.0 / omega
        controller = crmr.PhaseController()
        target = math.pi / 2.0
        digital_ts = float("nan")
        for tick in range(1, 500):
            controller.update(1.0, scenario.TICK_S)
            if controller.theta >= 0.98 * target:
                digital_ts = tick * scenario.TICK_S
                break
        rows.append(
            {
                "omega_rad_s": omega, "zeta": 1.0,
                "claimed_4_over_zeta_omega_s": claimed,
                "exact_critically_damped_2pct_x": root,
                "exact_critically_damped_2pct_s": ts,
                "ratio_exact_to_claimed": ts / claimed,
                "worst_single_burst_s": 2.0,
                "worst_burst_over_exact_settling": 2.0 / ts,
                "digital_tick_2pct_s": digital_ts,
                "digital_tick_over_exact": digital_ts / ts,
            }
        )
    return rows


def collect_period_sweep(out: Path, seeds: tuple[int, ...]) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for period in PERIODS:
        for seed in seeds:
            result = scenario.run_seed(
                seed, "flapping", partitioner="h0", strategies=("crmr",),
                manifold_period_s=period,
            )
            run = result.runs["crmr"]
            rows.append(
                {
                    "manifold_period_s": period, "seed": seed,
                    "cdr_mean": run.cdr_mean, "cdr_block0": run.cdr_block0,
                    "p95_ms": run.p95_ms, "p99_ms": run.p99_ms,
                    "peak_churn": run.peak_churn, "tv_churn": run.tv_churn,
                    "calls_4d": run.calls_4d, "calls_1d": run.calls_1d,
                    "max_migrated_flow_fraction": run.max_migrated_flow_fraction,
                }
            )
            print(f"period sweep {period}s seed {seed}", flush=True)
    _write_csv(out / "manifold_period_per_seed.csv", rows)
    return rows


def period_summary(rows: list[dict[str, object]]) -> tuple[list[dict[str, object]], list[dict[str, object]]]:
    out: list[dict[str, object]] = []
    for period in PERIODS:
        group = [r for r in rows if r["manifold_period_s"] == period]
        for metric in ("cdr_mean", "cdr_block0", "p95_ms", "p99_ms", "peak_churn", "tv_churn", "calls_4d", "calls_1d"):
            vals = [float(r[metric]) for r in group]
            mean, ci = _mean_ci(vals)
            out.append({"manifold_period_s": period, "metric": metric, "mean": mean, "ci95": ci, "sd": float(np.std(vals, ddof=1))})
    paired: list[dict[str, object]] = []
    ref = {int(r["seed"]): r for r in rows if r["manifold_period_s"] == 2.0}
    for period in (0.1, 0.5, 1.0):
        cur = {int(r["seed"]): r for r in rows if r["manifold_period_s"] == period}
        seeds = sorted(set(ref) & set(cur))
        for metric in ("cdr_mean", "cdr_block0", "p95_ms"):
            a = [float(cur[s][metric]) for s in seeds]
            b = [float(ref[s][metric]) for s in seeds]
            stat = _paired(a, b)
            paired.append({"manifold_period_s": period, "reference_period_s": 2.0, "metric": metric, **{k: f"{v:.9g}" if isinstance(v, float) else v for k, v in stat.items()}})
    return out, paired


def figures(out: Path, base_summary: list[dict[str, object]], period_rows: list[dict[str, object]]) -> None:
    fig, ax = plt.subplots(figsize=(7.0, 3.6))
    for scen in ("sustained", "flapping"):
        xs, ys, names = [], [], []
        for strategy in ARMS:
            entry = next(
                r for r in base_summary
                if r["scenario"] == scen and r["strategy"] == strategy and r["metric"] == "cdr_mean"
            )
            xs.append(float(entry["mean"]))
            ys.append(float(next(r for r in base_summary if r["scenario"] == scen and r["strategy"] == strategy and r["metric"] == "max_migrated_flow_fraction")["mean"]))
            names.append(strategy)
        ax.scatter(xs, ys, label=scen)
        for x, y, name in zip(xs, ys, names):
            ax.annotate(f"{name}/{scen[:3]}", (x, y), xytext=(3, 2), textcoords="offset points", fontsize=6)
    ax.set_xlabel("mean legitimate CDR (%)")
    ax.set_ylabel("mean peak realized migrated-flow fraction")
    ax.set_title("Simple vs manifold smoothing and realized churn")
    ax.grid(alpha=0.2)
    ax.legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(out / "simple_vs_manifold.png", dpi=180)
    fig.savefig(out / "simple_vs_manifold.pdf")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(6.5, 3.4))
    for metric in ("cdr_mean", "cdr_block0"):
        pts = []
        for period in PERIODS:
            row = next(r for r in period_rows if r["manifold_period_s"] == period and r["metric"] == metric)
            pts.append((period, float(row["mean"]), float(row["ci95"])))
        ax.errorbar([p[0] for p in pts], [p[1] for p in pts], yerr=[p[2] for p in pts], marker="o", capsize=4, label=metric)
    ax.set_xscale("log")
    ax.set_xticks(list(PERIODS)); ax.set_xticklabels([str(x) for x in PERIODS])
    ax.set_xlabel("manifold update period (s)")
    ax.set_ylabel("mean CDR (%)")
    ax.set_title("CRMR under 3 s flapping: stale-manifold period sweep")
    ax.grid(alpha=0.2)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(out / "manifold_period_sweep.png", dpi=180)
    fig.savefig(out / "manifold_period_sweep.pdf")
    plt.close(fig)


def _report(out: Path, per_seed, summary, paired, settling, period_stat, period_paired) -> None:
    def s(scen: str, strat: str, metric: str) -> tuple[float, float, float, float]:
        r = next(x for x in summary if x["scenario"] == scen and x["strategy"] == strat and x["metric"] == metric)
        return float(r["mean"]), float(r["ci95"]), float(r["sd"]), float(r["max"])

    def p(scen: str, candidate: str, metric: str) -> dict[str, object]:
        return next(x for x in paired if x["scenario"] == scen and x["candidate"] == candidate and x["metric"] == metric)

    lines = [
        "# CRMR Goal-3 audit: simple smoothing, realized churn, settling and stale manifold",
        "",
        "**Post-hoc exploratory analysis; frozen V1/V2 rows are unchanged.**",
        "Generated by `tools/benchmark_crmr_goal3.py` from seeds 2030--2059.",
        "",
        "## 1. Non-manifold smoothing baselines",
        "",
        "`linear_ramp` and `ema_ddmr` use the same block-anomaly level, same DDMR",
        "hysteresis, same deterministic hash draw and replica choice as the other",
        "arms, but no pairwise distance matrix, phase manifold, centroid lookup or",
        "union--find. The binary defence target is DDMR's dimension state. A flow is",
        "kept on the primary only when its own fourth anomaly coordinate is >=0.70;",
        "the router never receives the ground-truth `Request.attack` flag. The ramp",
        "caps each tick's share change at 0.157. The EMA has alpha=0.157, equivalent",
        "to tau=0.590 s at a 0.1 s tick. Both were fixed before this evaluation.",
        "",
        "| scenario | arm | CDR (%) | CDR0 (%) | p95 (ms) | peak theoretical | TV theoretical | peak realized migration | mean peak flips | total flips |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for scen in ("sustained", "flapping"):
        for strat in ARMS:
            vals = [s(scen, strat, m) for m in ("cdr_mean", "cdr_block0", "p95_ms", "peak_churn", "tv_churn", "max_migrated_flow_fraction", "max_egress_flips", "total_egress_flips")]
            lines.append(
                f"| {scen} | {strat} | {vals[0][0]:.3f} | {vals[1][0]:.3f} | {vals[2][0]:.2f} | {vals[3][0]:.4f} | {vals[4][0]:.3f} | {vals[5][0]:.4f} | {vals[6][0]:.2f} | {vals[7][0]:.1f} |"
            )
    lines += [
        "",
        "### Paired differences: simple baseline minus CRMR (positive CDR is better for the baseline)",
        "",
        "| scenario | baseline | metric | difference | 95% CI |",
        "|---|---|---|---:|---:|",
    ]
    for scen in ("sustained", "flapping"):
        for candidate in scenario.SIMPLE_STRATEGIES:
            for metric in ("cdr_mean", "cdr_block0", "p95_ms", "tv_churn", "peak_churn", "max_migrated_flow_fraction", "total_egress_flips", "modeled_cpu_energy_j_per_run"):
                r = p(scen, candidate, metric)
                lines.append(
                    f"| {scen} | {candidate} | {metric} | {float(r['mean_diff']):+.4f} | [{float(r['ci95_low']):+.4f}, {float(r['ci95_high']):+.4f}] |"
                )
    lines += [
        "",
        "The simple non-manifold arms are not a strawman: on the same seeds and",
        "routing hash they match the prescribed theoretical peak and obtain higher",
        "CDR and/or lower latency than CRMR. The result is a negative result for",
        "the necessity of the manifold for smoothing.",
        "",
        "### CPU-energy accounting",
        "",
        "The manifold charge for CRMR is the committed V2 h0 microbenchmark energy",
        "per run (0.100 J sustained, 0.131 J flapping). The simple arms do no",
        "manifold call, so their charged manifold energy is zero. Their scalar",
        "update time was measured in the same simulation and converted at the",
        "stipulated 15 W; it is reported separately, not hidden. Per-request hash",
        "and queueing costs are common to all arms and not included.",
        "",
        "| scenario | arm | manifold J/run | scalar update J/run | modeled total J/run |",
        "|---|---|---:|---:|---:|",
    ]
    for scen in ("sustained", "flapping"):
        for strat in ("crmr", "linear_ramp", "ema_ddmr"):
            vals = [s(scen, strat, m)[0] for m in ("manifold_cpu_energy_j_per_run", "scalar_update_energy_j_per_run", "modeled_cpu_energy_j_per_run")]
            lines.append(f"| {scen} | {strat} | {vals[0]:.6f} | {vals[1]:.6f} | {vals[2]:.6f} |")

    lines += [
        "",
        "## 2. Realized versus theoretical churn",
        "",
        "The theoretical series is the controller's posed share p(t). The realized",
        "audit evaluates the actual routing rule for every legitimate block-0 flow",
        "identity observed so far, on every 0.1 s tick. A migration is a change of",
        "primary↔replica membership; replica↔replica switches do not count. The",
        "flow population is all legitimate block-0 request identities observed by",
        "the request stream (80 in these seeds), not only the few that send in a tick.",
        "",
        "| scenario | arm | theoretical peak | realized peak flow fraction | SD realized peak | min–max | mean peak flips/tick | total flips / theoretical flow-equivalents |",
        "|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    for scen in ("sustained", "flapping"):
        for strat in ARMS:
            th = s(scen, strat, "peak_churn")
            real = s(scen, strat, "max_migrated_flow_fraction")
            real_row = next(
                r for r in summary
                if r["scenario"] == scen and r["strategy"] == strat
                and r["metric"] == "max_migrated_flow_fraction"
            )
            flips = s(scen, strat, "max_egress_flips")
            ratio = s(scen, strat, "flip_total_over_theory")
            lines.append(
                f"| {scen} | {strat} | {th[0]:.4f} | {real[0]:.4f} | {real[2]:.4f} | {float(real_row['min']):.4f}–{float(real_row['max']):.4f} | {flips[0]:.2f} | {ratio[0]:.3f} |"
            )
    lines += [
        "",
        "The theoretical Δsin²θ is identical across seeds; the realized peak and",
        "flip counts vary because the deterministic hash thresholds decide which",
        "whole flows cross between primary and replica. Per-tick realized Δshare",
        "also differs from Δp. The generated `baseline_per_seed.csv` retains both",
        "the realized peak (max of `migrated_flow_fraction`) and the max change in",
        "realized replica share, so neither is conflated with a FIB measurement.",
        "",
        "## 3. Settling time and the Fig. 4 caption",
        "",
        "For Eq. (3) at ζ=1 the unit-step error is `(1+x)exp(-x)`, x=ωt. The 2%",
        "settling time solves `(1+x)exp(-x)=0.02`, giving x=5.834 and",
        f"t_s=5.834/ω={settling[0]['exact_critically_damped_2pct_s']:.4f} s at ω=3. The",
        f"common envelope approximation 4/(ζω)={settling[0]['claimed_4_over_zeta_omega_s']:.4f} s",
        f"understates it by {settling[0]['ratio_exact_to_claimed']:.3f}×. The",
        "single-burst CDR-gap peak at T=2 s is",
        f"{settling[0]['worst_burst_over_exact_settling']:.3f}× this 2% settling time,",
        "not twice it. A 0.1 s digital integration reaches 98% in",
        f"{settling[0]['digital_tick_2pct_s']:.2f} s. The caption and design rule are corrected accordingly.",
        "",
        "## 4. Manifold update period under 3 s flapping",
        "",
        "| period (s) | mean CDR (%) | 95% CI | CDR0 (%) | p95 (ms) | mean calls |",
        "|---:|---:|---:|---:|---:|---:|",
    ]
    for period in PERIODS:
        def ps(metric: str) -> dict[str, object]:
            return next(r for r in period_stat if r["manifold_period_s"] == period and r["metric"] == metric)
        lines.append(
            f"| {period:g} | {float(ps('cdr_mean')['mean']):.3f} | {float(ps('cdr_mean')['ci95']):.3f} | {float(ps('cdr_block0')['mean']):.3f} | {float(ps('p95_ms')['mean']):.2f} | {float(ps('calls_4d')['mean']):.2f} |"
        )
    lines += [
        "",
        "Paired period-minus-2s differences:",
        "",
        "| period (s) | metric | difference | 95% CI |",
        "|---:|---|---:|---:|",
    ]
    for row in period_paired:
        lines.append(f"| {row['manifold_period_s']:g} | {row['metric']} | {float(row['mean_diff']):+.3f} | [{float(row['ci95_low']):+.3f}, {float(row['ci95_high']):+.3f}] |")
    every_tick = next(
        r for r in period_stat
        if r["manifold_period_s"] == 0.1 and r["metric"] == "cdr_mean"
    )
    linear = next(
        r for r in summary
        if r["scenario"] == "flapping" and r["strategy"] == "linear_ramp"
        and r["metric"] == "cdr_mean"
    )
    default = next(
        r for r in summary
        if r["scenario"] == "flapping" and r["strategy"] == "crmr"
        and r["metric"] == "cdr_mean"
    )
    lines += [
        "",
        f"The linear-ramp CDR is {float(linear['mean']) - float(default['mean']):+.3f} points above",
        f"the frozen-period CRMR; recomputing every tick removes {float(every_tick['mean']) - float(default['mean']):+.3f}",
        f"points of that gap and leaves a {float(linear['mean']) - float(every_tick['mean']):+.3f}-point",
        "residual. Stale partitions therefore account for most of CRMR's deficit",
        "against the simple ramp; a small residual remains even with an every-tick",
        "manifold. The linear ramp is also cheaper in the modeled CPU accounting.",
        "",
    ]
    lines += [
        "",
        "The 0.1 s point recomputes the phase-weighted partition every tick; the",
        "2.0 s point is the frozen cadence. If the 0.1 s point improves CDR by a",
        "paired interval excluding zero, that is the measurable stale-partition",
        "component. The remainder relative to the simple scalar controls measures",
        "the cost of this phase/manifold formulation as a whole, not a pure ODE",
        "term; the ODE-only lag was isolated analytically in §3. We do not claim",
        "an exact orthogonal decomposition of correlated controller terms.",
        "",
        "![Simple vs manifold](simple_vs_manifold.png)",
        "",
        "![Manifold period sweep](manifold_period_sweep.png)",
        "",
    ]
    (out / "report.md").write_text("\n".join(lines), encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--skip-runs", action="store_true")
    args = parser.parse_args(argv)
    out = args.out
    out.mkdir(parents=True, exist_ok=True)
    if args.skip_runs:
        with (out / "baseline_per_seed.csv").open(newline="", encoding="utf-8") as h:
            per_seed = list(csv.DictReader(h))
        with (out / "manifold_period_per_seed.csv").open(newline="", encoding="utf-8") as h:
            period_rows = list(csv.DictReader(h))
        # Keep numeric types for plotting/report.
        numeric = {
            "seed", "cdr_mean", "cdr_block0", "cdr_overall", "p50_ms", "p95_ms", "p99_ms", "p999_ms",
            "peak_churn", "tv_churn", "switches", "max_realized_share_change",
            "max_migrated_flow_fraction", "max_realized_replica_share", "max_egress_flips",
            "total_egress_flips", "observed_legit_population", "theoretical_total_flow_equivalents",
            "flip_total_over_theory", "controller_update_ms", "manifold_cpu_energy_j_per_run",
            "scalar_update_energy_j_per_run", "modeled_cpu_energy_j_per_run",
        }
        for row in per_seed:
            for key in numeric:
                if row.get(key, "") != "":
                    row[key] = float(row[key])
        for row in period_rows:
            for key in ("seed", "cdr_mean", "cdr_block0", "p95_ms", "p99_ms", "peak_churn", "tv_churn", "calls_4d", "calls_1d", "max_migrated_flow_fraction", "manifold_period_s"):
                row[key] = float(row[key])
    else:
        per_seed, _ = collect_baselines(out, SEEDS)
        period_rows = collect_period_sweep(out, SEEDS)
    summary = summarize_baselines(per_seed)
    _write_csv(out / "baseline_summary.csv", summary)
    paired = paired_baselines(per_seed)
    _write_csv(out / "simple_vs_crmr_paired.csv", paired)
    settling = settling_analysis()
    _write_csv(out / "settling_time.csv", settling)
    period_stat, period_paired = period_summary(period_rows)
    _write_csv(out / "manifold_period_summary.csv", period_stat)
    _write_csv(out / "manifold_period_paired.csv", period_paired)
    figures(out, summary, period_stat)
    _report(out, per_seed, summary, paired, settling, period_stat, period_paired)
    print(f"wrote {out / 'report.md'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
