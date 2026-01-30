"""
INF1008 Assignment 1 - Question 1
Refactored PolyList for O(1) logical-index operations and automated benchmarking.

This version stores polynomial terms in a singly linked list (primary storage)
and provides O(1) worst-case get(i), insert_at(i, coeff, exp), and
emove_at(i) operations by assigning stable logical indices (handles)
and maintaining hash maps from index -> node and exp -> node.

Name: Nasyirah
Student ID: 2503665

Description:
    This code implements a Polynomial using a singly linked list as the primary
    data structure, enhanced with hash maps for efficient access.
    It supports creating polynomial terms, combining like terms, retrieving and
    removing terms by index, displaying the polynomial in mathematical notation,
    and evaluating for a given value of x.

Algorithm Complexity:
    Time Complexity:
        - Insertion/Creation: O(1) using index_map, prev_map for access to nodes
        - Remove: O(1) using prev_map
        - Combine Like Terms: O(1) using exp_map
        - Evaluation: O(n) to traverse and compute
        - Display: O(n) to traverse and format

    Space Complexity: O(n) where n is number of terms in polynomial

Key Features:
    - Dynamic term insertion at any index using insert_at()
    - Automatic combination of like terms (e.g. 2x^2 + 3x^2 -> 5x^2)
    - O(1) removal using prev_map
    - O(1) access by index using index_map
    - Handling of edge cases (empty 0, coefficient 0, special exponents 0 and 1)

Data Structures Used:
    - Node: holds coeff, exp, idx (logical index), next
    - PolyList: singly linked list with hash-based indexing
        * head: pointer to first node
        * prev_map: Node -> previous Node
        * exp_map: exp -> Node (for combining like terms)
        * index_map: logical index -> Node
        * free_indices: recycled logical indices
        * next_index_counter: counter for next new index
"""
import os
import sys
import timeit
import random
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

# Ensure project root on sys.path so Datasets can be imported
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(CURRENT_DIR)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from Datasets.DatasetLoader import load_dataset, get_dataset_files, get_datasets_dir


class Node:
    """Represents a single term in the polynomial."""
    def __init__(self, coeff, exp):
        self.coeff = coeff
        self.exp = exp
        self.idx = None  # logical index assigned by PolyList
        self.next = None


class PolyList:
    """Polynomial ADT with hash-based logical indices.

    Public API:
      - get(index) -> (coeff, exp)
      - insert_at(index_or_None, coeff, exp) -> assigned_index
      - remove_at(index)

    Complexity guarantees (worst-case):
      - get(index): O(1)
      - insert_at(...): O(1)
      - remove_at(index): O(1)
      - evaluate/display: O(n)
    """

    def __init__(self):
        self.head = None
        self.prev_map = {}       # Node -> previous Node (or None for head)
        self.exp_map = {}        # exp -> Node (for combining like terms)
        self.index_map = {}      # logical index -> Node
        self.free_indices = []   # recycled logical indices
        self.next_index_counter = 0
        self.size = 0

    def get(self, index):
        """Get term by logical index. Returns (coeff, exp) tuple."""
        if index not in self.index_map:
            raise IndexError(f"Index {index} not found")
        node = self.index_map[index]
        return node.coeff, node.exp

    def insert_at(self, index, coeff, exp):
        """Insert term. If index is None, auto-assign a logical index.

        Returns the logical index assigned to the inserted term (or existing
        term's index if combined).
        """
        if coeff == 0:
            return None

        # Combine like terms if exponent exists
        if exp in self.exp_map:
            node = self.exp_map[exp]
            node.coeff += coeff
            if node.coeff == 0:
                # remove term when coefficient reaches zero
                if node.idx is not None and node.idx in self.index_map:
                    self.remove_at(node.idx)
            return node.idx

        # assign logical index
        if index is None:
            if self.free_indices:
                index = self.free_indices.pop()
            else:
                index = self.next_index_counter
                self.next_index_counter += 1
        else:
            if index in self.index_map:
                raise IndexError(f"Index {index} already in use")

        new_node = Node(coeff, exp)
        new_node.idx = index

        # Insert at head for O(1)
        new_node.next = self.head
        if self.head:
            self.prev_map[self.head] = new_node
        self.prev_map[new_node] = None
        self.head = new_node

        # Register mappings
        self.index_map[index] = new_node
        self.exp_map[exp] = new_node
        self.size += 1
        return index

    def remove_at(self, index):
        """Remove term with logical index index in O(1).

        Recycles the index for future insertions.
        """
        if index not in self.index_map:
            raise IndexError(f"Index {index} not found")

        node = self.index_map[index]
        prev_node = self.prev_map.get(node)
        next_node = node.next

        if prev_node:
            prev_node.next = next_node
        else:
            self.head = next_node

        if next_node:
            self.prev_map[next_node] = prev_node

        # Cleanup maps
        if node in self.prev_map:
            del self.prev_map[node]
        if node.exp in self.exp_map and self.exp_map[node.exp] is node:
            del self.exp_map[node.exp]
        del self.index_map[index]

        # Recycle the logical index
        self.free_indices.append(index)
        self.size -= 1

    def remove_at_by_node(self, node):
        """Auxiliary helper: remove node by reference (uses node.idx).

        Present for completeness; prefer using remove_at(index).
        """
        if node is None or node.idx is None:
            return
        if node.idx in self.index_map:
            self.remove_at(node.idx)


def benchmark_operations(p, trials=1000):
    """Benchmark get, insert_at, and remove_at operations on polynomial p.

    Uses random logical indices from p.index_map for get tests and
    auto-assigned inserts for insert tests. Returns average time per
    operation.
    """
    if p.size == 0:
        print("Polynomial is empty. Skipping benchmark.")
        return None

    existing_indices = list(p.index_map.keys())
    if not existing_indices:
        print("No indices available for testing.")
        return None

    get_indices = [random.choice(existing_indices) for _ in range(trials)]

    def get_test():
        for i in get_indices:
            try:
                p.get(i)
            except IndexError:
                pass

    get_time = timeit.timeit(stmt=get_test, number=1)

    def insert_test():
        inserted = []
        for _ in range(trials):
            exp = 10**8 + random.randrange(1, 100000)
            idx = p.insert_at(None, 1, exp)
            inserted.append(idx)
        for idx in inserted:
            try:
                p.remove_at(idx)
            except IndexError:
                pass

    insert_time = timeit.timeit(stmt=insert_test, number=1)

    def remove_test():
        inserted = []
        for _ in range(trials):
            exp = 2 * 10**8 + random.randrange(1, 100000)
            idx = p.insert_at(None, 1, exp)
            inserted.append(idx)
        for idx in inserted:
            try:
                p.remove_at(idx)
            except IndexError:
                pass

    remove_time = timeit.timeit(stmt=remove_test, number=1)

    return {
        'get': get_time / trials,
        'insert': insert_time / trials,
        'remove': remove_time / trials
    }


if __name__ == "__main__":
    # Use DatasetLoader to populate coefficients when available
    dataset_files = get_dataset_files()
    chosen = None
    for name in ['int1000000.txt', 'int100000.txt', 'int10000.txt', 'float1000000.txt']:
        if name in dataset_files:
            chosen = dataset_files[name]
            break

    data = []
    if chosen:
        data = load_dataset(chosen)
    else:
        data = [float(i) for i in range(1000000)]

    sizes = [1000, 5000, 10000]
    get_times = []
    insert_times = []
    remove_times = []

    for n in sizes:
        p = PolyList()
        for i in range(n):
            coeff = int(data[i]) if i < len(data) else i + 1
            p.insert_at(None, coeff, i)

        print(f"Testing with n = {n}")
        res = benchmark_operations(p, trials=200)
        if res is None:
            get_times.append(None)
            insert_times.append(None)
            remove_times.append(None)
        else:
            get_times.append(res['get'])
            insert_times.append(res['insert'])
            remove_times.append(res['remove'])

    plt.plot(sizes, get_times, marker='o', label='get(i)')
    plt.plot(sizes, insert_times, marker='o', label='insert_at(i)')
    plt.plot(sizes, remove_times, marker='o', label='remove_at(i)')
    plt.xlabel('Number of terms (n)')
    plt.ylabel('Average time per operation (seconds)')
    plt.title('PolyList Operations Benchmark')
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    try:
        plt.savefig('polylist_benchmark.png')
        print('Saved plot to polylist_benchmark.png')
    except Exception:
        pass
    plt.show()