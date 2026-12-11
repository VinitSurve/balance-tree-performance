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
