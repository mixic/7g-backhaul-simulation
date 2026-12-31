# Release summary for review (0.3.0 working draft)

**Status: draft for the repository release. Not yet posted or submitted.**

This release contains three simulation-based networking papers and the code,
per-run records and generated reports behind them. None is a production
measurement, and none has been independently peer reviewed. The release keeps
negative findings rather than selecting only favourable results.

**The three linked PDFs** (all pinned to artifact snapshot
[`db9c359`](https://github.com/mixic/7g-backhaul-simulation/tree/db9c359e0bb5735a33786299699c78d28c43422c)):

- **Paper A —** [When Do Protocol Layers Commute? A Pre-Registered, Cross-Fidelity Study of Encapsulation Ordering](https://github.com/mixic/7g-backhaul-simulation/blob/db9c359e0bb5735a33786299699c78d28c43422c/docs/paper-layering-testbed.pdf)
- **Paper B —** [Why Fair-Queueing Beats the Fick Principle](https://github.com/mixic/7g-backhaul-simulation/blob/db9c359e0bb5735a33786299699c78d28c43422c/docs/paper-bio-control-limits.pdf)
- **Paper C —** [Complex-Rotation Manifold Routing](https://github.com/mixic/7g-backhaul-simulation/blob/db9c359e0bb5735a33786299699c78d28c43422c/docs/paper-crmr.pdf)

The [artifact manifest](https://github.com/mixic/7g-backhaul-simulation/blob/main/docs/PUBLIC-SUMMARY-0.3.0-artifacts.json)
and first-comment packet record SHA-256 digests for exactly these three PDFs,
the prediction files and the raw inputs. Companion drafts are listed separately
at the end; they are not among these three PDFs.

## Protocol layering

*When Do Protocol Layers Commute?* tests when encapsulation order changes
wire size, integrity acceptance or delivery. The frozen reduction reports
**34 of 36** scored predictions confirmed, including the two refutations P5
and P16d. The Python model is byte-exact and has no queue; the SimPy leg adds
one finite drop-tail buffer. The original kernel evidence came from one WSL2
kernel series, veth links and nftables. A **second kernel** replication on
native Linux **6.8.0-155-generic** (Ubuntu 24.04 in a KVM guest) repeats the
frozen kernel protocols with every verdict unchanged: still 34 of 36 and the
same P5/P16d refutations and Brier scores (0.0833 and 0.0542). The two-kernel
clause is met for the tested veth/nftables stacks. Two native compatibility
addenda are recorded (a global versus per-netns sysctl and an older `tc netem`
argument); there is still no physical-NIC, IPv6 or second-NAT evaluation.

## Bio-inspired control

*Why Fair-Queueing Beats the Fick Principle* is a negative result about
homeostatic network control in discrete packet queues. In the 30-seed
finite-buffer SimPy campaign, static isolation reaches **86.48 %** legitimate
goodput against **84.65 %** for the OEF controller (mean difference −1.83 pp,
paired p = 0.527), and the two biological actuators together fall to
**48.2 %**.

That p = 0.527 is a non-rejection, not evidence of equivalence. The post-hoc
equivalence analysis gives a paired 95 % interval of −7.68 to +4.02 percentage
points for OEF minus static. Equivalence at a ±2-percentage-point margin fails
(TOST p = 0.476), and is reached only at a 6.69-point margin. For peak burst
speed (p = 0.891) the interval is −57.89 to +50.57 units/s and equivalence at a
proposed ±10 % margin fails. These are simulation-only results in one
finite-buffer SimPy model for the stated controllers and workloads; they are not
a production measurement or a general claim about bio-inspired control.

A new instrumented replay traces the combined arm's collapse to closed-loop
self-triggering: it makes 175.1 ± 10.5 edits before the attack, against zero for
either component alone. The OEF break-even remains **0.2 mJ** per three-call
transition, while static isolation stays cheapest above about **0.19 J** per
edit. A queue-occupancy trigger and low-rate continuous and pulsed attacks do
not reverse static isolation's lead.

## CRMR

*Complex-Rotation Manifold Routing* studies a continuous control target for
DDoS isolation in a name-based network model. The confirmatory evidence is a
100-node fluid control-plane model, not a packet-level deployment or a
production measurement. The frozen campaign reports
**97.24 %** sustained legitimate CDR against **99.68 %** for DDMR, with peak
per-tick routed-share change reduced from **1.00 to 0.157** (84 %). The
post-hoc audit makes the limits explicit. The peak is the largest
one-tick change in the theoretical fraction of legitimate traffic assigned to
a replica; it is not a count of FIB writes, control messages or measured
forwarding-plane convergence. The separate packet-level follow-up is a SimPy
model with finite PIT, Interest lifetime and bounded service queues, not
ndnSIM; no production deployment is claimed. An in-manifold scalar EMA already
had lower theoretical peak change (**0.091**) and higher CDR. The stronger Goal-3
audit removes the manifold entirely: a linear ramp capped at 0.157 per tick and
a scalar EMA with the same peak reach **98.95 % / 96.55 %** and
**98.53 % / 94.66 %** CDR (sustained / flapping), against CRMR's
**97.24 % / 86.79 %**, with lower p95 and only about **0.002 J** of modeled
CPU per run versus 0.11–0.14 J for CRMR. The 84 % reduction is therefore
relative to the discrete DDMR switch, not evidence that CRMR is a competitive
or necessary design for smoothing.
Realized primary-to-replica flow migrations peak at **0.188 / 0.193**, not
the theoretical 0.1566 / 0.1570, and vary across seeds with the hash.
Recomputing the manifold every tick raises flapping CDR to **96.08 %**
(**+9.29** points), so stale partitions explain most but not all of the gap to
the simple ramp. The dense H0 path has measured scaling exponent **2.11** and
takes about **636 ms** at **5,000** flows versus 0.023 ms for an O(N) per-flow
threshold; the H0 kernel therefore does not support larger-flow claims.
In a post-hoc constant-duty sweep from 0.033 to 2 Hz, CRMR is below the best
non-CRMR baseline at every tested point (there is no crossover inside that
range) and remains above static isolation throughout.
Forwarding-plane transient loops are not modelled by the fluid experiments.

## Companion drafts outside this three-paper release

The repository also contains an earlier
[7G backhaul vision paper](https://github.com/mixic/7g-backhaul-simulation/blob/db9c359e0bb5735a33786299699c78d28c43422c/docs/7g-backhaul-vision-paper.md),
a separate
[common-mode research note](https://github.com/mixic/7g-backhaul-simulation/blob/db9c359e0bb5735a33786299699c78d28c43422c/docs/common-mode-resilience.md)
and the
[common-mode paper draft](https://github.com/mixic/7g-backhaul-simulation/blob/db9c359e0bb5735a33786299699c78d28c43422c/docs/paper-common-mode.md).
These are companion drafts, not sections of the three linked PDFs. They are
not covered by this summary's artifact manifest or verification packet and do
not supply any of the numbers above. There is no vision or common-mode section
inside Papers A-C.

## Reproduce and verify

The [artifact manifest](https://github.com/mixic/7g-backhaul-simulation/blob/main/docs/PUBLIC-SUMMARY-0.3.0-artifacts.json)
records SHA-256 digests and byte counts for the three PDFs, the seven frozen
prediction files, the explicitly post-hoc CRMR V2 amendment and the primary raw
inputs. The
[first-comment packet](https://github.com/mixic/7g-backhaul-simulation/blob/main/docs/PUBLIC-SUMMARY-0.3.0-first-comment.md)
gives the same digests and copy-paste checks. The artifact snapshot for those
checks is commit `db9c359e0bb5735a33786299699c78d28c43422c`, and the three PDFs
linked above are that revision.

The new analyses are generated by `tools/bio_control_hardening.py`,
`tools/benchmark_crmr_hardening.py`, `tools/benchmark_crmr_goal3.py` and
`tools/benchmark_crmr_scaling.py`. `tools/release_gate.py` checks untagged
work by default and can export a tag before checking provenance and unresolved
placeholders. It also extracts text from all three rendered PDFs and requires
each headline value to appear with the same literal on the PDF, its
Markdown/LaTeX source and this release copy. Generated reports, CSV rows,
figures and tests are included in the release tree. The gate also verifies
every hash in the artifact manifest and requires this summary to link exactly
the three PDFs named in it.
