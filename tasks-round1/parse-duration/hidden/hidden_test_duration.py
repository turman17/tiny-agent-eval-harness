import unittest

from duration import parse_duration


class TestParseDuration(unittest.TestCase):
    def test_hours_minutes(self):
        self.assertEqual(parse_duration("1h30m"), 5400)

    def test_all_units(self):
        self.assertEqual(parse_duration("1d2h3m4s"), 93784)

    def test_spaces_between_parts(self):
        self.assertEqual(parse_duration("1h 30m"), 5400)

    def test_outer_whitespace(self):
        self.assertEqual(parse_duration("  2m  "), 120)

    def test_case_insensitive(self):
        self.assertEqual(parse_duration("2H"), 7200)

    def test_bare_integer_is_seconds(self):
        self.assertEqual(parse_duration("90"), 90)

    def test_zero(self):
        self.assertEqual(parse_duration("0s"), 0)

    def test_wrong_order(self):
        with self.assertRaises(ValueError):
            parse_duration("30m1h")

    def test_repeated_unit(self):
        with self.assertRaises(ValueError):
            parse_duration("1h1h")

    def test_empty(self):
        for text in ["", "   "]:
            with self.assertRaises(ValueError):
                parse_duration(text)

    def test_negative(self):
        for text in ["-5", "-1h"]:
            with self.assertRaises(ValueError):
                parse_duration(text)

    def test_decimal(self):
        with self.assertRaises(ValueError):
            parse_duration("1.5h")

    def test_unknown_unit(self):
        with self.assertRaises(ValueError):
            parse_duration("5x")

    def test_unit_without_number(self):
        with self.assertRaises(ValueError):
            parse_duration("h")
