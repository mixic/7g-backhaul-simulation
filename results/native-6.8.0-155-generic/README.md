# Native-kernel replication: Linux 6.8.0-155-generic

**Status: MET for the tested veth/nftables stacks.** This is a post-hoc
replication of the frozen protocols on Ubuntu 24.04.5 LTS in a KVM guest
(kernel `6.8.0-155-generic`, Python 3.12.3, iproute2/tc 6.1.0,
wireguard-tools 1.0.20210914, nftables 1.0.9, ethtool 6.7). The original WSL2
rows in `validation/` are untouched.

## Verdicts

| Batch | Original WSL2 | Native Linux 6.8 | Differing observation keys |
|---|---|---|---:|
| P1–P7 Linux | 6/7; P5 refuted | 6/7; P5 refuted | delivery values differ, verdicts identical |
| P8–P12 real stack | 5/5 predictions; 15/15 cases confirmed | identical | 0 of 4,900 |
| P13–P16 | 17/18; P16d refuted; Brier 0.0833 | identical | 343 of 5,800 |
| P17 | 6/6; Brier 0.0542 | identical | 82 of 1,460 |

The unchanged total is **34 of 36**. The machine comparison files are
`comparison-round1.md`, `comparison-round2.md`, and `comparison-round3.md`.
The tool would list a verdict disagreement; there were none.

* P5 native: C→F 66.850 %, F→C 53.475 %, difference 13.375 pp (95 % CI
  ±2.046 pp over 40 paired runs). The same payload-normalisation cause as the
  original 12.35 pp difference remains; the magnitude is not identical.
* P16d native: 649–732 of 2,000 delivered at window 256 across the 20 runs.
  The strict reference filter equals delivery in every run. The same
  ~2,000-deep burst against a 256-packet window explains the refutation.
  P17 reproduces the strict boundary on this kernel.

## Harness compatibility addenda

1. The native kernel does not expose `net.core.rmem_*` per network namespace.
   The scratch run set the two socket limits in the root namespace rather than
   with `ip netns exec ... sysctl ...`. This is a harness portability fix.
2. iproute2/tc 6.1.0 has no netem `seed` keyword. The optional seed argument was
   omitted for the native P1–P7 replay. Its loss RNG is therefore not explicitly
   seeded; that replay is weaker evidence than the exact P8–P17 matches. All
   P1–P7 verdicts agree.

No prediction, tolerance, gate or original first-kernel result was edited.

## Scope

Both kernels use veth links and nftables; the native one is a KVM guest, not a
physical NIC. The harness toggles TX/RX checksum offload and TSO/GSO/GRO/SG
off on the veth ends; ECN propagation is exercised by P13. The replication
closes the one-WSL2-kernel-series gap, not the physical-NIC, IPv6,
multi-NAT, independent-author or independent-implementation gaps.

Raw records: `round1/`, `round2/`, `round3/`, and `round_p1p7/`.
