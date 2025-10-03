import unittest
from resizer.processing import calculate_new_size

class TestResizeMath(unittest.TestCase):
    def test_landscape(self):
        self.assertEqual(calculate_new_size(4000, 2000, 2000), (2000, 1000))

    def test_portrait(self):
        self.assertEqual(calculate_new_size(2000, 4000, 2000), (1000, 2000))

    def test_square(self):
        self.assertEqual(calculate_new_size(3000, 3000, 1000), (1000, 1000))

    def test_min(self):
        w, h = calculate_new_size(1, 5000, 2000)
        self.assertEqual(w, 1)
        self.assertEqual(h, 2000)

if __name__ == '__main__':
    unittest.main()
