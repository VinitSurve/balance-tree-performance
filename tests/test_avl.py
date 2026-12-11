import random
import unittest

from app.avl import AVLTree
from app.node import AVLNode


class TestAVLFoundation(unittest.TestCase):

    def setUp(self):
        self.tree = AVLTree()

    def test_empty_tree_height_and_balance(self):
        self.assertEqual(self.tree.height(), 0)
        self.assertEqual(self.tree._get_height(None), 0)
        self.assertEqual(self.tree._balance_factor(None), 0)

    def test_node_height_and_balance_factor(self):
        root = AVLNode(20)
        root.left = AVLNode(10)
        self.tree._update_height(root)

        self.assertEqual(root.height, 2)
        self.assertEqual(self.tree._balance_factor(root), 1)

        root.right = AVLNode(30)
        self.tree._update_height(root)

        self.assertEqual(root.height, 2)
        self.assertEqual(self.tree._balance_factor(root), 0)

    def test_right_rotation_ll_case(self):
        # 30 -> left 20 -> left 10
        n30 = AVLNode(30)
        n20 = AVLNode(20)
        n10 = AVLNode(10)
        n30.left = n20
        n20.left = n10
        self.tree._update_height(n20)
        self.tree._update_height(n30)

        self.assertEqual(self.tree._balance_factor(n30), 2)

        new_root = self.tree._rebalance(n30)

        self.assertEqual(new_root.key, 20)
        self.assertEqual(new_root.left.key, 10)
        self.assertEqual(new_root.right.key, 30)
        self.assertEqual(new_root.height, 2)
        self.assertEqual(self.tree._balance_factor(new_root), 0)

    def test_left_rotation_rr_case(self):
        # 10 -> right 20 -> right 30
        n10 = AVLNode(10)
        n20 = AVLNode(20)
        n30 = AVLNode(30)
        n10.right = n20
        n20.right = n30
        self.tree._update_height(n20)
        self.tree._update_height(n10)

        self.assertEqual(self.tree._balance_factor(n10), -2)

        new_root = self.tree._rebalance(n10)

        self.assertEqual(new_root.key, 20)
        self.assertEqual(new_root.left.key, 10)
        self.assertEqual(new_root.right.key, 30)
        self.assertEqual(new_root.height, 2)
        self.assertEqual(self.tree._balance_factor(new_root), 0)

    def test_left_right_rotation_lr_case(self):
        # 30 -> left 10 -> right 20
        n30 = AVLNode(30)
        n10 = AVLNode(10)
        n20 = AVLNode(20)
        n30.left = n10
        n10.right = n20
        self.tree._update_height(n10)
        self.tree._update_height(n30)

        self.assertEqual(self.tree._balance_factor(n30), 2)
        self.assertEqual(self.tree._balance_factor(n10), -1)

        new_root = self.tree._rebalance(n30)

        self.assertEqual(new_root.key, 20)
        self.assertEqual(new_root.left.key, 10)
        self.assertEqual(new_root.right.key, 30)
        self.assertEqual(new_root.height, 2)
        self.assertEqual(self.tree._balance_factor(new_root), 0)

    def test_right_left_rotation_rl_case(self):
        # 10 -> right 30 -> left 20
        n10 = AVLNode(10)
        n30 = AVLNode(30)
        n20 = AVLNode(20)
        n10.right = n30
        n30.left = n20
        self.tree._update_height(n30)
        self.tree._update_height(n10)

        self.assertEqual(self.tree._balance_factor(n10), -2)
        self.assertEqual(self.tree._balance_factor(n30), 1)

        new_root = self.tree._rebalance(n10)

        self.assertEqual(new_root.key, 20)
        self.assertEqual(new_root.left.key, 10)
        self.assertEqual(new_root.right.key, 30)
        self.assertEqual(new_root.height, 2)
        self.assertEqual(self.tree._balance_factor(new_root), 0)


class TestAVLOperations(unittest.TestCase):

    def setUp(self):
        self.tree = AVLTree()
        for key in [50, 30, 70, 20, 40, 60, 80]:
            self.tree.insert(key)

    def test_empty_tree(self):
        tree = AVLTree()
        self.assertEqual(tree.inorder(), [])
        self.assertFalse(tree.search(10))
        self.assertEqual(tree.height(), 0)
        self.assertTrue(tree.is_valid())

        tree.delete(10)
        self.assertIsNone(tree.root)
        self.assertTrue(tree.is_valid())

    def test_single_node_tree(self):
        tree = AVLTree()
        tree.insert(25)

        self.assertEqual(tree.inorder(), [25])
        self.assertTrue(tree.search(25))
        self.assertFalse(tree.search(99))
        self.assertEqual(tree.height(), 1)
        self.assertTrue(tree.is_valid())

        tree.delete(25)
        self.assertIsNone(tree.root)
        self.assertEqual(tree.height(), 0)
        self.assertTrue(tree.is_valid())

    def test_inorder_and_search(self):
        self.assertEqual(self.tree.inorder(), [20, 30, 40, 50, 60, 70, 80])
        self.assertTrue(self.tree.search(60))
        self.assertFalse(self.tree.search(100))
        self.assertTrue(self.tree.is_valid())

    def test_duplicate_key_is_ignored(self):
        self.tree.insert(50)
        self.tree.insert(20)
        self.assertEqual(self.tree.inorder(), [20, 30, 40, 50, 60, 70, 80])
        self.assertTrue(self.tree.is_valid())

    def test_sorted_insertion_stays_balanced(self):
        tree = AVLTree()
        for key in range(1, 16):
            tree.insert(key)
            self.assertTrue(tree.is_valid())

        self.assertEqual(tree.inorder(), list(range(1, 16)))
        # For 15 nodes, a full binary tree has height 4 (and AVL max height is <= 5).
        self.assertLessEqual(tree.height(), 5)

    def test_reverse_sorted_insertion_stays_balanced(self):
        tree = AVLTree()
        for key in range(15, 0, -1):
            tree.insert(key)
            self.assertTrue(tree.is_valid())

        self.assertEqual(tree.inorder(), list(range(1, 16)))
        self.assertLessEqual(tree.height(), 5)

    def test_delete_leaf_one_child_two_children_and_root(self):
        # Leaf deletion
        self.tree.delete(20)
        self.assertEqual(self.tree.inorder(), [30, 40, 50, 60, 70, 80])
        self.assertTrue(self.tree.is_valid())

        # Node with one child (30 now only has right child 40)
        self.tree.delete(30)
        self.assertEqual(self.tree.inorder(), [40, 50, 60, 70, 80])
        self.assertTrue(self.tree.is_valid())

        # Root deletion (50 has two children; successor replacement & rebalance)
        self.tree.delete(50)
        self.assertEqual(self.tree.inorder(), [40, 60, 70, 80])
        self.assertTrue(self.tree.is_valid())

    def test_delete_missing_key(self):
        self.tree.delete(999)
        self.assertEqual(self.tree.inorder(), [20, 30, 40, 50, 60, 70, 80])
        self.assertTrue(self.tree.is_valid())

    def test_delete_triggers_rebalance(self):
        tree = AVLTree()
        for key in [30, 20, 40, 10]:
            tree.insert(key)

        # Deleting 40 makes root 30 left-heavy (BF = +2) -> LL rotation to 20.
        tree.delete(40)
        self.assertEqual(tree.root.key, 20)
        self.assertEqual(tree.inorder(), [10, 20, 30])
        self.assertTrue(tree.is_valid())

    def test_is_valid_detects_ordering_height_and_balance_errors(self):
        # Ordering violation
        tree_order = AVLTree()
        for key in [20, 10, 30]:
            tree_order.insert(key)
        tree_order.root.right.key = 5
        self.assertFalse(tree_order.is_valid())

        # Stale height violation
        tree_height = AVLTree()
        for key in [20, 10, 30]:
            tree_height.insert(key)
        tree_height.root.height = 99
        self.assertFalse(tree_height.is_valid())

        # Balance violation (unbalanced chain built manually with accurate heights)
        tree_unbalanced = AVLTree()
        n30 = AVLNode(30)
        n20 = AVLNode(20)
        n10 = AVLNode(10)
        n30.left = n20
        n20.left = n10
        n20.height = 2
        n30.height = 3
        tree_unbalanced.root = n30
        self.assertFalse(tree_unbalanced.is_valid())

    def test_delete_one_child_left_and_right_and_non_root_two_children(self):
        # Node with only left child
        left_only = AVLTree()
        for key in [50, 30, 70, 20]:
            left_only.insert(key)
        left_only.delete(30)
        self.assertEqual(left_only.inorder(), [20, 50, 70])
        self.assertTrue(left_only.is_valid())

        # Node with only right child
        right_only = AVLTree()
        for key in [50, 30, 70, 80]:
            right_only.insert(key)
        right_only.delete(70)
        self.assertEqual(right_only.inorder(), [30, 50, 80])
        self.assertTrue(right_only.is_valid())

        # Non-root node with two children
        self.tree.delete(30)
        self.assertEqual(self.tree.inorder(), [20, 40, 50, 60, 70, 80])
        self.assertTrue(self.tree.is_valid())

    def test_delete_root_with_one_child(self):
        left_tree = AVLTree()
        left_tree.insert(50)
        left_tree.insert(25)
        left_tree.delete(50)
        self.assertEqual(left_tree.inorder(), [25])
        self.assertEqual(left_tree.root.key, 25)
        self.assertTrue(left_tree.is_valid())

        right_tree = AVLTree()
        right_tree.insert(50)
        right_tree.insert(75)
        right_tree.delete(50)
        self.assertEqual(right_tree.inorder(), [75])
        self.assertEqual(right_tree.root.key, 75)
        self.assertTrue(right_tree.is_valid())

    def test_random_insertion_maintains_invariants(self):
        rng = random.Random(42)
        keys = rng.sample(range(1, 1000), 100)
        tree = AVLTree()

        for key in keys:
            tree.insert(key)
            self.assertTrue(tree.is_valid())

        self.assertEqual(tree.inorder(), sorted(keys))
        # AVL height bound for N=100 is <= 1.44 * log2(102) ~ 9.6, so <= 10.
        self.assertLessEqual(tree.height(), 10)

    def test_repeated_rotations_and_zigzag_insertions(self):
        # Zigzag sequence forces repeated LR and RL double rotations.
        zigzag = []
        low, high = 1, 60
        while low < high:
            zigzag.append(low)
            zigzag.append(high)
            low += 1
            high -= 1

        tree = AVLTree()
        for key in zigzag:
            tree.insert(key)
            self.assertTrue(tree.is_valid())

        self.assertEqual(tree.inorder(), list(range(1, 61)))

        # Delete every key in insertion order, checking invariants every step.
        for key in zigzag:
            tree.delete(key)
            self.assertTrue(tree.is_valid())

        self.assertEqual(tree.inorder(), [])
        self.assertEqual(tree.height(), 0)

    def test_cascading_rotations_during_deletion(self):
        # Build a 20-node tree then delete keys from the shallower side
        # so rotations propagate upward.
        tree = AVLTree()
        for key in [
            13, 8, 17, 5, 11, 15, 19, 3, 6, 9, 12, 14, 16, 18, 20, 2, 4, 7, 10, 1
        ]:
            tree.insert(key)
            self.assertTrue(tree.is_valid())

        for key in [18, 20, 19, 17, 14, 16, 15]:
            tree.delete(key)
            self.assertTrue(tree.is_valid())

        self.assertEqual(tree.inorder(), list(range(1, 14)))

    def test_avl_matches_python_set_oracle(self):
        rng = random.Random(2026)
        tree = AVLTree()
        oracle = set()

        for step in range(200):
            key = rng.randint(1, 35)
            op = rng.choice(["insert", "insert", "delete", "search"])

            if op == "insert":
                tree.insert(key)
                oracle.add(key)
            elif op == "delete":
                tree.delete(key)
                oracle.discard(key)
            else:
                self.assertEqual(
                    tree.search(key),
                    key in oracle,
                    f"Search mismatch at step {step} for key {key}",
                )

            self.assertTrue(tree.is_valid(), f"Invalid AVL tree at step {step}")
            self.assertEqual(
                tree.inorder(),
                sorted(oracle),
                f"Inorder mismatch at step {step}",
            )


if __name__ == "__main__":
    unittest.main()
