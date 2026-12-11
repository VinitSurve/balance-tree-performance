class Node:
    """Node for an unbalanced Binary Search Tree."""

    def __init__(self, key):
        self.key = key
        self.left = None
        self.right = None


class AVLNode:
    """Node for an AVL tree storing a cached subtree height."""

    def __init__(self, key):
        self.key = key
        self.left = None
        self.right = None
        self.height = 1
