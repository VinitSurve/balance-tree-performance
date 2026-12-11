# Algorithm Design Document — Case Study 37: Balanced Search Tree Performance

## 1. Problem Definition

A dynamic record index handles an ongoing stream of searches, insertions, and deletions over comparable integer keys. An ordinary Binary Search Tree (BST) stores smaller keys in the left subtree and larger keys in the right subtree. Under random insertion order, an ordinary BST typically achieves expected `O(log n)` time per operation because keys split roughly evenly between left and right branches.

However, when keys arrive in ascending or descending sorted order (such as sequential timestamps or auto-incrementing IDs), every new key attaches to the same side. This turns the tree into a skewed chain (effectively a linked list) of height `n`. Lookup and insertion then degrade to `Θ(n)` per operation and `Θ(n²)` to build `n` keys.

This case study implements an unbalanced `BST` baseline and a self-balancing `AVLTree` in Python. It checks their correctness rules (invariants) and compares their runtime, height, and memory use across random, sorted, and mixed workloads.

## 2. Input and Output Format

### Inputs
- **Keys:** Comparable values (integers in all tests and benchmarks).
- **Operations:**
  - `insert(key)` — adds `key` to the tree if it is not already present.
  - `delete(key)` — removes `key` from the tree if it exists.
  - `search(key)` — checks whether `key` is stored in the tree.
  - `inorder()` — collects all stored keys in sorted ascending order by visiting left, root, then right.
  - `height()` — measures the longest path from the root down to a leaf (counted in nodes).
  - `is_valid()` — verifies that every node obeys all structural and ordering rules.

### Outputs
- `search(key)` returns `True` if `key` is found, otherwise `False`.
- `inorder()` returns a Python `list` of keys in strictly ascending order.
- `height()` returns an `int` (`0` for an empty tree, `1` for a single-node tree).
- `is_valid()` returns `True` if all tree rules hold, otherwise `False`.
- `insert(key)` and `delete(key)` update the tree in place and return `None`.

## 3. Assumptions and Constraints

1. **Comparable Keys:** Keys support `<`, `>`, and `==` comparisons.
2. **In-Memory Index:** All nodes live in main memory (RAM) rather than on disk.
3. **Recursive Style:** Both `BST` and `AVLTree` use standard top-down recursion so the code is short, clean, and easy to trace in a viva.
4. **Python Recursion Limit:** Python's default limit (`1000` nested function calls) is kept unchanged. Because a sorted BST forms a chain of depth `n`, it hits `RecursionError` once `n` approaches ~990 keys.
5. **Height Convention:** An empty subtree (`None`) has height `0`, and a leaf node has height `1` (`height(node) = 1 + max(height(left), height(right))`).

## 4. Duplicate-Key Policy

**Policy: Ignore duplicates.**

If `insert(key)` finds a node that already holds `key`, it makes no changes and returns without adding a second copy. Every key appears at most once, matching Python's `set` behavior. Ignoring duplicates also keeps two-child deletion simple because no duplicate key can exist elsewhere in the right subtree.

## 5. Correctness Invariants

An *invariant* is a rule that must stay true after every tree operation.

### 5.1 BST Invariants
1. **Strict Ordering Rule:** For every node `u`:
    - Every key `k` anywhere inside `u.left` satisfies `k < u.key`.
    - Every key `k` anywhere inside `u.right` satisfies `k > u.key`.
2. **No Duplicates:** Strict inequalities (`<` and `>`) forbid duplicate keys anywhere in the tree.

### 5.2 AVL Tree Invariants
Every AVL tree follows both BST rules above, plus two extra rules:

1. **Cached Height Rule:** Each node stores its subtree height so balance checks run in `O(1)` time:
   `u.height = 1 + max(height(u.left), height(u.right))`, where `height(None) = 0`.
2. **Balance Factor Rule:** The *balance factor* (`BF`) measures whether a node leans left or right:
   `BF(u) = height(u.left) - height(u.right)`. Every node `u` must satisfy `-1 <= BF(u) <= 1`.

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

A *rotation* is a small `O(1)` pointer swap that lowers a tall subtree and lifts its child, restoring balance while keeping the exact sorted key order.

### 8.1 Left-Left (LL) — Single Right Rotation

Used when a node leans too far left (`BF(y) = +2`) and its left child is left-heavy or balanced (`BF(x) >= 0`). Inorder order stays `T1 < x < T2 < y < T3`.

```text
      y                  x
     / \                / \
    x   T3    ===>     T1  y
   / \                    / \
  T1  T2                 T2  T3
```

### 8.2 Right-Right (RR) — Single Left Rotation

Used when a node leans too far right (`BF(x) = -2`) and its right child is right-heavy or balanced (`BF(y) <= 0`). Inorder order stays `T1 < x < T2 < y < T3`.

```text
    x                      y
   / \                    / \
  T1  y       ===>       x   T3
     / \                / \
    T2  T3             T1  T2
```

### 8.3 Left-Right (LR) — Double Rotation (Left on Child, Right on Node)

Used when `z` leans left (`BF(z) = +2`) while its left child `x` leans right (`BF(x) < 0`). First rotate `x` left to straighten the path, then rotate `z` right.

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

Used when `x` leans right (`BF(x) = -2`) while its right child `z` leans left (`BF(z) > 0`). First rotate `z` right to straighten the path, then rotate `x` left.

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

1. **Ordering Stays Valid:** Every single and double rotation preserves the symmetric inorder sequence `T1 < x < T2 < y < T3` (or `T1 < x < T2 < y < T3 < z < T4`). Because sorted key order never changes, a valid BST stays a valid BST after rotating.
2. **Why Height Stays `O(log n)`:** Let `N(h)` be the fewest nodes needed to build an AVL tree of height `h` (`N(0) = 0`, `N(1) = 1`, `N(2) = 2`). Since child heights can differ by at most `1`, `N(h) = 1 + N(h - 1) + N(h - 2)`, which grows like the Fibonacci numbers (`N(h) >= F(h + 2) - 1`). Inverting this gives `h <= 1.44 * log₂(n + 2) - 0.328 = O(log n)`.
3. **Why Rebalancing Finishes Cleanly:**
    - **Insertion:** At most one single or double rotation brings the subtree back to its previous height, so ancestors higher up stay balanced in `O(log n)` total time.
    - **Deletion:** Removing a node can shrink a subtree by `1`, so `REBALANCE` runs on each ancestor back to the root (`O(log n)` worst-case rotations). Checking `BF(child) >= 0` (LL) and `BF(child) <= 0` (RR) safely handles the case where a child has `BF == 0`.
4. **Validation (`is_valid`):** Checks strict `(min_value, max_value)` bounds at every node. For `AVLTree`, it also checks that each stored `node.height` matches `1 + max(left_h, right_h)` and `-1 <= left_h - right_h <= 1`.

## 10. Time and Auxiliary-Space Complexity

Let `n` be the number of stored keys and `h` be the tree height. *Auxiliary space* means extra temporary memory used during an operation (here, recursive call frames on the stack).

| Operation | BST Average | BST Worst (Sorted) | AVL Average & Worst |
| :--- | :--- | :--- | :--- |
| `search` | `O(log n)` | `O(n)` | `O(log n)` |
| `insert` | `O(log n)` | `O(n)` | `O(log n)` |
| `delete` | `O(log n)` | `O(n)` | `O(log n)` |
| `inorder` | `O(n)` | `O(n)` | `O(n)` |
| Build `n` keys | `O(n log n)` | `O(n²)` | `O(n log n)` |

- **Node Storage Space:** `O(n)` memory for `n` nodes. Each `AVLNode` stores one extra integer (`height`) compared to `Node`.
- **Recursion Stack Space:** `O(h)` call frames during `insert`, `search`, and `delete`:
  - `BST`: `O(log n)` expected for random data, `O(n)` worst case (hits Python's 1000-frame `RecursionError` on large sorted inputs).
  - `AVLTree`: `O(log n)` guaranteed in all cases.

## 11. Theoretical Comparison: BST vs. AVL vs. Red-Black Trees

A *Red-Black tree* is another self-balancing BST that stores a 1-bit color (`red` or `black`) per node instead of an integer height. It enforces relaxed balance rules (no two red nodes in a row, and equal black-node counts along every root-to-null path).

| Property | Unbalanced BST | AVL Tree | Red-Black Tree |
| :--- | :--- | :--- | :--- |
| **Balance Rule** | None | Strict: `|BF(u)| <= 1` | Relaxed: equal black-height, no adjacent red nodes |
| **Max Height (`n` nodes)** | `n` | `≈ 1.44 * log₂(n + 2)` | `<= 2 * log₂(n + 1)` |
| **Search Speed** | Expected `O(log n)` random / `O(n)` worst | `O(log n)` guaranteed (tighter worst-case height bound) | `O(log n)` guaranteed (slightly deeper worst-case height) |
| **Insert / Delete Rotations** | `0` | Insert: `<= 2` (1 single/double); Delete: `O(log n)` | Insert: `<= 2`; Delete: `<= 3` rotations |
| **Extra Per-Node Field** | None | Integer `height` | 1-bit `color` (red/black) |
| **Best Use Case** | Simple baseline when keys are random | Lookup-heavy sorted-safe indexes | Write-heavy maps/sets (e.g., `std::map`, Linux scheduler) |

**Design Choice Summary:** AVL was chosen as the balanced tree for this case study because its strict balance rule (`|BF| <= 1`) guarantees a tighter worst-case height bound (`<= 1.44 * log₂(n + 2)`) than Red-Black trees (`<= 2 * log₂(n + 1)`). That tighter bound can help lookup-heavy workloads while keeping the code simple (just integer height updates and four rotation cases). Neither balanced tree is universally faster; real-world speed depends on implementation overhead, memory layout, and workload mix.
