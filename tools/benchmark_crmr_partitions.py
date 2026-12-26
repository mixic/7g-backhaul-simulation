"""V2 post-hoc audits for CRMR: H0 equivalence, clustering baselines and cost.

This is an exploratory V2 analysis on the frozen evaluation seeds.  It does
not replace the V1 ripser runtime or the confirmatory H15 result.  It adds:

* an offline H1 audit using the original Vietoris--Rips path;
* an exact partition comparison between that path and the lightweight
  connected-components runtime;
* downstream CRMR runs with DBSCAN / k-means as alternative partitioners;
* quality / equivalence / downstream metrics; the sequential runtime-energy
  microbenchmark is a separate script (``benchmark_crmr_energy.py``) because
  these seeds run in parallel and wall-clock timing under contention is not a
  valid energy measurement.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from simulation import crmr  # noqa: E402
from simulation import crmr_scenario as scenario  # noqa: E402
from tools.crmr_v2_common import (  # noqa: E402
    ci95,
    mean,
    parallel_map,
    write_csv,
)

BASE_SEED = 2030
SEEDS = 30
SCENARIOS = ("flapping", "sustained")
METHODS = scenario.PARTITION_METHODS
METHOD_LABEL = {
    "h0": "H0 components\n(union-find)",
    "ripser": "Vietoris-Rips\n(ripser, V1)",
    "dbscan1": "DBSCAN\nminPts=1",
    "dbscan4": "DBSCAN\nminPts=4",
    "kmeans": "k-means\n(k = H0 count)",
}


def _partition_task(task):
    method, scenario_name, seed = task
    result = scenario.run_seed(seed, scenario_name, partitioner=method)
    run = result.runs["crmr"]
    return {
        "method": method,
        "scenario": scenario_name,
        "seed": seed,
        "cdr_mean": round(run.cdr_mean, 4),
        "cdr_block0": round(run.cdr_block0, 4),
        "cdr_overall": round(run.cdr_overall, 4),
        "peak_churn": round(run.peak_churn, 5),
        "tv_churn": round(run.tv_churn, 5),
        "p95_ms": round(run.p95_ms, 3),
        "calls_4d": run.calls_4d,
    }


def _audit_task(task):
    scenario_name, seed = task
    rows: list[dict[str, object]] = []
    result = scenario.run_seed(seed, scenario_name, audit=rows)
    active_ticks = sum(
        1
        for entry in result.runs["crmr"].timeline
        if float(entry["state"]) > crmr.CALM_EPS
    )
    return {
        "scenario": scenario_name,
        "seed": seed,
        "phase_active_ticks": active_ticks,
        "manifold_epochs": len(rows),
        "rows": rows,
    }


def _summary(rows):
    result = []
    for scenario_name in SCENARIOS:
        for method in METHODS:
            group = [
                row
                for row in rows
                if row["scenario"] == scenario_name and row["method"] == method
            ]
            result.append(
                {
                    "scenario": scenario_name,
                    "method": method,
                    "n": len(group),
                    "cdr_mean": round(mean(row["cdr_mean"] for row in group), 3),
                    "cdr_mean_ci95": round(
                        ci95(row["cdr_mean"] for row in group), 3
                    ),
                    "cdr_block0": round(
                        mean(row["cdr_block0"] for row in group), 3
                    ),
                    "cdr_block0_ci95": round(
                        ci95(row["cdr_block0"] for row in group), 3
                    ),
                    "peak_churn": round(
                        mean(row["peak_churn"] for row in group), 5
                    ),
                    "tv_churn": round(mean(row["tv_churn"] for row in group), 4),
                    "p95_ms": round(mean(row["p95_ms"] for row in group), 3),
                    "calls_4d_mean": round(
                        mean(row["calls_4d"] for row in group), 3
                    ),
                }
            )
    return result


def _equivalence_summary(audits):
    result = []
    all_rows = []
    for audit in audits:
        all_rows.extend(audit["rows"])
    for scenario_name in SCENARIOS:
        group = [a for a in audits if a["scenario"] == scenario_name]
        rows = [row for a in group for row in a["rows"]]
        result.append(
            {
                "scenario": scenario_name,
                "seeds": len(group),
                "phase_active_ticks": sum(a["phase_active_ticks"] for a in group),
                "legacy_manifold_epochs": sum(
                    a["manifold_epochs"] for a in group
                ),
                "labels_equal": sum(bool(row["labels_equal"]) for row in rows),
                "labels_mismatch": sum(
                    not bool(row["labels_equal"]) for row in rows
                ),
                "b0_equal": sum(
                    int(row["b0_h0"]) == int(row["b0_ripser"]) for row in rows
                ),
                "h1_nonzero_epochs": sum(
                    int(row["b1_ripser"] or 0) > 0 for row in rows
                ),
                "h1_zero_epochs": sum(
                    int(row["b1_ripser"] or 0) == 0 for row in rows
                ),
            }
        )
    return result, all_rows


def run(output_dir: Path, workers: int | None = None) -> dict[str, object]:
    output_dir.mkdir(parents=True, exist_ok=True)
    tasks = [
        (method, scenario_name, BASE_SEED + offset)
        for method in METHODS
        for scenario_name in SCENARIOS
        for offset in range(SEEDS)
    ]
    per_seed = parallel_map(_partition_task, tasks, workers)
    summary = _summary(per_seed)
    write_csv(output_dir / "crmr_v2_partition_per_seed.csv", per_seed)
    write_csv(output_dir / "crmr_v2_partition_summary.csv", summary)

    audit_tasks = [
        (scenario_name, BASE_SEED + offset)
        for scenario_name in SCENARIOS
        for offset in range(SEEDS)
    ]
    audits = parallel_map(_audit_task, audit_tasks, workers)
    equivalence, audit_rows = _equivalence_summary(audits)
    write_csv(output_dir / "crmr_v2_partition_audit.csv", audit_rows)
    write_csv(output_dir / "crmr_v2_equivalence.csv", equivalence)
    print("CRMR V2 partition audit (exploratory)")
    for row in equivalence:
        print(
            f"  {row['scenario']}: labels equal {row['labels_equal']}/"
            f"{row['legacy_manifold_epochs']}, H1 nonzero "
            f"{row['h1_nonzero_epochs']}, phase-active ticks "
            f"{row['phase_active_ticks']}"
        )
    print("  method         scenario    CDR%   peak churn")
    for row in summary:
        print(
            f"  {row['method']:8s} {row['scenario']:10s} "
            f"{row['cdr_mean']:7.3f} {row['peak_churn']:10.5f}"
        )
    return {
        "per_seed": per_seed,
        "summary": summary,
        "equivalence": equivalence,
        "audit": audit_rows,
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
