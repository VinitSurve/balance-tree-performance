# Benchmark and Analysis Report — Case Study 37: Balanced Search Tree Performance

**Course:** MCA — Data Structures and Algorithms  
**Case Study No. 37:** Balanced Search Tree Performance  
**Implementations Evaluated:** Unbalanced Binary Search Tree (`BST`) vs. Self-Balancing AVL Tree (`AVLTree`)

---

## 1. Introduction and Problem Definition

Ordered record indexes must support three core operations dynamically: inserting new records, removing obsolete records, and looking up keys by value. An ordinary Binary Search Tree (BST) typically achieves expected `O(log n)` performance under random insertion order, but can degrade to `O(n)` per operation under adversarial sorted insertion. Real-world index keys frequently arrive in sorted or nearly sorted order—for example, sequential invoice numbers, monotonically increasing timestamps, or batch database exports—causing an unbalanced BST to skew into a chain of height `n` and turning `n` insertions or lookups into `Θ(n²)` work.

This report empirically compares an ordinary recursive BST baseline against a self-balancing AVL tree across random, ascending sorted, descending sorted, and mixed operation workloads. The goal is to evaluate not only runtime speedup on adversarial inputs, but also height containment, `tracemalloc` memory overhead, constant-factor costs on random workloads, and recursion-depth limitations in Python.

---

## 2. Implemented Approaches

Both data structures share the same duplicate-key policy (duplicate insertions are ignored, preserving set semantics) and the same node-count height convention (`height(None) = 0`, `height(leaf) = 1`).

1. **Unbalanced BST (`app/bst.py`, `app/node.py`):**
   Uses `Node(key)` with `left` and `right` child references. Supports recursive `insert`, `search`, `delete` (using inorder successor replacement for two-child nodes), `inorder`, `height`, and `is_valid` (verifying strict `(min_value, max_value)` ordering bounds across every subtree).

2. **AVL Tree (`app/avl.py`, `app/node.py`):**
   Uses `AVLNode(key)` which adds an integer `height` attribute initialized to `1`. After every recursive `insert` or `delete`, the node updates its cached height and invokes `_rebalance()`, which checks the balance factor `BF = height(left) - height(right)` and applies the appropriate Left-Left (right rotation), Right-Right (left rotation), Left-Right (double rotation), or Right-Left (double rotation) fix whenever `|BF| > 1`.

---

## 3. Experimental Environment

All benchmarks were executed on a single quiet machine under consistent conditions with no modifications to Python's default recursion limit:

| Parameter | Specification |
| :--- | :--- |
| **Processor** | Apple M5 (`arm64`) |
| **System Memory** | 16 GB RAM |
| **Operating System** | macOS 27.2.1 (`Darwin 27.2.0`, Build `26B131`) |
| **Python Runtime** | Python 3.14.7 |
| **Recursion Limit** | `1000` (CPython default; unchanged) |
| **Timing Method** | `time.perf_counter()`, 5 independent trials per setup (median & mean reported) |
| **Memory Method** | `tracemalloc.get_traced_memory()` in a separate untimed pass |
| **Graphing Library** | `matplotlib 3.11.2` |
| **Reproducibility Seeds** | `BASE_SEED = 2026`, trial seeds `2026 .. 2030` |

---

## 4. Workloads and Methodology

To measure both reliability at modest sizes and asymptotic divergence at scale, six input sizes were tested: `N ∈ {100, 250, 500, 800, 2000, 5000}`. Sizes up to `800` complete safely within CPython's 1000-frame stack limit for both trees, whereas `N ∈ {2000, 5000}` expose how recursive unbalanced BST fails on sorted streams while AVL scales smoothly.

Four workloads were benchmarked via `benchmarks/run_benchmarks.py`:

1. **`random` (Randomly Ordered Keys):** Insert `N` shuffled unique keys `[0 .. N-1]`, then perform `N` shuffled lookups (~50% hits, ~25% misses below `0`, ~25% misses above `N-1`).
2. **`sorted_asc` (Ascending Sorted Keys — Adversarial):** Insert keys `0, 1, ..., N-1` in strictly increasing order, followed by `N` symmetric lookups.
3. **`sorted_desc` (Descending Sorted Keys — Adversarial):** Insert keys `N-1, ..., 1, 0` in strictly decreasing order, followed by `N` symmetric lookups.
4. **`mixed` (Mixed Index Operations):** Pre-populate `N/2` random unique keys, then execute `N` random operations (40% insert, 25% delete, 35% search) over `[0 .. 2N-1]`.

All operation lists were generated prior to starting `time.perf_counter()` so RNG work did not pollute tree timings. Peak memory (`tracemalloc`) and full correctness validation (`tree.is_valid()` plus `tree.inorder() == sorted(oracle)` against a Python `set`) ran in separate passes after timing so instrumentation overhead never skewed runtime measurements.

---

## 5. Correctness Verification Results

Before and alongside benchmarking, the automated `unittest` suite verified every structural invariant and edge case:

- **Unit Test Suite (`python3 -m unittest discover -s tests -v`):** **43 passed, 0 failed** (`21` BST tests in `tests/test_bst.py` and `22` AVL tests in `tests/test_avl.py`).
- **Covered Edge Cases:** Empty tree, single-node tree, duplicate insertions ignored, missing-key search and deletion, leaf deletion, one-child (left-only and right-only) deletion, two-child deletion (root and non-root), root deletion across all child counts, sorted/reverse-sorted chains, zigzag LR/RL sequences, cascading deletion rotations, and invalid-tree rejection (bad ordering, stale cached height, violated balance factor).
- **Per-Operation Oracle Checks:** Dedicated randomized sequences of 150–200 mixed operations compared `search()` and `inorder()` against Python's `set` after every single operation, asserting `is_valid()` at every step.
- **Benchmark Correctness:** Every benchmark configuration that completed without `RecursionError` reported `PASS` against both `is_valid()` and the `set` oracle (`reports/benchmark_results.csv`).

---

## 6. Actual Benchmark Results

All numbers below are directly measured outputs saved in `reports/benchmark_results.csv`.

### Table 1: Random and Mixed Workload Runtime Comparison (Median ms across 5 trials)

| Size (N) | Random: BST (ms) | Random: AVL (ms) | Random Ratio (AVL/BST) | Mixed: BST (ms) | Mixed: AVL (ms) | Mixed Ratio (AVL/BST) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 100 | 0.0472 | 0.1188 | 2.52x | 0.0477 | 0.1370 | 2.87x |
| 250 | 0.1298 | 0.3298 | 2.54x | 0.1104 | 0.3421 | 3.10x |
| 500 | 0.2744 | 0.7573 | 2.76x | 0.2520 | 0.7557 | 3.00x |
| 800 | 0.4843 | 1.3175 | 2.72x | 0.4334 | 1.3043 | 3.01x |
| 2000 | 1.4887 | 3.9244 | 2.64x | 1.1969 | 3.6802 | 3.07x |
| 5000 | 4.0141 | 10.8668 | 2.71x | 3.3992 | 10.6203 | 3.12x |

### Table 2: Ascending and Descending Sorted Workloads (Median ms across 5 trials)

| Size (N) | Sorted Asc: BST (ms) | Sorted Asc: AVL (ms) | Asc Speedup (BST/AVL) | Sorted Desc: BST (ms) | Sorted Desc: AVL (ms) | Desc Speedup (BST/AVL) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 100 | 0.2199 | 0.1202 | 1.83x | 0.1997 | 0.1173 | 1.70x |
| 250 | 1.4619 | 0.3602 | 4.06x | 1.3033 | 0.3355 | 3.88x |
| 500 | 6.9728 | 0.7970 | 8.75x | 6.2807 | 0.7428 | 8.46x |
| 800 | 19.6299 | 1.3421 | 14.63x | 17.2275 | 1.3001 | 13.25x |
| 2000 | `RecursionError` | 3.7149 | AVL succeeds | `RecursionError` | 3.5555 | AVL succeeds |
| 5000 | `RecursionError` | 10.2611 | AVL succeeds | `RecursionError` | 9.9769 | AVL succeeds |

### Table 3: Final Tree Height and Peak Memory Usage (`tracemalloc`)

| Size (N) | BST Height (Random) | AVL Height (Random) | BST Height (Sorted Asc) | AVL Height (Sorted Asc) | BST Peak Mem (Random, KiB) | AVL Peak Mem (Random, KiB) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 100 | 12 | 8 | 100 | 7 | 9.66 | 10.44 |
| 250 | 15 | 10 | 250 | 8 | 23.66 | 25.61 |
| 500 | 18 | 11 | 500 | 9 | 47.03 | 50.94 |
| 800 | 20 | 11 | 800 | 10 | 75.09 | 81.34 |
| 2000 | 24 | 14 | `RecursionError` | 11 | 187.62 | 203.25 |
| 5000 | 30 | 15 | `RecursionError` | 13 | 468.83 | 507.89 |

---

## 7. Visual Comparison Graphs

![BST vs. AVL Runtime Comparison](runtime_comparison.png)

*Figure 1: Median runtime comparison (5 trials) across all four workloads. On random and mixed workloads, BST exhibits lower constant overhead (~2.7x–3.1x faster), whereas on ascending and descending sorted workloads BST grows quadratically and hits `RecursionError` by N = 2000 while AVL remains smooth and nearly linear in N log N.*

![BST vs. AVL Height and Memory Comparison](height_memory_comparison.png)

*Figure 2: Final tree height (left) and `tracemalloc` peak memory on the random workload (right). Under sorted input, BST height grows linearly as h = N, while AVL keeps height strictly logarithmic (h = 13 at N = 5000).*

---

## 8. Theoretical vs. Observed Complexity Analysis

1. **Adversarial Sorted Workloads (`Θ(n²)` vs. `Θ(n log n)`):**
   In `sorted_asc`, increasing `N` by `8×` from `100` to `800` causes BST median time to jump from `0.2199 ms` to `19.6299 ms` — an **89.3×** increase, closely tracking quadratic growth (`8² = 64×` plus Python function-call stack growth). Over the exact same `8×` input increase (`100` to `800`), AVL median time grows from `0.1202 ms` to `1.3421 ms` — only **11.2×**, matching `Θ(n log n)` scaling (`8 × log₂(800) / log₂(100) ≈ 8 × 1.45 = 11.6×`).

2. **Random and Mixed Workloads (Constant-Factor Trade-off):**
   For random inputs, BST has expected height `O(log n)` (observed height `30` at `N = 5000`). Because BST performs no `_update_height()` or `_balance_factor()` calls on recursive returns, BST ran `2.71x` faster than AVL at `N = 5000` on `random` (`4.0141 ms` vs. `10.8668 ms`) and `3.12x` faster on `mixed` (`3.3992 ms` vs. `10.6203 ms`). Crucially, AVL's runtime across all four workloads at `N = 5000` stayed within a tight band (`9.98 ms` to `10.87 ms`), confirming **input-order independence**.

3. **Worst-Case Prediction:**
   Neither structure is universally faster across all inputs: BST wins by constant factors when key distributions are guaranteed random, whereas AVL eliminates worst-case degradation and dominates as soon as sorted order or skewness occurs (beating BST by `14.63x` at `N = 800` and remaining operational at `N = 5000`).

---

## 9. Memory and Height Observations

1. **Height Discipline:**
   At `N = 5000`, AVL achieved height `15` on random keys, `14` on mixed operations, and `13` on sorted keys (because sorted insertion continuously rebalances into near-complete binary trees, approaching `⌈log₂(5001)⌉ = 13`). In contrast, random BST reached height `30` (double AVL's height), and sorted BST hit `h = N` until crashing at `RecursionError`.

2. **Memory Overhead (`tracemalloc`):**
   At `N = 5000` (random workload), peak memory was `468.83 KiB` for BST and `507.89 KiB` for AVL—an increase of `39.06 KiB` (+8.3%, or approximately `8.0 bytes` per node). This small, predictable difference reflects the extra `height` integer stored on each `AVLNode` instance. Both trees scale linearly at `O(n)` memory.

---

## 10. Limitations

1. **Whole-Workload Timing:** Reported runtimes measure complete workloads (build plus lookups, or pre-population plus mixed operations), not isolated per-operation insertion, deletion, and search timings.
2. **Limited Trial Count:** Five trials per configuration provide a useful coursework comparison across workloads and sizes, but offer limited statistical confidence for tighter variance estimates.
3. **No Separate Warm-Up Runs:** Measurements do not exclude an initial warm-up run, so minor first-run interpreter or CPU cache effects can be present in raw trial timings (partially mitigated by reporting the median).
4. **Traced Allocations vs. Physical Footprint (`tracemalloc`):** `tracemalloc` measures traced Python object allocations within the benchmarked block rather than the complete physical memory footprint (RSS) of the interpreter process.
5. **CPython Recursion Depth (`1000`):** Keeping standard recursive implementations without altering `sys.setrecursionlimit()` prevents unbalanced BST from scaling past ~990 sorted keys. Converting `BST` to iterative traversal would prevent `RecursionError`, though BST would still suffer `Θ(n²)` runtime.
6. **In-Memory Integer Keys & Uniform Mixed Stream:** Benchmarks evaluated integer keys (`int`) in memory (`N <= 5000`), and the `mixed` workload used uniform random keys; a mixed stream containing sorted bursts would degrade BST further than Table 1 shows.

---

## 11. Conclusion and Recommendation

The experiments confirm the core thesis of Case Study 37: an unbalanced BST is simple and slightly faster (`~2.7x–3.1x`) when input keys are strictly random, because it avoids height tracking and rotations. However, that advantage vanishes immediately under sorted or adversarial arrival: by `N = 800`, BST degrades to height `800` and runs `13x–15x` slower than AVL, and by `N = 2000` recursive BST collapses with `RecursionError`.

Meanwhile, the AVL tree preserves strict balance (`|BF| <= 1`) across all workloads, holds height at `13–15` even at `N = 5000`, runs in consistent `~10 ms` regardless of input ordering, and adds only `~8.3%` traced Python allocation overhead.

**Recommendation:** For any general-purpose record index where arrival order cannot be guaranteed random—especially indexes receiving sequential IDs or time-ordered keys—**use a self-balancing tree rather than an unbalanced BST**. Between balanced alternatives, AVL's tighter worst-case height bound (`<= 1.44 * log₂(n + 2)`) can benefit lookup-heavy workloads, while Red-Black trees can be advantageous for write-heavy workloads; actual runtime performance depends on implementation overhead and workload characteristics.
