import unittest

from ledger.money import format_amount, parse_amount


class MoneyTests(unittest.TestCase):
    def test_parse(self):
        self.assertEqual(parse_amount("12.34"), 1234)
        self.assertEqual(parse_amount("-0.50"), -50)

    def test_format(self):
        self.assertEqual(format_amount(-50), "-0.50")


if __name__ == "__main__":
    unittest.main()
