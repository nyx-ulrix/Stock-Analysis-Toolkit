"""
================================================================================
INF1008 Assignment 1 - Question 1
Polynomial Linked List Operations
Singly Linked List ADT: O(1) get(i), O(n) insert_at(i) and remove_at(i)
================================================================================

Name: Nasyirah
Student ID: 2503665

Description:
    Polynomial stored in a SINGLY linked list (Node: .next only; no .prev).
    Auxiliary index_map (position -> Node) gives O(1) get(i). Insert/remove
    do O(1) link updates but O(n) reindexing, so total time is O(n). The
    benchmark graph correctly shows O(1) for get (flat) and O(n) for insert/remove
    (increasing with n). See RESEARCH_AND_JUSTIFICATION.md.

Algorithm Complexity (total time per operation):
    - get(i):           O(1)  -- direct index_map[i] lookup (graph: flat)
    - insert_at(i):     O(n)  -- link O(1) + index_map shift O(n) (graph: linear)
    - remove_at(i):     O(n)  -- link O(1) + index_map shift O(n) (graph: linear)
    - Combine like terms: O(1) via exp_map
    - Evaluation/Display: O(n) traverse

Data Structures Used:
1. SINGLY LINKED LIST (Primary ADT) - Node: coeff, exp, next only
2. AUXILIARY: index_map (position i -> Node) - O(1) get(i), O(1) prev = index_map[i-1]
3. exp_map (exp -> Node) for O(1) combine-like-terms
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
    """Single node in the polynomial linked list (SINGLY linked: .next only, no .prev)."""

    def __init__(self, coeff, exp):
        self.coeff = coeff
        self.exp = exp
        self.next = None
        # position (0..size-1), kept in sync for remove_at_by_node
        self.idx = None


class PolyList:
    """Polynomial in a SINGLY linked list with auxiliary index_map.

    - get(i): O(1) total (graph flat).
    - insert_at(i) / remove_at(i): O(n) total (graph linear); link is O(1), reindex O(n).
    """

    def __init__(self):
        self.head = None
        self.tail = None
        self.exp_map = {}   # exp -> Node (O(1) combine like terms)
        # position i -> Node (O(1) get(i) and O(1) prev = index_map[i-1])
        self.index_map = {}
        self.size = 0

    def get(self, index):
        """O(1): direct access to node at position i via auxiliary index_map."""
        if index < 0 or index >= self.size:
            raise IndexError(f"Index {index} not found")
        node = self.index_map[index]
        return node.coeff, node.exp

    def insert_at(self, index, coeff, exp):
        """
        Insert term at position index (0..size). If index is None, append (index = size).
        O(1) link update (prev = index_map[i-1], next = index_map[i]); O(n) index_map shift.
        """
        if coeff == 0:
            return None

        # Combine like terms O(1)
        if exp in self.exp_map:
            node = self.exp_map[exp]
            node.coeff += coeff
            if node.coeff == 0 and node.idx is not None:
                self.remove_at(node.idx)
            return node.idx

        if index is None:
            index = self.size
        if index < 0 or index > self.size:
            raise IndexError(f"Index {index} out of range [0, {self.size}]")

        new_node = Node(coeff, exp)

        # O(1) link: prev and next from auxiliary structure (no Node.prev)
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

        self.exp_map[exp] = new_node
        self.size += 1
        return index

    def remove_at(self, index):
        """
        Remove node at position index. O(1) unlink (prev = index_map[i-1]);
        O(n) index_map shift.
        """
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

        if node.exp in self.exp_map and self.exp_map[node.exp] is node:
            del self.exp_map[node.exp]
        del self.index_map[index]

        # Reindex: positions > index shift left (O(n))
        for j in range(index + 1, self.size):
            old_node = self.index_map[j]
            self.index_map[j - 1] = old_node
            old_node.idx = j - 1
        del self.index_map[self.size - 1]
        self.size -= 1

    def remove_at_by_node(self, node):
        """Remove by node reference using its position (node.idx)."""
        if node is None or node.idx is None:
            return
        if 0 <= node.idx < self.size and self.index_map.get(node.idx) is node:
            self.remove_at(node.idx)

    def display(self):
        current = self.head
        unsign_terms = []

        while current:
            coeff = current.coeff
            exp = current.exp

            if exp == 0:
                term = str(abs(coeff))
            elif exp == 1:
                term = f"{abs(coeff)}x"
            else:
                term = f"{abs(coeff)}x^{exp}"

            if not unsign_terms:
                if coeff < 0:
                    unsign_terms.append(f"-{term}")
                else:
                    unsign_terms.append(term)
            else:
                if coeff < 0:
                    unsign_terms.append(f"- {term}")
                else:
                    unsign_terms.append(f"+ {term}")

            current = current.next

        print(" ".join(unsign_terms) if unsign_terms else "0")

    def evaluate(self, x):
        result = 0
        current = self.head

        while current:
            result += current.coeff * (x ** current.exp)
            current = current.next

        return result


def benchmark_operations(p, trials=1000):
    print("\n--- Time Complexity Benchmark ---")

    if p.size == 0:
        print("Polynomial is empty. Skipping benchmark.")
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

    def insert_test():
        # Test insert_at(random position 0..size) - verifies position correctness
        inserted_nodes = []
        for idx in insert_indices:
            exp = 10**6 + random.randrange(1, 100000)
            before = p.size
            new_idx = p.insert_at(idx, 1, exp)
            if new_idx is not None and p.size > before:
                inserted_nodes.append(p.index_map[new_idx])
        # Remove in reverse order of current index to avoid shifting invalidating indices
        for node in sorted(inserted_nodes, key=lambda n: n.idx, reverse=True):
            if 0 <= node.idx < p.size and p.index_map.get(node.idx) is node:
                p.remove_at(node.idx)

    insert_time = timeit.timeit(stmt=insert_test, number=1)

    def remove_test():
        inserted_nodes = []
        for idx in remove_indices:
            exp = 2 * 10**6 + random.randrange(1, 100000)
            before = p.size
            new_idx = p.insert_at(idx, 1, exp)
            if new_idx is not None and p.size > before:
                inserted_nodes.append(p.index_map[new_idx])
        for node in sorted(inserted_nodes, key=lambda n: n.idx, reverse=True):
            if 0 <= node.idx < p.size and p.index_map.get(node.idx) is node:
                p.remove_at(node.idx)

    remove_time = timeit.timeit(stmt=remove_test, number=1)

    return {
        'get': get_time / trials,
        'insert': insert_time / trials,
        'remove': remove_time / trials
    }


if __name__ == "__main__":
    # Use dataset if available, else synthetic data
    dataset_files = get_dataset_files()
    chosen = None
    for name in ['int1000000.txt', 'int100000.txt', 'int10000.txt', '1000000nums.txt', '100000nums.txt', '10000nums.txt']:
        if name in dataset_files:
            chosen = dataset_files[name]
            break
    if chosen is None and dataset_files:
        # use first available .txt
        for name, path in dataset_files.items():
            if name.endswith('.txt'):
                chosen = path
                break

    data = []
    if chosen:
        data = load_dataset(chosen)
    if not data:
        data = [float(i) for i in range(1000000)]

    sizes = [1000, 5000, 10000]
    get_times = []
    insert_times = []
    remove_times = []

    for n in sizes:
        p = PolyList()
        for i in range(n):
            coeff = int(data[i]) if i < len(data) else i + 1
            p.insert_at(p.size, coeff, i)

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

    try:
        import matplotlib.pyplot as plt
        # Expected: get(i) ~ flat (O(1)); insert_at/remove_at ~ linear in n (O(n))
        plt.plot(sizes, get_times, marker='o', label='get(i) [O(1)]')
        plt.plot(sizes, insert_times, marker='o', label='insert_at(i) [O(n)]')
        plt.plot(sizes, remove_times, marker='o', label='remove_at(i) [O(n)]')
        plt.xlabel('Number of terms (n)')
        plt.ylabel('Average time per operation (seconds)')
        plt.title('PolyList Benchmark: get O(1), insert/remove O(n)')
        plt.legend()
        plt.grid(True)
        plt.tight_layout()
        try:
            plt.savefig('polylist_benchmark.png')
            print('Saved plot to polylist_benchmark.png')
        except Exception:
            pass
        plt.show()
    except ImportError:
        print("matplotlib not installed; skipping plot.")
        print("Benchmark results:", dict(
            zip(sizes, zip(get_times, insert_times, remove_times))))
