# First comment — verification packet (0.3.0 working draft)

This is the first-comment draft for the three-paper release summary. The post makes the claims; this comment supplies the checks. It is intentionally separate from the post.

**Artifact snapshot:** tag [`trilogy-preflight-0.3.0-r2`](https://github.com/mixic/7g-backhaul-simulation/tree/trilogy-preflight-0.3.0-r2), which resolves to the commit containing this packet. The three PDF links in the post, the prediction files, raw inputs, scripts, and derived tables are all at that revision.

## Read the three PDFs

- **Paper A —** [When Do Protocol Layers Commute? A Pre-Registered, Cross-Fidelity Study of Encapsulation Ordering](https://github.com/mixic/7g-backhaul-simulation/blob/trilogy-preflight-0.3.0-r2/docs/paper-layering-testbed.pdf)

- **Paper B —** [Why Fair-Queueing Beats the Fick Principle](https://github.com/mixic/7g-backhaul-simulation/blob/trilogy-preflight-0.3.0-r2/docs/paper-bio-control-limits.pdf)

- **Paper C —** [Complex-Rotation Manifold Routing](https://github.com/mixic/7g-backhaul-simulation/blob/trilogy-preflight-0.3.0-r2/docs/paper-crmr.pdf)

The [7G backhaul vision paper](https://github.com/mixic/7g-backhaul-simulation/blob/trilogy-preflight-0.3.0-r2/docs/7g-backhaul-vision-paper.md), [common-mode research note](https://github.com/mixic/7g-backhaul-simulation/blob/trilogy-preflight-0.3.0-r2/docs/common-mode-resilience.md) and [common-mode paper draft](https://github.com/mixic/7g-backhaul-simulation/blob/trilogy-preflight-0.3.0-r2/docs/paper-common-mode.md) are separate companion drafts, not sections of these three PDFs, and are not covered by this packet. The vision paper's §10.1 controlled re-evaluation and 6.5-point FIFO calibration are not trilogy results; its §§16–18 are gated, fail-closed overlay experiments. The circulated common-mode excerpt is truncated mid-§3.3 and reports a descriptive 14-of-15 shared-control-plane coding from the separate 15-incident corpus; it is not a trilogy result.

## Claim-to-artifact map

| Claim | Check |

|---|---|

| Paper A: **34 of 36** scored predictions; Brier **0.0833** and **0.0542**; P5/P16d refuted | `python tools/make_paper_tables.py --check --stdout`; observation, verdict and calibration rows in the manifest; generated table `docs/paper-tables/tables.md` |

| Paper A: P10 WireGuard-order difference **−4 or +12 B**; P8a AH-through-NAT **0 %** with **100 %** no-NAT control | `validation/real_stack/results/observations.csv` (20 runs per case), rechecked by the table generator; full-protocol commands below |

| Paper A: kernel scope | Original WSL2 kernel series, veth links and nftables; native Linux 6.8.0-155-generic replication subject to the recorded compatibility addenda; no physical NIC, IPv6 or second NAT |

| Paper B: **86.48 %** vs **84.65 %**, mean difference **−1.83 pp**, paired **p = 0.527** | `results/m4/final_benchmark_raw.csv`; `results/bio-control-hardening/equivalence.csv`; `tools/release_gate.py` recomputes the means and reads the paired row |

| Paper B: 95 % interval **−7.68 to +4.02 pp**, TOST at ±2 pp **p = 0.476**, smallest passing margin **6.69 pp**; burst-speed p = 0.891 | `equivalence.csv`; all p-values and TOST margins are **unadjusted nominal**, with no FDR/Holm/Bonferroni correction |

| Paper B: OEF + 4-D goodput **48.23 %** and **175.1** pre-attack false-positive edits; factorial interaction **−32.64 pp** (95 % CI −37.90 to −27.38) and **+175.1** edits (95 % CI 164.2 to 186.0) | `results/m4/final_benchmark_raw.csv`, `dual_actuator_runs.csv`, `factorial_interaction.csv`; the 2×2 baseline is the 1-D limiter |

| Paper B: static energy verdict is accounting-dependent | With setup excluded and state priced zero, all-arm `E_churn` break-even is **0.243 J/edit** (21× below the 5 J stipulation), not 0.186; OEF is the nearest arm. A state/memory price above **0.937 J** per installed entry erases the runtime advantage. Charging static setup once gives **1,989 J** vs **1,119 J** for OEF at 5 J/edit; setup amortises after **5.33 runs** |

| Paper C: **97.24 %** sustained CDR vs **99.68 %** for DDMR; theoretical peak **1.00 → 0.157** | `figures/crmr_per_seed.csv`; recomputed by `tools/release_gate.py` |

| Paper C: Goal-3 linear ramp **98.95/96.55** and scalar EMA **98.53/94.66** CDR; CRMR **97.24/86.79**; realized peaks **0.188/0.193**; **0.002 J** vs **0.11–0.14 J** modeled CPU | `results/crmr-goal3/baseline_per_seed.csv`, `manifold_period_per_seed.csv`, `scaling_fit.json` |

| Paper C: union–find preserves H0 partitions and cuts **partitioner-kernel** runtime energy **33×** (**3.30 → 0.10 J** sustained; **4.33 → 0.13 J** flapping) | `figures/crmr_v2_energy_per_cloud.csv`, `crmr_v2_partition_per_seed.csv`, `energy_33x_check.csv`; end-to-end modeled CPU including scalar update is 0.11–0.14 J, not 0.10 J |

### Paper B `E_churn` band (setup excluded; state priced zero)

| `E_churn` (J/edit) | Static (J) | OEF (J) | 4-D MKB (J) | EWMA (J) | Static cheapest? |
|---:|---:|---:|---:|---:|---|
| 0.000 | 918.2 | 907.9 | 909.3 | 908.5 | no |
| 0.186 | 918.2 | 915.8 | 918.2 | 918.1 | no |
| 0.240 | 918.2 | 918.0 | 920.8 | 920.9 | no |
| 0.250 | 918.2 | 918.5 | 921.3 | 921.4 | yes |
| 0.500 | 918.2 | 929.0 | 933.3 | 934.3 | yes |
| 1.000 | 918.2 | 950.1 | 957.2 | 960.0 | yes |
| 5.000 | 918.2 | 1,118.9 | 1,149.0 | 1,166.2 | yes |
| 10.000 | 918.2 | 1,329.9 | 1,388.6 | 1,423.8 | yes |
| 20.000 | 918.2 | 1,751.9 | 1,868.0 | 1,939.2 | yes |

The all-arm crossover is 0.2433 J/edit; the 0.186 J/edit point is the threshold
against the 4-D arm alone, not against all arms.

### Paper B state/memory-price band (setup excluded; OEF at 5 J/edit)

| Price per installed entry (J) | Static total (J) | OEF total (J) | Static cheaper? |
|---:|---:|---:|---|
| 0.000 | 918.2 | 1,118.9 | yes |
| 0.250 | 971.7 | 1,118.9 | yes |
| 0.500 | 1,025.3 | 1,118.9 | yes |
| 0.750 | 1,078.8 | 1,118.9 | yes |
| 0.937 | 1,118.8 | 1,118.9 | yes (tie) |
| 1.000 | 1,132.3 | 1,118.9 | no |
| 1.250 | 1,185.9 | 1,118.9 | no |
| 5.000 | 1,989.0 | 1,118.9 | no |

The static arm installs 214.2 entries on average. Charging the 1,071 J setup
once to the same run gives 1,989.0 J total; at 5 J/edit the setup-inclusive
all-arm crossover is 25.6 J/edit and setup amortises after 5.33 runs.

## SHA-256 manifest

The machine-readable version is the [artifact manifest](https://github.com/mixic/7g-backhaul-simulation/blob/trilogy-preflight-0.3.0-r2/docs/PUBLIC-SUMMARY-0.3.0-artifacts.json). `frozen_protocols` contains only files whose own status is frozen; the post-hoc CRMR amendment is separate. Raw inputs are the per-seed/per-run observations, calibration files, summary inputs, and pre-flight bands used by the gate, not every file in the repository.

### PDFs

| Paper | File | SHA-256 | Bytes |
|---|---|---|---:|
| A | `docs/paper-layering-testbed.pdf` | `b8a125d33805a0b2d7112bc4d4323f1b0794fa6ffe5c12497536a43f248a25ee` | 339,859 |
| B | `docs/paper-bio-control-limits.pdf` | `2cc47ab63c13dbce0761b2b44414065575d1115e1a844ddfc8674b6c92b66cf9` | 333,510 |
| C | `docs/paper-crmr.pdf` | `d074e29822959633e29f025ddbb37c9092983e1e33189e6ab315b771c976370a` | 742,115 |

### Frozen prediction files

| Paper | File | SHA-256 | Bytes |
|---|---|---|---:|
| A | `docs/layering-predictions.md` | `895e8cbdff95d95cd7e5a966924ea401533c2420a289cb58810e335294522d68` | 15,296 |
| A | `docs/layering-real-stack-predictions.md` | `acc694f3477a9e4ccbb123ebfedb768e889fbb5251afc7782adb0853d5c3b27a` | 15,199 |
| A | `docs/layering-real-stack-predictions-round2.md` | `8c5f120af9c77a1ae2269601eb83c69376f99390325f5e4c3fb5fc4a142961d0` | 16,377 |
| A | `docs/layering-real-stack-predictions-round3.md` | `7d47f6c4529b8786996940323e2f12b208c78265cdddb63fa379fc88093c36ad` | 6,702 |
| B | `docs/surgical-predictions.md` | `aa13b5c92f63abc79d48810fddf8affdf998825b81c57db3f886243d2b5f0cc6` | 7,031 |
| B | `docs/oef-mkb.md` | `a334d13c21017df02dbbd2f4b65655bb371b168ed7dcd892ee9266eaf6cc50c6` | 3,140 |
| C | `docs/crmr-predictions.md` | `4678aaf4de824a1db62d97d3d8dd02b1b4081edf69e6c4302af6c1b91a4461b6` | 3,891 |

### Post-hoc amendment (not a pre-registration)

| Paper | File | SHA-256 | Bytes |
|---|---|---|---:|
| C | `docs/crmr-v2-amendment.md` | `44a64305ac4fb913b4d33081486a3b5141a8f82bef2fcf7e412fa70d30c9bee7` | 12,566 |

### Raw inputs and observations

| Paper | File | SHA-256 | Bytes |
|---|---|---|---:|
| A | `validation/layering/results/verdicts.csv` | `e5155cbfbb0ebd26a3b45d7db665c4f767fcb1e2256393ef5bd9810cef8a9494` | 693 |
| A | `validation/layering/results/model_observations.csv` | `942785bf66dd5343d2f3ba771e61ffe464863968d073fa2866a67b0d36acb6dd` | 2,465,128 |
| A | `validation/layering/results/simpy_observations.csv` | `963d266994e455d3a433c07836ac58fb9c179bd59f97450821771cdb2aa7a948` | 2,429,632 |
| A | `validation/layering/results/linux_observations.csv` | `68f9501792c24f86f0aa202176d3c5d6db4e0cba7c3e3ce8ef3f23eea207715c` | 83,175 |
| A | `validation/real_stack/results/verdicts.csv` | `232237bfaba4a75e6a80233522653ea3a2d8834a11580052ab4da583e994d9b9` | 990 |
| A | `validation/real_stack/results/observations.csv` | `ace48af9ebc1a11287b10d996483e005ce8d93e9b84f07e271e7d31aa7f52180` | 279,696 |
| A | `validation/real_stack/results/environment.txt` | `3b8091ec2847bdf9e35b0e15a873f3526a566002a4a60036df1ae9a2c86b2648` | 528 |
| A | `validation/round2/results/verdicts.csv` | `792f965ded433b765c04fb64f1ea8113c7096a5760f8231eaf92a45809c10347` | 1,688 |
| A | `validation/round2/results/observations.csv` | `94c7e1473adc9679853011531f4f297d6b867198d463bd7c74ea7f363d9a5893` | 364,203 |
| A | `validation/round2/results/calibration.md` | `8abf0bdb998e1f4ff7cd2d0c82806766c2283be62bfe149b45ff8b4ed253fb28` | 600 |
| A | `validation/round3/results/verdicts.csv` | `525ab97c9377a60c54c02838905bc79177d3cfa1cd59e18b70d7adf44b67acc9` | 383 |
| A | `validation/round3/results/observations.csv` | `dd14e58e3d6d5cbfddbd483976162a9eeb88f3ba39b280fb47251647dce9cab4` | 90,696 |
| A | `validation/round3/results/calibration.md` | `6fc09957f5fe0e67c6efa18ea768cc8638291ca96d5add8df58f6aa71c1468f4` | 239 |
| A | `results/native-6.8.0-155-generic/round1/verdicts.csv` | `232237bfaba4a75e6a80233522653ea3a2d8834a11580052ab4da583e994d9b9` | 990 |
| A | `results/native-6.8.0-155-generic/round1/observations.csv` | `ace48af9ebc1a11287b10d996483e005ce8d93e9b84f07e271e7d31aa7f52180` | 279,696 |
| A | `results/native-6.8.0-155-generic/round2/verdicts.csv` | `ffb9ae66fba9f51988f4f64767c533a4091eca4571e221c1f77b5c156c0ab46a` | 1,695 |
| A | `results/native-6.8.0-155-generic/round2/observations.csv` | `2d3067a8708695b2452dff717da23ee47f90b6dd8cfedebdf19434584029fd49` | 364,201 |
| A | `results/native-6.8.0-155-generic/round2/environment.txt` | `800df1aa8bf9b07a5f4507c09d0ad7269e224c686248eb3be3720b821314b224` | 707 |
| A | `results/native-6.8.0-155-generic/round3/verdicts.csv` | `525ab97c9377a60c54c02838905bc79177d3cfa1cd59e18b70d7adf44b67acc9` | 383 |
| A | `results/native-6.8.0-155-generic/round3/observations.csv` | `867d988cc0ae205e6ba070a77a6ff6c480f441ad246bf8344073b309ee3bfb91` | 90,696 |
| A | `results/native-6.8.0-155-generic/round_p1p7/verdicts.csv` | `f430f6b11b3a6efe468866c99523888c1fa67faf18bbd54986f15d417fe50c04` | 693 |
| A | `results/native-6.8.0-155-generic/round_p1p7/observations.csv` | `20e6e6d537f02137f55e178de732d1b6d3649bad4ad3b55d0b730709845bfd8a` | 83,173 |
| B | `results/m4/final_benchmark_raw.csv` | `731ce442a9477de9d6086d824050a761d88a351887246402ea2f51e94a5d262b` | 13,224 |
| B | `results/m6/m6_exp1_raw.csv` | `8c40f1123042d1b5d656f5ab676854c291b70656ac486487faf9a61afbbd70f3` | 7,867 |
| B | `results/m6/m6_exp2_raw.csv` | `dbee110633a76daa782e5600403124e562aea2524164964afe59cf05d7e63189` | 5,688 |
| B | `results/bio-control-hardening/equivalence.csv` | `bbaee256a39372913fb0c772a7590f31b123709b4369864d7fcbf3484b9aa471` | 1,231 |
| B | `results/bio-control-hardening/dual_actuator_runs.csv` | `138491e21dee0136f4664deb6497714954c54c6a23aaab8001dae634e30615f4` | 10,142 |
| B | `results/bio-control-hardening/factorial_interaction.csv` | `c12774c741df623e507f29fb0eb2a55d91234c12abdb1bfa98077cc1b0bf7f29` | 768 |
| B | `results/bio-control-hardening/energy_churn_sensitivity.csv` | `ae8e135f838dd04c0a083f833019b229be6bfbc8200cb259e6402825fe1305f5` | 1,087 |
| B | `results/bio-control-hardening/energy_state_sensitivity.csv` | `2fc6df80d6c3a583f61f1c340ba3a6435e0cc1122b40349e0d5b32196c0889c3` | 589 |
| B | `results/bio-control-hardening/energy_break_even_summary.csv` | `12774197e6ddc2584dd7015ba0be30497f2518a1c566c70339a1d94dfd44ccea` | 679 |
| C | `figures/crmr_per_seed.csv` | `80586dd8332bf54e1d07c55410b791f16e17fee9210eec924354ce4e92185589` | 15,224 |
| C | `figures/crmr_v2_energy_summary.csv` | `30bd59530a3a602381a589eefdeb15d35755e0d7ad99d24702fbabe25afeefd8` | 830 |
| C | `figures/crmr_v2_energy_per_cloud.csv` | `ad4ac46a72a4409ebc01f8cb2b422f8e13df886479044359fa5071f0d2bf0ffb` | 33,112 |
| C | `figures/crmr_v2_partition_per_seed.csv` | `4ed977af34c4c6c0e08fbe743b718c7e65720386a14380833974c180b2454817` | 21,127 |
| C | `figures/crmr_v2_partition_summary.csv` | `0dbbf2926dcecaa70f954cfd4c98331939fb66ab14d664fc834623fb57849aca` | 864 |
| C | `results/crmr-hardening/baseline_per_seed.csv` | `abdb180ff01b083db6bac8b7e507193c24a6e0c1ec0d8343fbff4b3a97b79bb4` | 33,137 |
| C | `results/crmr-goal3/baseline_per_seed.csv` | `c45fc84c0178670da7bafb7408de83f5264ede5c95b3e2417b988a9f02bf26e7` | 112,577 |
| C | `results/crmr-goal3/manifold_period_per_seed.csv` | `13fac57ad60c1a8a36c9ccbc00f1f7c6e87bdd6425ed975adc15596231a7cd8e` | 16,036 |
| C | `results/crmr-goal3/scaling_fit.json` | `626f93da061d50c29290fd5e0b8dd19e90822800886ea0375a59d3f08f0302bb` | 808 |
| C | `results/crmr-goal3/energy_33x_check.csv` | `e9b6660b44c24c60a2a92ca1899d5116b6c67aa36ab892dd9ef1a7d95dec4e75` | 395 |

### Analysis scripts and reproduction guides

| Paper | Role | SHA-256 | Bytes |
|---|---|---|---:|
| — | `tools/make_paper_tables.py` | `30cb218b20313c2c65ac2c3b9d012a8ac57a80057a0c64aa472e77c658b8d6c3` | 42,614 |
| — | `tools/trilogy_preflight.py` | `d7b926b529a6c81cba0d87acc69d1bf6ef626679700117b371ccb2a2bd3c5057` | 13,387 |
| — | `tools/release_gate.py` | `06976e722bfcbc5ffa13c27ff92c1f0a2851e820700140cf336470f2e0b2b202` | 32,443 |
| — | `validation/real_stack/README.md` | `71529bb099f32431c371c744983928b956caecdf8eb9fb8c748b105456a6737c` | 6,884 |
| — | `results/native-6.8.0-155-generic/README.md` | `ba02eefbb9a8d809643b01fc39830377416536b63cde99d934bd5110eb5b4bac` | 2,565 |
| — | `requirements.txt` | `87452040e14af55a26715a0012358550edc43583398aa96c1b189631266a7333` | 487 |

### Derived tables

| Paper | Role | SHA-256 | Bytes |
|---|---|---|---:|
| — | `docs/paper-tables/tables.md` | `cd59176abc88ff3bf18486c7b63d4f5a4079212f47bcc0a0edee1841d82f87ae` | 11,568 |

## Check it from a clean clone

```sh
git clone https://github.com/mixic/7g-backhaul-simulation.git
cd 7g-backhaul-simulation
git checkout trilogy-preflight-0.3.0-r2
python -m pip install -r requirements.txt
python tools/release_gate.py
python tools/make_paper_tables.py --check --stdout
```

`RELEASE GATE: PASS` means the post links exactly the three manifest PDFs at the pinned revision, those PDFs and every manifest input match their listed byte counts and digests, the headline literals appear on the three PDFs and their sources and the summary, and the computed Paper A/B/C reductions trace to the committed rows. The gate invokes the Paper A table check; the explicit command above repeats it independently. It does not fetch links over the network, rerun the Linux experiments, or validate the companion drafts.

For the Paper A Linux claims, run as root on a Linux/WSL2 kernel: `python3 -m validation.real_stack.run --probe`, then `--dry-run --only P8a`, then `--only P8a` (the frozen protocol is 20 runs per case). The commands, kernel modules and scope are in `validation/real_stack/README.md` at the tag. The WSL2 run used one kernel series, veth links and nftables; the native replication used Linux 6.8.0-155-generic subject to the recorded compatibility addenda.

If a digest or number disagrees, cite tag `trilogy-preflight-0.3.0-r2` and open an issue with the failing check and file path.
