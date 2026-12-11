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


if __name__ == "__main__":
    unittest.main()
