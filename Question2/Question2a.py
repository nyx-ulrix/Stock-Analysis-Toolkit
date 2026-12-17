import math
import time
import random
import csv
import os

# =============================================================================
# SECTION A — Big-O demo algorithms
#   1) FFT (radix-2 Cooley–Tukey, iterative, in-place)  -> O(n log n)
#   2) Brute-force CNF-SAT (enumerate assignments)      -> O(2^n * m * k)
# =============================================================================

# -----------------------------
# FFT: iterative radix-2
# -----------------------------


def fft_inplace_radix2(a):
    """
    In-place radix-2 Cooley–Tukey FFT.
    a: list[complex], len(a) must be power of 2.
    """
    n = len(a)
    if n <= 1:
        return

    # Bit-reversal permutation
    j = 0
    for i in range(1, n):
        bit = n >> 1
        while j & bit:
            j ^= bit
            bit >>= 1
        j ^= bit
        if i < j:
            a[i], a[j] = a[j], a[i]

    # Iterative butterfly stages
    length = 2
    while length <= n:
        ang = -2.0 * math.pi / length
        wlen = complex(math.cos(ang), math.sin(ang))
        for i in range(0, n, length):
            w = 1 + 0j
            half = length // 2
            for j in range(half):
                u = a[i + j]
                v = a[i + j + half] * w
                a[i + j] = u + v
                a[i + j + half] = u - v
                w *= wlen
        length *= 2


def bench_fft(ns, trials=5, seed=123):
    random.seed(seed)
    rows = []
    for n in ns:
        times = []
        for _ in range(trials):
            data = [complex(random.random(), random.random())
                    for _ in range(n)]
            t0 = time.perf_counter()
            fft_inplace_radix2(data)
            t1 = time.perf_counter()
            times.append((t1 - t0) * 1000.0)
        ms_avg = sum(times) / len(times)
        rows.append({
            "n": n,
            "trials": trials,
            "ms_avg": ms_avg,
            "log2_n": math.log2(n),
            "n_log2_n": n * math.log2(n),
        })
    return rows


# -----------------------------
# SAT: representation + checking
# clause = list of (var_id, sign) where sign is +1 or -1
# assignment is an int; bit i is value of variable i
# -----------------------------
def is_clause_satisfied(clause, assignment_int):
    for var_id, sign in clause:
        val = (assignment_int >> var_id) & 1
        if (sign == 1 and val == 1) or (sign == -1 and val == 0):
            return True
    return False


def is_formula_satisfied(clauses, assignment_int):
    for clause in clauses:
        if not is_clause_satisfied(clause, assignment_int):
            return False
    return True


def brute_force_sat_timed(clauses, num_vars, time_limit_s=1.0, scan_all=False):
    """
    Brute-force SAT with timeout + work counters.
    scan_all=False: returns immediately on first satisfying assignment.
    scan_all=True : keeps scanning (until timeout or exhaustion) to show true cost.
    """
    total = 1 << num_vars
    checked = 0
    found = None
    t0 = time.perf_counter()

    for a in range(total):
        checked += 1
        if is_formula_satisfied(clauses, a):
            if found is None:
                found = a
            if not scan_all:
                return {
                    "status": "SAT",
                    "checked": checked,
                    "total": total,
                    "ms": (time.perf_counter() - t0) * 1000.0
                }

        if (time.perf_counter() - t0) >= time_limit_s:
            return {
                "status": "TIMEOUT",
                "checked": checked,
                "total": total,
                "ms": (time.perf_counter() - t0) * 1000.0
            }

    # Exhausted all assignments
    if found is None:
        return {"status": "UNSAT", "checked": checked, "total": total, "ms": (time.perf_counter() - t0) * 1000.0}
    return {"status": "SAT_SCAN", "checked": checked, "total": total, "ms": (time.perf_counter() - t0) * 1000.0}


# -----------------------------
# SAT instance generators
# -----------------------------
def sat_gen_random_3cnf(num_vars, num_clauses, seed=None):
    """
    Random 3-CNF. Each clause has 3 (var, sign) literals.
    """
    if seed is not None:
        random.seed(seed)
    clauses = []
    for _ in range(num_clauses):
        vars_ = [random.randrange(num_vars) for _ in range(3)]
        clause = []
        for v in vars_:
            sign = 1 if random.random() < 0.5 else -1
            clause.append((v, sign))
        clauses.append(clause)
    return clauses


def sat_gen_unsat_contradiction():
    """
    UNSAT formula: (x0) AND (~x0).
    Using 3-literal representation by repeating literals.
    """
    return [
        [(0,  1), (0,  1), (0,  1)],
        [(0, -1), (0, -1), (0, -1)],
    ]


def sat_gen_last_solution_all_true(num_vars):
    """
    SAT formula satisfied only by assignment with all variables True:
      (x0) AND (x1) AND ... AND (x_{n-1})
    Again, use repeated literals to fit 3-literal clause format.
    """
    clauses = []
    for v in range(num_vars):
        clauses.append([(v, 1), (v, 1), (v, 1)])
    return clauses


def bench_sat(ns, time_limit_s=1.0, workload="random", clause_ratio=4.2, scan_all=False, seed=123):
    """
    workload:
      - 'random'    : random 3-CNF (often early SAT)
      - 'unsat'     : contradiction UNSAT (forces full search until timeout)
      - 'last_sat'  : only last assignment satisfies (near-worst-case SAT)
    clause_ratio used only for 'random': m = round(clause_ratio * n)
    """
    rows = []
    for n in ns:
        if workload == "random":
            m = max(1, int(round(clause_ratio * n)))
            clauses = sat_gen_random_3cnf(n, m, seed=seed + n)
            tag = f"random_3cnf_m={m}"
        elif workload == "unsat":
            clauses = sat_gen_unsat_contradiction()
            tag = "unsat_contradiction"
        elif workload == "last_sat":
            clauses = sat_gen_last_solution_all_true(n)
            tag = "last_solution_all_true"
        else:
            raise ValueError("Unknown workload")

        result = brute_force_sat_timed(
            clauses, n, time_limit_s=time_limit_s, scan_all=scan_all)
        rows.append({
            "n": n,
            "workload": tag,
            "time_limit_s": time_limit_s,
            "scan_all": scan_all,
            "status": result["status"],
            "checked": result["checked"],
            "total": result["total"],
            "checked_frac": result["checked"] / result["total"],
            "ms": result["ms"],
        })
    return rows


# =============================================================================
# SECTION B — CSV + Pretty print
# =============================================================================
def write_csv(filename, rows, fieldnames):
    with open(filename, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for r in rows:
            w.writerow(r)


def print_table(title, rows, cols):
    print("\n" + title)
    print("-" * len(title))
    colw = 20
    header = " | ".join(f"{c:>{colw}}" for c in cols)
    print(header)
    print("-" * len(header))
    for r in rows:
        line = " | ".join(f"{str(r[c]):>{colw}}" for c in cols)
        print(line)


def plot_results(fft_rows, sat_random, sat_unsat, sat_last, save_path):
    """Two panels: FFT time vs a scaled n log n curve, SAT time per workload."""
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib not installed; skipping plot.")
        return

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
    ns = [r["n"] for r in fft_rows]
    ms = [r["ms_avg"] for r in fft_rows]
    # Scale n log n so it meets the measured curve at the largest n
    k = ms[-1] / fft_rows[-1]["n_log2_n"]
    ax1.plot(ns, ms, marker="o", label="measured FFT")
    ax1.plot(ns, [k * r["n_log2_n"] for r in fft_rows], "--",
             label="c · n log2 n")
    ax1.set_xscale("log", base=2)
    ax1.set_xlabel("n (input length)")
    ax1.set_ylabel("average time (ms)")
    ax1.set_title("Radix-2 FFT: O(n log n)")
    ax1.legend()
    ax1.grid(True, which="both", alpha=0.3)

    for rows, label in ((sat_unsat, "UNSAT (full scan)"),
                        (sat_last, "only last assignment SAT"),
                        (sat_random, "random 3-CNF")):
        ax2.plot([r["n"] for r in rows], [r["ms"] for r in rows],
                 marker="o", label=label)
    ax2.axhline(sat_unsat[0]["time_limit_s"] * 1000, color="grey",
                linestyle=":", label="timeout")
    ax2.set_yscale("log")
    ax2.set_xlabel("n (variables)")
    ax2.set_ylabel("time (ms, log scale)")
    ax2.set_title("Brute-force SAT: O(2^n · m)")
    ax2.legend()
    ax2.grid(True, which="both", alpha=0.3)

    fig.tight_layout()
    fig.savefig(save_path, dpi=120)
    plt.close(fig)
    print(f"Saved: {os.path.basename(save_path)}")


# =============================================================================
# MAIN
# =============================================================================
def main():
    # Ensure project-level outputs directory exists
    PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    outputs_dir = os.path.join(PROJECT_ROOT, 'Outputs')
    os.makedirs(outputs_dir, exist_ok=True)

    # FFT sizes must be powers of 2
    fft_sizes = [2**k for k in range(8, 18)]  # 256 .. 131072
    fft_rows = bench_fft(fft_sizes, trials=5, seed=123)
    write_csv(
        os.path.join(outputs_dir, "fft_results.csv"),
        fft_rows,
        fieldnames=["n", "trials", "ms_avg", "log2_n", "n_log2_n"]
    )
    print_table(
        "FFT timing (O(n log n))",
        fft_rows[:8],
        cols=["n", "ms_avg", "log2_n", "n_log2_n"]
    )
    print("Saved: fft_results.csv")

    # SAT: choose n range carefully (exponential)
    sat_ns = list(range(10, 31, 2))  # 10,12,...,30
    time_limit = 1.0  # seconds per n; adjust if needed

    sat_random = bench_sat(sat_ns, time_limit_s=time_limit,
                           workload="random", clause_ratio=4.2, scan_all=False, seed=123)
    sat_unsat = bench_sat(sat_ns, time_limit_s=time_limit,
                          workload="unsat",  scan_all=True, seed=123)
    sat_last = bench_sat(sat_ns, time_limit_s=time_limit,
                         workload="last_sat", scan_all=False, seed=123)

    sat_rows = sat_random + sat_unsat + sat_last
    write_csv(
        os.path.join(outputs_dir, "sat_results.csv"),
        sat_rows,
        fieldnames=["n", "workload", "time_limit_s", "scan_all",
                    "status", "checked", "total", "checked_frac", "ms"]
    )

    print_table(
        "SAT timing (exponential; random often stops early)",
        sat_random[:6],
        cols=["n", "workload", "status", "checked_frac", "ms"]
    )
    print_table(
        "SAT timing (UNSAT forces work; shows the limitation clearly)",
        sat_unsat[:6],
        cols=["n", "workload", "status", "checked_frac", "ms"]
    )
    print("Saved: sat_results.csv")

    plot_results(fft_rows, sat_random, sat_unsat, sat_last,
                 os.path.join(outputs_dir, "fft_vs_sat_benchmark.png"))

    print("\nNotes:")
    print("1) If SAT(random) looks 'fast', it's because it often finds a satisfying assignment early.")
    print("2) UNSAT + scan_all=True + timeout is the cleanest way to demonstrate the 2^n wall.")
    print("3) Increase time_limit_s to push further, but n grows very quickly for brute force.")


if __name__ == "__main__":
    main()
