# CRMR union--find scaling audit

**Post-hoc CPU measurement (wall time × stipulated 15 W), not hardware power.**

Base input: an actual 150-flow phase-active cloud from seed 2030 flapping,
selected at median theta; theta=1.1930, radius=1.35.
Larger clouds sample that cloud with replacement and add 0.5% per-dimension
standard-deviation Gaussian jitter, fixed by NumPy RNG seed `2030+N`.

| flows N | H0 median ms | H0 mean ms | per-flow mean ms | ratio H0/per-flow | H0 J/run flapping calls | dense pairwise MiB |
|---:|---:|---:|---:|---:|---:|---:|
| 150 | 0.414 | 0.417 | 0.00309 | 135.1× | 0.1130 | 0.88 |
| 500 | 4.129 | 4.324 | 0.00479 | 903.2× | 1.1718 | 9.78 |
| 1500 | 52.733 | 53.134 | 0.01678 | 3166.0× | 14.3997 | 87.98 |
| 5000 | 634.910 | 636.018 | 0.02348 | 27090.3× | 172.3640 | 977.52 |

Log--log fit: H0 exponent **2.108**; per-flow
threshold exponent 0.629 (the smaller value is
NumPy constant overhead, not sublinear asymptotics). At N=5000 the actual
H0 call is hundreds of milliseconds and allocates at least ~1 GiB of dense
pairwise arrays, while the O(N) per-flow threshold is tens of microseconds.

The per-flow baseline is cheaper at every tested N; the ratio at N=150 is
135.1×. Anchoring an H0 quadratic cost
and an O(N) threshold at N=150 gives an extrapolated crossover at
N≈1.11, below the measured
range. This is an order-of-magnitude extrapolation, not a recommended tiny-N
operating point. There is no positive break-even inside the tested 150--5000
range.

Caveat: the per-flow baseline is only the vectorised local-anomaly threshold,
not a stateful per-flow isolation implementation; the result bounds the
routing-classification cost. Both are Python/NumPy, and neither is a hardware
network measurement. Energy is the same stipulated 15 W conversion as the
paper and uses the published call rates (13.633 sustained, 18.067 flapping).

![Union-find scaling](union_find_scaling.png)
