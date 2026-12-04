# AI Usage Declaration

Appendix to the design documentation. One entry per use of an AI tool, following the four points the A2 brief requires:
1. Tool and model.
2. Prompt given and the relevant output (extracts for long outputs).
3. What we kept, changed or rejected.
4. How we validated and refined it.

---

## 2026-11-21 (Jay): Repo review against our plan
- **Tool and model:** Claude Code CLI, Claude Opus 5.5
- **Prompt (extract):** "Explore this repo (it's Tiernan's). Summarise what exists, its structure, and anything that conflicts with the plan above. Change nothing yet. Suggest how to fit our plan into his structure without breaking his work."
- **Output (extract):**
  - The repo had only the initial commit and a one-line `README.md`, so there were no conflicts.
  - It flagged two risks: the local Python is 3.14, not 3.12, and there was a possible evaluation budget mismatch with Yao et al. (1999). The AI said to verify the budget against the paper itself.
  - It suggested a folder layout (`ga/`, `benchmarks/`, `baselines/`, `experiments/`, `analysis/`, `tests/`, `docs/`, `journal/`).
- **Kept / changed / rejected:** Kept the folder layout as our starting point. The Python version and the Yao budget are still open.
- **Validation:** Checked the repo contents and git history by hand. The Yao budget claim is not yet verified against the paper.

## 2026-11-21 (Jay): Unit tests for the GA (`tests/test_ga.py`)
- **Tool and model:** Claude Code CLI, Claude Opus 5.5
- **Prompt (extract):** "tests/test_ga.py (bounds, tournament returns two best, crossover swaps tails, mutation rate 0 changes nothing, same seed gives same result, GA improves on sphere). Make all tests pass."
- **Output (extract):** 12 pytest tests. The 6 requested, plus 6 the AI added:
  - crossover rate 0 copies the parents,
  - the first parent is the tournament winner,
  - mutation step schedule values (fixed and adaptive),
  - the evaluation budget is never exceeded, and the result has the agreed interface,
  - best-so-far never gets worse,
  - the run stops early at the target fitness.
- **Kept / changed / rejected:** Kept all 12 tests unchanged.
- **Validation:**
  - All 12 pass (`python3 -m pytest`).
  - Read each test to confirm it checks the behaviour named in our design.
  - The tests use an inline sphere function so they don't depend on the benchmarks module.

## 2026-11-25 (Jay and Tiernan): Shortlisting papers for the literature review
- **Tool and model:** Claude Code CLI, Claude Opus 5.5
- **Prompt (extract):** We gave keywords for our topic and asked the AI to search the literature and shortlist the papers most relevant, trustworthy and useful for our project. Keywords: real-valued genetic algorithm, adaptive mutation step size, parameter control, benchmark functions (sphere, Rosenbrock, Rastrigin, Ackley, Griewank), real-coded crossover, comparing evolutionary algorithms, nonparametric statistical tests.
- **Output (extract):** A ranked shortlist of candidate papers, drawn from a search over tens of thousands of papers.
- **Kept / changed / rejected:**
  - Kept:
    - Yao, Liu and Lin (1999): published results and evaluation budgets for our literature comparison.
    - Jamil and Yang (2013): benchmark function survey.
    - Eiben, Hinterding and Michalewicz (1999): parameter control, the basis for our decaying mutation step.
    - Derrac et al. (2011): nonparametric tests for comparing evolutionary algorithms.
    - Eshelman and Schaffer (1993): BLX-alpha crossover.
    - Hansen et al. (2016): COCO performance assessment.
  - Changed: we used the shortlist only to choose what to read. Every claim and number we cite comes from the papers themselves.
- **Validation:**
  - Read each paper we kept and took every number we use from the paper itself, with page or table references (see `docs/literature_notes.md`).
  - Checked each citation's authors, venue, year and DOI against the published source.
  - Where a source disagreed with our setup, we followed the primary source. For example, Jamil and Yang's intervals differ from Yao's Table I, so we used Yao's.
