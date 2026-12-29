# Second-kernel replication: completed

**Status: MET for the tested veth/nftables stacks.** The runbook in
[`validation/real_stack/RUNBOOK-second-kernel.md`](../../validation/real_stack/RUNBOOK-second-kernel.md)
was executed post-hoc on native Ubuntu 24.04.5 LTS in a KVM guest with kernel
`6.8.0-155-generic`. The records are in
[`results/native-6.8.0-155-generic/`](../native-6.8.0-155-generic/); every
verdict agrees with the original WSL2 campaign. P5 and P16d remain refuted and
the total remains 34 of 36. Two compatibility addenda and the residual
physical-NIC/multi-NAT limitations are documented there.

This directory had previously recorded **NOT RUN** when no native kernel was
available. It is kept as a pointer so the earlier status is not silently
overwritten in release history.
