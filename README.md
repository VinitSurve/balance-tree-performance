# Case Study 37: Balanced Search Tree Performance

An MCA Data Structures and Algorithms (DSA) case study comparing two tree-based search structures in Python:

- **Unbalanced Binary Search Tree (`BST`):** A simple tree that puts smaller keys on the left and larger keys on the right, without fixing imbalance.
- **Self-Balancing AVL Tree (`AVLTree`):** A BST that tracks node heights and performs fast pointer swaps (called *rotations*) so the tree never becomes skewed.

An ordinary `BST` typically achieves expected `O(log n)` lookup and insertion time when keys arrive in random order, but it degrades to a straight chain of height `N` (`O(n)` per operation) when keys arrive already sorted. This project tests both trees across random, sorted, and mixed workloads.

## Project Structure

```text
balanced-tree-performance/
├── app/
│   ├── __init__.py
│   ├── node.py                  # Node (BST) and AVLNode (AVL with cached height)
│   ├── bst.py                   # Unbalanced BST baseline + ordering validator
│   └── avl.py                   # AVL tree (LL, RR, LR, RL rotations + validator)
├── tests/
│   ├── test_bst.py              # BST unit, edge-case, invariant, and oracle tests
│   └── test_avl.py              # AVL rotation, edge-case, stress, and oracle tests
├── benchmarks/
│   └── run_benchmarks.py        # Reproducible timing, memory, height, and graph runner
├── examples/
│   └── demo.py                  # Side-by-side practical BST vs. AVL demo
├── presentation/
│   ├── presentation.pptx        # 4-slide presentation deck
│   └── presentation.pdf         # Exported 4-page presentation PDF
├── reports/
│   ├── algorithm_design.md      # Problem spec, pseudocode, proofs, and RB comparison
│   ├── algorithm_design.pdf     # Exported PDF of algorithm design document
│   ├── benchmark_report.md      # 5–7 page analysis report with actual results
│   ├── benchmark_report.pdf     # Exported 5–7 page PDF of benchmark report
│   ├── project_report.md        # Complete standalone MCA case study project report
│   ├── project_report.pdf       # Exported PDF of complete project report
│   ├── source_code.pdf          # Formatted PDF of main code, tests, and outputs
│   ├── benchmark_results.csv    # Raw measured outputs (48 configurations)
│   ├── runtime_comparison.png   # 4-workload median runtime graph
│   └── height_memory_comparison.png
└── README.md
```

## Documents & Submission Deliverables

- **Project Report (Complete):** [project_report.md](reports/project_report.md) | [project_report.pdf](reports/project_report.pdf)
- **Source Code & Tests PDF:** [source_code.pdf](reports/source_code.pdf)
- **Algorithm Design:** [algorithm_design.md](reports/algorithm_design.md) | [algorithm_design.pdf](reports/algorithm_design.pdf)
- **Benchmark & Analysis Report:** [benchmark_report.md](reports/benchmark_report.md) | [benchmark_report.pdf](reports/benchmark_report.pdf)
- **Raw Benchmark CSV & Graphs:** [benchmark_results.csv](reports/benchmark_results.csv), [runtime_comparison.png](reports/runtime_comparison.png), [height_memory_comparison.png](reports/height_memory_comparison.png)
- **Presentation (4 Slides):** [presentation.pptx](presentation/presentation.pptx) | [presentation.pdf](presentation/presentation.pdf)

## Key Design Decisions

- **Duplicate-Key Policy:** Duplicate keys are ignored (like a mathematical set, each key is stored at most once).
- **Height Convention:** An empty subtree (`None`) has height `0`, and a single leaf node has height `1`.
- **Recursion Limit:** Python's default call-stack limit (`1000` nested calls) is left unchanged. When sorted BST inputs exceed that depth (`N >= 2000`), `RecursionError` is caught cleanly and recorded instead of crashing the benchmark.

## Quick Start

### Prerequisites

- Python 3.10+ (tested on Python 3.14.7)
- `matplotlib` (needed only if you want to run `benchmarks/run_benchmarks.py` and redraw the graphs; the unit tests use Python's standard library only)

```bash
pip install matplotlib
```

### Run Unit Tests

```bash
python3 -m unittest discover -s tests -v
```

### Run Practical Demo (with Expected Output)

```bash
python3 examples/demo.py
```

Expected output:

```text
BST: [20, 30, 40, 50, 60, 70, 80]
AVL: [20, 30, 40, 50, 60, 70, 80]
BST height: 3
AVL height: 3
BST search 40: True
AVL search 40: True
BST after deletion: [20, 40, 50, 60, 70, 80]
AVL after deletion: [20, 40, 50, 60, 70, 80]
BST valid: True
AVL valid: True
```

### Run Reproducible Benchmarks

```bash
python3 benchmarks/run_benchmarks.py
```

This script runs 5 repeated trials for each configuration across `N ∈ {100, 250, 500, 800, 2000, 5000}` on four workloads (`random`, `sorted_asc`, `sorted_desc`, and `mixed`). It also tracks peak Python memory allocations (`tracemalloc`), checks tree validity against Python's built-in `set` (as a correctness *oracle*), and saves the CSV and PNG charts under `reports/`.

## Summary of Results

- **Unit Tests:** **21 BST tests + 22 AVL tests = 43 tests** pass, 0 failures.
- **Random & Mixed Workloads (`N = 5000`):** Unbalanced `BST` runs ~2.2x–3.1x faster (`4.74 ms` vs. `10.47 ms` random; `3.39 ms` vs. `10.60 ms` mixed) because it skips height updates and balance checks.
- **Sorted Workloads (`N = 800`):** Unbalanced `BST` becomes a single chain of height `800` and slows down to `17.94 ms` (ascending) / `17.61 ms` (descending). `AVLTree` finishes in `1.30 ms` / `1.30 ms` (**13.8x / 13.5x faster**) with height `10`.
- **Scalability (`N >= 2000` sorted):** Recursive `BST` stops on trial 0 with `RecursionError` (`0/5` completed trials), while `AVLTree` completes all `5/5` trials at `N = 5000` in `~10.0–10.3 ms` at height `13` with only `+8.3%` extra traced memory.
