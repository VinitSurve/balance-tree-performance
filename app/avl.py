from app.node import AVLNode


class AVLTree:
    """Self-balancing AVL Search Tree that ignores duplicate keys."""

    def __init__(self):
        """Create an empty AVL tree with no root node.
        Provides the starting state before any balanced insertions or deletions.
        """
        self.root = None

    def height(self):
        """Get the current height of the AVL tree in node counts.
        Returns 0 for an empty tree and 1 for a single-node tree.
        """
        return self._get_height(self.root)

    def _get_height(self, node):
        """Safely read the cached height of a node without failing on None.
        Returns 0 when node is None, or the stored integer node.height.
        """
        if node is None:
            return 0
        return node.height

    def _update_height(self, node):
        """Recalculate a node's height from its left and right children.
        Keeps cached heights accurate after insertions, deletions, and rotations.
        """
        node.height = 1 + max(
            self._get_height(node.left),
            self._get_height(node.right),
        )

    def _balance_factor(self, node):
        """Calculate how much the node leans left or right.
        Returns positive when left-heavy, negative when right-heavy, or 0 for None.
        """
        if node is None:
            return 0
        return self._get_height(node.left) - self._get_height(node.right)

    def _rotate_right(self, y):
        """Rotate subtree clockwise to fix a Left-Left height imbalance.
        Preserves inorder sequence and returns the promoted child x as new root.

              y                  x
             / \\                / \\
            x   T3    ===>     T1  y
           / \\                    / \\
          T1  T2                 T2  T3
        """
        x = y.left
        t2 = x.right

        # Move T2 under y so x can rise cleanly above y.
        x.right = y
        y.left = t2

        # Update child (y) first because x now depends on y's height.
        self._update_height(y)
        self._update_height(x)

        return x

    def _rotate_left(self, x):
        """Rotate subtree counter-clockwise to fix a Right-Right height imbalance.
        Preserves inorder sequence and returns the promoted child y as new root.

            x                      y
           / \\                    / \\
          T1  y       ===>       x   T3
             / \\                / \\
            T2  T3             T1  T2
        """
        y = x.right
        t2 = y.left

        # Move T2 under x so y can rise cleanly above x.
        y.left = x
        x.right = t2

        # Update child (x) first because y now depends on x's height.
        self._update_height(x)
        self._update_height(y)

        return y

    def _rebalance(self, node):
        """Inspect balance factor at node and rotate if |balance| exceeds 1.
        Handles LL, LR, RR, and RL cases and returns the balanced subtree root.
        """
        balance = self._balance_factor(node)

        # Left-heavy subtree (balance > 1): check child's balance to tell LL from LR.
        if balance > 1:
            # >= 0 covers both LL insertion (+1) and balanced-child deletion (0).
            if self._balance_factor(node.left) >= 0:
                return self._rotate_right(node)

            # LR case: straighten the inner zig-zag before rotating right.
            node.left = self._rotate_left(node.left)
            return self._rotate_right(node)

        # Right-heavy subtree (balance < -1): check child's balance to tell RR from RL.
        if balance < -1:
            # <= 0 covers both RR insertion (-1) and balanced-child deletion (0).
            if self._balance_factor(node.right) <= 0:
                return self._rotate_left(node)

            # RL case: straighten the inner zig-zag before rotating left.
            node.right = self._rotate_right(node.right)
            return self._rotate_left(node)

        return node

    def insert(self, key):
        """Insert a key into the AVL tree and keep the tree balanced.
        Duplicate keys are ignored without changing existing nodes.
        """
        self.root = self._insert_recursive(self.root, key)

    def _insert_recursive(self, current, key):
        """Insert a key recursively and rebalance ancestors on the way back up.
        Returns the balanced subtree root for the caller's parent link.
        """
        if current is None:
            return AVLNode(key)

        if key < current.key:
            current.left = self._insert_recursive(current.left, key)
        elif key > current.key:
            current.right = self._insert_recursive(current.right, key)
        else:
            # Equal keys are ignored to satisfy the unique-key policy.
            return current

        # Refresh height and fix any imbalance created along the insertion path.
        self._update_height(current)
        return self._rebalance(current)

    def search(self, key):
        """Check whether a given key exists in the AVL tree.
        Returns True if the key is found, or False otherwise.
        """
        return self._search_recursive(self.root, key)

    def _search_recursive(self, current, key):
        """Search down one path using BST comparisons to locate key.
        Returns True when found, or False upon reaching an empty branch.
        """
        if current is None:
            return False

        if current.key == key:
            return True

        if key < current.key:
            return self._search_recursive(current.left, key)

        return self._search_recursive(current.right, key)

    def inorder(self):
        """Collect all stored keys in ascending sorted order.
        Returns a Python list used for inspection and oracle tests.
        """
        result = []
        self._inorder_recursive(self.root, result)
        return result

    def _inorder_recursive(self, current, result):
        """Visit left subtree, current node, and right subtree recursively.
        Appends each visited key into result in sorted order.
        """
        if current is None:
            return

        self._inorder_recursive(current.left, result)
        result.append(current.key)
        self._inorder_recursive(current.right, result)

    def _find_min(self, current):
        """Find the smallest key in a non-empty subtree.
        Keeps moving left until reaching the leftmost node (inorder successor).
        """
        while current.left is not None:
            current = current.left

        return current

    def delete(self, key):
        """Remove a key from the AVL tree if present and rebalance.
        Updates the root reference after recursive deletion completes.
        """
        self.root = self._delete_recursive(self.root, key)

    def _delete_recursive(self, current, key):
        """Delete a key recursively and rebalance every ancestor back to root.
        Returns the balanced replacement subtree root, or None if emptied.
        """
        if current is None:
            return None

        if key < current.key:
            current.left = self._delete_recursive(current.left, key)
        elif key > current.key:
            current.right = self._delete_recursive(current.right, key)
        else:
            # Case 1: Leaf node — remove it directly.
            if current.left is None and current.right is None:
                return None

            # Case 2a: Only right child exists — promote right child.
            if current.left is None:
                return current.right

            # Case 2b: Only left child exists — promote left child.
            if current.right is None:
                return current.left

            # Case 3: Two children — copy inorder successor and delete it below.
            successor = self._find_min(current.right)
            current.key = successor.key
            current.right = self._delete_recursive(current.right, successor.key)

        # Update height and restore AVL balance as recursion unwinds.
        self._update_height(current)
        return self._rebalance(current)

    def is_valid(self):
        """Verify strict BST ordering, cached node heights, and AVL balance (-1..1).
        Returns True when all invariants hold across the entire tree.
        """
        valid, _ = self._is_valid_recursive(self.root, None, None)
        return valid

    def _is_valid_recursive(self, current, min_value, max_value):
        """Validate ordering bounds, height accuracy, and balance at current.
        Returns (is_valid, actual_height) bottom-up so parents verify heights.
        """
        if current is None:
            return True, 0

        if min_value is not None and current.key <= min_value:
            return False, 0

        if max_value is not None and current.key >= max_value:
            return False, 0

        left_valid, left_height = self._is_valid_recursive(
            current.left, min_value, current.key
        )
        if not left_valid:
            return False, 0

        right_valid, right_height = self._is_valid_recursive(
            current.right, current.key, max_value
        )
        if not right_valid:
            return False, 0

        # Ensure cached height matches the true subtree height computed above.
        expected_height = 1 + max(left_height, right_height)
        if current.height != expected_height:
            return False, 0

        # Check the AVL rule that subtree heights differ by at most 1.
        balance = left_height - right_height
        if balance < -1 or balance > 1:
            return False, 0

        return True, expected_height
