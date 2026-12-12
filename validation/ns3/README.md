# ns-3 reference implementations

This directory holds three independent references:

| Program | Scenario | Specification | Validation report |
| --- | --- | --- | --- |
| `s1-multipath-handover.cc` | S1: two-path handover, fixed roles | [external-validation.md](../../docs/external-validation.md) | [external-validation.md](../../docs/external-validation.md) |
| `rfmp-role-transition.cc` | RT1: RFMP v0.1 role transition | [rfmp-protocol.md](../../docs/rfmp-protocol.md) | [rfmp-validation.md](../../docs/rfmp-validation.md) |
| `m6-energy-transition.cc` | M6/H10: transmission-energy arithmetic | [m6-energy-paper.md](../../docs/m6-energy-paper.md) | [ns3_cross_validation.md](../../results/m6/ns3_cross_validation.md) |

Run them with `./run-s1.sh`, `./run-rfmp.sh` and `./run-m6.sh` respectively. The
Python halves are `../../validation/scenario_s1.py` + `run_s1_experiment.py`,
`../../simulation/rfmp.py` + `run_rfmp_experiment.py`, and the M6 energy audit in
`../../run_m6_experiments.py` (whose `exp2` column `Wire_Bytes_Total` the M6
program reproduces).

## S1: multipath handover with fixed roles

This section describes `s1-multipath-handover.cc`, the packet-level reference
used in [docs/external-validation.md](../../docs/external-validation.md). It
models the same scenario as [`../scenario_s1.py`](../scenario_s1.py):

- two point-to-point paths from a client to a server (20 Mbit/s / 5 ms one-way
  delay / 0.1 % loss, and 8 Mbit/s / 25 ms / 0.5 % loss),
- a 12 Mbit/s constant-bit-rate UDP stream of 1200-byte payloads every 0.8 ms
  for 20 s,
- one 100-packet FIFO drop-tail buffer per path,
- smooth weighted round-robin path selection with weight
  `capacity / (delay + 1 ms)`, and
- optional handover: the primary path is unavailable on `[8 s, 12 s)`.

The scenario constants are duplicated from `../scenario_s1.py` on purpose. If
you change one file without the other, the comparison is invalid; the shared
values are marked with comments in both files.

## Requirements

- ns-3.49 (`git clone --depth 1 --branch ns-3.49 https://gitlab.com/nsnam/ns-3-dev.git`)
- a C++17 compiler, cmake, and a POSIX shell (Linux or WSL)
- Python 3.10+ for the comparison half (repository root)

The `run-*.sh` scripts are stored in git as executable (`100755`) because they
are meant to be invoked as `./run-s1.sh`. A Windows clone reports
`core.filemode=false`, so git ignores the bit locally and a script that is added
or re-staged there can silently lose it; the script then fails on Linux with
`` `Permission denied` `` (exit 126). Restore it with
`git update-index --chmod=+x validation/ns3/run-s1.sh`. CI checks every tracked
`*.sh` for this in the "Verify helper scripts are executable" step.

## Installing ns-3.49 in WSL (Windows)

This is the shortened version of the official
[quick start](https://www.nsnam.org/docs/release/3.49/installation/html/quick-start.html)
that the reference below was built with. Open a WSL shell (`wsl` from
PowerShell) on an Ubuntu distribution and run:

```bash
# 1. Dependencies (a compiler, cmake, make, and basic tooling)
sudo apt update
sudo apt install -y build-essential cmake git

# 2. Download the tagged release, not the development branch
git clone --depth 1 --branch ns-3.49 https://gitlab.com/nsnam/ns-3-dev.git ~/ns-3-dev
cd ~/ns-3-dev

# 3. Configure and build (all buildable modules, examples and tests)
./ns3 configure --enable-examples --enable-tests
./ns3 build -j "$(nproc)"

# 4. Verify the installation
./ns3 run hello-simulator
```

A full build on a 24-core machine takes roughly 15-25 minutes and needs about
4 GB of disk. If you only need the modules used by this comparison, the
minimal configuration below builds in about 10 minutes and is what the
published numbers used:

```bash
cd ~/ns-3-dev
./ns3 configure \
  --enable-modules=core,network,internet,point-to-point,csma,applications,traffic-control \
  --disable-examples --disable-tests --disable-python \
  -- -DNS3_WARNINGS_AS_ERRORS=OFF
./ns3 build -j "$(nproc)"
```

Either configuration runs the S1 program; the module subset simply compiles
less. Switching between the two only requires re-running `./ns3 configure` and
`./ns3 build` in the same tree.

WSL notes:

- The tree lives in the Linux filesystem (`~/ns-3-dev`), not on `/mnt/c`, which
  keeps builds fast.
- WSL prints a warning about Windows path injection into `$PATH`; appending
  `[interop]` / `appendWindowsPath = false` to `/etc/wsl.conf` and restarting
  WSL (`wsl --shutdown`) removes it. It is cosmetic and not required.
- `ns3` output binaries land in `~/ns-3-dev/build/scratch/` for programs placed
  in `~/ns-3-dev/scratch/`; `run-s1.sh` copies the program there and finds it
  automatically.

## Building and running this comparison

The published build used this module subset:

```bash
cd ~/ns-3-dev
./ns3 configure \
  --enable-modules=core,network,internet,point-to-point,csma,applications,traffic-control \
  --disable-examples --disable-tests --disable-python \
  -- -DNS3_WARNINGS_AS_ERRORS=OFF
./ns3 build -j "$(nproc)"
```

## Run

```bash
NS3_DIR=~/ns-3-dev SEEDS=8 ./run-s1.sh
```

The script copies `s1-multipath-handover.cc` into `$NS3_DIR/scratch/`, builds
it with `./ns3 build`, and runs both scenarios for seeds `1..SEEDS`, appending
rows to `output/validation/ns3_s1.csv` in the repository.

Then, from the repository root:

```bash
py -3 -m validation.run_s1_experiment \
    --ns3-csv output/validation/ns3_s1.csv \
    --seeds 1 2 3 4 5 6 7 8 \
    --output-dir output/validation
```

`s1_mapping.json` maps the ns-3 CSV columns onto the canonical metric names used
by `tools/validation_io.py`.

## Buffer configuration (important)

ns-3.49 installs a default `FqCoDel` queue disc with a `10240p` limit on every
device, and the point-to-point device keeps its own `100p` `TxQueue`. The
program deletes the default disc, installs a `100p` `FifoQueueDisc`, and sets
the device queue to `1p` so that exactly one 100-packet FIFO buffer per path is
modelled. Leaving ns-3's defaults in place instead models a much deeper buffer
and produces a p95 delay about 7.5× larger for the same workload (see §6 of the
validation report). Report the buffer configuration in any comparison.

## Metrics

Per run, the program writes one CSV row:

| Column | Meaning |
| --- | --- |
| `scenario` | `s0_nominal` or `s1_handover` |
| `policy` | `capacity_weighted_swrr` |
| `seed` | `RngSeedManager` seed/run |
| `packet_delivery_percent` | received / sent packets × 100 |
| `one_way_delay_p95_ms` | 95th percentile of receive time minus send time |
| `goodput_mbps` | received payload bits / 20 s |
| `active_paths_mean` | mean available paths over the run |
| `primary_share_percent` | share of packets assigned to the primary path |

## Manual invocation

```bash
$NS3_DIR/build/scratch/ns3.49-s1-multipath-handover-default \
    --scenario=s1_handover --seed=3 --out=/tmp/s1.csv --append=0
```


## RT1: RFMP v0.1 role transition

`rfmp-role-transition.cc` implements the protocol specified in
[docs/rfmp-protocol.md](../../docs/rfmp-protocol.md) for scenario RT1, and is
compared against the Python discrete-event reference `simulation/rfmp.py` in
[docs/rfmp-validation.md](../../docs/rfmp-validation.md).

```bash
NS3_DIR=~/ns-3-dev SEEDS=5 ./run-rfmp.sh
```

It builds a three-node topology (origin `O`, role-fluid node `X`, demand node
`D`), two paths `O-X` (20 Mbit/s / 4 ms / MTU 9000 and 6.4 Mbit/s / 20 ms /
MTU 1200, the rate scaled to emulate the 1.25x MTU overhead) and one edge link
`X-D` (30 Mbit/s / 2 ms), a 12 Mbit/s constant-bit-rate stream for 20 s, and
scripted role epochs `forward` / `serve` / `forward` with a 100 ms overlap at
each boundary.

Both the sender's smooth weighted round-robin and the receiver's reordering
buffer are implemented in the applications, so the program measures the protocol
rather than the IP stack. The default FqCoDel disc is removed on the sending
nodes so the device drop-tail queue (100 packets) matches the Python model.

Per run it writes one CSV row with
`in_order_delivery_percent`, `duplicate_percent`, `handoff_duplicate_percent`,
`transition_gap_6s_ms`, `transition_gap_12s_ms`, `reorder_stall_p95_ms`,
`reorder_stall_max_ms`, `mean_delivery_delay_ms` and `late_drop_percent`.
`rfmp/rt1_mapping.json` maps these names for `tools/validation_io.py`.

Print the headline numbers of one run with:

```bash
$NS3_DIR/build/scratch/ns3.49-rfmp-role-transition-default --seed=1 --out=/tmp/rt1.csv --append=0
```

## M6: transmission-energy (wire-byte) cross-validation

`m6-energy-transition.cc` re-derives the deterministic wire-byte arithmetic of
the SimPy layering codec (`simulation/layering/`) in C++ with real zlib, so its
`Wire_Bytes_Total` column can be compared seed-by-seed against
`results/m6/m6_exp2_raw.csv` (M6 experiment 2 / H10). It is the ns-3 half of
the cross-validation reported in
[`results/m6/ns3_cross_validation.md`](../../results/m6/ns3_cross_validation.md).

```bash
NS3_DIR=~/ns-3-dev SEEDS=30 ./run-m6.sh
```

The program links zlib, so it is built from a scratch subdirectory
(`scratch/m6-energy/CMakeLists.txt`) rather than the top-level `create_scratch`.
Two things to know before comparing numbers:

1. **Python 3.14 seeds `random.Random(int)` with `init_by_array([seed], 1)`**,
   not the classic `init_genrand(seed)` that `std::mt19937` uses. The program
   re-implements that seeding so the payload bytes match Python exactly.
2. **The compressible phases depend on the zlib implementation.** Python on
   Windows bundles zlib-ng 1.3.1 (a better compressor); this build links stock
   zlib 1.3.1. The static stack (which never compresses compressible data)
   matches exactly (4650 B for every seed), while the optimal stack's mean
   differs by ~2 % purely because of the zlib-implementation difference. The
   EROI verdict (H10 refuted, ~3·10⁻⁶) is unchanged.

The four M6 energy terms are only partly ns-3-measurable: `E_tx` is reproduced
here; `E_cpu`, `E_churn` and `E_llm` are stipulated constants (see
`simulation/energy.py`) with no packet-level counterpart, and are applied, not
measured.
