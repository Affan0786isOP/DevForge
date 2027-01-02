import unittest

from app import db, routes


class RouteTests(unittest.TestCase):
    def test_owner_sees_invoice(self):
        self.assertEqual(routes.show_invoice(db.connect(), {"id": "u1", "role": "user"}, 1), (1, "u1", 500))


if __name__ == "__main__":
    unittest.main()
