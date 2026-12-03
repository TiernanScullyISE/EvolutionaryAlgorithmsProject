# GA evaluation loop

Start at the top and follow the middle branch for one generation. Each call to the objective is counted when an initial candidate or child is scored.

```mermaid
flowchart TD
    A["Merge defaults with overrides and seed the generator"]
    B["Sample min(population size, budget) vectors"]
    C["Evaluate population and record its best"]
    D{"Budget used or best fitness below target?"}
    E["Copy elite vectors and scores<br/>Set the mutation step and child quota"]
    F["Select parents by tournament"]
    G["Crossover, Gaussian mutation and clipping"]
    H{"Enough children for this generation?"}
    I["Discard any spare child<br/>Evaluate children and count the calls"]
    J["Replace population, update best and record history"]
    K["Return best vector, score, evaluation count, history and seed"]

    A --> B --> C --> D
    D -- Yes --> K
    D -- No --> E --> F --> G --> H
    H -- No --> F
    H -- Yes --> I --> J --> D
```

The quota is the smaller of the open population slots and the remaining evaluation budget. The mutation step is computed once per generation from the evaluations used so far. The [250-call example](../design.md#where-the-250-calls-go) shows where the budget goes across the initial population and two batches of children.
