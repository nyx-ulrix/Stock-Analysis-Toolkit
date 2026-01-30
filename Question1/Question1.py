"""
================================================================================
INF1008 Assignment 1 - Question 1
Polynomial Linked List Operations
================================================================================

Name: Nasyirah
Student ID: 2503665

Description:
    This code implements a Polynomial using a singly linked list as the primary data structure, 
    enhanced with hash maps for efficient access.
    It supports creating polynomial terms, combining like terms, retrieving and removing terms by index,
    displaying the polynomial in mathematical notation, and evaluating for a given value of x.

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
1. LINKED LIST (Primary ADT)
    - Purpose: Store polynomial terms dynamically
    - Node Structure:
        * coeff (int): Coefficient of the term
        class Node:
            def __init__(self, coeff, exp):
                self.coeff = coeff
                self.exp = exp
                self.idx = None  # logical index (stable handle)
                self.next = None

"""
class PolyList:
            """Polynomial stored in a singly linked list with hash-based logical indices.

            get(i), insert_at(i), remove_at(i) are O(1) worst-case using hash maps.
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
                if index not in self.index_map:
                    raise IndexError(f"Index {index} not found")
                node = self.index_map[index]
                return node.coeff, node.exp

            def insert_at(self, index, coeff, exp):
                """
            Insert term. If index is None, auto-assign a logical index.
                Returns the logical index assigned to the term.
                
                """
                if coeff == 0:
                    return None

                # combine like terms
                if exp in self.exp_map:
                    node = self.exp_map[exp]
                    node.coeff += coeff
                    if node.coeff == 0:
                        # remove term
                        if node.idx is not None:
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

                # insert at head for O(1)
                new_node.next = self.head
                if self.head:
                    self.prev_map[self.head] = new_node
                self.prev_map[new_node] = None
                self.head = new_node

                # register
                self.index_map[index] = new_node
                self.exp_map[exp] = new_node
                self.size += 1
                return index

            def remove_at(self, index):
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

                # cleanup maps
                if node in self.prev_map:
                    del self.prev_map[node]
                if node.exp in self.exp_map and self.exp_map[node.exp] is node:
                    del self.exp_map[node.exp]
                del self.index_map[index]

                # recycle index
                self.free_indices.append(index)
                self.size -= 1

            def remove_at_by_node(self, node):
                # auxiliary helper: remove by node reference using its logical index
                if node is None or node.idx is None:
                    return
                if node.idx in self.index_map:
                    self.remove_at(node.idx)



def display(self):
    current = self.head
    unsign_terms = []

    while current:
        coeff = current.coeff
        exp = current.exp

    # Format term without sign first
        if exp == 0:
            term = str(abs(coeff))
        elif exp == 1:
            term = f"{abs(coeff)}x"
        else:
            term = f"{abs(coeff)}x^{exp}"

# First term keeps its sign if negative
    if not unsign_terms:
        if coeff < 0:
            unsign_terms.insert(f"-{term}")
        else:
            unsign_terms.append(term)
    else:
    # Other terms: add + or -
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
    remove_indices = [random.randrange(0, max(1, p.size)) for _ in range(trials)]

# Benchmark get(i)
def get_test():
    for i in get_indices:
        p.get(i)

    get_time = timeit.timeit(stmt=get_test, number=1)

# Benchmark insert_at(i) - we insert then remove to keep size stable
def insert_test():
    for idx in insert_indices:
        # use a unique exponent to avoid combine
        exp = 10**6 + random.randrange(1, 100000)
        p.insert_at(idx, 1, exp)
    # cleanup: remove the inserted nodes (pop from end where possible)
    for _ in range(len(insert_indices)):
        if p.size > 0:
            p.remove_at(p.size - 1)

    insert_time = timeit.timeit(stmt=insert_test, number=1)

# Benchmark remove_at(i) - we first insert removable nodes at random positions
def remove_test():
            inserts = []
            for idx in remove_indices:
                exp = 2 * 10**6 + random.randrange(1, 100000)
                p.insert_at(idx, 1, exp)
                inserts.append(idx)
            # now remove those inserted nodes
            # remove by index in reverse order of indices to keep indices valid
            for idx in sorted(inserts, reverse=True):
                if 0 <= idx < p.size:
                    p.remove_at(idx)
remove_time = timeit.timeit(stmt=remove_test, number=1)

    # return average per operation
    return {
        'get': get_time / trials,
        'insert': insert_time / trials,
        'remove': remove_time / trials
    }


    if __name__ == "__main__":
        # Automated benchmark runner using DatasetLoader for data access
        dataset_files = get_dataset_files()
        # Prefer a large int dataset if available
        chosen = None
        for name in ['int1000000.txt', 'int100000.txt', 'int10000.txt', 'float1000000.txt']:
            if name in dataset_files:
                chosen = dataset_files[name]
                break

        data = []
        if chosen:
            data = load_dataset(chosen)
        else:
            # fallback synthetic data
            data = [float(i) for i in range(1000000)]

        sizes = [1000, 5000, 10000]
        get_times = []
        insert_times = []
        remove_times = []

        for n in sizes:
            p = PolyList()
            # populate using dataset values as coefficients, unique exponents from 0..n-1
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

# Plot results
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



        