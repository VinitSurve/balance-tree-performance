<div class="title-page" markdown="1">

# Project Report
## Case Study No. 37: Balanced Search Tree Performance

**Course:** Master of Computer Applications (MCA) — Data Structures and Algorithms  
**Project Title:** Balanced Search Tree Performance: Unbalanced BST Baseline vs. Self-Balancing AVL Tree  
**Author:** Vinit Surve (`VinitSurve`)  
**Repository:** https://github.com/VinitSurve/balance-tree-performance  
**Language & Runtime:** Python 3.14.7 (Standard Library + `matplotlib 3.11.2`)  
**Submission Date:** December 2026

</div>

---

## 1. Abstract

A dynamic record index supports frequent searches, insertions, and deletions over unique keys. An ordinary Binary Search Tree (BST) handles random key streams efficiently in expected `O(log n)` time, yet degrades to a linear chain of height `n` (`Θ(n)` per operation, `Θ(n²)` total build cost) whenever keys arrive in sorted order. This project compares an unbalanced recursive `BST` baseline against a self-balancing `AVLTree` in Python across four workloads (random, ascending sorted, descending sorted, and mixed updates/lookups) and six input sizes (`N = 100` to `5000`).

All 43 unit tests (`21` BST tests and `22` AVL tests) and independent Python `set` oracle checks passed. On strictly random and mixed inputs (`N = 5000`), the unbalanced `BST` ran `2.21x–3.13x` faster (`4.74 ms` and `3.39 ms` vs. `10.47 ms` and `10.60 ms` for AVL) because it skips height tracking and rotations. On sorted inputs, however, `BST` degraded quadratically (`17.94 ms` ascending and `17.61 ms` descending at `N = 800`, `13.79x` and `13.53x` slower than AVL) and stopped on the first trial with `RecursionError` (`0/5` completed trials) at `N >= 2000`. In contrast, `AVLTree` kept height strictly bounded at `13–15` across all workloads at `N = 5000`, completed all `5/5` trials in `9.97–10.60 ms`, and added only `8.3%` extra traced Python memory (`~8 bytes` per node).

---

## 2. Problem Statement

A record index receives mixed insertions, deletions, and lookups over comparable keys. In practice, keys often arrive sorted or nearly sorted—for example, sequential invoice IDs, roll numbers, or monotonically increasing timestamps. Under sorted arrival, an ordinary unbalanced BST loses balance and behaves like a singly linked list. The problem is to prevent this performance collapse on sorted inputs while keeping the index easy to understand, test, and verify.

---

## 3. Objectives and Expected Learning Outcomes

### Objectives
1. Implement and complete an unbalanced `BST` baseline supporting `insert`, `search`, `delete`, `inorder`, `height`, and `is_valid`.
2. Implement a self-balancing `AVLTree` using cached node heights, balance factors, and all four rotation cases (`LL`, `RR`, `LR`, `RL`).
3. Enforce a clear duplicate-key policy (ignore duplicates) and validate correctness invariants across edge cases and random sequences.
4. Benchmark both trees reproducibly across random, ascending sorted, descending sorted, and mixed workloads using `time.perf_counter()` and `tracemalloc`.
5. Compare theoretical complexity with observed runtime, height, and traced memory, and provide a theoretical comparison with Red-Black trees.

### Expected Learning Outcomes
- Understand how insertion order affects tree height and search latency in binary search trees.
- Master single (`LL`, `RR`) and double (`LR`, `RL`) AVL rotations and why height updates propagate bottom-up.
- Formulate structural invariants and verify them automatically with unit tests and an independent oracle.
- Interpret constant-factor trade-offs versus asymptotic scaling from real benchmark measurements.

---

## 4. Problem Formulation

### Inputs
- **Keys:** Comparable integer keys (`int`).
- **Operations:** `insert(key)`, `delete(key)`, `search(key)`, `inorder()`, `height()`, and `is_valid()`.

### Outputs
- `search(key)` -> `bool` (`True` if present, `False` otherwise).
- `inorder()` -> sorted Python `list` of stored keys.
- `height()` -> `int` (`0` for empty tree, `1` for single-node tree).
- `is_valid()` -> `bool` (`True` when all ordering and balance invariants hold).
- `insert(key)` and `delete(key)` mutate the tree in place and return `None`.

### Assumptions and Constraints
1. **Comparable Unique Keys:** Keys support `<`, `>`, and `==`; **duplicate insertions are ignored** (set semantics).
2. **In-Memory Structure:** Trees reside entirely in Python main memory (not disk-backed B-Trees).
3. **Height Convention:** An empty subtree (`None`) has height `0`, and a leaf node has height `1` (`height(node) = 1 + max(height(left), height(right))`).
4. **Recursion Limit:** CPython's default call-stack limit (`1000` frames) is never altered (`sys.setrecursionlimit()` is untouched); sorted BST overflow at `N >= 2000` is caught and recorded cleanly as `RecursionError`.

---

## 5. BST and AVL Tree Explanations

### Binary Search Tree (BST) Baseline
A BST arranges keys so that for every node `u`, all keys in `u.left` are strictly smaller than `u.key` and all keys in `u.right` are strictly larger than `u.key`. An *inorder traversal* visits `left -> root -> right`, returning all keys in sorted order. On random inputs, paths stay near `O(log n)` depth, but sorted inputs attach every key down a single spine of height `N`.

### Self-Balancing AVL Tree
Named after Adelson-Velsky and Landis, an AVL tree adds one rule to a BST: at every node `u`, the *balance factor* `BF(u) = height(u.left) - height(u.right)` must stay in `{-1, 0, +1}`. Whenever an insertion or deletion pushes `|BF(u)|` to `2`, a constant-time `O(1)` *rotation* restores balance while keeping sorted inorder key order unchanged.

### Why AVL Was Selected
1. **Tighter Worst-Case Height Bound:** AVL guarantees `h <= 1.44 * log₂(n + 2) - 0.328`, keeping lookup paths tightly bounded even under adversarial sorted arrivals.
2. **Simple Pedagogical Structure:** AVL requires only a single integer `height` attribute per node and four intuitive rotation patterns (`LL`, `RR`, `LR`, `RL`), making every pointer change easy to trace and explain in an academic viva.

### Red-Black Tree Comparison (Theoretical Discussion Only)
**Scope Note:** Red-Black trees are **theoretically discussed and not implemented** in this repository to avoid unnecessary duplicate balanced-tree code outside the assignment scope.

A Red-Black tree stores a 1-bit `color` (`red` or `black`) per node and enforces relaxed rules: the root is black, no two red nodes are adjacent, and every root-to-null path contains the same number of black nodes.

| Property | Unbalanced BST | AVL Tree (Implemented) | Red-Black Tree (Theory Only) |
| :--- | :--- | :--- | :--- |
| **Balance Rule** | None | Strict: `|BF(u)| <= 1` | Relaxed: equal black-height, no adjacent red nodes |
| **Max Height (`n` nodes)** | `n` | `≈ 1.44 * log₂(n + 2)` | `<= 2 * log₂(n + 1)` |
| **Lookup Time** | Expected `O(log n)` random / `O(n)` worst | `O(log n)` guaranteed (tighter height bound) | `O(log n)` guaranteed (slightly taller worst case) |
| **Rotations per Update** | `0` | Insert: `<= 2`; Delete: `O(log n)` | Insert: `<= 2`; Delete: `<= 3` |
| **Per-Node Metadata** | None | Integer `height` | 1-bit `color` |
| **Typical Fit** | Random-only baseline | Lookup-heavy sorted-safe indexes | Write-heavy general maps/sets (`std::map`, Linux CFS) |

AVL's tighter height bound can benefit lookup-heavy workloads, while Red-Black trees can be advantageous when frequent insertions/deletions dominate; actual speed depends on implementation overhead and workload mix.

---

## 6. Data Structures, Algorithms, and Pseudocode

### Node Layouts (`app/node.py`)
- `Node`: stores `key`, `left`, `right`.
- `AVLNode`: stores `key`, `left`, `right`, `height` (initialized to `1`).

### BST Pseudocode

```text
INSERT_BST(node, key):
    if node is NULL: return new Node(key)
    if key < node.key: node.left = INSERT_BST(node.left, key)
    else if key > node.key: node.right = INSERT_BST(node.right, key)
    return node

DELETE_BST(node, key):
    if node is NULL: return NULL
    if key < node.key: node.left = DELETE_BST(node.left, key)
    else if key > node.key: node.right = DELETE_BST(node.right, key)
    else:
        if node.left is NULL and node.right is NULL: return NULL
        if node.left is NULL: return node.right
        if node.right is NULL: return node.left
        successor = FIND_MIN(node.right)
        node.key = successor.key
        node.right = DELETE_BST(node.right, successor.key)
    return node
```

### AVL Rebalance & Rotation Diagrams

```text
REBALANCE(node):
    bf = HEIGHT(node.left) - HEIGHT(node.right)
    if bf > 1:
        if BALANCE_FACTOR(node.left) >= 0: return ROTATE_RIGHT(node)   // LL case
        node.left = ROTATE_LEFT(node.left); return ROTATE_RIGHT(node)   // LR case
    if bf < -1:
        if BALANCE_FACTOR(node.right) <= 0: return ROTATE_LEFT(node)   // RR case
        node.right = ROTATE_RIGHT(node.right); return ROTATE_LEFT(node) // RL case
    return node
```

```text
LL (Right Rotation):      RR (Left Rotation):       LR (Left then Right):        RL (Right then Left):
      y          x           x            y              z           y               x            y
     / \        / \         / \          / \            / \         / \             / \          / \
    x   T3 =>  T1  y       T1  y   =>   x   T3         x  T4  =>   x   z           T1  z   =>   x   z
   / \            / \         / \      / \            / \         / \ / \             / \      / \ / \
  T1 T2          T2 T3       T2 T3    T1 T2          T1  y       T1 T2 T3 T4         y  T4    T1 T2 T3 T4
```

---

## 7. Implementation Explanation

- **`app/bst.py` (`BST`):**
  - `insert(key)` / `_insert_recursive()`: walks left/right and ignores equal keys.
  - `search(key)` / `_search_recursive()`: follows one root-to-leaf path, returning `bool`.
  - `delete(key)` / `_delete_recursive()`: handles leaf (`None`), one-child promotion, and two-child replacement using `_find_min(current.right)` (inorder successor).
  - `height()` / `is_valid()`: computes node-count height and verifies strict `(min_value, max_value)` ordering bounds across every node.
- **`app/avl.py` (`AVLTree`):**
  - `_get_height(node)`, `_update_height(node)`, `_balance_factor(node)`: `O(1)` height and balance helpers (`None -> 0`).
  - `_rotate_right(y)` and `_rotate_left(x)`: swap links and update the lowered child's height before the promoted parent's height.
  - `_rebalance(node)`: uses `>= 0` (for LL) and `<= 0` (for RR) so both insertion (`±1`) and deletion (`0` or `±1`) cases rebalance properly.
  - `insert()`, `delete()`, and `is_valid()`: refresh heights and rebalance bottom-up; `is_valid()` verifies ordering, exact cached heights, and `-1 <= BF <= 1` in one pass.
- **`benchmarks/run_benchmarks.py`:**
  - `build_workload()` pre-builds reproducible operation lists (`BASE_SEED = 2026`).
  - `measure_configuration()` runs `5` untimed-overhead `time.perf_counter()` trials, runs a separate `tracemalloc` memory pass + `set` oracle validation, and records `planned_trials`, `completed_trials`, `operation_count`, timing stats, height, memory, and status (`PASS` or `RecursionError`).

---

## 8. Correctness Invariants and Validation Rules

1. **Strict BST Ordering Invariant:** Every key in `u.left` is `< u.key`; every key in `u.right` is `> u.key`.
2. **Unique-Key Invariant:** No duplicates exist anywhere (enforced by strict `<` and `>` bounds in `_is_valid_recursive`).
3. **AVL Cached Height Invariant:** Every node satisfies `u.height == 1 + max(height(u.left), height(u.right))`.
4. **AVL Balance Invariant:** Every node satisfies `-1 <= height(u.left) - height(u.right) <= 1`.

---

## 9. Testing Strategy, Hand-Worked Example, and Oracle Checks

### Automated `unittest` Suite (`43` Total Tests)
- **`tests/test_bst.py` (`21` tests):** covers empty tree, single-node tree, inorder traversal, hit/miss search, duplicate suppression, leaf/one-child/two-child/root/missing deletions, sorted/reverse-sorted height `N`, invalid-tree rejection (right violation, left violation, duplicate key), 60-key random sequence invariants, and a 150-step Python `set` oracle test.
- **`tests/test_avl.py` (`22` tests):** `TestAVLFoundation` (`6` tests for height/balance helpers and direct `LL`, `RR`, `LR`, `RL` rotations) + `TestAVLOperations` (`16` tests for empty/single-node trees, sorted/reverse-sorted balance, all deletion branches, rebalance on deletion, stale-height/order/balance rejection, 100-key random insertion, 60-key zigzag LR/RL stress, cascading deletion rotations, and a 200-step Python `set` oracle test).

### Hand-Worked AVL Trace (Keys `[10, 20, 30, 25, 27]`)
1. Insert `10, 20, 30`: node `10` reaches `BF = -2`, child `20` has `BF = -1` (**RR case**) -> `_rotate_left(10)` makes `20` the root (`left=10, right=30`, `height=2`, `BF=0`).
2. Insert `25`: `25` attaches as `30.left` (`30` has `BF = +1`, `20` has `BF = -1`, balanced).
3. Insert `27`: `27` attaches as `25.right`. Now `30` has `BF = +2` (`left=25 (h=2)` with `25.right=27 (h=1)`, `right=None (h=0)`) and `BF(25) = -1` (**LR case**):
    - First `_rotate_left(25)` brings `27` above `25`.
    - Then `_rotate_right(30)` promotes `27` (`left=25, right=30`), restoring `BF(27) = 0` and keeping `20` balanced (`BF(20) = -1`).

**Execution Result (`python3 -m unittest discover -s tests -v`):** **`43` tests executed, `43` passed, `0` failed** (`0.004s`).

---

## 10. Benchmark Environment, Workloads, and Results

### Environment & Methodology
- **Hardware / OS / Python:** Apple M5 (`arm64`), 16 GB RAM, macOS 27.2.1 (`Darwin 27.2.0`), Python 3.14.7 (default recursion limit `1000`).
- **Workloads:** `random`, `sorted_asc`, `sorted_desc`, and `mixed` (pre-populate `N/2`, then `N` ops: 40% insert, 25% delete, 35% search) across `N ∈ {100, 250, 500, 800, 2000, 5000}`.
- **Trials & Metrics:** `planned_trials = 5` (`BASE_SEED = 2026`); `completed_trials` tracks exact completed runs (`5` on all `PASS` rows, `0` when `RecursionError` aborts trial 0). Separate passes measure `tracemalloc` peak memory and `set` oracle correctness.

### Measured Benchmark Tables (`reports/benchmark_results.csv`)

| Size (N) | Random Ops | Random BST (ms) | Random AVL (ms) | Ratio (AVL/BST) | Mixed Ops | Mixed BST (ms) | Mixed AVL (ms) | Ratio (AVL/BST) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 100 | 200 | 0.0479 | 0.1137 | 2.37x | 150 | 0.0378 | 0.1109 | 2.93x |
| 250 | 500 | 0.1239 | 0.3364 | 2.72x | 375 | 0.1124 | 0.3404 | 3.03x |
| 500 | 1000 | 0.3036 | 0.7634 | 2.51x | 750 | 0.2392 | 0.7500 | 3.14x |
| 800 | 1600 | 0.4828 | 1.3083 | 2.71x | 1200 | 0.4321 | 1.2920 | 2.99x |
| 2000 | 4000 | 1.5139 | 3.7967 | 2.51x | 3000 | 1.2172 | 3.7320 | 3.07x |
| 5000 | 10000 | 4.7371 | 10.4703 | 2.21x | 7500 | 3.3897 | 10.5979 | 3.13x |

| Size (N) | Ops | Sorted Asc BST (ms) | Sorted Asc AVL (ms) | Asc Speedup | Sorted Desc BST (ms) | Sorted Desc AVL (ms) | Desc Speedup | Height (Rand BST/AVL) | Height (Asc BST/AVL) | Peak Mem (Rand BST/AVL KiB) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: | :---: | :---: |
| 100 | 200 | 0.2062 | 0.1184 | 1.74x | 0.1925 | 0.1215 | 1.58x | 12 / 8 | 100 / 7 | 9.66 / 10.44 |
| 250 | 500 | 1.4553 | 0.3498 | 4.16x | 1.3190 | 0.3277 | 4.03x | 15 / 10 | 250 / 8 | 23.66 / 25.61 |
| 500 | 1000 | 6.6027 | 0.7520 | 8.78x | 6.4617 | 0.7452 | 8.67x | 18 / 11 | 500 / 9 | 47.03 / 50.94 |
| 800 | 1600 | 17.9370 | 1.3008 | 13.79x | 17.6130 | 1.3020 | 13.53x | 20 / 11 | 800 / 10 | 75.09 / 81.34 |
| 2000 | 4000 | `RecursionError` (`0/5`) | 3.7255 | AVL succeeds | `RecursionError` (`0/5`) | 3.5720 | AVL succeeds | 24 / 14 | `NA` / 11 | 187.62 / 203.25 |
| 5000 | 10000 | `RecursionError` (`0/5`) | 10.2793 | AVL succeeds | `RecursionError` (`0/5`) | 9.9730 | AVL succeeds | 30 / 15 | `NA` / 13 | 468.83 / 507.89 |

---

## 11. Visual Comparison Graphs and Interpretation

![BST vs. AVL Runtime Comparison](runtime_comparison.png)

*Figure 1: Median runtime across all four workloads. On random and mixed workloads, BST is ~2.2x–3.1x faster due to lower per-node overhead. On sorted ascending and descending inputs, BST scales quadratically and fails with `RecursionError` (`0/5` trials) at `N >= 2000`, while AVL maintains steady `O(n log n)` scaling.*

![BST vs. AVL Height and Memory Comparison](height_memory_comparison.png)

*Figure 2: Final tree height (left) and `tracemalloc` peak memory on `random` (right). Sorted insertion drives BST height linearly (`h = N`), whereas AVL keeps height logarithmic (`h = 13` at `N = 5000`) with only `+8.3%` extra traced memory (`+39.06 KiB`, ~`8 bytes` per node).*

---

## 12. Theoretical vs. Observed Complexity

- **Sorted Workloads (`Θ(n²)` vs. `Θ(n log n)`):** Increasing `N` by `8×` (`100` -> `800`) increased BST `sorted_asc` runtime by `87.0×` (`0.2062 ms` -> `17.9370 ms`), matching quadratic scaling (`8² = 64×` plus recursion depth cost). Over the same `8×` increase, AVL grew by only `11.0×` (`0.1184 ms` -> `1.3008 ms`), closely tracking `Θ(n log n)` (`8 * log₂(800) / log₂(100) ≈ 11.6×`).
- **Random & Mixed Workloads (Constant Factors):** Random BST naturally stays logarithmic (`height = 30` at `N = 5000`) without paying `_update_height()` or `_rebalance()` costs, making BST `2.21x` faster on `random` (`4.7371 ms` vs. `10.4703 ms`, reflecting one `8.8572 ms` trial variance) and `3.13x` faster on `mixed` (`3.3897 ms` vs. `10.5979 ms`) at `N = 5000`. AVL completed all four workloads at `N = 5000` within `9.97–10.60 ms`, confirming input-order independence.

---

## 13. Limitations and Conclusion

### Limitations
1. **Whole-Workload Timing:** Timings cover entire workloads rather than isolated single-operation calls.
2. **Sample Size & Warm-Up:** Five trials without a separate warm-up discard give a solid coursework comparison with limited statistical confidence.
3. **Traced Allocations (`tracemalloc`):** Measures Python allocations inside the traced block rather than full OS physical RSS memory.
4. **Recursive CPython Limit & In-Memory Scope:** Default stack limit (`1000`) stops sorted recursive BST around ~990 nodes; tests covered integer keys (`N <= 5000`) and uniform random keys in `mixed`.

### Conclusion
Neither tree is universally faster: an unbalanced `BST` wins by constant factors when key arrival is guaranteed random, whereas `AVLTree` prevents quadratic collapse and stack-overflow crashes on sorted inputs at modest memory cost (`+8.3%`). For real-world record indexes exposed to sequential or ordered arrivals, a self-balancing tree (`AVLTree` for tight lookup height bounds, or Red-Black trees when write-heavy rotation bounds dominate) is strongly recommended.

---

## 14. References

1. G. M. Adelson-Velsky and E. M. Landis, "An algorithm for the organization of information," *Soviet Mathematics Doklady*, vol. 3, pp. 1259–1263, 1962.
2. T. H. Cormen, C. E. Leiserson, R. L. Rivest, and C. Stein, *Introduction to Algorithms*, 4th ed., MIT Press, 2022 (Chapters 12–13: Binary Search Trees and Red-Black Trees).
3. M. A. Weiss, *Data Structures and Algorithm Analysis in Python / C++*, Pearson (AVL Tree height bounds and rotations).
4. Python Software Foundation, *Python 3.14 Documentation — `time`, `tracemalloc`, `unittest`, and `sys.getrecursionlimit`*, https://docs.python.org/3/
