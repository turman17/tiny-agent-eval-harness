import unittest

from table import render_table


class TestRenderTableHidden(unittest.TestCase):
    def test_basic(self):
        out = render_table(["name", "qty"], [["apple", 3], ["kiwi", 12]])
        self.assertEqual(out, "name  | qty\n------+----\napple |   3\nkiwi  |  12")

    def test_bools_and_none(self):
        self.assertEqual(render_table(["a", "b"], [[True, None], [False, "x"]]),
                         "a   | b\n----+--\nyes |\nno  | x")

    def test_int_thousands(self):
        self.assertEqual(render_table(["n"], [[1234567], [-1234]]),
                         "        n\n---------\n1,234,567\n   -1,234")

    def test_float_two_decimals(self):
        self.assertEqual(render_table(["f"], [[1234.5], [2.0]]),
                         "       f\n--------\n1,234.50\n    2.00")

    def test_numeric_column_with_none(self):
        self.assertEqual(render_table(["v"], [[1], [2.5], [None]]),
                         "   v\n----\n   1\n2.50\n")

    def test_bool_makes_column_not_numeric(self):
        self.assertEqual(render_table(["v"], [[1], [True]]), "v\n---\n1\nyes")

    def test_all_none_column_is_left_aligned(self):
        self.assertEqual(render_table(["h", "e"], [["x", None]]), "h | e\n--+--\nx |")

    def test_wide_characters(self):
        self.assertEqual(render_table(["name", "n"], [["寿司", 1], ["abc", 22]]),
                         "name |  n\n-----+---\n寿司 |  1\nabc  | 22")

    def test_newline_in_cell(self):
        self.assertEqual(render_table(["t"], [["a\nb"]]), "t\n---\na b")

    def test_short_row_padded(self):
        self.assertEqual(render_table(["a", "b", "c"], [["x"]]), "a | b | c\n--+---+--\nx |   |")

    def test_long_row_raises(self):
        with self.assertRaises(ValueError):
            render_table(["a"], [["x", "y"]])

    def test_no_rows(self):
        self.assertEqual(render_table(["alpha", "b"], []), "alpha | b\n------+--")

    def test_no_trailing_spaces(self):
        out = render_table(["a", "b"], [["long value", None], ["x", "y"]])
        for line in out.split("\n"):
            self.assertEqual(line, line.rstrip())

    def test_shrink_takes_rightmost_on_tie(self):
        self.assertEqual(render_table(["aaaaaa", "bbbbbb"], [], max_width=14),
                         "aaaaaa | bbbb…\n-------+------")

    def test_shrink_widest_first(self):
        self.assertEqual(render_table(["id", "description"], [[7, "a long text"]], max_width=12),
                         "id | descri…\n---+--------\n 7 | a long…")

    def test_cut_wide_characters(self):
        self.assertEqual(render_table(["x", "n"], [["寿司寿司", 1]], max_width=10),
                         "x      | n\n-------+--\n寿司…  | 1")

    def test_cut_wide_character_leaves_gap(self):
        self.assertEqual(render_table(["x", "n"], [["寿司寿司", 1]], max_width=8),
                         "x    | n\n-----+--\n寿…  | 1")

    def test_cannot_fit_raises(self):
        with self.assertRaises(ValueError):
            render_table(["aaaa", "bbbb", "cccc"], [], max_width=10)
