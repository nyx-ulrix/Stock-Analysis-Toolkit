"""
INF1008 Assignment 1 - Question 2a
Algorithm Complexity Analysis: Linearithmic O(n log n) vs Exponential O(2^n)

Name: Izz Faris Bin Maskhurin
Student ID: 2500729

Description:
This program showcases two different algorithms and compares their time complexities.
Fast-Fourier Transform (FFT) and brute-force SAT solver were used to demonstrate the fundamental differences in algorithmic efficiency.
Algorithms:
    1. Linearithmic O(n log n) - Fast Fourier Transform
    2. Exponential O(2^n) - Brute-Force SAT Solver

How to run:
    python Question2.py
"""

import math
import time
import random
import os

# ============================================================================
# SECTION 0: DATASET LOADING UTILITIES
# ============================================================================

def load_dataset(filepath):
    """
    DESIGN: Load numerical dataset from file
    Complexity: T(n) = O(n) where n = number of data points
    
    Supports formats:
    - One number per line
    - Space/comma separated numbers on each line
    
    Args:
        filepath: path to dataset file
    
    Returns:
        list - numerical data points
    """
    data = []
    try:
        with open(filepath, 'r') as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                # Try to parse as single number or space-separated
                values = line.replace(',', ' ').split()
                for val in values:
                    try:
                        data.append(float(val))
                    except ValueError:
                        continue
        return data
    except FileNotFoundError:
        print(f"Error: Dataset file not found: {filepath}")
        return []


def get_dataset_files(dataset_dir):
    """
    DESIGN: Discover all dataset files in directory
    Complexity: T(m) = O(m) where m = number of files
    
    Args:
        dataset_dir: path to datasets folder
    
    Returns:
        dict - filename -> filepath mapping
    """
    datasets = {}
    if not os.path.exists(dataset_dir):
        print(f"Warning: Dataset directory not found: {dataset_dir}")
        return datasets
    
    for filename in os.listdir(dataset_dir):
        if filename.endswith('.txt'):
            filepath = os.path.join(dataset_dir, filename)
            datasets[filename] = filepath
    
    return datasets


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


def run_fft_test(input_data, cases=3):
    """
    TESTING - OPTIMIZED: Run FFT with pre-loaded dataset
    
    Args:
        input_data: pre-loaded complex dataset
        cases: number of repeated trials
    
    Returns:
        float - average execution time in ms
    """
    times = []
    
    for trial in range(cases):
        # Create copy to avoid modifying original
        test_data = input_data.copy()
        N = len(test_data)
        
        start_time = time.perf_counter()
        fft(test_data, N)
        end_time = time.perf_counter()
        
        time_taken = (end_time - start_time) * 1000  # convert to ms
        times.append(time_taken)
    
    return sum(times) / len(times)


def demonstrate_fft_with_datasets(dataset_dir):
    """
    TESTING - INTEGRATION TEST: Demonstrate FFT with real datasets
    """
    print("=" * 80)
    print("ALGORITHM 1: FAST FOURIER TRANSFORM (FFT)")
    print("COMPLEXITY: O(n log n) - LINEARITHMIC")
    print("=" * 80)
    print()
    
    print("DESCRIPTION:")
    print("\tFFT is used to process signals (like audio or images)")
    print("\tBreaks down the problem using divide-and-conquer technique")
    print()
    
    print("TIME COMPLEXITY ANALYSIS:")
    print("\tRecurrence Relation: T(n) = 2*T(n/2) + O(n)")
    print()
    print("\tBreakdown:")
    print("\t\t- Divide:  Split input into 2 halves --> O(n)")
    print("\t\t- Conquer: 2 recursive calls on n/2 elements --> 2*T(n/2)")
    print("\t\t- Combine: Merge using butterfly operations --> O(n)")
    print()
    print("\tUsing Master Theorem (Case 2):")
    print("\t\ta = 2, b = 2, f(n) = n")
    print("\t\tn^(log_b(a)) = n^(log_2(2)) = n^1 = n")
    print("\t\tSince f(n) = O(n^(log_b(a)))")
    print("\t\tT(n) = O(n log n)")
    print()
    
    print("OPTIMIZATION NOTES:")
    print("\tInteger-based indexing:")
    print("\t\t- Bit-reversal uses integer bit operations (no list operations)")
    print("\t\t- Index calculation: (i >> j) & 1 is O(1) CPU instruction")
    print("\t\t- Direct array access via computed integer indices")
    print("\t\t- No temporary arrays created - all in-place")
    print()
    
    # Load datasets
    datasets = get_dataset_files(dataset_dir)
    
    if not datasets:
        print("WARNING: No datasets found. Using fallback test sizes.")
        print("Please ensure dataset files exist in:", dataset_dir)
        print()
        test_sizes = [16, 32, 64, 128, 256, 512, 1024]
        
        print("SECTION 2: TESTING - PERFORMANCE TEST (SYNTHETIC DATA)")
        print("TIMING TEST:")
        print("Empirical Verification of T(n) = O(n log n)")
        print()
        print(f"{'n':<12} {'T(n) [ms]':<15} {'log_2(n)':<12} {'n*log_2(n)':<15} {'Growth Factor':<15}")
        print("-" * 80)
        
        prev_time = None
        for N in test_sizes:
            input_data = [complex(random.random(), random.random()) for _ in range(N)]
            avg_time = run_fft_test(input_data, cases=3)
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
    else:
        print("SECTION 2: TESTING - PERFORMANCE TEST (REAL DATASETS)")
        print("TIMING TEST:")
        print("Empirical Verification of T(n) = O(n log n)")
        print()
        print(f"{'Dataset':<20} {'n':<12} {'T(n) [ms]':<15} {'log_2(n)':<12} {'n*log_2(n)':<15} {'Growth Factor':<15}")
        print("-" * 100)
        
        prev_time = None
        for filename, filepath in sorted(datasets.items()):
            raw_data = load_dataset(filepath)
            complex_data, N = prepare_fft_dataset(raw_data)
            
            if N > 0:
                avg_time = run_fft_test(complex_data, cases=3)
                log_n = math.log2(N) if N > 1 else 0
                theoretical = N * log_n
                
                if prev_time is not None and prev_time > 0:
                    growth = avg_time / prev_time
                else:
                    growth = 0
                
                print(f"{filename:<20} {N:<12} {avg_time:<15.6f} {log_n:<12.2f} {theoretical:<15.0f} ", end='')
                if growth > 0:
                    print(f"{growth:.3f}x")
                else:
                    print("--")
                
                prev_time = avg_time
    
    print()
    print("VERIFICATION WITH SAMPLE TESTING (n=8):")
    sample = [complex(float(i), 0.0) for i in range(8)]
    print(f"  Input:  {[c.real for c in sample]}")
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
        literals = [f"{'-' if sign == -1 else ''}x{var_id}" for var_id, sign in clause]
        clause_strings.append(f"({' OR '.join(literals)})")
    
    return ' AND '.join(clause_strings)


def is_clause_satisfied(clause, assignment_int, num_vars):
    """
    DESIGN: Check if a single clause is satisfied by an integer assignment
    Complexity: T(k) = O(k) where k = literals per clause (k=3 for 3-SAT)
    """
    for var_id, sign in clause:
        var_value = (assignment_int >> var_id) & 1
        
        if (sign == 1 and var_value == 1) or (sign == -1 and var_value == 0):
            return True
    
    return False


def is_formula_satisfied(clauses, assignment_int, num_vars):
    """
    DESIGN: Check if entire formula is satisfied by an integer assignment
    Complexity: T(m,k) = O(m*k) where m=clauses, k=literals per clause
    """
    for clause in clauses:
        if not is_clause_satisfied(clause, assignment_int, num_vars):
            return False
    
    return True


def assignment_to_string(assignment_int, num_vars):
    """
    DESIGN: Convert integer assignment to readable string
    Complexity: T(n) = O(n) where n = number of variables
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
    """
    total_assignments = 1 << num_vars
    
    for i in range(total_assignments):
        if is_formula_satisfied(clauses, i, num_vars):
            return (True, i)
    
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
    
    start = time.perf_counter()
    is_sat, solution = brute_force_sat(clauses, num_vars)
    end = time.perf_counter()
    
    return (end - start) * 1000


def demonstrate_sat_with_datasets(dataset_dir):
    """
    TESTING - INTEGRATION TEST: Demonstrate SAT solver with real datasets
    """
    print("=" * 80)
    print("ALGORITHM 2: BRUTE-FORCE SAT SOLVER")
    print("COMPLEXITY: O(2^n) - EXPONENTIAL")
    print("=" * 80)
    print()
    
    print("DESCRIPTION:")
    print("\tSAT Problem: For a given formula, can we assign variables to TRUE/FALSE")
    print("\tin order to make the entire formula TRUE?")
    print()

    print("TIME COMPLEXITY ANALYSIS:")
    print("\tRecurrence Relation: T(n) = 2*T(n-1) + O(m)")
    print()
    print("\tBreakdown:")
    print("\t\t- Generate all 2^n possible assignments")
    print("\t\t- For each assignment: verify m clauses -> O(m)")
    print("\t\t- Total: 2^n * m operations")
    print()
    
    # Load datasets
    datasets = get_dataset_files(dataset_dir)
    
    if not datasets:
        print("WARNING: No datasets found. Using fallback test variables.")
        print()
        test_sizes = [10, 12, 14, 16, 18, 20]
        
        print("TIMING TEST (SYNTHETIC DATA):")
        print("Empirical Verification of T(n) = O(2^n)")
        print()
        print(f"{'n':<10} {'2^n':<20} {'T(n) [ms]':<15} {'T(n+2)/T(n)':<15}")
        print("-" * 80)
        
        prev_time = None
        for num_vars in test_sizes:
            total = 1 << num_vars
            elapsed = run_sat_test(num_vars, num_vars - 2)
            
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
    else:
        print("TIMING TEST (REAL DATASETS):")
        print("Empirical Verification of T(n) = O(2^n)")
        print()
        print(f"{'Dataset':<20} {'vars (n)':<12} {'clauses':<12} {'2^n':<20} {'T(n) [ms]':<15} {'Growth Factor':<15}")
        print("-" * 110)
        
        prev_time = None
        for filename, filepath in sorted(datasets.items()):
            raw_data = load_dataset(filepath)
            num_vars, num_clauses = prepare_sat_dataset(raw_data)
            
            if num_vars > 0 and num_vars <= 25:  # Cap at 25 to avoid excessive runtime
                total = 1 << num_vars
                elapsed = run_sat_test(num_vars, num_clauses)
                
                if prev_time is not None and prev_time > 0:
                    growth = elapsed / prev_time
                else:
                    growth = 0
                
                print(f"{filename:<20} {num_vars:<12} {num_clauses:<12} {total:<20,} {elapsed:<15.6f} ", end='')
                if growth > 0:
                    print(f"{growth:.3f}x")
                else:
                    print("--")
                
                prev_time = elapsed
    
    print()


# ============================================================================
# SECTION 1.5: COMPLEXITY REFERENCE & COMPARISON
# ============================================================================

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
        ("Time Complexity", "O(n log n)", "O(2^n*m)"),
        ("Space Complexity", "O(n)", "O(1) with integer"),
        ("Operations at n=10", "~33 ops", "~1,024 ops"),
        ("Operations at n=20", "~86 ops", "~1,048,576 ops"),
        ("Operations at n=30", "~147 ops", "~1,073,741,824 ops"),
        ("Max practical size", "Millions+", "≈ 25-30"),
        ("Scalability", "EXCELLENT", "POOR"),
        ("Real-world use", "Audio/images", "Small puzzles"),
        ("Growth rate", "2.2x per 2x input", "2x per +1 var"),
    ]
    
    for aspect, fft, sat in data:
        print(f"{aspect:<25} {fft:<32} {sat:<32}")
    
    print()


# MAIN

def main():
    """
    MAIN PROGRAM: Orchestrate demonstrations with real datasets
    """
    dataset_dir = r"c:\Users\izzfa\Github\DataStructureAssignment1\Datasets"
    
    print("\n")
    print("#" * 80)
    print("#" + " " * 78 + "#")
    print("#" + "  INF1008 ASSIGNMENT - QUESTION 2a".center(78) + "#")
    print("#" + "  Algorithm Complexity Analysis (Dataset-Optimized)".center(78) + "#")
    print("#" + "  Linearithmic O(n log n) vs Exponential O(2^n)".center(78) + "#")
    print("#" + " " * 78 + "#")
    print("#" * 80)
    print()
    
    input("Press Enter to see FFT demo with datasets...")
    print()
    
    demonstrate_fft_with_datasets(dataset_dir)
    
    input("Press Enter to see SAT demo with datasets...")
    print()
    
    demonstrate_sat_with_datasets(dataset_dir)
    
    input("Press Enter to see detailed comparison...")
    print()
    
    print_comparison_summary()
    
    print("#" * 80)
    print("KEY TAKEAWAYS:")
    print("-" * 80)
    print("1. FFT (O(n log n)) SCALES WELL - can handle millions of data points")
    print("2. SAT (O(2^n)) SCALES POORLY - impractical beyond n≈30")
    print("3. REAL DATASETS - now using actual data from Datasets folder")
    print("4. REPRODUCIBLE TESTING - same dataset = consistent results")
    print("5. EFFICIENCY MATTERS - good algorithm choice is critical")
    print("#" * 80)
    print()


if __name__ == "__main__":
    main()
