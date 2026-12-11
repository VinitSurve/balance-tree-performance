from app.node import Node


class BST:
    """Unbalanced Binary Search Tree baseline that ignores duplicate keys."""

    def __init__(self):
        """Create an empty Binary Search Tree with no root node.
        Provides the starting state for inserting, searching, and deleting keys.
        """
        self.root = None

    def insert(self, key):
        """Add a new key into the BST while ignoring duplicates.
        Updates the root reference after recursive insertion finishes.
        """
        self.root = self._insert_recursive(self.root, key)

    def _insert_recursive(self, current, key):
        """Walk down the tree to place a new key at an empty spot.
        Returns the updated subtree root so parent links stay connected.
        """
        # Base case: reached an empty position, so create the new leaf here.
        if current is None:
            return Node(key)

        # Go left for smaller keys and right for larger keys to keep BST order.
        if key < current.key:
            current.left = self._insert_recursive(current.left, key)
        elif key > current.key:
            current.right = self._insert_recursive(current.right, key)
        # Equal keys are ignored to satisfy the unique-key policy.

        return current

    def inorder(self):
        """Collect all stored keys in ascending sorted order.
        Returns a Python list used for display and correctness checks.
        """
        result = []
        self._inorder_recursive(self.root, result)
        return result

    def _inorder_recursive(self, current, result):
        """Visit left subtree, current node, and right subtree in order.
        Appends each key into result so the final list is sorted.
        """
        if current is None:
            return

        self._inorder_recursive(current.left, result)
        result.append(current.key)
        self._inorder_recursive(current.right, result)

    def search(self, key):
        """Check whether a given key exists in the BST.
        Returns True if the key is found, or False otherwise.
        """
        return self._search_recursive(self.root, key)

    def _search_recursive(self, current, key):
        """Compare the target key against nodes along one root-to-leaf path.
        Returns True on a match, or False when reaching an empty branch.
        """
        if current is None:
            return False

        if current.key == key:
            return True

        # Follow only the branch where the key can legally live.
        if key < current.key:
            return self._search_recursive(current.left, key)

        return self._search_recursive(current.right, key)

    def _find_min(self, current):
        """Find the smallest key in a non-empty subtree.
        Keeps moving left and returns the leftmost node as the inorder successor.
        """
        while current.left is not None:
            current = current.left

        return current

    def delete(self, key):
        """Remove a key from the BST if it is present.
        Updates the root reference after recursive deletion completes.
        """
        self.root = self._delete_recursive(self.root, key)

    def _delete_recursive(self, current, key):
        """Locate and delete a key while preserving BST ordering rules.
        Returns the replacement subtree root for the caller's parent link.
        """
        if current is None:
            return None

        if key < current.key:
            current.left = self._delete_recursive(current.left, key)
        elif key > current.key:
            current.right = self._delete_recursive(current.right, key)
        else:
            # Case 1: Leaf node — simply disconnect it from the parent.
            if current.left is None and current.right is None:
                return None

            # Case 2a: One child (right only) — promote the right subtree.
            if current.left is None:
                return current.right

            # Case 2b: One child (left only) — promote the left subtree.
            if current.right is None:
                return current.left

            # Case 3: Two children — copy the smallest key from the right subtree
            # (the inorder successor), then delete that duplicate successor node.
            successor = self._find_min(current.right)
            current.key = successor.key
            current.right = self._delete_recursive(current.right, successor.key)

        return current

    def height(self):
        """Compute the height of the BST in node counts.
        Returns 0 for an empty tree and 1 for a single-node tree.
        """
        return self._height_recursive(self.root)

    def _height_recursive(self, current):
        """Compute subtree height as 1 plus the taller child's height.
        Returns 0 for an empty subtree so leaf nodes resolve to height 1.
        """
        if current is None:
            return 0

        left_height = self._height_recursive(current.left)
        right_height = self._height_recursive(current.right)
        return 1 + max(left_height, right_height)

    def is_valid(self):
        """Check whether the entire tree obeys strict BST ordering rules.
        Returns True when valid and False if any node violates key bounds.
        """
        return self._is_valid_recursive(self.root, None, None)

    def _is_valid_recursive(self, current, min_value, max_value):
        """Check that every node's key stays strictly inside (min_value, max_value).
        Returns True if the subtree is valid, or False on the first violation.
        """
        if current is None:
            return True

        # Every node in a right branch must be strictly greater than its ancestor.
        if min_value is not None and current.key <= min_value:
            return False

        # Every node in a left branch must be strictly smaller than its ancestor.
        if max_value is not None and current.key >= max_value:
            return False

        # Narrow the allowed key range as we move down left and right.
        left_valid = self._is_valid_recursive(
            current.left, min_value, current.key
        )
        right_valid = self._is_valid_recursive(
            current.right, current.key, max_value
        )

        return left_valid and right_valid
