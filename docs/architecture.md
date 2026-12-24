# Architecture

The suite is a set of independent command-line programs with a small menu in front of them. There is no shared state, server or database: programs communicate only through files and the terminal.

## Components

| Component | Responsibility | Depends on |
| --- | --- | --- |
| [CLIMainInterface.py](../CLIMainInterface.py) | Shows the menu, starts a question and waits for it | Standard library |
| [Datasets/DatasetLoader.py](../Datasets/DatasetLoader.py) | Finds dataset files and turns text into numbers | Standard library |
| [Question1/Question1.py](../Question1/Question1.py) | Three list structures and their benchmark | Loader; matplotlib for the chart |
| [Question2/Question2a.py](../Question2/Question2a.py) | FFT and SAT benchmarks | matplotlib for the chart |
| [Question2/Question2b.py](../Question2/Question2b.py) | Recurrence simulation | Standard library |
| [Question3/Question3a.py](../Question3/Question3a.py) | Merge sort, quick sort and the stability check | Loader |
| [Question3/Question3b.py](../Question3/Question3b.py) | Bucket sort | Loader |

Question scripts never import one another. The three that need the loader put the repository root on `sys.path` themselves, so they work from any folder.

## A run, from menu to output

```mermaid
sequenceDiagram
    actor User
    participant Menu as CLIMainInterface.py
    participant Script as Question3b.py (child)
    participant Loader as DatasetLoader
    participant Files as Outputs folder
    User->>Menu: 3b
    Menu->>Script: subprocess.run(sys.executable, script)
    Script->>Loader: get_dataset_files()
    Script->>User: numbered list of datasets
    User->>Script: 5
    Script->>Loader: load_dataset(path)
    Loader-->>Script: list of floats
    Script->>Script: bucket_sort, timed
    Script->>Files: Question3bOutput.txt
    Script->>User: statistics, verification, runtime
    Script-->>Menu: process exits
    Menu->>User: menu again
```

The child inherits standard input and output, so it can prompt the user directly. `sys.executable` makes it use the same interpreter, and so the same virtual environment, as the menu.

## Data formats

### Input

Datasets are plain text: numbers separated by any mix of spaces, commas and newlines. The loader splits on `[,\s]+` and turns each token into a `float`. A token that is not a number is skipped.

| Files | Count | Values |
| --- | --- | --- |
| `int1000.txt` to `int1000000.txt` | 1,000, 10,000, 100,000 and 1,000,000 | Integers from 0 to 999 |
| `float1000.txt` to `float1000000.txt` | The same four sizes | 0 to 1000 with 3 decimal places |

### Output

| File | Written by | Format |
| --- | --- | --- |
| `fast_hashlist_benchmark_avg_every_500.png` | 1 | One line per operation, average seconds against n |
| `fft_results.csv` | 2a | `n, trials, ms_avg, log2_n, n_log2_n` |
| `sat_results.csv` | 2a | `n, workload, time_limit_s, scan_all, status, checked, total, checked_frac, ms` |
| `fft_vs_sat_benchmark.png` | 2a | Two panels: FFT, and SAT on a log scale |
| `Question3aOutput.txt` | 3a | Merge-sorted `(key, id)` records |
| `Question3bOutput.txt` | 3b | One sorted value per line |

Each run overwrites its own files. `hashlist_benchmark.png` and `Question1/polylist_benchmark.png` are kept from earlier versions; the current code doesn't produce them.

## Error handling

| Situation | What happens |
| --- | --- |
| Script file missing | The menu reports it and carries on |
| Child process crashes | The error appears in the terminal, then the menu returns. The menu doesn't inspect the exit code. |
| Dataset can't be read | The loader returns an empty list, and 3a and 3b print an error |
| Invalid dataset number | 3a and 3b print a message and exit to the menu |
| matplotlib missing | Questions 1 and 2a skip their charts and say so |
| Quick sort recurses too deeply | 3a raises the limit to 100,000 and catches `RecursionError` |

## Limits of the design

- Programs run one at a time on one core.
- The menu can't be scripted with piped input, because its own buffered reader consumes the lines meant for the child. Pipe into a question script instead.
- Datasets are loaded whole into memory.
