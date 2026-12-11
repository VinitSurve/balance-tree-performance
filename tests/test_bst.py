import random
import unittest

from app.bst import BST


class TestBST(unittest.TestCase):
    """Unit tests verifying BST operations, edge cases, and ordering rules."""

    def setUp(self):
        """Create a balanced 7-node sample BST before each test method runs.
        Gives each test a predictable starting tree without repeating setup code.
        """
        self.tree = BST()

        for key in [50, 30, 70, 20, 40, 60, 80]:
            self.tree.insert(key)

    def test_inorder(self):
        """Check that inorder traversal returns all keys in ascending sorted order.
        Confirms BST placement and left-root-right traversal work together.
        """
        expected = [20, 30, 40, 50, 60, 70, 80]
        self.assertEqual(self.tree.inorder(), expected)

    def test_search_existing_key(self):
        """Verify that searching for a key stored in the tree returns True.
        Ensures lookup follows the right/left branches accurately.
        """
        self.assertTrue(self.tree.search(60))

    def test_search_missing_key(self):
        """Verify that searching for an absent key returns False.
        Confirms search terminates cleanly when reaching an empty branch.
        """
        self.assertFalse(self.tree.search(100))

    def test_delete_leaf(self):
        """Check deleting a leaf node removes only that key and keeps order valid.
        Tests the simplest deletion case where the node has no children.
        """
        self.tree.delete(20)
        self.assertEqual(
            self.tree.inorder(),
            [30, 40, 50, 60, 70, 80]
        )
        self.assertTrue(self.tree.is_valid())

    def test_delete_root_with_two_children(self):
        """Check deleting the root replaces it with its inorder successor (60).
        Verifies the two-child deletion case at the top of the tree.
        """
        self.tree.delete(50)

        self.assertEqual(
            self.tree.inorder(),
            [20, 30, 40, 60, 70, 80]
        )
        self.assertEqual(self.tree.root.key, 60)
        self.assertTrue(self.tree.is_valid())

    def test_delete_node_with_one_child(self):
        """Check deleting a node that has only a left child promotes that child.
        Verifies parent links skip over the deleted node cleanly.
        """
        tree = BST()

        for key in [50, 30, 20]:
            tree.insert(key)

        tree.delete(30)

        self.assertEqual(tree.inorder(), [20, 50])
        self.assertTrue(tree.is_valid())

    def test_delete_node_with_only_right_child(self):
        """Check deleting a node that has only a right child promotes that child.
        Complements the left-child-only deletion case for full branch coverage.
        """
        tree = BST()

        for key in [50, 70, 80]:
            tree.insert(key)

        tree.delete(70)

        self.assertEqual(tree.inorder(), [50, 80])
        self.assertTrue(tree.is_valid())

    def test_delete_missing_key_on_non_empty_tree(self):
        """Check that deleting a non-existent key leaves a populated tree intact.
        Ensures missing-key deletes neither crash nor alter existing nodes.
        """
        self.tree.delete(999)

        self.assertEqual(
            self.tree.inorder(),
            [20, 30, 40, 50, 60, 70, 80]
        )
        self.assertTrue(self.tree.is_valid())

    def test_empty_tree(self):
        """Check inorder, search, height, validation, and delete on an empty tree.
        Ensures all operations handle root == None safely without errors.
        """
        tree = BST()

        self.assertEqual(tree.inorder(), [])
        self.assertFalse(tree.search(10))
        self.assertEqual(tree.height(), 0)
        self.assertTrue(tree.is_valid())

        tree.delete(10)

        self.assertIsNone(tree.root)
        self.assertTrue(tree.is_valid())

    def test_single_node_tree(self):
        """Verify search, height, and deleting the sole node in a 1-node tree.
        Confirms height drops from 1 back to 0 when the only node is removed.
        """
        tree = BST()
        tree.insert(42)

        self.assertEqual(tree.inorder(), [42])
        self.assertTrue(tree.search(42))
        self.assertFalse(tree.search(99))
        self.assertEqual(tree.height(), 1)
        self.assertTrue(tree.is_valid())

        tree.delete(42)

        self.assertIsNone(tree.root)
        self.assertEqual(tree.inorder(), [])
        self.assertEqual(tree.height(), 0)
        self.assertTrue(tree.is_valid())

    def test_delete_root_with_one_child(self):
        """Check deleting the root when it has only a left child or right child.
        Verifies that the single remaining child becomes the new root.
        """
        left_heavy = BST()
        left_heavy.insert(50)
        left_heavy.insert(30)
        left_heavy.delete(50)
        self.assertEqual(left_heavy.inorder(), [30])
        self.assertEqual(left_heavy.root.key, 30)
        self.assertTrue(left_heavy.is_valid())

        right_heavy = BST()
        right_heavy.insert(50)
        right_heavy.insert(70)
        right_heavy.delete(50)
        self.assertEqual(right_heavy.inorder(), [70])
        self.assertEqual(right_heavy.root.key, 70)
        self.assertTrue(right_heavy.is_valid())

    def test_duplicate_key_is_ignored(self):
        """Verify inserting an already-present key leaves the tree unchanged.
        Tests the project's unique-key policy of ignoring duplicate insertions.
        """
        self.tree.insert(50)

        self.assertEqual(
            self.tree.inorder(),
            [20, 30, 40, 50, 60, 70, 80]
        )
        self.assertTrue(self.tree.is_valid())

    def test_sorted_and_reverse_sorted_degenerate_height(self):
        """Verify sorted and reverse-sorted insertions degrade BST height to N.
        Demonstrates why an ordinary BST loses balance under ordered keys.
        """
        asc_tree = BST()
        for key in range(1, 11):
            asc_tree.insert(key)

        self.assertEqual(asc_tree.inorder(), list(range(1, 11)))
        self.assertEqual(asc_tree.height(), 10)
        self.assertTrue(asc_tree.is_valid())

        desc_tree = BST()
        for key in range(10, 0, -1):
            desc_tree.insert(key)

        self.assertEqual(desc_tree.inorder(), list(range(1, 11)))
        self.assertEqual(desc_tree.height(), 10)
        self.assertTrue(desc_tree.is_valid())

    def test_valid_bst(self):
        """Check that is_valid() returns True for a properly ordered sample BST.
        Confirms baseline validation passes on valid trees.
        """
        self.assertTrue(self.tree.is_valid())

    def test_invalid_bst(self):
        """Check that is_valid() detects an out-of-range key in the right subtree.
        Placing 40 under 50's right child violates the ancestor minimum bound.
        """
        # Put 40 in the right subtree of 50.
        # This violates the BST ordering property.
        self.tree.root.right.left.key = 40

        self.assertFalse(self.tree.is_valid())

    def test_invalid_bst_left_subtree_exceeds_root(self):
        """Check that is_valid() catches a key in the left subtree larger than root.
        Placing 60 under 50's left child violates the ancestor maximum bound.
        """
        # Put 60 in the left subtree of 50.
        self.tree.root.left.right.key = 60

        self.assertFalse(self.tree.is_valid())

    def test_invalid_bst_duplicate_key_rejected(self):
        """Check that is_valid() rejects a corrupted tree with duplicate keys.
        Confirms strict inequalities prevent equal keys anywhere in the tree.
        """
        self.tree.root.left.key = 50

        self.assertFalse(self.tree.is_valid())

    def test_delete_non_root_node_with_two_children(self):
        """Check deleting an internal node (30) that has two children.
        Verifies successor replacement works inside subtrees, not just at root.
        """
        self.tree.delete(30)

        self.assertEqual(self.tree.inorder(), [20, 40, 50, 60, 70, 80])
        self.assertTrue(self.tree.is_valid())

    def test_delete_root_when_single_node(self):
        """Verify deleting the root when it is the only node empties the tree.
        Checks root resets cleanly to None with an empty inorder result.
        """
        tree = BST()
        tree.insert(10)
        tree.delete(10)

        self.assertIsNone(tree.root)
        self.assertEqual(tree.inorder(), [])
        self.assertTrue(tree.is_valid())

    def test_random_insertion_sequence_maintains_invariants(self):
        """Verify BST ordering holds after every step of a 60-key random insert run.
        Confirms final inorder traversal matches Python's sorted list.
        """
        rng = random.Random(42)
        keys = rng.sample(range(1, 500), 60)
        tree = BST()

        for key in keys:
            tree.insert(key)
            self.assertTrue(tree.is_valid())

        self.assertEqual(tree.inorder(), sorted(keys))

    def test_bst_matches_python_set_oracle(self):
        """Compare 150 random insert, delete, and search steps against Python's set.
        Verifies tree ordering and exact key membership after every single step.
        """
        rng = random.Random(101)
        tree = BST()
        oracle = set()

        for step in range(150):
            key = rng.randint(1, 30)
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

            self.assertTrue(tree.is_valid(), f"Invalid BST at step {step}")
            self.assertEqual(
                tree.inorder(),
                sorted(oracle),
                f"Inorder mismatch at step {step}",
            )


if __name__ == "__main__":
    unittest.main()
