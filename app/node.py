class Node:
    """Node for an unbalanced Binary Search Tree."""

    def __init__(self, key):
        """Create a BST node that holds one key and two empty child links.
        Used by BST to build the baseline unbalanced search tree.
        """
        self.key = key
        self.left = None
        self.right = None


class AVLNode:
    """Node for an AVL tree storing a cached subtree height."""

    def __init__(self, key):
        """Create an AVL node with its key, empty child links, and height 1.
        Storing height avoids recounting subtrees when checking balance factors.
        """
        self.key = key
        self.left = None
        self.right = None
        # A newly inserted node starts as a leaf, so its height is 1.
        self.height = 1
