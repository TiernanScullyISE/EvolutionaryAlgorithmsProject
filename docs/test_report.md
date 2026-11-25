# Test report draft

## Literature and benchmark selection

The suite has five known optima and covers several different continuous landscapes. Sphere is a separable quadratic and checks basic progress toward a smooth minimum. Rosenbrock couples neighbouring coordinates and tests movement along a narrow curved valley. Rastrigin has repeated local minima. Ackley and Griewank add multimodality through periodic terms with different interactions. Testing D = 10 and D = 30 lets us compare how dimensionality affects the same method and objective.

Yao, Liu and Lin compared classical Gaussian mutation and fast Cauchy mutation using a shared evaluation schedule. Their Table I gives formulas, bounds and dimensions suitable for an external comparison, and Tables II-III give final mean and standard deviation over 50 runs. Jamil and Yang catalogue common variants. Their Ackley 1, Griewank and Sphere entries use settings that differ from the comparison protocol, so the implementation follows Yao's Table I. [Yao et al. (1999), Tables I-III](https://www.cse.unr.edu/~sushil/class/gas/papers/EPMadeFaster.pdf#page=4), [Jamil and Yang (2013), Section 3](https://arxiv.org/abs/1308.4008)

## Metrics and comparisons

- Record the seed, final best score, evaluation count and convergence history for each run. Use at least 30 independent runs per function, dimension, algorithm and setting.
- Report best, worst, mean, median and sample standard deviation of the final best scores. Use the median and spread for convergence against objective evaluations, and align histories by carrying forward the last recorded best score. State the success threshold and report its hit rate. The GA records progress by generation, so a checkpoint at a target is an upper bound for the first hit within that batch.
- Use the brief's Wilcoxon rank-sum comparison for independent final scores within a fixed function, dimension and cap. Document how ties and multiple claims are handled. Derrac et al. illustrate a distinct signed-rank test for paired samples and discuss multiple comparisons. [Derrac et al. (2011), Sections 3-5](https://sci2s.ugr.es/sites/default/files/ficherosPublicaciones/1374_2011-Derrac-SWEVO.pdf)
- Use the same call cap for the GA and both baselines within a comparison. Treat the D = 30 published comparison as its own configuration and follow the exact per-function caps and assumptions in the [literature notes](literature_notes.md). Compare the reported aggregate means and standard deviations descriptively. The published tables give no per-run ranks for a statistical comparison with our runs.
- Hold the mutation probability and operator settings fixed when ablating the mutation schedule. Choose sensitivity settings before analysing performance and report all tested values and seeds.

## Correctness checks completed

| Check | Evidence |
|---|---|
| Existing GA tests | 12 tests cover operators, reproducibility, target stopping and the evaluation contract. |
| Benchmark tests | 21 tests cover optima at D = 10 and D = 30, hand-calculated points, the exact registry and integer arrays. |
| Baseline tests | 14 tests cover reproducibility, improvement, budgets, bounds, sparse history and the sampling and acceptance rules. |
| Integration smoke check | 30 short runs used each optimiser on each benchmark at both dimensions. Every run used exactly 251 objective calls with the GA target disabled, stayed within bounds and returned a finite score that matched its best vector. |

The combined suite passed 47 tests. The smoke checks validate the interface and evaluation accounting. The final run results, convergence figures, sensitivity study, ablation and measured comparison against Yao are pending.
