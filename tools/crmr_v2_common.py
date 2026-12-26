"""Small shared helpers for the CRMR V2 exploratory analyses.

These scripts do not alter the V1 confirmatory protocol.  They add explicitly
labelled post-hoc analyses on the frozen evaluation seeds.
"""

from __future__ import annotations

import csv
import math
import os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Callable, Iterable, Sequence


def mean(values: Iterable[float]) -> float:
    items = list(values)
    return sum(items) / len(items)


def ci95(values: Iterable[float]) -> float:
    """Normal-approximation 95% half-width used by the V1 CRMR benchmark."""
    items = list(values)
    if len(items) < 2:
        return 0.0
    centre = mean(items)
    variance = sum((value - centre) ** 2 for value in items) / (len(items) - 1)
    return 1.96 * math.sqrt(variance / len(items))


def bootstrap_ci95(
    values: Iterable[float], *, resamples: int = 5000, seed: int = 0
) -> tuple[float, float]:
    """Percentile bootstrap CI for the mean (used for the Pareto plot)."""
    import random

    items = [float(value) for value in values]
    if not items:
        return (float("nan"), float("nan"))
    rng = random.Random(seed)
    size = len(items)
    means = sorted(
        sum(items[rng.randrange(size)] for _ in range(size)) / size
        for _ in range(resamples)
    )
    lo = means[int(0.025 * (resamples - 1))]
    hi = means[int(0.975 * (resamples - 1))]
    return lo, hi


def write_csv(path: Path, rows: Sequence[dict[str, object]]) -> None:
    if not rows:
        raise ValueError(f"refusing to write an empty table: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def parallel_map(function: Callable, tasks: Sequence, workers: int | None = None):
    """Order-preserving process map with a sane default on this machine."""
    if not tasks:
        return []
    count = workers or max(1, min(12, os.cpu_count() or 1))
    if count == 1:
        return [function(task) for task in tasks]
    with ProcessPoolExecutor(max_workers=count) as pool:
        return list(pool.map(function, tasks))


def figure_style() -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 9,
            "axes.titlesize": 9.5,
            "axes.labelsize": 9,
            "legend.fontsize": 8,
            "xtick.labelsize": 8,
            "ytick.labelsize": 8,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "figure.dpi": 150,
        }
    )
