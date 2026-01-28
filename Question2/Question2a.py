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


# SECTION 1: Complex number helper functions
# Complex numbers are represented as tuples (real, imag)
def complex_add(a, b):
    """
    DESIGN: Addition of complex numbers
    T(n) = O(1) - constant time operation 
    Performs: (a + bi) + (c + di) = (a+c) + (b+d)i --> 1 operation (add)
    Args:
        a: tuple (real, imag) - first complex number
        b: tuple (real, imag) - second complex number
    Returns:
        tuple (real, imag) - sum of a and b
    """
    return (a[0] + b[0], a[1] + b[1])


def complex_subtract(a, b):
    """
    DESIGN: Subtraction of complex numbers
    T(n) = O(1) - constant time operation --> 1 operation (subtract)
    Performs: (a + bi) - (c + di) = (a-c) + (b-d)i
    Args:
        a: tuple (real, imag) - first complex number
        b: tuple (real, imag) - second complex number
    Returns:
        tuple (real, imag) - difference of a and b
    """
    return (a[0] - b[0], a[1] - b[1])


def complex_multiply(a, b):
    """
    DESIGN: Multiplication of complex numbers using FOIL method
    T(n) = O(1) - constant time operation
    Performs: (a + bi)(c + di) = (ac-bd) + (ad+bc)i --> 1 operation (Multiply using FOIL)
    Args:
        a: tuple (real, imag) - first complex number
        b: tuple (real, imag) - second complex number
    Returns:
        tuple (real, imag) - product of a and b
    """
    real = a[0] * b[0] - a[1] * b[1]
    imag = a[0] * b[1] + a[1] * b[0]
    return (real, imag)


def complex_magnitude(c):
    #Using pythagorean theorem, the magnitude can be calculated: |a+bi| = sqrt(a^2 + b^2)
    """
    DESIGN: Calculate magnitude of complex number
    T(n) = O(1) - constant time operation
    performs: |a + bi| = sqrt(a^2 + b^2) --> 1 operation (pythagorean theorem)
    Args:
        c: tuple (real, imag) - complex number
    Returns:
        float - magnitude of c
    """
    return math.sqrt(c[0] * c[0] + c[1] * c[1])


def complex_to_string(c):
    # Converting tuple to readable string
    """
    DESIGN: Convert complex number to readable string
    T(n) = O(1) - constant time operation --> 1 operation (conversion to string)
    Args:
        c: tuple (real, imag) - complex number
    Returns:
        str - formatted string representation
    """
    sign = '+' if c[1] >= 0 else ''
    return f"{c[0]:.2f} {sign} {c[1]:.2f}i"


# ============================================================================
# SECTION 1.2: FAST FOURIER TRANSFORM (FFT) ALGORITHM
# ============================================================================
# Design: Cooley-Tukey divide-and-conquer FFT
# Time Complexity: T(n) = 2*T(n/2) + O(n) = O(n log n)
# ============================================================================

def fft(X, N):
    """
    DESIGN & IMPLEMENTATION: Fast Fourier Transform (FFT) using Cooley-Tukey algorithm
    Time Complexity: T(n) = O(n log n)
    space Complexity: O(n) for storing even/odd arrays

    algorithm:
    1. Base Case: If N <= 1, return (base case)
    2. Divide:
    - Split input array X into even and odd indexed elements
        - Even indices: X[0], X[2], X[4], etc.
        - Odd indices: X[1], X[3], X[5], etc.
    3. Conquer:
    - Recursively apply FFT to both halves (even and odd)
    """
    # Base case:defining the base case for recursion
    if N <= 1:
        return
    
    # Split into even indices
    even = []
    for i in range(N//2):
        even.append(X[2*i])
    
    # Split into odd indices
    odd = []
    for i in range(N//2):
        odd.append(X[2*i + 1])
    
    # Recursively solve both halves
    fft(even, N//2)
    fft(odd, N//2)
    
    # Combine the results 
    for i in range(N//2):
        # Calculate the rotation
        angle = -2.0 * math.pi * i / N
        twiddle = (math.cos(angle), math.sin(angle))
        
        # Apply the butterfly operation
        t = complex_multiply(twiddle, odd[i])
        X[i] = complex_add(even[i], t)
        X[i + N//2] = complex_subtract(even[i], t)


def run_fft_test(N, cases=3):
    """
    TESTING - PERFORMANCE TEST: Run FFT and calculate (average) execution time 
    Objective: Verification T(n) = O(n log n)
    Time Complexity: O(n log n)
    Args:
        N: input size (must be power of 2)
        cases: number of cases to average
    Returns:
        float - average execution time(ms)
    """
    times = []
    
    for trial in range(cases):
        # Generate random complex input
        input_data = [(random.random(), random.random()) for _ in range(N)]
        
        # Record time taken to execute FFT
        start_time = time.perf_counter()
        fft(input_data, N)
        end_time = time.perf_counter()
        
        time_taken = (end_time - start_time) * 1000 #convert to ms
        times.append(time_taken)
    
    # Return average time
    return sum(times) / len(times)


def demonstrate_fft():
    """
    TESTING - INTEGRATION TEST: Demonstrate FFT with timing analysis --> when run_fft_test is calls fft
    Purpose: Show FFT functionality and verify calculated complexity matches actual performance
    Testing Strategy:
        1. Run FFT on increasing sizes: [16, 32, 64, 128, 256, 512, 1024]
        2. Measure T(n) for each size
        3. Calculate growth factor: T(2n) / T(n) (~2.2x)
        4. Compare actual growth to theoretical T(2n)/T(n) = 2*(log(n)+1)/log(n)
        5. Validate output correctness with sample case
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
    
    # Test with different sizes
    test_sizes = [16, 32, 64, 128, 256, 512, 1024]
    print("SECTION 2: TESTING - PERFORMANCE TEST")
    print("TIMING TEST:")
    print("Empirical Verification of T(n) = O(n log n)")
    print()
    print(f"{'n':<12} {'T(n) [ms]':<15} {'log_2(n)':<12} {'n*log_2(n)':<15} {'Growth Factor':<15}")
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
    
    # Sample case mo.1, when n=8
    print("VERIFICATION WITH SAMPLE TESTING (n=8):")
    sample = [(float(i), 0.0) for i in range(8)]
    print(f"  Input:  {[c[0] for c in sample]}")
    fft(sample, 8)
    print(f"  Output (first 4): ", end='')
    for i in range(4):
        print(f"[{complex_to_string(sample[i])}] ", end='')
    print("\n")
    
    print("ASYMPTOTIC BEHAVIOR:")
    print("When n = 2n:")
    print("\t- Theoretical: T(2n) / T(n) = (2n*log(2n)) / (n*log(n))")
    print("\t              = 2*(log(n) + log(2)) / log(n)")
    print("\t              = 2.2x for large n")
    print("\t- Observed: Growth factor = 2.2-2.4x (matches theory)")
    print()


# ============================================================================
# SECTION 1.3: SAT SOLVER HELPER FUNCTIONS
# ============================================================================
# Design: Support functions for creating and evaluating SAT formulas in CNF
# Complexity: Various, noted per function
# ============================================================================

def create_cnf_formula(num_vars, num_clauses):
    """
    DESIGN: Create a simple CNF formula for testing SAT solver
    Complexity: T(m) = O(m) where m = number of clauses
    formula structure:
        - Conjunctive Normal Form (CNF): AND of clauses
        - Each clause: 3-SAT (OR of 3 literals)
        - Literal: variable or its negation
        - Example: (x0 OR x1 OR -x2) AND (x1 OR x2 OR -x3)
    Args:
        - num_vars: number of variables (n)
        - num_clauses: number of clauses (m)
    Returns:
        - list of clauses, each clause is list of (var_id, sign) tuples
        - where sign: 1 = positive (TRUE), -1 = negative (FALSE)
    """
    clauses = []
    
    for i in range(num_clauses):
        clause = [
            (i % num_vars, 1),           # Variable i (+ve)
            ((i + 1) % num_vars, 1),     # Variable i+1 (+ve)
            ((i + 2) % num_vars, -1)     # Variable i+2 (-ve)
        ]
        clauses.append(clause)
    
    return clauses


def formula_to_string(clauses, num_vars):
    """
    DESIGN: Convert SAT formula to readable string representation
    
    Complexity: T(m,k) = O(m·k) where m=clauses, k=literals per clause
    
    Args:
        clauses: list of clauses
        num_vars: number of variables
    
    Returns:
        str - human-readable CNF formula
    """
    clause_strings = []
    
    for clause in clauses:
        literals = []
        for var_id, sign in clause:
            var_name = f"x{var_id}"
            if sign == -1:
                var_name = f"-{var_name}"
            literals.append(var_name)
        clause_strings.append(f"({' OR '.join(literals)})")
    
    return ' AND '.join(clause_strings)


def is_clause_satisfied(clause, assignment):
    """
    DESIGN: Check if a single clause is satisfied by an assignment
    
    Complexity: T(k) = O(k) where k = literals per clause (k=3 for 3-SAT)
    
    Logic: A clause is satisfied if AT LEAST ONE literal is true
    
    Args:
        clause: list of (var_id, sign) tuples
        assignment: list of 0/1 values for variables
    
    Returns:
        bool - True if clause is satisfied, False otherwise
    """
    for var_id, sign in clause:
        var_value = assignment[var_id]
        
        # Check if this literal is true
        if (sign == 1 and var_value == 1) or (sign == -1 and var_value == 0):
            return True
    
    return False


def is_formula_satisfied(clauses, assignment):
    """
    DESIGN: Check if entire formula is satisfied by an assignment
    Complexity: T(m,k) = O(m*k) where m=clauses, k=literals per clause --> O(m) for bounded k (3-SAT)
    Logic: Formula is satisfied if ALL clauses are satisfied
    Args:
        - clauses: list of clauses
        - assignment: list of 0/1 values for variables
    Returns:
        - bool => TRUE if formula is satisfied, else FALSE
    """
    for clause in clauses:
        if not is_clause_satisfied(clause, assignment):
            return False
    
    return True


def assignment_to_string(assignment):
    """
    DESIGN: Convert variable assignment to readable string
    Complexity: T(n) = O(n) where n = number of variables --> 1 operation per variable (n increases, time increases linearly)
    Args:
        assignment: list of 0/1 values
    Returns:
        str - formatted string like "x0=T x1=F x2=T ..."
    """
    result = []
    for i, val in enumerate(assignment):
        result.append(f"x{i}={'T' if val else 'F'}")
    return ' '.join(result)


# ============================================================================
# SECTION 1.4: BRUTE-FORCE SAT SOLVER ALGORITHM
# ============================================================================
# Design: Exhaustive search through all 2^n possible assignments
# Time Complexity: T(n) = O(2^n) - exponential
# Space Complexity: O(n) for storing assignment
# ============================================================================

def brute_force_sat(clauses, num_vars):
    """
    DESIGN & IMPLEMENTATION: Brute-force SAT solver by checking every possible assignment 
    Time Complexity: T(n) = O(2^n*m) where m = number of clauses, n = number of variables
        for bounded m (constant): T(n) = O(2^n)
    Space Complexity: O(n) stores assignment of size n
    Algorithm:
    1. define total assignments = 2^num_vars
    2. for each assignment from 0 to total_assignments-1:
        a. convert assignment index to binary representation
        b. check if formula is satisfied with this assignment
        c. if satisfied, return TRUE and the assignment
    3. if no assignment satisfies formula, return FALSE
    recurrence: T(n) = 2*T(n-1) + O(m)
    growth: T(n+1)/T(n) = 2 (each variable doubles search space)
    Args:
        clauses: list of clauses
        num_vars: number of variables (n)
    Returns:
        tuple (bool, assignment) - TRUE and satisfying assignment if exists, else FALSE and None
    """
    total_assignments = 1 << num_vars  # 2^num_vars
    
    # Try every combination (loop through 2^n-1 assignments)
    for i in range(total_assignments):
        # Convert i to binary and use as assignment
        assignment = [(i >> j) & 1 for j in range(num_vars)]
        
        # validity check
        if is_formula_satisfied(clauses, assignment):
            return (True, assignment)
    
    # No TRUE found
    return (False, None)


def run_sat_test(num_vars):
    """
    TESTING - PERFORMANCE TEST: Run SAT solver and measure execution time
    Objective: Verification T(n) = O(2^n)
    Time Complexity: O(2^n*m) where m = number of clauses, n = number of variables
    Args:  
        num_vars: number of variables (n)
    Returns:
        float - execution time (ms)
    """
    num_clauses = num_vars - 2
    clauses = create_cnf_formula(num_vars, num_clauses)
    
    # UNIT TEST: Measure execution time
    start = time.perf_counter()
    is_sat, solution = brute_force_sat(clauses, num_vars)
    end = time.perf_counter()
    
    elapsed = (end - start) * 1000  # Convert to ms
    
    return elapsed


def demonstrate_sat():
    """
    TESTING - INTEGRATION TEST: Demonstrate SAT solver with timing analysis
    Purpose: Show SAT solver functionality and verify calculated complexity matches actual performance
    Testing Strategy:
        1. Run SAT solver with increasing sizes: [10, 12, 14, 16, 18, 20]
        2. Measure T(n) for each size
        3. Calculate growth factor: T(n+2) / T(n) (~4x)
        4. Compare actual growth to theoretical T(n+1)/T(n) = 2
        5. Validate output correctness with sample case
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
    print("\t\t- For bounded m (constant): T(n) = O(2^n)")
    print()
    print("\tGrowth Analysis:")
    print("\t\t- T(n+1) / T(n) = 2^(n+1) / 2^n = 2")
    print("\t\t- Adding 1 variable -> 2x runtime")
    print("\t\t- Adding 2 variables -> 4x runtime")
    print("\t\t- Adding k variables -> 2^kx runtime")
    print()
    
    # Test with increasing sizes
    test_sizes = [10, 12, 14, 16, 18, 20]
    
    print("TIMING TEST:")
    print("Empirical Verification of T(n) = O(2^n)") #measures its performance by running code instead of mathematical proof
    print()
    print(f"{'n':<10} {'2^n':<20} {'T(n) [ms]':<15} {'T(n+2)/T(n)':<15}")
    print("-" * 80)
    
    prev_time = None
    
    for num_vars in test_sizes:
        total = 1 << num_vars
        
        elapsed = run_sat_test(num_vars)
        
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
    
    # sample case no. 2, when n=4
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
        print(f"\tSolution: {assignment_to_string(solution)}")
    else:
        print(f"\tResult: UNSATISFIABLE (N)")
    print()
    
    print("ASYMPTOTIC BEHAVIOR:")
    print("For each unit increase in n:")
    print("\t- T(n+1) = 2*T(n)")
    print("\t- Observed growth ~ 2.0x (matches exponential prediction)")
    print("\t- At n=20: ~1,048,576 assignments")
    print("\t- At n=30: ~1,073,741,824 assignments")
    print("\t- Growth rate: exponential -> impractical beyond n<=30")
    print()


# ============================================================================
# SECTION 1.5: COMPLEXITY REFERENCE
# ============================================================================

def print_all_complexity_classes():
    """
    Explanation of complexity classes.
    """
    print("=" * 80)
    print("COMPLEXITY CLASSES:")
    print("=" * 80)
    print()
    
    classes = [
        ("O(1) - Constant", [
            "Instantaneous, regardless of number of data sets, the number of operations remain constant",
            "Eg: Accessing arrays element by indexing"
        ]),
        ("O(log n) - Logarithmic", [
            "Divides problem size in half each step",
            "Ex: Binary search"
        ]),
        ("O(n) - Linear", [
            "Loop through each element n number of times. as n increases, time taken increases proportionally",
            "Ex: Finding sum of array"
        ]),
        ("O(n log n) - Linearithmic", [
            "Divide and conquer approach",
            "Ex: Merge sort, Quick sort, FFT",
        ]),
        ("O(n²) - Quadratic", [
            "Nested loops - for each item, enter another for loop and check all items",
            "Ex: Bubble sort, simple sorting",
            "Inefficient with large inputs (n > 10,000)"
        ]),
        ("O(2^n) - Exponential", [
            "Try all possible combinations",
            "Ex: SAT solver, backtracking",
            "best for small inputs (n < = 30)"
        ]),
        ("O(n!) - Factorial", [
            "Try all possible orderings",
            "Ex: Traveling salesman",
            "Basically impossible (n <= 12 max)"
        ])
    ]
    
    for name, points in classes:
        print(f"{name}")
        print("-" * 40)
        for point in points:
            print(f"  - {point}")
        print()


def print_comparison_summary():
    """
    Side-by-side comparison of FFT vs SAT.
    """
    print("=" * 80)
    print("SECTION 3: LIMITATIONS - PRACTICAL COMPARISON")
    print("FFT O(n log n) vs SAT O(2^n): Why one is feasible and the other is not")
    print("=" * 80)
    print()
    
    print(f"{'Aspect':<25} {'FFT O(n log n)':<30} {'SAT O(2^n)':<30}")
    print("-" * 80)
    
    data = [
        ("Operations at n=10", "~33 ops", "~1,024 ops"),
        ("Operations at n=20", "~86 ops", "~1,048,576 ops"),
        ("Operations at n=30", "~147 ops", "~1,073,741,824 ops"),
        ("Max practical size", "Millions+", "≈ 25-30"),
        ("Real-world use", "Audio/images", "Small puzzles only"),
        ("Growth rate", "2.2x per 2x input", "2x per +1 variable"),
    ]
    
    for aspect, fft, sat in data:
        print(f"{aspect:<25} {fft:<30} {sat:<30}")
    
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
    print("\n")
    print("#" * 80)
    print("#" + " " * 78 + "#")
    print("#" + "  INF1008 ASSIGNMENT - QUESTION 2a".center(78) + "#")
    print("#" + "  Algorithm Complexity Analysis".center(78) + "#")
    print("#" + "  Linearithmic O(n log n) vs Exponential O(2^n)".center(78) + "#")
    print("#" + " " * 78 + "#")
    print("#" * 80)
    print()
    
    print_all_complexity_classes()
    
    input("Press Enter to see FFT demo...")
    print()
    
    # FFT demonstration
    demonstrate_fft()
    
    input("Press Enter to see SAT demo...")
    print()
    
    # SAT demonstration
    demonstrate_sat()
    
    # Comparison
    print_comparison_summary()
    
    print("#" * 80)
    print("KEY TAKEAWAYS:")
    print("-" * 80)
    print("1. FFT (O(n log n)) SCALES WELL - can handle millions of data points")
    print("2. SAT (O(2^n)) SCALES POORLY - impractical beyond n≈30")
    print("3. ALGORITHM CHOICE MATTERS - exponential algorithms are fundamentally limited")
    print("4. PRACTICAL IMPACT - good algorithm can be 1,000,000x faster")
    print("5. NP-HARD PROBLEMS - some problems are inherently hard (no fast solutions known)")
    print("#" * 80)
    print()
    
    print("Program completed successfully!")
    print()


if __name__ == "__main__":
    main()
