"""Packet-level (finite PIT / Interest lifetime) smoke validation for CRMR.

This is a SimPy packet-level model on a small 24-node logical topology.  It is
not ndnSIM/ns-3; it exists to expose the data-plane mechanisms the V1 fluid
model abstracts and to make a negative or qualified packet-level result
visible.  Seeds are independent RNG runs, not the V1 fluid seeds.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from simulation import crmr_packet as packet  # noqa: E402
from tools.crmr_v2_common import (  # noqa: E402
    ci95,
    figure_style,
    mean,
    parallel_map,
    write_csv,
)

BASE_SEED = 2030
SEEDS = 10
SCENARIOS = ("sustained", "flapping")
STRATEGIES = packet.STRATEGIES


def _task(task):
    strategy, scenario_name, seed, capacity, aggregate = task
    result = packet.simulate_packet(
        strategy,
        seed,
        scenario_name,
        pit_capacity=capacity,
        aggregate_attack=aggregate,
    )
    row = {
        "strategy": strategy,
        "scenario": scenario_name,
        "seed": seed,
        "pit_capacity": capacity,
        "aggregate_attack": int(aggregate),
        "cdr_mean": round(result.cdr_mean, 4),
        "cdr_window": round(result.cdr_window, 4),
        "delivered_window": result.delivered_window,
        "legit_window": result.legit_window,
        "p95_ms": round(result.p95_ms, 3),
        "peak_churn": round(result.peak_churn, 6),
        "tv_churn": round(result.tv_churn, 6),
        "switches": result.switches,
        "legitimate_delivered": result.legitimate_delivered,
        "legitimate_total": result.legitimate_total,
        "attack_delivered": result.attack_delivered,
        "attack_total": result.attack_total,
        "pit_peak": result.pit_peak,
        "pit_mean": round(result.pit_mean, 3),
        "pit_drops_legit": result.pit_drops_legit,
        "pit_drops_attack": result.pit_drops_attack,
        "service_drops_legit": result.service_drops_legit,
        "service_drops_attack": result.service_drops_attack,
        "timeouts_legit": result.timeouts_legit,
        "timeouts_attack": result.timeouts_attack,
        "aggregation_hits": result.aggregation_hits,
        "service_completions": result.service_completions,
        "late_data": result.late_data,
        "attacks_flagged": result.attacks_flagged,
        "attacks_observed": result.attacks_observed,
        "attack_tpr": (
            round(result.attacks_flagged / result.attacks_observed, 5)
            if result.attacks_observed
            else 0.0
        ),
    }
    return row


def _summary(rows, *, include_capacity=False, include_aggregate=False):
    result = []
    keys = ["scenario", "strategy"]
    if include_capacity:
        keys.append("pit_capacity")
    if include_aggregate:
        keys.append("aggregate_attack")
    grouped: dict[tuple, list[dict]] = {}
    for row in rows:
        key = tuple(row[name] for name in keys)
        grouped.setdefault(key, []).append(row)
    for key in sorted(grouped, key=str):
        group = grouped[key]
        entry = dict(zip(keys, key))
        entry["n"] = len(group)
        for metric in (
            "cdr_mean",
            "cdr_window",
            "p95_ms",
            "peak_churn",
            "tv_churn",
            "pit_peak",
            "pit_mean",
            "pit_drops_legit",
            "pit_drops_attack",
            "service_drops_legit",
            "service_drops_attack",
            "timeouts_legit",
            "timeouts_attack",
            "aggregation_hits",
            "service_completions",
            "late_data",
            "attack_tpr",
        ):
            values = [float(row[metric]) for row in group]
            entry[metric] = round(mean(values), 4)
            entry[f"{metric}_ci95"] = round(ci95(values), 4)
        entry["switches"] = round(mean(row["switches"] for row in group), 3)
        entry["delivered_window"] = round(
            mean(row["delivered_window"] for row in group), 2
        )
        entry["legit_window"] = round(
            mean(row["legit_window"] for row in group), 2
        )
        result.append(entry)
    return result


def _plot(main_summary, capacity_summary, aggregation_summary, output_dir: Path) -> None:
    figure_style()
    import matplotlib.pyplot as plt
    import numpy as np

    figure, axes = plt.subplots(1, 3, figsize=(11.2, 3.5))
    colours = {"static": "#777777", "ddmr": "#1f4e9c", "crmr": "#c0392b"}
    names = {"static": "Static T-NDN", "ddmr": "DDMR", "crmr": "CRMR"}
    # (a) Packet-level CDR in the attack windows.
    positions = np.arange(len(SCENARIOS))
    width = 0.25
    for offset, strategy in enumerate(STRATEGIES):
        values, errors = [], []
        for scenario_name in SCENARIOS:
            row = next(
                item
                for item in main_summary
                if item["scenario"] == scenario_name
                and item["strategy"] == strategy
            )
            values.append(row["cdr_mean"])
            errors.append(row["cdr_mean_ci95"])
        axes[0].bar(
            positions + (offset - 1) * width,
            values,
            width,
            yerr=errors,
            capsize=2,
            color=colours[strategy],
            label=names[strategy],
        )
    axes[0].set_xticks(positions)
    axes[0].set_xticklabels([name.capitalize() for name in SCENARIOS])
    axes[0].set_ylim(0, 108)
    axes[0].set_ylabel("legitimate CDR in attack windows (%)")
    axes[0].set_title("(a) Packet-level delivery (PIT cap 256)")
    axes[0].grid(axis="y", alpha=0.2)
    axes[0].legend(frameon=False, fontsize=7)

    # (b) Flapping CDR against finite-PIT capacity.
    for strategy in STRATEGIES:
        group = sorted(
            [
                row
                for row in capacity_summary
                if row["strategy"] == strategy and row["scenario"] == "flapping"
            ],
            key=lambda row: row["pit_capacity"],
        )
        axes[1].errorbar(
            [row["pit_capacity"] for row in group],
            [row["cdr_mean"] for row in group],
            yerr=[row["cdr_mean_ci95"] for row in group],
            color=colours[strategy],
            marker="o",
            markersize=3.5,
            capsize=2,
            label=names[strategy],
        )
    axes[1].set_xscale("log", base=2)
    axes[1].set_xticks([64, 128, 256, 512])
    axes[1].set_xticklabels(["64", "128", "256", "512"])
    axes[1].set_ylim(0, 108)
    axes[1].set_xlabel("shared PIT capacity (entries)")
    axes[1].set_ylabel("flapping legitimate CDR (%)")
    axes[1].set_title("(b) PIT capacity sensitivity")
    axes[1].grid(alpha=0.2)

    # (c) Default vs same-name attack (Interest aggregation).
    positions = np.arange(len(SCENARIOS))
    width = 0.25
    for offset, strategy in enumerate(STRATEGIES):
        values, errors = [], []
        for scenario_name in SCENARIOS:
            row = next(
                item
                for item in aggregation_summary
                if item["scenario"] == scenario_name
                and item["strategy"] == strategy
            )
            values.append(row["cdr_mean"])
            errors.append(row["cdr_mean_ci95"])
        axes[2].bar(
            positions + (offset - 1) * width,
            values,
            width,
            yerr=errors,
            capsize=2,
            color=colours[strategy],
        )
    axes[2].set_xticks(positions)
    axes[2].set_xticklabels([name.capitalize() for name in SCENARIOS])
    axes[2].set_ylim(0, 108)
    axes[2].set_ylabel("legitimate CDR (%)")
    axes[2].set_title("(c) Same-name attack: aggregation ON")
    axes[2].grid(axis="y", alpha=0.2)
    figure.tight_layout()
    figure.savefig(output_dir / "crmr_v2_packet.pdf")
    figure.savefig(output_dir / "crmr_v2_packet.png", dpi=180)
    plt.close(figure)


def run(output_dir: Path, workers: int | None = None) -> dict[str, object]:
    output_dir.mkdir(parents=True, exist_ok=True)
    # Main: default finite PIT capacity.
    main_tasks = [
        (strategy, scenario_name, BASE_SEED + offset, packet.PIT_CAPACITY, False)
        for scenario_name in SCENARIOS
        for offset in range(SEEDS)
        for strategy in STRATEGIES
    ]
    main_rows = parallel_map(_task, main_tasks, workers)
    main_summary = _summary(main_rows)
    write_csv(output_dir / "crmr_v2_packet_per_seed.csv", main_rows)
    write_csv(output_dir / "crmr_v2_packet_summary.csv", main_summary)

    # Sensitivity 1: finite PIT capacity.
    capacity_tasks = [
        (strategy, scenario_name, BASE_SEED + offset, capacity, False)
        for scenario_name in SCENARIOS
        for capacity in packet.PIT_CAPACITY_SWEEP
        for offset in range(SEEDS)
        for strategy in STRATEGIES
    ]
    capacity_rows = parallel_map(_task, capacity_tasks, workers)
    capacity_summary = _summary(capacity_rows, include_capacity=True)
    write_csv(output_dir / "crmr_v2_packet_capacity_per_seed.csv", capacity_rows)
    write_csv(
        output_dir / "crmr_v2_packet_capacity_summary.csv", capacity_summary
    )

    # Sensitivity 2: all attack Interests share one name so NDN aggregation
    # collapses them into one PIT entry (the opposite extreme to unique names).
    aggregation_tasks = [
        (strategy, scenario_name, BASE_SEED + offset, packet.PIT_CAPACITY, True)
        for scenario_name in SCENARIOS
        for offset in range(SEEDS)
        for strategy in STRATEGIES
    ]
    aggregation_rows = parallel_map(_task, aggregation_tasks, workers)
    aggregation_summary = _summary(aggregation_rows, include_aggregate=True)
    write_csv(
        output_dir / "crmr_v2_packet_aggregation_per_seed.csv",
        aggregation_rows,
    )
    write_csv(
        output_dir / "crmr_v2_packet_aggregation_summary.csv",
        aggregation_summary,
    )
    _plot(main_summary, capacity_summary, aggregation_summary, output_dir)

    print("Packet-level CRMR smoke validation (SimPy; NOT ns-3/ndnSIM)")
    print("  regime      arm       CDR%  block0CDR% p95ms  peakChurn  TPR    PITpeak  dropL  timeoutL")
    for row in main_summary:
        print(
            f"  {row['scenario']:10s} {row['strategy']:8s} "
            f"{row['cdr_mean']:6.2f} {row['cdr_window']:9.2f} "
            f"{row['p95_ms']:7.1f} {row['peak_churn']:9.3f} "
            f"{row['attack_tpr']:6.3f} {row['pit_peak']:7.1f} "
            f"{row['pit_drops_legit']:6.1f} {row['timeouts_legit']:8.1f}"
        )
    print("\n  Flapping CDR vs PIT capacity (CRMR / DDMR / static):")
    for capacity in packet.PIT_CAPACITY_SWEEP:
        vals = [
            next(
                row["cdr_mean"]
                for row in capacity_summary
                if row["pit_capacity"] == capacity
                and row["scenario"] == "flapping"
                and row["strategy"] == strategy
            )
            for strategy in STRATEGIES
        ]
        print(f"    PIT={capacity:4d}: {vals[2]:6.2f} / {vals[1]:6.2f} / {vals[0]:6.2f}")
    print("\n  Same-name attack (aggregation ON):")
    for row in aggregation_summary:
        print(
            f"    {row['scenario']:10s} {row['strategy']:8s} "
            f"CDR={row['cdr_mean']:6.2f} aggregation_hits="
            f"{row['aggregation_hits']:.1f}"
        )
    return {
        "main_per_seed": main_rows,
        "main_summary": main_summary,
        "capacity_summary": capacity_summary,
        "aggregation_summary": aggregation_summary,
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=Path("figures"))
    parser.add_argument("--workers", type=int, default=None)
    args = parser.parse_args(argv)
    run(args.output_dir, args.workers)
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
