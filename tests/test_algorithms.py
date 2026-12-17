"""Correctness checks for every algorithm in the suite.

Run:  python -m unittest discover tests     (or: pytest)
"""
import cmath
import os
import random
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for sub in ("", "Question1", "Question2", "Question3"):
    sys.path.insert(0, os.path.join(ROOT, sub))

from Question1 import FastHashList, HashList, HybridList, check_consistency  # noqa: E402
from Question2a import (fft_inplace_radix2, brute_force_sat_timed,  # noqa: E402
                        sat_gen_unsat_contradiction, sat_gen_last_solution_all_true)
from Question3a import Record, merge_sort, quicksort, is_stable  # noqa: E402
from Question3b import bucket_sort  # noqa: E402
from Datasets.DatasetLoader import load_dataset  # noqa: E402


class TestPolynomialLists(unittest.TestCase):
    def test_fast_hashlist_combines_and_removes(self):
        p = FastHashList()
        p.insert_at(None, 3, 2)          # 3x^2
        p.insert_at(None, 5, 0)          # 5
        p.insert_at(0, 4, 1)             # 4x at the front
        self.assertEqual(p.get(0), (4, 1))
        p.insert_at(None, -3, 2)         # 3x^2 - 3x^2 cancels out
        self.assertEqual(p.size, 2)
        self.assertNotIn(2, p.key_to_idx)
        for key, idx in p.key_to_idx.items():
            self.assertEqual(p.get(idx)[1], key)

    def test_hashlist_keeps_order(self):
        h = HashList()
        for i, key in enumerate([5, 7, 9]):
            h.insert_at(i, 1, key)
        h.insert_at(1, 2, 6)
        h.remove_at(0)
        keys = [h.get(i)[1] for i in range(3)]
        self.assertEqual(keys, [6, 7, 9])

    def test_hybrid_views_agree(self):
        hy = HybridList()
        rnd = random.Random(1)
        for _ in range(200):
            if hy.size and rnd.random() < 0.3:
                hy.remove_at(rnd.randrange(hy.size))
            else:
                hy.insert_at(rnd.randrange(hy.size + 1), rnd.randint(1, 9), rnd.randrange(50))
        self.assertTrue(check_consistency(hy))


class TestComplexity(unittest.TestCase):
    def test_fft_matches_naive_dft(self):
        rnd = random.Random(0)
        a = [complex(rnd.random(), rnd.random()) for _ in range(64)]
        n = len(a)
        dft = [sum(a[t] * cmath.exp(-2j * cmath.pi * k * t / n) for t in range(n)) for k in range(n)]
        fft_inplace_radix2(a)
        for x, y in zip(a, dft):
            self.assertAlmostEqual(abs(x - y), 0, places=9)

    def test_sat_statuses(self):
        self.assertEqual(brute_force_sat_timed(sat_gen_unsat_contradiction(), 4)["status"], "UNSAT")
        r = brute_force_sat_timed(sat_gen_last_solution_all_true(6), 6)
        self.assertEqual((r["status"], r["checked"]), ("SAT", 64))


class TestSorting(unittest.TestCase):
    def setUp(self):
        rnd = random.Random(2)
        self.records = [Record(key=rnd.randrange(20), id=i) for i in range(500)]

    def test_merge_sort_sorted_and_stable(self):
        arr = list(self.records)
        merge_sort(arr, 0, len(arr) - 1)
        self.assertEqual([r.key for r in arr], sorted(r.key for r in self.records))
        self.assertTrue(is_stable(arr))

    def test_quick_sort_sorted_but_unstable(self):
        arr = list(self.records)
        quicksort(arr, 0, len(arr) - 1)
        self.assertEqual([r.key for r in arr], sorted(r.key for r in self.records))
        self.assertFalse(is_stable(arr))

    def test_bucket_sort_on_real_dataset(self):
        data = load_dataset(os.path.join(ROOT, "Datasets", "float1000.txt"))
        self.assertEqual(len(data), 1000)
        self.assertEqual(bucket_sort(data), sorted(data))
        self.assertEqual(bucket_sort([2.0, 2.0, 2.0]), [2.0, 2.0, 2.0])


if __name__ == "__main__":
    unittest.main()
