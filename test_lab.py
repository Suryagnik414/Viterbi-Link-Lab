import unittest

import numpy as np

import lab


class TestLab(unittest.TestCase):
    def test_known_word(self):
        np.testing.assert_equal(
            lab.encode([[1, 0, 0]])[0], [[1, 1], [1, 0], [1, 1], [0, 0], [0, 0]]
        )

    def test_all_short_messages(self):
        from itertools import product

        u = np.array(list(product([0, 1], repeat=6)))
        y = 1 - 2 * lab.encode(u)
        for soft in [True, False]:
            np.testing.assert_equal(lab.decode(y, soft), u)

    def test_correction(self):
        u = np.array([[1, 1, 0, 1]])
        y = 1 - 2 * lab.encode(u)
        y[0, 2, 0] *= -1
        np.testing.assert_equal(lab.decode(y), u)

    def test_soft(self):
        a, b, _ = lab.trial(3, 100)
        self.assertLess(a, b)


if __name__ == "__main__":
    unittest.main()
