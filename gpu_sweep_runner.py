#!/usr/bin/env python3
"""GPU-accelerated ensemble sweep for the trilogy evaluation harness.

The GPU tier is deliberately an *empirical bootstrap* over frozen, per-seed
trilogy outcomes plus a batched break-even sweep. It does not invent new
packet-level trajectories. Tier 2 (ns-3) is the independent packet reference.

Run from the repository root with the project virtual environment:

    .venv\\Scripts\\python.exe gpu_sweep_runner.py

Outputs:
    raw_results.parquet
    results/hybrid/gpu_bootstrap_draws.parquet
    results/hybrid/gpu_run_manifest.json
    results/hybrid/break_even_grid.csv
    results/hybrid/break_even_heatmap.svg
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
import platform
import time
from collections import defaultdict
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
import yaml
from scipy import stats

ROOT = Path(__file__).resolve().parent


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def load_config(path: Path) -> dict:
    config = yaml.safe_load(path.read_text(encoding="utf-8"))
    if config.get("schema_version") != 1:
        raise ValueError("unsupported scenario schema version")
    return config


def config_hash(config: dict) -> str:
    blob = json.dumps(config, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(blob).hexdigest()


def gpu_runtime():
    if "CUPY_CACHE_DIR" not in os.environ:
        cache = ROOT / ".cache" / "cupy"
        cache.mkdir(parents=True, exist_ok=True)
        os.environ["CUPY_CACHE_DIR"] = str(cache)
    import cupy as cp

    count = cp.cuda.runtime.getDeviceCount()
    if count < 1:
        raise RuntimeError("CuPy found no CUDA device; this harness requires a GPU")
    props = cp.cuda.runtime.getDeviceProperties(0)
    free, total = cp.cuda.Device(0).mem_info
    return cp, {
        "name": props["name"].decode() if isinstance(props["name"], bytes) else str(props["name"]),
        "memory_free_bytes": int(free),
        "memory_total_bytes": int(total),
        "cupy_version": cp.__version__,
    }


def validate_frozen_inputs(root: Path, config: dict) -> None:
    bad = []
    for rel, expected in config.get("frozen_inputs", {}).items():
        path = root / rel
        if not path.is_file():
            bad.append(f"missing {rel}")
        elif len(str(expected)) != 64:
            bad.append(f"unfrozen hash for {rel}")
        elif sha256(path) != expected:
            bad.append(f"drift {rel}")
    if bad:
        raise ValueError("frozen input check failed: " + "; ".join(bad))


def validate_seed_ledger(root: Path, config: dict) -> None:
    expected = config["seed_ledger"]
    observed = {
        "paper_b_m4": sorted({int(r["seed"]) for r in read_csv(root / "results/m4/final_benchmark_raw.csv")}),
        "paper_b_m6": sorted({int(r["seed"]) for r in read_csv(root / "results/m6/m6_exp1_raw.csv")}),
        "paper_c_goal3": sorted({int(r["seed"]) for r in read_csv(root / "results/crmr-goal3/baseline_per_seed.csv")}),
    }
    for name, values in observed.items():
        if values != expected[name]["seeds"]:
            raise ValueError(f"seed-ledger drift in {name}")
    for path, name in (
        (root / "results/hybrid/ns3_s1.csv", "ns3"),
        (root / "results/hybrid/python_s1_handover_capacity_weighted_swrr_v02-fifo.csv", "python_fifo"),
        (root / "results/hybrid/python_s1_handover_capacity_weighted_swrr_v01-noqueue.csv", "python_noqueue"),
    ):
        if not path.is_file():
            raise FileNotFoundError(f"missing Tier 2 artifact: {path}")
        seeds = sorted({int(r["seed"]) for r in read_csv(path)})
        if seeds != expected["s1_calibration"]["seeds"]:
            raise ValueError(f"seed-ledger drift in S1 {name}: {seeds[:3]}..{seeds[-3:]}")


def load_tables(root: Path) -> dict:
    m4 = {}
    for row in read_csv(root / "results/m4/final_benchmark_raw.csv"):
        m4.setdefault(row["arm"], {})[int(row["seed"])] = row
    m6 = {}
    for row in read_csv(root / "results/m6/m6_exp1_raw.csv"):
        m6.setdefault(row["arm"], {})[int(row["seed"])] = row
    crmr = {}
    for row in read_csv(root / "results/crmr-goal3/baseline_per_seed.csv"):
        crmr.setdefault(row["scenario"], {}).setdefault(row["strategy"], {})[int(row["seed"])] = row

    ns3 = {}
    for row in read_csv(root / "results/hybrid/ns3_s1.csv"):
        if row["scenario"] == "s1_handover":
            ns3[int(row["seed"])] = row
    python_fifo = {}
    for row in read_csv(root / "results/hybrid/python_s1_handover_capacity_weighted_swrr_v02-fifo.csv"):
        python_fifo[int(row["seed"])] = row
    python_noqueue = {}
    for row in read_csv(root / "results/hybrid/python_s1_handover_capacity_weighted_swrr_v01-noqueue.csv"):
        python_noqueue[int(row["seed"])] = row
    return {
        "paper_b_m4": m4,
        "paper_b_m6": m6,
        "paper_c_goal3": crmr,
        "s1": {
            "ns3_fifo": ns3,
            "python_fifo": python_fifo,
            "python_noqueue": python_noqueue,
        },
    }


def paired_values(root: Path, tables: dict, test: dict, seeds: list[int]):
    dataset = test["dataset"]
    scale = float(test.get("scale", 1.0))
    if dataset == "paper_b_m4":
        arms = tables["paper_b_m4"]
        if "factorial" in test:
            a, b, c, d = test["factorial"]  # neither, OEF, 4-D, both
            values = []
            for seed in seeds:
                v = {arm: float(arms[arm][seed][test["metric"]]) for arm in (a, b, c, d)}
                values.append(scale * (v[d] - v[c] - v[b] + v[a]))
            return seeds, None, None, values
        a, b = test["a"], test["b"]
        return (
            seeds,
            [float(arms[a][s][test["metric"]]) for s in seeds],
            [float(arms[b][s][test["metric"]]) for s in seeds],
            [scale * (float(arms[a][s][test["metric"]]) - float(arms[b][s][test["metric"]])) for s in seeds],
        )
    if dataset == "paper_c_goal3":
        by_strategy = tables["paper_c_goal3"][test["scenario"]]
        a, b = test["a"], test["b"]
        return (
            seeds,
            [float(by_strategy[a][s][test["metric"]]) for s in seeds],
            [float(by_strategy[b][s][test["metric"]]) for s in seeds],
            [
                scale * (float(by_strategy[a][s][test["metric"]]) - float(by_strategy[b][s][test["metric"]]))
                for s in seeds
            ],
        )
    if dataset == "s1_calibration":
        a_map = tables["s1"][test["a"]]
        b_map = tables["s1"][test["b"]]
        return (
            seeds,
            [float(a_map[s][test["metric"]]) for s in seeds],
            [float(b_map[s][test["metric"]]) for s in seeds],
            [scale * (float(a_map[s][test["metric"]]) - float(b_map[s][test["metric"]])) for s in seeds],
        )
    raise ValueError(f"unknown dataset {dataset}")


def interval(values: list[float], level: float) -> tuple[float, float, float, float]:
    array = np.asarray(values, dtype=float)
    n = len(array)
    mean = float(array.mean())
    se = float(array.std(ddof=1) / math.sqrt(n)) if n > 1 else 0.0
    tcrit = float(stats.t.ppf((1.0 + level) / 2.0, n - 1))
    return mean, mean - tcrit * se, mean + tcrit * se, se


def tost_p(diff: list[float], margin: float) -> float:
    array = np.asarray(diff, dtype=float)
    n = len(array)
    se = float(array.std(ddof=1) / math.sqrt(n))
    mean = float(array.mean())
    if se == 0:
        return 0.0 if abs(mean) < margin else 1.0
    df = n - 1
    return float(max(stats.t.sf((mean + margin) / se, df), stats.t.cdf((mean - margin) / se, df)))


def holm(pvalues: list[float | None]) -> list[float | None]:
    indexed = [(i, p) for i, p in enumerate(pvalues) if p is not None]
    out: list[float | None] = [None] * len(pvalues)
    indexed.sort(key=lambda pair: pair[1])
    running = 0.0
    total = len(indexed)
    for rank, (index, p) in enumerate(indexed):
        adjusted = min(1.0, max(running, (total - rank) * p))
        out[index] = adjusted
        running = adjusted
    return out


def gpu_bootstrap(cp, diffs: list[float], draws: int, seed: int) -> np.ndarray:
    gpu = cp.asarray(diffs, dtype=cp.float32)
    n = len(diffs)
    rng = cp.random.default_rng(seed)
    idx = rng.integers(0, n, size=(draws, n), dtype=cp.int32)
    out = gpu[idx].mean(axis=1)
    return cp.asnumpy(out).astype(np.float64)


def bootstrap_summary(draws: np.ndarray, levels: list[float]) -> dict[str, float]:
    result: dict[str, float] = {"mean": float(draws.mean())}
    for level in levels:
        alpha = (1.0 - level) / 2.0
        lo, hi = np.quantile(draws, [alpha, 1.0 - alpha])
        tag = str(int(round(level * 100)))
        result[f"boot_ci{tag}_low"] = float(lo)
        result[f"boot_ci{tag}_high"] = float(hi)
    return result


def source_files_for(test: dict) -> str:
    if test["dataset"] == "paper_b_m4":
        return "results/m4/final_benchmark_raw.csv"
    if test["dataset"] == "paper_c_goal3":
        return "results/crmr-goal3/baseline_per_seed.csv"
    return (
        "results/hybrid/ns3_s1.csv;"
        "results/hybrid/python_s1_handover_capacity_weighted_swrr_v02-fifo.csv;"
        "results/hybrid/python_s1_handover_capacity_weighted_swrr_v01-noqueue.csv"
    )


def run_gpu_tests(root: Path, config: dict, tables: dict, cp, levels: list[float], schema_sha: str):
    seeds = config["seed_ledger"]["s1_calibration"]["seeds"]
    tests = config["statistics"]["tests"]
    summaries: list[dict[str, object]] = []
    seed_rows: list[dict[str, object]] = []
    draw_rows: list[dict[str, object]] = []
    family_p: dict[str, list[float | None]] = defaultdict(list)
    family_tost: dict[str, list[float | None]] = defaultdict(list)
    family_rows: dict[str, list[int]] = defaultdict(list)
    family_tost_rows: dict[str, list[int]] = defaultdict(list)
    gpu_seconds = 0.0

    for index, test in enumerate(tests):
        if test["dataset"] == "s1_calibration":
            test_seeds = config["seed_ledger"]["s1_calibration"]["seeds"]
        elif test["dataset"] == "paper_b_m4":
            test_seeds = config["seed_ledger"]["paper_b_m4"]["seeds"]
        else:
            test_seeds = config["seed_ledger"]["paper_c_goal3"]["seeds"]
        test_seeds, a_values, b_values, diffs = paired_values(root, tables, test, test_seeds)
        n = len(test_seeds)
        mean, ci90_low, ci90_high, se = interval(diffs, 0.90)
        _, t_ci95_low, t_ci95_high, _ = interval(diffs, 0.95)
        tstat = mean / se if se > 0 else math.copysign(math.inf, mean)
        p_two = float(2.0 * stats.t.sf(abs(tstat), n - 1)) if n > 1 else float("nan")
        margin = test.get("tost_margin")
        if margin is None and "tost_margin_relative_to_b" in test and b_values is not None:
            margin = abs(float(np.mean(b_values))) * float(test["tost_margin_relative_to_b"])
        p_tost = tost_p(diffs, float(margin)) if margin is not None else None

        start = time.perf_counter()
        draws = gpu_bootstrap(
            cp,
            diffs,
            int(config["seed_ledger"]["bootstrap"]["draws"]),
            int(config["seed_ledger"]["bootstrap"]["seed"]) + index,
        )
        gpu_seconds += time.perf_counter() - start
        boot = bootstrap_summary(draws, levels)
        summary = {
            "record_type": "summary",
            "study": "bio_control" if test["dataset"] == "paper_b_m4" else ("crmr" if test["dataset"] == "paper_c_goal3" else "s1_calibration"),
            "test_id": test["id"],
            "family": next((family for family, members in config["statistics"]["families"].items() if test["id"] in members), None),
            "metric": test["metric"],
            "contrast": test["contrast"],
            "unit": test["unit"],
            "source_files": source_files_for(test),
            "tier": "tier1_gpu_ensemble" if test["dataset"] != "s1_calibration" else "tier1_vs_tier2",
            "n": n,
            "seed": None,
            "value": mean,
            "raw_a": None,
            "raw_b": None,
            "mean": mean,
            "t_ci90_low": ci90_low,
            "t_ci90_high": ci90_high,
            "t_ci95_low": t_ci95_low,
            "t_ci95_high": t_ci95_high,
            "boot_ci90_low": boot.get("boot_ci90_low"),
            "boot_ci90_high": boot.get("boot_ci90_high"),
            "boot_ci95_low": boot.get("boot_ci95_low"),
            "boot_ci95_high": boot.get("boot_ci95_high"),
            "p_two_sided": p_two,
            "p_holm": None,
            "tost_margin": float(margin) if margin is not None else None,
            "tost_p": p_tost,
            "tost_p_holm": None,
            "tost_pass": (p_tost < 0.05) if p_tost is not None else None,
            "schema_sha256": schema_sha,
        }
        summaries.append(summary)
        family = summary["family"]
        family_p[family].append(p_two)
        family_rows[family].append(len(summaries) - 1)
        family_tost[family].append(p_tost)
        family_tost_rows[family].append(len(summaries) - 1)
        for seed, a, b, value in zip(test_seeds, a_values or [None] * n, b_values or [None] * n, diffs):
            seed_rows.append(
                {
                    **{key: summary[key] for key in (
                        "record_type", "study", "test_id", "family", "metric", "contrast",
                        "unit", "source_files", "tier", "n", "schema_sha256"
                    )},
                    "record_type": "seed",
                    "seed": seed,
                    "value": value,
                    "raw_a": a,
                    "raw_b": b,
                    "mean": None,
                }
            )
        for draw_index, value in enumerate(draws):
            draw_rows.append(
                {
                    "record_type": "bootstrap",
                    "study": summary["study"],
                    "test_id": summary["test_id"],
                    "family": summary["family"],
                    "metric": summary["metric"],
                    "contrast": summary["contrast"],
                    "unit": summary["unit"],
                    "tier": summary["tier"],
                    "draw": draw_index,
                    "value": float(value),
                    "schema_sha256": schema_sha,
                }
            )

    for family, rows in family_rows.items():
        adjusted = holm(family_p[family])
        for row_index, p_adj in zip(rows, adjusted):
            summaries[row_index]["p_holm"] = p_adj
        adjusted_tost = holm(family_tost[family])
        for row_index, p_adj in zip(family_tost_rows[family], adjusted_tost):
            summaries[row_index]["tost_p_holm"] = p_adj
            if summaries[row_index]["tost_p"] is not None and p_adj is not None:
                summaries[row_index]["tost_pass_holm"] = p_adj < 0.05
            else:
                summaries[row_index]["tost_pass_holm"] = None
    return summaries, seed_rows, draw_rows, gpu_seconds


def energy_bootstrap(cp, tables: dict, config: dict, levels: list[float], schema_sha: str):
    seeds = config["seed_ledger"]["paper_b_m6"]["seeds"]
    by_arm = tables["paper_b_m6"]
    dynamic = ("m4_oef", "m4_raw_mkb", "m5_ewma_mkb")
    arrays = {}
    for arm in ("static_isolation", *dynamic):
        arrays[arm] = {
            "base": np.asarray([float(by_arm[arm][s]["E_tx_J"]) + float(by_arm[arm][s]["E_cpu_J"]) for s in seeds]),
            "edits": np.asarray([float(by_arm[arm][s]["Churn_Edits"]) for s in seeds]),
            "setup": np.asarray([float(by_arm[arm][s]["E_setup_J"]) for s in seeds]),
            "entries": np.asarray([float(by_arm[arm][s]["Setup_Edits"]) for s in seeds]),
        }
    n = len(seeds)
    gpu_arrays = {arm: {k: cp.asarray(v, dtype=cp.float32) for k, v in values.items()} for arm, values in arrays.items()}
    draws_n = int(config["seed_ledger"]["bootstrap"]["draws"])
    rng = cp.random.default_rng(int(config["seed_ledger"]["bootstrap"]["seed"]) + 9000)
    idx = rng.integers(0, n, size=(draws_n, n), dtype=cp.int32)
    static = gpu_arrays["static_isolation"]
    oef = gpu_arrays["m4_oef"]
    static_base_b = static["base"][idx].mean(axis=1)
    oef_base_b = oef["base"][idx].mean(axis=1)
    oef_edits_b = oef["edits"][idx].mean(axis=1)
    oef_total_b = (oef["base"] + oef["edits"] * 5.0)[idx].mean(axis=1)
    static_entries_b = static["entries"][idx].mean(axis=1)
    setup_b = (static["base"] + static["setup"])[idx].mean(axis=1)
    e_churn_break = (static_base_b - oef_base_b) / oef_edits_b
    state_price_break = (oef_total_b - static_base_b) / static_entries_b
    result = {}
    for test_id, values, unit, note in (
        ("bio_e5_e_churn_break_even", e_churn_break, "J/edit", "static vs nearest dynamic arm, setup excluded"),
        ("bio_e5_state_price_break_even", state_price_break, "J/entry", "5 J/edit, setup excluded"),
        ("bio_e5_static_setup_inclusive_total", setup_b, "J", "static base plus one-time setup"),
    ):
        cpu = cp.asnumpy(values).astype(np.float64)
        result[test_id] = {
            "draws": cpu,
            "summary": bootstrap_summary(cpu, levels),
            "unit": unit,
            "note": note,
        }
    return result


def energy_grids(tables: dict, config: dict) -> tuple[list[dict[str, object]], list[dict[str, object]]]:
    seeds = config["seed_ledger"]["paper_b_m6"]["seeds"]
    by_arm = tables["paper_b_m6"]
    dynamic = ("m4_oef", "m4_raw_mkb", "m5_ewma_mkb")

    def mean_base(arm: str) -> float:
        return float(np.mean([float(by_arm[arm][s]["E_tx_J"]) + float(by_arm[arm][s]["E_cpu_J"]) for s in seeds]))

    def mean_edits(arm: str) -> float:
        return float(np.mean([float(by_arm[arm][s]["Churn_Edits"]) for s in seeds]))

    static_base = mean_base("static_isolation")
    static_entries = float(np.mean([float(by_arm["static_isolation"][s]["Setup_Edits"]) for s in seeds]))
    static_setup_total = float(np.mean([float(by_arm["static_isolation"][s]["E_tx_J"]) + float(by_arm["static_isolation"][s]["E_setup_J"]) for s in seeds]))
    churn_rows = []
    for c in config["statistics"]["break_even_sweeps"]["e_churn_j_per_edit_grid"]:
        totals = {arm: mean_base(arm) + c * mean_edits(arm) for arm in dynamic}
        nearest = min(totals, key=totals.get)
        churn_rows.append(
            {
                "sweep": "e_churn",
                "x_name": "e_churn_j_per_edit",
                "x_value": c,
                "static_total_j": static_base,
                "static_including_setup_j": static_setup_total,
                "oef_total_j": totals["m4_oef"],
                "mkb_total_j": totals["m4_raw_mkb"],
                "ewma_total_j": totals["m5_ewma_mkb"],
                "nearest_dynamic_arm": nearest,
                "nearest_dynamic_total_j": totals[nearest],
                "static_cheapest": static_base <= totals[nearest],
            }
        )
    state_rows = []
    oef_total_5 = mean_base("m4_oef") + 5.0 * mean_edits("m4_oef")
    for price in config["statistics"]["break_even_sweeps"]["state_j_per_installed_entry_grid"]:
        static_total = static_base + price * static_entries
        state_rows.append(
            {
                "sweep": "state_price",
                "x_name": "state_j_per_installed_entry",
                "x_value": price,
                "static_total_j": static_total,
                "static_including_setup_j": static_total + (static_setup_total - static_base),
                "oef_total_j": oef_total_5,
                "mkb_total_j": mean_base("m4_raw_mkb") + 5.0 * mean_edits("m4_raw_mkb"),
                "ewma_total_j": mean_base("m5_ewma_mkb") + 5.0 * mean_edits("m5_ewma_mkb"),
                "nearest_dynamic_arm": "m4_oef",
                "nearest_dynamic_total_j": oef_total_5,
                "static_cheapest": static_total <= oef_total_5,
            }
        )
    return churn_rows, state_rows


def write_heatmap(path: Path, churn_rows: list[dict[str, object]], state_rows: list[dict[str, object]]) -> None:
    """Write a small dependency-free SVG heatmap of the two cost sweeps."""
    cell_w, cell_h, left, top = 86, 38, 86, 54
    width = left + cell_w * len(churn_rows) + 20
    height = top + cell_h * len(state_rows) + 60
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        f'<text x="{left}" y="24" font-family="sans-serif" font-size="14" font-weight="bold">Static runtime-cost margin vs nearest dynamic arm (J)</text>',
        f'<text x="6" y="{top + 14}" font-family="sans-serif" font-size="10">state J/entry</text>',
    ]
    for col, churn in enumerate(churn_rows):
        x = left + col * cell_w + cell_w / 2
        parts.append(f'<text x="{x}" y="{top - 8}" text-anchor="middle" font-family="sans-serif" font-size="10">{churn["x_value"]}</text>')
    for row, state in enumerate(state_rows):
        y = top + row * cell_h
        parts.append(f'<text x="{left - 8}" y="{y + 23}" text-anchor="end" font-family="sans-serif" font-size="10">{state["x_value"]}</text>')
        for col, churn in enumerate(churn_rows):
            static_total = float(state["static_total_j"])
            margin = float(churn["nearest_dynamic_total_j"]) - static_total
            intensity = max(0.0, min(1.0, (margin + 300.0) / 800.0))
            red = int(220 * intensity)
            green = int(210 * (1.0 - intensity) + 40)
            blue = 90
            color = f"rgb({red},{green},{blue})"
            parts.append(f'<rect x="{left + col * cell_w}" y="{y}" width="{cell_w - 2}" height="{cell_h - 2}" fill="{color}"/>')
            parts.append(f'<text x="{left + col * cell_w + cell_w / 2 - 1}" y="{y + 23}" text-anchor="middle" font-family="sans-serif" font-size="9">{margin:.1f}</text>')
    parts.append(f'<text x="{left}" y="{height - 18}" font-family="sans-serif" font-size="10">columns: E_churn J/edit; rows: state J/installed entry; values: positive means static cheaper</text>')
    parts.append("</svg>")
    path.write_text("\n".join(parts) + "\n", encoding="utf-8", newline="\n")


def write_table(path: Path, rows: list[dict[str, object]], metadata: dict[str, str]) -> None:
    table = pa.Table.from_pylist(rows)
    table = table.replace_schema_metadata({k.encode("utf-8"): str(v).encode("utf-8") for k, v in metadata.items()})
    pq.write_table(table, path, compression="zstd")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=ROOT / "scenario_schema.yaml")
    args = parser.parse_args(argv)
    config_path = args.config.resolve()
    root = config_path.parent
    config = load_config(config_path)
    schema_sha = config_hash(config)
    validate_frozen_inputs(root, config)
    validate_seed_ledger(root, config)
    tables = load_tables(root)
    cp, gpu = gpu_runtime()
    levels = [float(x) for x in config["statistics"]["ci_levels"]]
    summaries, seed_rows, draw_rows, gpu_seconds = run_gpu_tests(root, config, tables, cp, levels, schema_sha)
    e5 = energy_bootstrap(cp, tables, config, levels, schema_sha)
    churn_rows, state_rows = energy_grids(tables, config)

    # Add E5 bootstrap results as summary and raw-draw records.
    for test_id, payload in e5.items():
        boot = payload["summary"]
        summaries.append(
            {
                "record_type": "summary",
                "study": "bio_control",
                "test_id": test_id,
                "family": "bio_energy_bootstrap",
                "metric": "break_even",
                "contrast": payload["note"],
                "unit": payload["unit"],
                "source_files": "results/m6/m6_exp1_raw.csv",
                "tier": "tier1_gpu_ensemble",
                "n": len(config["seed_ledger"]["paper_b_m6"]["seeds"]),
                "seed": None,
                "value": boot["mean"],
                "raw_a": None,
                "raw_b": None,
                "mean": boot["mean"],
                "t_ci90_low": None,
                "t_ci90_high": None,
                "t_ci95_low": None,
                "t_ci95_high": None,
                "boot_ci90_low": boot.get("boot_ci90_low"),
                "boot_ci90_high": boot.get("boot_ci90_high"),
                "boot_ci95_low": boot.get("boot_ci95_low"),
                "boot_ci95_high": boot.get("boot_ci95_high"),
                "p_two_sided": None,
                "p_holm": None,
                "tost_margin": None,
                "tost_p": None,
                "tost_p_holm": None,
                "tost_pass": None,
                "tost_pass_holm": None,
                "schema_sha256": schema_sha,
            }
        )
        for draw_index, value in enumerate(payload["draws"]):
            draw_rows.append(
                {
                    "record_type": "bootstrap",
                    "study": "bio_control",
                    "test_id": test_id,
                    "family": "bio_energy_bootstrap",
                    "metric": "break_even",
                    "contrast": payload["note"],
                    "unit": payload["unit"],
                    "tier": "tier1_gpu_ensemble",
                    "draw": draw_index,
                    "value": float(value),
                    "schema_sha256": schema_sha,
                }
            )

    # Add the break-even sweep rows to the raw table as well.
    for row in [*churn_rows, *state_rows]:
        summaries.append(
            {
                "record_type": "sweep",
                "study": "bio_control",
                "test_id": "bio_energy_grid",
                "family": "bio_energy_bootstrap",
                "metric": "total_energy_j",
                "contrast": row["sweep"],
                "unit": "J",
                "source_files": "results/m6/m6_exp1_raw.csv",
                "tier": "tier1_gpu_ensemble",
                "n": len(config["seed_ledger"]["paper_b_m6"]["seeds"]),
                "seed": None,
                "value": row["static_total_j"],
                "raw_a": None,
                "raw_b": None,
                "mean": row["static_total_j"],
                "t_ci90_low": None,
                "t_ci90_high": None,
                "t_ci95_low": None,
                "t_ci95_high": None,
                "boot_ci90_low": None,
                "boot_ci90_high": None,
                "boot_ci95_low": None,
                "boot_ci95_high": None,
                "p_two_sided": None,
                "p_holm": None,
                "tost_margin": None,
                "tost_p": None,
                "tost_p_holm": None,
                "tost_pass": None,
                "tost_pass_holm": None,
                "schema_sha256": schema_sha,
                "grid_name": row["x_name"],
                "grid_value": row["x_value"],
                "arm": row["nearest_dynamic_arm"],
                "static_cheapest": row["static_cheapest"],
                "nearest_dynamic_total_j": row["nearest_dynamic_total_j"],
            }
        )

    metadata = {
        "schema_sha256": schema_sha,
        "config_id": config["config_id"],
        "gpu_name": gpu["name"],
        "gpu_total_bytes": str(gpu["memory_total_bytes"]),
        "bootstrap_draws": str(config["seed_ledger"]["bootstrap"]["draws"]),
        "bootstrap_seed": str(config["seed_ledger"]["bootstrap"]["seed"]),
    }
    write_table(root / "raw_results.parquet", [*summaries, *seed_rows], metadata)
    write_table(root / "results/hybrid/gpu_bootstrap_draws.parquet", draw_rows, metadata)
    write_csv(root / "results/hybrid/break_even_grid.csv", [*churn_rows, *state_rows])
    write_heatmap(root / "results/hybrid/break_even_heatmap.svg", churn_rows, state_rows)
    manifest = {
        "schema_path": str(config_path.relative_to(root)) if config_path.is_relative_to(root) else str(config_path),
        "schema_sha256": schema_sha,
        "schema_file_sha256": sha256(config_path),
        "runner_sha256": sha256(Path(__file__).resolve()),
        "gpu": gpu,
        "bootstrap_draws": int(config["seed_ledger"]["bootstrap"]["draws"]),
        "gpu_bootstrap_seconds_total": gpu_seconds,
        "outputs": {
            "raw_results.parquet": sha256(root / "raw_results.parquet"),
            "gpu_bootstrap_draws.parquet": sha256(root / "results/hybrid/gpu_bootstrap_draws.parquet"),
            "break_even_grid.csv": sha256(root / "results/hybrid/break_even_grid.csv"),
            "break_even_heatmap.svg": sha256(root / "results/hybrid/break_even_heatmap.svg"),
        },
        "s1_sources": {
            name: sha256(root / "results/hybrid" / name)
            for name in (
                "ns3_s1.csv",
                "ns3_s1_timing.csv",
                "python_s1_handover_capacity_weighted_swrr_v02-fifo.csv",
                "python_s1_handover_capacity_weighted_swrr_v01-noqueue.csv",
            )
        },
    }
    (root / "results/hybrid/gpu_run_manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print(f"GPU: {gpu['name']} ({gpu['memory_total_bytes'] / 2**30:.1f} GiB)")
    print(f"schema: {schema_sha}")
    print(f"tests: {len([s for s in summaries if s['record_type'] == 'summary'])}; seed rows: {len(seed_rows)}; bootstrap draws: {len(draw_rows)}")
    for row in summaries:
        if row["record_type"] == "summary":
            print(
                f"{row['test_id']}: mean {row['mean']:.4g} "
                f"boot95 [{row['boot_ci95_low']:.4g}, {row['boot_ci95_high']:.4g}] "
                f"p={row['p_two_sided']} p_holm={row['p_holm']} TOST={row['tost_p']}"
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
