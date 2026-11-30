import unittest

from calc import add, average
from report import format_total


class CalcTest(unittest.TestCase):
    def test_add(self):
        self.assertEqual(add(2, 3), 5)

    def test_average(self):
        self.assertEqual(average([2, 4]), 3)

    def test_format_total(self):
        self.assertEqual(format_total([1, 2]), "Total: 3")

    def test_add(self):
        self.assertEqual(add(2, 3), 5)


if __name__ == "__main__":
    unittest.main()
