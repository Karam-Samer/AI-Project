# Analysis and design diagrams

## Use cases
```mermaid
flowchart LR
  U((User)) --> A[Choose size 4x4 / 6x6 / 9x9]
  U --> B[Enter or load a puzzle]
  U --> C[Choose algorithm and Start]
  U --> D[Pause / Resume / Speed / Skip / Stop]
  U --> E[Compare the three algorithms]
```

## Components
```mermaid
flowchart TD
  GUI[gui] --> MAIN[main.solve / solve_async]
  MAIN --> BT[backtracking]
  MAIN --> GA[genetic_algorithm]
  MAIN --> MA[memetic_algorithm]
  MA --> GA
  MA --> LS[local_search]
  GA --> FIT[fitness]
  BT --> CORE[core: board + validation]
  GA --> CORE
  MA --> CORE
```

## Memetic algorithm flow
```mermaid
flowchart TD
  S[Initial population: each row is a permutation] --> H0[Hill climbing]
  H0 --> Q{fitness = 0 or limit?}
  Q -- yes --> R[Return best board]
  Q -- no --> P[Keep elite, select parents]
  P --> X[Row crossover] --> M[Swap mutation] --> H[Hill climbing] --> Q
```
