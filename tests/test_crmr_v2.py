"""Tests for the CRMR V2 lightweight H0 path and exploratory extensions."""

from __future__ import annotations

import math
import unittest

import numpy as np

from simulation import crmr
from simulation import crmr_packet as packet
from simulation import crmr_scenario as scenario
from simulation import ddmr


class PhaseLawTests(unittest.TestCase):
    def test_phase_target_is_the_frozen_clipped_linear_law(self):
        # The submitted manuscript's sigmoid with slope s was not the code.
        self.assertAlmostEqual(crmr.phase_target(0.2), 0.0)
        self.assertAlmostEqual(crmr.phase_target(0.5), math.pi / 4.0)
        self.assertAlmostEqual(crmr.phase_target(0.8), math.pi / 2.0)
        self.assertAlmostEqual(crmr.phase_target(0.35), math.pi / 8.0)

    def test_gain_fields_change_the_dynamics_and_default_is_frozen(self):
        slow = crmr.PhaseController(omega=1.0, zeta=1.0)
        fast = crmr.PhaseController(omega=10.0, zeta=1.0)
        default = crmr.PhaseController()
        frozen = crmr.PhaseController(zeta=1.0, omega=3.0)
        self.assertEqual(default.zeta, 1.0)
        self.assertEqual(default.omega, 3.0)
        for _ in range(10):
            slow.update(0.8, 0.1)
            fast.update(0.8, 0.1)
            default.update(0.8, 0.1)
            frozen.update(0.8, 0.1)
        self.assertGreater(fast.theta, slow.theta)
        # Default construction remains numerically the frozen V1 trajectory.
        self.assertEqual(default.theta, frozen.theta)


class H0EquivalenceTests(unittest.TestCase):
    def test_union_find_matches_ripser_reference_labels_on_random_clouds(self):
        rng = np.random.default_rng(11)
        for _ in range(25):
            points = rng.normal(0.35, 0.18, size=(60, 4))
            theta = float(rng.uniform(0.0, math.pi / 2.0))
            radius = float(rng.uniform(1.0, 2.0))
            coordinates, eps = crmr.phase_coordinates(points, theta, radius)
            self.assertEqual(
                crmr.h0_labels(coordinates, eps),
                ddmr._components(coordinates, eps),
            )

    def test_h0_runtime_does_not_need_ripser(self):
        rng = np.random.default_rng(12)
        points = rng.normal(0.2, 0.05, size=(40, 4))
        original = ddmr._ripser
        ddmr._ripser = None
        try:
            manifold = crmr.compute_phase_manifold(points, 1.0, 1.5)
        finally:
            ddmr._ripser = original
        self.assertEqual(manifold.method, "h0")
        self.assertIsNone(manifold.b1)
        self.assertEqual(len(manifold.labels), len(points))
        self.assertEqual(manifold.b0, len(set(manifold.labels)))

    def test_default_partition_matches_legacy_partition_for_seed(self):
        fast = scenario.run_seed(2030, "sustained", partitioner="h0")
        legacy = scenario.run_seed(2030, "sustained", partitioner="ripser")
        for field in (
            "cdr_mean",
            "cdr_block0",
            "peak_churn",
            "tv_churn",
            "delivered_window",
        ):
            self.assertAlmostEqual(
                getattr(fast.runs["crmr"], field),
                getattr(legacy.runs["crmr"], field),
                places=9,
            )
        self.assertEqual(
            fast.runs["crmr"].attack_flagged,
            legacy.runs["crmr"].attack_flagged,
        )


class AdversaryGenerationTests(unittest.TestCase):
    def test_default_stream_is_deterministic_and_capped(self):
        windows = [(30.0, 31.0)]
        first = scenario.generate_requests(2030, windows, "default")
        again = scenario.generate_requests(2030, windows, "default")
        self.assertEqual(first, again)
        attack = [r for r in first if r.attack]
        self.assertTrue(300 < len(attack) < 700)
        self.assertEqual({r.consumer for r in attack}, set(scenario.base.bots()))

    def test_low_rate_variant_uses_many_virtual_identities(self):
        requests = scenario.flapping_attack(
            2030, [(30.0, 32.0)], "low_rate"
        )
        identities = {r.consumer for r in requests}
        self.assertGreater(len(identities), 500)
        self.assertLessEqual(len(identities), 1000)
        self.assertTrue(all(r.source_node is not None for r in requests))
        self.assertTrue(
            all(r.source_node in set(scenario.base.bots()) for r in requests)
        )

    def test_jitter_mimic_uses_lower_jitter_than_default(self):
        default = scenario.flapping_attack(
            2030, [(30.0, 35.0)], "default"
        )
        mimic = scenario.flapping_attack(
            2030, [(30.0, 35.0)], "jitter_mimic"
        )
        self.assertGreater(
            sum(r.jitter_ms for r in default) / len(default), 25.0
        )
        self.assertLess(
            sum(r.jitter_ms for r in mimic) / len(mimic), 4.0
        )


class PacketSmokeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.requests = packet.generate_packet_requests(
            2030, packet.SCENARIO_WINDOWS["sustained"]
        )
        cls.static = packet.simulate_packet(
            "static", 2030, "sustained", requests=cls.requests
        )
        cls.ddmr = packet.simulate_packet(
            "ddmr", 2030, "sustained", requests=cls.requests
        )
        cls.crmr = packet.simulate_packet(
            "crmr", 2030, "sustained", requests=cls.requests
        )

    def test_ddmr_restores_delivery_with_finite_pit_and_service_queues(self):
        self.assertGreater(self.ddmr.cdr_mean, 90.0)
        # One attacked block: static delivery is bounded by its share of the
        # saturated service queue, around 30%.
        self.assertLess(self.static.cdr_mean, 40.0)
        self.assertGreater(self.ddmr.pit_peak, 0)
        self.assertGreater(self.ddmr.service_completions, 0)

    def test_crmr_beats_static_but_ramp_is_visible_at_packet_level(self):
        self.assertGreater(self.crmr.cdr_mean, self.static.cdr_mean + 50.0)
        self.assertLess(self.crmr.cdr_mean, self.ddmr.cdr_mean)
        self.assertLessEqual(self.crmr.peak_churn, 0.5)

    def test_aggregation_requires_matched_names(self):
        aggregated = packet.simulate_packet(
            "static",
            2030,
            "sustained",
            requests=self.requests,
            aggregate_attack=True,
        )
        self.assertGreater(aggregated.aggregation_hits, 0)
        self.assertEqual(self.static.aggregation_hits, 0)
        self.assertGreater(
            aggregated.delivered_window, self.static.delivered_window
        )


if __name__ == "__main__":
    unittest.main()
