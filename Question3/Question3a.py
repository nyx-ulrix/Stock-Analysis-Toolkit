"""
================================================================================
INF1008 Assignment 1 - Question 3a
Stable vs Unstable Sorting Analysis (Merge Sort vs Quick Sort)
================================================================================

Name: Yeap Jia Hui 
Student ID: 

Description:
    This program compares Merge Sort (Stable) and Quick Sort (Unstable)
    to demonstrate the concept of sorting stability.

    - Stability: Preserves the relative order of records with equal keys.
    - Test: Uses (key, id) pairs where 'key' is used for sorting and 'id'
      tracks the original position.

Algorithm Complexity:
    Merge Sort:
        - Time: O(n log n) always
        - Space: O(n) auxiliary space
        - Stability: Stable (<= comparisons)

    Quick Sort (Lomuto Partition):
        - Time: O(n log n) avg, O(n^2) worst case
        - Space: O(log n) stack space
        - Stability: Unstable (swaps across long distances)

Key Features:
    - Custom Record class to track stability
    - Implementation of both sorting algorithms
    - Stability checker function
    - Worst-case performance tests (Sorted, Reverse, Identical)
    - Large scale performance benchmark (n=1,000,000)

Data Structures Used:
1. ARRAY/LIST
    - Purpose: Storage of Records
2. CUSTOM RECORD CLASS
    - key: Sort criterion
    - id: Original index (stability tracker)

Input:
    - Generated random datasets
    - Worst-case pattern datasets

Output:
    - Execution time for both algorithms
    - Stability verification (True/False)
    - Demonstration on small n=10 dataset

================================================================================
"""

import random
import time
from dataclasses import dataclass


@dataclass
class Record:
    key: int  # sort key
    id: int   # original position (to detect stability)


def generate_data(size):
    random.seed(time.time())
    return [Record(random.randint(0, 99), i) for i in range(size)]


# ---------- Unstable Quick Sort on Record.key ----------

def quicksort_partition(arr, low, high):
    pivot = arr[high].key
    i = low - 1
    for j in range(low, high):
        if arr[j].key < pivot:  # < makes it unstable w.r.t. equal keys
            i += 1
            arr[i], arr[j] = arr[j], arr[i]
    arr[i + 1], arr[high] = arr[high], arr[i + 1]
    return i + 1


def quicksort(arr, low, high):
    if low < high:
        p = quicksort_partition(arr, low, high)
        quicksort(arr, low, p - 1)
        quicksort(arr, p + 1, high)


# ---------- Stable Merge Sort on Record.key ----------

def merge(arr, left, mid, right):
    L = arr[left:mid + 1]
    R = arr[mid + 1:right + 1]
    i = j = 0
    k = left

    # <= on key keeps it stable (take from left when equal)
    while i < len(L) and j < len(R):
        if L[i].key <= R[j].key:
            arr[k] = L[i]
            i += 1
        else:
            arr[k] = R[j]
            j += 1
        k += 1

    while i < len(L):
        arr[k] = L[i]
        i += 1
        k += 1

    while j < len(R):
        arr[k] = R[j]
        j += 1
        k += 1


def merge_sort(arr, left, right):
    if left < right:
        mid = left + (right - left) // 2
        merge_sort(arr, left, mid)
        merge_sort(arr, mid + 1, right)
        merge(arr, left, mid, right)


# ---------- Helper: check stability ----------

def is_stable(sorted_arr):
    # For each key, check if ids are non-decreasing
    last_by_key = {}
    for rec in sorted_arr:
        if rec.key in last_by_key:
            if rec.id < last_by_key[rec.key]:
                return False
        last_by_key[rec.key] = rec.id
    return True


def demo_small_dataset():
    print("=== Small demo with n = 10 ===")

    # Fixed data so output is easy to see (duplicate keys on purpose)
    small = [
        Record(5, 0),
        Record(3, 1),
        Record(5, 2),
        Record(5, 3),
        Record(1, 4),
        Record(3, 5),
        Record(5, 6),
        Record(2, 7),
        Record(3, 8),
        Record(5, 9),
    ]

    def print_records(msg, arr):
        print(msg)
        print("index : (key, id)")
        for i, r in enumerate(arr):
            print(f"{i:2d} : ({r.key}, {r.id})")
        print()

    # Show original
    print_records("Original array:", small)

    # Stable merge sort
    merge_input = small[:]  # copy
    merge_sort(merge_input, 0, len(merge_input) - 1)
    print_records("After STABLE merge_sort:", merge_input)
    print("Merge sort stable? ", is_stable(merge_input))
    print()

    # Unstable quick sort
    quick_input = small[:]  # copy
    quicksort(quick_input, 0, len(quick_input) - 1)
    print_records("After UNSTABLE quicksort:", quick_input)
    print("Quick sort stable? ", is_stable(quick_input))
    print()


def run_and_report(name, arr):
    from copy import deepcopy

    def print_head(msg, a, k=10):
        print(msg)
        for i, r in enumerate(a[:k]):
            print(f"{i:2d} : ({r.key}, {r.id})")
        if len(a) > k:
            print("...")
        print()

    print(f"=== Worst-case test: {name} (n = {len(arr)}) ===")

    # Merge sort
    merge_arr = deepcopy(arr)
    start = time.time()
    merge_sort(merge_arr, 0, len(merge_arr) - 1)
    end = time.time()
    print_head("Merge sort (first 10):", merge_arr)
    print(f"Merge sort time: {end - start:.4f} s")
    print("Merge sort stable? ", is_stable(merge_arr))
    print()

    # Quick sort
    quick_arr = deepcopy(arr)
    start = time.time()
    quicksort(quick_arr, 0, len(quick_arr) - 1)
    end = time.time()
    print_head("Quick sort (first 10):", quick_arr)
    print(f"Quick sort time: {end - start:.4f} s")
    print("Quick sort stable? ", is_stable(quick_arr))
    print("\n")


def worst_case_tests():
    n = 50_000   # choose a size that runs comfortably on your machine

    # 1. Already sorted data (ascending keys)
    sorted_data = [Record(i, i) for i in range(n)]
    run_and_report("already sorted ascending", sorted_data)

    # 2. Reverse sorted data (descending keys)
    reverse_data = [Record(n - 1 - i, i) for i in range(n)]
    run_and_report("reverse sorted descending", reverse_data)

    # 3. All identical keys
    identical_data = [Record(42, i) for i in range(n)]
    run_and_report("all identical keys", identical_data)


def main():
    demo_small_dataset()      # small visible n=10
    worst_case_tests()        # worst-case patterns
    n = 1_000_000             # large random dataset

    # large random merge sort
    data = generate_data(n)
    data_for_merge = data[:]
    start = time.time()
    merge_sort(data_for_merge, 0, n - 1)
    end = time.time()
    print(f"Merge sort took {end - start:.4f} seconds on {n} records")
    print("Merge sort stable? ", is_stable(data_for_merge))

    # large random quick sort
    data = generate_data(n)
    data_for_quick = data[:]
    start = time.time()
    quicksort(data_for_quick, 0, n - 1)
    end = time.time()
    print(f"Quick sort took {end - start:.4f} seconds on {n} records")
    print("Quick sort stable? ", is_stable(data_for_quick))


if __name__ == "__main__":
    main()
