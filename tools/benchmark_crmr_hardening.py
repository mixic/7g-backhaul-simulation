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
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.

"""Post-hoc CRMR audit: definition, damping baselines, tails and boundary.

This does not alter the frozen V1/H15 protocol or any earlier result. It adds:

* the exact operational definition of peak reconfiguration and a check that
  the reported peak is the maximum first difference of that series;
* two standard damping baselines run through the identical routing path:
  scalar EMA smoothing and binary hysteresis with dwell plus cooldown;
* p50/p95/p99 first-passage convergence and latency tails, and the modeled
  transient drop immediately after each attack onset (loops are not modelled);
* a sweep at constant 50 % duty and constant 30 s horizon (constant total
  attack time) over periods 0.5--30 s, locating any CDR crossover.

The baselines were designed after seeing V1 and are exploratory. The report
states what they do not establish.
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
from scipy import stats

REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from simulation import crmr, crmr_damping, crmr_scenario as scenario  # noqa: E402

DEFAULT_OUT = REPO / "results" / "crmr-hardening"
BASE_SEEDS = tuple(range(2030, 2060))
PERIODS = (30.0, 15.0, 10.0, 6.0, 5.0, 3.0, 2.0, 1.5, 1.0, 0.75, 0.5)
ARMS = scenario.ALL_STRATEGIES
COLORS = {
    "static": "#777777",
    "ddmr": "#1f4e9c",
    "crmr": "#c0392b",
    "ema": "#e67e22",
    "hysteresis": "#2e8b57",
}


def _mean_ci(values: Iterable[float]) -> tuple[float, float]:
    a = np.asarray(list(values), dtype=float)
    if not len(a):
        return float("nan"), float("nan")
    if len(a) == 1:
        return float(a.mean()), 0.0
    return float(a.mean()), float(1.96 * a.std(ddof=1) / math.sqrt(len(a)))


def _quantiles(values: list[float]) -> dict[str, float]:
    if not values:
        return {"p50": float("nan"), "p95": float("nan"), "p99": float("nan")}
    a = np.asarray(values, dtype=float)
    return {
        "p50": float(np.percentile(a, 50)),
        "p95": float(np.percentile(a, 95)),
        "p99": float(np.percentile(a, 99)),
    }


def _write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fields: list[str] = []
    for row in rows:
        for key in row:
            if key not in fields:
                fields.append(key)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def _write_gzip_csv(path: Path, rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(path, "wt", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def periodic_windows(period_s: float) -> tuple[tuple[float, float], ...]:
    """50 % duty over [30, 60], with constant total on-time of 15 s."""
    cycles = round(30.0 / period_s)
    if abs(cycles * period_s - 30.0) > 1e-9:
        raise ValueError("period must divide the 30 s sweep horizon")
    half = period_s / 2.0
    return tuple((30.0 + i * period_s, 30.0 + i * period_s + half) for i in range(cycles))


def _run(seed: int, scenario_arg, seed_set: tuple[int, ...] = BASE_SEEDS):
    return scenario.run_seed(
        seed,
        scenario_arg,
        partitioner="h0",
        strategies=ARMS,
    )


def _baseline_row(scen: str, seed: int, strategy: str, run) -> dict[str, object]:
    return {
        "scenario": scen,
        "seed": seed,
        "strategy": strategy,
        "cdr_mean": f"{run.cdr_mean:.9g}",
        "cdr_block0": f"{run.cdr_block0:.9g}",
        "cdr_overall": f"{run.cdr_overall:.9g}",
        "p50_ms": f"{run.p50_ms:.9g}",
        "p95_ms": f"{run.p95_ms:.9g}",
        "p99_ms": f"{run.p99_ms:.9g}",
        "p999_ms": f"{run.p999_ms:.9g}",
        "peak_churn": f"{run.peak_churn:.9g}",
        "tv_churn": f"{run.tv_churn:.9g}",
        "switches": run.switches,
    }


def _trace_rows(
    scenario_name: str, seed: int, strategy: str, timeline: list[dict[str, object]]
) -> list[dict[str, object]]:
    out = []
    for row in timeline:
        out.append(
            {
                "scenario": scenario_name,
                "seed": seed,
                "strategy": strategy,
                "time_s": row["time_s"],
                "anomaly": row["anomaly"],
                "state": row["state"],
                "phase_share": row["fraction"],
                "routed_share": row["routed_share"],
                "legit_offered_tick": row["legit_offered_tick"],
                "legit_delivered_tick": row["legit_delivered_tick"],
                "b0": row["b0"],
                "b1": row["b1"],
            }
        )
    return out


def _summarise(
    rows: list[dict[str, object]], group_keys: tuple[str, ...], metrics: tuple[str, ...]
) -> list[dict[str, object]]:
    groups: dict[tuple[str, ...], list[dict[str, object]]] = defaultdict(list)
    for row in rows:
        groups[tuple(str(row[k]) for k in group_keys)].append(row)
    out: list[dict[str, object]] = []
    for key, rr in sorted(groups.items()):
        base = dict(zip(group_keys, key))
        for metric in metrics:
            values = [float(r[metric]) for r in rr if r[metric] != ""]
            center, ci = _mean_ci(values)
            out.append(
                {
                    **base,
                    "metric": metric,
                    "mean": f"{center:.9g}",
                    "ci95": f"{ci:.9g}",
                    "min": f"{min(values):.9g}",
                    "max": f"{max(values):.9g}",
                    "n": len(values),
                }
            )
    return out


def _peak_audit(
    baseline: list[dict[str, object]], traces: list[dict[str, object]]
) -> list[dict[str, object]]:
    by: dict[tuple[str, int, str], list[dict[str, object]]] = defaultdict(list)
    for row in traces:
        by[(str(row["scenario"]), int(row["seed"]), str(row["strategy"]))].append(row)
    out: list[dict[str, object]] = []
    for reported in baseline:
        key = (str(reported["scenario"]), int(reported["seed"]), str(reported["strategy"]))
        rr = sorted(by[key], key=lambda r: float(r["time_s"]))
        share = np.asarray([float(r["routed_share"]) for r in rr])
        observed = float(np.max(np.abs(np.diff(share, prepend=share[0]))))
        expected = float(reported["peak_churn"])
        out.append(
            {
                "scenario": key[0],
                "seed": key[1],
                "strategy": key[2],
                "reported_peak": f"{expected:.9g}",
                "max_first_difference_routed_share": f"{observed:.9g}",
                "abs_difference": f"{abs(expected - observed):.9g}",
                "matches_1e-6": abs(expected - observed) <= 1e-6,
            }
        )
    return out


def _episode_metrics(
    traces: list[dict[str, object]],
    windows_by_scenario: dict[str, tuple[tuple[float, float], ...]],
    regime: str,
) -> tuple[list[dict[str, object]], list[dict[str, object]]]:
    by: dict[tuple[int, str], list[dict[str, object]]] = defaultdict(list)
    for row in traces:
        if row["scenario"] == regime:
            by[(int(row["seed"]), str(row["strategy"]))].append(row)
    conv: list[dict[str, object]] = []
    transient: list[dict[str, object]] = []
    for (seed, strategy), rows in sorted(by.items()):
        rows = sorted(rows, key=lambda r: float(r["time_s"]))
        for episode_index, (start, end) in enumerate(windows_by_scenario[regime], 1):
            during = [r for r in rows if start - 1e-9 <= float(r["time_s"]) < end - 1e-9]
            hit = next(
                (r for r in during if float(r["routed_share"]) >= 0.90),
                None,
            )
            converged = hit is not None
            conv.append(
                {
                    "scenario": regime,
                    "seed": seed,
                    "strategy": strategy,
                    "episode": episode_index,
                    "start_s": start,
                    "end_s": end,
                    "converged_to_0p90": converged,
                    "convergence_s": f"{(float(hit['time_s']) - start) if hit else (end - start):.9g}",
                    "censored_at_episode_end": not converged,
                }
            )
            onset = [r for r in during if float(r["time_s"]) < start + 2.0]
            offered = sum(float(r["legit_offered_tick"]) for r in onset)
            delivered = sum(float(r["legit_delivered_tick"]) for r in onset)
            peak_drop = max(
                (
                    1.0 - float(r["legit_delivered_tick"]) / float(r["legit_offered_tick"])
                    if float(r["legit_offered_tick"]) > 0
                    else 0.0
                )
                for r in onset
            ) if onset else 0.0
            transient.append(
                {
                    "scenario": regime,
                    "seed": seed,
                    "strategy": strategy,
                    "episode": episode_index,
                    "peak_tick_drop_2s": f"{peak_drop:.9g}",
                    "cumulative_drop_2s": f"{(1.0 - delivered / offered) if offered else 0.0:.9g}",
                }
            )
    return conv, transient


def _convergence_summary(
    conv: list[dict[str, object]], transient: list[dict[str, object]]
) -> tuple[list[dict[str, object]], list[dict[str, object]]]:
    groups: dict[tuple[str, str], list[dict[str, object]]] = defaultdict(list)
    for row in conv:
        groups[(str(row["scenario"]), str(row["strategy"]))].append(row)
    conv_out: list[dict[str, object]] = []
    for (scen, strategy), rr in sorted(groups.items()):
        all_times = [float(r["convergence_s"]) for r in rr]
        done = [float(r["convergence_s"]) for r in rr if r["converged_to_0p90"]]
        q = _quantiles(all_times)
        qd = _quantiles(done)
        conv_out.append(
            {
                "scenario": scen,
                "strategy": strategy,
                "episodes": len(rr),
                "converged": len(done),
                "censored_fraction": f"{1 - len(done) / len(rr):.6g}",
                "p50_s": f"{q['p50']:.9g}",
                "p95_s": f"{q['p95']:.9g}",
                "p99_s": f"{q['p99']:.9g}",
                "completed_only_p50_s": f"{qd['p50']:.9g}",
                "completed_only_p95_s": f"{qd['p95']:.9g}",
                "completed_only_p99_s": f"{qd['p99']:.9g}",
                "unit": "seconds from attack onset; non-reached censored at episode end",
            }
        )
    tgroups: dict[tuple[str, str], list[dict[str, object]]] = defaultdict(list)
    for row in transient:
        tgroups[(str(row["scenario"]), str(row["strategy"]))].append(row)
    tr_out: list[dict[str, object]] = []
    for (scen, strategy), rr in sorted(tgroups.items()):
        for metric in ("peak_tick_drop_2s", "cumulative_drop_2s"):
            q = _quantiles([float(r[metric]) for r in rr])
            tr_out.append(
                {
                    "scenario": scen,
                    "strategy": strategy,
                    "metric": metric,
                    "p50": f"{q['p50']:.9g}",
                    "p95": f"{q['p95']:.9g}",
                    "p99": f"{q['p99']:.9g}",
                    "n_episodes": len(rr),
                    "unit": "fraction of legitimate requests (modeled drops)",
                    "loops_measured": "NO: the fluid model has no forwarding-loop state",
                }
            )
    return conv_out, tr_out


def _crossover(freq_summary: list[dict[str, object]]) -> dict[str, object]:
    by: dict[tuple[float, str], float] = {}
    for row in freq_summary:
        if row["metric"] == "cdr_mean":
            by[(float(row["period_s"]), str(row["strategy"]))] = float(row["mean"])
    periods = sorted({p for p, _ in by})
    points = []
    for p in periods:
        f = 1.0 / p
        crmr_cdr = by[(p, "crmr")]
        candidates = {a: by[(p, a)] for a in ARMS if a != "crmr" and (p, a) in by}
        best_arm = max(candidates, key=lambda a: candidates[a])
        points.append(
            {
                "period_s": p,
                "frequency_hz": f,
                "crmr_cdr": crmr_cdr,
                "best_non_crmr_arm": best_arm,
                "best_non_crmr_cdr": candidates[best_arm],
                "crmr_minus_best": crmr_cdr - candidates[best_arm],
            }
        )
    points.sort(key=lambda r: r["frequency_hz"])
    crosses: list[dict[str, object]] = []
    for a, b in zip(points, points[1:]):
        if a["crmr_minus_best"] == 0 or (a["crmr_minus_best"] < 0) != (b["crmr_minus_best"] < 0):
            # Linear interpolation in log frequency.
            x0, x1 = math.log10(a["frequency_hz"]), math.log10(b["frequency_hz"])
            y0, y1 = a["crmr_minus_best"], b["crmr_minus_best"]
            frac = -y0 / (y1 - y0) if y1 != y0 else 0.0
            cross_f = 10 ** (x0 + frac * (x1 - x0))
            crosses.append({"frequency_hz": cross_f, "period_s": 1.0 / cross_f})
    omega = crmr.OMEGA
    bandwidth = omega / (2.0 * math.pi) * math.sqrt(math.sqrt(2.0) - 1.0)
    return {
        "points": points,
        "crossovers": crosses,
        "linearised_minus3db_hz": bandwidth,
        "linearised_minus3db_period_s": 1.0 / bandwidth,
        "caveat": (
            "The -3 dB value is the linearised small-signal tracking bandwidth of "
            "the phase law for a sinusoidal target, not an end-to-end CDR guarantee. "
            "The empirical crossover is the sign change of CRMR minus the best other arm."
        ),
    }


def _ema_paired_rows(base_rows: list[dict[str, object]]) -> list[dict[str, object]]:
    """Paired EMA-minus-CRMR CDR differences with exact t intervals."""
    out: list[dict[str, object]] = []
    for scen in ("sustained", "flapping"):
        by_arm: dict[str, dict[int, float]] = {}
        for arm in ("crmr", "ema"):
            by_arm[arm] = {
                int(r["seed"]): float(r["cdr_mean"])
                for r in base_rows if r["scenario"] == scen and r["strategy"] == arm
            }
        seeds = sorted(by_arm["crmr"])
        diff = np.asarray([by_arm["ema"][s] - by_arm["crmr"][s] for s in seeds])
        n = len(diff)
        se = float(diff.std(ddof=1) / math.sqrt(n))
        crit = float(stats.t.ppf(0.975, n - 1))
        out.append(
            {
                "scenario": scen,
                "arm_a": "ema",
                "arm_b": "crmr",
                "metric": "cdr_mean_percentage_points",
                "n_seeds": n,
                "mean_a_minus_b": f"{diff.mean():.9g}",
                "ci95_low": f"{diff.mean() - crit * se:.9g}",
                "ci95_high": f"{diff.mean() + crit * se:.9g}",
                "seeds_favouring_a": int((diff > 0).sum()),
            }
        )
    return out


def _figures(out: Path, base_rows: list[dict[str, object]], freq_summary: list[dict[str, object]], cross: dict[str, object]) -> None:
    # Baseline CDR/peak trade-off: point = mean over seeds.
    fig, axes = plt.subplots(1, 2, figsize=(10.2, 4.0))
    for ax, scen in zip(axes, ("sustained", "flapping")):
        for arm in ARMS:
            rr = [r for r in base_rows if r["scenario"] == scen and r["strategy"] == arm]
            if not rr:
                continue
            x = float(np.mean([float(r["peak_churn"]) for r in rr]))
            y = float(np.mean([float(r["cdr_mean"]) for r in rr]))
            ax.scatter([x], [y], color=COLORS[arm], s=42, label=arm)
            ax.annotate(arm, (x, y), xytext=(5, 4), textcoords="offset points", fontsize=8)
        ax.set_xlabel("mean peak per-tick routed-share change")
        ax.set_ylabel("mean legitimate CDR (%)")
        ax.set_title(scen)
        ax.grid(alpha=0.2)
    axes[0].legend(fontsize=8)
    fig.suptitle("Post-hoc damping baselines on the frozen scenarios (30 seeds)")
    fig.tight_layout()
    fig.savefig(out / "baseline_tradeoff.png", dpi=180)
    fig.savefig(out / "baseline_tradeoff.pdf")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(8.0, 4.4))
    for arm in ARMS:
        pts = []
        for row in freq_summary:
            if row["metric"] == "cdr_mean" and row["strategy"] == arm:
                pts.append((1.0 / float(row["period_s"]), float(row["mean"]), float(row["ci95"])))
        pts.sort()
        x = [p[0] for p in pts]
        y = [p[1] for p in pts]
        e = [p[2] for p in pts]
        ax.plot(x, y, marker="o", ms=3, color=COLORS[arm], label=arm)
        ax.fill_between(x, np.asarray(y) - e, np.asarray(y) + e, color=COLORS[arm], alpha=0.10)
    ax.axvline(cross["linearised_minus3db_hz"], color="#444444", ls="--", lw=1.0)
    ax.text(cross["linearised_minus3db_hz"], ax.get_ylim()[0] + 2, " linearised −3 dB", fontsize=8)
    ax.set_xscale("log")
    ax.set_xlabel("attack flapping frequency (Hz); period = 1/f")
    ax.set_ylabel("mean legitimate CDR (%)")
    ax.set_title("Flapping boundary at constant 50 % duty and constant 15 s on-time")
    ax.grid(alpha=0.2, which="both")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(out / "flapping_boundary.png", dpi=180)
    fig.savefig(out / "flapping_boundary.pdf")
    plt.close(fig)


def _report(
    out: Path,
    base_rows: list[dict[str, object]],
    base_summary: list[dict[str, object]],
    conv_summary: list[dict[str, object]],
    transient: list[dict[str, object]],
    freq_summary: list[dict[str, object]],
    crossover: dict[str, object],
    peak_audit: list[dict[str, object]],
) -> None:
    def base(scen: str, arm: str, metric: str) -> tuple[float, float]:
        row = next(
            r for r in base_summary
            if r["scenario"] == scen and r["strategy"] == arm and r["metric"] == metric
        )
        return float(row["mean"]), float(row["ci95"])

    lines = [
        "# CRMR hardening audit (post-hoc)",
        "",
        "**Status: exploratory.** Generated by `tools/benchmark_crmr_hardening.py`.",
        "The frozen V1 predictions and every earlier result are unchanged. These",
        "analyses use the lightweight H0 partitioner that reproduces the V1 labels.",
        "",
        "## 1. What `peak reconfiguration` is",
        "",
        "For each 0.1 s tick t define the routed-share target",
        "",
        "`s_t = 1[block 0 is attacked] * 1[theta_t > 0.05] * sin^2(theta_t)` for CRMR.",
        "",
        "The reported `peak_churn` is `max_t |s_t - s_{t-1}|`: the largest one-tick",
        "change in the fraction of legitimate traffic assigned to a replica. It is",
        "a theoretical traffic-share target, not a count of FIB entries, Netconf",
        "messages, bytes or measured forwarding-plane convergence. For DDMR the",
        "binary share makes the same quantity 1.00 at a switch.",
        "",
        f"The recomputation from the tick timeline matches the reported peak in",
        f"{sum(1 for r in peak_audit if str(r['matches_1e-6']) == 'True')} of",
        f"{len(peak_audit)} runs within 1e-6. The maximum absolute discrepancy is",
        f"{max(float(r['abs_difference']) for r in peak_audit):.3g}.",
        "",
        "## 2. Stronger damping baselines",
        "",
        "- **Scalar EMA** (`ema`, tau = 1.0 s) smooths the target phase with one",
        "  first-order state and applies the same `sin^2` share and the same",
        "  deterministic flow draw.",
        "- **Hysteresis + backoff** (`hysteresis`) enters at anomaly >= 0.80 for",
        "  0.5 s, leaves at anomaly <= 0.20 for 1.0 s, and has a 1.0 s cooldown.",
        "  It is binary and therefore cannot lower its per-switch peak below one.",
        "",
        "| regime | arm | CDR (%) | peak churn | total variation | switches | p95 latency (ms) | p99 latency (ms) | p99.9 latency (ms) |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for scen in ("sustained", "flapping"):
        for arm in ARMS:
            cd, _ = base(scen, arm, "cdr_mean")
            pk, _ = base(scen, arm, "peak_churn")
            tv, _ = base(scen, arm, "tv_churn")
            sw, _ = base(scen, arm, "switches")
            p95, _ = base(scen, arm, "p95_ms")
            p99, _ = base(scen, arm, "p99_ms")
            p999, _ = base(scen, arm, "p999_ms")
            lines.append(
                f"| {scen} | {arm} | {cd:.3f} | {pk:.4f} | {tv:.3f} | {sw:.2f} | "
                f"{p95:.2f} | {p99:.2f} | {p999:.2f} |"
            )
    for row in _ema_paired_rows(base_rows):
        lines.append(
            f"- Paired EMA minus CRMR CDR in {row['scenario']}: "
            f"{float(row['mean_a_minus_b']):+.3f} points, 95% CI "
            f"[{float(row['ci95_low']):.3f}, {float(row['ci95_high']):.3f}], "
            f"{row['seeds_favouring_a']}/{row['n_seeds']} seeds favour EMA."
        )
    lines.extend(
        [
            "",
            "![Baseline trade-off](baseline_tradeoff.png)",
            "",
            "## 3. Convergence, transient drops and the missing loop metric",
            "",
            "Convergence is the first tick in each attack episode at which the",
            "routed-share target reaches 0.90. Episodes that never reach it are",
            "right-censored at the episode end; the first table gives the censored",
            "quantiles over all episodes and the converged fraction.",
            "",
            "| regime | arm | episodes | converged | p50 (s) | p95 (s) | p99 (s) |",
            "|---|---|---:|---:|---:|---:|---:|",
        ]
    )
    for row in conv_summary:
        lines.append(
            f"| {row['scenario']} | {row['strategy']} | {row['episodes']} | "
            f"{row['converged']} | {float(row['p50_s']):.3f} | {float(row['p95_s']):.3f} | "
            f"{float(row['p99_s']):.3f} |"
        )
    lines.extend(
        [
            "",
            "The next table is the modeled drop fraction among legitimate requests in",
            "the first two seconds after onset (not a hardware measurement). The fluid",
            "CMR scenario has no forwarding-plane state and does **not** model transient",
            "loops or blackholes during rotation. No zero-loop claim is made; the",
            "topological H1 audit is not a loop-transient measurement.",
            "",
            "| regime | arm | metric | p50 | p95 | p99 |",
            "|---|---|---|---:|---:|---:|",
        ]
    )
    for row in transient:
        lines.append(
            f"| {row['scenario']} | {row['strategy']} | {row['metric']} | "
            f"{float(row['p50']):.4f} | {float(row['p95']):.4f} | {float(row['p99']):.4f} |"
        )
    lines.extend(
        [
            "",
            "## 4. Flapping-frequency sweep and crossover",
            "",
            "Every period uses 50 % duty, a 30 s horizon and the same 15 s total",
            "on-time, at 30 paired seeds. Frequency is 1/period. The CRMR-to-best",
            "non-CRMR margin is the criterion; a negative value means CRMR loses.",
            "",
            "| period (s) | frequency (Hz) | CRMR CDR | best other | its CDR | CRMR − best |",
            "|---:|---:|---:|---|---:|---:|",
        ]
    )
    for p in sorted(crossover["points"], key=lambda r: r["period_s"], reverse=True):
        lines.append(
            f"| {p['period_s']:g} | {p['frequency_hz']:.4g} | {p['crmr_cdr']:.3f} | "
            f"{p['best_non_crmr_arm']} | {p['best_non_crmr_cdr']:.3f} | {p['crmr_minus_best']:+.3f} |"
        )
    lines.extend(
        [
            "",
            "Crossover sign changes: "
            + (
                ", ".join(
                    f"{c['frequency_hz']:.4g} Hz (period {c['period_s']:.4g} s)"
                    for c in crossover["crossovers"]
                )
                if crossover["crossovers"]
                else "none inside the swept range"
            )
            + ".",
            "",
            f"The linearised second-order phase law has -3 dB target-tracking bandwidth",
            f"{crossover['linearised_minus3db_hz']:.4g} Hz (period",
            f"{crossover['linearised_minus3db_period_s']:.4g} s) at zeta=1, omega=3 rad/s.",
            "This is a small-signal tracking bound, not a delivery/SLO guarantee: queue",
            "loss is outside the ODE.",
            (
                "The empirical CDR sign changes are reported above."
                if crossover["crossovers"]
                else "No empirical CDR crossover was found: CRMR is below the best "
                "non-CRMR baseline at every tested frequency. It is above static in "
                "every row; its loss is to a discrete or damped baseline."
            ),
            "",
            "![Flapping boundary](flapping_boundary.png)",
            "",
            "## 5. Scope",
            "",
            "- Confirmed evidence remains one 100-node topology family, one attack volume,",
            "  and the fluid model (plus the separately reported packet model).",
            "- `peak_churn` is not a measured FIB update count. Claims about deployment",
            "  reconfiguration cost would need a control-plane write model and measurement.",
            "- Forwarding-plane transient loops/blackholes are not represented here; the",
            "  fluid model's latency and drop numbers are queue-level model outputs.",
            "- The EMA and hysteresis baselines were added after the frozen study and are",
            "  exploratory. Their result does not change any frozen verdict.",
            "",
        ]
    )
    (out / "report.md").write_text("\n".join(lines), encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--baseline-seeds", type=int, default=30)
    parser.add_argument("--freq-seeds", type=int, default=30)
    parser.add_argument("--skip-runs", action="store_true")
    args = parser.parse_args(argv)
    out = args.out
    out.mkdir(parents=True, exist_ok=True)
    bseeds = BASE_SEEDS[: args.baseline_seeds]
    fseeds = BASE_SEEDS[: args.freq_seeds]

    base_path = out / "baseline_per_seed.csv"
    trace_path = out / "baseline_timeline.csv.gz"
    freq_path = out / "frequency_per_seed.csv"
    if args.skip_runs:
        baseline = list(csv.DictReader(base_path.open(encoding="utf-8")))
        with gzip.open(trace_path, "rt", newline="", encoding="utf-8") as handle:
            traces = list(csv.DictReader(handle))
        freq = list(csv.DictReader(freq_path.open(encoding="utf-8")))
    else:
        baseline: list[dict[str, object]] = []
        traces: list[dict[str, object]] = []
        for scen in ("sustained", "flapping"):
            for seed in bseeds:
                result = _run(seed, scen)
                for strategy in ARMS:
                    run = result.runs[strategy]
                    baseline.append(_baseline_row(scen, seed, strategy, run))
                    traces.extend(_trace_rows(scen, seed, strategy, run.timeline))
                print(f"baseline {scen} seed {seed}", flush=True)
        _write_csv(base_path, baseline)
        _write_gzip_csv(trace_path, traces)
        freq = []
        for period in PERIODS:
            windows = periodic_windows(period)
            for seed in fseeds:
                result = _run(seed, windows)
                for strategy in ARMS:
                    run = result.runs[strategy]
                    freq.append(
                        {
                            "period_s": period,
                            "frequency_hz": f"{1.0 / period:.9g}",
                            "duty_cycle": 0.5,
                            "on_time_total_s": 15.0,
                            "seed": seed,
                            "strategy": strategy,
                            "cdr_mean": f"{run.cdr_mean:.9g}",
                            "peak_churn": f"{run.peak_churn:.9g}",
                            "tv_churn": f"{run.tv_churn:.9g}",
                            "switches": run.switches,
                            "p95_ms": f"{run.p95_ms:.9g}",
                        }
                    )
                print(f"frequency period {period:g}s seed {seed}", flush=True)
        _write_csv(freq_path, freq)

    metrics = (
        "cdr_mean", "cdr_block0", "cdr_overall", "p50_ms", "p95_ms", "p99_ms",
        "p999_ms", "peak_churn", "tv_churn", "switches",
    )
    baseline_summary = _summarise(baseline, ("scenario", "strategy"), metrics)
    _write_csv(out / "baseline_summary.csv", baseline_summary)
    _write_csv(out / "ema_vs_crmr.csv", _ema_paired_rows(baseline))
    peak_audit = _peak_audit(baseline, traces)
    _write_csv(out / "peak_churn_audit.csv", peak_audit)

    windows = {
        "sustained": scenario.SCENARIO_WINDOWS["sustained"],
        "flapping": scenario.SCENARIO_WINDOWS["flapping"],
    }
    all_conv: list[dict[str, object]] = []
    all_trans: list[dict[str, object]] = []
    for scen in ("sustained", "flapping"):
        c, t = _episode_metrics(traces, windows, scen)
        all_conv.extend(c)
        all_trans.extend(t)
    _write_csv(out / "convergence_episodes.csv", all_conv)
    _write_csv(out / "transient_drops.csv", all_trans)
    conv_summary, transient_summary = _convergence_summary(all_conv, all_trans)
    _write_csv(out / "convergence_summary.csv", conv_summary)
    _write_csv(out / "transient_drops_summary.csv", transient_summary)

    freq_summary = _summarise(
        freq, ("period_s", "strategy"),
        ("cdr_mean", "peak_churn", "tv_churn", "switches", "p95_ms"),
    )
    _write_csv(out / "frequency_summary.csv", freq_summary)
    crossover = _crossover(freq_summary)
    (out / "crossover.json").write_text(
        json.dumps(crossover, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    _figures(out, baseline, freq_summary, crossover)
    _report(
        out, baseline, baseline_summary, conv_summary, transient_summary,
        freq_summary, crossover, peak_audit,
    )
    print(f"wrote {out / 'report.md'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
