# Why Fair-Queueing Beats the Fick Principle: An Empirical Refutation of Homeostatic Network Control in Discrete Packet Networks

**Milan Nikolic** · Independent Researcher · <m_nikolic@yahoo.com>

**Comments:** 10 tables, 7 figures. Part of a three-paper series on topological
routing, protocol layering, and
bio-inspired control limits (this paper).
**Primary:** cs.NI · **Cross-list:** cs.PF.

**Series note.** This paper is part of a three-paper series. The companion papers
are *Complex-Rotation Manifold Routing* and *When Do Protocol
Layers Commute?*. Both companion manuscripts and their generated results are
included in the same release tree; this paper does not cite an unposted
identifier as evidence.

**Status:** focused negative-result paper. The layering testbed of the companion
paper is cited here only as a methodological influence. The paper is
self-contained: every number and every plotted point comes from the same five
30-seed campaigns described in §4.6, is reported with a 95 % confidence interval
over seeds, and is drawn in the paper rather than referred to elsewhere. §4.7
states the full procedure a reader would need in order to repeat the study.

## Abstract

Biologically inspired network control — homeostatic adaptation, metabolic
extraction (Fick's principle), and multidimensional kinematic baselining — is
mathematically elegant, but it is rarely measured against simple engineering
baselines. We close this gap with a pre-registered, 30-seed study in a 100-node SimPy testbed
under DDoS shockwaves: a five-arm main comparison against static per-flow
isolation, plus a smoothing arm, a stack compiler and a three-detector campaign. The arms are faithful implementations of *one* reading of
that analogy — a set-point metabolic law and a compensatory state-geometry law —
not re-implementations of a specific published controller, and §6.2.5 states the
claim that follows. The paper therefore tests the *mechanism* the analogy proposes
— a continuous compensation signal driving a discrete actuator — and not the
metaphor of homeostasis itself. The result is negative, and the negative result is the
contribution. Static isolation is not beaten on goodput under the DDoS
shockwave: the extraction-fraction (OEF) controller reaches 84.65 % legitimate
goodput against 86.48 % (paired p = 0.527); the four-dimensional kinematic trigger
reaches 218.4 against 222.0 units/s of peak burst speed without significance
(p = 0.891); the smoothed-trigger arm issues more edits than the raw trigger
(7.5 % more in the energy audit, 13 % more in its own campaign). A post-hoc
equivalence analysis bounds, but does not equate, the two nulls: the OEF–static
difference has a 95 % paired interval of −7.68 to +4.02 percentage points, so an
OEF advantage above 4.02 points is ruled out but equivalence at ±2 points fails
(TOST p = 0.476; the smallest passing margin is 6.69 points). The burst-speed
difference has a 95 % interval of −57.9 to +50.6 units/s; equivalence at a
post-hoc ±10 % margin fails and is reached only at a loose 48.7 units/s margin.
All p-values in this paper, including the TOST results and their margin
sensitivity rows, are unadjusted nominal values; no FDR or family-wise
multiplicity correction is applied.
Running the two biological actuators together cuts goodput to 48.2 %; a
30-seed instrumented replay traces this to closed-loop self-triggering, with
175.1 ± 10.5 edits before the attack in the combined arm versus zero in either
component alone. A post-hoc 2×2 decomposition with the 1-D limiter as the
neither arm gives a −32.64-point goodput interaction (95 % CI −37.90 to −27.38)
and a +175.1 false-positive-edit interaction (95 % CI 164.2 to 186.0); it is a
closed-loop interaction, not two independent factors. A queue-occupancy trigger
and low-rate continuous and pulsed
attacks do not reverse the ordering. The
one arm that does beat static isolation — a mocked LLM stack compiler that cuts
wire bytes by 42 % — returns $3.3\times10^{-6}$ on energy (60 J inference against
$2.0\times10^{-4}$ J of transmission savings).

We convert each verdict into a break-even threshold, so the conclusions do not
rest on stipulated constants. The compiler becomes viable only if inference falls
below 0.2 mJ per three-call transition (about 0.07 mJ per call). The smoothing
verdict is independent of the constant, because the arm issues more edits, not
fewer. The static-isolation energy verdict is accounting-dependent: under the
runtime-only accounting used for E5 (setup excluded and per-flow state priced at
zero), static is cheapest above about 0.24 J per edit, 21× below the 5 J
stipulation. Charging its 1,071 J one-time setup to a single run gives 1,989 J
against 1,119 J for OEF at 5 J/edit; a state/memory price above about 0.94 J per
installed per-flow entry erases the runtime advantage, and the setup amortises
only after about six 60 s runs. The extraction verdict is a null result rather
than a threshold: its 1.83-point deficit is not significant (unadjusted
p = 0.527).

The root cause is structural: discrete packet buffers are zero-sum and
time-quantised, so continuous biological compensation cannot beat fair-queueing.
We state the result as a boundary on these controllers and workloads, not a
general claim about bio-inspired control: it fails where the "blood" (traffic)
becomes toxic, because discrete queues cannot extract efficiency from a poisoned
flow. We release the testbed, the predictions, and the break-even calculations.

## 1. Introduction

The motivating idea is that the Fick principle — `CMRO2 = CBF · OEF · Ca` — maps
onto network metabolism: when delivered throughput (CBF) falls, an extraction
fraction (OEF) should rise to protect legitimate traffic (CMRO2). We test this
idea directly, alongside a multidimensional kinematic trigger that watches the
geometry of a 4-D state vector `[CBF, OEF, Queue, Drop]`.

The analogy is seductive because it is *quantitative*. Fick's principle is a
conservation law with three measurable terms; if a network can measure delivered
throughput and drop, it seems to have the two terms it needs to solve for the
third. The literature on bio-inspired networking has largely proceeded on that
intuition. What has not been done is the unglamorous thing: put the controller
next to the simplest engineering baseline that a competent operator would deploy
anyway — a static per-flow queue — on the same seeds, and count.

**Why the null result is worth a paper.** A controller that does not beat its
baseline is not merely unhelpful; it is *expensive*, and the expense is invisible
unless it is measured. The kinematic arm here costs 136× the per-tick CPU of the
1-D scalar-EMA limiter (813.4 µs against 6.0 µs) and buys a peak-burst difference
that is indistinguishable from noise. The compiler arm saves 42 % of wire bytes and
returns three parts in a million on energy. A field that reports only the elegant
mechanism and not its price accumulates a literature of mechanisms that no
operator can afford to run. We therefore report the prices, and we convert each
verdict into the threshold at which it would reverse, so a reader who disagrees
with our stipulated constants can see exactly how far they would have to move.

**Contributions.**

1. A pre-registered, 30-seed paired evaluation of five bio-inspired control arms
   against static per-flow isolation in a 100-node DDoS scenario, with the
   expectations frozen before the arms were run (§4.3) and every verdict reported:
   five refutations, one stipulation-dependent verdict and one confirmation (§5).
2. A measured mechanism for the failure: the Fick premise is wrong in a packet
   network. A DDoS flood *raises* total delivered throughput, so the CBF-drop
   trigger that drives the extraction fraction never fires; the actuator reaches
   1.0 only at end-of-run and is therefore indistinguishable from the stateless
   confound (§5.1).
3. A break-even analysis that replaces every stipulation-dependent verdict with a
   threshold: 0.2 mJ per three-call transition for the compiler arm, 0.24 J per
   edit for the churn-cost comparison, and a ratio argument that makes the
   smoothing verdict independent of the constant altogether (§5.4).
4. A structural explanation, stated as a bound rather than a slogan: a discrete
   buffer can only hold packets, so a continuous compensation signal has no
   representation it can act on at the granularity where the loss happens (§5.5,
   §6).

**What we do not show.** Not that bio-inspired control cannot work in general; not
that the Fick analogy is useless as a design intuition; not that these numbers
transfer to real hardware — the simulator baseline prices per-flow isolation state
at zero, which *favours* the static baseline; charging that state would narrow the
simulated gap rather than widen it. §6.2 states these limits as threats to
validity, and §6.3 says what would change our mind.

## 2. Background and Related Work

### 2.1 The Fick principle in physiology

Fick's principle relates oxygen consumption to blood flow and extraction:
`CMRO2 = CBF · OEF · Ca`, where CBF is cerebral blood flow, OEF the oxygen
extraction fraction and `Ca` the arterial oxygen content (A. Fick, "Über
Diffusion", *Annalen der Physik* 94, 1855). The measurement tradition that made it
operational is Kety and Schmidt's nitrous-oxide method for cerebral blood flow in
man (*Journal of Clinical Investigation* 27(4), 1948). Homeostasis as a control
objective — the organism holds an internal variable near a set point by negative
feedback — is Cannon's formulation (*The Wisdom of the Body*, Norton, 1932). The
neurobiological version is more subtle than a set point: Marder and Goaillard show
that neurons and networks maintain function under parametric variation by
*compensation* across many parameters, not by restoring one variable (Nature
Reviews Neuroscience 7, 2006, DOI
[10.1038/nrn1949](https://doi.org/10.1038/nrn1949)). That distinction matters
here: our extraction arm implements the set-point version (restore CMRO2), and our
kinematic arm implements the compensatory version (watch the geometry of a state
vector). Both are faithful to one reading of the biology, and both fail for a
reason that the biology does not contain: the "blood" in a packet network is
quantised and zero-sum.

### 2.2 Bio-inspired networking

Dressler and Akan survey the field and classify its mechanisms — swarm
intelligence, artificial immune systems, cellular signalling, homeostasis
("A survey on bio-inspired networking", *Computer Networks* 54(6), 2010). The most
successful instances are *search* mechanisms rather than *control* mechanisms:
ant-colony routing (Di Caro and Dorigo, "AntNet: distributed stigmergetic control
for communications networks", *Journal of Artificial Intelligence Research* 9,
1998) explores paths, and the slime-mould experiments of Tero et al. ("Rules for
biologically inspired adaptive network design", *Science* 327, 2010, DOI
[10.1126/science.1177894](https://doi.org/10.1126/science.1177894)) produce
near-optimal transport networks by a local rule. Both are *allocation over
alternatives* — the network chooses among paths — which is a different problem
from the one we test, where the alternatives are queue shares on a congested link
and the loss is decided packet by packet. Our negative result is therefore not a
refutation of bio-inspired networking; it is a boundary on the subset that
attempts continuous metabolic control of a discrete queue.

**Whose controllers are under test.** They are ours. We surveyed the
homeostatic-control literature for a published Fick-principle network controller
with a fair-queueing comparison and did not find one that reports the comparison;
what we found were surveys, allocation mechanisms and design proposals. Rather
than construct a straw man from someone else's prose, we built two arms that are
faithful to two explicit readings of the biology — restore the set point (the
extraction fraction), and hold the geometry of the state vector (the kinematic
trigger) — and we test those. The result is therefore a complete statement about
*these* controllers and a bounded statement about the design pattern; §6.2.5 says
exactly how bounded. What is tested is the mechanism the two readings share — a
continuous signal that modulates a quantised queue — not the claim that no
bio-inspired control law can ever help. A different set-point law would still have
to act through the same discrete edit, which is the object §5.5 measures, but that
is an argument about the actuator rather than a measurement of every possible
controller.

### 2.3 Fair queueing and DDoS defence

The engineering baseline in this paper is classical: fair queueing
(Demers, Keshav and Shenker, SIGCOMM 1989, DOI
[10.1145/75246.75248](https://doi.org/10.1145/75246.75248)), deficit round-robin
as its practical implementation (Shreedhar and Varghese, *IEEE/ACM Transactions on
Networking* 4(3), 1996, DOI
[10.1109/90.502236](https://doi.org/10.1109/90.502236)), and core-stateless fair
queueing as its scalable variant (Stoica, Shenker and Zhang, SIGCOMM 1998, DOI
[10.1145/285237.285258](https://doi.org/10.1145/285237.285258)). Active queue
management (Floyd and Jacobson, "Random Early Detection gateways for congestion
avoidance", *IEEE/ACM Transactions on Networking* 1(4), 1993) and the
increase/decrease control laws analysed by Chiu and Jain (*Computer Networks and
ISDN Systems* 17, 1989) complete the picture: the baseline is not naive, it is the
accumulated answer to exactly the question the biological controllers re-ask.

The cost of that baseline matters for the paper's main caveat. Per-flow fair
queueing is cheap in hardware precisely because its state is a small per-flow
record and a deficit counter (DRR), or no per-flow state at all in the core (CSFQ
with edge-labelled flows); the simulator, by contrast, charges *nothing* for it.
That bias runs in the static baseline's favour, which is why we lean on it in §6.1
rather than hiding it: if the baseline were charged its real per-flow state, the
gap between the arms and the baseline would narrow, not widen.

The DDoS literature supplies the threat model (Mirkovic and Reiher, "A taxonomy of
DDoS attack and DDoS defense mechanisms", *ACM SIGCOMM Computer Communication
Review* 34(2), 2004, DOI
[10.1145/997150.997156](https://doi.org/10.1145/997150.997156)); our contribution
is to test whether *adding* a metabolic controller to that baseline helps, and to
report that it does not.

### 2.4 Energy cost of machine-learning control

The compiler arm prices inference against transmission. The magnitudes are well
documented: Strubell, Ganesh and McCallum quantify the energy and carbon cost of
training and inference in NLP (ACL 2019, DOI
[10.18653/v1/P19-1355](https://doi.org/10.18653/v1/P19-1355)); Patterson et al.
put large-model training in the megawatt-hour range ("Carbon Emissions and Large
Neural Network Training", arXiv:2104.10350, 2021); Luccioni, Viguier and Ligozat
estimate the lifecycle footprint of a 176-billion-parameter model (*Journal of
Machine Learning Research* 24, 2023); Dodge et al. measure the carbon intensity of
inference in cloud instances (ACM FAccT 2022). Our point is narrower and does not
depend on any of those numbers being exact: at *any* inference cost in the joule
range, a controller that saves two kilobytes per transition cannot repay it, and
§5.4 states the exact threshold at which the conclusion would reverse.

### 2.5 Fluid models and the discreteness of queues

Fluid approximations are the standard tool for queueing analysis: Anick, Mitra and
Sondhi model a data-handling system with multiple sources as a fluid queue (*Bell
System Technical Journal* 61(8), 1982). A fluid model is exactly what a continuous
controller assumes — the buffer level is a real number, the control signal is
continuous, and a proportional response moves the level smoothly. Real buffers are
not fluid: they hold an integer number of packets, and the arrival process is a
point process. §5.5 is a deliberately small figure about that gap, and §6.1 argues
that it is the reason the biological arms fail rather than a detail of their
tuning.

### 2.6 Pre-registration and negative results

We follow the pre-registration mechanism described by Nosek et al. ("The
preregistration revolution", *PNAS* 115(11), 2018, DOI
[10.1073/pnas.1708274114](https://doi.org/10.1073/pnas.1708274114)): the
expectation is frozen before the run and scored afterwards. The methodological
discipline of naming a cause gate and reporting INCONCLUSIVE rather than refuted
when the setup decides the outcome was developed in the testbed of the companion
paper on protocol layering (§4.4 of that paper).

### 2.7 The gap

Prior work assumes bio-inspiration is inherently beneficial and evaluates it
against weak or absent baselines. We locate the physical boundary where it fails:
against a static fair-queueing baseline, on the same seeds, with the expectations
frozen, under a workload where the biological premise (throughput falls, so
extract harder) is false. Frame the gap as: *prior work assumes bio-inspiration is
inherently beneficial; we empirically locate the physical boundary where it fails.*

## 3. Problem Statement: The Discrete Packet Bound

### 3.1 The continuous model the controllers assume

Let $q(t)$ be a buffer occupancy, $c$ the link capacity in bytes per second,
$\lambda(t)$ the offered load, and $s(t)$ the fraction of capacity allocated to
legitimate traffic by the controller. A fluid model writes

$$\frac{dq}{dt} = \lambda(t) - c, \qquad q(t) \ge 0, \qquad
  \text{drop rate} = \max\bigl(0,\ \lambda(t) - c\bigr)$$

and a compensation law acts on $s(t)$ to keep the legitimate goodput
$g(t) = \min\bigl(s(t)\,c,\ \lambda_{\text{legit}}(t)\bigr)$ near a target. In this
model the controller's action is a real number applied to a real-valued state: a
small change in $s$ produces a small change in $q$, and the mapping from control
to outcome is continuous and invertible. Fick's principle is a law of exactly this
shape.

### 3.2 What a packet buffer actually is

A buffer of $B$ bytes holds $N = \lfloor B/L \rfloor$ packets of size $L$; the
occupancy is an integer, arrivals are a point process, and the service time of a
packet is $L/c$. Three consequences, each of which the fluid model erases:

1. **Quantisation of state.** $q(t)$ can only take values in $\{0, L, 2L, \dots\}$. A
   controller that asks for a 3 % reduction in occupancy is asking for 37 packets
   when $N = 1250$, and for zero packets when $N = 30$.
2. **Quantisation of time.** The buffer can only change at arrival and departure
   instants, spaced at least $L/c$ apart. A control decision is applied to a state
   that has already moved by one packet since it was measured.
3. **Zero-sum loss.** When $\lambda > c$, the bytes that are dropped are exactly the
   bytes that exceed $B$; a controller cannot create capacity, it can only choose
   *whose* packets are dropped. "Extraction" in a queue is a re-labelling of a
   fixed loss, not an increase in delivered goodput.

**Proposition (discrete packet bound).** For a buffer of depth $N$ packets and
service time $\tau = L/c$, a controller that observes the buffer at intervals
$\Delta t$ and acts on a real-valued allocation $s$ can change the *identity* of the
packets served within a window of length $W$ by at most $\lceil W/\tau \rceil$
packets, independently of $s$.

*Proof sketch.* The server removes packets, not bytes: at most $\lceil W/\tau
\rceil$ departures can occur in $W$, because each departure occupies the server for
$\tau$. Whatever $s$ is, it can only choose *which* of the arrivals in $W$ receive
those departures; it cannot add departures. Hence any benefit that requires the
buffer to sit between two integer levels — for example, holding occupancy just
below a threshold while admitting one more legitimate packet — is unreachable for
*any* continuous law, however well tuned. $\blacksquare$

**What the proposition is worth, and what it is not.** As mathematics it is close
to trivial, and a reviewer should say so: "you cannot create capacity" is not a
theorem. Its content is empirical, and it has two parts. First, the *operating
point*: the controllers in §5 are built to move a continuous signal precisely in
the regime where the bound binds — a buffer that is 12 % full of 1,250 packets, so
the quantisation step is 1/150 of the controllable range. Second, the *shared
actuator*: the kinematic trigger and its baseline issue the same discrete surgical
edit, so the bound is not something the trigger can route around; the only freedom
left is *when* to fire, and §5.2 measures that freedom to be within noise. The
bound does not say bio-inspired control is impossible. It says that in a packet
buffer the controller has to act on packet identity, and that is the thing fair
queueing already does.

Figure 5 draws the smallest possible instance of the argument.

### 3.3 Threat model

A 100-node mesh with fiber, microwave and satellite links serves mixed traffic;
a 10 s DDoS shockwave starts at t = 30 s and floods one content class at 300,000
requests/s with 1,000-byte requests. The adversary is not adaptive: it does not
observe the controller and does not change strategy. This is a *weak* adversary
and it is the point — a controller that cannot beat a static baseline against a
non-adaptive flood will not beat it against an adaptive one.

The controllers have full visibility of the 4-D state `[CBF, OEF, Queue, Drop]` and
may edit queue allocations across the fabric. What they do not have is any way to
change the arrival process, the service quantum, or the buffer's integer nature.

### 3.4 Out of scope

Real ISP traffic traces; real hardware energy measurement; adaptive or low-rate
DDoS; multi-tenant isolation on physical NICs; and any controller that acts on
admission control rather than queue allocation (which would attack the zero-sum
property directly rather than trying to compensate around it).

## 4. Methodology

### 4.1 Testbed and workload

The testbed is a discrete-event (SimPy) model of a 100-node mesh in which every
link is one of three channel types with its own capacity, propagation delay,
loss and buffer: fiber (1 Gbit/s, 2 ms, no loss, 9,000-byte MTU, 0.10 s of
buffering), microwave (100 Mbit/s, 10 ms, 1 % per-transmission loss, 1,500-byte
MTU, 0.15 s) and satellite (10 Mbit/s, 500 ms, no loss, 576-byte MTU, 2.0 s). A
byte that exceeds a link's buffer is dropped, so the loss the controllers fight is
drop-tail loss, not a modelled congestion signal.

**Table 1. Workload and control parameters.**

| Parameter | Value | Note |
|---|---|---|
| Topology | 100-node mesh, 3 link types | §4.1 values per link |
| Legitimate load | 40 flows, 4.8 requests/s each, 100 kB objects, Zipf `s = 0.9` | carries the shock |
| DDoS shockwave | one content class, 300,000 requests/s, 1,000-byte requests | 2.4 Gbit/s offered |
| Shock timing | starts t = 30 s, lasts 10 s | 60 s run, 20 s recovery |
| Control tick | 0.2 s | every controller's decision period |
| Warm-up | 8 s | triggers disarmed before this |
| Delivery deadline | 2 s | later arrivals count as loss |
| Baseline window | 10–30 s | reference for "normal" |
| Shock window | 30–41 s | where every reported metric is computed |
| Seeds | 30 paired seeds per campaign | the controller campaign draws its 30 seeds from one pseudo-random stream initialised at 2026; the other campaigns use seeds 0–29 (§4.6) |

**Table 2. The four baselines of the reference campaign.** Thirty paired seeds,
same scenario, drawn with seeds 0–29; legitimate goodput and p95 latency over the
shock window (mean ± 95 % CI).

| Baseline | Mechanism | Legitimate goodput | p95 latency (s) |
|---|---|---|---|
| Static roles, slow central scaling | fixed role assignment, central step every 15 s | 0.5887 ± 0.0238 | 0.3510 ± 0.0080 |
| Spatial target field, instant install | full state vector installed in one control tick | 0.5887 ± 0.0238 | 0.3510 ± 0.0080 |
| Global pressure law | proportional controller on a global pressure signal, period 0.4 s | 0.7460 ± 0.0115 | 0.3343 ± 0.0114 |
| 1-D scalar-EMA limiter | kinematic trigger on one scalar, discrete isolation edit | 0.8576 ± 0.0573 | 0.2886 ± 0.0185 |

The campaign's purpose was to choose the reference against which any further
controller should be judged. Two of the four are indistinguishable *to four
decimal places* and we report the coincidence rather than explain it away; the
informative contrast is the global pressure law against the 1-D limiter, a
+11.2-point goodput difference with a lower p95 latency, which is why the limiter
is the reference in §5 and why an always-on per-flow isolation controller is added
as the confound control: if a biological trigger cannot beat an always-on
isolator, the trigger is not the source of the benefit. (The main campaign uses a
different seed set, so its limiter number, 0.8461, differs slightly from this
0.8576; the two campaigns are never mixed within a comparison.)

*One fidelity, not three.* Unlike the companion paper, this study runs a single
fidelity (SimPy). The 30-seed paired design is the substitute for cross-fidelity
replication: it quantifies sampling variability exactly and it cannot quantify
model error at all. §6.2.1 states what that costs and why the break-even analysis
in §5.4 is the mitigation.

### 4.2 The controllers, in full

Every controller below observes the same telemetry (per-node served bytes, drops,
queued bytes, capacity) and every one of them shares the same *actuator*: a
per-class fair-queueing isolation edit that grants the affected class a byte limit
of 12 % of the buffer and a weight of 0.05, holds the edit for a mandatory 3 s
hysteresis window, and allows one edit per node per 2.2 s burst. The controllers
differ only in *what fires the edit*, which is exactly the variable under test.

**(a) Static per-flow isolation (confound control).** No trigger. Each class gets
a fixed, generous per-class queue (50 % of the buffer) for the whole run. This is
the controller an operator already has; it is the thing to beat.

**(b) 1-D scalar-EMA limiter.** A scalar pressure signal is formed each tick as
`0.70·min(1, u) + 0.20·q/(d + q + 1) + 0.10·min(1, loss)`, where `u` is utilisation,
`q` the queued bytes expressed as seconds of link capacity and `d` the base delay.
Its first and second discrete differences,
smoothed by an EMA ($\tau_v = \tau_a = 1.0$ s), produce a velocity and an
acceleration; an edit fires when the acceleration residual exceeds
$\max\bigl(2.0,\ 4\,\mathrm{EWMA}(|\text{residual}|)\bigr)$ or when the velocity
vector turns more than 45° away from its own EMA (with floors $\lVert v\rVert > 0.08$,
$\lVert a\rVert > 2.0$).

**(c) Extraction-fraction (OEF) actuator.** The Fick reading. Per node, `CBF` is
the delivered rate over a trailing 1 s window; an EMA with $\tau = 2.0$ s is the
baseline; a Schmitt trigger engages after 3 consecutive ticks with
`CBF < 0.8 · EMA(CBF)` and releases after 5 ticks above the band. While engaged,
the target extraction fraction is `clip(2.0 · (1 − CBF/EMA), 0, 1)` and it is
applied to the bulk class as a WFQ weight `1 + 3 · OEF` (i.e. up to 4×). A double
integrator caps the OEF *speed* at 0.5/s and its *acceleration* at 0.4/s$^2$, so the
actuator cannot step. The OEF arm keeps the surgical isolation edit; OEF only
re-weights the legitimate class.

**(d) 4-D kinematic trigger.** The compensatory reading. The state is
`S = [utilisation, queue dimension, smoothed loss rate, OEF]`, where the queue
dimension is `q_sec / (base_delay + q_sec + 1)` (so it saturates instead of
sawtoothing) and the loss dimension is an EMA of `drops / (served + drops + 1)`.
Velocity and acceleration are the discrete derivatives of a short-window EMA of
$S$ ($\tau_s = 0.3$ s, $\tau_v = 1.0$ s). An edit fires when
`||a − EMA(a)|| > max(2.0, 4 · EWMA(||a − EMA(a)||))` or when the velocity turns
more than 45° from its EMA with both norms above their floors. The actuator is the
shared isolation edit; the OEF actuator is disabled in this arm.

**(e) Smoothed trigger with early redirection.** Same state and same
velocity/acceleration as (d), but two separate EWMAs ($\alpha$ on velocity, $\beta$
on acceleration, both $\tau = 1.0$ s) and a three-level decision: quiet; *band*
(`a_resid > 0.8 · floor`), where the controller redirects a single affected flow
to an alternate path with probability 0.05 and spends a quarter of the edit
budget; and *trigger*, where the full isolation edit fires. The intent is to break
up the all-nodes-at-once burst by pre-empting it.

**(f) LLM stack compiler (mocked oracle).** The only arm that changes the
*encapsulation* rather than the queue. An oracle proposes a `(layer order,
authenticate-outer)` pair for the current phase; three guardrails then check it
against the frozen commutation rules: encrypt-before-compress on compressible data
is rejected (it inflates the wire), fragment-before-compress is rejected (it
raises the fragment count), and authenticating the outer source is rejected
whenever a NAT is present (it breaks authentication). On a violation the guardrail
installs the canonical `C→E→F` order and logs the intervention. The oracle here is
a deterministic mock, not a language model: this arm measures the *guardrail and
the wire cost*, not the search quality of a real model (§6.2.6).

**Where the 42 % comes from.** The arm's wire saving is a compression-placement
effect, and the mechanism is the same one the companion layering paper measures as
P1. The workload is 1,400-byte payloads over a fiber–microwave–satellite sequence,
compressible on the fiber and satellite phases and incompressible on the microwave
phase. The static arm runs the convention `fragment → encrypt → compress`, so
compression meets ciphertext, which does not compress: the saving is zero and the
wire cost is 4,650 B. The compiler arm installs `compress → encrypt → fragment`, so
the same payloads compress before encryption: 2,673.9 B, a 42.5 % reduction
(1,976.1 B). Nothing about this number depends on the oracle being a language
model; it depends on the payload being compressible and on the compression having
been placed on the wrong side of the encryptor. That is why §5.4 reports the
saving as the guardrail's, and why a real model with the same wire saving faces
the same energy arithmetic.

**(g) Dual-band detector.** A low-pass/high-pass pair per node. The LPF
($\tau = 2.0$ s) gives the utilisation baseline; the HPF residual is compared with
$\max(0.02,\ 3\sigma)$, where $\sigma$ is the rolling standard deviation of the
residual over 6 s. A crossing fires early redirection and then the shared isolation
edit. The single-LPF comparison arm uses the same actuator with a *fixed* residual
threshold of 0.10 instead of the adaptive one.

### 4.3 Expectations frozen before the run

**Table 3. Pre-registered expectations.** Written down and frozen before the arms
were executed. "Beats" always means a paired comparison on the same seed, 95 %
confidence interval on the paired difference, two-sided.

| ID | Expectation | Threshold for confirmation |
|---|---|---|
| E1 | The extraction fraction beats static isolation on legitimate goodput | > 0.92 and > the static baseline |
| E2 | The 4-D trigger caps the peak state-change speed below the 1-D limiter | significant reduction, zero false-positive edits |
| E3 | The smoothed trigger with early redirection is more energy-efficient than the 4-D trigger | fewer edits and lower churn energy |
| E4 | The LLM compiler repays its inference | energy return on investment > 1 |
| E5 | Static isolation is the cheapest arm | lowest total energy of all arms |
| E6 | The dual-band detector beats the single-LPF detector | higher true-positive rate at a lower false-positive rate, and more goodput per joule |
| E7 | The compiler beats a greedy heuristic | strictly lower wire cost than the canonical order |

E4 is the only expectation that cannot be scored as a binary: its outcome depends
on two stipulated constants, and §5.4 therefore reports it as a threshold rather
than a verdict.

### 4.4 Metrics

**Table 4. Metrics and their definitions.** Every metric is computed per run and
then averaged across the 30 paired seeds.

| Metric | Definition | Role in the paper |
|---|---|---|
| Legitimate goodput (CMRO2) | delivered legitimate bytes / offered legitimate bytes, shock window | primary outcome for every arm |
| Total throughput (CBF) | all delivered bytes, attack included | the mechanism check: does a flood lower it? |
| Peak state-change speed | $\max \lVert \Delta\,\text{state}\rVert$ per control tick, summed over nodes | the burst the trigger is supposed to cap |
| Number of edits | control-plane edits issued in the run | the churn that energy is charged for |
| False-positive edits | edits issued before `t = 29.5 s`, i.e. in steady state | trigger selectivity (not defined for the triggerless baseline, whose isolation edits are by design) |
| Transit drop rate | 1 − goodput of non-target traffic | the price paid by innocent traffic |
| Compensatory distance | Euclidean displacement of the 4-D state from its baseline | how far the controller moves the state (Marder–Goaillard) |
| Degeneracy index | occupied (utilisation, extraction) bins with mean goodput > 90 % | whether many parameter settings work (Marder–Goaillard) |
| Total energy (J) | `E_tx + E_cpu + E_churn` from the stipulated model | energy comparisons; one-time `E_setup` is reported separately |
| Energy return (EROI) | `E_tx_saved / E_llm` | the compiler's repayment test |
| Detection latency | time from shock onset to the first edit | detector comparison |
| True/false-positive rate | detected seeds / 30; false edits per run | detector comparison |

### 4.5 The energy model, stated as stipulation

Every energy number in this paper comes from a stipulated accounting, not a
measurement:

```text
E_tx    = 1e-7 J/byte         transmission; scales with bytes actually sent
E_cpu   = 1e-9 J/cycle        processing; 100 cycles/byte encrypt+compress,
                              50 cycles/tick for an EWMA / redirect update
E_churn = 5.0 J per edit      queue flush + FIB update + context switch
E_setup = 5.0 J per setup edit, charged once per run (reported separately)
E_llm   = 20.0 J per call     local model inference
Total   = E_tx + E_cpu + E_churn          (E_setup excluded, §5.4)
```

The totals in every table are `E_tx + E_cpu + E_churn`. The one-time setup term is
charged to the static arm alone — about 214.2 setup edits × 5 J, i.e. 1,071 ± 27 J
over the 30 seeds — while the dynamic arms pay no setup because their first edit is already
counted as churn. §5.4 explains why that asymmetry is the point rather than a
bookkeeping detail.

The stipulation is the paper's largest soft spot, so §5.4 converts each
energy-based verdict into the value of the constant at which it would reverse. A
verdict whose break-even is far from the stipulation is robust; one whose
break-even is close is labelled fragile. This is the same discipline the companion
paper applies to its 56-byte composite overhead, and it is the reason the paper's
claims survive a reader who rejects 5 J/edit outright.

### 4.6 The five campaigns behind the results

Five separate campaigns feed this paper, and they are never mixed within the same
comparison:

- **Reference campaign** (30 paired seeds, seeds 0–29): the four baselines of
  Table 2, run to choose the reference controller.
- **Controller campaign** (30 paired seeds, the shockwave scenario): five arms,
  the goodput and peak-burst outcomes of §5.1–§5.2, the starvation sweep, and the
  per-tick CPU measurement.
- **Smoothing and compiler campaign** (30 paired seeds): the smoothed trigger,
  the compiler experiment, and the guardrail accounting behind §5.3 and Figure 3.
- **Energy audit** (30 paired seeds, same scenario): the three-term energy
  decomposition of §5.4 and Figure 4.
- **Detector campaign** (30 paired seeds, same scenario): the dual-band detector,
  the single-LPF comparison and the 4-D trigger, reported in §5.6.

The controller campaign draws its 30 seeds from a single pseudo-random stream
initialised at 2026; the other campaigns use seeds 0–29. Seed sets are therefore
*not* shared between campaigns, and no statistic in this paper pools runs from two
campaigns: a number is always computed inside one campaign, and where two
campaigns measure the same arm (the edit counts of §5.3, the peaks of §5.2) both
are reported rather than averaged. This is a cost and we pay it deliberately: a
single shared seed set would have produced one cleaner table, but it could not
distinguish a property of an arm from a property of one seed draw. The price is
that two campaigns disagree slightly about the same arm — by up to 13 % on the
edit count and on the peak burst of the 4-D trigger — and §5 reports both numbers
side by side instead of choosing the flattering one.

Each campaign is a complete, self-contained record: 30 seeds per arm, every
per-seed value reported as a mean with a 95 % confidence interval over seeds, and
every paired comparison made on the same seed within that campaign. §4.7 states
the procedure in full so that the study can be repeated without consulting
anything outside this paper.

### 4.7 Repeating the study

Everything in §5 is a deterministic function of five inputs, all of them stated
above: the scenario of §4.1 (100 nodes, 60 s run, 40 legitimate flows, a 10 s
2.4 Gbit/s flood starting at t = 30 s, a 0.2 s control tick), the seven arm
implementations of §4.2, the expectations frozen in §4.3, the metric definitions
of §4.4, and the energy constants of §4.5. A reader with a discrete-event
simulator of that scenario can repeat the study in five passes, one per campaign
of §4.6.

1. **Reference pass.** Run the four baselines of Table 2 on seeds 0–29 and select
   the reference by shock-window legitimate goodput. The pass exists so that the
   choice of reference is an outcome rather than an assumption: the 1-D
   scalar-EMA limiter wins it by 11.2 points with a lower p95 latency, and it is
   the arm every later comparison is made against.
2. **Controller pass.** Run the five arms of Table 5 on the controller campaign's
   30 seeds and record, per seed, legitimate goodput, total throughput, peak
   state-change speed, edits, false-positive edits, transit drop rate and the
   per-tick goodput trace. Two sub-runs belong to this pass: the starvation
   sweep, which forces the extraction fraction to 1.0 and steps the weight
   multiplier through 1, 2, 4, 8 and 16 on the same seeds, and the CPU
   benchmark, which times one control tick per arm with the simulator's packet
   work excluded so that only the control law is measured.
3. **Smoothing and compiler pass.** Run the smoothed trigger and the compiler arm
   on their own 30 seeds; record peak speed, detection latency, edit count and
   redirection events for the smoothing arm, and wire bytes, guardrail
   interventions and oracle decision time for the compiler; score E3 and E7.
4. **Energy pass.** Re-run the four arms of Figure 4 under the same scenario,
   charge the three terms of §4.5 per seed, and recompute the compiler's energy
   return from its measured wire saving; solve each verdict for the constant at
   which it reverses.
5. **Detector pass.** Run the 4-D trigger, the single-LPF detector and the
   dual-band detector on 30 seeds and record detection latency, detected runs,
   false positives, legitimate goodput, churn energy and peak speed; score E6.

**What "reproduced" means.** The simulator is seeded, so a pass reproduces in the
strict sense: one seed yields one 60 s trace and therefore one row in every
table. Two checks in the paper depend on that strictness, and both are stated
here so a reader can apply them. First, the goodput trace of Figure 1 is computed
inside pass 2 from the same model state that produces the Table 5 aggregates; an
implementation that reproduces the 150 aggregate rows of pass 2 (30 seeds × 5
arms) but not the trace has diverged in its event ordering, and the trace should
not be trusted. Second, the five campaigns are independent records, so each must
reproduce its own table before its numbers are compared with another campaign's:
the same arm appears in two campaigns with counts that differ by about 13 %, and
that difference is a property of the seed sets, not of the arm.

**Decision rule.** Every comparison is paired on seed and two-sided, with a 95 %
confidence interval on the paired difference. A verdict is confirmed only if the
pre-registered threshold of §4.3 is met *and* the paired interval excludes zero; a
comparison that has the expected direction without significance is reported as a
null with its p-value (p = 0.527 for E1, p = 0.891 for E2) rather than as a win.
Break-even values solve the energy model of §4.5 for the constant at which the
verdict reverses; nothing else in the paper is decided after seeing the data.

**What the paper does not hand over.** Three items are outside the text: the
simulator, the seven arm implementations, and the 30 seed values themselves. The
scenario, the control laws, the metric definitions, the frozen expectations, the
energy constants and every per-seed mean and interval that enters a table or a
figure are all stated here, so the remaining three items are engineering work
rather than information.

## 5. Results

### 5.1 Static isolation is not beaten on goodput (E1)

Table 5 gives the shock-window goodput of every arm. The extraction-fraction
controller reaches 84.65 % against the baseline's 86.48 %; the paired difference is
−1.83 pp with p = 0.527, i.e. a null result rather than a demonstrated harm. The
4-D trigger is lower at 80.83 %, and running both actuators together collapses
goodput to 48.23 %. Figure 7(b) draws the same column of numbers.

#### 5.1.1 The nulls have equivalence bounds, not an equivalence verdict

The original tests asked whether an arm differed from static isolation; a
non-significant paired t-test does not answer the different question of whether
it is practically the same. A post-hoc paired analysis of the same 30 seeds
therefore reports both a 95 % interval and two one-sided tests (TOST). For OEF
minus static isolation the mean difference is −1.83 pp, with a 95 % interval of
[−7.68, +4.02] pp. The data rule out an OEF advantage larger than 4.02 pp, but
TOST at the post-hoc ±2 pp smallest effect of interest fails (p = 0.476): the
90 % interval is [−6.69, +3.03] pp, so equivalence is certified only after
relaxing the margin to 6.69 pp. At ±5 pp it still fails; at ±10 pp it passes
(p = 0.0039). The second null is wider still: MKB minus the 1-D limiter on peak
burst speed is −3.66 units/s with a 95 % interval of [−57.89, +50.57] units/s.
TOST at a post-hoc ±10 % margin (22.20 units/s) fails (p = 0.245); it passes
only at a margin of 48.72 units/s, about 22 % of the 1-D mean. Thus the paper
does not claim that either controller is operationally equivalent to its
baseline. It claims the narrower and fully supported statement: these data do
not establish the claimed advantage, and they bound how large an undetected
advantage could be. These p-values are unadjusted nominal values; no
multiplicity correction was applied. The complete generated table is
[`results/bio-control-hardening/report.md`](../results/bio-control-hardening/report.md).

**Table 5. Legitimate goodput over the shock window, 30 paired seeds (mean ± 95 %
CI).** Computed on the controller campaign's own 30 seeds; the differences in the
last column are paired within those seeds.

| Arm | Legitimate goodput (CMRO2) | vs static isolation |
|---|---|---|
| Static per-flow isolation | 0.8648 ± 0.0177 | — |
| 1-D scalar-EMA limiter | 0.8461 ± 0.0541 | −1.87 pp (descriptive) |
| OEF actuator (Fick) | 0.8465 ± 0.0542 | −1.83 pp (paired p = 0.527) |
| 4-D kinematic trigger | 0.8083 ± 0.0467 | −5.65 pp (descriptive) |
| OEF + 4-D trigger (combined) | 0.4823 ± 0.0262 | −38.25 pp (vs 1-D limiter: p < 0.0001) |

Figure 1 shows why the extraction verdict is a *mechanism* result and not just a
number. Across the whole 60 s run the three arms track each other within the
confidence band until the shockwave, where all three dip; the kinematic arm dips
deepest and recovers latest. Nothing in the trace suggests that a better-tuned
trigger would separate them, because the quantity the extraction trigger watches —
total delivered throughput — *rises* during the flood.

![Figure 1](../figures/paperB_fig1_goodput_timeseries.pdf){width=100%}

**Figure 1.** Legitimate goodput over time for the three principal arms (mean of
30 seeds; the bands are 95 % confidence intervals across seeds, and the trace is a
2 s trailing window sampled every 0.5 s). (a) The full 60 s run: the three arms are
indistinguishable outside the shockwave, which is the null result stated as a
picture. (b) A zoom on the shock window, where the differences the text reports are
actually visible — the kinematic arm dips to about 58 % at $t \approx 32$ s while static
isolation stays above 80 %, and the extraction arm sits between them, inside the
static confidence band for most of the window. The DDoS shockwave (30–40 s) is
shaded in both panels, and the annotation in (a) gives the shock-window means and
the paired difference. Data: the same 30 paired seeds and the same model state as
Table 5, sampled every 0.5 s with a 2 s trailing window.

**The mechanism.** The extraction controller's CBF monitor tracks *total delivered
throughput*, which a DDoS flood does not lower — the attack's bytes are served
too — so the CBF-drop trigger never fires during the attack. The actuator reaches
1.0 only when traffic stops at end-of-run. Hence the extraction arm is
indistinguishable from the plain 1-D limiter (0.8465 vs 0.8461) and stays below
static isolation (0.8648). The Fick premise — that a DDoS lowers delivered CBF —
does not hold in this testbed, so the compensation has nothing to compensate. This
is the single most important sentence in the paper: the controller is not badly
tuned, its *input* is miscalibrated by a physical fact about floods.

The starvation sweep confirms the null and rules out the "it was tuned too
gently" objection: forcing the extraction fraction to its maximum across a 16×
weight range leaves goodput and transit drop flat (Table 6, plotted in
Figure 7(c)).

**Table 6. Extraction fraction forced to maximum, WFQ weight swept.**

| Weight multiplier | Legitimate goodput | Transit drop rate |
|---|---|---|
| 1 | 0.8461 ± 0.0541 | 0.0994 ± 0.0329 |
| 2 | 0.8528 ± 0.0550 | 0.0955 ± 0.0335 |
| 4 | 0.8515 ± 0.0543 | 0.0978 ± 0.0329 |
| 8 | 0.8521 ± 0.0544 | 0.0977 ± 0.0329 |
| 16 | 0.8521 ± 0.0544 | 0.0977 ± 0.0329 |

**Coupled actuators are worse than either alone.** The combined arm scores 0.4823.
A post-hoc instrumented replay records one row per 0.2 s control tick. It locates
the collapse in the controller closed loop, not in a workload-specific tuning
accident. Before the attack starts, the combined arm has 175.1 ± 10.5 edits
(mean ± 95 % seed CI) and 13.93 ± 1.66 MKB triggers per seed; the OEF-only and
MKB-only arms have zero. The combined arm's total is 268.2 ± 19.7 edits against
49.8 ± 10.0 for MKB alone. A positive change in the OEF-controlled bulk weight
leads later MKB triggers by 1.2 s at the peak of the pre-attack
cross-correlation (mean r = +0.316 over 30 seeds). The ordering is weaker and
ambiguous inside the attack window (peak at −1.4 s, r = +0.057), so it is
evidence about the clean-window instability, not a claimed phase lag during the
flood. Mean queue occupancy during the shock is 0.787 ms of service in the
combined arm, against 0.404 ms for MKB alone and 0.314 ms for OEF alone; it rises
with the self-triggered edits rather than explaining them by itself. A
Hann-windowed periodogram finds only slow components: the pre-attack peak is at
0.05 Hz (20 s period, 71.9 % of in-band power) and the attack-window peak at
0.091 Hz (11 s, 48.2 %). This is an aperiodic sequence of triggered bursts, not
a sustained fast oscillation at one frequency. Relative to MKB alone, adding OEF
lowers goodput by 32.60 pp (95 % CI [−37.85, −27.35]). A negative result about
one controller therefore becomes a *positive* result about decomposition: the
two controllers are not composable; the interaction is statistically measurable
and mechanistically attributable to closed-loop self-triggering.

That interaction is reported directly, rather than left implicit in the
combined-minus-component contrasts. In a post-hoc 2×2 decomposition with the
1-D limiter as the neither arm, the additive-scale goodput interaction is
`(combined − 4-D) − (OEF − 1-D) = −32.64 pp` (95 % t interval −37.90 to
−27.38, paired p = 2.3e-13). The pre-attack false-positive-edit interaction is
`combined − 4-D − OEF + 1-D = +175.1` (95 % t interval 164.2 to 186.0,
p = 1.7e-24; the normal-approximate marginal interval is ±10.5). The total-edit
interaction is +218.4 (95 % t interval 192.8 to 244.0), and the peak-speed
interaction is +165.9 state-units/s (95 % t interval 112.1 to 219.8). Because
OEF alone is nearly identical to the 1-D limiter (84.65 % vs 84.61 %), the
goodput interaction is almost the combined-minus-4-D contrast; that equivalence
is a measured result, not an assumption. The statistical interaction is a
decomposition of a closed loop, not evidence of two independent mechanisms.
The generated rows are in
[`results/bio-control-hardening/factorial_interaction.csv`](../results/bio-control-hardening/factorial_interaction.csv).

**Alternative input and weaker attacks.** A queue-occupancy-driven OEF uses the
same actuator and governor but replaces the CBF deficit with the node's queued
service time. On the original 300,000 requests/s shockwave it reaches 84.51 % ±
5.35 % goodput against 86.48 % ± 1.77 % for static isolation (transit drop
10.27 % vs 6.83 %); the frozen CBF OEF is 84.65 % ± 5.42 %. The direction is
unchanged. Two post-hoc 30-seed workloads at one tenth of the volumetric rate
also keep static isolation ahead: under a continuous 30,000 requests/s burst,
static scores 90.80 % ± 1.40 % against 76.56 % ± 1.68 % for the 1-D, OEF, MKB
and queue-trigger arms; under six 1 s on / 1 s off bursts static scores
92.05 % ± 1.02 % against 82.56 % ± 1.22 % for the 1-D/OEF/queue arms and 82.46 %
± 1.29 % for MKB. These new conditions are not additional rows of the frozen
36-test campaign. They bound the claim to these inputs and workloads; they do
not show that every possible learned or legitimate-goodput controller is
equivalent. The data are in
[`results/bio-control-hardening/workloads_per_seed.csv`](../results/bio-control-hardening/workloads_per_seed.csv)
and the queue-trigger run in
[`results/bio-control-hardening/queue_oef_volumetric.csv`](../results/bio-control-hardening/queue_oef_volumetric.csv).

### 5.2 The 4-D trigger does not cap the peak burst (E2)

**Table 7. Peak state-change speed, controller campaign (mean ± 95 % CI).**

| Arm | Peak state-change speed | vs 1-D limiter |
|---|---|---|
| Static per-flow isolation | 1072.83 ± 27.55 | +850.79 |
| 1-D scalar-EMA limiter | 222.04 ± 31.70 | — |
| OEF actuator (Fick) | 222.04 ± 31.70 | 0.00 |
| 4-D kinematic trigger | 218.38 ± 36.80 | −3.66 (p = 0.891) |
| OEF + 4-D trigger (combined) | 384.30 ± 41.38 | +162.26 |

The headline is in Figure 2, and it is deliberately unflattering to the paper's own
hypothesis. Panel (a) shows the 4.8× drop from static isolation to the two
kinematic arms — and the 1-D limiter and the 4-D trigger are *the same edit*, so
the drop is attributable to the discrete surgical edit, not to the biological
trigger. Panel (b) is the same 30 paired seeds, per seed: the 4-D mean is nominally
lower (218.4 against 222.0, p = 0.891) but its *worst* seed reaches 402.6 against
256.2 for the limiter, because it fires on fewer seeds and overshoots when it does.
The smoothing campaign, on a different seed set, shows the same shape (311.1 against
256.2). A controller whose tail is nearly twice its baseline's has not capped the
churn; it has moved it.

![Figure 2](../figures/paperB_fig2_peak_burst.pdf){width=100%}

**Figure 2.** Peak state-change speed. (a) Controller campaign: static isolation
1,072.8, 1-D limiter 222.0, 4-D trigger 218.4 (units/s; bars are means, whiskers
95 % CIs). The 4-D − 1-D difference is −3.7 with p = 0.891: no cap. (b) The 30
per-seed peaks of the same campaign and the same seeds; the tick labels give the
mean ± 95 % CI, the dashed line is the 1-D worst case (256.2), and three 4-D seeds
exceed it, the worst reaching 402.6. The smoothing campaign repeats the pattern on
its own seeds (worst case 311.1 against 256.2) and is quoted here rather than
plotted, so that panel (b) shares its seeds with panel (a). Data: 30 per-seed
peaks per arm, from the controller campaign in both panels.

**Why the trigger cannot cap the burst.** The measured peak is dominated by the
*surgical edit itself*, not by the decision that fires it, and the data show this
directly: the 1-D limiter and the extraction arm report the *same* peak,
222.04 ± 31.70, because both issue the identical edit, while the 4-D trigger
differs by −3.66 with p = 0.891. The edit promotes one class across roughly fifteen
routers in a single control tick, so the state-change speed of that tick is fixed by
the actuator — the byte limit of 12 % of the buffer and the weight of 0.05 — and
cannot be reduced by any trigger that issues the same edit. What a trigger can
change is *when* it fires, and the campaign shows that freedom is worth nothing
here: the 4-D arm issues 49.8 ± 9.97 edits against 45.3 ± 6.51 for the 1-D limiter,
keeps false positives at exactly zero, and yet produces a *worse tail* — its worst
seed reaches 402.6 against 256.2 — because firing on fewer seeds means each firing
coincides with a larger accumulated state. Capping the peak would require changing
the edit (spreading one edit over several ticks, or bounding the per-tick byte
change), which no arm in this paper does; §5.5 explains why that is not an
implementation detail but a consequence of a quantised queue.

**The cost side.** The 4-D trigger keeps steady-state edits at exactly zero,
satisfying that clause of E2 (the triggerless baseline is exempt: its isolation
edits are by design). It also costs 813.4 µs per control tick against 6.0 µs for
the 1-D limiter — 136× the compute for a difference that is indistinguishable from
noise, drawn on a log scale in Figure 7(d). On the data available, the correct
engineering statement is that the vector trigger is a more expensive way to
compute the same edit.

**Table 8. Controller CPU cost per tick** (best of repeated runs, timing the
control law alone and excluding the simulator's own packet processing).

| Arm | µs/tick | vs 1-D limiter |
|---|---|---|
| Static per-flow isolation | 0.3 | 0.05× |
| 1-D scalar-EMA limiter | 6.0 | 1.00× |
| OEF actuator (Fick) | 214.2 | 35.89× |
| 4-D kinematic trigger | 813.4 | 136.29× |
| OEF + 4-D trigger (combined) | 686.6 | 115.04× |

**The homeostasis metrics do not rescue the hypothesis.** The Marder–Goaillard
apparatus was applied to both arms: the degeneracy index occupies 5 of 37 occupied
(utilisation, extraction) bins above 90 % goodput (13.5 % of occupied), and the
compensatory distance is *larger* with the extraction actuator (0.0343) than
without it (0.0149). The actuator moves the 4-D state farther from baseline without
improving goodput — the opposite of the homeostasis the analogy predicts. The grid
is only partially populated along the extraction axis because the actuator barely
moves off zero, so this metric mostly reflects routing variance; we report it for
completeness and do not rest a verdict on it.

### 5.3 The smoothed trigger and the compiler (E3, E7)

**E3: smoothing does not save churn.** The smoothed arm issues 1,614 edits against
1,428 for the 4-D trigger in its own campaign (13 % more, not fewer), and its mean
peak (223.9) is statistically indistinguishable from the 1-D limiter's (230.6). The
energy audit, on its own seed set, gives the same direction with different counts:
1,546 edits and 257.7 J of churn against 1,438 edits and 239.7 J (Figure 4). The
counts differ because the two campaigns use different seeds (§4.6); the *sign and
magnitude* do not, which is why we report both instead of choosing the flattering
one. Since churn energy scales linearly with its constant, the ratio
257.7/239.7 = 1.075 holds at *any* positive cost per edit. E3 is refuted
independently of the stipulation, which makes it the most robust verdict in the
paper.

Why it fails is visible in the mechanism: the peak burst is dominated by the
synchronous surgical edit — one class promoted across roughly 15 routers in a
single tick — and smoothing the *trigger* does not smooth the *edit*. Early
redirection engaged only 6 times in 30 seeds, because the shock is a step: the
pre-trigger band is crossed for almost no ticks. Detection latency (1.785 s) stays
inside the 15 % budget of the campaign (2.018 s), so the arm meets the part of its
goal it could meet and misses the part it could not.

**E7: the compiler does not beat greedy.** The compiler arm cuts wire bytes by
42 % against the static stack (4,650 B → 2,673.9 B, a paired difference of
−1,976.1 B, p = $1.1\times10^{-28}$). Against the *greedy* heuristic it is bit-identical:
2,673.9 B for both, 30/30 seeds, because the guardrail installs the canonical
`C→E→F` order on all 10 of the mock's hallucinated proposals and the greedy
heuristic already picks that order. E7 is therefore refuted, and the arm's positive
result is entirely attributable to the guardrail rather than to the oracle. That is
a property of the mock's policy, not of language models in general (§6.2.6), and we
do not claim otherwise.

### 5.4 Break-even: replacing stipulations with thresholds (E4, E5)

The energy verdicts depend on two constants, and a hostile reader is entitled to
reject both. Table 9 restates each verdict as the threshold at which it reverses.

**Table 9. Break-even thresholds.** Each verdict is solved for the value of the
constant at which it reverses, using the per-seed records of the smoothing,
compiler and energy campaigns and the constants of §4.5.

| Verdict | Break-even | Distance from the stipulation | Robustness |
|---|---|---|---|
| E3 smoothing energy | any `E_churn > 0` (ratio) | the constant cancels | **robust** |
| E4 compiler repayment | $\Delta\text{wire} > 600$ MB per 3 calls, or inference < 0.198 mJ | ~5 orders of magnitude | robust to ordinary changes |
| E5 static cheapest | `E_churn > 0.243 J` (all arms; 0.186 vs 4-D alone) | 21× below the 5 J stipulation | accounting-dependent |
| E7 compiler vs greedy | must beat the canonical order | the mock never does | property of the mock |
| E6 detector | any churn cost | worse on both axes | **robust** |

**E4: the compiler does not repay its inference.** The arm cuts wire bytes by 42 %
(4,650 B → 2,673.9 B), saving $1.976\times10^{-4}$ J of transmission energy per three-call
transition, against a stipulated `3 × 20 J = 60 J` of inference. The energy return
is $3.29\times10^{-6}$. Restated as a threshold, the compiler pays off iff it saves more
than 600 MB per three-call transition *or* inference falls below 0.2 mJ total
(0.066 mJ per call) — about five orders of magnitude away from the stipulation.
Figure 3 draws the curve: the break-even is at $E_{llm} = 1.976\times10^{-4}$ J, and the
stipulated operating point sits at the flat, hopeless end of the axis.

![Figure 3](../figures/paperB_fig3_breakeven.pdf){width=100%}

**Figure 3.** Net energy ROI of the stack compiler against inference cost, for one
three-call transition. The curve is `(E_tx,saved − E_llm)/E_llm` with
$E_{tx,saved} = 1.976\times10^{-4}$ J, the saving measured in the compiler campaign; it
crosses zero at 0.198 mJ (the break-even) and the red dot is the stipulated
operating point (3 × 20 J = 60 J, net ROI −1.0000, EROI $3.29\times10^{-6}$). The shaded
region is where inference is cheaper than the transmission it saves. The x-axis is
logarithmic and the y-axis is symmetric-log, so both the crossing and the
five-decade gap are visible in one frame.

**E5: static isolation is cheapest under the stated accounting.** Per seed, static
isolation transmits 918.2 J and the 4-D trigger 909.3 J with 47.9 edits. Against
the 4-D trigger alone, static wins iff the churn cost exceeds
`(918.2 − 909.3)/47.9 = 0.186 J` per edit. That is not the binding comparison:
OEF transmits 907.9 J with 42.2 edits, so requiring static to beat *every*
dynamic arm raises the threshold to `(918.2 − 907.9)/42.2 = 0.243 J` per edit,
about 21× below the 5 J stipulation. The stipulation is 5 J, so the frozen E5
verdict is confirmed under the paper's runtime-only accounting. It is not an
unconditional claim: the accounting excludes static's one-time setup and prices
its per-flow state at zero (Tables 9a and 9b).

**Table 9a. Churn-cost sensitivity at the frozen constants (mean J per 60 s run;
setup excluded, state priced at zero).** OEF is the nearest dynamic arm at every
listed point after the crossover. At 0.24 J/edit static is still 0.14 J above OEF;
the crossover is 0.2433 J/edit.

| `E_churn` (J/edit) | Static runtime (J) | Nearest dynamic arm | Dynamic total (J) | Static cheapest? |
|---:|---:|---|---:|---|
| 0.00 | 918.2 | OEF | 907.9 | no |
| 0.186 | 918.2 | OEF | 915.8 | no |
| 0.24 | 918.2 | OEF | 918.0 | no |
| 0.25 | 918.2 | OEF | 918.5 | yes |
| 1.00 | 918.2 | OEF | 950.1 | yes |
| 5.00 | 918.2 | OEF | 1,118.9 | yes |
| 10.00 | 918.2 | OEF | 1,329.9 | yes |

**Table 9b. State/memory-price sensitivity for the static arm.** The price `m` is
charged per installed per-flow entry over the run; the static arm installs
214.2 entries on average. Setup is excluded here, and the comparison point is
the nearest dynamic arm, OEF, at 5 J/edit (1,118.9 J).

| `m` (J per entry per run) | Static total (J) | Static cheaper than OEF? |
|---:|---:|---|
| 0.000 | 918.2 | yes |
| 0.250 | 971.7 | yes |
| 0.500 | 1,025.3 | yes |
| 0.750 | 1,078.8 | yes |
| 0.937 | 1,118.8 | yes (tie) |
| 1.000 | 1,132.3 | no |
| 5.000 | 1,989.0 | no |

The zero-state-price convention is therefore not innocuous. A price of about
0.94 J per installed per-flow entry erases static's runtime advantage at the
5 J/edit stipulation. If static's 1,071 J one-time setup is charged to the same
60 s run instead of being amortised, its total is 1,989.0 J against 1,118.9 J
for OEF; the setup-inclusive crossover is 25.6 J/edit, not 0.24 J/edit. At the
frozen 5 J/edit, static's 200.7 J runtime advantage over OEF would need about
5.3 runs to repay the setup, so the E5 verdict holds for a long-lived deployment
and fails for a one-shot run under setup-inclusive accounting. The generated
bands are in
[`results/bio-control-hardening/energy_churn_sensitivity.csv`](../results/bio-control-hardening/energy_churn_sensitivity.csv),
[`energy_state_sensitivity.csv`](../results/bio-control-hardening/energy_state_sensitivity.csv)
and [`energy_break_even_summary.csv`](../results/bio-control-hardening/energy_break_even_summary.csv).

Figure 4 is the same statement as a decomposition: the dynamic arms transmit
*slightly fewer* bytes (the isolation edit reduces attack delivery) and pay
211–258 J of churn to do it, while static's one-time setup is reported
separately.

![Figure 4](../figures/paperB_fig6_energy_audit.pdf){width=100%}

**Figure 4.** Stipulated energy over the 60 s run, decomposed into transmission,
processing and churn, for the four arms of the energy audit. The static baseline's
entire runtime cost is transmission: it pays no runtime churn, and that is the
source of its runtime advantage. The bars show the summed
`E_tx + E_cpu + E_churn`; the one-time setup term is charged to the static arm
only (1,071 ± 27 J, about 214.2 setup edits × 5 J) and is excluded from these
totals, because the dynamic arms have no setup edits to charge. This figure is
drawn from a different seed set than Table 5 (§4.6); the two
are never combined into a single statistic. Data: 30 paired seeds per arm, charged
term by term.

**The mocked oracle, stated plainly.** The compiler's installed stack is the
canonical `C→E→F`, forced by the guardrail on every hallucination; its
decision time is sub-millisecond because it is a policy table, not a model. The
arm therefore measures the guardrail and the wire cost, and E4's break-even is a
bound on what *any* model with that wire saving would need to be viable — it does
not depend on the mock being realistic, which is the point of stating it as a
threshold.

**What the mock can and cannot represent.** The mock is a policy table with three
guardrails, and its installed stack is `C→E→F` on every one of its ten
hallucinated proposals; the greedy heuristic picks the same order, so the two arms
are bit-identical at 2,673.9 B in 30 of 30 seeds. The oracle therefore contributes
*nothing* to the wire saving in this workload — the entire 42 % is the guardrail's
correction — and the honest comparison is between a correct ordering and an
incorrect one, not between a model and a heuristic. A real language model could
beat this arm only by proposing, and the guardrail accepting, an ordering that is
better than compression-first on these payloads; for the tested workload
compression-first is optimal, so 2,673.9 B is a ceiling and not a floor. The mock
is optimistic in one respect (it decides instantly and freely) and irrelevant in
another (the saving is set by where compression sits relative to the encryptor).
§6.2.6 states the consequence: the arm bounds what any model with this wire saving
would need to be viable, and says nothing about what a model would save on a
workload where the ordering is genuinely uncertain.

### 5.5 Why continuous compensation cannot win

Figure 5 is the smallest instance of §3.2. Two panels plot the same offered load
against the same buffer: on the left as a fluid, on the right as packets. The fluid
crosses the controller's isolation limit at 1.08 ms; the discrete buffer crosses it
at 1.20 ms, one packet service time later, and the crossing is not a point the
controller can aim at — it is a staircase edge that moved by a whole packet while
the decision was being applied.

![Figure 5](../figures/paperB_fig5_discrete_boundary.pdf){width=100%}

**Figure 5.** Schematic of the discrete packet bound, not a measurement. The same
offered load is drawn as a continuous fluid (a) and as packet arrivals into a real
buffer (b), using the microwave link of §4.1: 100 Mbps, MTU 1,500 B (0.12 ms per
packet), 0.15 s of buffering (1.88 MB = 1,250 packets), and a 12 % isolation limit
(150 packets). The quantisation delays the threshold crossing by 0.116 ms — small
in isolation, decisive when every control decision and every drop decision is
quantised the same way.

The figure is not offered as evidence about the measured arms; it is offered as
the reason for the pattern they share. A controller can only act on the *identity*
of the packets that fill a quantised buffer, and the fair-queueing baseline already
acts on that identity with a smaller state and a simpler rule. The biological arms
add a continuous signal to a system whose state is not continuous; the signal
cannot be represented, so the arm collapses back to the edit it shares with its
own baseline.

### 5.6 The dual-band detector (E6)

The last expectation tests a different trigger: an LPF/HPF pair whose high-pass
band is meant to isolate attack energy from background jitter. It is refuted on
both axes, and the way it fails is instructive because the two axes point the same
way (Table 10 and Figure 6).

**Table 10. Detector campaign, 30 paired seeds (mean ± 95 % CI).**

| Detector | Detection latency (s) | False positives / 30 seeds | Legit goodput | Churn (J) | Peak state-change | Edits |
|---|---|---|---|---|---|---|
| 4-D kinematic trigger | 1.514 ± 0.300 | 0 | 0.870 ± 0.037 | 238.0 ± 24.0 | 239.73 ± 23.35 | 47.6 |
| Single-LPF (fixed 0.10) | 0.220 ± 0.022 | 6 | 0.915 ± 0.032 | 355.0 ± 41.7 | 258.03 ± 13.36 | 71.0 |
| Dual-band LPF/HPF | 0.200 ± 0.000 | 115 | 0.659 ± 0.057 | 988.0 ± 85.5 | 281.21 ± 26.11 | 197.6 |

![Figure 6](../figures/paperB_fig7_detector_tradeoff.pdf){width=100%}

**Figure 6.** Detection and protection cost of the three detectors. (a) Detection
cost: latency against false alarms over the 30 seeds (error bars are 95 % CIs on
latency); the 4-D trigger is quiet but slow, the dual-band detector is fast but
raises 115 alarms for 6 for the single-LPF arm. (b) Protection cost: legitimate
goodput against churn energy; down-and-right is better, and the dual-band arm is
up-and-right. Data: 30 paired seeds per detector, from the detector campaign.

**E6, detection.** The dual-band detector is faster by 20 ms (0.200 against
0.220 s) and costs 115 false positives against 6 — a 19× increase for a 9 %
latency improvement. The mechanism is a property of the design, not a tuning
error: the HPF's dynamic $k\sigma$ threshold adapts down during quiet periods and is
crossed by isolated batch arrivals, so the high-pass band does not separate attack
energy from Poisson jitter. The single-LPF comparison achieves essentially the same
latency with a fixed 0.10 utilisation threshold and an order of magnitude fewer
false alarms.

**E6, protection.** Dual-band goodput is 0.659 against 0.915 for the single-LPF
arm, and its churn energy is 988 J against 355 J. The arm is worse on *both* axes,
so no value of the churn constant rescues it: even at zero cost per edit it loses
on goodput, and at any positive cost it loses twice. This is why the verdict
belongs in the break-even table (§5.4) as robust — it is one of the two verdicts in
this paper that does not depend on a stipulation at all.

The pattern is the same one §5.1 and §5.2 report for the metabolic arms: an
additional continuous signal (here a high-pass band) is added to a controller whose
actuator is already discrete, the signal fires on noise, and the resulting extra
edits cost delivery rather than buying protection.

### 5.7 The results in one view

Seven tables carry the campaign numbers, and every one of them is drawn in this
section as well, so that no verdict rests on a figure the reader has to assemble
mentally. Figure 1 plots the shock-window goodput of the three principal arms over
time; Figure 2 the peak state-change speed, as bars and per seed; Figure 3 the
compiler's energy return against inference cost; Figure 4 the energy decomposition;
Figure 6 the detector comparison. Figure 7 collects the four remaining tables on
one plate: the reference campaign (Table 2), the goodput of all five arms
(Table 5), the starvation sweep (Table 6) and the per-tick CPU price (Table 8).

![Figure 7](../figures/paperB_fig8_results_overview.pdf){width=100%}

**Figure 7.** The campaign results on one plate; every bar, point and line is a
mean over 30 paired seeds, and whiskers and bands are 95 % confidence intervals
over seeds. (a) The four baselines of the reference campaign, goodput against p95
latency, with the 1-D limiter (D) as the selected reference; A and B coincide
exactly, so one marker stands for two baselines. (b) Shock-window legitimate
goodput for the five arms of the controller campaign; the dashed line is the static
baseline, and the paired differences and their p-values are printed above the bars.
(c) The extraction fraction forced to 1.0 while the weight multiplier on the
legitimate class is swept over 16×: goodput and transit drop both stay inside their
confidence bands, which is the "it was tuned too gently" objection measured and
rejected. (d) Controller CPU per control tick on a log scale; the multiplier
against the 1-D limiter is printed beside each bar, and the 136× that the 4-D
trigger costs buys no measurable change in (b) or Figure 2.

Two things about the plate are worth stating, because they are the paper's
argument in visual form. First, panels (b) and (c) contradict the metabolic
prediction: the extraction arm does not separate from the plain limiter, and
forcing it to its maximum does not trade transit for delivery. Second, panel (d)
is the only axis on which the arms separate cleanly, and it separates against the
biological arms: the mechanism that is supposed to be cheap self-regulation costs
two orders of magnitude more computation than the scalar limiter it fails to beat.

## 6. Discussion and Threats to Validity

### 6.1 What the results mean

For this fabric, these controllers and these loads, continuous bio-inspired
compensation did not beat static isolation, and lost once churn energy was
counted. Of the seven frozen expectations, five are refuted outright — E1 (the
extraction fraction on goodput), E2 (the peak-burst cap), E3 (smoothing on energy),
E6 (the dual-band detector) and E7 (the compiler against greedy) — one is
stipulation-dependent but five orders of magnitude from its threshold (E4), and one
is confirmed only under the setup-excluded, zero-state-price accounting (E5:
static isolation is cheapest in runtime energy). The negative result is not a tuning
failure: the extraction trigger's input is miscalibrated by a physical fact (a
flood raises total delivered throughput), and the 4-D trigger's actuator is the
same discrete edit as its baseline, so it has nothing left to vary.

**What the paper does not show.** Not that bio-inspired control cannot work in
general. Not that the Fick analogy is useless as a design intuition. Not that these
numbers transfer to real hardware: the SimPy baseline prices the per-flow WFQ
state that real hardware must pay — per-flow queues, hashing, decrementing timers
— at zero, which *favours* the static baseline; charging that state would narrow
the simulated gap. The result bounds this model, not the paradigm.

**What would change our mind.** A controller that acts on admission (attacking the
zero-sum property directly), or one evaluated on a workload where a flood *does*
lower delivered throughput (a link whose capacity is shared with cross traffic), or
one whose actuator has a real degree of freedom that fair queueing lacks. None of
these is what the Fick-principle arms do.

### 6.2 Threats to validity

#### 6.2.1 Reliance on SimPy queue models

The entire quantitative result comes from a discrete-event simulator. SimPy is
faithful to the *queueing* semantics we model (integer occupancy, finite
drop-tail buffer, per-flow service), but it is not a kernel and not a NIC: there is
no offload, no interrupt coalescing, no driver queue, and no hardware pacing. The
baseline is therefore stronger than reality (its state is free) and weaker than
reality (it has no burst absorption), and we cannot say which effect dominates.
The mitigation is structural: every claim is a *comparison between arms inside the
same model*, so a systematic simulator bias would have to be arm-dependent to
change a verdict, and the one arm-dependent cost we can identify — free per-flow
state — is priced in favour of the static baseline that won.

A second simulator threat is discrete-event ordering: ties between simultaneous
events are broken by insertion order, and the arms issue different numbers of
edits, so they perturb the event queue differently. We do not claim the simulator
is insensitive to that; we claim the 30 paired seeds make the *sampling* noise
visible, and the verdicts are nulls (p = 0.527, p = 0.891), which is the outcome
least likely to be manufactured by event-ordering artefacts.

#### 6.2.2 The stipulated energy constants

The three constants of §4.5 — 1e-7 J per byte, 5 J per edit and 20 J per call of
inference — are modelling choices, not measurements. Section 5.4 is the mitigation,
and it is a real one: the smoothing verdict is a *ratio* and cancels the constant
entirely; the static-isolation verdict survives down to 0.243 J/edit against every
dynamic arm, 21× below the stipulation, under the setup-excluded accounting; the
compiler verdict is five orders of magnitude from its threshold. The E5 result is
not invariant to charging the static arm's one-time setup or its per-flow state:
those cases are the bands of Tables 9a and 9b and are not hidden behind the
stipulation-only break-even.
The verdict that is *not* protected is any claim about absolute energy in joules —
918.2 J for static isolation is a number produced by a formula, and a reader should
treat it as a comparison, not as a measurement of a deployed system.

#### 6.2.3 No real-world ISP traffic traces

The workload is synthetic: Poisson-ish request arrivals, a 1,000-byte request
size, a 10 s square-wave flood. Real ISP traffic has heavy-tailed flow sizes,
diurnal structure, and floods that ramp rather than switch on. A ramping flood
would delay the extraction trigger further (its input is even less likely to show
a drop) and would give the kinematic trigger more time to fire, so the *direction*
of the two verdicts is unlikely to reverse; the magnitudes certainly would. The
honest statement is that the workload is a lower bound on the controllers'
difficulty, not a representative sample of it.

#### 6.2.4 Statistical and multiplicity threats

Five arms × several metrics produce many pairwise tests; we report the
pre-registered comparisons and label the rest as descriptive. No FDR, Holm,
Bonferroni or other family-wise multiplicity correction is applied: the
reported p-values, including TOST and its margin-sensitivity rows, are unadjusted
nominal values. The two headline nulls (p = 0.527, p = 0.891) remain
non-rejections. The post-hoc TOST reported in
§5.1.1 does not rescue them: equivalence at the post-hoc ±2 pp margin fails for
OEF (the observed paired 95 % CI is [−7.68, +4.02] pp), and equivalence at a
±10 % burst-speed margin fails for MKB. TOST passes only at the wider margins of
6.69 pp for OEF and 48.72 units/s for MKB. With 30 seeds a true 2 pp advantage
could be missed; that remains a real limitation of the design. What the added
bounds establish is finite: no advantage larger than 4.02 pp (for OEF goodput)
or 57.89 units/s (for a lower MKB burst speed) remains compatible with the data
at the 95 % level. They do not establish practical equivalence. The post-hoc
margins and all sensitivity rows were chosen after observing the frozen results
and are labelled exploratory, not pre-registered. A multiplicity correction
would not turn either non-rejection into a rejection; it could only weaken the
exploratory TOST sensitivity rows that pass at the widest margins.

#### 6.2.5 Construct validity of "bio-inspired", and whose controller was tested

We test two specific readings of the biology — a set-point law (the extraction
fraction) and a compensatory state-geometry law (the 4-D trigger) — plus one
learning-based arm (the mocked compiler). A different reading (for example, an
immune-system-style detector) is outside the paper. The arms are ours (§2.2): we
found no published Fick-principle network controller that reports a fair-queueing
comparison, so we built faithful implementations of two readings rather than
re-implementing someone else's system. The claim is therefore about *these*
controllers, and the sentence "bio-inspired control does not beat fair queueing"
would be too broad. The sentence this paper supports is the one in the abstract,
with the boundary attached: in this fabric, under this workload, against this
baseline, two explicit readings of the metabolic analogy do not separate from fair
queueing, and the mechanism that stops them is the quantisation of the buffer.

#### 6.2.6 The mocked oracle

The compiler arm is a mock: a policy table with guardrails, not a language model.
Its wire-byte saving (42 %) is the *best case* the guardrail permits, and its
inference cost is a stipulated constant. The break-even is therefore a bound on
what any model with that saving would need to be viable, and it does not depend on
the mock being realistic — which is the point of stating it as a threshold.

### 6.3 Generality

The result bounds these controllers and these workloads. What travels is the
mechanism: a flood raises total delivered throughput, so a drop-triggered
metabolic controller has no error signal to act on; a discrete buffer quantises the
state a continuous controller needs; and churn costs are paid per edit regardless of
whether the edit helped. The new 30-seed controls weaken a narrower generality
claim: at one tenth of the volumetric attack rate, in both a continuous burst
and six one-second pulses, static isolation still has the highest legitimate
goodput. A queue-occupancy trigger also stays below static isolation on the
original shockwave. These are still only one topology family and two simulator
implementations. The remaining work is an independent implementation or testbed,
not another threshold fitted to these seeds.

## 7. Conclusion

Static per-flow isolation is not beaten on goodput under a DDoS shockwave in this
testbed: the Fick-principle extraction arm reaches 84.65 % against 86.48 %
(p = 0.527), the four-dimensional kinematic trigger shaves 3.7 units/s of peak
burst speed without significance (p = 0.891), and the two actuators together halve
goodput. The latter is a closed-loop failure: actuator motion causes 175 false
pre-attack edits, not a mysterious interaction between two independent arms.
Equivalence bounds are explicit and do not rescue the nulls: at most 4.02 pp of
OEF goodput advantage and 57.89 units/s of MKB burst-speed reduction remain
compatible with the 95 % intervals; TOST fails at the post-hoc practical
margins. The one arm that does reduce wire bytes — the mocked stack compiler, by
42 % — returns three parts in a million on energy. The negative result is the
contribution, and it is a result about the *input* of the controllers, not their
tuning: a flood raises total delivered throughput, so the CBF-drop premise that
drives extraction never fires.

We state the boundary in the strongest form the data support. A discrete packet
buffer holds an integer number of packets, so a continuous compensation law has no
representation to act on at the granularity where loss happens; the best such a
law can do is re-label whose packets are dropped, which is exactly what the static
fair-queueing baseline already does at a fraction of the compute. The measured
consequence is 136× the per-tick CPU for no measurable burst reduction. We convert
each verdict into a threshold — 0.2 mJ per three-call transition for the compiler,
0.24 J per edit for the churn comparison under the setup-excluded accounting, a
constant-free ratio for the smoothing
arm — so that a reader who rejects our stipulated constants can still see how far
they would have to move to change the answer.

The boundary is where the paper stops and where the next experiment starts:
bio-inspired control may yet win where the actuator has a real degree of freedom
(admission, path selection, or a workload where a flood genuinely lowers delivered
throughput), and the three mechanisms above are the tests that would establish it.
What we can say with the evidence in hand is narrower and firmer: in a discrete
packet network, the fair-queueing baseline is the thing to beat, and the metabolic
analogy is not sufficient to beat it.

## 8. References

```bibtex
@article{fick1855diffusion,
  author  = {Fick, Adolf},
  title   = {{\"U}ber Diffusion},
  journal = {Annalen der Physik},
  volume  = {94},
  pages   = {59--86},
  year    = {1855}
}

@article{kety1948nitrous,
  author  = {Kety, Seymour S. and Schmidt, Carl F.},
  title   = {The Nitrous Oxide Method for the Quantitative Determination of
             Cerebral Blood Flow in Man: Theory, Procedure and Normal Values},
  journal = {Journal of Clinical Investigation},
  volume  = {27},
  number  = {4},
  pages   = {476--483},
  year    = {1948}
}

@book{cannon1932wisdom,
  author    = {Cannon, Walter B.},
  title     = {The Wisdom of the Body},
  publisher = {W. W. Norton},
  year      = {1932}
}

@article{marder2006variability,
  author  = {Marder, Eve and Goaillard, Jean-Marc},
  title   = {Variability, Compensation and Homeostasis in Neuron and Network
             Function},
  journal = {Nature Reviews Neuroscience},
  volume  = {7},
  number  = {7},
  pages   = {563--574},
  year    = {2006},
  doi     = {10.1038/nrn1949}
}

@article{dressler2010survey,
  author  = {Dressler, Falko and Akan, {\"O}zg{\"u}r B.},
  title   = {A Survey on Bio-inspired Networking},
  journal = {Computer Networks},
  volume  = {54},
  number  = {6},
  pages   = {881--900},
  year    = {2010}
}

@article{dicaro1998antnet,
  author  = {Di Caro, Gianni and Dorigo, Marco},
  title   = {{AntNet}: Distributed Stigmergetic Control for Communications
             Networks},
  journal = {Journal of Artificial Intelligence Research},
  volume  = {9},
  pages   = {317--365},
  year    = {1998}
}

@article{tero2010rules,
  author  = {Tero, Atsushi and Takagi, Seiji and Saigusa, Tetsu and Ito, Kentaro
             and Bebber, Daniel P. and Fricker, Mark D. and Yumiki, Kenji and
             Kobayashi, Ryo and Nakagaki, Toshiyuki},
  title   = {Rules for Biologically Inspired Adaptive Network Design},
  journal = {Science},
  volume  = {327},
  number  = {5964},
  pages   = {439--442},
  year    = {2010},
  doi     = {10.1126/science.1177894}
}

@inproceedings{demers1989fair,
  author    = {Demers, Alan and Keshav, Srinivasan and Shenker, Scott},
  title     = {Analysis and Simulation of a Fair Queueing Algorithm},
  booktitle = {Proceedings of ACM SIGCOMM 1989},
  year      = {1989},
  doi       = {10.1145/75246.75248}
}

@article{shreedhar1996drr,
  author  = {Shreedhar, M. and Varghese, George},
  title   = {Efficient Fair Queueing Using Deficit Round Robin},
  journal = {IEEE/ACM Transactions on Networking},
  volume  = {4},
  number  = {3},
  pages   = {375--385},
  year    = {1996},
  doi     = {10.1109/90.502236}
}

@inproceedings{stoica1998csfq,
  author    = {Stoica, Ion and Shenker, Scott and Zhang, Hui},
  title     = {Core-Stateless Fair Queueing: Achieving Approximately Fair
               Bandwidth Allocations in High Speed Networks},
  booktitle = {Proceedings of ACM SIGCOMM 1998},
  year      = {1998},
  doi       = {10.1145/285237.285258}
}

@article{floyd1993red,
  author  = {Floyd, Sally and Jacobson, Van},
  title   = {Random Early Detection Gateways for Congestion Avoidance},
  journal = {IEEE/ACM Transactions on Networking},
  volume  = {1},
  number  = {4},
  pages   = {397--413},
  year    = {1993}
}

@article{chiu1989analysis,
  author  = {Chiu, Dah-Ming and Jain, Raj},
  title   = {Analysis of the Increase and Decrease Algorithms for Congestion
             Avoidance in Computer Networks},
  journal = {Computer Networks and ISDN Systems},
  volume  = {17},
  number  = {1},
  pages   = {1--14},
  year    = {1989}
}

@article{mirkovic2004taxonomy,
  author  = {Mirkovic, Jelena and Reiher, Peter},
  title   = {A Taxonomy of {DDoS} Attack and {DDoS} Defense Mechanisms},
  journal = {ACM SIGCOMM Computer Communication Review},
  volume  = {34},
  number  = {2},
  pages   = {39--53},
  year    = {2004},
  doi     = {10.1145/997150.997156}
}

@article{anick1982fluid,
  author  = {Anick, David and Mitra, Debasis and Sondhi, Man M.},
  title   = {Stochastic Theory of a Data-Handling System with Multiple Sources},
  journal = {Bell System Technical Journal},
  volume  = {61},
  number  = {8},
  pages   = {1871--1894},
  year    = {1982}
}

@inproceedings{strubell2019energy,
  author    = {Strubell, Emma and Ganesh, Ananya and McCallum, Andrew},
  title     = {Energy and Policy Considerations for Deep Learning in {NLP}},
  booktitle = {Proceedings of the 57th Annual Meeting of the Association for
               Computational Linguistics (ACL)},
  year      = {2019},
  doi       = {10.18653/v1/P19-1355}
}

@misc{patterson2021carbon,
  author = {Patterson, David and Gonzalez, Joseph and Le, Quoc and Liang, Chen
            and Munguia, Lluis-Miquel and Rothchild, Daniel and So, David and
            Texier, Maud and Dean, Jeff},
  title  = {Carbon Emissions and Large Neural Network Training},
  howpublished = {arXiv:2104.10350},
  year   = {2021}
}

@article{luccioni2023bloom,
  author  = {Luccioni, Alexandra Sasha and Viguier, Sylvain and Ligozat, Anne-Laure},
  title   = {Estimating the Carbon Footprint of {BLOOM}, a 176B-Parameter
             Language Model},
  journal = {Journal of Machine Learning Research},
  volume  = {24},
  number  = {253},
  pages   = {1--15},
  year    = {2023}
}

@inproceedings{dodge2022measuring,
  author    = {Dodge, Jesse and Prewitt, Taylor and Tachet des Combes, Remi and
               Odmark, Erika and Schwartz, Roy and Strubell, Emma and
               Luccioni, Alexandra Sasha and Smith, Noah A. and DeCario, Nicole
               and Buchanan, Will},
  title     = {Measuring the Carbon Intensity of {AI} in Cloud Instances},
  booktitle = {Proceedings of the ACM Conference on Fairness, Accountability, and
               Transparency (FAccT)},
  year      = {2022}
}

@article{nosek2018preregistration,
  author  = {Nosek, Brian A. and Ebersole, Charles R. and DeHaven, Alexander C.
             and Mellor, David T.},
  title   = {The Preregistration Revolution},
  journal = {Proceedings of the National Academy of Sciences},
  volume  = {115},
  number  = {11},
  pages   = {2600--2606},
  year    = {2018},
  doi     = {10.1073/pnas.1708274114}
}
```
