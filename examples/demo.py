"""Simple practical demo comparing BST and AVLTree operations side by side."""

import sys
from pathlib import Path

# Allow `python3 examples/demo.py` from the project root to import `app`.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.avl import AVLTree
from app.bst import BST


def main():
    """Demonstrate insertion, traversal, height, lookup, deletion, and validation.
    Runs identical operations on both BST and AVLTree for easy comparison.
    """
    bst = BST()
    avl = AVLTree()

    values = [50, 30, 70, 20, 40, 60, 80]

    for value in values:
        bst.insert(value)
        avl.insert(value)

    print("BST:", bst.inorder())
    print("AVL:", avl.inorder())

    print("BST height:", bst.height())
    print("AVL height:", avl.height())

    print("BST search 40:", bst.search(40))
    print("AVL search 40:", avl.search(40))

    bst.delete(30)
    avl.delete(30)

    print("BST after deletion:", bst.inorder())
    print("AVL after deletion:", avl.inorder())

    print("BST valid:", bst.is_valid())
    print("AVL valid:", avl.is_valid())


if __name__ == "__main__":
    main()
