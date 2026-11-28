import random
import unittest

from mini_git.min_heap import MinHeap
from mini_git.sorting import insertion_sort, merge_sort, quick_sort

ALGORITHMS = (merge_sort, quick_sort, insertion_sort)


class SortingTest(unittest.TestCase):
    def test_sorts_edge_cases_and_random_input(self):
        rng = random.Random(0)
        cases = [[], [1], [3, 2, 1], [5, 1, 5, 1, 3], [rng.randint(0, 50) for _ in range(300)]]
        for sort_fn in ALGORITHMS:
            for data in cases:
                with self.subTest(fn=sort_fn.__name__, size=len(data)):
                    result = sort_fn(data)
                    self.assertEqual(len(result), len(data))
                    self.assertTrue(all(result[i] <= result[i + 1] for i in range(len(result) - 1)))
                    self.assertCountEqual(result, data)

    def test_does_not_mutate_input(self):
        for sort_fn in ALGORITHMS:
            data = [3, 1, 2]
            sort_fn(data)
            self.assertEqual(data, [3, 1, 2])

    def test_merge_and_insertion_sort_are_stable(self):
        pairs = [("b", 1), ("a", 2), ("b", 3), ("a", 4), ("c", 5), ("a", 6)]
        for sort_fn in (merge_sort, insertion_sort):
            result = sort_fn(pairs, key=lambda p: p[0])
            self.assertEqual([p[1] for p in result], [2, 4, 6, 1, 3, 5])

    def test_custom_key_reverses_order(self):
        self.assertEqual(merge_sort([1, 3, 2], key=lambda x: -x), [3, 2, 1])

    def test_quick_sort_handles_sorted_input_without_recursion_error(self):
        data = list(range(3000))
        self.assertEqual(quick_sort(data), data)


class MinHeapTest(unittest.TestCase):
    def test_pops_in_priority_order(self):
        heap = MinHeap()
        for p in (5, 1, 4, 2, 3, 0):
            heap.push(p, f"v{p}")
        self.assertEqual([heap.pop() for _ in range(len(heap))], ["v0", "v1", "v2", "v3", "v4", "v5"])

    def test_pop_empty_raises(self):
        with self.assertRaises(IndexError):
            MinHeap().pop()



class BenchmarkTest(unittest.TestCase):
    def test_benchmark_rows_cover_all_algorithms_and_inputs(self):
        from mini_git.benchmark import format_table, run_benchmark

        rows = run_benchmark((10, 20))
        self.assertEqual(len(rows), 2 * 2 * 3)
        self.assertTrue(format_table(rows).startswith("| input | n | algorithm | ms |"))


if __name__ == "__main__":
    unittest.main()
