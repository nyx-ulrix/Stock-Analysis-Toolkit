"""
================================================================================
Question 3b
Bucket Sort Implementation
================================================================================

Name: Malcolm Liew Jia En
Student ID: 2502260

Description:
    This code implements the Bucket Sort algorithm for sorting numeric data.
    Bucket sort distributes elements into buckets, sorts each bucket individually,
    then combines them to produce the final sorted array.

Algorithm Complexity:
    Time Complexity:
        - Average Case: O(n + k) where n = elements, k = buckets
        - Best Case: O(n + k) with uniform distribution
        - Worst Case: O(n²) when all elements map to one bucket
    

Bucket Selection Strategy:
    Uses square root n buckets (optimal balance between distribution and overhead)
    - Too few buckets leads to uneven distribution, slower sorting
    - Too many buckets leads to  memory overhead, diminishing returns

Chekclist:
    - Stable sorting (preserves relative order of equal elements)
    - Handles floating-point numbers
    - Adaptive bucket count based on input size
    - Comprehensive statistics and verification
    - Saves full sorted output to file

Data Structures Used:
1. LIST (Primary ADT)
    - Purpose: Store input data, buckets, and sorted output
    - Implementation: Python's dynamic array (list)
    - Key Operations:
        * append() - O(1) amortized for adding elements to buckets
        * extend() - O(k) for merging bucket contents
        * sort() - O(n log n) using Timsort for sorting individual buckets
        * Indexing - O(1) for random access
    - Usage Examples:
        * input_list: [45.2, 12.1, 67.8, ...] - stores input data
        * buckets: [[], [], [], ...] - 2D list where each bucket is a list
        * sorted_list: [12.1, 15.3, 45.2, ...] - final sorted output

2. TUPLE (Secondary ADT)
    - Purpose: Track original indices for stable sorting
    - Implementation: Immutable sequence
    - Key Operations:
        * Creation: (value, index) - O(1)
        * Access: tuple[0], tuple[1] - O(1)
        * Comparison: lexicographic ordering for sorting
    - Usage Examples:
        * (45.2, 0) - value 45.2 from original index 0
        * (12.1, 1) - value 12.1 from original index 1
    - Why Tuples?: Immutable, lightweight, naturally sortable by value then index

Input:
    Text file containing numeric data (whitespace-separated)
    Place files in ../Datasets/ or current directory

Output:
    - Complexity analysis
    - Dataset statistics
    - Bucket distribution statistics
    - Verification status
    - Full sorted array saved to Question3bOutput.txt

================================================================================
"""

import re
import os
import time


def bucket_sort(input_list, verbose=False):
    """
    Sorts a list of numbers using Bucket Sort.

    Time Complexity:
        - Average: O(n + k) where k = number of buckets
        - Worst: O(n²) when all elements in one bucket
    Space Complexity: O(n + k)

    Args:
        input_list: List of numeric values to sort
        verbose: Print bucket statistics

    Returns:
        Sorted list in ascending order
    """
    n = len(input_list)
    if n <= 1:
        return input_list

    # Optimal bucket count: √n balances distribution vs overhead
    # Too few buckets → uneven distribution, degraded performance
    # Too many buckets → memory overhead, sorting overhead
    num_buckets = max(2, int(n ** 0.5))
    buckets = [[] for _ in range(num_buckets)]

    # Calculate value range
    max_val = max(input_list)
    min_val = min(input_list)

    # Calculate range, avoid division by zero if all elements equal
    data_range = max((max_val - min_val), 1e-10)

    # Distribute elements into buckets with stability tracking
    for i, item in enumerate(input_list):
        # Map value to bucket index: normalize to [0, num_buckets-1]
        # Uses linear interpolation based on value's position in range
        bi = min(int((item - min_val) / data_range *
                 num_buckets), num_buckets - 1)
        buckets[bi].append((item, i))

    # Sort individual buckets and merge
    sorted_list = []
    for bucket in buckets:
        if bucket:  # Skip empty buckets
            # Python's Timsort is stable: sorts by value first, then index
            bucket.sort(key=lambda x: (x[0], x[1]))
            sorted_list.extend(value[0] for value in bucket)

    # Print statistics if requested
    if verbose:
        bucket_sizes = [len(b) for b in buckets if b]
        if bucket_sizes:
            avg_size = sum(bucket_sizes) / len(bucket_sizes)
            max_size = max(bucket_sizes)
            print(f"\nBucket Statistics:")
            print(f"  Total buckets: {num_buckets}")
            print(f"  Non-empty buckets: {len(bucket_sizes)}")
            print(f"  Average bucket size: {avg_size:.2f}")
            print(f"  Largest bucket: {max_size} elements")
            print(f"  Load balance: {max_size / avg_size:.2f}x average")

    return sorted_list


def loadDataToList(inputFilename):
    """Load numeric data from text file."""
    filepath = os.path.abspath(inputFilename)
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"File not found: {filepath}")

    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    elements = re.split(r'\s+', content.strip())
    return [elem for elem in elements if elem]


def main():
    # Get script and dataset directories
    script_dir = os.path.dirname(os.path.abspath(__file__))
    dataset_dir = os.path.join(os.path.dirname(script_dir), 'Datasets')

    # Create directory if it doesn't exist
    if not os.path.exists(dataset_dir):
        print(f"Warning: Dataset directory not found at {dataset_dir}")
        print("Looking for files in current directory instead...")
        dataset_dir = script_dir

    print(f"Looking for datasets in: {dataset_dir}")

    # List available files
    files = []
    if os.path.exists(dataset_dir):
        files = [f for f in os.listdir(dataset_dir) if f.endswith('.txt')]

    if files:
        print("\nAvailable datasets:")
        for i, f in enumerate(files):
            file_path = os.path.join(dataset_dir, f)
            size = os.path.getsize(file_path)
            print(f"{i + 1}. {f} ({size:,} bytes)")
        print()
    else:
        print("No .txt files found in dataset directory.")

    # Get file input
    file_input = input(
        f"Please enter the filename to load (or number 1-{len(files)}): ")

    dataFileName = file_input

    # Resolve file path
    if file_input.isdigit() and 1 <= int(file_input) <= len(files):
        dataFileName = os.path.join(dataset_dir, files[int(file_input) - 1])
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
        # Load data
        raw_data = loadDataToList(dataFileName)

        # Convert to numeric
        try:
            processed_data = [float(x) for x in raw_data]
        except ValueError:
            print(
                "Error: Dataset contains non-numeric values. Only numeric data is supported.")
            return

        # Print dataset statistics
        print(f"\nDataset Statistics:")
        print(f"  Elements: {len(processed_data):,}")
        print(
            f"  Range: [{min(processed_data):.2f}, {max(processed_data):.2f}]")
        print(f"  Span: {max(processed_data) - min(processed_data):.2f}")

        # Show preview
        preview_count = min(10, len(processed_data))
        print(
            f"\nOriginal (first {preview_count}): {processed_data[:preview_count]}")

        # Sort with timing
        start_time = time.time()
        sorted_result = bucket_sort(processed_data, verbose=True)
        end_time = time.time()

        # Display results (preview only)
        print(f"\nSorted (first {preview_count}):")
        for i, item in enumerate(sorted_result[:preview_count]):
            print(f"  [{i}] {item}")

        if len(sorted_result) > preview_count:
            print(
                f"  ... ({len(sorted_result) - preview_count} more elements)")

        # Save full sorted output to file
        output_filename = "Question3bOutput.txt"
        output_path = os.path.join(dataset_dir, output_filename)

        try:
            with open(output_path, "w", encoding="utf-8") as f:
                f.write("\n".join(str(x) for x in sorted_result))
            print(f"\nSUCCESS: Full sorted list saved to '{output_path}'")
        except Exception as e:
            print(f"\nWARNING: Failed to save output file: {e}")

        # Verify correctness
        is_sorted = all(sorted_result[i] <= sorted_result[i+1]
                        for i in range(len(sorted_result)-1))

        print(f"\nVerification: {'✓ PASSED' if is_sorted else '✗ FAILED'}")
        if is_sorted:
            print("  Array is correctly sorted in ascending order")

        print(f"\nRuntime: {end_time - start_time:.6f} seconds")

    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
