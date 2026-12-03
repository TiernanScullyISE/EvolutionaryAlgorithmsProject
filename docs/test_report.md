# Testing and benchmarking report

CS6524 Assignment 02 — Real-valued genetic algorithm

The GA with a shrinking Gaussian mutation step achieved lower final fitness than both simple baselines on every matched seed in the main study. Shrinking the step also improved final fitness in nine of ten function–dimension comparisons against the fixed-step GA. Thirty-dimensional Rastrigin was the exception, where the difference was inconclusive. The follow-up sensitivity study found that a smaller starting step helped on Sphere and hurt on Rastrigin. All three studies recorded zero hits at the original fitness target of `1e-8`.

## 1. Literature and choice of problems

Yao, Liu and Lin assessed 23 numerical benchmarks using two forms of evolutionary programming (EP). Their classical EP uses Gaussian mutations. Fast EP uses a Cauchy distribution for changes to candidate coordinates, which makes large jumps more likely. Both methods evolve their own mutation scales and select survivors from parents and offspring. Their results illustrate the exploration and fine-tuning trade-off. Classical EP finished with a lower mean on Sphere, while Fast EP finished with a lower mean on the Rastrigin, Ackley and Griewank rows used here. That contrast motivates testing how mutation scale affects our GA. Our schedule follows a fixed rule based on evaluations spent. Eiben, Hinterding and Michalewicz classify this as **deterministic parameter control**. [Yao et al., §§II–III, V and Tables II–III](https://www.cse.unr.edu/~sushil/class/gas/papers/EPMadeFaster.pdf#page=2) · [Eiben et al., §IV](https://www.macs.hw.ac.uk/~dwcorne/Teaching/param.pdf)

Jamil and Yang catalogue functions with different modality, separability and valley structure. We used those properties to choose a varied set and took the actual formulas and bounds from Yao et al., Table I. This matters because a function name can refer to several settings. For example, the survey lists Sphere over `[0, 10]`, while Yao uses `[-100, 100]`. The local implementations use the Yao settings at both dimensions. [Jamil and Yang, §3](https://arxiv.org/abs/1308.4008) · [Yao et al., Table I, p. 85](https://www.cse.unr.edu/~sushil/class/gas/papers/EPMadeFaster.pdf#page=4) · [Benchmark implementation](../benchmarks/functions.py)

| Problem | Yao row | Bounds per coordinate | What it probes |
|---|---|---|---|
| Sphere | f1 | −100 to 100 | A smooth, separable bowl. Each coordinate can improve independently. |
| Rosenbrock | f5 | −30 to 30 | A narrow curved valley. Progress depends on coordinating neighbouring variables. |
| Rastrigin | f9 | −5.12 to 5.12 | A separable landscape with many repeated local minima. |
| Ackley | f10 | −32 to 32 | A broad outer region and a rippled basin around the optimum. |
| Griewank | f11 | −600 to 600 | A quadratic trend with coupled oscillations from a product of cosines. |

All five have a known optimum of zero. The minimising vector is all ones for Rosenbrock and all zeros for the other four. This gives a direct check on each fitness implementation.

## 2. Experiment design and metrics

| Study | Configurations | Seeds per configuration | Objective calls per run | Total runs |
|---|---|---|---|---|
| Main | Five problems at 10 and 30 dimensions. Shrinking-step GA, fixed-step GA, hill climber and random search. | 0–29 | 100,000 at 10 dimensions and 300,000 at 30 | 1,200 |
| Published comparison | Five problems at 30 dimensions. The same four local methods were run, with the shrinking-step GA used for the published comparison below. | 0–29 | Function-specific caps in Section 5 | 600 |
| Starting-step sensitivity | Sphere, Rosenbrock and Rastrigin at 10 dimensions. Three starting step sizes in the shrinking-step GA. | 30–59 | 20,000 | 270 |

The GA starts with 100 individuals, reuses the scores of two elites, and counts each newly evaluated child and each initial candidate against the cap. A coordinate mutates with probability 0.05. The default mutation scale shrinks linearly from a nominal 10% of the coordinate range towards 0.01%. The fixed-step ablation keeps it at 10%. Random search samples independent uniform points. Hill climbing proposes Gaussian moves at a fixed 10% scale in every coordinate and accepts an improvement. Its coarse fixed scale makes it a simple test of local search and can leave it struggling to refine a solution. All saved runs consumed their full caps. Early stopping was disabled explicitly for the published-budget and sensitivity runs. [GA settings](../ga/settings.py) · [Experiment runner](../experiments/runner.py) · [Sensitivity runner](../experiments/sensitivity.py)

| Metric | How it was calculated and what it means |
|---|---|
| Final best fitness | The lowest objective value seen by one run, recorded as `best_fitness` in the run CSV. Lower values are better. Each function has its own objective scale. |
| Best, worst, mean, median and sample SD | Computed across the 30 final best scores within a configuration. Best and worst are the smallest and largest. Mean and median describe the centre. Sample SD measures spread around the mean and uses a denominator of 29. |
| Convergence | At shared checkpoints on the objective-call axis, carry forward each run’s latest recorded best and take the median across seeds. Shading covers the 25th to 75th percentiles. The GA records progress after each generation. |
| Success rate and evaluations-to-target | Success is a final best score strictly below `1e-8`. Divide the number of hits by the number of runs. A first recorded GA hit is an upper bound on the actual first hit because it is observed after a batch. All 2,070 local runs missed, so the evaluations-to-target fields are blank. |

Counting objective calls puts methods with different population and batch sizes on the same budget. Hansen et al. use objective evaluations to measure the cost of reaching a target in COCO. Here, the fixed-budget endpoint describes progress where target-hitting times are unavailable. [Hansen et al., §§2 and 4](https://arxiv.org/abs/1605.03560)

### Statistical comparisons

Different seeds give repeated trials within each setting. Across settings the same seed is a **pair**. The two GA variants share an initial population. Both baselines start with the first point that same seed draws for the GA, and the random-search stream also includes the other initial GA points. We used a two-sided exact sign test for each GA–baseline comparison to test whether a non-tied seed pair is equally likely to favour either method. This uses the direction of each difference. For the ablation and sensitivity comparisons we used two-sided Wilcoxon signed-rank tests, which also rank the sizes of the within-seed differences. Signed-rank inference assumes a symmetric distribution of paired differences under its null hypothesis. Zero differences are dropped by each test. No pairs tied in these data.

We applied Holm correction separately to the 20 baseline tests, the ten ablation tests and the six sensitivity tests, comparing adjusted p-values to 0.05. The CSVs provide paired win counts, median paired score differences and p-values. Read the score difference alongside the p-value to judge practical importance. These paired tests supersede the archived independent-sample rank-sum comparisons for the claims in this report. [Derrac et al., §§3 and 5](https://sci2s.ugr.es/sites/default/files/ficherosPublicaciones/1374_2011-Derrac-SWEVO.pdf) · [Analysis code](../analysis/paired.py) · [Main paired results](../results/main/paired.csv)

## 3. Main benchmark and ablation results

Each cell is the median final best score over 30 runs. The full breakdown gives best, worst, mean, median, sample SD and success rate for all 40 configurations. For example, Sphere at 30 dimensions and seed 0 finished at `0.06564870478154514` after 300,000 calls with the shrinking-step GA. Aggregating the 30 matching GA rows yields a best of **0.0395**, worst of **0.0881**, mean of **0.0589**, median of **0.0597** and sample SD of **0.0122**. [Raw runs](../results/main/runs.csv) · [Full summary](../results/main/summary.csv)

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

**Baselines.** The shrinking-step GA won all 30 pairs in each of the 20 baseline comparisons, with Holm-adjusted `p = 3.73 × 10⁻⁸` in each comparison. The gap on 30-dimensional Rosenbrock also shows how weak the coarse hill climber can be on a narrow valley. The comparison establishes an advantage over these two specified baselines under the tested budgets. [Paired results](../results/main/paired.csv)

**Ablation.** The shrinking step significantly improved final scores in nine of ten configurations at the stated threshold. On 30-dimensional Sphere, the median fell from 7.71 to 0.0597 and the shrinking schedule won all 30 pairs. The curves begin close together and separate as the mutation scale falls, consistent with smaller steps helping refine solutions. On 30-dimensional Rastrigin the curves remain closer, and shrinking won 17 of 30 pairs with adjusted `p = 0.309`. Shrinking alone gave no clear advantage there. Local minima are a plausible explanation to investigate. The endpoint and convergence data do not identify which minima the runs visited. [Paired results](../results/main/paired.csv)

![Thirty-dimensional Sphere convergence. The shrinking-step GA pulls away late while the two baselines remain at higher fitness.](../results/main/figures/convergence_sphere_d30.png)

![Thirty-dimensional Rastrigin convergence. The two GA curves are closer together and their middle ranges overlap.](../results/main/figures/convergence_rastrigin_d30.png)

The other main curves cover both dimensions for [Sphere](../results/main/figures/convergence_sphere_d10.png), [Rosenbrock at 10](../results/main/figures/convergence_rosenbrock_d10.png) and [30](../results/main/figures/convergence_rosenbrock_d30.png), [Rastrigin at 10](../results/main/figures/convergence_rastrigin_d10.png), [Ackley at 10](../results/main/figures/convergence_ackley_d10.png) and [30](../results/main/figures/convergence_ackley_d30.png), and [Griewank at 10](../results/main/figures/convergence_griewank_d10.png) and [30](../results/main/figures/convergence_griewank_d30.png). The GA’s scores were higher at 30 dimensions on all five functions even with three times the calls. Dimension and budget changed together, so this describes the tested scaling protocol.

## 4. Sensitivity to the starting mutation step

We compared the default 10% starting scale with half and twice that value. A smaller start might preserve useful coordinates on a smooth problem, while a larger start might help cross barriers on a multimodal one. The final scale was held at 0.01%, with the same linear schedule shape, per-gene mutation probability and other settings. The 30 matching seeds per setting were fresh relative to the main study. The shorter budget limits this to a focused test of starting-scale sensitivity. [Protocol](../experiments/sensitivity.py) · [Raw runs](../results/sensitivity/runs.csv) · [Full summary](../results/sensitivity/summary.csv)

| Function | Median at 5% | Median at 10% | Median at 20% | Adjusted p for 5% vs 10% | Adjusted p for 20% vs 10% |
|---|---:|---:|---:|---:|---:|
| Sphere | 0.0223 | 0.0778 | 0.214 | 0.00000276 | 0.0000000112 |
| Rosenbrock | 14.5 | 15.4 | 28.7 | 0.897 | 0.897 |
| Rastrigin | 3.99 | 0.0513 | 0.113 | 0.0000000279 | 0.897 |

On Sphere, 5% won 26 of 30 pairs against 10% and 20% lost all 30. On Rastrigin, 5% lost 29 of 30 pairs, consistent with moves being too local early in a short run. The two larger Rastrigin steps show a trade-off. The default had the lower median, while 20% had the lower mean (0.142 versus 0.498). Their paired result was inconclusive. On Rosenbrock, 5% gave a slightly better median than 10% but a much worse maximum score (2,339 versus 90.9), and neither comparison was conclusive. These differences argue for retaining 10% as the reference setting. The evidence supports function-dependent tuning, with dimension and budget still to be tested. [Paired sensitivity results](../results/sensitivity/paired.csv)

## 5. Comparison with published results

We matched the objective, initialisation interval, 30 dimensions and derived objective-call budget for each function. Yao’s population is 100. Their procedure evaluates the initial population and then one new candidate per parent in each generation, giving `100 + 100 × generations` calls. For example, Sphere’s 1,500 generations give **150,100** calls. Each local result below is the mean and sample SD of the shrinking-step GA over 30 runs. The two published columns use the **Mean Best** and **Std Dev** columns for 50 runs under FEP and CEP respectively. [Yao et al., §II steps 1–7, §V-A and Tables I–III](https://www.cse.unr.edu/~sushil/class/gas/papers/EPMadeFaster.pdf#page=2) · [Local published-budget runs](../results/yao/runs.csv) · [All local summary statistics](../results/yao/summary.csv)

| Benchmark and published row | Calls | Our GA mean ± SD | Fast EP mean ± SD | Classical EP mean ± SD |
|---|---:|---:|---:|---:|
| Sphere, Table II f1 | 150,100 | 0.239 ± 0.0428 | 0.00057 ± 0.00013 | 0.00022 ± 0.00059 |
| Rosenbrock, Table II f5 | 2,000,100 | 65.3 ± 28.1 | 5.06 ± 5.87 | 6.17 ± 13.61 |
| Rastrigin, Table III f9 | 500,100 | 1.07 ± 0.824 | 0.046 ± 0.012 | 89.0 ± 23.1 |
| Ackley, Table III f10 | 150,100 | 0.140 ± 0.0167 | 0.018 ± 0.0021 | 9.2 ± 2.8 |
| Griewank, Table III f11 | 200,100 | 0.251 ± 0.0610 | 0.016 ± 0.022 | 0.086 ± 0.12 |

Fast EP returned a lower mean on all five problems. Our GA’s mean was lower than classical EP on Rastrigin and Ackley, and higher on the other three. Sphere shows the difference between the two comparisons. Our decay experiment produced a large gain over the fixed GA, yet at the published budget the shrinking-step GA still finished well above both EP means. The EP methods differ from our GA in mutation-scale control, offspring creation and survivor selection, so the published gap cannot isolate any one operator. Our GA also clips offspring to bounds, while Yao’s method description specifies the initial sampling interval and leaves offspring clipping unspecified. This is a descriptive comparison of endpoints. The publication supplies aggregate values without the individual runs required for a paired test against our scores. [Yao et al., pp. 83–88](https://www.cse.unr.edu/~sushil/class/gas/papers/EPMadeFaster.pdf#page=2)

## 6. Correctness checks and reproduction

The current checkout passed **59 automated tests**. Coverage includes known benchmark optima and hand-calculated points, selection and variation, seeded repeatability, elitism and best-so-far tracking, bounds, budget and target stopping, baseline acceptance, experiment outputs, summary statistics and convergence alignment. The result audit also checked that every configuration in the report has exactly its specified 30 seeds, every run used the stated budget, and each archived summary matched a fresh calculation from the corresponding run CSV. [Test suite](../tests)

From the repository root in PowerShell, use the [README installation instructions](../README.md#install-and-test), then run the following. The two archived studies are reproduced into a scratch directory inside the virtual environment. The full runs can take substantially longer than the interview demo.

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

The archived raw endpoint data and figures are from commit `9e87240`. The original per-run convergence histories are not in Git. The runner commands regenerate histories and the report commands use those regenerated histories for plotting. The paired analyses can also be regenerated directly from the supplied run CSVs by omitting `--results .venv/reproduced`. The new study and analysis were run with Python 3.14.2, NumPy 2.5.5, SciPy 1.18.1, pandas 3.1.2 and matplotlib 3.11.2. The original run environment was not recorded with the archived CSVs. Compare fitness, seeds and call counts when reproducing. Wall-clock timings depend on the machine.

## References

1. X. Yao, Y. Liu and G. Lin (1999). “Evolutionary Programming Made Faster.” *IEEE Transactions on Evolutionary Computation*, 3(2), 82–102. [DOI](https://doi.org/10.1109/4235.771163)
2. Á. E. Eiben, R. Hinterding and Z. Michalewicz (1999). “Parameter Control in Evolutionary Algorithms.” *IEEE Transactions on Evolutionary Computation*, 3(2), 124–141. [DOI](https://doi.org/10.1109/4235.771166)
3. M. Jamil and X.-S. Yang (2013). “A Literature Survey of Benchmark Functions for Global Optimisation Problems.” *International Journal of Mathematical Modelling and Numerical Optimisation*, 4(2), 150–194. [DOI](https://doi.org/10.1504/IJMMNO.2013.055204)
4. N. Hansen, A. Auger, D. Brockhoff, D. Tušar and T. Tušar (2016). “COCO: Performance Assessment.” *arXiv:1605.03560*. [Paper](https://arxiv.org/abs/1605.03560)
5. J. Derrac, S. García, D. Molina and F. Herrera (2011). “A Practical Tutorial on the Use of Nonparametric Statistical Tests as a Methodology for Comparing Evolutionary and Swarm Intelligence Algorithms.” *Swarm and Evolutionary Computation*, 1(1), 3–18. [Paper](https://sci2s.ugr.es/sites/default/files/ficherosPublicaciones/1374_2011-Derrac-SWEVO.pdf)
