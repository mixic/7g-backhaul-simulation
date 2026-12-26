"""V2 exploratory adversarial evaluation for CRMR (stealth / mimicry).

All variants hold the aggregate offered attack load fixed at 500 requests/s
and use the same 30 paired evaluation seeds, topology, capacity and control
loop as V1.  Only the adversary changes:

* default:       20 bots, 25/s each, elevated jitter (V1);
* jitter_mimic:  20 bots, 25/s each, inter-arrival jitter drawn from the
                 legitimate exponential law (mean 2 ms);
* low_rate:      1000 flows, 0.5/s each on average, elevated V1 jitter;
* joint_mimic:   1000 flows, 0.5/s each, legitimate jitter law.

This is a stress test of the security claim, not a claim that the attack list
is exhaustive.  The negative results are reported explicitly.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from simulation import crmr_scenario as scenario  # noqa: E402
from tools.crmr_v2_common import (  # noqa: E402
    ci95,
    figure_style,
    mean,
    parallel_map,
    write_csv,
)

BASE_SEED = 2030
SEEDS = 30
SCENARIOS = ("sustained", "flapping")
MODELS = tuple(scenario.ATTACK_MODELS)
MODEL_LABEL = {
    "default": "default\nhigh-rate / high-jitter",
    "jitter_mimic": "jitter mimic\n20 flows, legit jitter",
    "low_rate": "low-rate distributed\n1000 flows, V1 jitter",
    "joint_mimic": "joint mimic\n1000 flows, legit jitter",
}


def _task(task):
    model, scenario_name, seed = task
    result = scenario.run_seed(
        seed, scenario_name, attack_model=model, partitioner="h0"
    )
    rows = []
    for strategy in scenario.STRATEGIES:
        run = result.runs[strategy]
        is_crmr = strategy == "crmr"
        rows.append(
            {
                "attack_model": model,
                "scenario": scenario_name,
                "seed": seed,
                "strategy": strategy,
                "cdr_mean": round(run.cdr_mean, 4),
                "cdr_block0": round(run.cdr_block0, 4),
                "cdr_overall": round(run.cdr_overall, 4),
                "peak_churn": round(run.peak_churn, 6),
                "tv_churn": round(run.tv_churn, 6),
                "p95_ms": round(run.p95_ms, 3),
                "cpu_4d_ms": round(run.cpu_4d_ms, 4),
                "attack_flagged": run.attack_flagged if is_crmr else "",
                "attack_total": run.attack_total if is_crmr else "",
                "legit_flagged": run.legit_flagged if is_crmr else "",
                "legit_window": run.legit_window if is_crmr else "",
                "attack_tpr": (
                    round(run.attack_flagged / run.attack_total, 5)
                    if is_crmr and run.attack_total
                    else (0.0 if is_crmr else "")
                ),
                "legit_fpr": (
                    round(run.legit_flagged / run.legit_window, 6)
                    if is_crmr and run.legit_window
                    else (0.0 if is_crmr else "")
                ),
            }
        )
    return rows


def _summarise(rows):
    summary = []
    for model in MODELS:
        for scenario_name in SCENARIOS:
            for strategy in scenario.STRATEGIES:
                group = [
                    row
                    for row in rows
                    if row["attack_model"] == model
                    and row["scenario"] == scenario_name
                    and row["strategy"] == strategy
                ]
                entry = {
                    "attack_model": model,
                    "scenario": scenario_name,
                    "strategy": strategy,
                    "n": len(group),
                    "cdr_mean": round(mean(r["cdr_mean"] for r in group), 3),
                    "cdr_mean_ci95": round(
                        ci95(r["cdr_mean"] for r in group), 3
                    ),
                    "cdr_block0": round(
                        mean(r["cdr_block0"] for r in group), 3
                    ),
                    "cdr_block0_ci95": round(
                        ci95(r["cdr_block0"] for r in group), 3
                    ),
                    "cdr_overall": round(
                        mean(r["cdr_overall"] for r in group), 3
                    ),
                    "peak_churn": round(
                        mean(r["peak_churn"] for r in group), 5
                    ),
                    "tv_churn": round(mean(r["tv_churn"] for r in group), 4),
                    "p95_ms": round(mean(r["p95_ms"] for r in group), 3),
                    "cpu_4d_ms": round(
                        mean(r["cpu_4d_ms"] for r in group), 3
                    ),
                }
                if strategy == "crmr":
                    entry["attack_tpr"] = round(
                        mean(r["attack_tpr"] for r in group), 5
                    )
                    entry["attack_tpr_ci95"] = round(
                        ci95(r["attack_tpr"] for r in group), 5
                    )
                    entry["legit_fpr"] = round(
                        mean(r["legit_fpr"] for r in group), 6
                    )
                    entry["legit_fpr_ci95"] = round(
                        ci95(r["legit_fpr"] for r in group), 6
                    )
                else:
                    entry["attack_tpr"] = ""
                    entry["attack_tpr_ci95"] = ""
                    entry["legit_fpr"] = ""
                    entry["legit_fpr_ci95"] = ""
                summary.append(entry)
    return summary


def _plot(summary, output_dir: Path) -> None:
    figure_style()
    import matplotlib.pyplot as plt
    import numpy as np

    colours = {"static": "#777777", "ddmr": "#1f4e9c", "crmr": "#c0392b"}
    names = {"static": "Static T-NDN", "ddmr": "DDMR", "crmr": "CRMR"}
    figure, axes = plt.subplots(
        1, 3, figsize=(10.6, 3.4), gridspec_kw={"width_ratios": [1.0, 1.0, 0.95]}
    )
    for axis, scenario_name in zip(axes[:2], SCENARIOS):
        positions = np.arange(len(MODELS))
        width = 0.25
        for offset, strategy in enumerate(scenario.STRATEGIES):
            values = []
            errors = []
            for model in MODELS:
                row = next(
                    item
                    for item in summary
                    if item["attack_model"] == model
                    and item["scenario"] == scenario_name
                    and item["strategy"] == strategy
                )
                values.append(row["cdr_mean"])
                errors.append(row["cdr_mean_ci95"])
            axis.bar(
                positions + (offset - 1) * width,
                values,
                width,
                yerr=errors,
                capsize=2,
                color=colours[strategy],
                label=names[strategy],
            )
        axis.set_xticks(positions)
        axis.set_xticklabels([MODEL_LABEL[m] for m in MODELS], fontsize=6.6)
        axis.set_ylim(0, 108)
        axis.set_ylabel("legitimate CDR in attack windows (%)")
        axis.set_title(f"{scenario_name.capitalize()} attack")
        axis.grid(axis="y", alpha=0.2)

    # CRMR attack-flow TPR at its actual operating rule.
    positions = np.arange(len(MODELS))
    width = 0.36
    for offset, scenario_name in enumerate(SCENARIOS):
        values = []
        errors = []
        for model in MODELS:
            row = next(
                item
                for item in summary
                if item["attack_model"] == model
                and item["scenario"] == scenario_name
                and item["strategy"] == "crmr"
            )
            values.append(row["attack_tpr"])
            errors.append(row["attack_tpr_ci95"])
        axes[2].bar(
            positions + (offset - 0.5) * width,
            values,
            width,
            yerr=errors,
            capsize=2,
            color="#c0392b" if scenario_name == "flapping" else "#1f4e9c",
            label=scenario_name,
        )
    axes[2].set_xticks(positions)
    axes[2].set_xticklabels([MODEL_LABEL[m] for m in MODELS], fontsize=6.6)
    axes[2].set_ylim(0, 1.08)
    axes[2].set_ylabel("CRMR attack-flow TPR")
    axes[2].set_title("Detection collapses under mimicry")
    axes[2].grid(axis="y", alpha=0.2)
    axes[2].legend(frameon=False, fontsize=7)
    handles, labels = axes[0].get_legend_handles_labels()
    figure.legend(
        handles,
        labels,
        loc="lower center",
        ncol=3,
        frameon=False,
        bbox_to_anchor=(0.36, -0.015),
    )
    figure.tight_layout(rect=(0, 0.07, 1, 1))
    figure.savefig(output_dir / "crmr_v2_adversarial.pdf")
    figure.savefig(output_dir / "crmr_v2_adversarial.png", dpi=180)
    plt.close(figure)


def run(output_dir: Path, workers: int | None = None) -> dict[str, object]:
    output_dir.mkdir(parents=True, exist_ok=True)
    tasks = [
        (model, scenario_name, BASE_SEED + offset)
        for model in MODELS
        for scenario_name in SCENARIOS
        for offset in range(SEEDS)
    ]
    nested = parallel_map(_task, tasks, workers)
    rows = [row for group in nested for row in group]
    summary = _summarise(rows)
    write_csv(output_dir / "crmr_v2_adversarial_per_seed.csv", rows)
    write_csv(output_dir / "crmr_v2_adversarial_summary.csv", summary)
    _plot(summary, output_dir)

    print("V2 exploratory adversarial evaluation (30 paired seeds)")
    print("  model          regime      arm       CDR%    block0%  TPR     FPR")
    for row in summary:
        tpr = (
            f"{row['attack_tpr']:7.4f}" if row["attack_tpr"] != "" else "    n/a"
        )
        fpr = (
            f"{row['legit_fpr']:7.5f}" if row["legit_fpr"] != "" else "    n/a"
        )
        print(
            f"  {row['attack_model']:13s} {row['scenario']:10s} "
            f"{row['strategy']:7s} {row['cdr_mean']:9.3f} "
            f"{row['cdr_block0']:8.3f} {tpr} {fpr}"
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
