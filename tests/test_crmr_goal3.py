"""Tests for the post-hoc simple-smoothing and realized-churn audit."""
from __future__ import annotations

import math
import unittest

from simulation import crmr_scenario as scenario
from simulation import ddmr
from simulation.crmr_simple import EmaShare, LinearRampShare, choose
from tools.benchmark_crmr_goal3 import _paired, settling_analysis


class SimpleSmoothingTests(unittest.TestCase):
    def test_linear_ramp_never_exceeds_its_cap(self):
        controller = LinearRampShare(step=0.157)
        previous = controller.fraction()
        for _ in range(7):
            controller.update(1.0)
            self.assertLessEqual(controller.fraction() - previous, 0.157 + 1e-12)
            previous = controller.fraction()
        self.assertEqual(controller.fraction(), 1.0)

    def test_ema_step_rise_is_alpha(self):
        controller = EmaShare(alpha=0.157)
        controller.update(1.0)
        self.assertAlmostEqual(controller.fraction(), 0.157, places=12)
        # Stated time constant is the exact zero-order-hold equivalent.
        tau = -scenario.TICK_S / math.log(1.0 - 0.157)
        self.assertAlmostEqual(tau, 0.590, places=2)

    def test_simple_chooser_has_no_ground_truth_flag(self):
        point = [0.1, 0.0, 0.0, 0.0]  # legitimate anomaly coordinate
        chosen = choose(0, 0, point, 1.0, {0}, [10, 20, 30], {10: 1, 20: 2, 30: 3})
        self.assertIn(chosen, (20, 30))
        high = [0.1, 0.0, 0.0, ddmr.ANOMALY_HIGH + 0.1]
        self.assertEqual(choose(0, 0, high, 1.0, {0}, [10, 20, 30], {}), 10)


class RealizedAuditTests(unittest.TestCase):
    def test_paired_interval_is_centred(self):
        row = _paired([2.0, 3.0, 4.0], [1.0, 1.5, 2.0])
        self.assertEqual(row["n"], 3)
        self.assertAlmostEqual(row["mean_diff"], (2.0 - 1.0 + 3.0 - 1.5 + 4.0 - 2.0) / 3)
        self.assertLess(row["ci95_low"], row["mean_diff"])
        self.assertGreater(row["ci95_high"], row["mean_diff"])

    def test_settling_time_is_critically_damped_2_percent_not_4_over_omega(self):
        row = settling_analysis()[0]
        self.assertAlmostEqual(row["exact_critically_damped_2pct_s"], 1.94464, places=5)
        self.assertAlmostEqual(row["claimed_4_over_zeta_omega_s"], 4.0 / 3.0, places=6)
        self.assertGreater(row["ratio_exact_to_claimed"], 1.45)


if __name__ == "__main__":
    unittest.main()
