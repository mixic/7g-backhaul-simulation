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

"""Post-hoc statistical and causal hardening of the bio-control paper.

The frozen M4 rows and predictions are read-only inputs. This script appends:

* paired confidence intervals and TOST sensitivity analyses;
* a 30-seed, controller-level telemetry trace of the OEF, MKB and combined
  arms, used to diagnose the 48.2 % dual-actuator collapse;
* a drop-rate-trigger OEF ablation; and
* a low-rate continuous and a low-rate pulsed attack.

None of these is a replacement for a frozen hypothesis. They are exploratory
analyses, labelled as such in the generated report and in the paper.

Run with the repository virtual environment:

    python tools/bio_control_hardening.py
    python tools/bio_control_hardening.py --skip-runs   # reductions only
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
from scipy import signal, stats

REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from run_m4_experiments import ARMS as FROZEN_ARMS  # noqa: E402
from run_m4_experiments import _cfg, _seeds  # noqa: E402
from simulation.surgical.config import (  # noqa: E402
    MKB,
    MKB_NO_OEF,
    OEF,
    OEF_QUEUE,
    STATIC_ISO,
    SURGICAL,
)
from simulation.surgical.link import BULK  # noqa: E402
from simulation.surgical.network import SimRun  # noqa: E402
from simulation.surgical.sim import run_and_score  # noqa: E402

DEFAULT_OUT = REPO / "results" / "bio-control-hardening"
RAW = REPO / "results" / "m4" / "final_benchmark_raw.csv"
TICK_S = 0.2
SHOCK = (30.0, 41.0)

TRACE_ARMS = (
    ("m4_oef", OEF),
    ("m4_mkb", MKB_NO_OEF),
    ("m4_combined", MKB),
)

# A declared, conservative smallest effect of interest (SESOI) for the two
# null contrasts. Sensitivity margins are reported as well: the conclusion
# must not depend on a favourable choice of margin.
EQUIVALENCE = (
    {
        "a": "m4_oef",
        "b": "static_isolation",
        "metric": "Legitimate_Goodput_CMRO2",
        "unit": "proportion",
        "contrast": "OEF minus static isolation",
        "sesoi": 0.02,
        "sensitivity": (0.05, 0.10),
    },
    {
        "a": "m4_mkb",
        "b": "m3_surgical_1d",
        "metric": "Peak_State_Change_Speed",
        "unit": "state-units/s",
        "contrast": "4-D MKB minus 1-D limiter",
        "sesoi": 22.204,
        "sensitivity": (44.408, 50.0),
    },
)


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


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


def _write_gzip_csv(path: Path, rows: Iterable[dict[str, object]]) -> None:
    rows = list(rows)
    path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(path, "wt", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def _mean_ci(values: Iterable[float]) -> tuple[float, float]:
    array = np.asarray(list(values), dtype=float)
    array = array[np.isfinite(array)]
    if not len(array):
        return float("nan"), float("nan")
    if len(array) == 1:
        return float(array.mean()), 0.0
    return float(array.mean()), float(1.96 * array.std(ddof=1) / math.sqrt(len(array)))


def _paired(values_a: list[float], values_b: list[float]) -> dict[str, float]:
    """Paired difference a-b, its t interval, and two one-sided TOST p-values."""
    a = np.asarray(values_a, dtype=float)
    b = np.asarray(values_b, dtype=float)
    if a.shape != b.shape or a.ndim != 1 or len(a) < 2:
        raise ValueError("paired contrast needs two equal vectors with n >= 2")
    diff = a - b
    n = len(diff)
    mean_diff = float(diff.mean())
    sd = float(diff.std(ddof=1))
    se = sd / math.sqrt(n)
    df = n - 1
    tcrit95 = float(stats.t.ppf(0.975, df))
    tcrit90 = float(stats.t.ppf(0.95, df))
    t_stat = mean_diff / se if se > 0 else math.copysign(math.inf, mean_diff)
    p = float(2.0 * stats.t.sf(abs(t_stat), df)) if se > 0 else float("nan")
    return {
        "mean_a": float(a.mean()),
        "mean_b": float(b.mean()),
        "mean_diff": mean_diff,
        "sd_diff": sd,
        "se_diff": se,
        "n": n,
        "df": df,
        "t": t_stat,
        "p_two_sided": p,
        "ci95_low": mean_diff - tcrit95 * se,
        "ci95_high": mean_diff + tcrit95 * se,
        "ci90_tost_low": mean_diff - tcrit90 * se,
        "ci90_tost_high": mean_diff + tcrit90 * se,
    }


def _tost(diff: float, se: float, df: int, margin: float) -> tuple[float, bool]:
    """TOST p-value and decision for |difference| < margin."""
    if se <= 0:
        return (0.0 if abs(diff) < margin else 1.0), abs(diff) < margin
    # H0_lower: diff <= -margin; H0_upper: diff >= margin.
    t_lower = (diff + margin) / se
    t_upper = (diff - margin) / se
    p_lower = float(stats.t.sf(t_lower, df))
    p_upper = float(stats.t.cdf(t_upper, df))
    p_tost = max(p_lower, p_upper)
    return p_tost, p_tost < 0.05


def equivalence_rows(raw_path: Path = RAW) -> list[dict[str, object]]:
    rows = _read_csv(raw_path)
    by: dict[tuple[str, int], dict[str, str]] = {}
    for row in rows:
        by[(row["arm"], int(row["seed"]))] = row
    seeds = sorted({int(row["seed"]) for row in rows})

    out: list[dict[str, object]] = []
    for spec in EQUIVALENCE:
        a = [float(by[(spec["a"], seed)][spec["metric"]]) for seed in seeds]
        b = [float(by[(spec["b"], seed)][spec["metric"]]) for seed in seeds]
        stat = _paired(a, b)
        margins = (spec["sesoi"], *spec["sensitivity"])
        for i, margin in enumerate(margins):
            p_tost, passes = _tost(
                stat["mean_diff"], stat["se_diff"], int(stat["df"]), float(margin)
            )
            out.append(
                {
                    "contrast": spec["contrast"],
                    "metric": spec["metric"],
                    "unit": spec["unit"],
                    "n": stat["n"],
                    "mean_a": f"{stat['mean_a']:.9g}",
                    "mean_b": f"{stat['mean_b']:.9g}",
                    "paired_diff": f"{stat['mean_diff']:.9g}",
                    "ci95_low": f"{stat['ci95_low']:.9g}",
                    "ci95_high": f"{stat['ci95_high']:.9g}",
                    "p_two_sided": f"{stat['p_two_sided']:.9g}",
                    "margin": f"{margin:.9g}",
                    "margin_role": "declared SESOI" if i == 0 else "sensitivity",
                    "tost_p": f"{p_tost:.9g}",
                    "tost_pass_0p05": passes,
                    "min_margin_passing_tost": f"{max(abs(stat['ci90_tost_low']), abs(stat['ci90_tost_high'])):.9g}",
                }
            )
    return out


def _trace_factory(holder: dict[str, object]):
    """A SimRun factory that records controller state after every control tick."""

    def factory(cfg):
        sim = SimRun(cfg)
        controller = sim.controller
        trace: list[dict[str, float]] = []
        previous_spikes = 0
        original = controller.on_tick

        def wrapped(t, obs):
            nonlocal previous_spikes
            original(t, obs)
            state = controller.state_series[-1] if controller.state_series else None
            govs = list(getattr(controller, "oef_govs", {}).values())
            weights = [
                sim.states[n].policy.weights.get(BULK, 1.0)
                for n in range(sim.topo.n_nodes)
            ]
            active = [
                (n, e.get("cls"))
                for n, e in getattr(controller, "active", {}).items()
                if e.get("phase") == "in"
            ]
            isolated = [
                sim.states[n].policy.weights.get(cls, 1.0)
                for n, cls in active
                if cls is not None
            ]
            caps = {n: sim.topo.node_cap[n] / 8.0 for n in range(sim.topo.n_nodes)}
            queues = [
                sim.tele[n].queued_bytes / caps[n] if caps[n] > 0 else 0.0
                for n in range(sim.topo.n_nodes)
            ]
            spikes = getattr(controller, "mkb_spikes", [])
            now_spikes = len(spikes) - previous_spikes
            previous_spikes = len(spikes)
            pressure = list(sim.node_pressure.values())
            trace.append(
                {
                    "t": float(t),
                    "mean_oef": float(np.mean([g.value for g in govs])) if govs else 0.0,
                    "max_oef": float(max([g.value for g in govs], default=0.0)),
                    "mean_oef_velocity_abs": float(
                        np.mean([abs(g.vel) for g in govs])
                    )
                    if govs
                    else 0.0,
                    "mean_oef_target": float(
                        np.mean([g.target for g in govs])
                    )
                    if govs
                    else 0.0,
                    "mean_bulk_weight": float(np.mean(weights)),
                    "max_bulk_weight": float(max(weights)),
                    "mkb_spikes_tick": int(now_spikes),
                    "active_isolated": int(len(active)),
                    "isolated_weight_mean": float(np.mean(isolated)) if isolated else 1.0,
                    "queue_seconds_mean": float(np.mean(queues)),
                    "queue_bytes_max": float(
                        max((sim.tele[n].queued_bytes for n in sim.tele), default=0.0)
                    ),
                    "pressure_mean": float(np.mean(pressure)) if pressure else 0.0,
                    "pressure_max": float(max(pressure, default=0.0)),
                    "state_util_mean": float(state[1]) if state is not None else 0.0,
                    "state_queue_dim_mean": float(state[2]) if state is not None else 0.0,
                    "state_loss_mean": float(state[3]) if state is not None else 0.0,
                    "edits_cumulative": int(len(sim.ledger.edits)),
                }
            )

        controller.on_tick = wrapped
        holder["sim"] = sim
        holder["trace"] = trace
        return sim

    return factory


def trace_rows(seeds: list[int]) -> tuple[list[dict[str, object]], list[dict[str, object]]]:
    ticks: list[dict[str, object]] = []
    runs: list[dict[str, object]] = []
    for arm, controller in TRACE_ARMS:
        for seed in seeds:
            holder: dict[str, object] = {}
            result = run_and_score(
                _cfg(seed, controller), sim_factory=_trace_factory(holder)
            )
            rows = holder["trace"]
            assert isinstance(rows, list)
            for row in rows:
                ticks.append(
                    {
                        "arm": arm,
                        "seed": seed,
                        **{key: f"{value:.9g}" if isinstance(value, float) else value
                           for key, value in row.items()},
                    }
                )
            shock = [
                r for r in rows
                if SHOCK[0] <= r["t"] < SHOCK[1]
            ]
            pre = [r for r in rows if 10.0 <= r["t"] < SHOCK[0]]
            runs.append(
                {
                    "arm": arm,
                    "seed": seed,
                    "goodput_shock": f"{result['goodput_shock']:.9g}",
                    "edits_total": int(result["edits"]),
                    "false_positive_edits": int(
                        (np.asarray(result["edit_times"]) < SHOCK[0] - 0.5).sum()
                    ),
                    "mkb_spike_count": int(result.get("mkb_spike_count", 0)),
                    "mkb_spikes_pre_attack": int(sum(r["mkb_spikes_tick"] for r in pre)),
                    "oef_peak": f"{result.get('oef_peak', 0.0):.9g}",
                    "transit_drop_rate": f"{1.0 - result['gp_other']:.9g}",
                    "mean_oef_shock": f"{np.mean([r['mean_oef'] for r in shock]):.9g}",
                    "max_oef_shock": f"{max(r['max_oef'] for r in shock):.9g}",
                    "mean_bulk_weight_shock": f"{np.mean([r['mean_bulk_weight'] for r in shock]):.9g}",
                    "mean_queue_seconds_shock": f"{np.mean([r['queue_seconds_mean'] for r in shock]):.9g}",
                    "max_queue_bytes_shock": f"{max(r['queue_bytes_max'] for r in shock):.9g}",
                    "mean_active_isolated_shock": f"{np.mean([r['active_isolated'] for r in shock]):.9g}",
                }
            )
    return ticks, runs


def _aggregate_runs(runs: list[dict[str, object]]) -> list[dict[str, object]]:
    by_arm: dict[str, list[dict[str, object]]] = defaultdict(list)
    for row in runs:
        by_arm[str(row["arm"])].append(row)
    out: list[dict[str, object]] = []
    excluded = {"arm", "seed"}
    for arm in sorted(by_arm):
        row = next(r for r in runs if r["arm"] == arm)
        for key in row:
            if key in excluded:
                continue
            values = [float(r[key]) for r in by_arm[arm] if r[key] != ""]
            center, ci = _mean_ci(values)
            out.append(
                {
                    "arm": arm,
                    "metric": key,
                    "mean": f"{center:.9g}",
                    "ci95": f"{ci:.9g}",
                    "min": f"{min(values):.9g}",
                    "max": f"{max(values):.9g}",
                    "n": len(values),
                }
            )
    return out


def _aggregate_ticks(ticks: list[dict[str, object]]) -> list[dict[str, object]]:
    numeric = [
        "mean_oef", "max_oef", "mean_oef_velocity_abs", "mean_oef_target",
        "mean_bulk_weight", "max_bulk_weight", "mkb_spikes_tick",
        "active_isolated", "isolated_weight_mean", "queue_seconds_mean",
        "queue_bytes_max", "pressure_mean", "pressure_max", "state_util_mean",
        "state_queue_dim_mean", "state_loss_mean", "edits_cumulative",
    ]
    grouped: dict[tuple[str, str], list[dict[str, object]]] = defaultdict(list)
    for row in ticks:
        grouped[(str(row["arm"]), str(row["t"]))].append(row)
    out: list[dict[str, object]] = []
    for (arm, t), rows in sorted(grouped.items(), key=lambda kv: (kv[0][0], float(kv[0][1]))):
        row_out: dict[str, object] = {"arm": arm, "t": t}
        for key in numeric:
            center, ci = _mean_ci([float(r[key]) for r in rows])
            row_out[key] = f"{center:.9g}"
            row_out[f"{key}_ci95"] = f"{ci:.9g}"
        out.append(row_out)
    return out


def _lag_correlation(ticks: list[dict[str, object]], arm: str, lo: float, hi: float) -> dict[str, object]:
    """Correlate a positive OEF weight change with later MKB spikes.

    Positive lag k means the OEF change at tick t-k precedes a spike at t by
    k ticks. A peak at positive lag is evidence that actuator motion precedes
    the vector trigger; a peak at negative lag is the reverse.
    """
    seeds = sorted({int(r["seed"]) for r in ticks if r["arm"] == arm})
    usable: list[tuple[np.ndarray, np.ndarray]] = []
    for seed in seeds:
        rows = [
            r for r in ticks
            if r["arm"] == arm and int(r["seed"]) == seed and lo <= float(r["t"]) < hi
        ]
        if len(rows) < 10:
            continue
        w = np.asarray([float(r["mean_bulk_weight"]) for r in rows])
        y = np.asarray([float(r["mkb_spikes_tick"]) for r in rows])
        x = np.maximum(0.0, np.diff(w, prepend=w[0]))
        if x.std() > 0 and y.std() > 0:
            usable.append((x, y))
    lags = list(range(-10, 11))
    corr_rows: list[dict[str, object]] = []
    for lag in lags:
        values: list[float] = []
        for x, y in usable:
            if lag >= 0:
                a, b = x[: len(x) - lag], y[lag:]
            else:
                a, b = x[-lag:], y[: len(y) + lag]
            if len(a) >= 5 and a.std() > 0 and b.std() > 0:
                values.append(float(np.corrcoef(a, b)[0, 1]))
        corr_rows.append(
            {
                "arm": arm,
                "window_start_s": lo,
                "window_end_s": hi,
                "lag_ticks": lag,
                "lag_s": f"{lag * TICK_S:.3g}",
                "mean_corr": f"{np.mean(values):.9g}" if values else "",
                "n_seeds": len(values),
            }
        )
    finite = [r for r in corr_rows if r["mean_corr"] != ""]
    peak = max(finite, key=lambda r: abs(float(r["mean_corr"])))
    return {
        "arm": arm,
        "lo": lo,
        "hi": hi,
        "peak_lag_ticks": int(peak["lag_ticks"]),
        "peak_lag_s": float(peak["lag_s"]),
        "peak_corr": float(peak["mean_corr"]),
        "usable_seeds": len(usable),
    }


def _spectral_rows(ticks: list[dict[str, object]]) -> list[dict[str, object]]:
    """Mean Hann-windowed periodogram of controller/queue traces in two windows."""
    specs = [
        ("m4_oef", 10.0, 30.0, "mean_oef"),
        ("m4_mkb", 10.0, 30.0, "queue_seconds_mean"),
        ("m4_combined", 10.0, 30.0, "mean_oef"),
        ("m4_combined", 10.0, 30.0, "queue_seconds_mean"),
        ("m4_combined", 30.0, 41.0, "mean_oef"),
        ("m4_combined", 30.0, 41.0, "queue_seconds_mean"),
    ]
    out: list[dict[str, object]] = []
    for arm, lo, hi, field in specs:
        seeds = sorted({int(r["seed"]) for r in ticks if r["arm"] == arm})
        powers: list[np.ndarray] = []
        freqs: np.ndarray | None = None
        for seed in seeds:
            rows = [
                r for r in ticks
                if r["arm"] == arm and int(r["seed"]) == seed
                and lo <= float(r["t"]) < hi
            ]
            if len(rows) < 20:
                continue
            x = np.asarray([float(r[field]) for r in rows], dtype=float)
            x = signal.detrend(x, type="linear")
            x = x * signal.windows.hann(len(x))
            f = np.fft.rfftfreq(len(x), d=TICK_S)
            p = np.abs(np.fft.rfft(x)) ** 2
            if freqs is None:
                freqs = f
            if len(f) == len(freqs):
                powers.append(p)
        if freqs is None or not powers:
            continue
        mean_power = np.mean(np.asarray(powers), axis=0)
        mask = freqs >= 0.05
        candidates = np.where(mask)[0]
        peak_index = int(candidates[np.argmax(mean_power[mask])])
        for i, f in enumerate(freqs):
            if f <= 0:
                continue
            out.append(
                {
                    "arm": arm,
                    "window_start_s": lo,
                    "window_end_s": hi,
                    "variable": field,
                    "frequency_hz": f"{f:.9g}",
                    "period_s": f"{1.0 / f:.9g}" if f > 0 else "",
                    "mean_power": f"{mean_power[i]:.9g}",
                    "power_fraction": f"{mean_power[i] / mean_power[mask].sum():.9g}",
                    "is_peak": i == peak_index,
                }
            )
    return out


def _mechanism_summary(
    ticks: list[dict[str, object]], runs: list[dict[str, object]], out_dir: Path
) -> dict[str, object]:
    by = {(str(r["arm"]), int(r["seed"])): r for r in runs}
    seeds = sorted({int(r["seed"]) for r in runs})

    def paired(metric: str, a: str, b: str) -> dict[str, object]:
        return _paired(
            [float(by[(a, s)][metric]) for s in seeds],
            [float(by[(b, s)][metric]) for s in seeds],
        )

    lags = [
        _lag_correlation(ticks, "m4_combined", 10.0, 30.0),
        _lag_correlation(ticks, "m4_combined", 30.0, 41.0),
    ]
    summary: dict[str, object] = {
        "status": "post-hoc exploratory; frozen M4 rows unchanged",
        "n_seeds": len(seeds),
        "dual_actuator_vs_mkb_goodput": paired("goodput_shock", "m4_combined", "m4_mkb"),
        "dual_actuator_vs_oef_goodput": paired("goodput_shock", "m4_combined", "m4_oef"),
        "dual_actuator_vs_mkb_queue_seconds": paired(
            "mean_queue_seconds_shock", "m4_combined", "m4_mkb"
        ),
        "dual_actuator_vs_oef_queue_seconds": paired(
            "mean_queue_seconds_shock", "m4_combined", "m4_oef"
        ),
        "lag_correlation": lags,
    }
    for arm in ("m4_oef", "m4_mkb", "m4_combined"):
        rr = [r for r in runs if r["arm"] == arm]
        summary[f"{arm}_false_positive_edits_mean"] = float(
            np.mean([float(r["false_positive_edits"]) for r in rr])
        )
        summary[f"{arm}_mkb_spikes_pre_attack_mean"] = float(
            np.mean([float(r["mkb_spikes_pre_attack"]) for r in rr])
        )
        summary[f"{arm}_mean_active_isolated_shock"] = float(
            np.mean([float(r["mean_active_isolated_shock"]) for r in rr])
        )
    (out_dir / "mechanism.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return summary


def _figure_equivalence(out_dir: Path, eq: list[dict[str, object]]) -> None:
    primary = [r for r in eq if r["margin_role"] == "declared SESOI"]
    fig, axes = plt.subplots(1, 2, figsize=(8.2, 2.8))
    for ax, row, scale, label in (
        (axes[0], primary[0], 100.0, "Goodput difference (pp)"),
        (axes[1], primary[1], 1.0, "Burst-speed difference (state-units/s)"),
    ):
        d = float(row["paired_diff"]) * scale
        lo = float(row["ci95_low"]) * scale
        hi = float(row["ci95_high"]) * scale
        margin = float(row["margin"]) * scale
        ax.errorbar([0], [d], yerr=[[d - lo], [hi - d]], fmt="o", capsize=6, color="#1f4e79")
        ax.axhline(0, color="black", lw=0.8)
        ax.axhline(margin, color="#b22222", ls="--", lw=0.9)
        ax.axhline(-margin, color="#b22222", ls="--", lw=0.9)
        ax.set_xlim(-1, 1)
        ax.set_xticks([])
        ax.set_ylabel(label)
        ax.set_title("95% CI; dashed = declared SESOI")
    fig.suptitle("Paired null contrasts: confidence bounds and declared SESOI")
    fig.tight_layout()
    fig.savefig(out_dir / "equivalence_ci.png", dpi=180)
    fig.savefig(out_dir / "equivalence_ci.pdf")
    plt.close(fig)


def _figure_mechanism(out_dir: Path, aggregate: list[dict[str, object]]) -> None:
    arms = ("m4_oef", "m4_mkb", "m4_combined")
    styles = {"m4_oef": "#1f77b4", "m4_mkb": "#2ca02c", "m4_combined": "#d62728"}
    labels = {"m4_oef": "OEF actuator", "m4_mkb": "4-D trigger only", "m4_combined": "combined"}
    rows = [r for r in aggregate if r["arm"] in arms]
    fig, axes = plt.subplots(3, 1, figsize=(8.2, 8.0), sharex=True)
    for arm in arms:
        rr = [r for r in rows if r["arm"] == arm]
        t = [float(r["t"]) for r in rr]
        for ax, field, ylabel in (
            (axes[0], "mean_oef", "mean OEF actuator level"),
            (axes[1], "mkb_spikes_tick", "MKB triggers per tick"),
            (axes[2], "queue_seconds_mean", "mean queue occupancy (s of capacity)"),
        ):
            ax.plot(t, [float(r[field]) for r in rr], color=styles[arm], label=labels[arm], lw=1.3)
    for ax in axes:
        ax.axvspan(30, 40, color="#888888", alpha=0.12)
        ax.axvline(30, color="#555555", ls=":", lw=0.9)
        ax.grid(alpha=0.2)
    axes[0].set_ylabel("actuator level")
    axes[1].set_ylabel("triggers / tick")
    axes[2].set_ylabel("mean queue (s)")
    axes[2].set_xlabel("simulation time (s); shaded = DDoS")
    axes[0].legend(ncol=3, fontsize=8)
    axes[0].set_title("Closed-loop mechanism of the dual-actuator collapse (30-seed means)")
    fig.tight_layout()
    fig.savefig(out_dir / "dual_actuator_mechanism.png", dpi=180)
    fig.savefig(out_dir / "dual_actuator_mechanism.pdf")
    plt.close(fig)


WORKLOAD_ARMS = (
    ("static_isolation", STATIC_ISO),
    ("m3_surgical_1d", SURGICAL),
    ("m4_oef", OEF),
    ("m4_mkb", MKB_NO_OEF),
    ("m4_oef_queue", OEF_QUEUE),
    ("m4_combined", MKB),
)
LOW_RATE = 30_000.0
PULSES = tuple((30.0 + 2.0 * i, 31.0 + 2.0 * i) for i in range(6))


def workload_rows(seeds: list[int]) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for workload in ("continuous_low_rate", "pulsed_low_rate"):
        for arm, controller in WORKLOAD_ARMS:
            for seed in seeds:
                cfg = _cfg(seed, controller).child(
                    attack_rate=LOW_RATE,
                    attack_pulses=PULSES if workload == "pulsed_low_rate" else (),
                )
                if controller == OEF_QUEUE:
                    cfg = cfg.child(oef_signal="queue")
                result = run_and_score(cfg)
                false_positives = (
                    0
                    if arm == "static_isolation"
                    else int((np.asarray(result["edit_times"]) < SHOCK[0] - 0.5).sum())
                )
                rows.append(
                    {
                        "workload": workload,
                        "arm": arm,
                        "seed": seed,
                        "attack_rate_rps": LOW_RATE,
                        "pulses": len(PULSES) if workload == "pulsed_low_rate" else 1,
                        "goodput_shock": f"{result['goodput_shock']:.9g}",
                        "transit_drop_rate": f"{1.0 - result['gp_other']:.9g}",
                        "edits": int(result["edits"]),
                        "false_positive_edits": false_positives,
                        "oef_peak": f"{result.get('oef_peak', 0.0):.9g}",
                        "mkb_spike_count": int(result.get("mkb_spike_count", 0)),
                    }
                )
                print(
                    f"{workload} {arm} seed {seed}: goodput={result['goodput_shock']:.3f} "
                    f"edits={result['edits']}",
                    flush=True,
                )
    return rows


def queue_reference_rows(seeds: list[int]) -> list[dict[str, object]]:
    """The queue trigger on the original 300k rps volumetric shockwave."""
    rows: list[dict[str, object]] = []
    for seed in seeds:
        cfg = _cfg(seed, OEF_QUEUE).child(oef_signal="queue")
        result = run_and_score(cfg)
        rows.append(
            {
                "arm": "m4_oef_queue",
                "seed": seed,
                "goodput_shock": f"{result['goodput_shock']:.9g}",
                "transit_drop_rate": f"{1.0 - result['gp_other']:.9g}",
                "edits": int(result["edits"]),
                "oef_peak": f"{result.get('oef_peak', 0.0):.9g}",
            }
        )
    return rows


def _aggregate_workload(rows: list[dict[str, object]]) -> list[dict[str, object]]:
    out: list[dict[str, object]] = []
    for workload in sorted({str(r["workload"]) for r in rows}):
        for arm in sorted({str(r["arm"]) for r in rows if r["workload"] == workload}):
            rr = [r for r in rows if r["workload"] == workload and r["arm"] == arm]
            for key in (
                "goodput_shock", "transit_drop_rate", "edits",
                "false_positive_edits", "oef_peak", "mkb_spike_count",
            ):
                vals = [float(r[key]) for r in rr]
                m, ci = _mean_ci(vals)
                out.append(
                    {
                        "workload": workload,
                        "arm": arm,
                        "metric": key,
                        "mean": f"{m:.9g}",
                        "ci95": f"{ci:.9g}",
                        "n": len(vals),
                    }
                )
    return out


def _report(
    out_dir: Path,
    eq: list[dict[str, object]],
    agg_runs: list[dict[str, object]],
    aggregate: list[dict[str, object]],
    mechanism: dict[str, object],
    workload_agg: list[dict[str, object]],
    queue_ref: list[dict[str, object]],
) -> None:
    def get(rows: list[dict[str, object]], **where: str) -> dict[str, object]:
        for row in rows:
            if all(str(row.get(k)) == v for k, v in where.items()):
                return row
        raise KeyError(where)

    lines = [
        "# Bio-control hardening: generated analysis",
        "",
        "**Status: exploratory post-hoc analysis.** Generated by",
        "`tools/bio_control_hardening.py`; do not edit by hand. The frozen",
        "`results/m4` files and predictions are unchanged.",
        "",
        "## 1. Paired intervals and TOST",
        "",
        "A non-significant difference is not equivalence. The table gives the",
        "paired 95 % t interval and two-one-sided-test decisions at a declared",
        "smallest effect of interest (SESOI), plus sensitivity margins. `pass`",
        "means the 90 % interval lies wholly inside the margin.",
        "",
        "| Contrast | mean a | mean b | a-b | 95 % CI | SESOI | TOST p | pass | smallest passing margin |",
        "|---|---:|---:|---:|---:|---:|---:|:---:|---:|",
    ]
    for row in eq:
        lines.append(
            f"| {row['contrast']} | {float(row['mean_a']):.6g} | {float(row['mean_b']):.6g} | "
            f"{float(row['paired_diff']):+.6g} | [{float(row['ci95_low']):+.6g}, {float(row['ci95_high']):+.6g}] | "
            f"±{float(row['margin']):g} ({row['margin_role']}) | {float(row['tost_p']):.4g} | "
            f"{row['tost_pass_0p05']} | {float(row['min_margin_passing_tost']):.4g} |"
        )
    lines.extend(
        [
            "",
            "The smallest differences that the data actually bound are read from the 95 %",
            "intervals, not from a non-significant p-value. The SESOI rows test the",
            "operationally meaningful margin; the sensitivity rows show how the verdict",
            "changes when the margin is relaxed.",
            "",
            "## 2. Dual-actuator mechanism",
            "",
            "| arm | goodput shock (mean ± 95 % CI) | edits | false-positive edits | OEF peak | transit drop |",
            "|---|---:|---:|---:|---:|---:|",
        ]
    )
    for arm in ("m4_oef", "m4_mkb", "m4_combined"):
        def val(metric: str) -> tuple[float, float]:
            row = get(agg_runs, arm=arm, metric=metric)
            return float(row["mean"]), float(row["ci95"])

        gp, gpci = val("goodput_shock")
        ed, edci = val("edits_total")
        fp, fpci = val("false_positive_edits")
        op, _ = val("oef_peak")
        td, tdci = val("transit_drop_rate")
        lines.append(
            f"| {arm} | {gp:.4f} ± {gpci:.4f} | {ed:.1f} ± {edci:.1f} | "
            f"{fp:.1f} ± {fpci:.1f} | {op:.3f} | {td:.4f} ± {tdci:.4f} |"
        )
    lines.extend(
        [
            "",
            "The combined arm fires most of its edits before the attack. The OEF-only and",
            "MKB-only arms have zero such false positives; the combined arm turns the",
            "actuator motion into a 4-D geometry change that the same controller reads as",
            "an anomaly. Cross-correlation and the periodogram below quantify timing and",
            "periodicity rather than assuming an oscillation.",
            "",
            f"- Combined minus MKB-only goodput: {mechanism['dual_actuator_vs_mkb_goodput']['mean_diff']:+.6g} "
            f"(95 % CI {mechanism['dual_actuator_vs_mkb_goodput']['ci95_low']:+.6g} to "
            f"{mechanism['dual_actuator_vs_mkb_goodput']['ci95_high']:+.6g}).",
            f"- Combined minus OEF-only goodput: {mechanism['dual_actuator_vs_oef_goodput']['mean_diff']:+.6g} "
            f"(95 % CI {mechanism['dual_actuator_vs_oef_goodput']['ci95_low']:+.6g} to "
            f"{mechanism['dual_actuator_vs_oef_goodput']['ci95_high']:+.6g}).",
        ]
    )
    for lag in mechanism["lag_correlation"]:
        lines.append(
            f"- OEF-weight-change → MKB-spike lag in [{lag['lo']:g}, {lag['hi']:g}] s: "
            f"peak at {lag['peak_lag_s']:g} s, mean correlation {lag['peak_corr']:+.3f} "
            f"over {lag['usable_seeds']} seeds."
        )
    spectral = _read_csv(out_dir / "spectral_power.csv")
    peaks = [
        r for r in spectral
        if r["arm"] == "m4_combined" and r["is_peak"] == "True"
        and r["variable"] == "mean_oef"
    ]
    for peak in peaks:
        lines.append(
            f"- Combined mean-OEF periodogram peak in [{float(peak['window_start_s']):g}, "
            f"{float(peak['window_end_s']):g}] s: {float(peak['frequency_hz']):.4g} Hz "
            f"(period {float(peak['period_s']):.4g} s), carrying "
            f"{100 * float(peak['power_fraction']):.1f} % of the plotted in-band power."
        )
    q_comb = float(get(agg_runs, arm="m4_combined", metric="mean_queue_seconds_shock")["mean"])
    q_mkb = float(get(agg_runs, arm="m4_mkb", metric="mean_queue_seconds_shock")["mean"])
    q_oef = float(get(agg_runs, arm="m4_oef", metric="mean_queue_seconds_shock")["mean"])
    lines.append(
        f"- Mean queue occupancy during the shock window: combined {q_comb:.6g} s of "
        f"service, MKB-only {q_mkb:.6g} s, OEF-only {q_oef:.6g} s. It is elevated "
        "alongside the self-triggering edits; the normalized correlation and edit "
        "ordering, not queue occupancy alone, identify the closed-loop mechanism."
    )
    lines.extend(
        [
            "",
            "The lag convention is explicit: a positive lag means a positive change in",
            "the OEF-controlled bulk weight precedes the vector trigger. Queue occupancy",
            "is reported alongside the controller variables; the mechanism is not inferred",
            "from goodput alone. The spectrum uses a linear detrend and a Hann window;",
            "only the point estimate of each peak is reported, and it is descriptive.",
            "The peaks are slow (window-scale) components, not a sustained high-frequency",
            "oscillation: the combined arm's instability is an aperiodic sequence of",
            "actuator-driven triggers, not a limit cycle with one dominant frequency.",
            "",
            "![Dual-actuator mechanism](dual_actuator_mechanism.png)",
            "",
            "## 3. Low-rate and pulsed attack ablations",
            "",
            "Both workloads keep the same topology, traffic mix and 30 paired seeds. The",
            "pulsed workload is six 1 s on / 1 s off bursts in [30, 41] s; the continuous",
            "workload is one 10 s low-rate burst. Both use 30,000 requests/s, one tenth of",
            "the volumetric rate. The queue-triggered OEF uses the same actuator and governor",
            "as the CBF OEF but its target is driven by the node's queue occupancy in seconds",
            "of service capacity (engage above 0.2 ms; gain reaches one at 2 ms). This is an",
            "alternative congestion input, not a tuned replacement controller.",
            "",
            "| workload | arm | goodput | 95 % CI | transit drop | edits | false positives | OEF peak |",
            "|---|---|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for workload in ("continuous_low_rate", "pulsed_low_rate"):
        for arm, _ in WORKLOAD_ARMS:
            def wval(metric: str) -> tuple[float, float]:
                row = get(workload_agg, workload=workload, arm=arm, metric=metric)
                return float(row["mean"]), float(row["ci95"])

            g, gc = wval("goodput_shock")
            td, _ = wval("transit_drop_rate")
            ed, _ = wval("edits")
            fp, _ = wval("false_positive_edits")
            op, _ = wval("oef_peak")
            lines.append(
                f"| {workload} | {arm} | {g:.4f} | {gc:.4f} | {td:.4f} | "
                f"{ed:.1f} | {fp:.1f} | {op:.3f} |"
            )
    qgp, qgc = _mean_ci([float(r["goodput_shock"]) for r in queue_ref])
    qtd, _ = _mean_ci([float(r["transit_drop_rate"]) for r in queue_ref])
    qed, _ = _mean_ci([float(r["edits"]) for r in queue_ref])
    qop, _ = _mean_ci([float(r["oef_peak"]) for r in queue_ref])
    sgp = float(get(agg_runs, arm="m4_oef", metric="goodput_shock")["mean"])
    sgc = float(get(agg_runs, arm="m4_oef", metric="goodput_shock")["ci95"])
    sstd = float(get(agg_runs, arm="m4_oef", metric="transit_drop_rate")["mean"])
    raw_rows = _read_csv(RAW)
    static_rows = [r for r in raw_rows if r["arm"] == "static_isolation"]
    static_gp, static_gc = _mean_ci(
        [float(r["Legitimate_Goodput_CMRO2"]) for r in static_rows]
    )
    static_td, _ = _mean_ci([float(r["Transit_Drop_Rate"]) for r in static_rows])
    lines.extend(
        [
            "",
            "On the original 300,000 requests/s shockwave the queue-triggered arm reaches",
            f"{qgp:.4f} ± {qgc:.4f} goodput (transit drop {qtd:.4f}, {qed:.1f} edits,",
            f"OEF peak {qop:.3f}). The frozen CBF OEF reaches {sgp:.4f} ± {sgc:.4f}",
            f"(transit drop {sstd:.4f}) and static isolation {static_gp:.4f} ± {static_gc:.4f}",
            f"(transit drop {static_td:.4f}). Changing the congestion input therefore does not",
            "produce a goodput gain over static isolation in this arm.",
            "",
            "These are new conditions, not rows in the original 36 tests. A complete run",
            "is a result even when it leaves the original boundary unchanged.",
            "",
            "## 4. Reproduce",
            "",
            "```bash",
            "python tools/bio_control_hardening.py",
            "python tools/bio_control_hardening.py --skip-runs  # reductions only",
            "```",
            "",
            "Artifacts: `equivalence.csv`, `equivalence_ci.png`, `dual_actuator_runs.csv`,",
            "`dual_actuator_ticks.csv.gz`, `dual_actuator_aggregate.csv`,",
            "`dual_actuator_aggregate_runs.csv`, `mechanism.json`, `spectral_power.csv`,",
            "`lag_correlation.csv`, `workloads_per_seed.csv`, `workloads_summary.csv`,",
            "`queue_oef_volumetric.csv`.",
            "",
        ]
    )
    (out_dir / "report.md").write_text("\n".join(lines), encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--trace-seeds", type=int, default=30)
    parser.add_argument("--workload-seeds", type=int, default=30)
    parser.add_argument("--skip-runs", action="store_true")
    args = parser.parse_args(argv)
    out = args.out
    out.mkdir(parents=True, exist_ok=True)

    eq = equivalence_rows()
    _write_csv(out / "equivalence.csv", eq)
    _figure_equivalence(out, eq)
    print(f"wrote {out / 'equivalence.csv'} ({len(eq)} rows)")

    runs_path = out / "dual_actuator_runs.csv"
    ticks_path = out / "dual_actuator_ticks.csv.gz"
    workloads_path = out / "workloads_per_seed.csv"
    queue_ref_path = out / "queue_oef_volumetric.csv"
    if not args.skip_runs:
        seeds = _seeds(args.trace_seeds)
        ticks, runs = trace_rows(seeds)
        _write_csv(runs_path, runs)
        _write_gzip_csv(ticks_path, ticks)
        workloads = workload_rows(_seeds(args.workload_seeds))
        _write_csv(workloads_path, workloads)
        queue_ref = queue_reference_rows(_seeds(args.workload_seeds))
        _write_csv(queue_ref_path, queue_ref)
    else:
        runs = _read_csv(runs_path)
        ticks = []
        with gzip.open(ticks_path, "rt", newline="", encoding="utf-8") as handle:
            ticks = list(csv.DictReader(handle))
        workloads = _read_csv(workloads_path)
        queue_ref = _read_csv(queue_ref_path)

    agg_runs = _aggregate_runs(runs)
    aggregate = _aggregate_ticks(ticks)
    _write_csv(out / "dual_actuator_aggregate_runs.csv", agg_runs)
    _write_csv(out / "dual_actuator_aggregate.csv", aggregate)
    _write_csv(out / "lag_correlation.csv", [
        row for arm in ("m4_combined",) for lo, hi in ((10.0, 30.0), (30.0, 41.0))
        for row in _lag_correlation_rows(ticks, arm, lo, hi)
    ])
    spectral = _spectral_rows(ticks)
    _write_csv(out / "spectral_power.csv", spectral)
    mechanism = _mechanism_summary(ticks, runs, out)
    _figure_mechanism(out, aggregate)
    workload_agg = _aggregate_workload(workloads)
    _write_csv(out / "workloads_summary.csv", workload_agg)
    _report(out, eq, agg_runs, aggregate, mechanism, workload_agg, queue_ref)
    print(f"wrote {out / 'report.md'}")
    return 0


def _lag_correlation_rows(ticks: list[dict[str, object]], arm: str, lo: float, hi: float) -> list[dict[str, object]]:
    """Return the per-lag rows; split from summary for CSV emission."""
    seeds = sorted({int(r["seed"]) for r in ticks if r["arm"] == arm})
    usable: list[tuple[np.ndarray, np.ndarray]] = []
    for seed in seeds:
        rows = [
            r for r in ticks
            if r["arm"] == arm and int(r["seed"]) == seed and lo <= float(r["t"]) < hi
        ]
        if len(rows) < 10:
            continue
        w = np.asarray([float(r["mean_bulk_weight"]) for r in rows])
        y = np.asarray([float(r["mkb_spikes_tick"]) for r in rows])
        x = np.maximum(0.0, np.diff(w, prepend=w[0]))
        if x.std() > 0 and y.std() > 0:
            usable.append((x, y))
    rows_out: list[dict[str, object]] = []
    for lag in range(-10, 11):
        values: list[float] = []
        for x, y in usable:
            if lag >= 0:
                a, b = x[: len(x) - lag], y[lag:]
            else:
                a, b = x[-lag:], y[: len(y) + lag]
            if len(a) >= 5 and a.std() > 0 and b.std() > 0:
                values.append(float(np.corrcoef(a, b)[0, 1]))
        rows_out.append(
            {
                "arm": arm,
                "window_start_s": lo,
                "window_end_s": hi,
                "lag_ticks": lag,
                "lag_s": f"{lag * TICK_S:.3g}",
                "mean_corr": f"{np.mean(values):.9g}" if values else "",
                "n_seeds": len(values),
            }
        )
    return rows_out


if __name__ == "__main__":
    raise SystemExit(main())
