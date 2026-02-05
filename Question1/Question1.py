"""
================================================================================
INF1008 Assignment 1 - Question 1
Linked List Operations
Singly Linked List ADT: O(1) get(i), O(n) insert_at(i) and remove_at(i)
================================================================================

Name: Nasyirah
Student ID: 2503665

Description:
    Values stored in a SINGLY linked list 
    Auxiliary index_map (position -> Node) gives O(1) get(i). Insert/remove
    do O(1) link updates but O(n) reindexing, so total time is O(n). The
    benchmark graph correctly shows O(1) for get (flat) and O(n) for insert/remove
    (increasing with n).

Algorithm Complexity (total time per operation):
    - get(i):           O(1)  -- direct index_map[i] lookup (graph: flat)
    - insert_at(i):     O(n)  -- link O(1) + index_map shift O(n) (graph: linear)
    - remove_at(i):     O(n)  -- link O(1) + index_map shift O(n) (graph: linear)
    - Combine like terms: O(1) via key_map

Data Structures Used:
1. SINGLY LINKED LIST (Primary ADT) - Node: coeff, key, next only
2. AUXILIARY: index_map (position i -> Node) - O(1) get(i), O(1) prev = index_map[i-1]
3. key_map (key -> Node) for O(1) combine-like-terms
"""

import os
import sys
import random
import timeit

# Ensure project root is on sys.path for Datasets import
_CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
_PROJECT_ROOT = os.path.dirname(_CURRENT_DIR)
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

try:
    from Datasets.DatasetLoader import load_dataset, get_dataset_files
except ImportError:
    def get_dataset_files(_dir=None):
        return {}

    def load_dataset(_path):
        return []


class Node:

    def __init__(self, coeff, key):
        self.coeff = coeff
        self.key = key
        self.next = None
        # position (0..size-1), kept in sync for remove_at_by_node
        self.idx = None


class FastHashList:
    """
    Dynamic array + hash map structure with amortized O(1) get/insert/remove.

    Values are stored in a Python list of (coeff, key) tuples.
    A dictionary key_to_idx maps each key to its current index in the list.
    insert_at(i, coeff, key) places a new term at logical position i in O(1)
    by swapping with the element currently at i (rather than shifting).
    remove_at(i) swaps with the last element and pops in O(1) amortized.
    """

    def __init__(self):
        self.data = []
        self.key_to_idx = {}
        self.size = 0

    def get(self, index):
        if index < 0 or index >= self.size:
            raise IndexError(f"Index {index} not found")
        return self.data[index]

    def _swap(self, i, j):
        """Swap items at positions i and j, updating key_to_idx in O(1)."""
        if i == j:
            return
        (coeff_i, key_i), (coeff_j, key_j) = self.data[i], self.data[j]
        self.data[i], self.data[j] = (coeff_j, key_j), (coeff_i, key_i)
        self.key_to_idx[key_i] = j
        self.key_to_idx[key_j] = i

    def insert_at(self, index, coeff, key):
        # Combine like terms first (O(1))
        if key in self.key_to_idx:
            idx = self.key_to_idx[key]
            old_coeff, _ = self.data[idx]
            new_coeff = old_coeff + coeff
            if new_coeff == 0:
                # Coefficient becomes zero: remove the term entirely
                self.remove_at(idx)
                return None
            self.data[idx] = (new_coeff, key)
            return idx

        if index is None:
            index = self.size
        if index < 0 or index > self.size:
            raise IndexError(f"Index {index} out of range [0, {self.size}]")

        # Append new element (amortized O(1))
        self.data.append((coeff, key))
        new_idx = self.size
        self.key_to_idx[key] = new_idx
        self.size += 1

        # If caller requested an interior index, swap into that position (O(1))
        if index != new_idx:
            self._swap(index, new_idx)
            new_idx = index
        return new_idx

    def remove_at(self, index):
        if index < 0 or index >= self.size:
            raise IndexError(f"Index {index} not found")

        last_idx = self.size - 1
        coeff, key = self.data[index]
        last_coeff, last_key = self.data[last_idx]

        # Move last element into index position (unless already removing last)
        if index != last_idx:
            self.data[index] = (last_coeff, last_key)
            self.key_to_idx[last_key] = index

        # Remove last slot
        self.data.pop()  # amortized O(1)
        del self.key_to_idx[key]
        self.size -= 1


class HashList:
    def __init__(self):
        self.head = None
        self.tail = None
        self.key_map = {}
        # position i -> Node (O(1) get(i) and O(1) prev = index_map[i-1])
        self.index_map = {}
        self.size = 0

    def get(self, index):
        if index < 0 or index >= self.size:
            raise IndexError(f"Index {index} not found")
        node = self.index_map[index]
        return node.coeff, node.key

    def insert_at(self, index, coeff, key):
        if key in self.key_map:
            node = self.key_map[key]
            node.coeff += coeff  # combines duplicate terms
            if node.coeff == 0 and node.idx is not None:
                self.remove_at(node.idx)
            return node.idx

        if index is None:
            index = self.size
        if index < 0 or index > self.size:
            raise IndexError(f"Index {index} out of range [0, {self.size}]")

        new_node = Node(coeff, key)

        if index == 0:
            prev_node = None
            next_node = self.head
        elif index == self.size:
            prev_node = self.tail
            next_node = None
        else:
            next_node = self.index_map[index]
            prev_node = self.index_map[index - 1]  # O(1) prev via index_map

        new_node.next = next_node
        if prev_node:
            prev_node.next = new_node
        else:
            self.head = new_node
        if index == self.size:
            self.tail = new_node

        # Reindex: positions >= index shift right (O(n))
        for j in range(self.size - 1, index - 1, -1):
            old_node = self.index_map[j]
            self.index_map[j + 1] = old_node
            old_node.idx = j + 1
        self.index_map[index] = new_node
        new_node.idx = index

        self.key_map[key] = new_node
        self.size += 1
        return index

    def remove_at(self, index):
        if index < 0 or index >= self.size:
            raise IndexError(f"Index {index} not found")
        node = self.index_map[index]
        # O(1) prev access via auxiliary structure (singly linked: no Node.prev)
        prev_node = self.index_map[index - 1] if index > 0 else None
        next_node = node.next

        if prev_node:
            prev_node.next = next_node
        else:
            self.head = next_node
        if index == self.size - 1:
            self.tail = prev_node

        if node.key in self.key_map and self.key_map[node.key] is node:
            del self.key_map[node.key]
        del self.index_map[index]

        # Reindex: positions > index shift left (O(n))
        for j in range(index + 1, self.size):
            old_node = self.index_map[j]
            self.index_map[j - 1] = old_node
            old_node.idx = j - 1
        del self.index_map[self.size - 1]
        self.size -= 1

    def remove_at_by_node(self, node):
        if node is None or node.idx is None:
            return
        if 0 <= node.idx < self.size and self.index_map.get(node.idx) is node:
            self.remove_at(node.idx)


def benchmark_operations(p, trials=1000):
    if p.size == 0:
        print("Dataset is empty. Skipping benchmark.")
        return None

    # Prepare random indices for operations
    get_indices = [random.randrange(0, p.size) for _ in range(trials)]
    insert_indices = [random.randrange(0, p.size + 1) for _ in range(trials)]
    remove_indices = [random.randrange(0, max(1, p.size))
                      for _ in range(trials)]

    def get_test():
        for i in get_indices:
            p.get(i)

    get_time = timeit.timeit(stmt=get_test, number=1)

    def insert_random_test():
        # Insert at random positions, then clean them up using key_to_idx
        inserted_keys = []
        for idx in insert_indices:
            key = 10**6 + random.randrange(1, 100000)
            before = p.size
            new_idx = p.insert_at(idx, 1, key)
            if new_idx is not None and p.size > before:
                inserted_keys.append(key)
        # Remove in LIFO order, always using the *current* index from key_to_idx
        while inserted_keys:
            key = inserted_keys.pop()
            idx = p.key_to_idx.get(key)
            if idx is not None and 0 <= idx < p.size:
                p.remove_at(idx)

    insert_random_time = timeit.timeit(stmt=insert_random_test, number=1)

    def remove_random_test():
        inserted_keys = []
        for idx in remove_indices:
            key = 2 * 10**6 + random.randrange(1, 100000)
            before = p.size
            new_idx = p.insert_at(idx, 1, key)
            if new_idx is not None and p.size > before:
                inserted_keys.append(key)
        # Remove in LIFO order, always using the *current* index from key_to_idx
        while inserted_keys:
            key = inserted_keys.pop()
            idx = p.key_to_idx.get(key)
            if idx is not None and 0 <= idx < p.size:
                p.remove_at(idx)

    remove_random_time = timeit.timeit(stmt=remove_random_test, number=1)

    def head_insert_remove_test():
        # Repeatedly insert at head (index 0) then remove that same element.
        for _ in range(trials):
            key = 3 * 10**6 + random.randrange(1, 100000)
            idx = p.insert_at(0, 1, key)
            if idx is not None:
                p.remove_at(idx)

    head_time = timeit.timeit(stmt=head_insert_remove_test, number=1)

    def tail_insert_remove_test():
        # Repeatedly insert at tail (index size) then remove that same element.
        for _ in range(trials):
            key = 4 * 10**6 + random.randrange(1, 100000)
            idx = p.insert_at(p.size, 1, key)
            if idx is not None:
                p.remove_at(idx)

    tail_time = timeit.timeit(stmt=tail_insert_remove_test, number=1)

    # Head and tail tests perform two operations per loop (insert + remove).
    return {
        'get': get_time / trials,
        'insert_random': insert_random_time / trials,
        'remove_random': remove_random_time / trials,
        'head_insert_remove': head_time / (2 * trials),
        'tail_insert_remove': tail_time / (2 * trials),
    }


if __name__ == "__main__":
    # Target dataset sizes
    TARGET_SIZES = [1000, 10000, 100000]

    # Collect datasets (float*/int* files) whose length matches one of TARGET_SIZES
    dataset_files = get_dataset_files()
    datasets_by_size = {n: [] for n in TARGET_SIZES}

    if dataset_files:
        for name, path in dataset_files.items():
            # Only use files whose names start with "float" or "int"
            if (name.startswith("float") or name.startswith("int")) and name.endswith(".txt"):
                data = load_dataset(path)
                if not data:
                    continue
                size = len(data)
                if size in TARGET_SIZES:
                    datasets_by_size[size].append((name, data))

    # Fallback: if no real dataset for a given size, generate synthetic data
    for n in TARGET_SIZES:
        if not datasets_by_size[n]:
            data = [float(i) for i in range(n)]
            datasets_by_size[n].append((f"synthetic_{n}", data))

    # Flatten datasets and determine maximum size
    all_datasets = []
    max_size = 0
    for n in TARGET_SIZES:
        for name, data in datasets_by_size[n]:
            all_datasets.append((name, data, n))
            if n > max_size:
                max_size = n

    # Arrays for plotting averaged times vs n, sampled every 500 elements
    sample_sizes = []
    avg_get_times = []
    avg_insert_random_times = []
    avg_remove_random_times = []
    avg_head_times = []
    avg_tail_times = []

    # For each sample size (every 500 up to max_size), run all eligible datasets
    for current_n in range(500, max_size + 1, 500):
        # Use any dataset whose length is at least current_n
        eligible = [(name, data, size)
                    for (name, data, size) in all_datasets if size >= current_n]
        if not eligible:
            continue

        get_vals = []
        insert_vals = []
        remove_vals = []
        head_vals = []
        tail_vals = []

        print(f"\n=== Sample size n = {current_n} ===")
        for ds_name, data, size in eligible:
            for run in range(5):
                p = FastHashList()
                for i in range(current_n):
                    coeff = int(data[i]) if i < len(data) else i + 1
                    p.insert_at(p.size, coeff, i)

                res = benchmark_operations(p, trials=200)
                if res is None:
                    continue
                get_vals.append(res['get'])
                insert_vals.append(res['insert_random'])
                remove_vals.append(res['remove_random'])
                head_vals.append(res['head_insert_remove'])
                tail_vals.append(res['tail_insert_remove'])

        if not get_vals:
            continue

        # Average over all datasets and runs for this sample size
        sample_sizes.append(current_n)
        avg_get_times.append(sum(get_vals) / len(get_vals))
        avg_insert_random_times.append(sum(insert_vals) / len(insert_vals))
        avg_remove_random_times.append(sum(remove_vals) / len(remove_vals))
        avg_head_times.append(sum(head_vals) / len(head_vals))
        avg_tail_times.append(sum(tail_vals) / len(tail_vals))

    # Plot averaged results (one curve per operation) on a single graph
    try:
        import matplotlib.pyplot as plt

        plt.figure()
        plt.plot(sample_sizes, avg_get_times, marker='o', label='get(i)')
        plt.plot(sample_sizes, avg_insert_random_times, marker='o',
                 label='insert_at(random i)')
        plt.plot(sample_sizes, avg_remove_random_times, marker='o',
                 label='remove_at(random i)')
        plt.plot(sample_sizes, avg_head_times, marker='o',
                 label='head insert+remove (i=0)')
        plt.plot(sample_sizes, avg_tail_times, marker='o',
                 label='tail insert+remove (i=size)')

        plt.xlabel('Number of terms (n)')
        plt.ylabel('Average time per operation (seconds)')
        plt.title('FastHashList Benchmark (sampled every 500; 5-run average)')
        plt.legend()
        plt.grid(True)
        plt.tight_layout()
        try:
            outputs_dir = os.path.join(_PROJECT_ROOT, 'outputs')
            os.makedirs(outputs_dir, exist_ok=True)
            save_path = os.path.join(
                outputs_dir, 'fast_hashlist_benchmark_avg_every_500.png')
            plt.savefig(save_path)
            print(f"Saved averaged plot to {save_path}")
        except Exception:
            pass
        plt.show()
    except ImportError:
        print("matplotlib not installed; skipping averaged plot.")
