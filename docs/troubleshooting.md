# Troubleshooting and FAQ

### `matplotlib not installed; skipping averaged plot.`
Install the requirements into the interpreter that runs the CLI: `pip install -r requirements.txt`. The CLI starts each question with the **same** Python (`sys.executable`), so activate your venv before you start it.

### `run_cli.bat` says matplotlib is missing even though I installed it
The batch file uses `.venv\Scripts\python.exe` if that exists, and otherwise whichever `python` is first on PATH. Create the venv in the repository root as `.venv` (see the Quick start), or install the requirements into your global Python.

### Question 1 seems frozen
It is working: it rebuilds and benchmarks the structure 200 times (n = 500 … 100,000), which takes about 3–4 minutes. When it finishes, a chart window opens and the script waits until you close it. To skip the window, see "run headless" in [tutorials.md](tutorials.md).

### Question 3a on a 1,000,000-value file takes minutes
This is expected and is the point of that question. The datasets have only 1,000 distinct integer keys, and Lomuto quick sort degrades towards O(n²) on heavy duplicates. Use files 1–3 or 5–7 for a quick run.

### `RecursionError` / Python crashes in Question 3a
Quick sort can recurse O(n) deep on sorted input. The script raises the recursion limit to 100,000 and catches `RecursionError`. On some platforms the C stack overflows before that limit and the process exits without a message. Use a smaller dataset, or raise the thread stack size if you are experimenting.

### Question 2b prints thousands of lines
There are 3^depth calls at each depth, so n = 128 prints 7,652 lines and n = 1024 prints 206,669. Stick to n ≤ 64 for readable output. Type `end` to return to the menu.

### `UnicodeEncodeError` when printing `✓`
This can happen with output redirected on an old Windows code page. Set `PYTHONIOENCODING=utf-8` (or run in Windows Terminal).

### Charts look noisy
Timings are wall-clock and affected by other load on the machine. Close other heavy programs, or raise `trials` (see "tune the benchmarks"). Q1's chart plots seconds per operation on a 10⁻⁶ scale, so small spikes are visual noise; the trend over n is what matters.

### Where did my output go?
Everything goes to `Outputs/` in the repository root, whichever folder you launch from.

### Why is the repo called Stock-Analysis-Toolkit?
It is a leftover name. The project is a DSA benchmarking suite and contains no stock-market analysis. For that, see [stock-analysis-project](https://github.com/nyx-ulrix/stock-analysis-project).

### Does it need internet access or API keys?
No. Everything runs locally with no network calls.
