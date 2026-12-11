# Algorithm Design Document — Case Study 37: Balanced Search Tree Performance

## 1. Problem Definition

A dynamic record index receives an online stream of search, insertion, and deletion operations over comparable integer keys. An ordinary Binary Search Tree (BST) typically achieves expected `O(log n)` performance under random insertion order, but can degrade to `O(n)` per operation under adversarial sorted insertion (for example, sequential timestamps or auto-incrementing record IDs). In that degenerate case, the tree becomes a singly linked chain of height `n`, collapsing operation latency to `Θ(n)` per query and `Θ(n²)` for building an index of size `n`.

The objective of this case study is to implement an unbalanced BST baseline and a self-balancing AVL tree in Python, verify their correctness invariants and edge cases, and compare their runtime, height, and memory behavior across random, sorted, and mixed workloads.

## 2. Input and Output Format

### Inputs
- **Keys:** Comparable scalar keys (integers in tests and benchmarks).
- **Operations:**
  - `insert(key)` — adds `key` to the tree if absent.
  - `delete(key)` — removes `key` from the tree if present.
  - `search(key)` — checks whether `key` exists in the tree.
  - `inorder()` — traverses all stored keys in non-decreasing order.
  - `height()` — computes the longest root-to-leaf node count.
  - `is_valid()` — verifies structural and ordering invariants.

### Outputs
- `search(key)` returns `True` if `key` is stored, else `False`.
- `inorder()` returns a Python `list` of stored keys in strictly ascending order.
- `height()` returns an `int` (`0` for an empty tree, `1` for a single-node tree).
- `is_valid()` returns `True` if all invariants hold, else `False`.
- `insert(key)` and `delete(key)` mutate the tree in place and return `None`.

## 3. Assumptions and Constraints

1. **Comparable Keys:** Keys support total-order comparison (`<`, `>`, `==`).
2. **In-Memory Index:** All nodes reside in main memory without disk paging.
3. **Recursive Traversal:** Both `BST` and `AVLTree` use standard top-down recursive implementations for clarity and viva explainability.
4. **Python Recursion Limit:** The default CPython recursion limit (`1000` frames) is left unchanged. Consequently, an unbalanced BST cannot process sorted insertions much beyond ~990 keys without raising `RecursionError`.
5. **Height Convention:** An empty subtree (`None`) has height `0`, and a leaf node has height `1` (`height(node) = 1 + max(height(left), height(right))`).

## 4. Duplicate-Key Policy

**Policy: Ignore duplicates.**

When `insert(key)` encounters an existing node whose key equals `key`, the operation performs no insertion, leaves existing node structure unchanged, and preserves set semantics (every key appears at most once). This matches Python's `set` model and simplifies two-child deletion with the inorder successor, because no duplicate key can exist in the right subtree after replacement.

## 5. Correctness Invariants

### 5.1 BST Invariants
1. **Strict Ordering Invariant:** For every node `u`:
    - Every key `k` in `u.left` satisfies `k < u.key`.
    - Every key `k` in `u.right` satisfies `k > u.key`.
2. **No Duplicates:** Strict inequalities (`<` and `>`) prevent duplicate keys anywhere in the tree.

### 5.2 AVL Tree Invariants
Every AVL tree satisfies both BST invariants above, plus:

1. **Cached Height Invariant:** For every node `u`:
   `u.height = 1 + max(height(u.left), height(u.right))`, where `height(None) = 0`.
2. **Balance Factor Invariant:** Defining `BF(u) = height(u.left) - height(u.right)`, every node `u` must satisfy:
   `-1 <= BF(u) <= 1`

## 6. BST Pseudocode

```text
INSERT_BST(node, key):
    if node is NULL:
        return new Node(key)
    if key < node.key:
        node.left = INSERT_BST(node.left, key)
    else if key > node.key:
        node.right = INSERT_BST(node.right, key)
    return node

SEARCH_BST(node, key):
    if node is NULL:
        return FALSE
    if key == node.key:
        return TRUE
    if key < node.key:
        return SEARCH_BST(node.left, key)
    return SEARCH_BST(node.right, key)

DELETE_BST(node, key):
    if node is NULL:
        return NULL
    if key < node.key:
        node.left = DELETE_BST(node.left, key)
    else if key > node.key:
        node.right = DELETE_BST(node.right, key)
    else:
        if node.left is NULL and node.right is NULL:
            return NULL
        if node.left is NULL:
            return node.right
        if node.right is NULL:
            return node.left
        successor = FIND_MIN(node.right)
        node.key = successor.key
        node.right = DELETE_BST(node.right, successor.key)
    return node
```

## 7. AVL Pseudocode

```text
HEIGHT(node):
    return 0 if node is NULL else node.height

UPDATE_HEIGHT(node):
    node.height = 1 + max(HEIGHT(node.left), HEIGHT(node.right))

BALANCE_FACTOR(node):
    return HEIGHT(node.left) - HEIGHT(node.right)

REBALANCE(node):
    bf = BALANCE_FACTOR(node)
    if bf > 1:
        if BALANCE_FACTOR(node.left) >= 0:
            return ROTATE_RIGHT(node)              // LL case
        node.left = ROTATE_LEFT(node.left)         // LR case
        return ROTATE_RIGHT(node)
    if bf < -1:
        if BALANCE_FACTOR(node.right) <= 0:
            return ROTATE_LEFT(node)               // RR case
        node.right = ROTATE_RIGHT(node.right)      // RL case
        return ROTATE_LEFT(node)
    return node

INSERT_AVL(node, key):
    if node is NULL:
        return new AVLNode(key)
    if key < node.key:
        node.left = INSERT_AVL(node.left, key)
    else if key > node.key:
        node.right = INSERT_AVL(node.right, key)
    else:
        return node
    UPDATE_HEIGHT(node)
    return REBALANCE(node)

DELETE_AVL(node, key):
    if node is NULL:
        return NULL
    if key < node.key:
        node.left = DELETE_AVL(node.left, key)
    else if key > node.key:
        node.right = DELETE_AVL(node.right, key)
    else:
        if node.left is NULL and node.right is NULL:
            return NULL
        if node.left is NULL:
            return node.right
        if node.right is NULL:
            return node.left
        successor = FIND_MIN(node.right)
        node.key = successor.key
        node.right = DELETE_AVL(node.right, successor.key)
    UPDATE_HEIGHT(node)
    return REBALANCE(node)
```

## 8. Rotation Explanations

Rotations repair height imbalances in `O(1)` pointer updates while preserving the inorder sequence of keys.

### 8.1 Left-Left (LL) — Single Right Rotation

Triggered when `BF(y) = +2` and `BF(x) >= 0`. Subtrees preserve inorder `T1 < x < T2 < y < T3`.

```text
      y                  x
     / \                / \
    x   T3    ===>     T1  y
   / \                    / \
  T1  T2                 T2  T3
```

### 8.2 Right-Right (RR) — Single Left Rotation

Triggered when `BF(x) = -2` and `BF(y) <= 0`. Subtrees preserve inorder `T1 < x < T2 < y < T3`.

```text
    x                      y
   / \                    / \
  T1  y       ===>       x   T3
     / \                / \
    T2  T3             T1  T2
```

### 8.3 Left-Right (LR) — Double Rotation (Left on Child, Right on Node)

Triggered when `BF(z) = +2` and `BF(x) < 0`.

```text
      z                   z                     y
     / \                 / \                   / \
    x   T4   ===>       y   T4     ===>       x   z
   / \                 / \                   / \ / \
  T1  y               x   T3                T1 T2 T3 T4
     / \             / \
    T2  T3          T1  T2
```

### 8.4 Right-Left (RL) — Double Rotation (Right on Child, Left on Node)

Triggered when `BF(x) = -2` and `BF(z) > 0`.

```text
    x                 x                         y
   / \               / \                       / \
  T1  z     ===>    T1  y         ===>        x   z
     / \               / \                   / \ / \
    y   T4            T2  z                 T1 T2 T3 T4
   / \                   / \
  T2  T3                T3  T4
```

## 9. Correctness Reasoning

1. **Ordering Preservation:** Both single rotations and double rotations preserve the symmetric inorder key order `T1 < x < T2 < y < T3` (and `T1 < x < T2 < y < T3 < z < T4`), so any valid BST remains a valid BST after rotation.
2. **Height Bound:** Let `N(h)` be the minimum number of nodes in an AVL tree of height `h` (node-count convention: `N(0) = 0`, `N(1) = 1`, `N(2) = 2`). Because an AVL node's subtrees differ in height by at most `1`, `N(h) = 1 + N(h - 1) + N(h - 2)`, which satisfies `N(h) >= F(h + 2) - 1 ≈ φ^(h + 2) / √5 - 1` where `φ = (1 + √5) / 2`. Solving for `h` yields `h <= 1.44 * log₂(n + 2) - 0.328 = O(log n)`.
3. **Rebalance Termination:**
    - **Insertion:** At most one single or double rotation restores the original subtree height along the upward recursion path, so the root balance invariant is restored in `O(log n)` steps.
    - **Deletion:** Deleting a node may reduce a subtree's height by `1`, requiring `REBALANCE` at each ancestor back to the root (`O(log n)` rotations in the worst case). Checking `BF(child) >= 0` (for LL) and `BF(child) <= 0` (for RR) handles the `BF == 0` deletion case safely.
4. **Validation (`is_valid`):** The recursive validator checks strict range bounds `(min_value, max_value)` for every node, and in AVL additionally verifies `node.height == 1 + max(left_h, right_h)` and `-1 <= left_h - right_h <= 1`.

## 10. Time and Auxiliary-Space Complexity

Let `n` be the number of stored keys and `h` be the tree height.

| Operation | BST Average | BST Worst (Sorted) | AVL Average & Worst |
| :--- | :--- | :--- | :--- |
| `search` | `O(log n)` | `O(n)` | `O(log n)` |
| `insert` | `O(log n)` | `O(n)` | `O(log n)` |
| `delete` | `O(log n)` | `O(n)` | `O(log n)` |
| `inorder` | `O(n)` | `O(n)` | `O(n)` |
| Build `n` keys | `O(n log n)` | `O(n²)` | `O(n log n)` |

- **Storage Space:** `O(n)` total heap space for `n` nodes. Each `AVLNode` adds one integer (`height`) over `Node`.
- **Auxiliary Recursion Stack Space:** `O(h)` call frames during `insert`, `search`, and `delete`:
  - BST: `O(log n)` expected, `O(n)` worst case (causes `RecursionError` in Python once `h` approaches `1000`).
  - AVL: `O(log n)` guaranteed in all cases.

## 11. Theoretical Comparison: BST vs. AVL vs. Red-Black Trees

| Property | Unbalanced BST | AVL Tree | Red-Black Tree |
| :--- | :--- | :--- | :--- |
| **Balance Criterion** | None | Strict: `|BF(u)| <= 1` | Relaxed: black-height equal, no adjacent red nodes |
| **Max Height (`n` nodes)** | `n` | `≈ 1.44 * log₂(n + 2)` | `<= 2 * log₂(n + 1)` |
| **Search Performance** | Expected `O(log n)` random / `O(n)` worst | `O(log n)` guaranteed (tighter worst-case height bound) | `O(log n)` guaranteed (slightly deeper worst-case height) |
| **Insert / Delete Rotations** | `0` | Insert: `<= 2` (1 single/double); Delete: `O(log n)` | Insert: `<= 2`; Delete: `<= 3` rotations |
| **Extra Per-Node Metadata** | None | Integer `height` | 1-bit `color` (red/black) |
| **Best Use Case** | Simple baseline when random arrival holds | Lookup-heavy sorted-safe indexes | Write-heavy general-purpose maps/sets (e.g., `std::map`, Linux CFS) |

**Design Choice Summary:** AVL was selected as the primary balanced tree for this case study because its strict balance invariant (`|BF| <= 1`) guarantees a tighter worst-case height bound (`<= 1.44 * log₂(n + 2)`) than Red-Black trees (`<= 2 * log₂(n + 1)`), which can benefit lookup-heavy workloads while using only simple integer height updates and four rotation cases. However, neither AVL nor Red-Black is universally faster; actual performance depends on implementation overhead, memory layout, and workload characteristics.
