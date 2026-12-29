"""Non-manifold, one-dimensional CRMR smoothing baselines.

These are deliberately simple alternatives to the phase-weighted manifold:
the same global anomaly monitor and DDMR hysteresis decide whether defence is
desired, but there is no pairwise distance matrix, clustering, centroid lookup
or union--find. A single real share ``p`` is ramped or exponentially smoothed.
Legitimate flows are separated from attack flows using only the flow's own
fourth anomaly coordinate, never the ground-truth ``Request.attack`` flag.

The baselines are post-hoc and exploratory. They do not change the frozen
CRMR controller or any V1/V2 result.
"""
from __future__ import annotations

from dataclasses import dataclass

from simulation import ddmr


@dataclass
class LinearRampShare:
    """Move the replica share by at most ``step`` per control tick."""

    step: float = 0.157
    share: float = 0.0

    def fraction(self) -> float:
        return self.share

    def update(self, desired: float) -> None:
        desired = min(1.0, max(0.0, desired))
        if desired > self.share:
            self.share = min(desired, self.share + self.step)
        elif desired < self.share:
            self.share = max(desired, self.share - self.step)


@dataclass
class EmaShare:
    """First-order scalar EMA on DDMR's binary defence decision.

    ``alpha=0.157`` gives a 0.157 maximum per-tick rise on a 0->1 step,
    matching CRMR's theoretical peak share change. The equivalent continuous
    time constant is ``-tick / ln(1 - alpha) = 0.590 s`` at tick=0.1 s.
    """

    alpha: float = 0.157
    share: float = 0.0

    def fraction(self) -> float:
        return self.share

    def update(self, desired: float) -> None:
        self.share += self.alpha * (desired - self.share)
        self.share = min(1.0, max(0.0, self.share))


def choose(
    consumer: int,
    block: int,
    flow_point,
    share: float,
    attacked_blocks: set[int],
    instances: list[int],
    instance_latency_ms: dict[int, float],
) -> int:
    """Same hash draw and replica choice as CRMR, without a phase manifold.

    The local fourth coordinate replaces the manifold component check. This is
    still an anomaly-detector rule, not an oracle: ``Request.attack`` is not
    consulted. An anomalous flow stays on the primary instance.
    """
    primary = instances[0]
    if share <= 0.0 or block not in attacked_blocks:
        return primary
    if float(flow_point[3]) >= ddmr.ANOMALY_HIGH:
        return primary
    draw = (
        (consumer * 73_856_093) ^ (block * 19_349_663) ^ 0x9E37_79B9
    ) % 10_000 / 10_000.0
    if draw >= share:
        return primary
    candidates = instances[1:]
    if not candidates:
        return primary
    return min(
        candidates,
        key=lambda node: (instance_latency_ms.get(node, float("inf")), node),
    )
