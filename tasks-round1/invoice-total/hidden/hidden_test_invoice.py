import unittest

from billing.discounts import UnknownDiscount
from billing.invoice import invoice_total


def line(qty, price, sku="A-1"):
    return {"sku": sku, "qty": qty, "unit_price": price}


class TestInvoiceHidden(unittest.TestCase):
    def test_simple(self):
        self.assertEqual(invoice_total([line(2, "10.00")]), 2165)

    def test_several_lines(self):
        # 2 x 12.50 + 3 x 0.10 = 25.30; tax 2.08725 -> 2.09
        lines = [line(2, "12.50"), line(3, "0.10", "B-2")]
        self.assertEqual(invoice_total(lines), 2739)

    def test_empty(self):
        self.assertEqual(invoice_total([]), 0)

    def test_tax_rounds_half_up(self):
        # tax on 10.00 is 82.5 cents -> 83 (round() would give 82)
        self.assertEqual(invoice_total([line(1, "10.00")]), 1083)

    def test_percent_discount_rounds_half_up(self):
        # 10% of 10.05 is 100.5 cents -> 101; 904 + tax 74.58 -> 75
        self.assertEqual(invoice_total([line(1, "10.05")], "WELCOME10"), 979)

    def test_fixed_discount(self):
        # 20.00 - 5.00 = 15.00; tax 123.75 -> 124
        self.assertEqual(invoice_total([line(1, "20.00")], "FIVEOFF"), 1624)

    def test_fixed_discount_floors_at_zero(self):
        self.assertEqual(invoice_total([line(1, "3.00")], "FIVEOFF"), 0)

    def test_code_case_and_whitespace(self):
        self.assertEqual(invoice_total([line(1, "10.05")], "  welcome10 "), 979)

    def test_unknown_code(self):
        with self.assertRaises(UnknownDiscount):
            invoice_total([line(1, "10.00")], "BOGUS")

    def test_bad_qty(self):
        for qty in [0, -1]:
            with self.assertRaises(ValueError):
                invoice_total([line(qty, "10.00")])
