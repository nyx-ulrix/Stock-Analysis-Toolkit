"""
================================================================================
INF1008 Assignment 1 - Question 3a
Stable vs Unstable Sorting Analysis (Merge Sort vs Quick Sort)
================================================================================

Name: Yeap Jia Hui 
Student ID: 2501588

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

    Quick Sort:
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

import os
import time
import sys
from dataclasses import dataclass
from copy import deepcopy


# Increase recursion limit for Quick Sort
sys.setrecursionlimit(100000)

# Setup path for DatasetLoader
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
    """Merge with index-based approach to avoid list slicing overhead."""
    # Create temporary arrays only for the actual merge operation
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

    # Copy remaining elements - optimized with slicing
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
    Optimized: Early exit on first instability.
    """
    last_by_key = {}
    for rec in sorted_arr:
        key = rec.key
        if key in last_by_key and rec.id < last_by_key[key]:
            return False
        last_by_key[key] = rec.id
    return True


def time_sort(sort_fn, arr, name):
    """
    Execute sorting function and return execution time.
    Optimized timing wrapper to reduce code duplication.
    """
    start = time.time()
    sort_fn(arr)
    return time.time() - start


def run_and_report(name, arr, show_details=True):
    """
    Run both sorting algorithms on the given array and report results.
    The dataset size n is automatically determined from len(arr).
    """
    n = len(arr)  # n is determined from the dataset size
    
    print("=" * 70)
    print(f"Dataset: {name}")
    print(f"Size: n = {n:,}")
    print("=" * 70)

    # Merge sort
    merge_arr = deepcopy(arr)
    print("\n[Merge Sort - Stable]")
    start = time.time()
    merge_sort(merge_arr, 0, n - 1)
    merge_time = time.time() - start
    merge_stable = is_stable(merge_arr)
    
    if show_details and n <= 1000:
        print(f"  First 10 elements:")
        for i in range(min(10, n)):
            print(f"    {i:2d} : (key={merge_arr[i].key:3d}, id={merge_arr[i].id})")
        if n > 10:
            print("    ...")
    
    print(f"  Time: {merge_time:.4f} s")
    print(f"  Stable: {merge_stable}")

    # Quick sort
    quick_arr = deepcopy(arr)
    print("\n[Quick Sort - Unstable]")
    try:
        start = time.time()
        quicksort(quick_arr, 0, n - 1)
        quick_time = time.time() - start
        quick_stable = is_stable(quick_arr)
        
        if show_details and n <= 1000:
            print(f"  First 10 elements:")
            for i in range(min(10, n)):
                print(f"    {i:2d} : (key={quick_arr[i].key:3d}, id={quick_arr[i].id})")
            if n > 10:
                print("    ...")
        
        print(f"  Time: {quick_time:.4f} s")
        print(f"  Stable: {quick_stable}")
        
        # Performance comparison
        if quick_time > 0:
            speedup = merge_time / quick_time
            if speedup > 1:
                print(f"\n  Quick Sort is {speedup:.2f}x FASTER than Merge Sort")
            else:
                print(f"\n  Quick Sort is {1/speedup:.2f}x SLOWER than Merge Sort")
                print(f"  (This indicates worst-case O(n²) behavior)")
            
    except RecursionError:
        print("  Status: FAILED - RecursionError")
        print("  Time: N/A (exceeded recursion limit)")
        print("  Stable: N/A (sorting failed)")
        print("\n  Quick Sort hit worst-case O(n²) with O(n) stack depth.")
        print("  This demonstrates why Quick Sort is unreliable on certain data patterns.")
    
    print()


def main():
    # Get script and dataset directories (cached)
    dataset_dir = get_datasets_dir()

    # Create directory if it doesn't exist
    if not os.path.exists(dataset_dir):
        print(f"Warning: Dataset directory not found at {dataset_dir}")
        return

    print(f"Looking for datasets in: {dataset_dir}")

    # List available files using DatasetLoader utility
    datasets = get_dataset_files(dataset_dir)
    files = sorted(list(datasets.keys()))

    if files:
        print("\nAvailable datasets:")
        for i, f in enumerate(files, 1):
            file_path = datasets[f]
            size = os.path.getsize(file_path)
            print(f"{i}. {f} ({size:,} bytes)")
        print()
    else:
        print("No .txt files found in dataset directory.")
        return

    # Get file input
    file_input = input(
        f"Please enter the filename to load (or number 1-{len(files)}): ")

    dataFileName = file_input

    # Resolve file path
    if file_input.isdigit() and 1 <= int(file_input) <= len(files):
        dataFileName = datasets[files[int(file_input) - 1]]
    elif not os.path.exists(file_input) and os.path.exists(os.path.join(dataset_dir, file_input)):
        dataFileName = os.path.join(dataset_dir, file_input)

    # Validate file exists
    if not os.path.exists(dataFileName):
        print(f"\nError: File not found: {dataFileName}")
        print(f"\nSearched in:")
        print(f"  - Current directory: {os.getcwd()}")
        print(f"  - Dataset directory: {dataset_dir}")
        print("\nPlease ensure the file exists in one of these locations.")
        return

    # Confirm loaded file
    loaded_name = os.path.basename(dataFileName)
    print(f"\nLoading file: {loaded_name}")

    try:
        # Load data using DatasetLoader
        processed_data = load_dataset(dataFileName)

        if not processed_data:
            print("Error: Dataset is empty or contains non-numeric values.")
            return

        # Print dataset statistics
        print(f"\nDataset Statistics:")
        print(f"  Elements: {len(processed_data):,}")
        data_min, data_max = min(processed_data), max(processed_data)
        print(f"  Range: [{data_min:.2f}, {data_max:.2f}]")
        print(f"  Span: {data_max - data_min:.2f}")

        # Show preview
        preview_count = min(10, len(processed_data))
        print(
            f"\nOriginal (first {preview_count}): {processed_data[:preview_count]}")

        # Convert to Records with integer keys
        records = [Record(key=int(value), id=i) for i, value in enumerate(processed_data)]

        # Sort with timing - Merge Sort
        print("\n" + "=" * 70)
        print("MERGE SORT (STABLE)")
        print("=" * 70)
        merge_records = deepcopy(records)
        start_time = time.time()
        merge_sort(merge_records, 0, len(merge_records) - 1)
        merge_time = time.time() - start_time
        merge_stable = is_stable(merge_records)

        print(f"  Time: {merge_time:.6f} seconds")
        print(f"  Stable: {merge_stable}")
        print(f"  First 10 results (key, id):")
        for i in range(min(10, len(merge_records))):
            print(f"    [{i}] (key={merge_records[i].key}, id={merge_records[i].id})")

        # Sort with timing - Quick Sort
        print("\n" + "=" * 70)
        print("QUICK SORT (UNSTABLE)")
        print("=" * 70)
        quick_records = deepcopy(records)
        start_time = time.time()
        try:
            quicksort(quick_records, 0, len(quick_records) - 1)
            quick_time = time.time() - start_time
            quick_stable = is_stable(quick_records)

            print(f"  Time: {quick_time:.6f} seconds")
            print(f"  Stable: {quick_stable}")
            print(f"  First 10 results (key, id):")
            for i in range(min(10, len(quick_records))):
                print(f"    [{i}] (key={quick_records[i].key}, id={quick_records[i].id})")

            # Performance comparison
            if quick_time > 0:
                speedup = merge_time / quick_time
                if speedup > 1:
                    print(f"\n  Quick Sort is {speedup:.2f}x FASTER than Merge Sort")
                else:
                    print(f"\n  Quick Sort is {1/speedup:.2f}x SLOWER than Merge Sort")
        except RecursionError:
            print("  Status: FAILED - RecursionError (exceeded recursion limit)")

        # Save sorted results to file
        output_filename = "Question3aOutput.txt"
        output_path = os.path.join(dataset_dir, output_filename)

        try:
            with open(output_path, "w", encoding="utf-8") as f:
                f.write("MERGE SORT (STABLE) RESULTS:\n")
                f.write("(key, id)\n")
                for rec in merge_records:
                    f.write(f"({rec.key}, {rec.id})\n")
            print(f"\nSUCCESS: Sorted results saved to '{output_path}'")
        except Exception as e:
            print(f"\nWARNING: Failed to save output file: {e}")

        print(f"\n{'='*70}")

    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()


