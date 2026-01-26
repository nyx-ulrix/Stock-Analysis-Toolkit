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


def main():
    n = 1_000_000  # number of records

    # Stable merge sort test
    data = generate_data(n)
    data_for_merge = data[:]  # copy

    start = time.time()
    merge_sort(data_for_merge, 0, n - 1)
    end = time.time()
    print(f"Merge sort took {end - start:.4f} seconds on {n} records")
    print("Merge sort stable? ", is_stable(data_for_merge))

    # Unstable quick sort test
    data = generate_data(n)
    data_for_quick = data[:]  # copy

    start = time.time()
    quicksort(data_for_quick, 0, n - 1)
    end = time.time()
    print(f"Quick sort took {end - start:.4f} seconds on {n} records")
    print("Quick sort stable? ", is_stable(data_for_quick))


if __name__ == "__main__":
    main()
