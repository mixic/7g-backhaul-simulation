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

"""Pre-flight reductions for the three-paper release.

This script is deliberately standard-library only. It recomputes the post-hoc
factorial interaction for Paper B, the state-price and churn-cost sensitivity
bands used beside E5, and the union-find energy ratio used in Paper C. It reads
committed per-seed rows and writes the derived CSVs cited by the papers.

Usage::

    python tools/trilogy_preflight.py
"""

from __future__ import annotations

import argparse
import csv
import math
import statistics
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def _betacf(a: float, b: float, x: float) -> float:
    max_iter = 250
    eps = 3e-14
    fpmin = 1e-300
    qab = a + b
    qap = a + 1.0
    qam = a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    d = fpmin if abs(d) < fpmin else d
    d = 1.0 / d
    h = d
    for m in range(1, max_iter + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        d = fpmin if abs(d) < fpmin else d
        c = 1.0 + aa / c
        c = fpmin if abs(c) < fpmin else c
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        d = fpmin if abs(d) < fpmin else d
        c = 1.0 + aa / c
        c = fpmin if abs(c) < fpmin else c
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < eps:
            break
    return h


def _betai(a: float, b: float, x: float) -> float:
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    bt = math.exp(
        math.lgamma(a + b)
        - math.lgamma(a)
        - math.lgamma(b)
        + a * math.log(x)
        + b * math.log(1.0 - x)
    )
    if x < (a + 1.0) / (a + b + 2.0):
        return bt * _betacf(a, b, x) / a
    return 1.0 - bt * _betacf(b, a, 1.0 - x) / b


def student_t_two_sided(t: float, df: int) -> float:
    """Two-sided Student-t p-value without SciPy."""
    x = df / (df + t * t)
    return _betai(df / 2.0, 0.5, x)


def paired_interval(values: list[float], level: float = 0.95) -> dict[str, float]:
    """Mean, t interval and two-sided paired t-test against zero."""
    n = len(values)
    mean = statistics.fmean(values)
    sd = statistics.stdev(values) if n > 1 else 0.0
    se = sd / math.sqrt(n) if n else math.nan
    df = n - 1
    target = (1.0 + level) / 2.0
    lo, hi = 0.0, 20.0
    for _ in range(100):
        mid = (lo + hi) / 2.0
        cdf = 1.0 - student_t_two_sided(mid, df) / 2.0
        if cdf < target:
            lo = mid
        else:
            hi = mid
    tcrit = (lo + hi) / 2.0
    tstat = mean / se if se > 0 else math.copysign(math.inf, mean)
    return {
        "n": float(n),
        "mean": mean,
        "sd": sd,
        "se": se,
        "t": tstat,
        "ci95_low": mean - tcrit * se,
        "ci95_high": mean + tcrit * se,
        "p_two_sided": student_t_two_sided(abs(tstat), df) if se > 0 else math.nan,
    }


def factorial_interaction_rows(root: Path = ROOT) -> list[dict[str, object]]:
    """Paper B 2x2 interaction with the 1-D limiter as the neither arm."""
    rows = read_csv(root / "results/m4/final_benchmark_raw.csv")
    by_arm: dict[str, dict[int, dict[str, str]]] = defaultdict(dict)
    for row in rows:
        by_arm[row["arm"]][int(row["seed"])] = row
    arms = ("m3_surgical_1d", "m4_oef", "m4_mkb", "m4_combined")
    seeds = sorted(set.intersection(*(set(by_arm[arm]) for arm in arms)))
    specs = (
        ("Legitimate_Goodput_CMRO2", "legitimate_goodput", "percentage_points", 100.0),
        ("False_Positive_Edits", "pre_attack_false_positive_edits", "edits", 1.0),
        ("Number_of_Edits", "total_edits", "edits", 1.0),
        ("Peak_State_Change_Speed", "peak_state_change_speed", "state_units/s", 1.0),
    )
    out: list[dict[str, object]] = []
    for metric, name, unit, scale in specs:
        interaction = []
        for seed in seeds:
            v = {arm: float(by_arm[arm][seed][metric]) for arm in arms}
            interaction.append(
                scale * (v["m4_combined"] - v["m4_mkb"] - v["m4_oef"] + v["m3_surgical_1d"])
            )
        summary = paired_interval(interaction)
        out.append(
            {
                "metric": name,
                "unit": unit,
                "baseline": "m3_surgical_1d",
                "n": int(summary["n"]),
                "mean_interaction": summary["mean"],
                "ci95_low": summary["ci95_low"],
                "ci95_high": summary["ci95_high"],
                "p_two_sided": summary["p_two_sided"],
                "definition": "combined - 4-D-only - OEF-only + 1-D limiter",
            }
        )
    return out


def bio_energy_sensitivity(root: Path = ROOT) -> dict[str, list[dict[str, object]]]:
    """Post-hoc E_churn and static state/memory-price sensitivity."""
    rows = read_csv(root / "results/m6/m6_exp1_raw.csv")
    by_arm: dict[str, dict[int, dict[str, str]]] = defaultdict(dict)
    for row in rows:
        by_arm[row["arm"]][int(row["seed"])] = row
    dynamic = ("m4_oef", "m4_raw_mkb", "m5_ewma_mkb")
    seeds = sorted(set.intersection(*(set(by_arm[a]) for a in ("static_isolation", *dynamic))))

    def mean(arm: str, field: str) -> float:
        return statistics.fmean(float(by_arm[arm][seed][field]) for seed in seeds)

    def base(arm: str) -> float:
        return mean(arm, "E_tx_J") + mean(arm, "E_cpu_J")

    static_runtime = base("static_isolation")
    static_entries = mean("static_isolation", "Setup_Edits")
    static_setup = mean("static_isolation", "E_setup_J")
    oef_total = base("m4_oef") + mean("m4_oef", "E_churn_J")
    oef_edits = mean("m4_oef", "Churn_Edits")
    echurn_break_even = (static_runtime - base("m4_oef")) / oef_edits
    state_break_even = (oef_total - static_runtime) / static_entries
    setup_inclusive_static = static_runtime + static_setup
    setup_break_even = (setup_inclusive_static - base("m4_oef")) / oef_edits
    amortisation_runs = static_setup / (oef_total - static_runtime)

    churn_rows: list[dict[str, object]] = []
    for churn in (0.0, 0.186, 0.24, 0.25, 0.5, 1.0, 5.0, 10.0, 20.0):
        totals = {
            arm: statistics.fmean(
                float(by_arm[arm][seed]["E_tx_J"])
                + float(by_arm[arm][seed]["E_cpu_J"])
                + churn * float(by_arm[arm][seed]["Churn_Edits"])
                for seed in seeds
            )
            for arm in dynamic
        }
        nearest = min(totals, key=totals.get)
        churn_rows.append(
            {
                "e_churn_j_per_edit": churn,
                "static_runtime_j": static_runtime,
                "oef_total_j": totals["m4_oef"],
                "mkb_total_j": totals["m4_raw_mkb"],
                "ewma_total_j": totals["m5_ewma_mkb"],
                "nearest_dynamic_arm": nearest,
                "nearest_dynamic_total_j": totals[nearest],
                "static_cheapest": static_runtime <= totals[nearest],
            }
        )

    state_rows: list[dict[str, object]] = []
    for price in (0.0, 0.25, 0.5, 0.75, 0.937, 1.0, 1.25, 5.0):
        static_total = static_runtime + price * static_entries
        state_rows.append(
            {
                "state_j_per_entry": price,
                "static_entries": static_entries,
                "static_runtime_j": static_total,
                "oef_total_j": oef_total,
                "static_cheaper_than_oef": static_total <= oef_total,
            }
        )

    break_even_rows = [
        {
            "quantity": "E_churn break-even for static to be cheapest of all arms",
            "value": echurn_break_even,
            "unit": "J/edit",
            "note": "setup excluded, state priced zero; binding competitor OEF",
        },
        {
            "quantity": "state/memory-price break-even of static at 5 J/edit",
            "value": state_break_even,
            "unit": "J per installed per-flow entry",
            "note": "setup excluded; OEF is nearest dynamic arm",
        },
        {
            "quantity": "static total when its one-time setup is charged once",
            "value": setup_inclusive_static,
            "unit": "J",
            "note": "E_tx + E_setup; same run, at the frozen constants",
        },
        {
            "quantity": "E_churn break-even when static setup is charged once",
            "value": setup_break_even,
            "unit": "J/edit",
            "note": "static must beat every dynamic arm; OEF is binding",
        },
        {
            "quantity": "60 s runs needed to amortise static setup at 5 J/edit",
            "value": amortisation_runs,
            "unit": "runs",
            "note": "setup / static runtime advantage over OEF",
        },
    ]
    return {
        "churn_rows": churn_rows,
        "state_rows": state_rows,
        "break_even_rows": break_even_rows,
    }


def crmr_energy_rows(root: Path = ROOT) -> list[dict[str, object]]:
    """Recompute the union-find/ripser runtime-energy ratio from raw timings."""
    per_cloud = read_csv(root / "figures/crmr_v2_energy_per_cloud.csv")
    per_seed = read_csv(root / "figures/crmr_v2_partition_per_seed.csv")
    summary_rows = read_csv(root / "figures/crmr_v2_energy_summary.csv")
    by_timing: dict[tuple[str, str], list[float]] = defaultdict(list)
    for row in per_cloud:
        by_timing[(row["scenario"], row["method"])].append(float(row["mean_ms"]))
    calls: dict[str, list[float]] = defaultdict(list)
    for row in per_seed:
        if row["method"] == "h0":
            calls[row["scenario"]].append(float(row["calls_4d"]))
    watts = [
        float(r["energy_j_per_call"]) * 1000.0 / float(r["mean_ms_per_call"])
        for r in summary_rows
    ]
    cpu_watts = statistics.fmean(watts)
    out: list[dict[str, object]] = []
    for scenario in ("sustained", "flapping"):
        h0_ms = statistics.fmean(by_timing[(scenario, "h0")])
        ripser_ms = statistics.fmean(by_timing[(scenario, "ripser")])
        calls_per_run = statistics.fmean(calls[scenario])
        h0_j = h0_ms / 1000.0 * calls_per_run * cpu_watts
        ripser_j = ripser_ms / 1000.0 * calls_per_run * cpu_watts
        out.append(
            {
                "scenario": scenario,
                "h0_clouds": len(by_timing[(scenario, "h0")]),
                "h0_mean_ms": h0_ms,
                "ripser_mean_ms": ripser_ms,
                "calls_per_run": calls_per_run,
                "cpu_watts": cpu_watts,
                "h0_j_per_run": h0_j,
                "ripser_j_per_run": ripser_j,
                "ratio": ripser_j / h0_j,
            }
        )
    return out


def _write(path: Path, rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle, fieldnames=list(rows[0]), lineterminator="\n"
        )
        writer.writeheader()
        writer.writerows(rows)


def write_results(root: Path = ROOT) -> dict[str, object]:
    factorial = factorial_interaction_rows(root)
    energy = bio_energy_sensitivity(root)
    crmr = crmr_energy_rows(root)
    _write(root / "results/bio-control-hardening/factorial_interaction.csv", factorial)
    _write(root / "results/bio-control-hardening/energy_churn_sensitivity.csv", energy["churn_rows"])
    _write(root / "results/bio-control-hardening/energy_state_sensitivity.csv", energy["state_rows"])
    _write(root / "results/bio-control-hardening/energy_break_even_summary.csv", energy["break_even_rows"])
    _write(root / "results/crmr-goal3/energy_33x_check.csv", crmr)
    return {"factorial": factorial, "energy": energy, "crmr": crmr}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args(argv)
    result = write_results(args.root)
    for row in result["factorial"]:
        print(
            f"{row['metric']}: interaction {row['mean_interaction']:.4f} "
            f"(95% CI {row['ci95_low']:.4f} to {row['ci95_high']:.4f})"
        )
    for row in result["crmr"]:
        print(
            f"{row['scenario']}: union-find {row['h0_j_per_run']:.6f} J vs "
            f"ripser {row['ripser_j_per_run']:.6f} J, ratio {row['ratio']:.3f}x"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
