## Final fitness (lower is better)

| Function | D | Algorithm | Best | Worst | Mean | Median | Std | Success |
|---|---|---|---|---|---|---|---|---|
| ackley | 30 | ga | 0.1 | 0.176 | 0.14 | 0.136 | 0.0167 | 0% |
| ackley | 30 | ga_fixed | 1.79 | 2.95 | 2.28 | 2.25 | 0.302 | 0% |
| ackley | 30 | hill_climber | 11.9 | 20.4 | 13 | 12.3 | 2.08 | 0% |
| ackley | 30 | random_search | 18.6 | 19.8 | 19.4 | 19.5 | 0.266 | 0% |
| griewank | 30 | ga | 0.154 | 0.385 | 0.251 | 0.244 | 0.061 | 0% |
| griewank | 30 | ga_fixed | 1.07 | 1.27 | 1.14 | 1.14 | 0.0553 | 0% |
| griewank | 30 | hill_climber | 26.2 | 44.7 | 36.1 | 36.7 | 4.14 | 0% |
| griewank | 30 | random_search | 234 | 363 | 322 | 330 | 30.9 | 0% |
| rastrigin | 30 | ga | 0.00519 | 2.99 | 1.07 | 1.01 | 0.824 | 0% |
| rastrigin | 30 | ga_fixed | 0.44 | 3.37 | 1.44 | 1.4 | 0.621 | 0% |
| rastrigin | 30 | hill_climber | 180 | 296 | 226 | 226 | 23 | 0% |
| rastrigin | 30 | random_search | 237 | 322 | 302 | 306 | 15.9 | 0% |
| rosenbrock | 30 | ga | 2.78 | 86.5 | 65.3 | 77.2 | 28.1 | 0% |
| rosenbrock | 30 | ga_fixed | 35.1 | 163 | 111 | 106 | 31.6 | 0% |
| rosenbrock | 30 | hill_climber | 4.22e+05 | 7.92e+05 | 6.38e+05 | 6.52e+05 | 9.85e+04 | 0% |
| rosenbrock | 30 | random_search | 4.01e+07 | 6.45e+07 | 5.18e+07 | 5.1e+07 | 7.97e+06 | 0% |
| sphere | 30 | ga | 0.161 | 0.312 | 0.239 | 0.236 | 0.0428 | 0% |
| sphere | 30 | ga_fixed | 15.6 | 52.1 | 26.1 | 24.7 | 8.94 | 0% |
| sphere | 30 | hill_climber | 2.8e+03 | 4.86e+03 | 4.03e+03 | 4.14e+03 | 521 | 0% |
| sphere | 30 | random_search | 2.59e+04 | 4.11e+04 | 3.62e+04 | 3.69e+04 | 3.29e+03 | 0% |

## Wilcoxon rank-sum, Holm-adjusted, alpha = 0.05

| Function | D | Algorithm | vs | Median | vs median | p (Holm) | Result |
|---|---|---|---|---|---|---|---|
| ackley | 30 | ga | ga_fixed | 0.136 | 2.25 | 4.3e-10 | better |
| ackley | 30 | ga | hill_climber | 0.136 | 12.3 | 4.3e-10 | better |
| ackley | 30 | ga | random_search | 0.136 | 19.5 | 4.3e-10 | better |
| griewank | 30 | ga | ga_fixed | 0.244 | 1.14 | 4.3e-10 | better |
| griewank | 30 | ga | hill_climber | 0.244 | 36.7 | 4.3e-10 | better |
| griewank | 30 | ga | random_search | 0.244 | 330 | 4.3e-10 | better |
| rastrigin | 30 | ga | ga_fixed | 1.01 | 1.4 | 0.14 | no significant difference |
| rastrigin | 30 | ga | hill_climber | 1.01 | 226 | 4.3e-10 | better |
| rastrigin | 30 | ga | random_search | 1.01 | 306 | 4.3e-10 | better |
| rosenbrock | 30 | ga | ga_fixed | 77.2 | 106 | 6.4e-08 | better |
| rosenbrock | 30 | ga | hill_climber | 77.2 | 6.52e+05 | 4.3e-10 | better |
| rosenbrock | 30 | ga | random_search | 77.2 | 5.1e+07 | 4.3e-10 | better |
| sphere | 30 | ga | ga_fixed | 0.236 | 24.7 | 4.3e-10 | better |
| sphere | 30 | ga | hill_climber | 0.236 | 4.14e+03 | 4.3e-10 | better |
| sphere | 30 | ga | random_search | 0.236 | 3.69e+04 | 4.3e-10 | better |

## Comparison with Yao et al. (1999), D = 30, matched evaluation budget

Our values: mean ± sample SD over 30 runs. Published: mean ± SD over 50 runs.

| Function | Our GA (adaptive) | Our GA (fixed) | FEP (published) | CEP (published) |
|---|---|---|---|---|
| sphere | 0.239 ± 0.0428 | 26.1 ± 8.94 | 0.00057 ± 0.00013 | 0.00022 ± 0.00059 |
| rosenbrock | 65.3 ± 28.1 | 111 ± 31.6 | 5.06 ± 5.87 | 6.17 ± 13.6 |
| rastrigin | 1.07 ± 0.824 | 1.44 ± 0.621 | 0.046 ± 0.012 | 89 ± 23.1 |
| ackley | 0.14 ± 0.0167 | 2.28 ± 0.302 | 0.018 ± 0.0021 | 9.2 ± 2.8 |
| griewank | 0.251 ± 0.061 | 1.14 ± 0.0553 | 0.016 ± 0.022 | 0.086 ± 0.12 |

Published results give only mean and SD, so no significance test is possible against them. This is a descriptive comparison.
