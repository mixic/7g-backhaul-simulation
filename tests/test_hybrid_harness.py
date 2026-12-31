"""Artifact checks for the GPU / ns-3 pre-flight harness."""
from __future__ import annotations

import hashlib
import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(
    importlib.util.find_spec("pyarrow") and importlib.util.find_spec("yaml"),
    "hybrid harness dependencies are not installed",
)
class HybridHarnessTests(unittest.TestCase):
    def test_schema_hashes_and_seed_ledgers(self):
        import csv
        import yaml

        config = yaml.safe_load((ROOT / "scenario_schema.yaml").read_text(encoding="utf-8"))
        for rel, expected in config["frozen_inputs"].items():
            digest = hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()
            self.assertEqual(digest, expected, rel)
        expected = config["seed_ledger"]["paper_b_m4"]["seeds"]
        with (ROOT / "results/m4/final_benchmark_raw.csv").open(newline="", encoding="utf-8") as handle:
            observed = sorted({int(row["seed"]) for row in csv.DictReader(handle)})
        self.assertEqual(observed, expected)
        self.assertEqual(len(config["seed_ledger"]["s1_calibration"]["seeds"]), 30)

    def test_gpu_outputs_are_complete_and_stable(self):
        import pyarrow.compute as pc
        import pyarrow.parquet as pq

        raw_path = ROOT / "raw_results.parquet"
        draws_path = ROOT / "results/hybrid/gpu_bootstrap_draws.parquet"
        raw = pq.read_table(raw_path)
        draws = pq.read_table(draws_path)
        summary = raw.filter(pc.equal(raw["record_type"], "summary")).to_pylist()
        seeds = raw.filter(pc.equal(raw["record_type"], "seed")).to_pylist()
        self.assertEqual(len(summary), 19)
        self.assertEqual(len(seeds), 480)
        self.assertEqual(draws.num_rows, 950_000)
        by_id = {row["test_id"]: row for row in summary}
        self.assertAlmostEqual(by_id["bio_e1_goodput"]["mean"], -1.8297966667, places=6)
        self.assertAlmostEqual(by_id["bio_e2_peak_speed"]["mean"], -3.66, places=6)
        self.assertAlmostEqual(by_id["crmr_ramp_sustained"]["mean"], 1.7099624554, places=6)
        self.assertAlmostEqual(by_id["s1_fifo_delivery"]["mean"], -0.008, places=6)
        self.assertTrue(by_id["s1_fifo_delivery"]["tost_pass"])
        self.assertEqual(by_id["s1_fifo_delivery"]["tost_pass_holm"], True)

    def test_ns3_and_python_calibration_cover_the_same_seeds(self):
        import csv

        for name in (
            "ns3_s1.csv",
            "ns3_s1_timing.csv",
            "python_s1_handover_capacity_weighted_swrr_v02-fifo.csv",
            "python_s1_handover_capacity_weighted_swrr_v01-noqueue.csv",
        ):
            with (ROOT / "results/hybrid" / name).open(newline="", encoding="utf-8") as handle:
                rows = list(csv.DictReader(handle))
            self.assertEqual(len(rows), 60 if name.startswith("ns3_s1") else 30, name)
            if name.startswith("ns3_s1"):
                self.assertEqual(len({int(r["seed"]) for r in rows}), 30)


if __name__ == "__main__":
    unittest.main()
