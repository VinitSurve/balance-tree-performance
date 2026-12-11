from app.node import Node


class BST:

    def __init__(self):
        self.root = None

    def insert(self, key):
        self.root = self._insert_recursive(self.root, key)

    def _insert_recursive(self, current, key):

        if current is None:
            return Node(key)

        if key < current.key:
            current.left = self._insert_recursive(
                current.left, key
            )

        elif key > current.key:
            current.right = self._insert_recursive(
                current.right, key
            )

        return current

    def inorder(self):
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
        return self._search_recursive(self.root,key)

    def _search_recursive(self,current,key):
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
        self.root = self._delete_recursive(self.root, key)

    def _delete_recursive(self, current, key):
        if current is None:
            return None
        
        if key < current.key:
            current.left = self._delete_recursive(
                current.left, key
            )

        elif key > current.key:
            current.right = self._delete_recursive(
                current.right, key
            )

        else:
            # Case 1: Leaf Node
            if current.left is None and current.right is None:
                return None

            # Case 2: Node has only a right child
            if current.left is None:
                return current.right

            # Case 2: Node has only has left child
            elif current.right is None:
                return current.left

            # Case 3: Node has two children
            successor = self._find_min(current.right)

            current.key = successor.key

            current.right= self._delete_recursive(
                current.right, successor.key
            )

        return current

    def is_valid(self):
        return self._is_valid(
            self.root, None, None
        )

    def _is_valid_recursive(self, current, min_value, max_value):
        if current is None:
            return True
        
        if min_value is not None and current.key <= min_value:
            return True
        
        if max_value is not None and current.key >= max_value:
            return False
        
        left_valid = self._is_valid_recursive(
            current.left, min_value, current.key
        )

        right_valid = self._is_valid_recursive(
            current.right, current.key, max_value
        )

        return left_valid and right_valid

    