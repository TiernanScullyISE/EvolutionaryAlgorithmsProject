# Literature notes for the benchmark comparison

## Yao, Liu and Lin (1999)

Table I (p. 85) uses **30 dimensions** and a minimum of **0** for all five functions. Section V-A (p. 84) specifies a population of 100, 10 opponents for selection, uniform initialisation over the listed intervals and an initial mutation standard deviation of 3.0. Tables II and III report results from 50 runs of classical evolutionary programming (CEP) and fast evolutionary programming (FEP).

| Benchmark | Yao ID | Interval per coordinate | Generations | Offspring evaluations | Total including initial population | Generation source |
|---|---|---|---:|---:|---:|---|
| Sphere | f1 | [-100, 100] | 1,500 | 150,000 | **150,100** | Table II, p. 85 |
| Rosenbrock | f5 | [-30, 30] | 20,000 | 2,000,000 | **2,000,100** | Table II, p. 85 |
| Rastrigin | f9 | [-5.12, 5.12] | 5,000 | 500,000 | **500,100** | Table III, p. 88 |
| Ackley | f10 | [-32, 32] | 1,500 | 150,000 | **150,100** | Table III, p. 88 |
| Griewank | f11 | [-600, 600] | 2,000 | 200,000 | **200,100** | Table III, p. 88 |

The tables print generation limits. The evaluation totals are derived from steps 1 to 4 and 7 of Section II (p. 83). Step 2 evaluates 100 initial individuals. The algorithm starts with generation counter 1, then creates and evaluates one offspring per parent before testing the stopping criterion. Section III changes the mutation distribution for FEP and keeps that evaluation schedule. For a limit of G generations, the budget is therefore 100 initial evaluations plus 100 times G offspring evaluations. Parent fitness is available for selection without another objective call. [Yao et al., pp. 83-88](https://www.cse.unr.edu/~sushil/class/gas/papers/EPMadeFaster.pdf#page=2)

### Published endpoints

These are mean best final fitness and standard deviation from Yao et al., Tables II-III. They are the published comparison values for the D = 30 runs.

| Benchmark | FEP mean ± SD | CEP mean ± SD |
|---|---:|---:|
| Sphere | 5.7e-4 ± 1.3e-4 | 2.2e-4 ± 5.9e-4 |
| Rosenbrock | 5.06 ± 5.87 | 6.17 ± 13.61 |
| Rastrigin | 0.046 ± 0.012 | 89.0 ± 23.1 |
| Ackley | 0.018 ± 0.0021 | 9.2 ± 2.8 |
| Griewank | 0.016 ± 0.022 | 0.086 ± 0.12 |

### Runner settings for the comparison

- Use D = 30, the objective and interval in the first table, and its **total including initial population** as `max_evals`. The project's D = 10 runs answer a separate dimension question.
- Use `settings={"target_fitness": float("-inf")}` for the GA's fixed-budget runs. Check `result["evaluations"] == max_evals` for each method. The GA normally checks its target between generations. Each baseline already runs to the budget.
- Run 50 independent trials per configuration to match the published count if time permits. The project requires at least 30 with the seeds reported. Use the same planned trial count across the local algorithms and disclose any difference from the paper's 50.
- Compare the mean and SD of final best fitness descriptively with the published table. The table provides aggregate values, so it cannot supply per-run observations for a rank-sum test against the paper. Our rank-sum comparisons use observations from our own independent samples.
- The evaluation budget, dimensions, objective and initialisation interval can be matched. Operators and survivor selection differ. The paper gives the uniform initialisation ranges in Table I and does not specify an offspring clipping rule in Sections II-III. The bounds are enforced by clipping in our GA mutation and hill climber, which may affect the comparison. Matching evaluations also leaves wall time free to differ.

## Jamil and Yang (2013)

The survey's entries 1, 59, 105 and 137 cover Ackley, Griewank, Rosenbrock and Sphere. Only the Rosenbrock interval in those entries matches the project's interval. The survey lists Ackley 1 with coefficient 0.02 and bounds [-35, 35], Griewank with [-100, 100], and Sphere with [0, 10]. The implementation takes all five formulas and intervals from Yao's Table I, including -0.2 in the Ackley exponent and f9 for Rastrigin. [Jamil and Yang, Section 3](https://arxiv.org/pdf/1308.4008), [Yao et al., Table I](https://www.cse.unr.edu/~sushil/class/gas/papers/EPMadeFaster.pdf#page=4)

## Derrac et al. (2011)

Section 3.2 illustrates Wilcoxon's **signed-rank** procedure on paired results across problems. The project brief requests a **rank-sum** comparison for independent run outcomes when claiming that one method beats another. For that analysis, compare final scores within a fixed function, dimension and cap. Record the sample sizes, direction and practical size of the difference alongside the p-value. If many claims are tested together, specify the multiple-comparison procedure. [Derrac et al., Sections 3-5](https://sci2s.ugr.es/sites/default/files/ficherosPublicaciones/1374_2011-Derrac-SWEVO.pdf)

## References

1. X. Yao, Y. Liu and G. Lin, "Evolutionary programming made faster," *IEEE Transactions on Evolutionary Computation*, 3(2), 82-102, 1999. [DOI](https://doi.org/10.1109/4235.771163)
2. M. Jamil and X.-S. Yang, "A literature survey of benchmark functions for global optimisation problems," *International Journal of Mathematical Modelling and Numerical Optimisation*, 4(2), 150-194, 2013. [Author manuscript](https://arxiv.org/abs/1308.4008)
3. J. Derrac, S. García, D. Molina and F. Herrera, "A practical tutorial on the use of nonparametric statistical tests as a methodology for comparing evolutionary and swarm intelligence algorithms," *Swarm and Evolutionary Computation*, 1(1), 3-18, 2011. [Paper](https://sci2s.ugr.es/sites/default/files/ficherosPublicaciones/1374_2011-Derrac-SWEVO.pdf)
