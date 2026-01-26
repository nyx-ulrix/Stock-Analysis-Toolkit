import re
import os
import time


def bucket_sort(input_list):
    """
    Sorts a list of numbers using Bucket Sort.
    Time: O(n+k) avg, stable via index tuples.
    """
    n = len(input_list)
    if n <= 1:
        return input_list

    # Create buckets
    # Dynamic bucket count optimization: max(2, n // 10 + 1)
    num_buckets = max(2, n // 10 + 1)
    buckets = [[] for _ in range(num_buckets)]

    # Put array elements in different buckets
    max_val = max(input_list)
    min_val = min(input_list)

    # Range calculation to ensure elements fit within index 0 to num_buckets-1
    # Avoid division by zero if all elements are the same
    data_range = max((max_val - min_val), 1)

    for i, item in enumerate(input_list):
        # Calculate bucket index based on value distribution
        # Use item for value, i for stability
        bi = int((item - min_val) / data_range * (num_buckets - 1))
        buckets[bi].append((item, i))

    # Sort individual buckets and
    sorted_list = []
    for bucket in buckets:
        # Python's sort is a stable Timsort implementation so no need to put in another sub algorithmn
        # It will sort by value first, then by original index
        bucket.sort()
        # Extend only the values
        sorted_list.extend(value[0] for value in bucket)

    return sorted_list


def loadDataToList(inputFilename):
    filepath = os.path.abspath(inputFilename)
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"File not found: {filepath}")

    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
        elements = re.split(r'\s+', content.strip())
        # Clean empty strings
        return [elem for elem in elements if elem]


def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    dataset_dir = os.path.join(script_dir, '..', 'Datasets')
    dataset_dir = os.path.abspath(dataset_dir)

    print(f"Looking for datasets in: {dataset_dir}")

    files = []
    if os.path.exists(dataset_dir):
        files = [f for f in os.listdir(dataset_dir) if f.endswith('.txt')]

    if files:
        print("\nAvailable datasets:")
        for i, f in enumerate(files):
            print(f"{i + 1}. {f}")
        print()
    else:
        print("No .txt files found in Datasets.")

    # Tell user taht it can only sort numbers
    print("Mode: Numeric Sort")

    file_input = input(
        f"Please enter the filename to load (or number 1-{len(files)}): ")

    dataFileName = file_input
    # Try to resolve the file path
    if file_input.isdigit() and 1 <= int(file_input) <= len(files):
        dataFileName = os.path.join(dataset_dir, files[int(file_input) - 1])
    elif not os.path.exists(file_input) and os.path.exists(os.path.join(dataset_dir, file_input)):
        dataFileName = os.path.join(dataset_dir, file_input)

    # Validation
    if not os.path.exists(dataFileName):
        print(f"File not found: {dataFileName}")
        return

    # Print confirmation of loaded file
    loaded_name = os.path.basename(dataFileName)
    if loaded_name in files:
        print(f"Loading file {loaded_name}")

    try:
        raw_data = loadDataToList(dataFileName)

        # Convert data based on user selection - Enforce Numeric
        try:
            processed_data = [float(x) for x in raw_data]
        except ValueError:
            print(
                "Error: Dataset contains non-numeric values. Only numeric data is supported.")
            return

        print(f"Original: {processed_data[:10]}...")

        start_time = time.time()
        sorted_result = bucket_sort(processed_data)
        end_time = time.time()

        print("Sorted array is:")
        for item in sorted_result:
            print(item)

        print(
            f"\n Runtime: {end_time - start_time:.6f} seconds")

    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    main()
