import unittest

from table import render_table


class TestRenderTable(unittest.TestCase):
    def test_basic(self):
        out = render_table(["name", "qty"], [["apple", 3], ["kiwi", 12]])
        self.assertEqual(out, "name  | qty\n------+----\napple |   3\nkiwi  |  12")


if __name__ == "__main__":
    unittest.main()
