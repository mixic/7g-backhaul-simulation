"""Tests for the post-hoc bio-control and CRMR hardening analyses."""
from __future__ import annotations

import math
import unittest

from simulation import crmr
from simulation.crmr_damping import HysteresisBackoffController, ScalarEmaController
from tools import benchmark_crmr_hardening as crmr_audit
from tools import bio_control_hardening as bio


class EquivalenceTests(unittest.TestCase):
    def test_paired_interval_and_tost_match_committed_rows(self):
        rows = bio.equivalence_rows()
        oef = [r for r in rows if r["contrast"] == "OEF minus static isolation"]
        self.assertEqual(len(oef), 3)
        primary = oef[0]
        self.assertAlmostEqual(float(primary["paired_diff"]), -0.0182979667, places=9)
        self.assertAlmostEqual(float(primary["ci95_low"]), -0.0768017536, places=9)
        self.assertAlmostEqual(float(primary["ci95_high"]), 0.0402058202, places=9)
        self.assertEqual(primary["margin_role"], "declared SESOI")
        self.assertEqual(primary["tost_pass_0p05"], False)
        self.assertAlmostEqual(float(primary["min_margin_passing_tost"]), 0.0669014894, places=9)
        self.assertEqual(oef[-1]["tost_pass_0p05"], True)

    def test_speed_contrast_only_passes_at_loose_margin(self):
        rows = [
            r for r in bio.equivalence_rows()
            if r["contrast"] == "4-D MKB minus 1-D limiter"
        ]
        self.assertEqual([r["tost_pass_0p05"] for r in rows], [False, False, True])
        self.assertAlmostEqual(float(rows[0]["paired_diff"]), -3.66, places=9)
        self.assertGreater(float(rows[0]["min_margin_passing_tost"]), 40.0)

    def test_tost_rejects_a_large_difference(self):
        p, passed = bio._tost(0.10, 0.01, 29, 0.02)
        self.assertFalse(passed)
        self.assertGreater(p, 0.05)


class CrDampingTests(unittest.TestCase):
    def test_ema_is_a_one_state_low_pass(self):
        c = ScalarEmaController(tau_s=1.0)
        for _ in range(200):
            c.update(1.0, 0.1)
        self.assertAlmostEqual(c.theta, crmr.phase_target(1.0), places=3)
        self.assertAlmostEqual(c.fraction(), math.sin(c.theta) ** 2, places=12)

    def test_hysteresis_needs_dwell_and_has_cooldown(self):
        c = HysteresisBackoffController()
        for _ in range(4):
            c.update(0.9, 0.1)
        self.assertEqual(c.fraction(), 0.0)
        c.update(0.9, 0.1)
        self.assertEqual(c.fraction(), 1.0)
        for _ in range(9):
            c.update(0.1, 0.1)
        self.assertEqual(c.fraction(), 1.0)
        c.update(0.1, 0.1)
        self.assertEqual(c.fraction(), 0.0)
        # Cooldown blocks an immediate re-entry even after enough high ticks.
        for _ in range(4):
            c.update(0.9, 0.1)
        self.assertEqual(c.fraction(), 0.0)


class FrequencySweepTests(unittest.TestCase):
    def test_periodic_windows_hold_duty_and_total_on_time(self):
        for period in crmr_audit.PERIODS:
            windows = crmr_audit.periodic_windows(period)
            self.assertAlmostEqual(sum(b - a for a, b in windows), 15.0)
            self.assertAlmostEqual(sum(b - a for a, b in windows) / 30.0, 0.5)
            for (a0, b0), (a1, b1) in zip(windows, windows[1:]):
                self.assertLessEqual(b0, a1)

    def test_crossover_detects_sign_change(self):
        rows = []
        for period, crmr_cdr, ema_cdr in ((2.0, 90.0, 95.0), (1.0, 96.0, 94.0)):
            for arm, value in (("crmr", crmr_cdr), ("ema", ema_cdr), ("static", 80.0)):
                rows.append(
                    {
                        "period_s": str(period),
                        "strategy": arm,
                        "metric": "cdr_mean",
                        "mean": str(value),
                        "ci95": "0.1",
                    }
                )
        cross = crmr_audit._crossover(rows)
        self.assertEqual(len(cross["crossovers"]), 1)
        self.assertGreaterEqual(cross["crossovers"][0]["frequency_hz"], 0.5)
        self.assertLessEqual(cross["crossovers"][0]["frequency_hz"], 1.0)


if __name__ == "__main__":
    unittest.main()
