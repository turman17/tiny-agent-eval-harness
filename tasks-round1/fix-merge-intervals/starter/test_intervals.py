import unittest

from intervals import merge


class TestMerge(unittest.TestCase):
    def test_overlapping(self):
        self.assertEqual(merge([(1, 3), (2, 6), (8, 10)]), [(1, 6), (8, 10)])

    def test_disjoint(self):
        self.assertEqual(merge([(1, 2), (5, 6)]), [(1, 2), (5, 6)])


if __name__ == "__main__":
    unittest.main()
