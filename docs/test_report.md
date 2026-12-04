# Testing and benchmarking report

CS6524 Assignment 02 — Real-valued genetic algorithm

The shrinking-step GA beat both baselines on every paired seed. Shrinking gave lower scores in nine of ten ablations. The 30-dimensional Rastrigin ablation was inconclusive. Compared with 10%, a 5% starting step helped on Sphere, Ackley and Griewank and hurt on Rastrigin.

## 1. Literature and choice of problems

Yao et al. tested classical and fast evolutionary programming (EP) on 23 problems. Classical EP uses Gaussian steps. Fast EP uses Cauchy steps, which make large jumps more likely. Their results motivated our mutation-scale experiment. Our GA follows a fixed schedule based on calls used. Eiben et al. call this **deterministic parameter control**. [Yao et al., §§II–III, V and Tables II–III](https://www.cse.unr.edu/~sushil/class/gas/papers/EPMadeFaster.pdf#page=2) · [Eiben et al., §IV](https://www.macs.hw.ac.uk/~dwcorne/Teaching/param.pdf)

Jamil and Yang helped us choose varied problems. Their Sphere uses `[0, 10]`. We used Yao’s formulas and bounds at both dimensions, including `[-100, 100]` for Sphere. [Jamil and Yang, §3](https://arxiv.org/abs/1308.4008) · [Yao et al., Table I, p. 85](https://www.cse.unr.edu/~sushil/class/gas/papers/EPMadeFaster.pdf#page=4) · [Benchmark implementation](../benchmarks/functions.py)

| Problem | Yao row | Bounds per coordinate | What it probes |
|---|---|---|---|
| Sphere | f1 | −100 to 100 | A smooth, separable bowl. Each coordinate can improve independently. |
| Rosenbrock | f5 | −30 to 30 | A narrow curved valley. Progress depends on coordinating neighbouring variables. |
| Rastrigin | f9 | −5.12 to 5.12 | A separable landscape with many repeated local minima. |
| Ackley | f10 | −32 to 32 | A broad outer region and a rippled basin around the optimum. |
| Griewank | f11 | −600 to 600 | A quadratic trend with coupled oscillations from a product of cosines. |

The five problems test different search difficulties. All have a minimum of zero. We check the implementations at the minimisers, which are all ones for Rosenbrock and all zeros for the other four.

## 2. Experiment design and metrics

The GA scores 100 initial candidates and reuses two elite scores. Each coordinate mutates with probability 0.05. The Gaussian scale shrinks from a nominal 10% towards 0.01% of the range. The fixed-step GA stays at 10%. Random search samples uniformly. Hill climbing accepts improvements from Gaussian proposals at a fixed 10% scale. That coarse step can limit fine-tuning. [GA settings](../ga/settings.py)

| Study | Configurations | Seeds per configuration | Objective calls per run | Total runs |
|---|---|---|---|---|
| Main | Five problems at 10 and 30 dimensions. Shrinking-step GA, fixed-step GA, hill climber and random search. | 0–29 | 100,000 at 10 dimensions and 300,000 at 30 | 1,200 |
| Published comparison | Five problems at 30 dimensions. The same four local methods were run, with the shrinking-step GA used for the published comparison below. | 0–29 | Function-specific caps in Section 5 | 600 |
| Starting-step sensitivity | Five problems at 10 dimensions. Three starting steps with the same 0.01% final scale. | 30–59 | 20,000 | 450 |

All saved runs used their full caps. The Yao and sensitivity studies disabled early stopping. [Experiment runner](../experiments/runner.py) · [Sensitivity runner](../experiments/sensitivity.py)

| Metric | How it was calculated and what it means |
|---|---|
| Final best fitness | Lowest score seen in one run (`best_fitness`). Lower is better. |
| Best, worst, mean, median and sample SD | Calculated from 30 final scores per setting. Sample SD uses a denominator of 29. |
| Convergence | At shared call counts, take the median of each run’s latest best. Shading spans the 25th to 75th percentiles. The GA logs fitness after each generation. |
| Success rate and evaluations-to-target | Divide the number of runs ending below `1e-8` by the total. All 2,250 runs missed, so evaluations-to-target is blank. |

Objective calls give the methods a common budget, as in COCO. Final scores show progress when no run reaches the target. [Hansen et al., §§2 and 4](https://arxiv.org/abs/1605.03560)

### Statistical comparisons

We paired runs by seed because they share starting points. Two-sided exact sign tests count wins and losses against the baselines. Two-sided Wilcoxon signed-rank tests also rank the size of paired differences in the ablation and sensitivity studies. We applied Holm separately to the 20 baseline, ten ablation and ten sensitivity tests. We compared the adjusted p-values with 0.05. [Derrac et al., §§3 and 5](https://sci2s.ugr.es/sites/default/files/ficherosPublicaciones/1374_2011-Derrac-SWEVO.pdf) · [Analysis code](../analysis/paired.py) · [Main paired results](../results/main/paired.csv)

## 3. Main benchmark and ablation results

| Function | Dimensions | Shrinking-step GA | Fixed-step GA | Hill climber | Random search |
|---|---:|---:|---:|---:|---:|
| Sphere | 10 | 0.000611 | 0.0152 | 220 | 3,130 |
| Sphere | 30 | 0.0597 | 7.71 | 3,830 | 35,600 |
| Rosenbrock | 10 | 5.81 | 13.1 | 7,320 | 978,000 |
| Rosenbrock | 30 | 81.3 | 395 | 910,000 | 72,100,000 |
| Rastrigin | 10 | 0.000267 | 0.00472 | 31.3 | 58.1 |
| Rastrigin | 30 | 3.02 | 3.56 | 229 | 313 |
| Ackley | 10 | 0.00845 | 0.0525 | 7.08 | 15.2 |
| Ackley | 30 | 0.0618 | 1.45 | 12.1 | 19.3 |
| Griewank | 10 | 0.0547 | 0.0897 | 2.96 | 29.2 |
| Griewank | 30 | 0.150 | 1.06 | 35.5 | 322 |

The table gives median scores over 30 runs for each of the 40 configurations. The shrinking-step GA won all 30 pairs in each of the 20 baseline comparisons (adjusted `p = 3.73 × 10⁻⁸`). Shrinking significantly improved scores in nine of ten ablations. [Raw runs](../results/main/runs.csv) · [Full summary](../results/main/summary.csv) · [Paired results](../results/main/paired.csv)

![Thirty-dimensional Sphere convergence. The shrinking-step GA pulls away late while the two baselines remain at higher fitness.](../results/main/figures/convergence_sphere_d30.png)

![Thirty-dimensional Rastrigin convergence. The two GA curves are closer together and their middle ranges overlap.](../results/main/figures/convergence_rastrigin_d30.png)

At 30 dimensions, shrinking won all 30 Sphere pairs. It won 17 of 30 Rastrigin pairs (adjusted `p = 0.309`), an inconclusive result. The GA scored higher on all five functions at 30 dimensions, even with three times the calls.

Other convergence plots · [Sphere 10D](../results/main/figures/convergence_sphere_d10.png) · [Rosenbrock 10D](../results/main/figures/convergence_rosenbrock_d10.png) · [Rosenbrock 30D](../results/main/figures/convergence_rosenbrock_d30.png) · [Rastrigin 10D](../results/main/figures/convergence_rastrigin_d10.png) · [Ackley 10D](../results/main/figures/convergence_ackley_d10.png) · [Ackley 30D](../results/main/figures/convergence_ackley_d30.png) · [Griewank 10D](../results/main/figures/convergence_griewank_d10.png) · [Griewank 30D](../results/main/figures/convergence_griewank_d30.png)

## 4. Sensitivity to the starting mutation step

The original sweep used Sphere, Rosenbrock and Rastrigin. The extension adds Ackley and Griewank with the same seeds, call budget and step sizes. The adjusted p-values below use the full family of ten comparisons.

| Function | Median at 5% | Median at 10% | Median at 20% | Adjusted p for 5% vs 10% | Adjusted p for 20% vs 10% |
|---|---:|---:|---:|---:|---:|
| Sphere | 0.0223 | 0.0778 | 0.214 | 4.84 × 10⁻⁶ | 1.86 × 10⁻⁸ |
| Rosenbrock | 14.5 | 15.4 | 28.7 | 0.897 | 0.897 |
| Rastrigin | 3.99 | 0.0513 | 0.113 | 5.03 × 10⁻⁸ | 0.897 |
| Ackley | 0.0530 | 0.103 | 0.270 | 1.66 × 10⁻⁵ | 2.09 × 10⁻⁷ |
| Griewank | 0.190 | 0.250 | 0.426 | 0.00399 | 0.00746 |

- **Sphere.** The 5% step had the best median and beat 10% in 26 of 30 pairs. The 20% step lost all 30 pairs against 10%. [Protocol](../experiments/sensitivity.py)
- **Rosenbrock.** The 5% step had a slightly better median than 10%. Its worst score was higher (2,339 versus 90.9). Both comparisons were inconclusive. [Full summary](../results/sensitivity/summary.csv)
- **Rastrigin.** The 5% step had the worst median and lost 29 of 30 pairs against 10%. The 20% step had a lower mean than 10% (0.142 versus 0.498). Their paired comparison was inconclusive. [Raw runs](../results/sensitivity/runs.csv) · [Paired sensitivity results](../results/sensitivity/paired.csv)
- **Ackley.** The 5% step beat 10% in 26 of 30 pairs. The 20% step lost 28 of 30 pairs against 10%.
- **Griewank.** The 5% step beat 10% in 22 of 30 pairs. The 20% step lost 22 of 30 pairs against 10%.

Both comparisons on Ackley and Griewank showed a difference after Holm adjustment. A 5% start helped on three landscapes and hurt on Rastrigin under this budget.

## 5. Comparison with published results

We matched the objectives, initialisation bounds, 30 dimensions and call caps. Yao’s budget is `100 + 100 × generations`. Sphere’s 1,500 generations give **150,100** calls. [Yao et al., §II steps 1–7, §V-A and Tables I–III](https://www.cse.unr.edu/~sushil/class/gas/papers/EPMadeFaster.pdf#page=2)

| Benchmark and published row | Calls | Our GA mean ± SD | Fast EP mean ± SD | Classical EP mean ± SD |
|---|---:|---:|---:|---:|
| Sphere, Table II f1 | 150,100 | 0.239 ± 0.0428 | 0.00057 ± 0.00013 | 0.00022 ± 0.00059 |
| Rosenbrock, Table II f5 | 2,000,100 | 65.3 ± 28.1 | 5.06 ± 5.87 | 6.17 ± 13.61 |
| Rastrigin, Table III f9 | 500,100 | 1.07 ± 0.824 | 0.046 ± 0.012 | 89.0 ± 23.1 |
| Ackley, Table III f10 | 150,100 | 0.140 ± 0.0167 | 0.018 ± 0.0021 | 9.2 ± 2.8 |
| Griewank, Table III f11 | 200,100 | 0.251 ± 0.0610 | 0.016 ± 0.022 | 0.086 ± 0.12 |

The table compares mean best scores and SDs from 30 local runs and 50 published runs. Fast EP had a lower mean on all five problems. The GA had a lower mean than classical EP on Rastrigin and Ackley. [Local published-budget runs](../results/yao/runs.csv) · [All local summary statistics](../results/yao/summary.csv)

The methods differ in mutation and survivor selection. Fast EP uses Cauchy mutations, which make long jumps more likely and may help find a better basin on multimodal functions. Our GA clips offspring to the stated intervals. The paper specifies initialisation ranges and leaves offspring clipping unspecified. Its tables report the best score in the last generation, while our runner records the best score seen over the whole run. The published aggregates support a descriptive comparison, and equal call counts control scoring effort while wall time can vary. [Yao et al., pp. 83–88](https://www.cse.unr.edu/~sushil/class/gas/papers/EPMadeFaster.pdf#page=2)

## 6. Correctness checks and reproduction

All **59 automated tests** passed. The audit verified the 30 seeds per setting and the call counts. Fresh summaries matched the saved summaries. [Test suite](../tests)

Follow the [README installation instructions](../README.md#install-and-test), then run these commands from the repository root in PowerShell.

```powershell
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m experiments.runner --suite main --workers 4 --out .venv/reproduced/main
.\.venv\Scripts\python.exe -m experiments.runner --suite yao --workers 4 --out .venv/reproduced/yao
.\.venv\Scripts\python.exe -m analysis.report --suite main --results .venv/reproduced
.\.venv\Scripts\python.exe -m analysis.report --suite yao --results .venv/reproduced
.\.venv\Scripts\python.exe -m experiments.sensitivity --workers 4 --out .venv/reproduced/sensitivity
.\.venv\Scripts\python.exe -m analysis.paired --suite main --results .venv/reproduced
.\.venv\Scripts\python.exe -m analysis.paired --suite sensitivity --results .venv/reproduced
```

The runners regenerate histories for the plots. Omit `--results .venv/reproduced` to reproduce the paired tests from the saved CSVs. The sensitivity study and paired analysis used Python 3.14.2, NumPy 2.5.5, SciPy 1.18.1, pandas 3.1.2 and matplotlib 3.11.2.

## References

1. X. Yao, Y. Liu and G. Lin (1999). “Evolutionary Programming Made Faster.” *IEEE Transactions on Evolutionary Computation*, 3(2), 82–102. [DOI](https://doi.org/10.1109/4235.771163)
2. Á. E. Eiben, R. Hinterding and Z. Michalewicz (1999). “Parameter Control in Evolutionary Algorithms.” *IEEE Transactions on Evolutionary Computation*, 3(2), 124–141. [DOI](https://doi.org/10.1109/4235.771166)
3. M. Jamil and X.-S. Yang (2013). “A Literature Survey of Benchmark Functions for Global Optimisation Problems.” *International Journal of Mathematical Modelling and Numerical Optimisation*, 4(2), 150–194. [DOI](https://doi.org/10.1504/IJMMNO.2013.055204)
4. N. Hansen, A. Auger, D. Brockhoff, D. Tušar and T. Tušar (2016). “COCO: Performance Assessment.” *arXiv:1605.03560*. [Paper](https://arxiv.org/abs/1605.03560)
5. J. Derrac, S. García, D. Molina and F. Herrera (2011). “A Practical Tutorial on the Use of Nonparametric Statistical Tests as a Methodology for Comparing Evolutionary and Swarm Intelligence Algorithms.” *Swarm and Evolutionary Computation*, 1(1), 3–18. [Paper](https://sci2s.ugr.es/sites/default/files/ficherosPublicaciones/1374_2011-Derrac-SWEVO.pdf)
