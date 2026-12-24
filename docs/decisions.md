# Architecture decision records

The decisions that shape the code, with what each one costs. They were written up in December 2026 from the code, its comments and the commit history. Where the reason was not recorded at the time, the record says so.

| # | Decision | Status |
| --- | --- | --- |
| [1](#adr-1-run-each-question-in-its-own-process) | Run each question in its own process | Accepted |
| [2](#adr-2-keep-a-linked-list-and-mirror-it-into-an-array) | Keep a linked list and mirror it into an array | Accepted |
| [3](#adr-3-swap-instead-of-shifting) | Swap instead of shifting | Accepted |
| [4](#adr-4-stop-brute-force-sat-after-one-second) | Stop brute-force SAT after one second | Accepted |
| [5](#adr-5-use-n-buckets) | Use √n buckets | Accepted |
| [6](#adr-6-use-lomuto-partitioning-with-the-last-element-as-pivot) | Use Lomuto partitioning with the last element as pivot | Accepted |

## ADR 1: Run each question in its own process

- **Context.** The questions were written by different people as separate scripts. One of them raises the recursion limit to 100,000, which can crash the interpreter.
- **Decision.** The menu starts each script with `subprocess.run([sys.executable, script])` and waits.
- **Consequences.** Every script stays runnable alone, and a crash returns the user to the menu. In return, each start pays for a new interpreter, the menu doesn't act on exit codes, and piped input can't reach a child through the menu.

## ADR 2: Keep a linked list and mirror it into an array

**February 2026**

- **Context.** The docstring of [Question1.py](../Question1/Question1.py) records two aims: the assignment asked for singly linked storage, and the group wanted to show O(1) updates. A linked list with an index map can't do both, because each insert renumbers the positions after it.
- **Decision.** `HashList` holds the terms in linked nodes and is the source of truth. `HybridList` repeats each change on a `FastHashList`. `check_consistency` compares the two.
- **Consequences.** Both aims are met and can be explained separately. In return, each term is stored twice, and an operation on the wrapper still costs O(n). The benchmark times only the array version.

## ADR 3: Swap instead of shifting

- **Context.** Inserting into or removing from the middle of an array normally moves every later element.
- **Decision.** `FastHashList` appends a new term and swaps it into place, and removes by moving the last term into the gap.
- **Consequences.** Both operations take constant amortised time. In return, the order of terms isn't kept. The value of a polynomial doesn't depend on the order of its terms, so the mathematics is unaffected, but callers can't rely on a position after an update.

## ADR 4: Stop brute-force SAT after one second

- **Context.** Thirty variables have about 1.07 billion assignments.
- **Decision.** The solver checks the clock after every assignment and returns `TIMEOUT` with the number checked.
- **Consequences.** The whole benchmark takes about half a minute, and the count shows how small a part of the search space was covered. In return, the clock call is part of the measured time, and there are no results beyond about 20 variables.

## ADR 5: Use √n buckets

- **Context.** The comments in [Question3b.py](../Question3/Question3b.py) describe a balance: too few buckets leaves large ones to sort, and too many wastes memory.
- **Decision.** Use `max(2, int(n ** 0.5))` buckets and sort each with Python's built-in sort.
- **Consequences.** A million values need only 1,000 buckets. In return, each bucket holds about √n values, so the sort does about ½ · n · log₂ n comparisons in total. The textbook O(n + k) average needs a number of buckets proportional to n. [Derivation](implementation.md#bucket-sort)

## ADR 6: Use Lomuto partitioning with the last element as pivot

- **Context.** Question 3a compares a stable sort with an unstable one. Why this partition was preferred to a random or median-of-three pivot is not recorded.
- **Decision.** The last element of each range is the pivot, and only strictly smaller keys move left.
- **Consequences.** The code is short, and both its instability and its O(n²) case are easy to see. In return, sorted input and data with many equal keys are very slow: one million integers with 1,000 distinct keys took 217 s, against 23 s for merge sort.
