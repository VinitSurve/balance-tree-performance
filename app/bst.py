from app.node import Node


class BST:
    """Unbalanced Binary Search Tree baseline that ignores duplicate keys."""

    def __init__(self):
        self.root = None

    def insert(self, key):
        """Insert a key into the BST; duplicate keys are ignored."""
        self.root = self._insert_recursive(self.root, key)

    def _insert_recursive(self, current, key):
        if current is None:
            return Node(key)

        if key < current.key:
            current.left = self._insert_recursive(current.left, key)
        elif key > current.key:
            current.right = self._insert_recursive(current.right, key)
        # Equal keys are ignored to satisfy the unique-key policy.

        return current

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

    def search(self, key):
        """Return True if key exists in the BST, otherwise False."""
        return self._search_recursive(self.root, key)

    def _search_recursive(self, current, key):
        if current is None:
            return False

        if current.key == key:
            return True

        if key < current.key:
            return self._search_recursive(current.left, key)

        return self._search_recursive(current.right, key)

    def _find_min(self, current):
        while current.left is not None:
            current = current.left

        return current

    def delete(self, key):
        """Delete key from the BST if present."""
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

        return current

    def height(self):
        """Return tree height (0 for empty tree, 1 for single-node tree)."""
        return self._height_recursive(self.root)

    def _height_recursive(self, current):
        if current is None:
            return 0

        left_height = self._height_recursive(current.left)
        right_height = self._height_recursive(current.right)
        return 1 + max(left_height, right_height)

    def is_valid(self):
        """Verify that every node satisfies strict BST ordering."""
        return self._is_valid_recursive(self.root, None, None)

    def _is_valid_recursive(self, current, min_value, max_value):
        if current is None:
            return True

        if min_value is not None and current.key <= min_value:
            return False

        if max_value is not None and current.key >= max_value:
            return False

        left_valid = self._is_valid_recursive(
            current.left, min_value, current.key
        )
        right_valid = self._is_valid_recursive(
            current.right, current.key, max_value
        )

        return left_valid and right_valid
