
import unittest

from app.bst import BST


class TestBST(unittest.TestCase):

    def setUp(self):
        self.tree = BST()

        for key in [50, 30, 70, 20, 40, 60, 80]:
            self.tree.insert(key)

    def test_inorder(self):
        expected = [20, 30, 40, 50, 60, 70, 80]
        self.assertEqual(self.tree.inorder(), expected)

    def test_search_existing_key(self):
        self.assertTrue(self.tree.search(60))

    def test_search_missing_key(self):
        self.assertFalse(self.tree.search(100))

    def test_delete_leaf(self):
        self.tree.delete(20)
        self.assertEqual(
            self.tree.inorder(),
            [30, 40, 50, 60, 70, 80]
        )

    def test_delete_root_with_two_children(self):
        self.tree.delete(50)

        self.assertEqual(
            self.tree.inorder(),
            [20, 30, 40, 60, 70, 80]
        )

        self.assertEqual(self.tree.root.key, 60)
    
    def test_delete_node_with_one_child(self):
        tree = BST()

        for key in [50, 30, 20]:
            tree.insert(key)

        tree.delete(30)

        self.assertEqual(tree.inorder(), [20, 50])

    def test_empty_tree(self):
        tree = BST()

        self.assertEqual(tree.inorder(), [])
        self.assertFalse(tree.search(10))

        tree.delete(10)

        self.assertIsNone(tree.root)

    def test_duplicate_key_is_ignored(self):
        self.tree.insert(50)

        self.assertEqual(
            self.tree.inorder(),
            [20, 30, 40, 50, 60, 70, 80]
        )       

def test_valid_bst(self):
    self.assertTrue(self.tree.is_valid())


def test_invalid_bst(self):
    # Put 40 in the right subtree of 50.
    # This violates the BST ordering property.
    self.tree.root.right.left.key = 40

    self.assertFalse(self.tree.is_valid())

if __name__ == "__main__":
    unittest.main()
