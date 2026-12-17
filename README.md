# DSA Benchmarking Suite

A menu-driven Python CLI that implements classic data structures and algorithms from scratch and **measures** them against their Big-O claims: a polynomial linked list with O(1) indexing, a radix-2 FFT against brute-force SAT, a divide-and-conquer recurrence simulator, merge sort vs quick sort stability, and bucket sort on datasets of up to one million values. Every benchmark writes its timings to CSV or a matplotlib chart, so you can see the complexity curves.

> Built as a group assignment for **INF1008 Data Structures & Algorithms** (2025). The repository is named `Stock-Analysis-Toolkit` for historical reasons; it contains no stock-market code.

![CLI demo](docs/media/demo.gif)

**Skills demonstrated:** Python 3 · matplotlib · algorithm design and asymptotic analysis (O(1) amortized, O(n log n), O(2ⁿ), Master Theorem) · custom data structures (singly linked list + hash index, swap-and-pop dynamic array) · empirical benchmarking with `timeit`/`perf_counter` · iterative Cooley–Tukey FFT with bit-reversal · stable vs unstable sorting · bucket sort with √n buckets · CLI design and subprocess orchestration · unit testing with `unittest`.

---

## Contents

- [Features](#features)
- [Architecture](#architecture)
- [Quick start](#quick-start)
- [Visual demo](#visual-demo)
- [Results at a glance](#results-at-a-glance)
- [Project layout](#project-layout)
- [Tech stack](#tech-stack)
- [Testing](#testing)
- [Further docs](#further-docs)
- [Credits](#credits)

## Features

| Menu | Module | What it does | Complexity shown |
|---|---|---|---|
| `1` | `Question1/Question1.py` | Polynomial terms stored in a **singly linked list** (`HashList`) with an index map for O(1) `get(i)` and a key map that combines like terms. A mirrored **`FastHashList`** (dynamic array + hash map, swap-and-pop) makes insert and remove O(1) amortized. Benchmarks 5 operations every 500 terms up to n = 100,000 and plots them. | O(1) get, O(n) vs O(1) amortized insert/remove |
| `2a` | `Question2/Question2a.py` | Iterative in-place **radix-2 FFT** (n = 2⁸ … 2¹⁷) and **brute-force CNF-SAT** on three workloads (random 3-CNF, forced UNSAT, only-last-assignment SAT) with a 1 s timeout per size. Writes CSVs and a two-panel chart. | O(n log n) vs O(2ⁿ · m) |
| `2b` | `Question2/Question2b.py` | Simulates an MRT sensor-monitoring system that splits the track in half and runs three recursive checks, printing an indented recursion trace with timings. | T(n) = 3T(n/2) + log n = O(n^log₂3) ≈ O(n^1.585) |
| `3a` | `Question3/Question3a.py` | **Merge sort** (stable, `<=` merge) vs Lomuto **quick sort** (unstable) on `(key, id)` records loaded from a dataset, with a stability checker and speed comparison. | O(n log n) vs O(n log n) avg / O(n²) worst |
| `3b` | `Question3/Question3b.py` | **Bucket sort** with √n buckets and stable `(value, index)` tuples; prints bucket load statistics, verifies the result and saves it. | O(n + k) average |
| `A` | `CLIMainInterface.py` | Runs every question in sequence. | — |

Common to all: a shared `Datasets/DatasetLoader.py` reads whitespace- or comma-separated numbers, and every script can also be run standalone.

## Architecture

```mermaid
flowchart LR
    U([User at terminal]) --> CLI[CLIMainInterface.py<br/>menu loop]
    CLI -- "subprocess.run(sys.executable, script)" --> Q1[Question1.py<br/>HashList / FastHashList / HybridList]
    CLI --> Q2a[Question2a.py<br/>FFT + brute-force SAT]
    CLI --> Q2b[Question2b.py<br/>recurrence simulator]
    CLI --> Q3a[Question3a.py<br/>merge vs quick sort]
    CLI --> Q3b[Question3b.py<br/>bucket sort]
    DL[Datasets/DatasetLoader.py] --> Q1
    DL --> Q3a
    DL --> Q3b
    DS[(Datasets/*.txt<br/>int & float, 1k to 1M)] --> DL
    Q1 --> PNG1[Outputs/fast_hashlist_benchmark_avg_every_500.png]
    Q2a --> CSV[Outputs/fft_results.csv<br/>Outputs/sat_results.csv<br/>Outputs/fft_vs_sat_benchmark.png]
    Q3a --> T3a[Outputs/Question3aOutput.txt]
    Q3b --> T3b[Outputs/Question3bOutput.txt]
```

Each question runs in its **own Python process**, launched with the same interpreter as the menu, so a crash or deep recursion in one benchmark never takes the menu down, and every script keeps working on its own.

## Quick start

Requires Python 3.9+ (tested on 3.11).

```powershell
git clone https://github.com/nyx-ulrix/Stock-Analysis-Toolkit.git
cd Stock-Analysis-Toolkit
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python CLIMainInterface.py
```

On Windows you can also double-click `run_cli.bat` (it uses `.venv` if present, otherwise `python` on PATH).

Type a menu code (`1`, `2a`, `2b`, `3a`, `3b`, `A`, `Q`) and press Enter. Questions 3a and 3b list the datasets and ask for a number (1–8) or a filename.

## Visual demo

Full screen recording (54 s, terminal): [docs/media/demo.mp4](docs/media/demo.mp4)

| Main menu | Bucket sort on 1,000,000 floats |
|---|---|
| ![Menu](docs/media/cli-menu.png) | ![Bucket sort](docs/media/bucket-sort-1m.png) |

| Recurrence trace, T(n) = 3T(n/2) + log n | Merge sort (stable) vs quick sort (unstable) |
|---|---|
| ![Recurrence](docs/media/recurrence-trace.png) | ![Sorting](docs/media/merge-vs-quick-sort.png) |

### Charts the suite produces

**Q2a: FFT vs brute-force SAT** (`Outputs/fft_vs_sat_benchmark.png`). The FFT follows a scaled n log n curve, while SAT time doubles with every variable until it hits the 1 s timeout at around n = 20.

![FFT vs SAT](Outputs/fft_vs_sat_benchmark.png)

**Q1: FastHashList operations stay flat from n = 500 to 100,000** (`Outputs/fast_hashlist_benchmark_avg_every_500.png`), compared with the earlier linked-list `HashList`, where insert and remove grow linearly (`Outputs/hashlist_benchmark.png`).

| FastHashList, O(1) amortized | HashList, O(n) insert/remove |
|---|---|
| ![FastHashList](Outputs/fast_hashlist_benchmark_avg_every_500.png) | ![HashList](Outputs/hashlist_benchmark.png) |

## Results at a glance

Measured on a Windows 11 laptop running CPython 3.11 (timings vary by machine and load):

| Benchmark | Result |
|---|---|
| FFT, n = 131,072 | ≈ 1.5 s in pure Python; shape matches c · n log₂ n |
| SAT, forced UNSAT | 1 ms at n = 10 → 356 ms at n = 18 → timeout (> 1 s) at n = 20 |
| Bucket sort, 1M floats | ≈ 3–5 s, 1,000 buckets, largest bucket 1.10× average |
| Merge vs quick sort, 10k records | quick sort ≈ 1–3× faster; merge stable = `True`, quick stable = `False` |
| Merge vs quick sort, 1M int records (keys 0–999) | merge 23 s, quick 217 s: the many duplicate keys push Lomuto partitioning towards O(n²) |
| FastHashList, n up to 100,000 | every operation stays around 10⁻⁶ s per op (flat) |

## Project layout

```
CLIMainInterface.py        menu; runs each question as a subprocess
run_cli.bat                Windows launcher
Datasets/
  DatasetLoader.py         shared loader: list files, parse numbers, count values
  int{1000..1000000}.txt   integer datasets (values 0–999)
  float{1000..1000000}.txt float datasets (values 0–1000, 3 dp)
Question1/Question1.py     Node, FastHashList, HashList, HybridList, benchmark harness
Question2/Question2a.py    FFT, SAT solver + generators, CSV + chart output
Question2/Question2b.py    recurrence simulator
Question3/Question3a.py    Record, merge sort, quick sort, stability check
Question3/Question3b.py    bucket sort
Outputs/                   generated CSVs, charts and sorted output files
tests/test_algorithms.py   correctness tests for every algorithm
docs/                      reference, tutorials, troubleshooting, media
```

## Tech stack

- **Python 3** standard library: `timeit`, `time.perf_counter`, `subprocess`, `csv`, `dataclasses`, `re`, `math`, `random`
- **matplotlib** for the benchmark charts (the only third-party dependency; pulls in numpy)
- **unittest** for tests (pytest also discovers them)

## Testing

```powershell
python -m unittest discover tests -v
```

The tests check that `FastHashList` combines and cancels like terms with a consistent key index, that `HashList` keeps order through inserts and removes, that `HybridList`'s two views stay identical through 200 random operations, that the FFT matches a naive O(n²) DFT, the SAT solver's status and work counts, merge sort's sortedness and stability, that quick sort sorts but is unstable, and that bucket sort matches `sorted()` on a real dataset.

## Further docs

- [docs/reference.md](docs/reference.md): API reference for every class and function
- [docs/tutorials.md](docs/tutorials.md): walkthroughs and how-to guides (own datasets, tuning benchmarks, headless runs)
- [docs/troubleshooting.md](docs/troubleshooting.md): troubleshooting and FAQ

## Credits

Group assignment for INF1008. Author names are in each file's header: Malcolm Liew Jia En (CLI, Question 3b, integration), Nasyirah (Question 1), Akid (Question 2b) and Yeap Jia Hui (Question 3a).
