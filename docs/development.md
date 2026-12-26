# Development

## Set-up

Follow the [quickstart](../README.md#quickstart). matplotlib is the only dependency. No build step or code generation is needed.

## Everyday commands

| Task | Command |
| --- | --- |
| Start the menu | `python CLIMainInterface.py` |
| Run one question | `python Question3/Question3b.py` |
| Run all tests | `python -m unittest discover tests -v` |
| Run one test class | `python -m unittest tests.test_algorithms.TestSorting -v` |
| Run without chart windows | Set `MPLBACKEND=Agg` first |

Running a question overwrites its files in `Outputs/`. Those files are tracked by Git, so use `git checkout -- Outputs` if you don't want to keep the new results.

## Browser demo

`demo/` runs the program in a browser with [Pyodide](https://pyodide.org) (Python compiled to WebAssembly). The Python files are used as they are; nothing runs on a server.

| File | What it does |
| --- | --- |
| `index.html` | Shows the output and charts, and takes the typed answers |
| `worker.js` | Loads Pyodide from a CDN, copies in the project's files and runs the menu. `input()` waits for the page. A browser has no processes, so each question runs in the same worker, and the charts it saves are shown on the page |
| `config.js` | Title, start file, settings and the list of files to load. Add new scripts or datasets here |
| `serve.py` | Local preview: `python demo/serve.py`, then open the printed address |
| `nginx.conf` and the root `Dockerfile` | Hosting. The two `Cross-Origin` headers are required; without them the page can't wait for input |

The demo sets `BENCH_MAX_N=2000`, which stops Question 1 at 2,000 terms, and leaves out the 100,000 and 1,000,000 number datasets so every option finishes quickly.

## Conventions in the code

- Each question is one self-contained file with a docstring that states the problem, the method and the expected complexity.
- Scripts find the repository root from their own path, not from the working directory.
- Results go to `Outputs/`.
- Random inputs use a fixed seed, so runs are repeatable (`seed=123` in Question 2a).

## Adding a question

1. Create `QuestionN/QuestionN.py` with a `main()` guarded by `if __name__ == "__main__":`.
2. If it needs numbers, add the repository root to `sys.path` and import `load_dataset`, as [Question3b.py](../Question3/Question3b.py) does.
3. Add a menu line, a branch in `main()` and an entry in `run_all_questions()` in [CLIMainInterface.py](../CLIMainInterface.py).
4. Add tests to [test_algorithms.py](../tests/test_algorithms.py). Add the new folder to the `sys.path` loop at the top.
5. Describe the algorithm in [implementation.md](implementation.md) and its functions in [reference.md](reference.md).

## Refreshing the recorded results

Run `2a` for the CSVs and the FFT and SAT chart together, on an idle machine, and commit all three files from the same run. The files committed now come from two runs, so their absolute times don't match.
