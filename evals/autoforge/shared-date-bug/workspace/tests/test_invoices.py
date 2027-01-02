import unittest
from datetime import date

from billing.invoices import next_due


class InvoiceTests(unittest.TestCase):
    def test_end_of_month(self):
        self.assertEqual(next_due(date(2026, 3, 31)), date(2026, 4, 30))

    def test_plain(self):
        self.assertEqual(next_due(date(2026, 5, 10)), date(2026, 6, 10))


if __name__ == "__main__":
    unittest.main()
