# Research & Design Journal

## 2026-11-21 (Jay): GA engine design

First GA engine written with AI assistance [3] (see `docs/ai_declaration.md`).
Full operator details are in `docs/design.md`.

- **Start point:** the Week 1 GA cycle [1], adapted from bit strings to real vectors,
  because our benchmarks are continuous. No encoding, and precision isn't tied to a bit count.
- **Tournament over roulette:** roulette needs positive fitness to maximise; we minimise towards 0.
- **Evaluation budget over max generations:** gives the GA and both baselines the same
  number of evaluations, so the comparison is fair. This let us drop the population from 500 to 100.
- **Mutation:** bit flip doesn't make sense for reals, so I use Gaussian noise at the same 0.05 rate per gene.
  Adaptive decay of the step size is our enhancement. I still need a literature source for it.
- **Concern:** single-point crossover only swaps values that already exist, so mutation does all the fine-tuning.
  That points to BLX-alpha [2] as a second enhancement.

### References
[1] J. Patten, "Genetic Algorithms," CS6524 lecture slides, Week 1, Univ. of Limerick, 2026.
[2] L. J. Eshelman and J. D. Schaffer, "Real-coded genetic algorithms and interval-schemata,"
    in Foundations of Genetic Algorithms 2, 1993, pp. 187–202.
[3] Anthropic, Claude Opus 5.5 via Claude Code CLI, used 21 Nov 2026.

## 2026-11-23 (Tiernan workstream) - Objectives, baselines and comparison protocol

- Use the five objectives and exact search intervals in Yao et al., Table I, for the published comparison. Jamil and Yang show that some names occur with different bounds or coefficients, so the runner should take its bounds from `BENCHMARKS`.
- Give both baselines the same objective interface and evaluation counter as the GA. Random search tests uniform sampling. Hill climbing tests a single local trajectory and uses 10% of the interval width as its fixed step. Store improvements plus checkpoints at multiples of 100 and at termination.
- Count initial fitness calls in both the project and published-budget derivation. The published comparison is D = 30 with a function-specific cap, which differs from the project's general dimension study. See [literature notes](../docs/literature_notes.md) for the arithmetic, sources and limits.

