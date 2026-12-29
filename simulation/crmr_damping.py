# 7g-backhaul-simulation
# Copyright (C) 2026 MILAN NIKOLIC
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.

"""Post-hoc scalar damping baselines for the CRMR audit.

Both controllers expose the small interface ``CrmrRouter.choose`` uses:
``theta``, ``fraction()``, ``radius`` and ``crossings``. They therefore run
through the same manifold, hash draw, instances and request stream as CRMR.
Only the temporal map from anomaly to the routed share differs.

* ``ScalarEmaController`` exponentially smooths the *target phase* and then
  applies the same ``sin^2`` share. It is a one-state low-pass baseline.
* ``HysteresisBackoffController`` is a binary Schmitt trigger with a minimum
  dwell on each side and a post-exit cooldown. It reduces the number of
  transitions; its per-transition peak is one by construction.

These are not substituted for the frozen CRMR arm and are exploratory.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

from simulation import crmr


@dataclass
class ScalarEmaController:
    tau_s: float = 1.0
    theta: float = 0.0
    radius: float = 1.0
    crossings: int = 0
    _phase: float = 0.0
    _last_side: int = -1

    def fraction(self) -> float:
        return math.sin(self.theta) ** 2

    def update(self, anomaly: float, dt: float) -> None:
        target_phase = crmr.phase_target(anomaly)
        alpha = 1.0 - math.exp(-dt / max(self.tau_s, 1e-9))
        self._phase += alpha * (target_phase - self._phase)
        self.theta = self._phase
        self.radius = 1.0 + crmr.RADIUS_GAIN * min(1.0, max(0.0, anomaly))
        side = 1 if self.theta >= crmr.GATE else 0
        if side != self._last_side:
            if self._last_side != -1:
                self.crossings += 1
            self._last_side = side


@dataclass
class HysteresisBackoffController:
    enter: float = 0.80
    leave: float = 0.20
    on_ticks: int = 5
    off_ticks: int = 10
    cooldown_s: float = 1.0
    theta: float = 0.0
    radius: float = 1.0
    crossings: int = 0
    _active: bool = False
    _on_count: int = 0
    _off_count: int = 0
    _time: float = 0.0
    _cooldown_until: float = 0.0
    _last_side: int = -1
    _fraction: float = 0.0

    def fraction(self) -> float:
        return self._fraction

    def update(self, anomaly: float, dt: float) -> None:
        self._time += dt
        if not self._active:
            self._on_count = self._on_count + 1 if anomaly >= self.enter else 0
            if (
                self._on_count >= self.on_ticks
                and self._time >= self._cooldown_until
            ):
                self._active = True
                self._off_count = 0
        else:
            self._off_count = self._off_count + 1 if anomaly <= self.leave else 0
            if self._off_count >= self.off_ticks:
                self._active = False
                self._on_count = 0
                self._cooldown_until = self._time + self.cooldown_s
        self.theta = crmr.PHASE_MAX if self._active else 0.0
        self._fraction = 1.0 if self._active else 0.0
        self.radius = 1.0 + crmr.RADIUS_GAIN * min(1.0, max(0.0, anomaly))
        side = 1 if self.theta >= crmr.GATE else 0
        if side != self._last_side:
            if self._last_side != -1:
                self.crossings += 1
            self._last_side = side
