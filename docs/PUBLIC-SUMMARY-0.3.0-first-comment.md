# First comment — verification packet (0.3.0 working draft)

This is the first-comment draft for the three-paper release summary. The post makes the claims; this comment supplies the checks. It is intentionally separate from the post.

**Artifact snapshot:** [`db9c359e0bb5735a33786299699c78d28c43422c`](https://github.com/mixic/7g-backhaul-simulation/tree/db9c359e0bb5735a33786299699c78d28c43422c). The three PDF links in the post all point to that commit.

## Read the three PDFs

- **Paper A —** [When Do Protocol Layers Commute? A Pre-Registered, Cross-Fidelity Study of Encapsulation Ordering](https://github.com/mixic/7g-backhaul-simulation/blob/db9c359e0bb5735a33786299699c78d28c43422c/docs/paper-layering-testbed.pdf)

- **Paper B —** [Why Fair-Queueing Beats the Fick Principle](https://github.com/mixic/7g-backhaul-simulation/blob/db9c359e0bb5735a33786299699c78d28c43422c/docs/paper-bio-control-limits.pdf)

- **Paper C —** [Complex-Rotation Manifold Routing](https://github.com/mixic/7g-backhaul-simulation/blob/db9c359e0bb5735a33786299699c78d28c43422c/docs/paper-crmr.pdf)

These are the only PDFs summarized in the post. The [7G backhaul vision paper](https://github.com/mixic/7g-backhaul-simulation/blob/db9c359e0bb5735a33786299699c78d28c43422c/docs/7g-backhaul-vision-paper.md), the [common-mode research note](https://github.com/mixic/7g-backhaul-simulation/blob/db9c359e0bb5735a33786299699c78d28c43422c/docs/common-mode-resilience.md) and the [common-mode paper draft](https://github.com/mixic/7g-backhaul-simulation/blob/db9c359e0bb5735a33786299699c78d28c43422c/docs/paper-common-mode.md) are companion drafts, not sections of these three PDFs, and are not covered by this packet.

## SHA-256 manifest

The machine-readable version is the [artifact manifest](https://github.com/mixic/7g-backhaul-simulation/blob/main/docs/PUBLIC-SUMMARY-0.3.0-artifacts.json). The `frozen_protocols` group contains only files whose own status is frozen. The post-hoc CRMR V2 amendment is listed separately and is not a pre-registration. The raw inputs are the primary CSVs and fit file used by the release gate, not every file in the repository.

### PDFs

| Paper | File | SHA-256 | Bytes |
|---|---|---|---:|
| A | `docs/paper-layering-testbed.pdf` | `9254766868726e1f0cfadf05050147896e65e1095ea243e1f68c9bd413c5e1ae` | 341,221 |
| B | `docs/paper-bio-control-limits.pdf` | `480d669b294803df237732ffefef358049785c3e9f8a4bef70217cf8a37b2028` | 329,041 |
| C | `docs/paper-crmr.pdf` | `7e3863206b170e15b5f381a9111295eb8523aa2dacf74e6deee346d6edcaa881` | 662,122 |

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

### Raw inputs

| Paper | File | SHA-256 | Bytes |
|---|---|---|---:|
| A | `validation/layering/results/verdicts.csv` | `e5155cbfbb0ebd26a3b45d7db665c4f767fcb1e2256393ef5bd9810cef8a9494` | 693 |
| A | `validation/real_stack/results/verdicts.csv` | `232237bfaba4a75e6a80233522653ea3a2d8834a11580052ab4da583e994d9b9` | 990 |
| A | `validation/round2/results/verdicts.csv` | `792f965ded433b765c04fb64f1ea8113c7096a5760f8231eaf92a45809c10347` | 1,688 |
| A | `validation/round3/results/verdicts.csv` | `525ab97c9377a60c54c02838905bc79177d3cfa1cd59e18b70d7adf44b67acc9` | 383 |
| A | `results/native-6.8.0-155-generic/round1/verdicts.csv` | `232237bfaba4a75e6a80233522653ea3a2d8834a11580052ab4da583e994d9b9` | 990 |
| A | `results/native-6.8.0-155-generic/round2/verdicts.csv` | `ffb9ae66fba9f51988f4f64767c533a4091eca4571e221c1f77b5c156c0ab46a` | 1,695 |
| A | `results/native-6.8.0-155-generic/round3/verdicts.csv` | `525ab97c9377a60c54c02838905bc79177d3cfa1cd59e18b70d7adf44b67acc9` | 383 |
| B | `results/m4/final_benchmark_raw.csv` | `731ce442a9477de9d6086d824050a761d88a351887246402ea2f51e94a5d262b` | 13,224 |
| B | `results/m6/m6_exp1_raw.csv` | `8c40f1123042d1b5d656f5ab676854c291b70656ac486487faf9a61afbbd70f3` | 7,867 |
| B | `results/m6/m6_exp2_raw.csv` | `dbee110633a76daa782e5600403124e562aea2524164964afe59cf05d7e63189` | 5,688 |
| B | `results/bio-control-hardening/equivalence.csv` | `bbaee256a39372913fb0c772a7590f31b123709b4369864d7fcbf3484b9aa471` | 1,231 |
| B | `results/bio-control-hardening/dual_actuator_runs.csv` | `138491e21dee0136f4664deb6497714954c54c6a23aaab8001dae634e30615f4` | 10,142 |
| C | `figures/crmr_per_seed.csv` | `80586dd8332bf54e1d07c55410b791f16e17fee9210eec924354ce4e92185589` | 15,224 |
| C | `results/crmr-hardening/baseline_per_seed.csv` | `abdb180ff01b083db6bac8b7e507193c24a6e0c1ec0d8343fbff4b3a97b79bb4` | 33,137 |
| C | `results/crmr-goal3/baseline_per_seed.csv` | `c45fc84c0178670da7bafb7408de83f5264ede5c95b3e2417b988a9f02bf26e7` | 112,577 |
| C | `results/crmr-goal3/manifold_period_per_seed.csv` | `13fac57ad60c1a8a36c9ccbc00f1f7c6e87bdd6425ed975adc15596231a7cd8e` | 16,036 |
| C | `results/crmr-goal3/scaling_fit.json` | `626f93da061d50c29290fd5e0b8dd19e90822800886ea0375a59d3f08f0302bb` | 808 |

## Check it from a clean clone

Run from the checkout of the revision that contains the post. The clone, dependency install, and gate are the whole check:

```sh
git clone https://github.com/mixic/7g-backhaul-simulation.git
cd 7g-backhaul-simulation
python -m pip install -r requirements.txt
python tools/release_gate.py
```

A `RELEASE GATE: PASS` here means the post links exactly the three manifest PDFs at the pinned commit, those PDFs and every manifest input match their listed byte counts and digests, the headline literals appear on all three PDFs and their sources and the summary, and the computed numbers reduce from the committed raw rows. The gate does not fetch the links over the network, rerun the experiments, or validate the companion drafts.

If a digest or number disagrees, the artifact snapshot to cite is `db9c359e0bb5735a33786299699c78d28c43422c`; please open an issue with the failing check and the file path.
