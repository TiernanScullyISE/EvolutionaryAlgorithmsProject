# Module structure

The runner and analysis modules are planned. Solid arrows show existing code dependencies. Dashed arrows show planned inputs and outputs.

```mermaid
flowchart TB
    Runner["experiments/ - seeded runner (planned)"]
    Functions["benchmarks/functions.py - objective and bounds"]
    Engine["ga/engine.py - run_ga"]
    Baselines["baselines/ - random search and hill climbing"]
    Settings["ga/settings.py - defaults"]
    Operators["ga/operators.py - initialisation and variation"]
    CSV["Run summaries and evaluation histories"]
    Analysis["analysis/ - statistics and figures (planned)"]

    Runner -. "looks up" .-> Functions
    Runner -. "calls" .-> Engine
    Runner -. "calls" .-> Baselines
    Engine --> Settings
    Engine --> Operators
    Runner -. "writes" .-> CSV
    CSV -. "read by" .-> Analysis
```

The runner passes the same six arguments to each optimiser. The objective is passed as a callable, so the engine and baselines can also use a custom objective. Each returns a best point, score, evaluation count, history and seed. The GA accepts an optional settings override.
