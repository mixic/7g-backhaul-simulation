"""V2 exploratory controller-gain sweep for CRMR.

Primary requested sweep: omega in {1, 3, 6, 10} rad/s at zeta = 1.
Secondary exploratory grid: zeta in {0.5, 1.0, 2.0} crossed with that omega
grid.  All runs use the frozen 30 evaluation seeds and the 3 s flapping regime
from V1.  These are post-hoc exploratory results, not a new confirmatory
test, and they do not change the frozen V1 default (zeta=1, omega=3).
"""

from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from simulation import crmr_scenario as scenario  # noqa: E402
from tools.crmr_v2_common import (  # noqa: E402
    bootstrap_ci95,
    ci95,
    figure_style,
    mean,
    parallel_map,
    write_csv,
)

BASE_SEED = 2030
SEEDS = 30
OMEGAS = (1.0, 3.0, 6.0, 10.0)
ZETAS = (0.5, 1.0, 2.0)


def _task(task):
    zeta, omega, seed = task
    result = scenario.run_seed(
        seed, "flapping", crmr_gains=(zeta, omega), partitioner="h0"
    )
    run = result.runs["crmr"]
    return {
        "zeta": zeta,
        "omega": omega,
        "seed": seed,
        "cdr_mean": round(run.cdr_mean, 4),
        "cdr_block0": round(run.cdr_block0, 4),
        "cdr_overall": round(run.cdr_overall, 4),
        "peak_churn": round(run.peak_churn, 6),
        "tv_churn": round(run.tv_churn, 6),
        "p95_ms": round(run.p95_ms, 3),
        "cpu_4d_ms": round(run.cpu_4d_ms, 4),
        "calls_4d": run.calls_4d,
    }


def _summarise(rows):
    summary = []
    for zeta in ZETAS:
        for omega in OMEGAS:
            group = [
                row
                for row in rows
                if row["zeta"] == zeta and row["omega"] == omega
            ]
            cdr_lo, cdr_hi = bootstrap_ci95(
                (row["cdr_mean"] for row in group),
                seed=int(100 * omega + 10 * zeta),
            )
            churn_lo, churn_hi = bootstrap_ci95(
                (row["peak_churn"] for row in group),
                seed=int(200 * omega + 10 * zeta),
            )
            summary.append(
                {
                    "zeta": zeta,
                    "omega": omega,
                    "n": len(group),
                    "cdr_mean": round(mean(r["cdr_mean"] for r in group), 4),
                    "cdr_ci95_low": round(cdr_lo, 4),
                    "cdr_ci95_high": round(cdr_hi, 4),
                    "cdr_mean_ci95_normal": round(
                        ci95(r["cdr_mean"] for r in group), 4
                    ),
                    "cdr_block0": round(
                        mean(r["cdr_block0"] for r in group), 4
                    ),
                    "cdr_overall": round(
                        mean(r["cdr_overall"] for r in group), 4
                    ),
                    "peak_churn": round(
                        mean(r["peak_churn"] for r in group), 6
                    ),
                    "peak_churn_ci95_low": round(churn_lo, 6),
                    "peak_churn_ci95_high": round(churn_hi, 6),
                    "tv_churn": round(mean(r["tv_churn"] for r in group), 4),
                    "p95_ms": round(mean(r["p95_ms"] for r in group), 3),
                    "cpu_4d_ms": round(
                        mean(r["cpu_4d_ms"] for r in group), 4
                    ),
                }
            )
    # Non-dominated set by point estimates: lower churn and higher CDR are
    # both better.  This is descriptive, not a significance test.
    for point in summary:
        point["pareto_non_dominated"] = not any(
            (
                other is not point
                and other["peak_churn"] <= point["peak_churn"]
                and other["cdr_mean"] >= point["cdr_mean"]
                and (
                    other["peak_churn"] < point["peak_churn"]
                    or other["cdr_mean"] > point["cdr_mean"]
                )
            )
            for other in summary
        )
    return summary


def _plot(summary, output_dir: Path) -> None:
    figure_style()
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D

    figure, axis = plt.subplots(figsize=(5.5, 3.7))
    markers = {0.5: "^", 1.0: "o", 2.0: "s"}
    sequence = ["#1f4e9c", "#2e7d32", "#e67e22", "#c0392b"]

    for zeta in ZETAS:
        points = [p for p in summary if p["zeta"] == zeta]
        offsets = {1.0: (4, 6), 3.0: (6, -11), 6.0: (4, 6), 10.0: (-38, 4)}
        for index, point in enumerate(points):
            omega = point["omega"]
            xerr = [
                [
                    point["peak_churn"] - point["peak_churn_ci95_low"],
                ],
                [point["peak_churn_ci95_high"] - point["peak_churn"]],
            ]
            yerr = [
                [
                    point["cdr_mean"] - point["cdr_ci95_low"],
                ],
                [point["cdr_ci95_high"] - point["cdr_mean"]],
            ]
            axis.errorbar(
                point["peak_churn"],
                point["cdr_mean"],
                xerr=xerr,
                yerr=yerr,
                fmt=markers[zeta],
                color=sequence[index],
                ecolor=sequence[index],
                elinewidth=0.7,
                capsize=1.5,
                markersize=5,
                markerfacecolor=(
                    sequence[index] if zeta == 1.0 else "white"
                ),
                markeredgewidth=1.2,
                alpha=0.95,
                zorder=3,
            )
            if zeta == 1.0:
                axis.annotate(
                    rf"$\omega={omega:g}$",
                    (point["peak_churn"], point["cdr_mean"]),
                    xytext=offsets[omega],
                    textcoords="offset points",
                    fontsize=6.8,
                    color=sequence[index],
                    alpha=0.95,
                )

    # Connect the primary omega sweep at critical damping.
    primary = sorted(
        [p for p in summary if p["zeta"] == 1.0], key=lambda p: p["omega"]
    )
    axis.plot(
        [p["peak_churn"] for p in primary],
        [p["cdr_mean"] for p in primary],
        color="0.35",
        linewidth=0.9,
        linestyle="-",
        alpha=0.8,
        zorder=2,
    )
    # Frozen DDMR reference (V1, same seeds).
    axis.scatter(
        [1.0],
        [97.98],
        marker="*",
        s=80,
        color="0.25",
        zorder=4,
        label="DDMR (V1 reference)",
    )
    axis.annotate(
        "DDMR",
        (1.0, 97.98),
        xytext=(-26, 5),
        textcoords="offset points",
        fontsize=7,
        color="0.25",
    )
    omega_handles = [
        Line2D(
            [0],
            [0],
            color=sequence[index],
            marker="o",
            markeredgecolor=sequence[index],
            markersize=4,
            linewidth=0,
            label=rf"$\omega={omega:g}$ rad/s",
        )
        for index, omega in enumerate(OMEGAS)
    ]
    first_legend = axis.legend(
        handles=omega_handles,
        frameon=False,
        loc="upper left",
        title="colour: rotation frequency",
        title_fontsize=7,
    )
    axis.add_artist(first_legend)
    legend_handles = [
        Line2D(
            [0],
            [0],
            marker=markers[zeta],
            color="none",
            markerfacecolor="#555555" if zeta == 1 else "white",
            markeredgecolor="#555555",
            markersize=5,
            label=rf"$\zeta={zeta:g}$",
        )
        for zeta in ZETAS
    ]
    legend_handles.append(
        Line2D(
            [0],
            [0],
            marker="*",
            color="none",
            markerfacecolor="0.25",
            markeredgecolor="0.25",
            markersize=8,
            label="DDMR reference",
        )
    )
    axis.legend(
        handles=legend_handles,
        frameon=False,
        loc="upper right",
        bbox_to_anchor=(0.98, 0.93),
        title="shape: damping ratio",
        title_fontsize=7,
    )
    axis.set_xlabel("peak per-tick reconfiguration share (lower is better)")
    axis.set_ylabel("flapping legitimate CDR (%) (higher is better)")
    axis.grid(alpha=0.2)
    figure.tight_layout()
    figure.savefig(output_dir / "crmr_v2_pareto.pdf")
    figure.savefig(output_dir / "crmr_v2_pareto.png", dpi=180)
    plt.close(figure)


def run(output_dir: Path, workers: int | None = None) -> dict[str, object]:
    output_dir.mkdir(parents=True, exist_ok=True)
    tasks = [
        (zeta, omega, BASE_SEED + offset)
        for zeta in ZETAS
        for omega in OMEGAS
        for offset in range(SEEDS)
    ]
    rows = parallel_map(_task, tasks, workers)
    summary = _summarise(rows)
    write_csv(output_dir / "crmr_v2_pareto_per_seed.csv", rows)
    write_csv(output_dir / "crmr_v2_pareto_summary.csv", summary)
    _plot(summary, output_dir)

    print("V2 exploratory CRMR controller-gain sweep (flapping, 30 paired seeds)")
    print("  zeta omega    CDR%          peak churn       non-dominated")
    for row in summary:
        print(
            f"  {row['zeta']:4.1f} {row['omega']:5.1f} "
            f"{row['cdr_mean']:6.2f} [{row['cdr_ci95_low']:.2f},"
            f"{row['cdr_ci95_high']:.2f}] "
            f"{row['peak_churn']:7.4f} [{row['peak_churn_ci95_low']:.4f},"
            f"{row['peak_churn_ci95_high']:.4f}] "
            f"{'yes' if row['pareto_non_dominated'] else 'no'}"
        )
    return {"per_seed": rows, "summary": summary}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=Path("figures"))
    parser.add_argument("--workers", type=int, default=None)
    args = parser.parse_args(argv)
    run(args.output_dir, args.workers)
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
