"""Packet-level PIT validation of CRMR on a small NDN topology.

This is a deliberately small SimPy discrete-event model, not ns-3/ndnSIM.
It adds the data-plane mechanisms the V1 fluid model omits:

* one finite Pending Interest Table at the gateway, shared by every flow;
* Interest lifetimes, PIT-full drops and PIT timeouts;
* Interest aggregation for identical names;
* one FIFO service queue per service instance with 200 Interests/s capacity;
* application-level CDR and latency measured from delivered Data packets.

Topology: 20 access nodes, one gateway, three service instances (primary and
two replicas) = 24 nodes.  Physically there are 16 legitimate access nodes
and four botnet access nodes; virtual flow identities map onto those nodes so
that per-flow telemetry remains below the V1 anomaly threshold.

The control loop (0.1 s tick, 1 s block window, 2 s manifold epoch, same
AnomalyMonitor/BlockMonitor, DDMR hystereses, CRMR phase law) is the V1 law.
The point of this experiment is external validity of the *data plane*, not a
replacement for the 100-node fluid result or for an ns-3 reproduction.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass, field

import simpy

from simulation import crmr
from simulation import ddmr
from simulation.ddmr_scenario import Request

# -- small topology / traffic -------------------------------------------------
SIM_S = 60.0
TICK_S = 0.1
LEGIT_RPS = 200.0
ATTACK_RPS = 500.0
CAPACITY_RPS = 200.0
SERVICE_S = 1.0 / CAPACITY_RPS
LEGIT_VIRTUAL_CLIENTS = 400
LEGIT_ACCESS_NODES = 16
BOT_ACCESS_NODES = 4
BOT_COUNT = 20
ACCESS_NODES = LEGIT_ACCESS_NODES + BOT_ACCESS_NODES
GATEWAY = ACCESS_NODES
PRIMARY = GATEWAY + 1
REPLICAS = (GATEWAY + 2, GATEWAY + 3)
INSTANCES = (PRIMARY, *REPLICAS)
NODE_COUNT = GATEWAY + 4

JITTER_LEGIT_MS = 2.0
JITTER_ATTACK_MS = 30.0
WARMUP_S = 10.0
BLOCK_WINDOW_S = 1.0
MANIFOLD_PERIOD_S = 2.0
LINK_ACCESS_TO_GATEWAY_MS = 2.0
SERVICE_LATENCY_MS = {PRIMARY: 5.0, REPLICAS[0]: 8.0, REPLICAS[1]: 8.0}

#: Packet-level resources.  The finite PIT is shared by legitimate and attack
#: Interests; a Data packet is only useful if its PIT entry is still pending.
#: Each service instance additionally has a bounded FIFO request queue.  The
#: queue bound matters: without it an overloaded server would spend forever on
#: Interests that already timed out, which is not a drop-tail router model.
PIT_CAPACITY = 256
INTEREST_LIFETIME_S = 1.00
SERVICE_QUEUE_CAPACITY = 128
PIT_CAPACITY_SWEEP = (64, 128, 256, 512)

SCENARIO_WINDOWS = {
    "flapping": tuple(
        (30.0 + 6.0 * index, 33.0 + 6.0 * index) for index in range(5)
    ),
    "sustained": ((30.0, 45.0),),
}
STRATEGIES = ("static", "ddmr", "crmr")


class SmallTopology:
    """All-pairs latency for a logical 24-node access/gateway/service graph."""

    def __init__(self) -> None:
        self.node_count = NODE_COUNT
        self.distance_ms = [
            [0.0 for _ in range(NODE_COUNT)] for _ in range(NODE_COUNT)
        ]
        for left in range(NODE_COUNT):
            for right in range(NODE_COUNT):
                if left == right:
                    continue
                self.distance_ms[left][right] = self._path_ms(left, right)

    @staticmethod
    def _path_ms(left: int, right: int) -> float:
        if left == right:
            return 0.0

        def is_access(node: int) -> bool:
            return 0 <= node < ACCESS_NODES

        def is_service(node: int) -> bool:
            return node in INSTANCES

        # Every access node and every service node is one logical link from
        # the gateway.  The access link costs 2 ms; the service link carries
        # the instance's propagation latency.
        left_cost = (
            LINK_ACCESS_TO_GATEWAY_MS
            if is_access(left)
            else SERVICE_LATENCY_MS.get(left, 0.0)
        )
        right_cost = (
            LINK_ACCESS_TO_GATEWAY_MS
            if is_access(right)
            else SERVICE_LATENCY_MS.get(right, 0.0)
        )
        if left == GATEWAY or right == GATEWAY:
            # The gateway is the common endpoint, so only the other side costs.
            return right_cost if left == GATEWAY else left_cost
        # Any other pair traverses its two gateway links.
        return left_cost + right_cost


@dataclass
class PacketArmResult:
    strategy: str
    seed: int
    scenario: str
    pit_capacity: int
    interest_lifetime_s: float
    cdr_mean: float
    cdr_cycles: list[float]
    cdr_window: float
    delivered_window: int
    legit_window: int
    p95_ms: float
    peak_churn: float
    tv_churn: float
    switches: int
    legitimate_delivered: int
    legitimate_total: int
    attack_delivered: int
    attack_total: int
    pit_peak: int
    pit_mean: float
    pit_drops_legit: int
    pit_drops_attack: int
    timeouts_legit: int
    timeouts_attack: int
    aggregation_hits: int
    service_drops_legit: int
    service_drops_attack: int
    service_completions: int
    late_data: int
    attacks_flagged: int
    attacks_observed: int


def _percentile(values: list[float], fraction: float) -> float:
    if not values:
        return float("nan")
    ordered = sorted(values)
    rank = fraction * (len(ordered) - 1)
    lower = int(rank)
    upper = min(lower + 1, len(ordered) - 1)
    return ordered[lower] + (ordered[upper] - ordered[lower]) * (rank - lower)


def _in_cycle(time_s: float, cycles) -> int | None:
    for index, (start, end) in enumerate(cycles):
        if start <= time_s < end:
            return index
    return None


def generate_packet_requests(seed: int, windows) -> list[Request]:
    """Legitimate and bot Poisson streams for the packet testbed.

    Every request has a unique application-level content name assigned by the
    simulator, so the default run disables aggregation.  Jitter is the
    pre-sampling jitter law used by V1; the data-plane latency is measured from
    actual Data delivery, not from this attribute.
    """
    rng = random.Random(seed * 104_729 + 17)
    requests: list[Request] = []
    time_s = 0.0
    while True:
        time_s += rng.expovariate(LEGIT_RPS)
        if time_s >= SIM_S:
            break
        virtual_client = rng.randrange(LEGIT_VIRTUAL_CLIENTS)
        requests.append(
            Request(
                time_s=time_s,
                consumer=virtual_client,
                block=0,
                attack=False,
                jitter_ms=rng.expovariate(1.0 / JITTER_LEGIT_MS),
                source_node=virtual_client % LEGIT_ACCESS_NODES,
            )
        )
    for start, end in windows:
        time_s = start
        while True:
            time_s += rng.expovariate(ATTACK_RPS)
            if time_s >= end:
                break
            bot = rng.randrange(BOT_COUNT)
            requests.append(
                Request(
                    time_s=time_s,
                    consumer=10_000 + bot,
                    block=0,
                    attack=True,
                    jitter_ms=10.0 + rng.expovariate(1.0 / JITTER_ATTACK_MS),
                    source_node=LEGIT_ACCESS_NODES + (bot % BOT_ACCESS_NODES),
                )
            )
    requests.sort(key=lambda request: request.time_s)
    return requests


@dataclass
class _Pending:
    name: str
    node: int
    created_s: float
    parties: list[tuple[Request, float]] = field(default_factory=list)
    state: str = "pending"


class PacketDataPlane:
    """Finite-PIT, finite-capacity service queues with explicit Data packets."""

    def __init__(
        self,
        env: simpy.Environment,
        *,
        capacity: int = PIT_CAPACITY,
        lifetime_s: float = INTEREST_LIFETIME_S,
        aggregate_attack: bool = False,
    ) -> None:
        self.env = env
        self.capacity = int(capacity)
        self.lifetime_s = float(lifetime_s)
        self.aggregate_attack = bool(aggregate_attack)
        self.pit: dict[str, _Pending] = {}
        self.resources = {
            node: simpy.Resource(env, capacity=1) for node in INSTANCES
        }
        self.in_system = {node: 0 for node in INSTANCES}
        self._completed_by_attack: dict[str, int] = {}
        self._sequence = 0
        self.pit_integral = 0.0
        self._last_pit_time = 0.0
        self.pit_peak = 0
        self.pit_drops_legit = 0
        self.pit_drops_attack = 0
        self.timeouts_legit = 0
        self.timeouts_attack = 0
        self.aggregation_hits = 0
        self.service_drops_legit = 0
        self.service_drops_attack = 0
        self.service_completions = 0
        self.late_data = 0
        self.delivered_latencies: list[float] = []
        self.window_delivered_latencies: list[float] = []
        self.delivered_legit_total = 0
        self.delivered_attack_total = 0
        self.legit_total = 0
        self.attack_total = 0
        self.legit_window_total = 0
        self.legit_window_delivered = 0
        self.cycle_legit: list[int] = []
        self.cycle_delivered: list[int] = []
        self.windows: tuple[tuple[float, float], ...] = ()
        self._cycle_count = 0

    def set_windows(self, windows) -> None:
        self.windows = tuple(windows)
        self._cycle_count = len(self.windows)
        self.cycle_legit = [0] * self._cycle_count
        self.cycle_delivered = [0] * self._cycle_count

    def _name_for(self, request: Request) -> str:
        if request.attack and self.aggregate_attack:
            return "/block0/attack/shared"
        self._sequence += 1
        kind = "a" if request.attack else "l"
        return f"/block0/{kind}/{self._sequence:08d}"

    def schedule(self, request: Request, node: int):
        """Process for one Interest: wait for its arrival, then enter PIT."""
        name = self._name_for(request)
        start = self.env.now
        delay = max(0.0, request.time_s - start)
        return self.env.process(self._arrive(request, node, name, delay))

    def _arrive(self, request: Request, node: int, name: str, delay: float):
        yield self.env.timeout(delay)
        now = self.env.now
        if request.attack:
            self.attack_total += 1
        else:
            self.legit_total += 1
            cycle = _in_cycle(request.time_s, self.windows)
            if cycle is not None:
                self.legit_window_total += 1
                self.cycle_legit[cycle] += 1
        if name in self.pit:
            self.aggregation_hits += 1
            self.pit[name].parties.append((request, now))
            return
        if len(self.pit) >= self.capacity:
            if request.attack:
                self.pit_drops_attack += 1
            else:
                self.pit_drops_legit += 1
            return
        if self.in_system[node] >= SERVICE_QUEUE_CAPACITY:
            # Bounded egress queue: drop before installing a PIT entry.  The
            # aggregate load still reaches the block monitor, but no Data can
            # return for this Interest.
            if request.attack:
                self.service_drops_attack += 1
            else:
                self.service_drops_legit += 1
            return
        entry = _Pending(name=name, node=node, created_s=now)
        entry.parties.append((request, now))
        self.pit[name] = entry
        self.pit_peak = max(self.pit_peak, len(self.pit))
        self.env.process(self._timeout(entry))
        self.in_system[node] += 1
        self.env.process(self._service(entry))

    def _timeout(self, entry: _Pending):
        yield self.env.timeout(self.lifetime_s)
        if entry.state != "pending" or self.pit.get(entry.name) is not entry:
            return
        entry.state = "timeout"
        del self.pit[entry.name]
        for request, _ in entry.parties:
            if request.attack:
                self.timeouts_attack += 1
            else:
                self.timeouts_legit += 1

    def _service(self, entry: _Pending):
        with self.resources[entry.node].request() as request:
            yield request
            yield self.env.timeout(SERVICE_S)
        self.in_system[entry.node] -= 1
        self.service_completions += 1
        if entry.state != "pending" or self.pit.get(entry.name) is not entry:
            self.late_data += 1
            return
        entry.state = "done"
        del self.pit[entry.name]
        now = self.env.now
        for request, arrival in entry.parties:
            latency_ms = 1000.0 * (now - arrival)
            if request.attack:
                self.delivered_attack_total += 1
            else:
                self.delivered_legit_total += 1
                self.delivered_latencies.append(latency_ms)
                cycle = _in_cycle(request.time_s, self.windows)
                if cycle is not None:
                    self.legit_window_delivered += 1
                    self.cycle_delivered[cycle] += 1
                    self.window_delivered_latencies.append(latency_ms)

    def sample_pit(self, now: float) -> None:
        """Integrate PIT occupancy from the previous sample to ``now``."""
        elapsed = max(0.0, now - self._last_pit_time)
        self.pit_integral += len(self.pit) * elapsed
        self._last_pit_time = now
        self.pit_peak = max(self.pit_peak, len(self.pit))

    def mean_pit(self) -> float:
        return self.pit_integral / SIM_S if SIM_S > 0 else 0.0

    def backlog_ms(self, node: int) -> float:
        """Current queued workload as a service-time estimate (ms)."""
        return 1000.0 * self.in_system[node] / CAPACITY_RPS


def simulate_packet(
    strategy: str,
    seed: int,
    scenario: str,
    *,
    pit_capacity: int = PIT_CAPACITY,
    interest_lifetime_s: float = INTEREST_LIFETIME_S,
    aggregate_attack: bool = False,
    requests: list[Request] | None = None,
) -> PacketArmResult:
    if strategy not in STRATEGIES:
        raise ValueError(strategy)
    windows = SCENARIO_WINDOWS[scenario]
    cycles = tuple(windows)
    topology = SmallTopology()
    if requests is None:
        requests = generate_packet_requests(seed, windows)

    env = simpy.Environment()
    plane = PacketDataPlane(
        env,
        capacity=pit_capacity,
        lifetime_s=interest_lifetime_s,
        aggregate_attack=aggregate_attack,
    )
    plane.set_windows(windows)
    monitor = ddmr.AnomalyMonitor()
    block_monitor = ddmr.BlockMonitor(warmup_s=WARMUP_S, window_s=BLOCK_WINDOW_S)
    dimension_controller = (
        ddmr.DimensionController() if strategy == "ddmr" else None
    )
    phase_controller = crmr.PhaseController() if strategy == "crmr" else None
    ddmr_router = ddmr.DdmrRouter() if strategy == "ddmr" else None
    crmr_router = crmr.CrmrRouter() if strategy == "crmr" else None
    instances = [PRIMARY, REPLICAS[0], REPLICAS[1]]

    manifold = None
    phase_manifold = None
    attacked_sticky = False
    last_manifold_s = -1.0
    last_calm = True
    previous_share = 0.0
    peak_churn = 0.0
    tv_churn = 0.0
    attacks_flagged = 0
    attacks_observed = 0
    switch_count = 0
    if phase_controller is not None:
        switch_count = 0

    index = 0
    total = len(requests)
    time_s = 0.0
    while time_s < SIM_S:
        tick_end = time_s + TICK_S
        batch: list[Request] = []
        while index < total and requests[index].time_s < tick_end:
            batch.append(requests[index])
            index += 1

        # 1. Same telemetry and anomaly monitor as the fluid V1 loop.
        for request in batch:
            flow = monitor.flow(
                request.consumer,
                request.block,
                topology.distance_ms[request.source_node][PRIMARY],
            )
            flow.observe(request.time_s, request.jitter_ms)
            block_monitor.observe(request.block, request.time_s)
        anomaly = block_monitor.global_anomaly(time_s)

        # 2. Same discrete / continuous control laws.
        dimension = ddmr.DIMENSION_CALM
        switched = False
        if dimension_controller is not None:
            dimension, switched = dimension_controller.update(anomaly, time_s)
            switch_count = (
                dimension_controller.expansions
                + dimension_controller.collapses
            )
        if phase_controller is not None:
            phase_controller.update(anomaly, TICK_S)
            switch_count = phase_controller.crossings

        # 3. Same manifold epoch schedule.  CRMR uses the lightweight H0 path;
        #    DDMR stays on the frozen M11 ripser path.
        epoch = time_s - last_manifold_s >= MANIFOLD_PERIOD_S
        if strategy == "crmr" and phase_controller is not None:
            calm = phase_controller.theta <= crmr.CALM_EPS
            if epoch or calm != last_calm:
                points = monitor.active_points(time_s)
                if len(points) >= 8:
                    if calm:
                        manifold = ddmr.compute_manifold(
                            points, ddmr.DIMENSION_CALM
                        )
                    else:
                        phase_manifold = crmr.compute_phase_manifold(
                            points,
                            phase_controller.theta,
                            phase_controller.radius,
                            method="h0",
                        )
                    last_manifold_s = time_s
                last_calm = calm
        elif strategy == "ddmr":
            if epoch or switched:
                points = monitor.active_points(time_s)
                if len(points) >= 8:
                    manifold = ddmr.compute_manifold(points, dimension)
                    last_manifold_s = time_s
        else:
            if epoch:
                points = monitor.active_points(time_s)
                if len(points) >= 8:
                    manifold = ddmr.compute_manifold(
                        points, ddmr.DIMENSION_CALM
                    )
                    last_manifold_s = time_s

        # 4. Same theoretical-share churn accounting.
        if strategy == "crmr":
            if block_monitor.anomaly(0, time_s) > 0.3:
                attacked_sticky = True
            if (
                phase_controller is not None
                and phase_controller.theta <= crmr.CALM_EPS
            ):
                attacked_sticky = False
            attacked = attacked_sticky
        else:
            attacked = manifold is not None and 0 in manifold.attacked_blocks
        if strategy == "crmr" and phase_controller is not None:
            share = (
                phase_controller.fraction()
                if attacked and phase_controller.theta > crmr.CALM_EPS
                else 0.0
            )
        elif strategy == "ddmr" and dimension_controller is not None:
            share = (
                1.0
                if dimension == ddmr.DIMENSION_SHOCK and attacked
                else 0.0
            )
        else:
            share = 0.0
        change = abs(share - previous_share)
        peak_churn = max(peak_churn, change)
        tv_churn += change
        previous_share = share

        # 5. Route each Interest with the frozen strategy and send it to the
        #    packet data plane.  Queue estimate is actual queued workload.
        for request in batch:
            source = request.source_node
            if source is None:
                source = int(request.consumer) % LEGIT_ACCESS_NODES
            flow = monitor.flow(
                request.consumer,
                request.block,
                topology.distance_ms[source][PRIMARY],
            )
            latency_by_node = {
                node: topology.distance_ms[source][node]
                + plane.backlog_ms(node)
                for node in instances
            }
            flagged = False
            if strategy == "ddmr" and ddmr_router is not None:
                node = ddmr_router.choose(
                    flow,
                    manifold,
                    dimension,
                    instances,
                    latency_by_node,
                )
            elif strategy == "crmr" and crmr_router is not None:
                flagged = bool(
                    phase_controller is not None
                    and phase_controller.theta > crmr.CALM_EPS
                    and phase_manifold is not None
                    and phase_manifold.is_attack(flow.point())
                )
                node = crmr_router.choose(
                    request.consumer,
                    request.block,
                    flow.point(),
                    phase_manifold,
                    phase_controller,  # type: ignore[arg-type]
                    instances,
                    latency_by_node,
                    {0} if attacked else set(),
                )
            else:
                node = PRIMARY
            if request.attack and strategy == "crmr":
                attacks_observed += 1
                attacks_flagged += int(flagged)
            plane.schedule(request, node)

        env.run(until=tick_end)
        plane.sample_pit(tick_end)
        if phase_controller is not None or dimension_controller is not None:
            switch_count = (
                phase_controller.crossings
                if phase_controller is not None
                else dimension_controller.expansions
                + dimension_controller.collapses
            )
        time_s = tick_end

    cycles_cdr = [
        100.0 * plane.cycle_delivered[i] / plane.cycle_legit[i]
        if plane.cycle_legit[i]
        else 0.0
        for i in range(len(cycles))
    ]
    cdr_window = (
        100.0 * plane.legit_window_delivered / plane.legit_window_total
        if plane.legit_window_total
        else 0.0
    )
    return PacketArmResult(
        strategy=strategy,
        seed=seed,
        scenario=scenario,
        pit_capacity=pit_capacity,
        interest_lifetime_s=interest_lifetime_s,
        cdr_mean=sum(cycles_cdr) / len(cycles_cdr) if cycles_cdr else 0.0,
        cdr_cycles=cycles_cdr,
        cdr_window=cdr_window,
        delivered_window=plane.legit_window_delivered,
        legit_window=plane.legit_window_total,
        p95_ms=_percentile(plane.window_delivered_latencies, 0.95),
        peak_churn=peak_churn,
        tv_churn=tv_churn,
        switches=switch_count,
        legitimate_delivered=plane.delivered_legit_total,
        legitimate_total=plane.legit_total,
        attack_delivered=plane.delivered_attack_total,
        attack_total=plane.attack_total,
        pit_peak=plane.pit_peak,
        pit_mean=plane.mean_pit(),
        pit_drops_legit=plane.pit_drops_legit,
        pit_drops_attack=plane.pit_drops_attack,
        timeouts_legit=plane.timeouts_legit,
        timeouts_attack=plane.timeouts_attack,
        aggregation_hits=plane.aggregation_hits,
        service_drops_legit=plane.service_drops_legit,
        service_drops_attack=plane.service_drops_attack,
        service_completions=plane.service_completions,
        late_data=plane.late_data,
        attacks_flagged=attacks_flagged,
        attacks_observed=attacks_observed,
    )
