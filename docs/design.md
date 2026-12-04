# Design document

CS6524 Assignment 02. Real-valued genetic algorithm (GA) for continuous minimisation.

**In one sentence:** a GA searches for the lowest point of five standard test functions, and we test whether shrinking its mutation step over the run makes it better.

Contents:
1. What the system does
2. Architecture
3. The GA, part by part
4. Parameter settings and why
5. Baselines
6. Experiments and measures
7. Links to the literature
8. Changes from the Assignment 01 design
9. Language and environment
10. Appendix: AI usage declaration

---

## 1. What the system does

- **Problem:** minimise a function `f(x)`, where `x` is a vector of `D` real numbers (D = 10 or 30). Lower is better. Every benchmark has a known minimum of 0.
- **Our algorithm:** a GA with a population of 100 real vectors.
- **Our enhancement:** the Gaussian mutation step starts at 10% of the search range and shrinks linearly to 0.01% as the evaluation budget is used. Big steps explore early. Small steps fine-tune late.
- **How we judge it:**
  - against two simple baselines (random search and a hill climber),
  - against the same GA with a fixed step (the ablation),
  - against published results from Yao et al. (1999) at the same budget.
- **Effort is measured in objective calls (evaluations)**, not generations or seconds, so every method gets the same amount of work.

## 2. Architecture

### Module structure

Full diagram: [diagrams/modules.md](diagrams/modules.md)

| Folder | What it does | Owner |
|---|---|---|
| `ga/` | The GA: `settings.py` (defaults), `operators.py` (selection, crossover, mutation), `engine.py` (the main loop) | Jay |
| `benchmarks/` | The five test functions and their bounds, in one `BENCHMARKS` dictionary | Tiernan |
| `baselines/` | Random search and hill climber | Tiernan |
| `experiments/` | `runner.py` (main and Yao studies), `sensitivity.py` (step-size study), `demo.py` (interview demo) | Jay, Tiernan |
| `analysis/` | Summary statistics, significance tests, plots and report tables | Jay, Tiernan |
| `tests/` | 59 pytest unit tests | Both |
| `results/` | Saved run CSVs, summaries and figures | Both |

**The shared interface.** Every optimiser has the same signature, so the runner can swap them freely:

```python
run_x(fitness_fn, dim, lower, upper, seed, max_evals)
# returns {"best_x", "best_fitness", "evaluations", "history": {"evals", "best"}, "seed"}
```

The GA also accepts an optional `settings` dictionary that overrides any default.

### Algorithm flow

Full diagram: [diagrams/ga-flow.md](diagrams/ga-flow.md)

```
start: 100 random vectors, score them
repeat until the budget is used (or the target is hit):
    1. keep the best 2 (elitism)
    2. pick parents by tournament
    3. crossover
    4. Gaussian mutation, then clip to the bounds
    5. repeat 2-4 until there are 98 children
    6. score the children
    7. the new population replaces the old one
return the best vector found
```

## 3. The GA, part by part

All code is in `ga/operators.py` and `ga/engine.py`.

| Part | What we do | Why |
|---|---|---|
| **Representation** | Each individual is a NumPy vector of D real numbers. | The benchmarks are continuous. Bit strings would need encoding and limit precision. |
| **Fitness** | The benchmark value of the vector. Lower is better. | We minimise towards a known optimum of 0. |
| **Initialisation** | Each gene drawn uniformly at random between the lower and upper bound. | No prior knowledge of where the optimum is. This also matches Yao et al.'s initialisation. |
| **Selection** | Tournament: pick 3 distinct individuals at random. The best 2 become the parents. | Works directly with minimisation. Roulette selection needs positive fitness to maximise. |
| **Crossover** | Single-point, with probability 0.9: cut both parents at the same random point and swap the tails. | Simple, and from the Week 1 GA cycle. |
| **Mutation** | Each gene changes with probability 0.05. The change is Gaussian noise with standard deviation `step x (upper - lower)`. The result is clipped to the bounds. | Gaussian noise is the natural real-valued version of a bit flip. Clipping keeps every child valid. |
| **Mutation step (enhancement)** | Shrinks linearly from 0.1 to 0.0001 of the range as evaluations are used. The fixed variant stays at 0.1. The setting is called `adaptive_mutation` in the code, but strictly it is *deterministic* control: a fixed rule, with no feedback from the search (Eiben et al. [4]). | Explore early, fine-tune late. |
| **Replacement** | Generational with elitism: the best 2 carry over unchanged, and 98 new children fill the rest. | Elitism means the best solution is never lost. |
| **Termination** | Stop when the evaluation budget is used, or when the best fitness drops below 1e-8. | The budget makes comparisons fair. The target stops runs that are already solved. For the Yao and sensitivity runs the target is switched off, so every run uses the full budget. |

### Where the 250 calls go

A small example with a budget of 250 and the target switched off:

| Step | Calls used | Running total |
|---|---:|---:|
| Score the initial 100 | 100 | 100 |
| Generation 1: 2 elites kept (already scored, free), 98 children scored | 98 | 198 |
| Generation 2: only 52 calls left, so only 52 children are made and scored | 52 | 250 |

The GA never goes over its budget. A unit test checks this.

## 4. Parameter settings and why

Defaults are in [`ga/settings.py`](../ga/settings.py).

| Setting | Value | Reason |
|---|---|---|
| Population size | 100 | The Week 1 slides used 500 for 50 generations. With a fixed evaluation budget, a smaller population gives more generations. 100 also matches Yao et al.'s population. |
| Tournament size | 3 | Small, so selection pressure stays moderate and the population keeps some diversity. Not tuned. |
| Crossover rate | 0.9 | Week 1 default. Most children are mixes of two parents. |
| Mutation rate | 0.05 per gene | Week 1 default rate, kept when moving from bit flips to Gaussian noise. |
| Starting mutation step | 0.1 of the range | Same as the hill climber's step, so the comparison starts from equal step sizes. The sensitivity study tested 0.05 and 0.2 as well (see the test report, section 4). |
| Final mutation step | 0.0001 of the range | Small enough for fine-tuning near the end of the run. |
| Elitism | 2 | Keeps the best solutions. Kept small so most of the population is renewed each generation. |
| Target fitness | 1e-8 | A strict "solved" threshold, used for success rate and evaluations-to-target. |
| Budget (main study) | 10,000 x D | Scales with dimension: 100,000 at D = 10 and 300,000 at D = 30. |
| Budget (Yao study) | 100 + 100 x Yao's generations | Matches Yao et al. exactly. See [literature_notes.md](literature_notes.md). |

## 5. Baselines

| Baseline | How it works | Why include it |
|---|---|---|
| Random search | Every call scores a new uniformly random point. Keeps the best. | The floor. Any useful method must beat it. |
| Hill climber | Adds Gaussian noise (10% of the range) to the current point, and moves only if the new point is strictly better. | A simple local search. Tests whether the GA's population adds anything. |

Both use the same interface and the same budget as the GA.

## 6. Experiments and measures

| Study | What | Runs |
|---|---|---|
| Main | 5 functions, D = 10 and 30, all four methods | 30 seeds (0-29) per configuration |
| Yao comparison | 5 functions, D = 30, Yao's budgets | 30 seeds (0-29) |
| Sensitivity | Starting step 0.05, 0.1, 0.2 on Sphere, Rosenbrock, Rastrigin at D = 10 | 30 seeds (30-59) |

**Measures:** best, worst, mean, median and standard deviation of final fitness; convergence curves (median and interquartile range); success rate and evaluations-to-target.

**Significance tests:** Wilcoxon signed-rank (ablation and sensitivity) and sign test (GA vs baselines), with Holm correction. Full reasoning and results are in the [test report](test_report.md).

## 7. Links to the literature

| Source | What we took from it |
|---|---|
| Patten, Week 1 slides | The basic GA cycle and default rates, adapted from bit strings to real vectors. |
| Yao, Liu and Lin (1999) | The five benchmark formulas and bounds, the population size of 100, and the exact budgets for the published comparison. Their result that mutation size matters for exploration versus fine-tuning motivated our enhancement. |
| Jamil and Yang (2013) | Showed the same function name can have different bounds in different papers, so we took every definition from Yao. |
| Eiben, Hinterding and Michalewicz (1999) | Names our schedule correctly: it is **deterministic parameter control**, because the step changes by a fixed rule based on evaluations used, not by feedback from the search. |
| Derrac et al. (2011) | Non-parametric tests (Wilcoxon) for comparing evolutionary algorithms. |
| Eshelman and Schaffer (1993) | BLX-alpha crossover, considered as a second enhancement (see section 8). |

### References

1. J. Patten (2026). "Genetic Algorithms." CS6524 lecture slides, Week 1, University of Limerick.
2. X. Yao, Y. Liu and G. Lin (1999). "Evolutionary Programming Made Faster." *IEEE Transactions on Evolutionary Computation*, 3(2), 82–102. [DOI](https://doi.org/10.1109/4235.771163)
3. M. Jamil and X.-S. Yang (2013). "A Literature Survey of Benchmark Functions for Global Optimisation Problems." *International Journal of Mathematical Modelling and Numerical Optimisation*, 4(2), 150–194. [DOI](https://doi.org/10.1504/IJMMNO.2013.055204)
4. Á. E. Eiben, R. Hinterding and Z. Michalewicz (1999). "Parameter Control in Evolutionary Algorithms." *IEEE Transactions on Evolutionary Computation*, 3(2), 124–141. [DOI](https://doi.org/10.1109/4235.771166)
5. J. Derrac, S. García, D. Molina and F. Herrera (2011). "A Practical Tutorial on the Use of Nonparametric Statistical Tests as a Methodology for Comparing Evolutionary and Swarm Intelligence Algorithms." *Swarm and Evolutionary Computation*, 1(1), 3–18.
6. L. J. Eshelman and J. D. Schaffer (1993). "Real-Coded Genetic Algorithms and Interval-Schemata." In *Foundations of Genetic Algorithms 2*, 187–202.

## 8. Changes from the Assignment 01 design

| Change | Reason |
|---|---|
| Significance tests changed from Wilcoxon **rank-sum** to paired tests (**sign test** and **signed-rank**). | Runs with the same seed share their starting points, so results are paired by seed. Paired tests use that. The original rank-sum results are kept in `results/main/wilcoxon.csv`. |
| **BLX-alpha crossover was not implemented**, although the A1 deck listed it as future work. | Time. We kept one enhancement and tested it properly (ablation plus sensitivity), instead of adding a second one without time to evaluate it. |
| The **earlier-shrinking schedule** from the A1 future work was not tested. | Time. The sensitivity study tested the starting step instead. |
| The sensitivity study covers **only the starting mutation step**, on 3 functions at D = 10 with a 20,000-call budget. | Time. The step is our enhancement, so it was the most important parameter to test. |
| The Yao comparison uses **30 runs, not Yao's 50**. | The brief requires 30. Noted as a limitation. |
| An **interview demo script** (`experiments/demo.py`) was added. | Runs a short live comparison for the in-class demonstration. |

The GA itself (representation, operators, settings and enhancement) is unchanged from the A1 design.

## 9. Language and environment

- **Python 3.12 or newer.** Readable, and NumPy makes vector maths fast. SciPy and matplotlib cover the statistics and plots.
- **Libraries:** NumPy, SciPy (statistics), pandas (tables), matplotlib (plots), pytest (tests). No EA frameworks: all GA parts are written by us.
- **Tested with:** Python 3.14, NumPy 2.5, SciPy 1.18, pandas 3.1, matplotlib 3.11.
- **Install and run:** see the [README](../README.md).

## 10. Appendix: AI usage declaration

See [ai_declaration.md](ai_declaration.md).
