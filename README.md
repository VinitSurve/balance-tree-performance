# Case Study 37: Balanced Search Tree Performance

An MCA Data Structures and Algorithms (DSA) case study comparing an ordinary unbalanced Binary Search Tree (`BST`) against a self-balancing `AVLTree` across random, sorted, and mixed workloads.

## Project Structure

```text
balanced-tree-performance/
├── app/
│   ├── __init__.py
│   ├── node.py                  # Node (BST) and AVLNode (AVL with height)
│   ├── bst.py                   # Unbalanced BST baseline + ordering validator
│   └── avl.py                   # AVL tree (LL, RR, LR, RL rotations + validator)
├── tests/
│   ├── test_bst.py              # BST unit, edge-case, invariant, and oracle tests
│   └── test_avl.py              # AVL rotation, edge-case, stress, and oracle tests
├── benchmarks/
│   └── run_benchmarks.py        # Reproducible timing, memory, height, and graph runner
├── presentation/
│   ├── presentation.pptx        # 4-slide presentation deck
│   └── presentation.pdf         # Exported 4-page presentation PDF
├── reports/
│   ├── algorithm_design.md      # Problem spec, pseudocode, proofs, and RB comparison
│   ├── algorithm_design.pdf     # Exported PDF of algorithm design document
│   ├── benchmark_report.md      # 5–7 page analysis report with actual results
│   ├── benchmark_report.pdf     # Exported 5–7 page PDF of benchmark report
│   ├── benchmark_results.csv    # Raw measured outputs (48 configurations)
│   ├── runtime_comparison.png   # 4-workload median runtime graph
│   └── height_memory_comparison.png
└── README.md
```

## Documents & Submission Deliverables

- **Algorithm Design:** [algorithm_design.md](reports/algorithm_design.md) | [algorithm_design.pdf](reports/algorithm_design.pdf)
- **Benchmark & Analysis Report:** [benchmark_report.md](reports/benchmark_report.md) | [benchmark_report.pdf](reports/benchmark_report.pdf)
- **Raw Benchmark CSV & Graphs:** [benchmark_results.csv](reports/benchmark_results.csv), [runtime_comparison.png](reports/runtime_comparison.png), [height_memory_comparison.png](reports/height_memory_comparison.png)
- **Presentation (4 Slides):** [presentation.pptx](presentation/presentation.pptx) | [presentation.pdf](presentation/presentation.pdf)

## Key Design Decisions

- **Duplicate-Key Policy:** Duplicate insertions are ignored (set semantics).
- **Height Convention:** Empty subtree (`None`) has height `0`; a single leaf node has height `1`.
- **Recursion Limit:** CPython's default recursion limit (`1000`) is never modified; `RecursionError` on large sorted BST inputs (`N >= 2000`) is handled gracefully and recorded in benchmark results.

## Quick Start

### Prerequisites

- Python 3.10+ (tested on Python 3.14.7)
- `matplotlib` (only required to run `benchmarks/run_benchmarks.py` for graph generation; unit tests use Python's standard library only)

```bash
pip install matplotlib
```

### Run Unit Tests

```bash
python3 -m unittest discover -s tests -v
```

### Run Reproducible Benchmarks

```bash
python3 benchmarks/run_benchmarks.py
```

This executes 5 trials per configuration across `N ∈ {100, 250, 500, 800, 2000, 5000}` for `random`, `sorted_asc`, `sorted_desc`, and `mixed` workloads, measures `tracemalloc` peak memory, checks invariants and `set` oracle equivalence, and writes `reports/benchmark_results.csv` and both comparison charts in `reports/`.

## Summary of Results

- **Unit Tests:** **21 BST tests + 22 AVL tests = 43 tests** pass, 0 failures.
- **Random & Mixed Workloads (`N = 5000`):** BST is ~2.7x–3.1x faster due to lower per-node constant overhead (`4.01 ms` vs. `10.87 ms` random; `3.40 ms` vs. `10.62 ms` mixed).
- **Sorted Workloads (`N = 800`):** BST degrades to height `800` and slows down to `19.63 ms` (ascending) / `17.23 ms` (descending), whereas AVL takes `1.34 ms` / `1.30 ms` (**14.6x / 13.3x faster**) with height `10`.
- **Scalability (`N >= 2000` sorted):** Unbalanced recursive BST raises `RecursionError`, while AVL completes `N = 5000` in `~10.0–10.3 ms` at height `13` with only `+8.3%` peak memory overhead.
