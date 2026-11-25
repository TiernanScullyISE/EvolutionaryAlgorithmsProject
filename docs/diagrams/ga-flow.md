# GA evaluation loop

```mermaid
flowchart TD
    A["Merge defaults with overrides and seed the generator"]
    B["Sample min(population size, budget) vectors"]
    C["Evaluate population and record its best"]
    D{"Budget used or best fitness below target?"}
    E["Copy elite vectors and their cached scores"]
    F["Select parents by tournament"]
    G["Crossover, Gaussian mutation and clipping"]
    H{"Enough children for this generation?"}
    I["Discard any spare child and evaluate the required children"]
    J["Replace population, update best and record history"]
    K["Return best vector, score, evaluation count, history and seed"]

    A --> B --> C --> D
    D -- Yes --> K
    D -- No --> E --> F --> G --> H
    H -- No --> F
    H -- Yes --> I --> J --> D
```

The engine fixes the child quota before breeding. The quota is the smaller of the open population slots and the remaining evaluation budget. The mutation step is computed once per generation from the evaluations used so far.
