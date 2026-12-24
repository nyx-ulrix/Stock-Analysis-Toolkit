# Implementation

How each part of the suite works, what it costs, and what the measurements showed. Written from the source code. For signatures, see the [API reference](reference.md).

**Contents:** [The problem](#the-problem) · [Menu](#the-menu) · [Dataset loader](#the-dataset-loader) · [Polynomial lists](#question-1-polynomial-lists) · [FFT](#question-2a-fft) · [SAT](#question-2a-brute-force-sat) · [Recurrence](#question-2b-a-recurrence-you-can-watch) · [Merge and quick sort](#question-3a-merge-sort-and-quick-sort) · [Bucket sort](#bucket-sort) · [Recorded results](#recorded-results) · [Testing](#how-it-was-tested) · [Limitations](#limitations)

## The problem

INF1008 asked for a set of data structures and algorithms with a complexity analysis. This project answers each question with a program that both implements the idea and measures it:

| Question | Idea |
| --- | --- |
| 1 | A polynomial stored as a singly linked list, with constant-time access by index and by term |
| 2a | A polynomial-time algorithm (FFT) beside an exponential-time one (brute-force SAT) |
| 2b | The recurrence T(n) = 3T(n/2) + log n, in the setting of MRT track monitoring |
| 3a | Stable and unstable sorting |
| 3b | Bucket sort |

### Not to be confused with stock-analysis-project

| | This repository | [stock-analysis-project](https://github.com/nyx-ulrix/stock-analysis-project) |
| --- | --- | --- |
| Module | INF1008 Data Structures & Algorithms | INF1002 Programming Fundamentals |
| Input | Files of plain numbers | Daily share prices (date, open, high, low, close, volume) |
| Output | Timings and complexity curves | Return statistics, moving average, trades and price runs |
| Structure | Each program is a child process | Each analysis is an imported module |

## The menu

[CLIMainInterface.py](../CLIMainInterface.py) reads a code, ignores its case, and starts the matching script:

```python
subprocess.run([sys.executable, script], check=False)
```

`check=False` means a failing child doesn't raise an error in the menu. `run_python_script` returns `False` only when the file is missing or can't be started. `run_all_questions` runs 1, 2a, 2b, 3a and 3b in order and pauses between them.

## The dataset loader

[DatasetLoader.py](../Datasets/DatasetLoader.py) splits a file on `[,\s]+` and converts each token to `float`, skipping tokens that fail. It is O(size of the file) in time and memory.

Two details follow from using `float()`: the words `nan` and `inf` are accepted as numbers, and `load_dataset_size` counts tokens without converting them, so its count can be higher than the number of values loaded.

## Question 1: polynomial lists

Source: [Question1.py](../Question1/Question1.py)

A polynomial is a list of terms `(coeff, key)`, where the key identifies the term, for example its exponent. All three structures follow the same rule: inserting a key that already exists adds the coefficients, and a term whose coefficient reaches zero is removed.

### `HashList`: the linked list

```mermaid
flowchart LR
    H["head"] --> A["3, x²<br/>idx 0"] --> B["5, x⁰<br/>idx 1"] --> C["4, x¹<br/>idx 2"]
    T["tail"] --> C
    IM["index_map<br/>position to node"] -.-> A
    IM -.-> B
    IM -.-> C
    KM["key_map<br/>key to node"] -.-> A
    KM -.-> B
    KM -.-> C
```

A plain singly linked list needs O(n) steps to reach position i, and has no way back to the previous node. `index_map` solves both: node i and its predecessor i − 1 are each one dictionary lookup away.

**Insert at i**

1. If the key is in `key_map`, add to its coefficient. Remove the node if the result is zero. Stop.
2. Find the previous node through `index_map[i - 1]` and link the new node after it. This is O(1).
3. Move every position from i onwards up by one in `index_map`, and update each node's `idx`. This is O(n − i).

**Remove at i** is the reverse: unlink in O(1), then renumber the positions after i.

The pointer work is constant. The renumbering makes both operations O(n), and it is the price of O(1) `get`.

### `FastHashList`: the array

Terms sit in a Python list, and `key_to_idx` maps each key to its position. Swapping avoids moving other terms:

```
insert_at(i, coeff, key):
    if key exists: combine, remove if zero, return
    append (coeff, key) at the end
    key_to_idx[key] = last position
    if i is not the last position: swap(i, last)

remove_at(i):
    if i is not the last position:
        data[i] = data[last]
        key_to_idx[key of that term] = i
    pop the last slot
    delete the removed key from key_to_idx
```

Example, removing position 1:

```
before   [a, b, c, d]     key_to_idx  a:0 b:1 c:2 d:3
after    [a, d, c]        key_to_idx  a:0 d:1 c:2
```

### `HybridList`: both together

Each change goes to the linked list first, then to the array. The two orders drift apart, because the array swaps, so removal looks up the key in the linked list and removes that key from the array. `check_consistency` walks the linked list, sorts both sets of terms by key and compares them.

### Complexity

| Operation | `HashList` | `FastHashList` | `HybridList` |
| --- | --- | --- | --- |
| `get(i)` | O(1) | O(1) | O(1) |
| Combine with an existing key | O(1), or O(n) if the term cancels | O(1) | O(1), or O(n) if it cancels |
| `insert_at(i)` | O(n) | O(1) amortised | O(n) |
| `remove_at(i)` | O(n) | O(1) amortised | O(n) |
| Keeps the order | Yes | No | Yes, through the linked list |
| Space | O(n) | O(n) | O(n), stored twice |

Dictionary operations are O(1) on average. "Amortised" covers the occasional resize of the array and the dictionary.

### The benchmark

For each n from 500 to 100,000 in steps of 500, the script fills a `FastHashList` with n terms from each dataset that is long enough, and times five scenarios with 200 trials, repeated five times. Six datasets qualify up to n = 1,000, four up to 10,000 and two up to 100,000. The averages go into one chart.

| Scenario | What one trial does |
| --- | --- |
| `get` | Read a random position |
| `insert_random`, `remove_random` | Insert a new key at a random position, then remove it during clean-up |
| `head_insert_remove` | Insert at position 0 and remove it |
| `tail_insert_remove` | Insert at the end and remove it |

The two random scenarios time the insert and its clean-up removal together, and divide by the number of trials. Their figures are therefore for an insert and remove pair. The head and tail figures are per operation. The shape of each line is comparable; the heights are not.

The linked list isn't part of this benchmark. A separate check on one laptop, timing one insert and removal at the head of a `HashList`, gave 0.17 ms at n = 1,000, 0.68 ms at 4,000 and 3.1 ms at 16,000, which is the expected linear growth.

## Question 2a: FFT

Source: [Question2a.py](../Question2/Question2a.py), `fft_inplace_radix2`

The discrete Fourier transform of n values costs O(n²) by its definition. The radix-2 Cooley–Tukey method splits the input into even and odd positions, transforms each half and combines them, which gives T(n) = 2T(n/2) + O(n) = O(n log n). This version is iterative and works in place, so n must be a power of two.

**Step 1: bit-reversal order.** Recursive splitting would place element i at the position whose binary digits are those of i reversed. The code swaps elements into that order first, keeping `j` as a counter that increments from the most significant bit:

```python
bit = n >> 1
while j & bit:
    j ^= bit
    bit >>= 1
j ^= bit
if i < j:
    a[i], a[j] = a[j], a[i]
```

For n = 8 the order becomes 0, 4, 2, 6, 1, 5, 3, 7. The `i < j` test makes sure each pair is swapped once.

**Step 2: butterflies.** Blocks of length 2, 4, 8 … n are combined:

```
for length in 2, 4, 8, ..., n:
    wlen = e^(-2πi / length)
    for each block of that length:
        w = 1
        for j in 0 .. length/2 - 1:
            u = first half [j]
            v = second half [j] · w
            first half [j]  = u + v
            second half [j] = u - v
            w = w · wlen
```

There are log₂ n stages with n/2 butterflies each. Extra space is O(1). Building `w` by repeated multiplication avoids calling `sin` and `cos` for every butterfly, at the cost of a small rounding error that grows with the block length.

**Measurement.** Ten sizes from 2⁸ to 2¹⁷, five trials each on random complex numbers (seed 123). Only the transform is timed.

## Question 2a: brute-force SAT

Source: [Question2a.py](../Question2/Question2a.py), `brute_force_sat_timed`

SAT asks whether some assignment of true and false makes a formula true. The formula is in conjunctive normal form: a list of clauses, each a list of `(variable, sign)` literals. All clauses must hold, and one true literal is enough for a clause.

**Representation.** An assignment is an integer, and bit i is the value of variable i. Counting from 0 to 2ⁿ − 1 therefore visits every assignment without storing any.

```
for a in 0 .. 2^n - 1:
    checked += 1
    if every clause has a literal that matches the bits of a:
        remember it; return SAT unless scanning everything
    if the time limit has passed:
        return TIMEOUT
return UNSAT, or SAT_SCAN if a solution was found on a full scan
```

With m clauses of three literals the worst case is O(2ⁿ · m) time and O(1) extra space. Evaluation stops at the first false clause, so most assignments cost much less.

**Three workloads** show how much the input matters:

| Workload | Formula | Behaviour |
| --- | --- | --- |
| `random` | 3-CNF with round(4.2n) clauses, seeded with 123 + n | Unpredictable: it stops at the first solution |
| `unsat` | x₀ and not x₀ | Every assignment is checked |
| `last_sat` | x₀ and x₁ and … and xₙ₋₁ | Only the all-true assignment works, and it is the last one |

A ratio near 4.2 clauses per variable is close to where random 3-SAT is known to be hardest. The generator picks the three variables independently, so a clause may repeat one.

## Question 2b: a recurrence you can watch

Source: [Question2b.py](../Question2/Question2b.py), `mrt_system_monitor`

The scenario is a track with n sensors. Each call halves the track and runs three checks on that half (track, power and signalling), then merges the results:

```
monitor(n):
    if n ≤ 1: return 1
    s = monitor(n/2) + monitor(n/2) + monitor(n/2)
    return s + 0.001 · log2(n)
```

So T(n) = 3T(n/2) + log n.

**Master Theorem.** Here a = 3, b = 2 and f(n) = log n. Compare f(n) with n^(log₂3) ≈ n^1.585. Since log n grows more slowly than any power of n, it is O(n^(log₂3 − ε)), case 1 applies, and **T(n) = Θ(n^log₂3)**.

**Recursion tree.** Depth k has 3ᵏ calls, and the tree is log₂ n deep, so there are 3^(log₂ n) = n^(log₂3) base cases. The bottom level dominates.

Each internal call prints five lines and each base case prints one. The size of the trace shows the growth:

| n | Internal calls | Base cases | Lines printed |
| --- | --- | --- | --- |
| 8 | 13 | 27 | 92 |
| 16 | 40 | 81 | 281 |
| 128 | 1,093 | 2,187 | 7,652 |
| 1,024 | 29,524 | 59,049 | 206,669 |

The merge cost is only simulated: a number is added to the score, and no time is spent. The timings in the trace mostly measure printing.

## Question 3a: merge sort and quick sort

Source: [Question3a.py](../Question3/Question3a.py)

A sort is **stable** if records with equal keys keep their original order. Each value becomes a `Record(key, id)`, where the key is the value cut to an integer and the id is its original position. After sorting, `is_stable` remembers the last id seen for each key and fails if an id ever goes down.

### Merge sort

Top-down: split in half, sort both halves, merge. The merge copies the two halves and takes the smaller front element each time. One character makes it stable:

```python
if L[i].key <= R[j].key:   # on a tie, take from the left
```

Time is O(n log n) for every input. Space is O(n) for the copies and O(log n) for recursion.

### Quick sort

Lomuto partitioning with the last element as pivot:

```
partition(low, high):
    pivot = key of arr[high]
    i = low - 1
    for j in low .. high-1:
        if arr[j].key < pivot:
            i += 1; swap arr[i], arr[j]
    swap arr[i+1], arr[high]
    return i + 1
```

The long-distance swaps can move a record past another with the same key, so it is unstable.

| Input | Time | Stack depth |
| --- | --- | --- |
| Random, distinct keys | O(n log n) average | O(log n) |
| Sorted, reversed or all equal | O(n²) | O(n) |
| n records with K distinct random keys | About n²/(2K) comparisons between equal keys, added to the normal cost | About n/K added |

The third row explains the largest measurement. Keys equal to the pivot all go to the same side, so a group of equal keys is removed one record at a time. With n = 1,000,000 and K = 1,000 that is about 5 × 10⁸ extra comparisons, and quick sort took 217 s against 23 s for merge sort. The script raises Python's recursion limit to 100,000 to survive the depth.

## Bucket sort

Source: [Question3b.py](../Question3/Question3b.py)

1. Make k = max(2, ⌊√n⌋) empty buckets.
2. Find the minimum and maximum.
3. Put each value in bucket `(value - min) / range * k`, limited to k − 1 so the maximum fits. Store it as `(value, original index)`.
4. Sort each bucket with Python's built-in sort (Timsort).
5. Join the buckets in order.

Because step 3 never puts a smaller value in a later bucket, joining sorted buckets gives a sorted list. The stored index breaks ties, so equal values keep their order. If all values are equal the range would be zero, so it is held at a minimum of 10⁻¹⁰ and everything falls in the first bucket.

### Why this is O(n log n), not O(n + k)

The textbook average of O(n + k) assumes about one value per bucket, which needs k to be proportional to n. With k = √n and evenly spread values:

- each bucket holds about √n values;
- sorting one takes about √n · log₂ √n comparisons;
- all √n buckets take √n · √n · ½ log₂ n = **½ · n · log₂ n**.

So the total is Θ(n log n). The worst case, with everything in one bucket, is one Timsort of n values, which is O(n log n) as well. The O(n²) worst case in textbooks and in the source docstring belongs to versions that sort buckets with insertion sort. Extra space is O(n + k).

What the buckets do achieve is an even split of the work, which the program reports: for one million floats, the largest of 1,000 buckets was 1.10 times the average.

## Recorded results

### FFT

From [fft_results.csv](../Outputs/fft_results.csv). If the time is c · n log₂ n, the last column is constant.

| n | Average time (ms) | ns per n log₂ n |
| --- | --- | --- |
| 256 | 0.164 | 80 |
| 1,024 | 0.943 | 92 |
| 4,096 | 4.68 | 95 |
| 16,384 | 22.1 | 96 |
| 65,536 | 109.7 | 105 |
| 131,072 | 259.3 | 116 |

Over a 512-fold increase in n the constant rises by less than half, so n log n describes the growth well. The code doesn't show what causes the slow rise.

### SAT

From [sat_results.csv](../Outputs/sat_results.csv). Times in milliseconds, limit 1,000 ms.

| n | Random 3-CNF | Unsatisfiable | Last assignment |
| --- | --- | --- | --- |
| 10 | 1.18 (SAT) | 0.36 | 0.43 |
| 14 | 10.4 (SAT) | 6.37 | 6.95 |
| 18 | 288 (UNSAT) | 98.8 | 109 |
| 20 | 1.08 (SAT after 920 checks) | 394 | 435 |
| 22 | Timeout | Timeout | Timeout |
| 30 | Timeout, 0.07% checked | Timeout, 0.25% checked | Timeout, 0.22% checked |

Adding two variables multiplies the unsatisfiable case by about four, which is 2ⁿ. The random case at n = 20 finishes in 1 ms because a solution appears early: worst-case complexity doesn't predict a single instance.

### Two runs, two sets of numbers

[fft_vs_sat_benchmark.png](../Outputs/fft_vs_sat_benchmark.png) was saved in a different, slower run than the CSVs. It shows about 1.5 s for the largest FFT, 356 ms for the unsatisfiable case at n = 18 and a timeout at n = 20. The curves have the same shape.

### Sorting

| Run | Result |
| --- | --- |
| Merge sort, 1M integer records | 23 s, stable |
| Quick sort, same input | 217 s, not stable |
| Merge and quick sort, 10,000 integer records | 0.043 s stable, 0.033 s not stable |
| Bucket sort, 1M floats | About 3 to 5 s, verified |
| Bucket sort, 1,000 values | 31 buckets, verified |

## How it was tested

`python -m unittest discover tests -v` runs eight tests in [test_algorithms.py](../tests/test_algorithms.py). All pass.

| Test | What it proves |
| --- | --- |
| Combine and remove | Like terms combine, cancelled terms disappear, and the key index matches every position |
| Order | `HashList` keeps its order through inserts and removals |
| Hybrid views | 200 random operations leave both structures with the same terms |
| FFT | 64 random points match a direct O(n²) transform to 9 decimal places |
| SAT | A contradiction is `UNSAT`, and the last-assignment formula checks exactly 2⁶ = 64 |
| Merge sort | Sorted and stable on 500 records with 20 distinct keys |
| Quick sort | Sorted but unstable on the same records |
| Bucket sort | Equals Python's `sorted()` on a bundled dataset, and handles equal values |

The programs also check themselves: 3a prints whether each result is stable, and 3b confirms its output is in order. There are no tests for the menu, the loader's error paths or Question 2b.

## Limitations

- **Cancelled terms.** When a term cancels, `FastHashList.insert_at` returns `None` but `HashList.insert_at` returns the old position.
- **Zero terms.** A new term with coefficient 0 is stored. Only a coefficient that becomes 0 by combining is removed.
- **Bounds check.** If the key already exists, the index isn't checked, so an out-of-range index is accepted.
- **Silent fallback.** If the loader can't be imported, Question 1 uses synthetic data without saying so.
- **Quick sort depth.** Sorted input recurses n levels deep. On some platforms the process stops before Python reaches its raised limit.
- **Overheads.** Everything is pure Python, so constant factors are large. SAT times include a clock call per assignment, and `HashList` isn't part of the current benchmark.
