# Tutorials and how-to guides

## Tutorial: your first run (5 minutes)

1. Set up a virtual environment and install matplotlib (see the README's Quick start).
2. Start the menu: `python CLIMainInterface.py`.
3. Type `3b` and press Enter. The script lists the 8 bundled datasets.
4. Type `5` to pick `int1000.txt`. You will see dataset statistics, bucket statistics (31 buckets for n = 1,000), the first 10 sorted values, `Verification: ✓ PASSED` and the runtime.
5. Press Enter to return to the menu, then try `3b` again with `4` (`float1000000.txt`). One million values sort in a few seconds, and the load balance stays close to 1×, because the values are spread evenly. [What that means for the running time](implementation.md#bucket-sort).
6. Type `q` to quit. The full sorted output is in `Outputs/Question3bOutput.txt`.

## Tutorial: seeing stability for yourself

1. In the menu choose `3a`, then dataset `2` (`float10000.txt`).
2. Values are truncated to integer keys 0–999, so each key appears about 10 times. Each record also keeps its original position as `id`.
3. Compare the "First 10 results": merge sort lists the key-0 records with **increasing** ids (stable), while quick sort mixes them up (for example `id=9936` before `id=0`). `Stable: True` / `Stable: False` confirms it.
4. Now try dataset `8` (`int1000000.txt`) and be patient: merge sort takes about 20 s and quick sort several minutes, because a million values over only 1,000 distinct keys is close to the worst case for Lomuto partitioning.

## Tutorial: watching complexity curves

- `2a` runs for about 35 s. It prints FFT and SAT tables and saves `Outputs/fft_vs_sat_benchmark.png`. In the SAT panel, the UNSAT line rises about ×4 for every +2 variables (2ⁿ) until it reaches the 1 s timeout. [Recorded numbers](implementation.md#recorded-results).
- `1` runs for 3–4 minutes. It rebuilds a `FastHashList` at every n from 500 to 100,000, times 5 operations, then saves and shows `Outputs/fast_hashlist_benchmark_avg_every_500.png`. Flat lines mean O(1).
- `2b` with n = 8, 16 and 32: count the calls at each depth (1, 3, 9, 27, …) to see the 3^k branching behind O(n^1.585).

## How to: use your own dataset

Drop a `.txt` file into `Datasets/`, with numbers separated by spaces, commas or newlines. It appears in the 3a/3b list automatically (files are listed alphabetically). You can also type a path instead of a number at the prompt.

Question 1 only picks up files whose name starts with `int` or `float` and whose length is exactly 1,000, 10,000 or 100,000. For other sizes it falls back to synthetic data.

## How to: run a single question without the menu

```powershell
python Question3\Question3b.py
python Question2\Question2a.py
```

## How to: run headless (no chart windows)

Question 1 calls `plt.show()` after saving the chart, which blocks until you close the window. To skip the window (in CI, over SSH, or in scripts), use the non-interactive backend:

```powershell
$env:MPLBACKEND = "Agg"; python Question1\Question1.py
```

On macOS/Linux: `MPLBACKEND=Agg python Question1/Question1.py`.

## How to: script a run (piped input)

Pipe answers into a **single question script**, not the menu. The menu's buffered stdin swallows input meant for the child process.

```powershell
"5" | python Question3\Question3b.py          # bucket sort on int1000.txt
"8`nend" | python Question2\Question2b.py    # recurrence trace for n = 8
```

## How to: tune the benchmarks

| What | Where |
|---|---|
| FFT sizes / trials | `Question2a.py` → `main()`: `fft_sizes`, `bench_fft(..., trials=5)` |
| SAT range and timeout | `Question2a.py` → `main()`: `sat_ns`, `time_limit` |
| Q1 sample step and max n | `Question1.py` → `__main__`: `TARGET_SIZES`, `range(500, max_size + 1, 500)`, `trials=200` |
| Number of buckets | `Question3b.py` → `bucket_sort`: `num_buckets = max(2, int(n ** 0.5))` |

## How to: run the tests

```powershell
python -m unittest discover tests -v
```
