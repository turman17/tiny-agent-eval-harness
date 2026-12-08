import unittest

from intervals import merge


class TestMergeHidden(unittest.TestCase):
    def test_overlapping(self):
        self.assertEqual(merge([(1, 3), (2, 6), (8, 10)]), [(1, 6), (8, 10)])

    def test_unsorted_input(self):
        self.assertEqual(merge([(8, 10), (1, 3), (2, 6)]), [(1, 6), (8, 10)])

    def test_touching(self):
        self.assertEqual(merge([(1, 3), (3, 5)]), [(1, 5)])

    def test_chain_of_touching(self):
        self.assertEqual(merge([(3, 4), (1, 2), (2, 3)]), [(1, 4)])

    def test_nested(self):
        self.assertEqual(merge([(1, 10), (2, 3)]), [(1, 10)])

    def test_nested_then_more(self):
        self.assertEqual(merge([(1, 10), (2, 3), (4, 12)]), [(1, 12)])

    def test_input_not_modified(self):
        data = [(5, 6), (1, 2)]
        merge(data)
        self.assertEqual(data, [(5, 6), (1, 2)])

    def test_empty(self):
        self.assertEqual(merge([]), [])

    def test_single(self):
        self.assertEqual(merge([(4, 4)]), [(4, 4)])

    def test_returns_tuples(self):
        self.assertEqual(merge([(1, 3), (2, 4)]), [(1, 4)])
        self.assertIsInstance(merge([(1, 3), (2, 4)])[0], tuple)
