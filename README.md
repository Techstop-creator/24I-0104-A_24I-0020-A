# LIFELINE: Algorithmic Relief-Command Engine (Phase 2)

**Course:** Design and Analysis of Algorithms (CS/AI)  
**Degree:** BS Artificial Intelligence (AI)  
**Institution:** National University of Computer and Emerging Sciences (FAST-NUCES), Islamabad Campus  
**Group Number:** `66` | **Section:** `AI-A`  
**Team Members:**
* **Member 1:** Irtaza Shahid | Roll No: `24I-0104` | Section: `AI-A`
* **Member 2:** Muhammad Harris | Roll No: `24I-0020` | Section: `AI-A`  
**GitHub Repository:** [https://github.com/Techstop-creator/24I-0104-A_24I-0020-A](https://github.com/Techstop-creator/24I-0104-A_24I-0020-A)

---

## 1. Setup & Dependencies

### Requirements
- **Python:** `3.10+` (verified on Python `3.13.1`)
- **External Libraries:**
  - `openpyxl` — reads and writes `.xlsx` workbooks (`cases.xlsx`, `results/results.xlsx`)
  - `matplotlib` & `numpy` — generates runtime, memory, quality, and asymptotic scaling plots
  - `reportlab` — compiles the final project report (`report.pdf`)
- **Standard Library Only (Core Solvers & Tests):** All 9 decision modules (`src/modules/mod_a_*.py` through `mod_i_*.py`), data loader (`src/data_loader.py`), validation layer (`src/validation.py`), campaign coordinator (`src/campaign.py`), and test suite (`tests/`) rely strictly on Python built-ins (`math`, `heapq`, `collections`, `bisect`, `itertools`, `random`, `time`, `tracemalloc`, `unittest`).

### Installation
```bash
pip install openpyxl matplotlib numpy reportlab
```

---

## 2. Run Commands

### A. Run the Complete Campaign Coordinator (Single-Command Engine)
Loads `cases.xlsx`, validates all 50 cases, executes all 9 decision modules (primary and baseline), measures wall-clock latency & peak memory, and writes `results/results.csv`:
```bash
python -m src.campaign --input cases.xlsx --out-csv results/results.csv
```
Optional flags:
- `--no-mem` to skip `tracemalloc` memory profiling for fast execution
- `--cases 66-00 66-47 66-48` to run specific case IDs

### B. Run Full Experiments, Plots, Tables, Sample Outputs & Prediction Log
Reproduces all metrics (`results/results.csv`, `results/results.xlsx`), charts (`results/plots/*.png`), comparison tables (`results/comparison_tables/*`), sample logs (`results/sample_outputs/*`), and `prediction_log.md`:
```bash
python -m src.run_experiments
```

### C. Run the Complete Test Suite (Unit, Integration, Reference & Fault-Injection)
```bash
python -m unittest discover -s tests -v
```
*(All 24 tests across `test_unit.py`, `test_reference.py`, `test_integration.py`, and `test_fault.py` pass.)*

### D. Reproduce Input Dataset (`cases.xlsx`) & Phase 1 Validation Audit
```bash
python generator/main.py --seed 66 --output cases.xlsx
python validator/validator.py cases.xlsx
```

---

## 3. Directory Structure

```text
24I-0104-A_24I-0020-A/
├── README.md                              # Setup, problem definitions, recommendations & limitations
├── prediction_log.md                      # 50-case decision & prediction log across Modules A–I
├── report.pdf                             # Final Phase 2 technical evaluation report
├── cases.xlsx                             # Master 50-case workbook (20 sheets, seed 66)
├── members.txt                            # Official team roster & section
├── repository.txt                         # GitHub repository URL
├── src/
│   ├── data_loader.py                     # 20-sheet openpyxl parser into structured CaseData dicts
│   ├── validation.py                      # Input precondition & topology validator (ValidationError)
│   ├── campaign.py                        # Campaign coordinator (timing + tracemalloc + CSV writer)
│   ├── run_experiments.py                 # Experiment suite, charts, tables & prediction log builder
│   └── modules/
│       ├── mod_a_inventory.py             # Module A: 0/1 Knapsack DP (GCD-scaled) vs Greedy ratio
│       ├── mod_b_routing.py               # Module B: Dijkstra + wave closures vs BFS fewest-roads
│       ├── mod_c_scheduling.py            # Module C: Weighted Interval DP vs Greedy EFT
│       ├── mod_d_queue.py                 # Module D: Binary Max-Heap vs Unsorted linear scan
│       ├── mod_e_radio.py                 # Module E: KMP + Wagner-Fischer + Huffman vs Naive/6-bit
│       ├── mod_f_network.py               # Module F: Kruskal MST + DSU vs BFS Spanning Tree
│       ├── mod_g_chains.py                # Module G: Matrix Chain DP & Drum Cut DP vs Greedy/Seq
│       ├── mod_h_hard.py                  # Module H: DPLL 3-SAT, Bitset SubsetSum, TSP, Vertex Cover
│       └── mod_i_nearest.py               # Module I: Closest Pair D&C & Karatsuba vs O(n^2)/O(D^2)
├── tests/
│   ├── test_unit.py                       # Handcrafted unit & edge-case tests per module
│   ├── test_reference.py                  # Exact verification against all 20 Tier-S claims & traps
│   ├── test_integration.py                # End-to-end multi-tier campaign & CSV export verification
│   └── test_fault.py                      # Fault-injection tests + broken workbook rejection
├── results/
│   ├── results.csv                        # Raw benchmark measurements (450 module runs)
│   ├── results.xlsx                       # Multi-sheet summary workbook
│   ├── plots/                             # 4 publication-grade runtime, memory & scaling figures
│   ├── comparison_tables/                 # Module summary, tier scaling & trap audit tables
│   └── sample_outputs/                    # Detailed outputs for Tier S, M, L & X cases
├── generator/                             # Deterministic 50-case dataset generator (seed 66)
└── validator/                             # Zero-trust Phase 1 dataset validator & broken copies
```

---

## 4. Formal Problem Definitions & Implemented Algorithms

| Module | Problem Definition | Primary Algorithm & Complexity | Baseline Algorithm & Complexity |
| :--- | :--- | :--- | :--- |
| **A. Relief Inventory** | Given $N$ indivisible crates $(w_i, v_i)$ and truck capacity $W$, choose $S \subseteq \{1..N\}$ maximizing $\sum_{i \in S} v_i$ subject to $\sum_{i \in S} w_i \le W$. | **0/1 Knapsack DP** with $\gcd$ weight scaling & backtracking: $O(N \cdot W/g)$ time, $O(N \cdot W/g)$ bool trace. | **Greedy Density** (`v_i / w_i` descending): $O(N \log N)$. |
| **B. Route Planning** | Given road graph $(V, E)$, HQ node `0`, node penalties $p(v)$, edge minutes $m(u,v)$, and cumulative closure waves $W_k$, find cheapest routes to targets $u \to v$ with step cost $m(u,v) + p(v)$ and track reachability. | **Dijkstra (Min-Heap)** across Wave $0..K$: $O(K(V+E)\log V)$. | **Unweighted BFS** (fewest hops evaluated under true step costs): $O(V+E)$. |
| **C. Rescue Scheduling** | Given $M$ rescue intervals $[s_i, f_i)$ with values $v_i$ (`0 <= s < f <= 1440`), select pairwise compatible windows ($f_i \le s_j$) maximizing total value (and count). | **Weighted Interval DP** + `bisect_right` predecessor search: $O(M \log M)$. | **Greedy Earliest Finish Time (EFT)**: $O(M \log M)$ (optimizes count only). |
| **D. Emergency Queue** | Process $A$ alarms arriving at non-decreasing ticks with urgency $p \in [1, 10]$; release 1 highest-priority alarm per tick (FIFO tie-break on arrival tick & ID). | **Binary Max-Heap** (`heapq` with `(-prio, tick, id)`): $O(A \log A)$. | **Unsorted Linear Scan**: $O(A^2)$. |
| **E. Radio Logs** | (1) Find all overlapping positions of 6 patterns in log of length $N$; (2) compute min edit distance & script between two reports; (3) minimize prefix-free encoding bits. | **KMP** $O(N+P)$, **Wagner-Fischer DP** $O(L_1 L_2)$, **Huffman Tree** $O(S \log S)$. | **Naive Search** $O(N \cdot P)$, **Positional Diff**, **Fixed 6-bit Code**. |
| **F. Network Planning** | Connect all reachable locations in $(V, E)$ minimizing total cable weight $\sum c(e)$ (plus post-wave spanning forest). | **Kruskal MST + DSU** (path compression + union by rank): $O(E \log E)$. | **BFS Spanning Tree** from HQ: $O(V+E)$. |
| **G. Chains & Cuts** | (1) Minimize scalar multiplications across $n$ pipeline matrices; (2) cut cable drum of length $L$ for maximum revenue given non-linear prices. | **Matrix Chain 2D DP** $O(n^3)$ & **Unbounded Drum Cutting DP** $O(L^2)$. | **Left-to-Right Sequential** $O(n)$ & **Greedy Density Cutting**. |
| **H. Hard Planning** | Solve (1) **3-SAT** safety switches, (2) **Subset Sum** rations, (3) closed Manhattan **TSP**, and (4) **Minimum Vertex Cover** on sensor graph. | **DPLL** (unit prop + pure literal), **Bitset Subset Sum DP**, **Held-Karp / B&B / NN+2-Opt**, **FPT B&B / DegreeGreedy+Prune**. | **Random Walk-100**, **Greedy Largest-First**, **Nearest-Neighbor**, **2-Approx Matching**. |
| **I. Nearest & Checksums** | (1) Find pair of sites at min squared Euclidean distance; (2) multiply two long decimal serial blocks. | **Divide & Conquer Closest Pair** $O(n \log n)$ & **Base-$10^4$ Karatsuba** $O(D^{1.585})$. | **Brute-Force Pairs** $O(n^2)$ & **Grade-School Multiplication** $O(D^2)$. |

---

## 5. Experimental Highlights & Recommendations

### Empirical Verification Summary (`50/50` Cases)
- **Tier-S Exact Claims:** `80 / 80` exact matches verified across `cargo_opt`, `window_count_opt`, `window_value_opt`, `drum_opt`, `tour_opt`, and `cover_min`.
- **Hostile Traps Defeated (`66-46` to `66-49`):**
  - **Case `66-46` (Dock-Order Monotone):** 1,600 crates solved cleanly (`DP=50,572`, `Karatsuba=156.80 ms` vs `Grade-School=700.62 ms`).
  - **Case `66-47` (Best-Looking Crate):** DP achieves optimal `96` while Greedy collapses to `55` (`57.29%` — defeated `<= 60%` trap).
  - **Case `66-48` (Shortest-Looks-Cheapest):** Dijkstra achieves target cost sum `12` (`9.40 ms`), whereas BFS incurs `134` (**11.17x penalty**).
  - **Case `66-49` (Near-Miss 60k Log):** KMP completes in `90.76 ms` vs Naive `456.67 ms` (`5.03x` faster), finding `119,942` overlaps; single-symbol Huffman compresses `360,000` bits to `60,000` (`83.33%` reduction).

### Algorithmic Recommendations
1. **Always Replace Quadratic Queues & Naive Matchers in Production:** In Tier L/X (`A <= 2,957`, `N <= 60,000`), `Binary Max-Heap` runs **47x faster** than unsorted list scans (`5.31 ms` vs `249.31 ms`), and `KMP` runs **5x faster** on adversarial prefix logs.
2. **Use Dynamic Programming Over Greedy for Discrete Resource Packing:** Greedy density loses up to `42.71%` cargo value in Case `66-47` and greedy EFT loses up to `176.6%` potential schedule value under clustered windows, whereas `O(N·W/g)` Knapsack and `O(M log M)` Interval DP guarantee exact optimality with sub-second latency.
3. **Hybrid Exact/Local-Search Thresholds for NP-Hard Problems (Module H):**
   - For **TSP**, exact Held-Karp (`n <= 12`) and Branch-and-Bound (`n <= 16`) guarantee proven optimality under 200 ms on Tiers S/M, while switching cleanly to `NN + 2-Opt` on Tier L/X (`n > 200`) cuts average tour length by `~15%` in under `40 ms`.
   - For **Vertex Cover**, exact FPT branching (`n <= 40`) guarantees `cover_min`, while Degree-Greedy + Redundancy Pruning + 1-for-2 local swaps outperforms 2-Approximation edge matching by ~`45-50%` across all Tier L/X graphs.
   - For **Subset Sum** (`target <= 2,000`) and **3-SAT** (`vars <= 38`), Python arbitrary-precision Bitset DP and DPLL with unit propagation solve **50 / 50** cases exactly in milliseconds.

---

## 6. Known Limitations
1. **Exact Optimality Cutoff on Large NP-Hard Instances (Tier L/X):** For `sites > 16` (up to 251 sites) and `sensor_nodes > 40` (up to 179 nodes), exact exponential search exceeds practical latency bounds; Module H transparently switches to `NN+2Opt` and `DegreeGreedy+Prune+Swap` heuristics (`exact=False`) rather than guaranteeing global optima.
2. **Pseudo-Polynomial Space in 0/1 Knapsack:** While $\gcd$ scaling compresses Case `66-46` (`w=10`) by 10x (`~5 MB` peak), adversarial inputs with co-prime weights and massive capacities ($W > 10^6$) would exceed practical RAM unless rewritten with Hirschberg's divide-and-conquer `O(W)` reconstruction.
3. **DPLL Branch Budget:** While DPLL solved all 50 generated 3-SAT instances (`vars <= 38`) well within `100,000` branches, random unsatisfiable instances near the `4.26` clause-to-variable phase transition at $N > 60$ would require CDCL conflict-clause learning.
4. **Python Interpreter Constant Overhead:** Pure Python implementations of tight nested loops (`Matrix Chain O(n^3)` at `n=177` taking `~146 ms` and `Karatsuba` at `D=6400` taking `~156 ms`) carry interpreter loop overhead; porting hot loops to C/Cython would yield 20–50x raw speedup without changing asymptotic bounds.
5. **Static Wave Independence Assumption:** Module B recomputes Dijkstra per cumulative closure wave independently assuming vehicles start each wave from HQ (`0`) rather than tracking continuous mid-route diversions across wave boundaries.

---

## 7. Author Contributions & Git History

- **Irtaza Shahid (`24I-0104`, Section `AI-A`):** Validation layer (`src/validation.py`), Campaign Coordinator (`src/campaign.py`), Modules A, B, D, F (`mod_a_inventory.py`, `mod_b_routing.py`, `mod_d_queue.py`, `mod_f_network.py`), Phase 2 repository transition.
- **Muhammad Harris (`24I-0020`, Section `AI-A`):** Data loader (`src/data_loader.py`), Modules C, E, G, H, I (`mod_c_scheduling.py`, `mod_e_radio.py`, `mod_g_chains.py`, `mod_h_hard.py`, `mod_i_nearest.py`), Test Suite (`tests/`), Benchmarking & Visualization (`src/run_experiments.py`), Final Report & Prediction Log.

---

## 8. Academic Integrity & References
All source code, benchmark measurements, comparison tables, plots, and prediction logs were generated deterministically from our own implementation on `cases.xlsx`. Classical textbook algorithms follow:
1. Cormen, T. H., Leiserson, C. E., Rivest, R. L., & Stein, C. *Introduction to Algorithms* (4th ed., MIT Press, 2022) — Knapsack DP, Dijkstra, Kruskal DSU, Activity/Interval DP, KMP, Huffman, Matrix Chain & Rod Cutting DP, Closest Pair D&C.
2. Kleinberg, J., & Tardos, E. *Algorithm Design* (Pearson, 2006) — Weighted Interval Scheduling DP, Karatsuba Divide-and-Conquer, NP-Completeness & 2-Opt/FPT Vertex Cover.
3. Davis, M., Logemann, G., & Loveland, D. *A Machine Program for Theorem-Proving* (CACM, 1962) — DPLL SAT procedure.
