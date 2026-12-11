from app.node import AVLNode


class AVLTree:
    """Self-balancing AVL Search Tree that ignores duplicate keys."""

    def __init__(self):
        self.root = None

    def height(self):
        """Return tree height (0 for empty tree, 1 for single-node tree)."""
        return self._get_height(self.root)

    def _get_height(self, node):
        if node is None:
            return 0
        return node.height

    def _update_height(self, node):
        node.height = 1 + max(
            self._get_height(node.left),
            self._get_height(node.right),
        )

    def _balance_factor(self, node):
        if node is None:
            return 0
        return self._get_height(node.left) - self._get_height(node.right)

    def _rotate_right(self, y):
        """
        Perform a right rotation to fix a Left-Left imbalance.

              y                  x
             / \\                / \\
            x   T3    ===>     T1  y
           / \\                    / \\
          T1  T2                 T2  T3
        """
        x = y.left
        t2 = x.right

        x.right = y
        y.left = t2

        # Update child (y) first because x now depends on y's height.
        self._update_height(y)
        self._update_height(x)

        return x

    def _rotate_left(self, x):
        """
        Perform a left rotation to fix a Right-Right imbalance.

            x                      y
           / \\                    / \\
          T1  y       ===>       x   T3
             / \\                / \\
            T2  T3             T1  T2
        """
        y = x.right
        t2 = y.left

        y.left = x
        x.right = t2

        # Update child (x) first because y now depends on x's height.
        self._update_height(x)
        self._update_height(y)

        return y

    def _rebalance(self, node):
        """Restore the AVL balance property (-1 <= balance <= 1) at node."""
        balance = self._balance_factor(node)

        # Left-heavy cases (LL and LR)
        if balance > 1:
            if self._balance_factor(node.left) >= 0:
                # LL case: single right rotation
                return self._rotate_right(node)

            # LR case: left-rotate left child, then right-rotate node
            node.left = self._rotate_left(node.left)
            return self._rotate_right(node)

        # Right-heavy cases (RR and RL)
        if balance < -1:
            if self._balance_factor(node.right) <= 0:
                # RR case: single left rotation
                return self._rotate_left(node)

            # RL case: right-rotate right child, then left-rotate node
            node.right = self._rotate_right(node.right)
            return self._rotate_left(node)

        return node

    def insert(self, key):
        """Insert a key into the AVL tree; duplicate keys are ignored."""
        self.root = self._insert_recursive(self.root, key)

    def _insert_recursive(self, current, key):
        if current is None:
            return AVLNode(key)

        if key < current.key:
            current.left = self._insert_recursive(current.left, key)
        elif key > current.key:
            current.right = self._insert_recursive(current.right, key)
        else:
            # Equal keys are ignored to satisfy the unique-key policy.
            return current

        self._update_height(current)
        return self._rebalance(current)

    def search(self, key):
        """Return True if key exists in the AVL tree, otherwise False."""
        return self._search_recursive(self.root, key)

    def _search_recursive(self, current, key):
        if current is None:
            return False

        if current.key == key:
            return True

        if key < current.key:
            return self._search_recursive(current.left, key)

        return self._search_recursive(current.right, key)

    def inorder(self):
        """Return all keys in sorted (inorder) order."""
        result = []
        self._inorder_recursive(self.root, result)
        return result

    def _inorder_recursive(self, current, result):
        if current is None:
            return

        self._inorder_recursive(current.left, result)
        result.append(current.key)
        self._inorder_recursive(current.right, result)

    def _find_min(self, current):
        while current.left is not None:
            current = current.left

        return current

    def delete(self, key):
        """Delete key from the AVL tree if present and rebalance."""
        self.root = self._delete_recursive(self.root, key)

    def _delete_recursive(self, current, key):
        if current is None:
            return None

        if key < current.key:
            current.left = self._delete_recursive(current.left, key)
        elif key > current.key:
            current.right = self._delete_recursive(current.right, key)
        else:
            # Case 1: Leaf node
            if current.left is None and current.right is None:
                return None

            # Case 2: Node has only a right child
            if current.left is None:
                return current.right

            # Case 2: Node has only a left child
            if current.right is None:
                return current.left

            # Case 3: Node has two children — replace with inorder successor
            successor = self._find_min(current.right)
            current.key = successor.key
            current.right = self._delete_recursive(current.right, successor.key)

        self._update_height(current)
        return self._rebalance(current)

    def is_valid(self):
        """Verify strict BST ordering, cached heights, and AVL balance (-1..1)."""
        valid, _ = self._is_valid_recursive(self.root, None, None)
        return valid

    def _is_valid_recursive(self, current, min_value, max_value):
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

        expected_height = 1 + max(left_height, right_height)
        if current.height != expected_height:
            return False, 0

        balance = left_height - right_height
        if balance < -1 or balance > 1:
            return False, 0

        return True, expected_height

