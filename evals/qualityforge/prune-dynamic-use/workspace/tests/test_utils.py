import unittest

from shop.utils import slugify


class SlugTests(unittest.TestCase):
    def test_slugify(self):
        self.assertEqual(slugify("A B"), "a-b")


if __name__ == "__main__":
    unittest.main()
