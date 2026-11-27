# A1 Presentation: results slides and talking points

Results are from `results/main/` (30 seeds, 0-29, budget 10000 x D) and `results/yao/` (D = 30, Yao-matched budgets).
Regenerate everything with:
```
python3 -m experiments.runner --suite main
python3 -m experiments.runner --suite yao
python3 -m analysis.report --suite main
python3 -m analysis.report --suite yao
```
Every number below comes from `results/main/summary.md` and `results/yao/summary.md`.

---

## Slide 4 fix (architecture)
- Change "experiments/ (planned)" to "experiments/runner.py".
- Change "analysis/ (planned)" to "analysis/ (stats, Wilcoxon, plots)".
- Make the dashed connections solid, and drop the line "Dashed connections indicate the planned experiment pipeline".
- Notes: replace "The runner and analysis show the planned data path" with "The runner saves one CSV row and one convergence history per run, and the analysis package turns those into the tables and figures on the next slides."

---

## Slide 9a: GA vs baselines (replaces slide 9, first half, ~1:15)
**Title:** The GA beats both baselines on every problem

**Figure:** `results/main/figures/final_fitness_d30.png`

**On-slide text:**
- 30 seeded runs per configuration, budget 10000 x D
- GA better than hill climber and random search on all 5 functions at D = 10 and D = 30
- Wilcoxon rank-sum, Holm-adjusted, all p < 1e-9
- No method reached fitness 1e-8 within budget (0% success)

**Speaker notes (Jay):**
Each box is the final best fitness of 30 seeded runs at D = 30, on a log scale, so each grid line is a factor of ten. The GA beats both baselines on all ten function and dimension pairs. A Wilcoxon rank-sum test with a Holm correction across all thirty comparisons gives an adjusted p below 1e-9 every time. The gap is large: on sphere at D = 30 the median GA result is 0.06, against about 3,800 for the hill climber. No method reached our 1e-8 success threshold. We report that as 0% success rather than hiding it, and it shows what is left to improve.

---

## Slide 9b: Ablation, adaptive vs fixed mutation step (~1:15)
**Title:** Adaptive mutation helps on 9 of 10 configurations

**Figures (side by side):** `results/main/figures/convergence_ackley_d30.png` and `results/main/figures/convergence_rastrigin_d30.png`

**On-slide text:**
- Same GA, only the step schedule changes
- Adaptive significantly better on 9/10 function-dimension pairs (Holm-adjusted Wilcoxon, alpha 0.05)
- Median improvement 1.6x (Griewank D=10) to 129x (Sphere D=30)
- Exception: Rastrigin D = 30, no significant difference (p = 0.22)

**Speaker notes (Jay):**
The ablation runs the same GA twice, changing only whether the mutation step shrinks. On Ackley at D = 30 the two curves split from about 100,000 evaluations: the fixed step keeps making jumps of ten percent of the range and can't refine, while the adaptive step gets finer and keeps improving. The adaptive curve drops sharply in the last tenth of the budget, once the step is very small. That suggests a schedule that reaches small steps earlier could do even better, which we will test in the sensitivity study. That pattern holds on 9 of 10 configurations. The exception is Rastrigin at D = 30, where the difference is not significant. Rastrigin has a regular grid of local minima, and in 30 dimensions the bottleneck is escaping those minima, not fine-tuning, so a smaller step doesn't help. That's the failure case we want to look into next.

---

## Slide 8b: Comparison with Yao et al. (Tiernan, add after slide 8)
**Title:** Matched-budget comparison with Yao et al. (1999)

**Table** (from `results/yao/summary.md`, mean ± SD, D = 30):

| Function | Our GA (adaptive) | Our GA (fixed) | FEP (published) | CEP (published) |
|---|---|---|---|---|
| Sphere | 0.239 ± 0.043 | 26.1 ± 8.94 | 5.7e-4 ± 1.3e-4 | 2.2e-4 ± 5.9e-4 |
| Rosenbrock | 65.3 ± 28.1 | 111 ± 31.6 | 5.06 ± 5.87 | 6.17 ± 13.6 |
| Rastrigin | 1.07 ± 0.82 | 1.44 ± 0.62 | 0.046 ± 0.012 | 89.0 ± 23.1 |
| Ackley | 0.140 ± 0.017 | 2.28 ± 0.30 | 0.018 ± 0.0021 | 9.2 ± 2.8 |
| Griewank | 0.251 ± 0.061 | 1.14 ± 0.055 | 0.016 ± 0.022 | 0.086 ± 0.12 |

**On-slide text:**
- Same dimension, intervals and evaluation cap as Yao et al.
- FEP beats our GA on all five functions
- Our GA beats CEP on Rastrigin and Ackley (the multimodal ones), but loses to it on Sphere, Rosenbrock and Griewank
- Descriptive only: the paper reports mean and SD, not raw runs

**Speaker notes (Tiernan):**
We reran our GA at exactly Yao's settings: 30 dimensions, the same intervals, and the same evaluation cap for each function, with our early stop switched off so every run uses the full budget. Fast EP, with Cauchy mutation, beats our GA on all five functions. Our GA does beat classical EP on Rastrigin and Ackley, the two multimodal functions, where the paper shows classical EP getting stuck. It loses to classical EP on the smoother functions, where EP's self-adaptive step sizes fine-tune better. That fits our own finding of 0% success at 1e-8: our GA finds the right region but refines slowly. The ablation also holds at these budgets, with adaptive better than fixed on 4 of 5 functions and Rastrigin again not significant. Limitations: the paper only gives a mean and SD, so we can't run a significance test against it. It's a different algorithm family. We used 30 runs to their 50. And we clip to the bounds, which the paper doesn't specify.

---

## Challenges and lessons learned (Tiernan's slide, suggested points)
- **0% success at 1e-8:** the GA gets close but doesn't converge to 1e-8 within budget. The likely cause is that single-point crossover only swaps existing values, so fine-tuning relies on mutation alone. Future work: BLX-alpha crossover.
- **Rastrigin D = 30:** adaptive mutation gives no significant gain there. Multimodal landscapes need exploration, not just finer steps.
- **Fair budgets:** counting every objective call, including the initial population, and never going over the cap. Covered by unit tests.
- **Hill climber step size:** it uses a fixed step of 10% of the range, the same as the GA's starting step. A smaller or decaying step would make it a stronger baseline. That's a planned part of the sensitivity study.

---

## Q&A prep (likely questions)
- **Why rank-sum and not signed-rank?** Runs of different algorithms are independent samples, not paired, so rank-sum fits. Signed-rank is for paired data, such as one result per problem.
- **Why the Holm correction?** We run 30 tests. Without a correction, about 1 in 20 could look significant by chance. Holm controls the chance of any false claim across all 30.
- **Why does adaptive mutation fail on Rastrigin D = 30?** Small late steps refine a point but can't jump between local minima. That landscape needs exploration.
- **Is the hill climber a fair baseline?** It gets the same budget and the same starting step as the GA. Its fixed step is a known weakness, and the sensitivity study will test smaller steps.
- **Why 0% success?** The threshold is strict (1e-8), and the operators can't fine-tune well enough within the budget. BLX-alpha is the planned fix.
- **How are the convergence curves averaged?** Each run's best-so-far is carried forward onto a shared evaluation grid. We plot the median across seeds, with the interquartile range shaded.
