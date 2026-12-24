# API reference

Signatures and behaviour of every class and function. For how the algorithms work, see [implementation.md](implementation.md).

Every module can be imported or run on its own. Paths are relative to the repository root. To import a question module from your own code, put the root and the question's folder on `sys.path`, as `tests/test_algorithms.py` does.

## `CLIMainInterface.py`

| Function | Description |
|---|---|
| `get_project_root()` | Absolute path of the folder holding the CLI. |
| `run_python_script(relative_path)` | Runs a script with `sys.executable` in a child process that inherits stdin/stdout. Returns `False` if the file is missing or cannot start. |
| `run_all_questions()` | Runs 1 → 2a → 2b → 3a → 3b, pausing between each. |
| `main()` | Menu loop. Codes: `1`, `2a`, `2b`, `3a`, `3b`, `a`, `q` (case-insensitive). |

## `Datasets/DatasetLoader.py`

| Function | Returns | Notes |
|---|---|---|
| `get_datasets_dir()` | `str` | Folder containing the loader (the `Datasets/` folder). |
| `get_dataset_files(dataset_dir=None)` | `dict[str, str]` | `filename → path` for every `*.txt` file. |
| `load_dataset(filepath)` | `list[float]` | Splits on commas and whitespace and skips tokens that are not numbers. Returns `[]` on error. |
| `load_dataset_size(filepath)` | `int` | Counts tokens without storing them. |

**Dataset format:** plain text with numbers separated by spaces, commas or newlines. The bundled files have 1,000 / 10,000 / 100,000 / 1,000,000 values. `int*` files hold integers 0–999; `float*` files hold 0–1000 with 3 decimal places.

## `Question1/Question1.py`: polynomial lists

A term is `(coeff, key)`, where `key` identifies the term (for example the exponent). Inserting a key that already exists **combines like terms**: the coefficients add, and a term whose coefficient becomes 0 is removed.

### `Node(coeff, key)`
Singly linked node with `coeff`, `key`, `next` and a cached index `idx`.

### `FastHashList`
A dynamic array `data: list[(coeff, key)]` plus `key_to_idx: dict`.

| Method | Cost | Behaviour |
|---|---|---|
| `get(i)` | O(1) | Returns `(coeff, key)`; raises `IndexError` if out of range. |
| `insert_at(i, coeff, key)` | O(1) amortized | Combines if the key exists. Otherwise it appends and swaps into slot `i`. `i=None` appends. Returns the final index, or `None` if the term cancelled out. |
| `remove_at(i)` | O(1) amortized | Moves the last element into `i` and pops. **Does not preserve order.** |

### `HashList`
Singly linked list (`head`, `tail`) with `index_map: i → Node` and `key_map: key → Node`.

| Method | Cost | Behaviour |
|---|---|---|
| `get(i)` | O(1) | Through `index_map`. Returns `(coeff, key)`. |
| `insert_at(i, coeff, key)` | O(n) | Pointer splice is O(1); renumbering positions ≥ i is O(n). Order is preserved. |
| `remove_at(i)` | O(n) | Unlinks the node and renumbers positions > i. |
| `remove_at_by_node(node)` | O(n) | Removes using the node's cached `idx`. |

### `HybridList`
Uses a `HashList` (`.list`, the source of truth) and mirrors every change into a `FastHashList` (`.fast`). `size` is a **property**. `get`, `insert_at` and `remove_at` work as in `HashList`.

### Helpers
- `check_consistency(hybrid) → bool`: whether both views hold the same set of `(coeff, key)` pairs.
- `benchmark_operations(p, trials=1000) → dict`: average seconds per operation for `get`, `insert_random`, `remove_random`, `head_insert_remove` and `tail_insert_remove` on a `FastHashList`-compatible object. Leaves `p` as it found it.

Running the module benchmarks n = 500, 1000, …, 100,000 (every dataset that is long enough, 5 runs each) and saves `Outputs/fast_hashlist_benchmark_avg_every_500.png`.

## `Question2/Question2a.py`: FFT vs SAT

| Function | Description |
|---|---|
| `fft_inplace_radix2(a)` | In-place iterative Cooley–Tukey FFT on `list[complex]`; `len(a)` must be a power of 2. |
| `bench_fft(ns, trials=5, seed=123)` | Rows of `n, trials, ms_avg, log2_n, n_log2_n`. |
| `is_clause_satisfied(clause, assignment_int)` / `is_formula_satisfied(clauses, assignment_int)` | A clause is a list of `(var_id, sign)` with sign ±1. An assignment is an int whose bit i is variable i. |
| `brute_force_sat_timed(clauses, num_vars, time_limit_s=1.0, scan_all=False)` | Tries assignments 0 … 2ⁿ−1. Returns `{status, checked, total, ms}` with status `SAT`, `UNSAT`, `SAT_SCAN` or `TIMEOUT`. |
| `sat_gen_random_3cnf(num_vars, num_clauses, seed)` | Random 3-CNF formula. |
| `sat_gen_unsat_contradiction()` | (x0) ∧ (¬x0): forces a full scan. |
| `sat_gen_last_solution_all_true(n)` | Only the all-true assignment satisfies it, which is the last one tried. |
| `bench_sat(ns, time_limit_s, workload, clause_ratio=4.2, scan_all, seed)` | `workload` ∈ `random`, `unsat`, `last_sat`. |
| `write_csv`, `print_table` | Output helpers. |
| `plot_results(fft_rows, sat_random, sat_unsat, sat_last, save_path)` | Two-panel PNG: FFT against a scaled n log n curve, and SAT on a log scale with the timeout line. |

Outputs: `Outputs/fft_results.csv`, `Outputs/sat_results.csv`, `Outputs/fft_vs_sat_benchmark.png`.

## `Question2/Question2b.py`: recurrence

`mrt_system_monitor(n, depth=0) → float` recurses three times on n//2 (track, power and signalling checks), adds a simulated log₂ n combine cost and prints an indented trace. `main()` asks for n repeatedly until you type `end`.

The work follows T(n) = 3T(n/2) + log n. By the Master Theorem (a = 3, b = 2, f(n) = log n = O(n^(log₂3 − ε)), case 1), T(n) = Θ(n^log₂3) ≈ Θ(n^1.585). The trace has 3^k calls at depth k. Each internal call prints five lines and each base case one, so n = 128 already prints 7,652 lines.

## `Question3/Question3a.py`: stability

| Name | Description |
|---|---|
| `Record(key, id)` | Dataclass. `id` is the original position, used to detect stability. |
| `merge_sort(arr, left, right)` | Top-down merge sort. `<=` takes from the left half on ties, so it is **stable**. |
| `quicksort(arr, low, high)` | Lomuto partition with the last element as pivot. **Unstable**, and O(n²) on sorted or all-equal input, with a large extra cost on many duplicates. Recursion limit is raised to 100,000. |
| `is_stable(sorted_arr) → bool` | True if ids are non-decreasing within every key. |
| `run_and_report`, `test_with_datasets`, `print_summary` | Extra batch helpers (not called by `main`). |

`main()` loads the dataset you pick, truncates values to `int` keys, sorts with both algorithms, prints time and stability, and writes the merge-sorted records to `Outputs/Question3aOutput.txt`.

## `Question3/Question3b.py`: bucket sort

`bucket_sort(input_list, verbose=False) → list` uses `max(2, ⌊√n⌋)` buckets, maps each value linearly over `[min, max]`, sorts each bucket of `(value, index)` tuples with Timsort and concatenates them. With this bucket count the sort is O(n log n) ([derivation](implementation.md#bucket-sort)). A list of 0 or 1 items is returned as is, not copied. With `verbose=True` it prints bucket count, how many buckets are non-empty, the average and largest bucket, and load balance.

`main()` loads the dataset you pick, sorts it, checks the result is in order and writes it to `Outputs/Question3bOutput.txt`, one value per line.
