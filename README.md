# DSA Benchmarking Suite

**Classic data structures and algorithms written from scratch in Python, then timed against their Big-O claims.**

[**Live demo**](https://dsa.liewjiaen.com) · [Implementation](docs/implementation.md) · [Architecture](docs/architecture.md) · [Decisions](docs/decisions.md) · [API reference](docs/reference.md) · [Tutorials](docs/tutorials.md) · [Development](docs/development.md) · [Troubleshooting](docs/troubleshooting.md)

![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)
![matplotlib](https://img.shields.io/badge/matplotlib-3.7%2B-11557C)
![unittest](https://img.shields.io/badge/tests-unittest-417E38)
![INF1008](https://img.shields.io/badge/coursework-INF1008-555555)

Textbooks state that an algorithm is O(n log n) or O(2ⁿ). This suite lets a student see it. A menu runs five programs that build a polynomial list with O(1) indexing, a radix-2 FFT, a brute-force SAT solver, a divide-and-conquer recurrence, and three sorting algorithms, on inputs of up to one million values. The programs print timings and traces, and two of them draw charts of the growth.

![CLI demo](docs/media/demo.gif)

[Watch the full recording](docs/media/demo.mp4) (35 seconds, terminal)

> **About the name.** The repository is called `Stock-Analysis-Toolkit` for historical reasons. It contains no stock-market code: its input files are plain lists of numbers. The project that analyses share prices is the separate [stock-analysis-project](https://github.com/nyx-ulrix/stock-analysis-project). [How the two differ](docs/implementation.md#not-to-be-confused-with-stock-analysis-project).

Built as a group assignment for **INF1008 Data Structures & Algorithms**, January to February 2026. Tests, charts and documentation were added in December 2026.

## Contents

[Features](#features) · [Screens and charts](#screens-and-charts) · [Results](#results) · [Skills demonstrated](#skills-demonstrated) · [System diagram](#system-diagram) · [Data flow](#data-flow) · [Engineering trade-offs](#engineering-trade-offs) · [Tech stack](#tech-stack) · [Quickstart](#quickstart) · [Configuration](#configuration) · [Testing](#testing) · [Project structure](#project-structure) · [Documentation](#documentation) · [Credits](#credits)

## Features

| Menu | Program | What it does | Complexity shown |
| --- | --- | --- | --- |
| `1` | [Question1.py](Question1/Question1.py) | Stores polynomial terms in a singly linked list (`HashList`) with an index map for O(1) `get(i)` and a key map that combines like terms. A mirrored `FastHashList` (array plus hash map) inserts and removes by swapping. Times five operations at 200 sizes up to n = 100,000. | O(n) against O(1) amortised insert and remove |
| `2a` | [Question2a.py](Question2/Question2a.py) | Iterative in-place radix-2 FFT for n = 2⁸ to 2¹⁷, and a brute-force SAT solver on three workloads with a one-second limit per size. Writes two CSVs and a chart. | O(n log n) against O(2ⁿ · m) |
| `2b` | [Question2b.py](Question2/Question2b.py) | Simulates an MRT sensor-monitoring recursion with three checks on half the track, and prints an indented trace. | T(n) = 3T(n/2) + log n, so Θ(n^log₂3) ≈ Θ(n^1.585) |
| `3a` | [Question3a.py](Question3/Question3a.py) | Sorts `(key, id)` records with merge sort and Lomuto quick sort, then checks which one kept equal keys in order. | O(n log n) against O(n log n) average, O(n²) worst |
| `3b` | [Question3b.py](Question3/Question3b.py) | Bucket sort with √n buckets. Prints how evenly the buckets filled and verifies the result. | O(n log n) with this bucket count ([why](docs/implementation.md#bucket-sort)) |
| `A` | [CLIMainInterface.py](CLIMainInterface.py) | Runs all five in order. | |

Every program also runs on its own, without the menu.

## Screens and charts

| Main menu | Bucket sort on 1,000,000 floats |
| --- | --- |
| ![Menu](docs/media/cli-menu.png) | ![Bucket sort](docs/media/bucket-sort-1m.png) |
| **Recurrence trace** | **Merge sort (stable) and quick sort (unstable)** |
| ![Recurrence](docs/media/recurrence-trace.png) | ![Sorting](docs/media/merge-vs-quick-sort.png) |

**FFT against brute-force SAT.** The FFT follows a scaled n log n curve. SAT time doubles with each added variable until it reaches the one-second limit.

![FFT vs SAT](Outputs/fft_vs_sat_benchmark.png)

**Array-backed list against linked list.** The left chart covers n = 500 to 100,000. The right one is from an earlier version of the benchmark, at n = 1,000, 5,000 and 10,000.

| `FastHashList`: flat | `HashList`: insert and remove grow with n |
| --- | --- |
| ![FastHashList](Outputs/fast_hashlist_benchmark_avg_every_500.png) | ![HashList](Outputs/hashlist_benchmark.png) |

## Results

Recorded on a Windows 11 laptop with CPython 3.11. Timings depend on the machine and its load; the shape is what matters.

| Benchmark | Recorded result |
| --- | --- |
| FFT, n = 131,072 | 259 ms in [fft_results.csv](Outputs/fft_results.csv); about 1.5 s in the chart above |
| SAT, unsatisfiable formula | 0.36 ms at n = 10, 99 ms at 18, 394 ms at 20, over 1 s at 22 in [sat_results.csv](Outputs/sat_results.csv); the chart reaches the limit at 20 |
| Bucket sort, 1M floats | About 3 to 5 s; 1,000 buckets; largest bucket 1.10 times the average |
| Merge and quick sort, 10,000 records | Quick sort 1 to 3 times faster; merge stable, quick not |
| Merge and quick sort, 1M integers with keys 0 to 999 | Merge 23 s, quick 217 s, because of the duplicate keys |
| `FastHashList`, n up to 100,000 | Every operation stays around 10⁻⁶ s |

The committed CSVs and the chart come from two different runs, which is why their absolute times differ. Both show the same growth. [Full tables and analysis](docs/implementation.md#recorded-results)

## Skills demonstrated

- **Data structures:** a singly linked list with index and key maps, and a swap-and-pop array with a hash index, kept in step by a wrapper ([Question1.py](Question1/Question1.py)).
- **Algorithms:** in-place Cooley–Tukey FFT with bit reversal and bitmask SAT search ([Question2a.py](Question2/Question2a.py)); merge sort, quick sort and bucket sort ([Question3/](Question3)).
- **Analysis:** Master Theorem, amortised cost, and stability, each compared with a measurement ([implementation.md](docs/implementation.md)).
- **Benchmarking:** repeated trials, fixed seeds, timeouts, CSV output and matplotlib charts (`bench_fft`, `bench_sat`, `benchmark_operations`).
- **Testing:** eight `unittest` checks, including the FFT against a direct DFT and 200 random list operations ([test_algorithms.py](tests/test_algorithms.py)).
- **Tooling:** a menu that isolates each program in its own process ([CLIMainInterface.py](CLIMainInterface.py)) and a tolerant number loader ([DatasetLoader.py](Datasets/DatasetLoader.py)).

## System diagram

```mermaid
flowchart LR
    U(["User at a terminal"]) --> CLI["CLIMainInterface.py<br/>menu loop"]
    CLI -- "child process" --> Q1["Question1.py<br/>polynomial lists"]
    CLI -- "child process" --> Q2a["Question2a.py<br/>FFT and SAT"]
    CLI -- "child process" --> Q2b["Question2b.py<br/>recurrence"]
    CLI -- "child process" --> Q3a["Question3a.py<br/>merge and quick sort"]
    CLI -- "child process" --> Q3b["Question3b.py<br/>bucket sort"]
    DS[("Datasets/*.txt<br/>1k to 1M numbers")] --> DL["DatasetLoader.py"]
    DL --> Q1
    DL --> Q3a
    DL --> Q3b
    Q1 --> OUT[("Outputs/<br/>charts, CSVs, sorted files")]
    Q2a --> OUT
    Q3a --> OUT
    Q3b --> OUT
```

## Data flow

1. The menu reads a code and starts that program with the same Python interpreter. The child shares the terminal, so its prompts work as normal.
2. Questions 1, 3a and 3b load numbers through `DatasetLoader`. Question 2a generates its own seeded inputs, and 2b asks for n.
3. The program runs its algorithm between two clock readings and checks or summarises the result.
4. Charts, CSVs and sorted lists are written to `Outputs/`, whichever folder you started from. Question 2b only prints.
5. Control returns to the menu when the child exits, even if it crashed.

[Full architecture](docs/architecture.md)

## Engineering trade-offs

| Choice | Benefit | Cost |
| --- | --- | --- |
| [One process per question](docs/decisions.md#adr-1-run-each-question-in-its-own-process) | A crash or deep recursion can't take down the menu | The menu ignores exit codes, and piped input doesn't reach the child |
| [Two list structures behind one wrapper](docs/decisions.md#adr-2-keep-a-linked-list-and-mirror-it-into-an-array) | Meets the linked-list requirement and still shows O(1) updates | Double the memory, and the array loses the order |
| [Swap instead of shift](docs/decisions.md#adr-3-swap-instead-of-shifting) | Insert and remove no longer depend on n | Positions change after an update |
| [A time limit on SAT](docs/decisions.md#adr-4-stop-brute-force-sat-after-one-second) | The run ends in seconds rather than hours | No result beyond about 20 variables |
| [√n buckets](docs/decisions.md#adr-5-use-n-buckets) | Little memory overhead, and buckets stay even on uniform data | The sort is O(n log n), not linear |
| [Last-element pivot](docs/decisions.md#adr-6-use-lomuto-partitioning-with-the-last-element-as-pivot) | Short code that shows instability and the worst case | Very slow on sorted or repetitive data |

## Tech stack

| Layer | Technology |
| --- | --- |
| Language | Python 3 standard library: `timeit`, `time`, `subprocess`, `csv`, `dataclasses`, `re`, `math`, `random` |
| Charts | matplotlib 3.7 or newer, the only third-party package |
| Tests | `unittest` (pytest can also collect them) |
| Launcher | `run_cli.bat` on Windows |

## Quickstart

You need Python 3.9 or newer. The suite was tested on 3.11.

```powershell
git clone https://github.com/nyx-ulrix/Stock-Analysis-Toolkit.git
cd Stock-Analysis-Toolkit
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python CLIMainInterface.py
```

On Windows you can also double-click `run_cli.bat`. It uses `.venv` if there is one, otherwise the `python` on your PATH.

Type a code (`1`, `2a`, `2b`, `3a`, `3b`, `A` or `Q`) and press Enter. For a quick first look, choose `3b` and then dataset `5`. [Step-by-step tutorials](docs/tutorials.md)

## Configuration

There are no environment variables of its own, accounts or network calls. Benchmark sizes, trial counts and the SAT limit are constants near the bottom of each script; [the tuning table](docs/tutorials.md#how-to-tune-the-benchmarks) says which. Set matplotlib's `MPLBACKEND=Agg` to run Question 1 without opening a window.

There is nothing to deploy: this is a local command-line program.

## Testing

```powershell
python -m unittest discover tests -v
```

Eight tests cover every algorithm except the Question 2b simulation. [What each one proves](docs/implementation.md#how-it-was-tested)

## Project structure

```
CLIMainInterface.py        menu; runs each question as a child process
run_cli.bat                Windows launcher
Datasets/
  DatasetLoader.py         lists files, parses numbers, counts values
  int{1000..1000000}.txt   integers from 0 to 999
  float{1000..1000000}.txt numbers from 0 to 1000, 3 decimal places
Question1/Question1.py     Node, FastHashList, HashList, HybridList, benchmark
Question2/Question2a.py    FFT, SAT solver and generators, CSV and chart output
Question2/Question2b.py    recurrence simulator
Question3/Question3a.py    Record, merge sort, quick sort, stability check
Question3/Question3b.py    bucket sort
Outputs/                   recorded CSVs, charts and sorted lists
tests/test_algorithms.py   correctness tests
docs/                      documentation and media
```

## Documentation

| Document | Contents |
| --- | --- |
| [implementation.md](docs/implementation.md) | Every algorithm step by step, with complexity, results and limitations |
| [architecture.md](docs/architecture.md) | Processes, modules, data formats and error handling |
| [decisions.md](docs/decisions.md) | The design decisions and what each one costs |
| [reference.md](docs/reference.md) | Every class and function |
| [tutorials.md](docs/tutorials.md) | First run, stability, complexity curves and how-to guides |
| [development.md](docs/development.md) | Set-up, tests and adding a question |
| [troubleshooting.md](docs/troubleshooting.md) | Common problems and FAQ |

## Credits

Group assignment for INF1008. Malcolm Liew Jia En wrote the CLI, Question 3b and the integration; the other questions were written by teammates.
