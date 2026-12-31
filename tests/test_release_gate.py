"""Tests for the release provenance gate."""
from __future__ import annotations

import unittest

from tools import release_gate as gate


class ReleaseGateTests(unittest.TestCase):
    def test_headline_values_reduce_from_raw_artifacts(self):
        metrics = gate.computed_headline_metrics(gate.ROOT)
        self.assertAlmostEqual(metrics["bio_oef_goodput_pct"], 84.6516267, places=6)
        self.assertAlmostEqual(metrics["bio_static_goodput_pct"], 86.4814233, places=6)
        self.assertAlmostEqual(metrics["bio_combined_goodput_pct"], 48.2332733, places=6)
        self.assertLess(abs(metrics["bio_break_even_mj"] - 0.1976), 0.001)
        self.assertLess(abs(metrics["bio_churn_break_even_j"] - 0.18482), 0.001)
        self.assertAlmostEqual(metrics["crmr_peak_reduction_pct"], 84.3366667, places=5)

    def test_placeholder_detection_is_blocking_and_line_accurate(self):
        import tempfile
        from pathlib import Path

        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            for rel in gate.TARGETS:
                path = root / rel
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("clean\n", encoding="utf-8")
            (root / gate.PAPERS[0]).write_text("field\nTBD later\n", encoding="utf-8")
            checks = gate._placeholder_checks(root)
            bad = [c for c in checks if not c.ok]
            self.assertEqual(len(bad), 1)
            self.assertIn(":2", bad[0].detail)
            self.assertIn("TBD", bad[0].detail)

    def test_rendered_pdfs_sources_and_release_copy_agree(self):
        checks = gate._surface_claim_checks(gate.ROOT)
        self.assertEqual(len(checks), 3)
        self.assertTrue(all(c.ok for c in checks), [c.detail for c in checks if not c.ok])

    def test_public_packet_links_and_hashes_match(self):
        checks = gate._manifest_checks(gate.ROOT)
        self.assertTrue(checks)
        self.assertTrue(all(c.ok for c in checks), [c.detail for c in checks if not c.ok])

    def test_preflight_interaction_and_energy_bands(self):
        from tools import trilogy_preflight

        factorial = {
            row["metric"]: row for row in trilogy_preflight.factorial_interaction_rows(gate.ROOT)
        }
        self.assertAlmostEqual(factorial["legitimate_goodput"]["mean_interaction"], -32.6387, places=3)
        self.assertAlmostEqual(
            factorial["pre_attack_false_positive_edits"]["mean_interaction"], 175.1333, places=3
        )
        energy = trilogy_preflight.bio_energy_sensitivity(gate.ROOT)
        break_even = {row["quantity"]: row["value"] for row in energy["break_even_rows"]}
        self.assertAlmostEqual(
            break_even["E_churn break-even for static to be cheapest of all arms"], 0.243325, places=5
        )
        self.assertAlmostEqual(
            break_even["state/memory-price break-even of static at 5 J/edit"], 0.937269, places=5
        )
        self.assertAlmostEqual(
            break_even["static total when its one-time setup is charged once"], 1989.005, places=2
        )


if __name__ == "__main__":
    unittest.main()
