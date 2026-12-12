# Benchmark and Analysis Report — Case Study 37: Balanced Search Tree Performance

**Course:** MCA — Data Structures and Algorithms  
**Case Study No. 37:** Balanced Search Tree Performance  
**Implementations Evaluated:** Unbalanced Binary Search Tree (`BST`) vs. Self-Balancing AVL Tree (`AVLTree`)

---

## 1. Introduction and Problem Definition

An ordered record index must handle three frequent operations: adding new records, deleting old records, and searching for keys. An ordinary Binary Search Tree (`BST`) typically achieves expected `O(log n)` time per operation when keys arrive in random order. However, when keys arrive in sorted order—such as auto-incrementing IDs or sequential timestamps—every new key goes down the same branch. The tree turns into a skewed chain of height `n`, making `n` insertions or lookups take `Θ(n²)` total time.

This report compares an ordinary recursive `BST` baseline against a self-balancing `AVLTree` across random, sorted, and mixed workloads. It evaluates runtime speed, tree height, traced memory usage (`tracemalloc`), constant-factor overhead on random inputs, and recursion-depth limits in Python.

---

## 2. Implemented Approaches

Both trees ignore duplicate keys (keeping unique keys, like a Python `set`) and use the same height definition: `height(None) = 0` for an empty subtree and `height(leaf) = 1` for a single node.

1. **Unbalanced BST (`app/bst.py`, `app/node.py`):**
   Each `Node` stores a `key` plus `left` and `right` child links. It supports recursive `insert`, `search`, `delete` (using the smallest key in the right subtree, called the *inorder successor*, when deleting a two-child node), `inorder`, `height`, and `is_valid` (checking strict `(min_value, max_value)` key bounds).

2. **AVL Tree (`app/avl.py`, `app/node.py`):**
   Each `AVLNode` adds an integer `height` field starting at `1`. After every `insert` or `delete`, the node updates its cached height and computes its *balance factor* (`BF = height(left) - height(right)`). Whenever `|BF| > 1`, `_rebalance()` fixes the skew using Left-Left (right rotation), Right-Right (left rotation), Left-Right (double rotation), or Right-Left (double rotation).

---

## 3. Experimental Environment

All benchmarks ran on the same idle machine without changing Python's default recursion limit (`1000`):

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

Six input sizes were tested: `N ∈ {100, 250, 500, 800, 2000, 5000}`. Sizes up to `800` stay within Python's 1000-frame recursion limit for both trees, while `N ∈ {2000, 5000}` show how an unbalanced recursive BST fails on sorted inputs as AVL continues to scale smoothly.

Four workloads were run via `benchmarks/run_benchmarks.py`:

1. **`random` (Random Keys):** Insert `N` shuffled unique keys `[0 .. N-1]`, then run `N` shuffled lookups (~50% existing hits, ~25% misses below `0`, ~25% misses above `N-1`).
2. **`sorted_asc` (Ascending Sorted Keys — Adversarial):** Insert keys `0, 1, ..., N-1` in increasing order, then run `N` symmetric lookups.
3. **`sorted_desc` (Descending Sorted Keys — Adversarial):** Insert keys `N-1, ..., 1, 0` in decreasing order, then run `N` symmetric lookups.
4. **`mixed` (Mixed Index Operations):** Pre-insert `N/2` random unique keys, then run `N` random operations (40% insert, 25% delete, 35% search) over `[0 .. 2N-1]`.

All operation lists were built before starting `time.perf_counter()` (Python's high-resolution timer) so random-number generation never affected timings. Peak memory (`tracemalloc`) and correctness checks (`tree.is_valid()` plus comparing `tree.inorder()` against a Python `set` *oracle*) ran in separate passes after timing so measurement overhead never slowed down the timed runs.

---

## 5. Correctness Verification Results

Before benchmarking, the automated `unittest` suite verified every tree rule and edge case:

- **Unit Test Suite (`python3 -m unittest discover -s tests -v`):** **43 passed, 0 failed** (`21` BST tests in `tests/test_bst.py` and `22` AVL tests in `tests/test_avl.py`).
- **Covered Edge Cases:** Empty tree, single-node tree, ignored duplicates, missing-key search and delete, leaf delete, one-child (left-only and right-only) delete, two-child delete (root and non-root), root delete across all child counts, sorted/reverse-sorted chains, zigzag LR/RL rotations, cascading delete rotations, and invalid-tree detection (wrong order, stale height, balance violation).
- **Per-Operation Oracle Checks:** Randomized tests of 150–200 mixed steps checked `search()`, `inorder()`, and `is_valid()` against Python's `set` after every single step.
- **Benchmark Correctness:** Every benchmark setup that finished without hitting `RecursionError` completed all `5/5` trials (`completed_trials = 5`) and passed both `is_valid()` and the `set` oracle (`PASS` in `reports/benchmark_results.csv`). The four `sorted_asc` and `sorted_desc` BST runs at `N = 2000, 5000` stopped on the first trial and are explicitly logged as `completed_trials = 0` (`operation_count = NA`, `RecursionError`).

---

## 6. Actual Benchmark Results

All values below come directly from the measured CSV file `reports/benchmark_results.csv`.

### Table 1: Random and Mixed Workload Runtime Comparison (Median ms across 5/5 completed trials)

| Size (N) | Random Ops | Random: BST (ms) | Random: AVL (ms) | Ratio (AVL/BST) | Mixed Ops | Mixed: BST (ms) | Mixed: AVL (ms) | Ratio (AVL/BST) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 100 | 200 | 0.0470 | 0.1217 | 2.59x | 150 | 0.0370 | 0.1108 | 2.99x |
| 250 | 500 | 0.1310 | 0.3490 | 2.66x | 375 | 0.1101 | 0.3360 | 3.05x |
| 500 | 1000 | 0.2799 | 0.7800 | 2.79x | 750 | 0.2448 | 0.7689 | 3.14x |
| 800 | 1600 | 0.4835 | 1.3172 | 2.72x | 1200 | 0.4085 | 1.3034 | 3.19x |
| 2000 | 4000 | 1.4348 | 3.7922 | 2.64x | 3000 | 1.1874 | 3.6409 | 3.07x |
| 5000 | 10000 | 3.9073 | 10.5417 | 2.70x | 7500 | 3.3518 | 10.6927 | 3.19x |

### Table 2: Ascending and Descending Sorted Workloads (Median ms; 5/5 AVL trials, 0/5 BST at N >= 2000)

| Size (N) | Ops | Sorted Asc: BST (ms) | Sorted Asc: AVL (ms) | Asc Speedup (BST/AVL) | Sorted Desc: BST (ms) | Sorted Desc: AVL (ms) | Desc Speedup (BST/AVL) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 100 | 200 | 0.2643 | 0.1219 | 2.17x | 0.1941 | 0.1150 | 1.69x |
| 250 | 500 | 1.3972 | 0.3466 | 4.03x | 1.3105 | 0.3356 | 3.90x |
| 500 | 1000 | 6.7976 | 0.7532 | 9.02x | 6.3308 | 0.7413 | 8.54x |
| 800 | 1600 | 18.6737 | 1.3117 | 14.24x | 17.1582 | 1.2709 | 13.50x |
| 2000 | 4000 | `RecursionError` (0/5) | 3.6723 | AVL succeeds | `RecursionError` (0/5) | 3.5867 | AVL succeeds |
| 5000 | 10000 | `RecursionError` (0/5) | 10.2030 | AVL succeeds | `RecursionError` (0/5) | 9.9418 | AVL succeeds |

### Table 3: Final Tree Height and Peak Memory Usage (`tracemalloc`)

| Size (N) | BST Height (Random) | AVL Height (Random) | BST Height (Sorted Asc) | AVL Height (Sorted Asc) | BST Peak Mem (Random, KiB) | AVL Peak Mem (Random, KiB) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 100 | 12 | 8 | 100 | 7 | 9.66 | 10.44 |
| 250 | 15 | 10 | 250 | 8 | 23.66 | 25.61 |
| 500 | 18 | 11 | 500 | 9 | 47.03 | 50.94 |
| 800 | 20 | 11 | 800 | 10 | 75.09 | 81.34 |
| 2000 | 24 | 14 | `NA` (`0/5`) | 11 | 187.62 | 203.25 |
| 5000 | 30 | 15 | `NA` (`0/5`) | 13 | 468.83 | 507.89 |

---

## 7. Visual Comparison Graphs

![BST vs. AVL Runtime Comparison](runtime_comparison.png)

*Figure 1: Median runtime across all four workloads (5 trials). On random and mixed workloads, BST has lower bookkeeping cost (~2.6x–3.2x faster). On sorted inputs, BST grows quadratically and hits `RecursionError` by N = 2000, while AVL scales smoothly as N log N.*

![BST vs. AVL Height and Memory Comparison](height_memory_comparison.png)

*Figure 2: Final tree height (left) and `tracemalloc` peak allocations on the random workload (right). Sorted input pushes BST height to h = N, while AVL holds height logarithmic (h = 13 at N = 5000).*

---

## 8. Theoretical vs. Observed Complexity Analysis

1. **Sorted Workloads (`Θ(n²)` vs. `Θ(n log n)`):**
   In `sorted_asc`, growing `N` by `8×` from `100` to `800` makes BST median runtime jump from `0.2643 ms` to `18.6737 ms`—a **70.7×** jump, reflecting quadratic `Θ(n²)` growth (`8² = 64×` plus deep recursion stack overhead). Across the same `8×` size increase, AVL median runtime rises from `0.1219 ms` to `1.3117 ms`—only **10.8×**, matching `Θ(n log n)` growth (`8 × log₂(800) / log₂(100) ≈ 11.6×`).

2. **Random and Mixed Workloads (Constant-Factor Trade-off):**
   *Constant-factor overhead* refers to the extra work done on every single step regardless of input size. On random keys, an unbalanced BST already stays fairly shallow (`height = 30` at `N = 5000`) and avoids calling `_update_height()` or `_rebalance()`. Because of this lower per-call work, BST ran `2.70x` faster than AVL at `N = 5000` on `random` (`3.9073 ms` vs. `10.5417 ms`) and `3.19x` faster on `mixed` (`3.3518 ms` vs. `10.6927 ms`). Meanwhile, AVL stayed within `9.94 ms` to `10.69 ms` across all four workloads at `N = 5000`, showing *input-order independence*.

3. **No Universal Winner:**
   Neither tree wins on every workload. An unbalanced BST is faster when inputs are reliably random, whereas AVL prevents worst-case collapse and runs `13.5x–14.2x` faster once sorted inputs appear at `N = 800`.

---

## 9. Memory and Height Observations

1. **Height Control:**
   At `N = 5000`, AVL kept tree height at `15` (random), `14` (mixed), and `13` (sorted, matching the near-optimal `⌈log₂(5001)⌉ = 13`). Random BST reached height `30` (twice AVL's height), and sorted BST grew linearly (`h = N`) until hitting `RecursionError`.

2. **Memory Overhead (`tracemalloc`):**
   At `N = 5000` on `random`, peak traced memory was `468.83 KiB` for BST and `507.89 KiB` for AVL—an extra `39.06 KiB` (+8.3%, or ~`8.0 bytes` per node) for storing `height` inside each `AVLNode`. Both trees grow linearly at `O(n)` memory.

---

## 10. Limitations

1. **Whole-Workload Timing:** Reported runtimes measure complete workloads (build plus lookups, or seed plus mixed operations), not separate timings for individual insertions, deletions, or searches.
2. **Limited Trial Count:** Five trials per configuration give a useful coursework comparison across workloads and sizes, but offer limited statistical confidence for fine-grained variance analysis.
3. **No Separate Warm-Up Runs:** Measurements do not discard an initial warm-up run (a first pass to warm CPU caches), so slight first-run effects may appear in raw timings (partially reduced by using the median).
4. **Traced Allocations vs. Total Process Memory (`tracemalloc`):** `tracemalloc` counts Python object allocations created inside the benchmarked block, not the complete physical memory footprint (RSS, *Resident Set Size*) of the Python process.
5. **CPython Recursion Depth (`1000`):** Keeping simple recursive code without altering `sys.setrecursionlimit()` stops unbalanced BST from handling more than ~990 sorted keys. Switching BST to loops (iterative code) would prevent `RecursionError`, though runtime would still be `Θ(n²)`.
6. **In-Memory Integer Keys & Uniform Mixed Stream:** Tests used in-memory `int` keys (`N <= 5000`), and the `mixed` workload drew uniform random keys; a mixed workload with sorted key bursts would slow BST down much more than Table 1 shows.

---

## 11. Conclusion and Recommendation

The benchmarks confirm the trade-off behind Case Study 37. An unbalanced `BST` is simpler and `~2.7x–3.1x` faster on strictly random keys because it skips height tracking and rotations. However, that edge disappears on sorted inputs: by `N = 800`, BST reaches height `800` and runs `13x–15x` slower than AVL, and by `N = 2000` recursive BST fails with `RecursionError`.

In contrast, `AVLTree` keeps `-1 <= BF <= 1` on every operation, maintains height `13–15` at `N = 5000`, completes all four workloads in a steady `~10 ms`, and adds only `~8.3%` traced memory overhead.

**Recommendation:** For any real-world record index where key order cannot be guaranteed random—such as sequential IDs or timestamped records—**use a self-balancing tree rather than an unbalanced BST**. Between balanced choices, AVL's tighter worst-case height bound (`<= 1.44 * log₂(n + 2)`) can benefit lookup-heavy workloads, while Red-Black trees can suit write-heavy workloads; actual runtime depends on implementation overhead and workload mix.
