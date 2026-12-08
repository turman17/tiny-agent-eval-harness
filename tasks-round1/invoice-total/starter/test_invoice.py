import unittest

from billing.invoice import invoice_total


class TestInvoice(unittest.TestCase):
    def test_simple(self):
        lines = [{"sku": "A-1", "qty": 2, "unit_price": "10.00"}]
        self.assertEqual(invoice_total(lines), 2165)


if __name__ == "__main__":
    unittest.main()
