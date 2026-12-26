"""
================================================================================
INF1008 Assignment 1 - Question 1
Polynomial list operations and time-complexity benchmarking
================================================================================


High-level structure
====================
This file defines three closely related data structures plus a benchmark
driver for analysing their time complexity:

1. HashList  (PRIMARY ADT – singly linked list)
   - Original assignment-style implementation using a SINGLY linked list of
     `Node(coeff, key, next)` objects.
   - Maintains:
       * `index_map: i -> Node` so that get(i) is O(1) via `index_map[i]`.
       * `key_map: key -> Node` for O(1) "combine like terms" by key.
   - Complexity (HashList):
       * get(i)           : O(1) via `index_map`.
       * insert_at(i)     : O(n) overall — pointer updates are O(1) but
         reindexing `index_map` for all positions ≥ i costs O(n).
       * remove_at(i)     : O(n) overall for the same reindexing reason.
   - This is the **canonical singly linked list representation** that
     satisfies the storage requirement for Question 1.

2. FastHashList (SUPPLEMENTARY O(1) structure – array + hash map)
   - Optimised structure used by the benchmarking code.
   - Stores terms in:
       * `data = [(coeff, key), ...]`  (dynamic array),
       * `key_to_idx: key -> current index`  (hash map).
   - Key operations and their *amortized* / *worst-case* costs:
       * get(i)           : O(1) worst-case (direct list index),
       * insert_at(i, … ) : O(1) amortized
           - append new element at the end (amortized O(1) resize),
           - optionally swap it into logical position i in O(1),
           - if the key already exists, only the coefficient is updated,
       * remove_at(i)     : O(1) amortized
           - swap element at i with the last element,
           - update `key_to_idx` for the swapped key,
           - pop from the list (amortized O(1)).
   - Because we use swap-on-insert-into-middle and swap-on-remove, the
     *relative order of elements in the list is not stable*, but:
       * index-based access remains O(1), and
       * the mapping `key -> index` is always consistent.

3. HybridList (COORDINATOR – HashList + FastHashList)
   - A thin wrapper that holds **both** a `HashList` and a `FastHashList`:
       * `self.list` — primary, singly linked HashList (spec requirement),
       * `self.fast` — supplementary FastHashList (for O(1) analysis).
   - Official ADT operations (`get`, `insert_at`, `remove_at`) are defined
     in terms of `self.list` first, and then mirrored into `self.fast` so
     both layers contain logically equivalent polynomial terms.
   - This allows the report to clearly separate:
       * correctness and data-structure choice (HashList, singly linked), and
       * performance exploration (FastHashList, amortized O(1)).

Benchmark harness
=================
The `benchmark_operations` function plus the `if __name__ == "__main__"`
block build random test cases over multiple numerical datasets and measure:

    - get(i) on random positions,
    - insert_at(i, …) at random positions,
    - remove_at(i) after random insertions,
    - repeated head insert+remove (i = 0),
    - repeated tail insert+remove (i = current size).

All of these benchmarks are executed on a **FastHashList-compatible** object
(in this file, a `FastHashList` instance), so the resulting curves are
expected to be approximately flat with respect to n, consistent with
amortized **O(1)** behaviour for insert/remove and worst-case **O(1)** for
get.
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
        """
        Lightweight node used by the legacy HashList linked-list structure.

        Attributes
        ----------
        coeff : number
            Coefficient of the polynomial term.
        key : hashable
            Key associated with the term (e.g. exponent or variable id).
        next : Node | None
            Pointer to the next node in the singly linked list.
        idx : int | None
            Cached logical index in the list (0 .. size-1). This is kept in
            sync by HashList to allow O(1) removal by node reference.
        """
        self.coeff = coeff
        self.key = key
        self.next = None
        # position (0..size-1), kept in sync for remove_at_by_node
        self.idx = None


class FastHashList:
    """
    Dynamic array + hash map representation with amortized O(1) updates.

    High-level idea
    ---------------
    - Primary storage: `self.data`, a Python list of `(coeff, key)` tuples.
    - Auxiliary index: `self.key_to_idx`, mapping each `key` to its current
      index in `self.data`.

    Instead of shifting many elements when inserting or removing at arbitrary
    positions (which would be O(n)), we exploit *swap* operations:

    - On insertion at position i:
        1. Append the new term to the end of the list (amortized O(1)).
        2. If i is not the last index, swap the newly appended element with
           the element currently at position i, updating `key_to_idx` for
           both keys in O(1).

    - On removal at position i:
        1. Swap the element at i with the last element in the list (unless
           i is already the last index).
        2. Update `key_to_idx` for the swapped key in O(1).
        3. Pop the last position from the list (amortized O(1)).

    Complexity summary
    ------------------
    - get(i)                        : O(1) worst-case,
    - insert_at(i, coeff, key)      : O(1) amortized,
    - remove_at(i)                  : O(1) amortized,
    - combine-like-terms by key     : O(1) worst-case via `key_to_idx`.

    Trade-offs
    ----------
    Because we use swap-based updates, the logical "order" of elements in
    `self.data` is not stable: inserting or removing at the interior may
    move another element into that position. However, this does *not*
    affect correctness for:

        - random-access operations in the benchmark, or
        - polynomial evaluation that simply iterates over all terms.

    What we gain is that all key operations become O(1) amortized while
    still supporting index-based and key-based access in constant time.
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
    """
    Singly linked list with auxiliary index and key maps (legacy version).

    This class shows how to achieve O(1) get(i) using a linked list and an
    auxiliary `index_map`, at the cost of O(n) insert_at(i) and remove_at(i)
    due to reindexing. It is **not** used by the FastHashList benchmarks,
    but is retained to illustrate the original assignment approach.

    Data structures
    ---------------
    - Primary list: singly linked nodes starting at `self.head` and ending
      at `self.tail`.
    - `index_map: i -> Node`:
        * Allows O(1) get(i).
        * Also allows O(1) access to the predecessor of i via index i-1.
    - `key_map: key -> Node`:
        * Allows O(1) "combine like terms" by key.

    Complexity (HashList)
    ---------------------
    - get(i)           : O(1) via `index_map`.
    - insert_at(i)     : O(n) overall:
        * pointer manipulations are O(1),
        * but all nodes at positions >= i must be shifted one step to the
          right in `index_map` which is O(n).
    - remove_at(i)     : O(n) overall, for similar reindexing reasons.
    """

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


class HybridList:
    """
    Hybrid wrapper that couples a singly linked HashList with FastHashList.

    Purpose
    -------
    - **Primary ADT (spec requirement)**: `self.list` (a `HashList`) stores
      all polynomial terms in a *singly linked list* via `Node(coeff, key, next)`.
      This is the canonical representation that satisfies the "singly linked
      list" storage requirement for Question 1.
    - **Supplementary ADT (for O(1) analysis)**: `self.fast` (a
      `FastHashList`) mirrors the same logical polynomial content using a
      dynamic array + hash map, giving amortized O(1) insert/remove/get.

    Design
    ------
    - All official ADT operations (`get`, `insert_at`, `remove_at`) are
      defined in terms of the **HashList** first. That is, when the user
      calls `HybridList.insert_at`, we:

          1. Perform the operation on `self.list` (singly linked list),
             which may take O(n) time due to index-map reindexing.
          2. Mirror the same change into `self.fast` to keep a fast,
             O(1)-amortized view for benchmarking and verification.

    - Because `FastHashList` uses swap-based updates, the index positions in
      `self.fast` are *not* guaranteed to match those in `self.list`, but
      the set of `(coeff, key)` pairs is kept logically equivalent.

    Complexity
    ----------
    - From the perspective of the assignment's ADT:
        * `get(i)`           : O(1) via `HashList.index_map`,
        * `insert_at(i)`     : O(n) overall (HashList dominates),
        * `remove_at(i)`     : O(n) overall (HashList dominates).

    - For the supplementary `FastHashList` layer:
        * `fast.get(i)`      : O(1) worst-case,
        * `fast.insert_at(i)`: O(1) amortized,
        * `fast.remove_at(i)`: O(1) amortized.

    This separation allows you to:
    - argue correctness and data-structure choice in terms of the singly
      linked `HashList`, and
    - empirically demonstrate O(1) amortized behaviour using `fast` in the
      benchmark harness.
    """

    def __init__(self):
        # Primary: singly linked list representation (canonical source of truth)
        self.list = HashList()
        # Supplementary: dynamic-array + hash representation for O(1) timings
        self.fast = FastHashList()

    @property
    def size(self):
        """Return the canonical size from the underlying HashList."""
        return self.list.size

    def get(self, index):
        """
        Read-only access to the (coeff, key) pair at logical position index.

        The value is obtained from `HashList`, which uses its `index_map`
        to provide O(1) access even though the underlying structure is
        singly linked.
        """
        return self.list.get(index)

    def insert_at(self, index, coeff, key):
        """
        Insert (or combine) a term at logical position index in both layers.

        Steps
        -----
        1. Perform the official insertion into `self.list` (HashList). This
           may:
             - link a new `Node` into the singly linked list,
             - reindex all nodes at positions >= index in O(n),
             - or combine with an existing term via `key_map`.
        2. Mirror the same logical operation into `self.fast` by calling
           `FastHashList.insert_at(index, coeff, key)`, which performs an
           append + optional swap and/or coefficient update in O(1)
           amortized time.

        Notes
        -----
        - Because `FastHashList` is keyed by `key`, combining like terms
          (same key) still happens in O(1) time in the supplementary layer.
        - Index positions in `self.fast` need not match those in `self.list`;
          only the multiset of `(coeff, key)` pairs must agree.
        """
        self.list.insert_at(index, coeff, key)
        self.fast.insert_at(index, coeff, key)

    def remove_at(self, index):
        """
        Remove the term at logical position index from both layers.

        Steps
        -----
        1. Look up `(coeff, key)` for the node to be removed using the
           singly linked list (`self.list.get(index)`). This uses
           `HashList.index_map` internally and is O(1).
        2. Perform the official removal on `self.list` via
           `HashList.remove_at(index)`, which is O(n) overall due to the
           reindexing work.
        3. Use the captured `key` to find the corresponding element in
           `self.fast` in O(1) via `fast.key_to_idx[key]`, and remove it
           using `fast.remove_at(idx_fast)` (O(1) amortized via
           swap-with-last + pop).

        This keeps the singly linked list as the canonical structure while
        ensuring the supplementary FastHashList remains an exact mirror of
        the polynomial content.
        """
        coeff, key = self.list.get(index)
        self.list.remove_at(index)
        idx_fast = self.fast.key_to_idx.get(key)
        if idx_fast is not None and 0 <= idx_fast < self.fast.size:
            self.fast.remove_at(idx_fast)


def check_consistency(hybrid):
    """
    Verify that a HybridList's HashList and FastHashList views agree.

    The singly linked list (`hybrid.list`) is treated as the canonical
    source of truth. This helper walks the linked list from `head` and
    extracts all `(coeff, key)` pairs, then compares that multiset with the
    contents of the supplementary `hybrid.fast` structure.

    Because `FastHashList` may store elements in a different index order
    (due to swap-based updates), we compare **sorted** sequences by key.
    This assumes that keys are unique identifiers for terms, which is
    consistent with the "combine like terms" behaviour of both ADTs.

    Parameters
    ----------
    hybrid : HybridList
        The hybrid structure whose internal consistency we want to verify.

    Returns
    -------
    bool
        True if both representations contain the same logical terms
        (modulo ordering), False otherwise.
    """
    # Extract terms from the canonical singly linked list
    node = hybrid.list.head
    list_items = []
    while node is not None:
        list_items.append((node.coeff, node.key))
        node = node.next

    # Extract terms from the supplementary FastHashList by index order
    fast_items = [hybrid.fast.get(i) for i in range(hybrid.fast.size)]

    # Compare multisets of (coeff, key) pairs, sorted by key for stability
    list_sorted = sorted(list_items, key=lambda x: x[1])
    fast_sorted = sorted(fast_items, key=lambda x: x[1])
    return list_sorted == fast_sorted


def benchmark_operations(p, trials=1000):
    """
    Run a suite of micro-benchmarks on a polynomial list implementation.

    The function assumes `p` provides the FastHashList API:

        - attributes: `size`, `key_to_idx`
        - methods   : `get(i)`, `insert_at(i, coeff, key)`, `remove_at(i)`

    For the given initial structure `p` (pre-populated with n terms), we
    measure the average time per operation over the following scenarios:

    1. Random get(i)
       - For a pre-generated list of random indices within [0, size-1],
         repeatedly call `p.get(i)`.
       - Complexity: O(1) worst-case per operation, so the curve should be
         flat with respect to n.

    2. Random insert_at(i, key) + cleanup  (insert_random)
       - For random indices in [0, size], insert a new unique key at each
         position using `insert_at`.
       - Each successful insertion records the newly added key in
         `inserted_keys`.
       - At the end we clean them up by repeatedly popping keys from the
         end of `inserted_keys` (LIFO) and:

             idx = p.key_to_idx.get(key)
             p.remove_at(idx)

         Because each removal uses the *current* index from `key_to_idx`,
         and FastHashList keeps this mapping updated on every swap, no
         stale indices are used during cleanup, and each removal is still
         O(1) amortized.

    3. Random remove_at(i) via temporary inserts (remove_random)
       - Similar pattern to (2), but uses a different key range so we can
         distinguish operations in profiling if needed.
       - Again we track keys and remove them in LIFO order using the
         up-to-date index from `key_to_idx`.

    4. Head insert+remove (i = 0)
       - Repeatedly insert a new key at the head (index 0) and immediately
         remove the returned index.
       - Each loop performs exactly two O(1) amortized operations
         (insert_at + remove_at).

    5. Tail insert+remove (i = size)
       - Repeatedly append a new key at the tail (index size) and
         immediately remove the returned index.
       - Again, two O(1) amortized operations per loop.

    The function returns a dictionary containing the **average time per
    single operation** for each scenario, not the total time.
    """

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
    # BENCH_MAX_N (set by the browser demo) stops the run at a smaller n
    max_size = min(max_size, int(os.environ.get('BENCH_MAX_N', max_size)))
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
            outputs_dir = os.path.join(_PROJECT_ROOT, 'Outputs')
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
