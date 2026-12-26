"""Sequential energy microbenchmark for the V2 partition alternatives.

The quality comparison in ``benchmark_crmr_partitions.py`` runs seeds in
parallel, which makes wall-clock timings under contention unsuitable for an
energy claim.  This script records the actual phase-active point clouds from
the frozen CRMR loop and times each partition kernel sequentially on identical
inputs.  Per-run energy is the mean per-call time times the measured number
of phase-active manifold calls per run at the documented 15 W CPU power.
"""

from __future__ import annotations

import argparse
import statistics
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from simulation import crmr  # noqa: E402
from simulation import crmr_scenario as scenario  # noqa: E402
from tools.crmr_v2_common import figure_style, mean, write_csv  # noqa: E402

SCENARIOS = ("flapping", "sustained")
METHODS = scenario.PARTITION_METHODS
CAPTURE_SEEDS = (2030, 2031, 2032)
REPEATS = 7
METHOD_LABEL = {
    "h0": "H0 components\n(union-find)",
    "ripser": "Vietoris-Rips\n(ripser, V1)",
    "dbscan1": "DBSCAN\nminPts=1",
    "dbscan4": "DBSCAN\nminPts=4",
    "kmeans": "k-means\n(k = H0 count)",
}


def capture_clouds() -> list[dict[str, object]]:
    """Run the frozen loop and copy every phase-active input point cloud."""
    original = crmr.compute_phase_manifold
    clouds: list[dict[str, object]] = []
    active = {"seed": 0, "scenario": "", "slot": 0}

    def wrapped(points, theta, radius, **kwargs):
        if kwargs.get("method", "h0") == "h0":
            active["slot"] += 1
            clouds.append(
                {
                    "seed": active["seed"],
                    "scenario": active["scenario"],
                    "slot": active["slot"],
                    "points": points.copy(),
                    "theta": float(theta),
                    "radius": float(radius),
                }
            )
        return original(points, theta, radius, **kwargs)

    crmr.compute_phase_manifold = wrapped
    try:
        for scenario_name in SCENARIOS:
            for seed in CAPTURE_SEEDS:
                active.update(seed=seed, scenario=scenario_name, slot=0)
                scenario.run_seed(seed, scenario_name, partitioner="h0")
    finally:
        crmr.compute_phase_manifold = original
    return clouds


def measure(clouds: list[dict[str, object]]) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    # Warm up imports and JIT-free library setup outside all timed samples.
    for method in METHODS:
        for cloud in clouds[:2]:
            crmr.compute_phase_manifold(
                cloud["points"],
                cloud["theta"],
                cloud["radius"],
                method=method,
                random_state=int(cloud["seed"]),
            )
    # Interleave methods cloud-by-cloud to spread any thermal drift.
    for cloud_index, cloud in enumerate(clouds):
        for offset, method in enumerate(METHODS):
            random_state = int(cloud["seed"])
            samples = []
            for repeat in range(REPEATS):
                started = time.perf_counter_ns()
                crmr.compute_phase_manifold(
                    cloud["points"],
                    cloud["theta"],
                    cloud["radius"],
                    method=method,
                    random_state=random_state,
                )
                samples.append((time.perf_counter_ns() - started) / 1_000_000.0)
            ordered = sorted(samples)
            rows.append(
                {
                    "method": method,
                    "scenario": cloud["scenario"],
                    "seed": cloud["seed"],
                    "slot": cloud["slot"],
                    "cloud_index": cloud_index,
                    "n_points": len(cloud["points"]),
                    "theta": round(float(cloud["theta"]), 6),
                    "repeats": REPEATS,
                    "mean_ms": round(mean(samples), 6),
                    "median_ms": round(statistics.median(samples), 6),
                    "min_ms": round(ordered[0], 6),
                    "max_ms": round(ordered[-1], 6),
                }
            )
    return rows


def summarise(rows: list[dict[str, object]], calls_by_scenario) -> list[dict[str, object]]:
    result: list[dict[str, object]] = []
    for scenario_name in SCENARIOS:
        h0_mean = mean(
            row["mean_ms"]
            for row in rows
            if row["method"] == "h0" and row["scenario"] == scenario_name
        )
        for method in METHODS:
            group = [
                row
                for row in rows
                if row["method"] == method and row["scenario"] == scenario_name
            ]
            per_call = mean(row["mean_ms"] for row in group)
            calls = float(calls_by_scenario[scenario_name])
            energy_run = per_call / 1000.0 * calls * scenario.CPU_WATTS
            result.append(
                {
                    "scenario": scenario_name,
                    "method": method,
                    "n_clouds": len(group),
                    "repeats_per_cloud": REPEATS,
                    "calls_per_run": round(calls, 3),
                    "mean_ms_per_call": round(per_call, 4),
                    "median_ms_per_call": round(
                        statistics.median(row["mean_ms"] for row in group), 4
                    ),
                    "energy_j_per_call": round(
                        per_call / 1000.0 * scenario.CPU_WATTS, 8
                    ),
                    "energy_j_per_run": round(energy_run, 6),
                    "relative_to_h0": round(per_call / h0_mean, 3),
                }
            )
    return result


def _plot(summary, output_dir: Path) -> None:
    figure_style()
    import matplotlib.pyplot as plt
    import numpy as np

    figure, axis = plt.subplots(figsize=(6.4, 3.0))
    positions = np.arange(len(METHODS))
    width = 0.36
    for offset, scenario_name in enumerate(SCENARIOS):
        values = [
            next(
                row["energy_j_per_run"]
                for row in summary
                if row["method"] == method and row["scenario"] == scenario_name
            )
            for method in METHODS
        ]
        axis.bar(
            positions + (offset - 0.5) * width,
            values,
            width,
            color="#c0392b" if scenario_name == "flapping" else "#1f4e9c",
            label=scenario_name,
        )
    axis.set_yscale("log")
    axis.set_ylabel("estimated runtime energy per run (J, log)")
    axis.set_xticks(positions)
    axis.set_xticklabels([METHOD_LABEL[m] for m in METHODS], fontsize=7.5)
    axis.grid(axis="y", alpha=0.25, which="both")
    axis.legend(frameon=False)
    figure.tight_layout()
    figure.savefig(output_dir / "crmr_v2_partition_energy.pdf")
    figure.savefig(output_dir / "crmr_v2_partition_energy.png", dpi=180)
    plt.close(figure)


def run(output_dir: Path) -> dict[str, object]:
    output_dir.mkdir(parents=True, exist_ok=True)
    clouds = capture_clouds()
    rows = measure(clouds)
    # Mean calls per run from the frozen 30-seed CRMR runs (h0 path records the
    # same active-epoch schedule as V1).
    calls_by_scenario: dict[str, float] = {}
    for scenario_name in SCENARIOS:
        # The per-seed file is written by benchmark_crmr_partitions.py.
        import csv

        with (output_dir / "crmr_v2_partition_per_seed.csv").open(
            newline="", encoding="utf-8"
        ) as handle:
            values = [
                float(row["calls_4d"])
                for row in csv.DictReader(handle)
                if row["method"] == "h0" and row["scenario"] == scenario_name
            ]
        calls_by_scenario[scenario_name] = mean(values)
    summary = summarise(rows, calls_by_scenario)
    write_csv(output_dir / "crmr_v2_energy_per_cloud.csv", rows)
    write_csv(output_dir / "crmr_v2_energy_summary.csv", summary)
    _plot(summary, output_dir)
    print("CRMR V2 sequential energy microbenchmark")
    print(
        f"  clouds={len(clouds)} repeats={REPEATS} calls/run="
        f"{ {k: round(v, 2) for k, v in calls_by_scenario.items()} }"
    )
    print("  scenario   method    ms/call   J/run     x h0")
    for row in summary:
        print(
            f"  {row['scenario']:10s} {row['method']:8s} "
            f"{row['mean_ms_per_call']:8.3f} {row['energy_j_per_run']:9.4f} "
            f"{row['relative_to_h0']:7.1f}x"
        )
    return {"clouds": len(clouds), "per_cloud": rows, "summary": summary}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=Path("figures"))
    args = parser.parse_args(argv)
    run(args.output_dir)
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
