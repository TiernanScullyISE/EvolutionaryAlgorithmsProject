# Module structure

Follow the arrows from an experiment to the saved evidence. Each route uses the same GA engine and benchmark definitions.

```mermaid
flowchart TB
    Demo["experiments/demo.py<br/>Interview comparison"]
    Runner["experiments/runner.py<br/>Main and published-budget runs"]
    Sensitivity["experiments/sensitivity.py<br/>Starting-step runs"]
    Functions["benchmarks/functions.py<br/>Objective and bounds"]
    Engine["ga/engine.py<br/>Runs the GA"]
    Baselines["baselines/<br/>Random search and hill climbing"]
    Internals["ga/settings.py and ga/operators.py<br/>Defaults and operators"]
    Evidence["results/<br/>Run CSVs and convergence histories"]
    Analysis["analysis/report.py and analysis/paired.py<br/>Summaries, plots and paired tests"]

    Demo -->|"calls for live runs"| Runner
    Runner -->|"looks up"| Functions
    Sensitivity -->|"looks up"| Functions
    Runner -->|"runs both GA variants"| Engine
    Runner -->|"runs reference methods"| Baselines
    Sensitivity -->|"changes the starting step"| Engine
    Engine -->|"uses"| Internals
    Runner -->|"saves"| Evidence
    Sensitivity -->|"saves via the runner's helper"| Evidence
    Evidence -->|"input to"| Analysis
```

The six shared inputs are the objective callable, dimension, lower and upper bounds, seed and maximum evaluations. Each optimiser returns the best vector, its score, the evaluation count, the history and the seed. The GA accepts optional settings. The demo prints its live results in the terminal and reads the saved main run CSV separately for the 30-run medians.
