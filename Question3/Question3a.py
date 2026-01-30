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
    - Dynamic dataset loading from DatasetLoader
    - Worst-case performance tests (Sorted, Reverse, Identical)
    - Large scale performance benchmark with real datasets

Data Structures Used:
1. ARRAY/LIST
    - Purpose: Storage of Records
2. CUSTOM RECORD CLASS
    - key: Sort criterion
    - id: Original index (stability tracker)

Input:
    - Real datasets from DatasetLoader (int and float datasets)
    - Worst-case pattern datasets
    - Generated random datasets

Output:
    - Execution time for both algorithms
    - Stability verification (True/False)
    - Demonstration on small n=10 dataset

================================================================================
"""

import random
import os
import time
import sys
from dataclasses import dataclass


# Increase recursion limit for Quick Sort (though it will still fail on worst cases)
sys.setrecursionlimit(50000)
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(CURRENT_DIR)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from Datasets.DatasetLoader import load_dataset, get_dataset_files, get_datasets_dir

@dataclass
class Record:
    key: int  # sort key
    id: int   # original position (to detect stability)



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
    """
    For each key, check if ids are non-decreasing.
    Returns True if stable, False otherwise.
    """
    last_by_key = {}
    for rec in sorted_arr:
        if rec.key in last_by_key:
            if rec.id < last_by_key[rec.key]:
                return False
        last_by_key[rec.key] = rec.id
    return True


def demo_small_dataset():
    """Demonstrate stability on a small, hand-crafted dataset."""
    print("=" * 70)
    print("=== Small Demo with n = 10 ===")
    print("=" * 70)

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
    print("✓ Merge sort stable? ", is_stable(merge_input))
    print()

    # Unstable quick sort
    quick_input = small[:]  # copy
    quicksort(quick_input, 0, len(quick_input) - 1)
    print_records("After UNSTABLE quicksort:", quick_input)
    print("✗ Quick sort stable? ", is_stable(quick_input))
    print()


def run_and_report(name, arr, show_first_n=10):
    """
    Run both sorting algorithms on the given array and report results.
    """
    from copy import deepcopy

    def print_head(msg, a, k=show_first_n):
        print(msg)
        for i, r in enumerate(a[:k]):
            print(f"  {i:2d} : (key={r.key:3d}, id={r.id})")
        if len(a) > k:
            print("  ...")
        print()

    print("=" * 70)
    print(f"Test: {name}")
    print(f"Size: n = {len(arr):,}")
    print("=" * 70)

    # Merge sort
    merge_arr = deepcopy(arr)
    print("\n[Merge Sort - Stable]")
    start = time.time()
    merge_sort(merge_arr, 0, len(merge_arr) - 1)
    end = time.time()
    merge_time = end - start
    merge_stable = is_stable(merge_arr)
    
    print_head("  First 10 elements:", merge_arr)
    print(f"  Time: {merge_time:.4f} s")
    print(f"  Stable: {merge_stable}")

    # Quick sort
    quick_arr = deepcopy(arr)
    print("\n[Quick Sort - Unstable]")
    try:
        start = time.time()
        quicksort(quick_arr, 0, len(quick_arr) - 1)
        end = time.time()
        quick_time = end - start
        quick_stable = is_stable(quick_arr)
        
        print_head("  First 10 elements:", quick_arr)
        print(f"  Time: {quick_time:.4f} s")
        print(f"  Stable: {quick_stable}")
        
        # Performance comparison
        if quick_time > 0:
            speedup = merge_time / quick_time
            print(f"\n  Performance: Quick Sort is {speedup:.2f}x {'faster' if speedup > 1 else 'slower'} than Merge Sort")
            
    except RecursionError:
        print("  First 10 elements: FAILED - RecursionError")
        print("  Time: N/A (exceeded recursion limit)")
        print("  Stable: N/A (sorting failed)")
        print("\n  ⚠ Note: Quick Sort hit worst-case O(n²) with O(n) stack depth.")
        print("  This demonstrates why Quick Sort performs poorly on certain patterns.")
    
    print()


def worst_case_tests():
    """Test worst-case scenarios for both algorithms."""
    print("\n" + "=" * 70)
    print("WORST-CASE SCENARIO TESTS")
    print("=" * 70)
    print("\nThese tests demonstrate Quick Sort's poor performance on specific patterns.\n")
    
    n = 5_000   # Smaller size to avoid recursion errors but still show the behavior
    
    # 1. Already sorted data (ascending keys)
    sorted_data = [Record(i, i) for i in range(n)]
    run_and_report("Already Sorted (Ascending)", sorted_data)

    # 2. Reverse sorted data (descending keys)
    reverse_data = [Record(n - 1 - i, i) for i in range(n)]
    run_and_report("Reverse Sorted (Descending)", reverse_data)

    # 3. All identical keys
    identical_data = [Record(42, i) for i in range(n)]
    run_and_report("All Identical Keys", identical_data)


def test_with_datasets():
    """Load and test with real datasets from DatasetLoader."""
    print("\n" + "=" * 70)
    print("REAL DATASET TESTS")
    print("=" * 70)
    print("\nTesting with datasets loaded from DatasetLoader...\n")
    
    datasets = get_dataset_files()
    
    if not datasets:
        print("No datasets found. Skipping dataset tests.")
        print("Please ensure dataset files (.txt) are available.")
        return
    
    # Sort datasets by size for organized output
    sorted_datasets = sorted(datasets.items(), key=lambda x: x[0])
    
    print(f"Found {len(datasets)} dataset(s):\n")
    for filename, _ in sorted_datasets:
        print(f"  • {filename}")
    print()
    
    # Test each dataset
    for filename, filepath in sorted_datasets:
        print(f"\n{'='*70}")
        print(f"Loading: {filename}")
        print(f"{'='*70}")
        
        data = load_dataset(filepath)
        
        if not data:
            print(f"  ⚠ Skipped (empty or unreadable)\n")
            continue
        
        print(f"Loaded {len(data):,} values")
        
        # Convert to Records
        
        records = [Record(key=value, id=i) for i, value in enumerate(data)] 
        run_and_report(filename, records)


def test_with_random_data():
    """Test with large random dataset."""
    print("\n" + "=" * 70)
    print("RANDOM DATASET TEST")
    print("=" * 70)
    print("\nTesting with randomly generated data...\n")
    
    n = 100_000  # Large random dataset
    print(f"Generating {n:,} random records...")
    
    # Generate random data
    data = generate_data(n)
    
    # Run comparison
    run_and_report("Random Data", data)


def print_summary():
    """Print summary of findings."""
    print("\n" + "=" * 70)
    print("SUMMARY OF FINDINGS")
    print("=" * 70)
    print("""
Key Observations:

1. STABILITY:
   • Merge Sort maintains the relative order of equal keys (STABLE)
   • Quick Sort does NOT maintain this order (UNSTABLE)

2. PERFORMANCE:
   • On random data: Quick Sort is often faster than Merge Sort
   • On sorted data: Quick Sort hits worst-case O(n²) performance
   • On identical keys: Quick Sort again shows O(n²) behavior

3. RELIABILITY:
   • Merge Sort: Consistent O(n log n) performance in all cases
   • Quick Sort: Variable performance, can fail on worst-case patterns

4. PRACTICAL IMPLICATIONS:
   • Use Merge Sort when stability is required
   • Use Merge Sort when data patterns are unknown/untrusted
   • Quick Sort is faster on average but unreliable on worst cases
""")
    print("=" * 70)


def main():
    print("\n" + "=" * 70)
    print("STABLE vs UNSTABLE SORTING ANALYSIS")
    print("Merge Sort (Stable) vs Quick Sort (Unstable)")
    print("=" * 70)
    
    # 1. Small demonstration
    demo_small_dataset()
    
    # 2. Worst-case tests
    worst_case_tests()
    
    # 3. Test with real datasets (if available)
    test_with_datasets()
    
    # 4. Random data test
    test_with_random_data()
    
    # 5. Print summary
    print_summary()
    
    print("\n" + "=" * 70)
    print("ANALYSIS COMPLETE")
    print("=" * 70)
    print()


if __name__ == "__main__":
    main()


