import itertools
import random
import unittest

from marker_runs import Checkpoint, count


def oracle(n, b, m):
    events = [i for i in range(n) if b >> i & 1]
    closed = sum(any(m >> j & 1 for j in range(x + 1, y))
                 for x, y in zip(events, events[1:]))
    return Checkpoint(closed, bool(events), bool(events and m >> events[-1]))


class TestRuns(unittest.TestCase):
    def test_example(self):
        self.assertEqual(count(7, 0b1001001, 0b0100110), 2)

    def test_all_splits(self):
        for n in range(8):
            for word in itertools.product(range(3), repeat=n):
                b = sum(1 << i for i, x in enumerate(word) if x == 1)
                m = sum(1 << i for i, x in enumerate(word) if x == 2)
                expected = oracle(n, b, m)
                for i in range(n + 1):
                    k = (1 << i) - 1
                    a = Checkpoint().advance(i, b & k, m & k)
                    self.assertEqual(a.advance(n-i, b >> i, m >> i), expected)

    def test_long(self):
        rng = random.Random(78)
        for n in [63, 64, 65, 255, 256, 257, 1024]:
            for _ in range(40):
                b = rng.getrandbits(n)
                m = rng.getrandbits(n) & ~b
                self.assertEqual(Checkpoint().advance(n, b, m), oracle(n, b, m))

    def test_sparse(self):
        self.assertEqual(count(10**10, 1, 2), 0)
        x = Checkpoint().advance(2, 1, 2)
        self.assertEqual(x.advance(10**10, 0, 0), x)
        self.assertEqual(x.advance(1, 1, 0), Checkpoint(1, True, False))

    def test_reject_masks(self):
        for args in [(-1, 0, 0), (2, 3, 1), (0, 0, 1), (1, -1, 0),
                     (2, 0, 4), (True, 0, 0), (4, 0, False)]:
            with self.assertRaises(ValueError):
                count(*args)

    def test_reject_state(self):
        for args in [(0, False, True), (1, False, False), (-1, True, True),
                     (True, True, True), (0, 1, 0)]:
            with self.assertRaises(ValueError):
                Checkpoint(*args)
