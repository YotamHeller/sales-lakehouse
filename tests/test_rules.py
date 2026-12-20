import unittest
from decimal import Decimal
from src.rules import destination, headers, weight


class SalesChecks(unittest.TestCase):
    def test_isolation(self):
        self.assertNotEqual(destination("dev"), destination("prod"))
        with self.assertRaises(ValueError):
            destination("bronze")

    def test_headers(self):
        self.assertEqual(headers(["Item_Weight", "Item ID"]), ["item_weight", "item_id"])

    def test_bad_headers(self):
        for names in [["id"], ["item weight", "Item_Weight"]]:
            with self.assertRaises(ValueError):
                headers(names)

    def test_missing(self):
        for value in [None, "", "  "]:
            self.assertIsNone(weight(value))

    def test_numeric(self):
        self.assertEqual(weight(" 3.50 "), Decimal("3.5"))

    def test_invalid(self):
        for value in ["bad", "-1", "0", "NaN", "Infinity", "0.0000001"]:
            with self.assertRaises(ValueError):
                weight(value)

    def test_invalid_weight_format(self):
        for value in ["1_000", "1e3", "2E5"]:
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    weight(value)
