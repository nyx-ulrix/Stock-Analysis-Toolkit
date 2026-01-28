"""
================================================================================
 Question 2a
Algorithm Complexity Analysis: Linearithmic O(n log n) vs Exponential O(2^n)
================================================================================
 
Name: Faris
Student ID: 
 
Description:
    This program demonstrates and compares two algorithms with vastly different 
    time complexities to illustrate the impact of algorithm selection.

    1. Fast-Fourier Transform (FFT) - O(n log n)
       - Efficient algorithm for signal processing
       - Scales well with input size (linearithmic growth)
       - Uses Divide & Conquer strategy

    2. Brute-Force SAT Solver - O(2^n)
       - Solves Boolean Satisfiability problem by checking all assignments
       - Scales poorly (exponential growth)
       - Becomes impractical for small inputs (n > 20)

Algorithm Complexity:
    FFT:
        - Time: O(n log n)
        - Space: O(n)
        - Recurrence: T(n) = 2T(n/2) + O(n)

    SAT Solver:
        - Time: O(2^n * m) where m is clauses
        - Space: O(1) (iterative integer implementation)
        - Recurrence: T(n) = 2T(n-1) + O(1)

Key Features:
    - Real-time benchmarking of both algorithms
    - Integration with real dataset loading
    - Empirical verification of theoretical complexity
    - Direct comparison showing the "Complexity Wall" of exponential algorithms

Data Structures Used:
1. COMPLEX NUMBERS (Python built-in)
    - Purpose: Represent signal data for FFT
    - Operations: Add, Subtract, Multiply, Magnitude

2. BITWISE INTEGERS
    - Purpose: Efficiently represent SAT variable assignments
    - Optimization: Uses O(1) bitwise ops instead of O(n) list access

Input:
    - Datasets from ../Datasets/ folder (loaded automatically)
    - Internal test cases for verification

Output:
    - Timing tables for both algorithms
    - Complexity growth factor analysis
    - Satisfiability results for sample formulas
    - Comparative summary

================================================================================
"""

import os
import sys
import math
import time
import random

# Ensure project root (parent of this file's directory) is on sys.path
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(CURRENT_DIR)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from Datasets.DatasetLoader import load_dataset, get_dataset_files, get_datasets_dir


# ============================================================================
# SECTION 0: DATASET LOADING UTILITIES
# ============================================================================
# (Replaced by DatasetLoader.py imports)


def prepare_fft_dataset(data, target_size=None):
    """
    DESIGN: Prepare dataset for FFT (must be power of 2)
    Complexity: T(n) = O(n)

    Pads or truncates data to nearest power of 2

    Args:
        data: list of real numbers
        target_size: if specified, pad to this size

    Returns:
        tuple (complex_data, size) - FFT-ready data and actual size used
    """
    if not data:
        return [], 0

    n = len(data)

    # Find nearest power of 2
    if target_size is None:
        # Round up to next power of 2
        power = 1
        while power < n:
            power *= 2
        target_size = power

    # Convert to complex numbers with padding
    complex_data = []
    for i in range(target_size):
        if i < len(data):
            complex_data.append(complex(data[i], 0.0))
        else:
            complex_data.append(complex(0.0, 0.0))  # Padding

    return complex_data, target_size


def prepare_sat_dataset(data):
    """
    DESIGN: Prepare dataset for SAT solver (interpret as clauses)
    Complexity: T(n) = O(n)

    Converts numerical data into SAT clauses
    Each number represents variable assignments or clause structure

    Args:
        data: list of numerical values

    Returns:
        tuple (num_vars, num_clauses) - derived from dataset size
    """
    if not data:
        return 0, 0

    n = len(data)

    # Derive SAT parameters from dataset size
    num_vars = max(1, int(math.log2(n)))  # log2(dataset_size)
    num_clauses = max(1, n // 3)  # approx n/3 clauses

    return num_vars, num_clauses


# ============================================================================
# SECTION 1: Optimized Complex Number Operations using built-in complex type
# ============================================================================

def complex_magnitude(c):
    """
    DESIGN: Calculate magnitude of complex number
    T(n) = O(1) - constant time operation
    Optimized: Using abs() which is more optimal than manual calculation
    """
    return abs(c)


def complex_to_string(c):
    """
    DESIGN: Convert complex number to readable string
    T(n) = O(1) - constant time operation --> 1 operation (conversion to string)
    """
    sign = '+' if c.imag >= 0 else ''
    return f"{c.real:.2f} {sign} {c.imag:.2f}i"


# ============================================================================
# SECTION 1.2: OPTIMIZED FAST FOURIER TRANSFORM (FFT) ALGORITHM
# ============================================================================
# Design: In-place Cooley-Tukey FFT with bit-reversal permutation
# Time Complexity: T(n) = O(n log n) (same, but faster constant factors)
# Space Complexity: O(n) but with better cache locality
#
# OPTIMIZATION: Direct indexing with integers instead of list slicing
#   Uses bit manipulation to extract array indices
#   Avoids creating temporary even/odd lists
#   Pre-computes twiddle factors efficiently
# ============================================================================

def fft(X, N):
    """
    DESIGN & IMPLEMENTATION: Optimized FFT using in-place operations with integer indexing
    Time Complexity: T(n) = O(n log n)
    Space Complexity: O(n) - in-place modification

    Optimizations:
    1. Use Python's complex type (C-implemented, faster)
    2. Integer-based indexing: Uses bit manipulation instead of list operations
    3. Bit-reversal permutation: Rearranges data for in-place computation
    4. Iterative approach: Avoids recursive overhead
    5. Pre-computed twiddle factors: Reduces redundant calculations

    OPTIMIZATION NOTES:
    - Direct index calculation: Uses (i >> j) & 1 for bit extraction
    - No temporary arrays: All operations in-place on X
    - Cache-efficient: Sequential memory access patterns
    """
    if N <= 1:
        return

    # Bit-reversal permutation for in-place FFT
    # Uses integer bit operations to compute reversed indices
    for i in range(1, N):
        j = 0
        k = i
        # Extract bits from i in reverse order
        for _ in range(N.bit_length() - 1):
            j = (j << 1) | (k & 1)  # Integer bit manipulation
            k >>= 1
        if j > i:
            X[i], X[j] = X[j], X[i]

    # Iterative FFT using integer-based loop indexing
    length = 2
    while length <= N:
        angle = -2.0 * math.pi / length
        wlen = complex(math.cos(angle), math.sin(angle))

        # Loop with integer steps using bit operations
        for i in range(0, N, length):
            w = 1.0j ** 0  # w = 1
            for j in range(length // 2):
                # Direct integer indexing - no list slicing needed
                u = X[i + j]
                v = X[i + j + length // 2] * w
                X[i + j] = u + v
                X[i + j + length // 2] = u - v
                w *= wlen

        length *= 2


def run_fft_test(N, cases=3):
    """
    TESTING - OPTIMIZED: Run FFT with random complex generation

    Args:
        N: Size of input (must be power of 2)
        cases: Number of test runs to average

    Returns:
        float: Average execution time in milliseconds
    """
    times = []

    for trial in range(cases):
        # Generate random complex input (using complex type)
        input_data = [complex(random.random(), random.random())
                      for _ in range(N)]

        start_time = time.perf_counter()
        fft(input_data, N)
        end_time = time.perf_counter()

        time_taken = (end_time - start_time) * 1000  # convert to ms
        times.append(time_taken)

    return sum(times) / len(times)


def demonstrate_fft_synthetic():
    """
    Fallback FFT demonstration using synthetic data
    Used when no datasets are available
    """
    print("TIMING TEST (Synthetic Data):")
    print("Empirical Verification of T(n) = O(n log n)")
    print()

    test_sizes = [16, 32, 64, 128, 256, 512, 1024]

    print(f"{'n':<12} {'T(n) ms':<15} {'log(n)':<12} {'n*log(n)':<15} {'Growth Factor':<15}")
    print("-" * 80)

    prev_time = None
    for N in test_sizes:
        avg_time = run_fft_test(N, cases=3)
        log_n = math.log2(N)
        theoretical = N * log_n

        if prev_time is not None and prev_time > 0:
            growth = avg_time / prev_time
        else:
            growth = 0

        print(f"{N:<12} {avg_time:<15.6f} {log_n:<12.2f} {theoretical:<15.0f} ", end='')
        if growth > 0:
            print(f"{growth:.3f}x")
        else:
            print("--")

        prev_time = avg_time
    print()


def demonstrate_fft_with_datasets(dataset_dir):
    """
    TESTING - INTEGRATION TEST: Demonstrate FFT with real datasets
    Shows FFT performance on actual data files from Datasets directory
    """
    print("="*80)
    print("ALGORITHM 1: FAST FOURIER TRANSFORM (FFT)")
    print("COMPLEXITY: O(n log n) - LINEARITHMIC")
    print("="*80)
    print()

    # Load dataset files from the Datasets directory
    datasets = get_dataset_files(dataset_dir)

    if not datasets:
        print("No datasets found to demonstrate FFT.")
        print("Using synthetic test instead...")
        demonstrate_fft_synthetic()
        return

    print("TIMING TEST:")
    print("Empirical Verification of T(n) = O(n log n)")
    print()
    print(
        f"{'Dataset':<20} {'Size':<10} {'T(n) [ms]':<15} {'log_2(n)':<12} {'n*log_2(n)':<15}")
    print("-" * 80)

    # Limit to 5 datasets
    for filename, filepath in list(datasets.items())[:5]:
        data = load_dataset(filepath)
        if not data:
            continue

        complex_data, N = prepare_fft_dataset(data)

        start_time = time.perf_counter()
        fft(complex_data, N)
        end_time = time.perf_counter()

        time_taken = (end_time - start_time) * 1000  # convert to ms
        log_n = math.log2(N)
        theoretical = N * log_n

        print(
            f"{filename:<20} {N:<10} {time_taken:<15.6f} {log_n:<12.2f} {theoretical:<15.0f}")

    print()
    print("VERIFICATION WITH SAMPLE (n=8):")
    sample = [complex(float(i), 0.0) for i in range(8)]
    print(f"  Input: {[f'{c.real:.1f}' for c in sample[:4]]}...")
    fft(sample, 8)
    print(f"  Output (first 4): ", end='')
    for i in range(4):
        print(f"[{complex_to_string(sample[i])}] ", end='')
    print("\n")


# ============================================================================
# SECTION 1.3: SAT SOLVER HELPER FUNCTIONS (Optimized)
# ============================================================================

def create_cnf_formula(num_vars, num_clauses):
    """
    DESIGN: Create a simple CNF formula for testing SAT solver
    Complexity: T(m) = O(m) where m = number of clauses
    """
    clauses = []

    for i in range(num_clauses):
        clause = [
            (i % num_vars, 1),
            ((i + 1) % num_vars, 1),
            ((i + 2) % num_vars, -1)
        ]
        clauses.append(clause)

    return clauses


def formula_to_string(clauses, num_vars):
    """
    DESIGN: Convert SAT formula to readable string representation
    Complexity: T(m,k) = O(m·k) where m=clauses, k=literals per clause
    """
    clause_strings = []

    for clause in clauses:
        literals = [
            f"{'-' if sign == -1 else ''}x{var_id}" for var_id, sign in clause]
        clause_strings.append(f"({' OR '.join(literals)})")

    return ' AND '.join(clause_strings)


def is_clause_satisfied(clause, assignment_int, num_vars):
    """
    DESIGN: Check if a single clause is satisfied by an integer assignment
    Complexity: T(k) = O(k) where k = literals per clause (k=3 for 3-SAT)

    OPTIMIZATION NOTES:
    - Early termination: Returns true on first satisfied literal
    - Bit extraction: O(1) operation using bitwise AND
    - Integer representation: More memory efficient than list

    Args:
        clause: list of (var_id, sign) tuples
        assignment_int: integer where bit i represents variable i's value
        num_vars: number of variables

    Returns:
        bool - True if clause is satisfied, False otherwise
    """
    for var_id, sign in clause:
        var_value = (assignment_int >> var_id) & 1

        # Early termination on first satisfied literal
        if (sign == 1 and var_value == 1) or (sign == -1 and var_value == 0):
            return True

    return False


def is_formula_satisfied(clauses, assignment_int, num_vars):
    """
    DESIGN: Check if entire formula is satisfied by an integer assignment
    Complexity: T(m,k) = O(m*k) where m=clauses, k=literals per clause

    OPTIMIZATION NOTES:
    - Early termination: Returns false immediately on unsatisfied clause
    - Pruning strategy: If any clause fails, abort remaining checks
    - Integer operations: Faster than list operations

    Logic: Formula is satisfied if ALL clauses are satisfied

    Args:
        clauses: list of clauses
        assignment_int: integer representing variable assignments
        num_vars: number of variables

    Returns:
        bool => TRUE if formula is satisfied, else FALSE
    """
    for clause in clauses:
        if not is_clause_satisfied(clause, assignment_int, num_vars):
            return False

    return True


def assignment_to_string(assignment_int, num_vars):
    """
    DESIGN: Convert integer assignment to readable string
    Complexity: T(n) = O(n) where n = number of variables

    Args:
        assignment_int: integer representation of assignment
        num_vars: number of variables

    Returns:
        str - formatted string like "x0=T x1=F x2=T ..."
    """
    return ' '.join(f"x{i}={'T' if (assignment_int >> i) & 1 else 'F'}"
                    for i in range(num_vars))


# ============================================================================
# SECTION 1.4: OPTIMIZED BRUTE-FORCE SAT SOLVER ALGORITHM
# ============================================================================

def brute_force_sat(clauses, num_vars):
    """
    DESIGN & IMPLEMENTATION: Optimized brute-force SAT solver using integers
    Time Complexity: T(n) = O(2^n*m)
    Space Complexity: O(1) for assignment storage (integer counter)

    OPTIMIZATION STRATEGIES:
    1. Integer-based assignment: O(1) space vs O(n) list space
       - Each bit i represents variable x_i value (0 or 1)
       - Loop counter i directly encodes full assignment

    2. Early termination (pruning):
       - Return immediately on first satisfying assignment
       - is_formula_satisfied() exits early on first failing clause

    3. Bit operations:
       - Bit extraction (i >> var_id) & 1 is O(1) CPU operation
       - No list reconstruction needed
       - Better cache locality and memory efficiency

    4. Potential further optimizations:
       - Unit propagation: Reduce variable domains
       - Pure literal elimination: Remove satisfied variables
       - DPLL algorithm: Advanced SAT solving with backtracking
       - Random restarts: Escape local plateaus

    Args:
        clauses: list of clauses
        num_vars: number of variables (n)

    Returns:
        tuple (bool, assignment) - TRUE and satisfying assignment if exists, else FALSE and None
    """
    total_assignments = 1 << num_vars  # 2^num_vars

    # Try every combination (loop through 2^n assignments)
    # Integer i directly encodes the assignment
    for i in range(total_assignments):
        if is_formula_satisfied(clauses, i, num_vars):
            return (True, i)

    # No satisfying assignment found
    return (False, None)


def run_sat_test(num_vars, num_clauses):
    """
    TESTING - PERFORMANCE TEST: Run SAT solver with dataset-derived parameters

    Args:
        num_vars: number of variables (derived from dataset)
        num_clauses: number of clauses (derived from dataset)

    Returns:
        float - execution time in ms
    """
    clauses = create_cnf_formula(num_vars, num_clauses)

    # UNIT TEST: Measure execution time
    start = time.perf_counter()
    is_sat, solution = brute_force_sat(clauses, num_vars)
    end = time.perf_counter()

    return (end - start) * 1000  # Convert to ms


def demonstrate_sat():

    test_sizes = [10, 12, 14, 16, 18, 20]

    print("TIMING TEST:")
    print("Empirical Verification of T(n) = O(2^n)")
    print()
    print(f"{'n':<10} {'2^n':<20} {'T(n) [ms]':<15} {'T(n+2)/T(n)':<15}")
    print("-" * 80)

    prev_time = None

    for num_vars in test_sizes:
        total = 1 << num_vars
        num_clauses = num_vars - 2  # Standard clause generation logic from original code
        elapsed = run_sat_test(num_vars, num_clauses)

        if prev_time is not None and prev_time > 0:
            growth = elapsed / prev_time
        else:
            growth = 0

        print(f"{num_vars:<10} {total:<20,} {elapsed:<15.6f} ", end='')
        if growth > 0:
            print(f"{growth:.3f}x")
        else:
            print("--")

        prev_time = elapsed

    print()
    print("VERIFICATION WITH SAMPLE CASES (n=4):")
    demo_vars = 4
    demo_clauses = create_cnf_formula(demo_vars, 2)
    print(f"\tFormula: {formula_to_string(demo_clauses, demo_vars)}")
    print(f"\tVariables (n): {demo_vars}")
    print(f"\tClauses (m): {len(demo_clauses)}")
    print(f"\tAssignments to check: 2^n = 2^{demo_vars} = {1 << demo_vars}")
    print()

    is_sat, solution = brute_force_sat(demo_clauses, demo_vars)
    if is_sat:
        print(f"\tResult: SATISFIABLE (Y)")
        print(f"\tSolution: {assignment_to_string(solution, demo_vars)}")
    else:
        print(f"\tResult: UNSATISFIABLE (N)")
    print()


def print_comparison_summary():
    """
    Side-by-side comparison of FFT vs SAT
    """
    print("=" * 80)
    print("SECTION 3: LIMITATIONS - PRACTICAL COMPARISON")
    print("FFT O(n log n) vs SAT O(2^n): Why one is feasible and the other is not")
    print("=" * 80)
    print()

    print(f"{'Aspect':<25} {'FFT O(n log n)':<32} {'SAT O(2^n)':<32}")
    print("-" * 90)

    data = [
        ("Complexity", "O(n log n)", "O(2^n)"),
        ("n=10", "~33 ops", "1,024 ops"),
        ("n=20", "~86 ops", "1,048,576 ops"),
        ("n=30", "~147 ops", "1 BILLION ops"),
        ("Max practical", "Millions", "~25-30"),
        ("Real world use", "Audio/images", "Small puzzles"),
    ]

    for aspect, fft, sat in data:
        print(f"{aspect:<25} {fft:<32} {sat:<32}")

    print()
    print("KEY INSIGHTS:")
    print("  1. FFT scales well - can handle millions of elements")
    print("  2. SAT struggles beyond n=30")
    print("  3. Algorithm choice can make 1,000,000x difference")
    print("  4. Not all problems have efficient solutions (NP-hard)")
    print("=" * 80)
    print()


# MAIN

def main():
    """
    MAIN PROGRAM: Orchestrate demonstrations of both algorithms

    Execution Flow:
    1. Display complexity reference guide
    2. Run FFT demonstration with timing tests
    3. Run SAT solver demonstration with timing tests
    4. Display comparative analysis
    5. Summarize key learnings
    """

    # Setup dataset directory
    dataset_dir = get_datasets_dir()

    print(f"Using datasets from: {dataset_dir}")
    print()

    input("Press Enter to see FFT demo...")
    print()

    # FFT demonstration with datasets
    demonstrate_fft_with_datasets(dataset_dir)

    input("Press Enter to see SAT demo...")
    print()

    # SAT demonstration
    demonstrate_sat()

    input("Press Enter to see detailed comparison...")
    print()

    # Comparison
    print_comparison_summary()

    print("Program completed successfully!")
    print()


if __name__ == "__main__":
    main()
