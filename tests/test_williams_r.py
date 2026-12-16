import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "indicator"))
from williams_r import williams_r


class WilliamsRTest(unittest.TestCase):
    def test_hand_computed_value_and_warmup(self):
        # Highest high 12, lowest low 8, close 11:
        # -100 * (12 - 11) / (12 - 8) = -25.
        result = williams_r([10, 11, 12], [8, 9, 9], [9, 10, 11], period=3)
        self.assertEqual(result[:2], [None, None])
        self.assertAlmostEqual(result[2], -25.0)

    def test_close_at_extremes(self):
        at_high = williams_r([10, 12], [8, 9], [9, 12], period=2)
        at_low = williams_r([10, 12], [8, 9], [9, 8], period=2)
        self.assertAlmostEqual(at_high[1], 0.0)
        self.assertAlmostEqual(at_low[1], -100.0)

    def test_flat_window_is_midpoint(self):
        result = williams_r([10, 10], [10, 10], [10, 10], period=2)
        self.assertEqual(result[1], -50.0)

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            williams_r([1], [1], [1], period=0)
        with self.assertRaises(ValueError):
            williams_r([1, 2], [1], [1, 2], period=2)


if __name__ == "__main__":
    unittest.main()
