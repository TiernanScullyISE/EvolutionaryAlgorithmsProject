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


## 2026-11-26 (Jay) - Experiment runner and how to judge "better"

AI-assisted code, see `docs/ai_declaration.md`.

- **One runner for every method.** Because all optimisers share one interface, the runner treats them the same: pick a function, dimension, seed and budget, run, save one CSV row and one history. This kept the comparison fair by construction.
- **30 seeds (0-29) per configuration**, because one GA run can be lucky or unlucky. The brief asks for at least 30.
- **Budget of 10,000 x D**, so the budget grows with the problem size.
- **Statistics:** I chose Wilcoxon rank-sum with a Holm correction. Derrac et al. [6] show a signed-rank test, but that is for paired data, and at this point I treated runs of different methods as independent. (Tiernan later showed that runs with the same seed share starting points, so they are paired. See his 3 Dec entry.)
- **Bug found:** if elitism was as large as the population, no children were ever made, the budget was never used, and the loop never ended. Added a check that raises an error, and a test for it.
- **Dead end:** the first convergence plots had gaps at the start, because the GA records nothing until its first 100 evaluations. Fixed by starting the shared plot axis where every method has a value.

## 2026-11-27 (Jay) - First results and what they told us

- **The GA beat both baselines on all 10 function and dimension pairs**, by a wide margin (Sphere D = 30 median: GA 0.06, hill climber about 3,800).
- **The shrinking step beat the fixed step on 9 of 10.** The exception was Rastrigin at D = 30. My reading: Rastrigin is full of local minima, and smaller steps help you polish a point, not jump between minima. This was the most interesting result, because it shows where our enhancement stops helping.
- **0% success at 1e-8 everywhere.** At first this looked like a failure. Looking at the operators explained it: single-point crossover only swaps values that already exist, so all fine-tuning comes from mutation, and the step is only very small near the end of the run. This is what made BLX-alpha [2] look like the right next enhancement, since it creates new values between the parents.
- **Yao comparison [4]:** Fast EP beat our GA on all five functions. We beat classical EP on Rastrigin and Ackley, the two multimodal ones. Fast EP's occasional large Cauchy jumps fit the same story as our Rastrigin result: escaping local minima needs big moves, not just small ones.

## 2026-11-30 (Jay) - Reflection on the A1 presentation

- **What went wrong:** we could not answer a lot of the questions. The slides and speaker notes were too dense, with a lot of detail we did not fully own, so we read rather than explained.
- **Lessons:**
  - Fewer words per slide, and only claims we can explain without notes.
  - Both of us need to understand the whole system, not just our own half. The interview requires it.
  - Plain language first, technical terms second.
- **Change it caused:** for A2 we simplified the documentation (`docs/design.md` is written in plain tables) and planned interview prep around explaining the GA from a blank page.

## 2026-12-04 (Jay) - Design document, naming our enhancement, and what we dropped

- **Naming the enhancement properly.** In my first entry I still needed a source for the shrinking step. Eiben, Hinterding and Michalewicz [5] classify parameter changes into deterministic, adaptive and self-adaptive control. Our schedule changes by a fixed rule based on evaluations used, with no feedback from the search, so it is **deterministic parameter control**. Calling it "adaptive" in the code (`adaptive_mutation`) is loose wording, which we now explain in the design document.
- **Self-adaptive steps (as in Yao's EP) considered, not used.** In EP each individual carries and evolves its own step sizes. It is a stronger method on the published numbers, but more complex to implement and explain, and it would have replaced our planned enhancement rather than tested it.
- **BLX-alpha deferred.** It was in the A1 future work, but with one week we chose to test one enhancement properly (ablation and sensitivity) instead of adding a second one without time to evaluate it.
- **Design document** written as tables (part, what we do, why), so every decision has one line of reasoning that we can say out loud.

## Interview reflection (week 07)

<!-- Fill in after the demonstration: what went well, what questions came up, what we would change. -->

### References (continued)
[4] X. Yao, Y. Liu and G. Lin, "Evolutionary programming made faster," IEEE Trans. Evol. Comput., vol. 3, no. 2, pp. 82–102, 1999.
[5] Á. E. Eiben, R. Hinterding and Z. Michalewicz, "Parameter control in evolutionary algorithms," IEEE Trans. Evol. Comput., vol. 3, no. 2, pp. 124–141, 1999.
[6] J. Derrac, S. García, D. Molina and F. Herrera, "A practical tutorial on the use of nonparametric statistical tests as a methodology for comparing evolutionary and swarm intelligence algorithms," Swarm Evol. Comput., vol. 1, no. 1, pp. 3–18, 2011.
