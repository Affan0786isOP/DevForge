import unittest

from shop import Cart, format_money


class CartTests(unittest.TestCase):
    def test_total(self):
        cart = Cart()
        cart.add(250, 2)
        self.assertEqual(format_money(cart.total), "5.00")


if __name__ == "__main__":
    unittest.main()
