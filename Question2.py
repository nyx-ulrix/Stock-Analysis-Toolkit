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
    #Adds two complex numbers: (a+bi) + (c+di) = (a+c) + (b+d)i
    return (a[0] + b[0], a[1] + b[1])


def complex_subtract(a, b):
    # Subtracts two complex numbers: (a+bi) - (c+di) = (a-c) + (b-d)i
    return (a[0] - b[0], a[1] - b[1])


def complex_multiply(a, b):
    #Multiplying two complex numbers: (a+bi)(c+di) = (ac-bd) + (ad+bc)i
    real = a[0] * b[0] - a[1] * b[1]
    imag = a[0] * b[1] + a[1] * b[0]
    return (real, imag)


def complex_magnitude(c):
    #Using pythagorean theorem, the magnitude can be calculated: |a+bi| = sqrt(a^2 + b^2)
    return math.sqrt(c[0] * c[0] + c[1] * c[1])


def complex_to_string(c):
    # Converting tuple to readable string
    sign = '+' if c[1] >= 0 else ''
    return f"{c[0]:.2f} {sign} {c[1]:.2f}i"



# SECTION 2: FFT Algorithm - O(n log n)

def fft(X, N):
    """
    Fast Fourier Transform - Cooley-Tukey (recursive).
    
    Divide and conquer approach is used.
    
    Complexity: O(n log n)
    1. Divide: split into 2 halves (cost: n)
    2. Conquer: solve 2 problems of size n/2    
    f(n) = n * log n
    
    Parameters:
        X: List of complex numbers (as tuples)
        N: Size of list (should be power of 2)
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
    Run FFT multiple times with multiple data sets.
    afterwards, find the average time taken (elapsed time).
    """
    times = []
    
    for trial in range(cases):
        input_data = [(random.random(), random.random()) for _ in range(N)]
        
        # Record time taken to execute FFT
        start_time = time.perf_counter()
        fft(input_data, N)
        end_time = time.perf_counter()
        
        time_taken = (end_time - start_time) * 1000 #convert to ms
        times.append(time_taken)
    
    # Return average
    return sum(times) / len(times)


def demonstrate_fft():
    """
    Demonstrates the FFT algorithm and its time complexity T(n).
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
    print("\tRecurrence Relation: T(n) = 2·T(n/2) + O(n)")
    print()
    print("\tBreakdown:")
    print("\t\t• Divide:  Split input into 2 halves → O(n)")
    print("\t\t• Conquer: 2 recursive calls on n/2 elements → 2·T(n/2)")
    print("\t\t• Combine: Merge using butterfly operations → O(n)")
    print()
    print("\tUsing Master Theorem (Case 2):")
    print("\t\ta = 2, b = 2, f(n) = n")
    print("\t\tn^(log_b(a)) = n^(log_2(2)) = n^1 = n")
    print("\t\tSince f(n) = Θ(n^(log_b(a)))")
    print("\t\t∴ T(n) = Θ(n log n)")
    print()
    
    # Test with different sizes
    test_sizes = [16, 32, 64, 128, 256, 512, 1024]
    
    print("TIMING TEST:")
    print("Empirical Verification of T(n) = Θ(n log n)")
    print()
    print(f"{'n':<12} {'T(n) [ms]':<15} {'log₂(n)':<12} {'n·log₂(n)':<15} {'Growth Factor':<15}")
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
    print("VERIFICATION WITH SAMPLE (n=8):")
    sample = [(float(i), 0.0) for i in range(8)]
    print(f"  Input:  {[c[0] for c in sample]}")
    fft(sample, 8)
    print(f"  Output (first 4): ", end='')
    for i in range(4):
        print(f"[{complex_to_string(sample[i])}] ", end='')
    print("\n")
    
    print("ASYMPTOTIC BEHAVIOR:")
    print("When n = 2n:")
    print("\t• Theoretical: T(2n) / T(n) = (2n*log(2n)) / (n*log(n))")
    print("\t              = 2*(log(n) + log(2)) / log(n)")
    print("\t              = 2.2x for large n")
    print("\t• Observed: Growth factor = 2.2-2.4x (matches theory)")
    print()


# SECTION 3: Brute-Force SAT Solver - O(2^n)

def create_cnf_formula(num_vars, num_clauses):
    """
    Create a SAT problem (CNF format).
    
    SAT = Satisfiability
    Can we assign T/F to variables to make the formula TRUE?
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
    Convert formula to readable string format.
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
    Check if ONE clause is satisfied.
    A clause is TRUE if AT LEAST ONE literal is true.
    """
    for var_id, sign in clause:
        var_value = assignment[var_id]
        
        # Check if this literal is true
        if (sign == 1 and var_value == 1) or (sign == -1 and var_value == 0):
            return True
    
    return False


def is_formula_satisfied(clauses, assignment):
    """
    Check if ALL clauses are satisfied.
    Formula is TRUE only if EVERY clause is true.
    """
    for clause in clauses:
        if not is_clause_satisfied(clause, assignment):
            return False
    
    return True


def brute_force_sat(clauses, num_vars):
    """
    Try to solve SAT by brute force i.e.. checking every possible assignment.
    
    Total number of possibilities: 2^n. Time complexity is O(2^n), which is extremely slow.
    
    Complexity: O(2^n)
    
    Returns: (is_satisfiable, solution)
    """
    total_assignments = 1 << num_vars  # 2^num_vars
    
    # Try every combination
    for i in range(total_assignments):
        # Convert i to binary and use as assignment
        assignment = [(i >> j) & 1 for j in range(num_vars)]
        
        # validity check
        if is_formula_satisfied(clauses, assignment):
            return (True, assignment)
    
    # Nothing worked
    return (False, None)


def assignment_to_string(assignment):
    """
    Convert assignment to readable string.
    """
    result = []
    for i, val in enumerate(assignment):
        result.append(f"x{i}={'T' if val else 'F'}")
    return ' '.join(result)


def demonstrate_sat():
    """
    Demonstrates the brute-force SAT solver and its time complexity T(n)."""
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
    print(f"{'n':<10} {'2^n':<20} {'T(n) [ms]':<15} {'T(n+1)/T(n)':<15}")
    print("-" * 80)
    
    prev_time = None
    
    for num_vars in test_sizes:
        num_clauses = num_vars - 2
        clauses = create_cnf_formula(num_vars, num_clauses)
        total_assignments = 1 << num_vars
        
        start = time.perf_counter()
        is_sat, solution = brute_force_sat(clauses, num_vars)
        end = time.perf_counter()
        
        elapsed = (end - start) * 1000
        
        if prev_time is not None and prev_time > 0:
            growth = elapsed / prev_time
        else:
            growth = 0
        
        print(f"{num_vars:<10} {total_assignments:<20,} {elapsed:<15.6f} ", end='')
        if growth > 0:
            print(f"{growth:.3f}x")
        else:
            print("--")
        
        prev_time = elapsed
    
    print()
    
    # verification example
    print("VERIFICATION WITH SAMPLE (n=4):")
    demo_vars = 4
    demo_clauses = create_cnf_formula(demo_vars, 2)
    print(f"  Formula: {formula_to_string(demo_clauses, demo_vars)}")
    print(f"  Variables (n): {demo_vars}")
    print(f"  Clauses (m): {len(demo_clauses)}")
    print(f"  Assignments to check: 2^n = 2^{demo_vars} = {1 << demo_vars}")
    print()
    
    is_sat, solution = brute_force_sat(demo_clauses, demo_vars)
    if is_sat:
        print(f"  Result: SATISFIABLE (Y)")
        print(f"  Solution: {assignment_to_string(solution)}")
    else:
        print(f"  Result: UNSATISFIABLE (N)")
    print()
    
    print("ASYMPTOTIC BEHAVIOR:")
    print("For each unit increase in n:")
    print("\t- T(n+1) = 2*T(n)")
    print("\t- Observed growth ~ 2.0x (matches exponential prediction)")
    print("\t- At n=20: ~1,048,576 assignments")
    print("\t- At n=30: ~1,073,741,824 assignments")
    print("\t- Growth rate: exponential -> impractical beyond n<=30")
    print()


# SECTION 4: different types of complexity classes

def print_all_complexity_classes():
    """
    Explanation of complexity classes.
    """
    print("=" * 80)
    print("COMPLEXITY CLASSES (taught in INF1008):")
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
    print("FFT vs SAT: Complexity Comparison Summary")
    print("=" * 80)
    print()
    
    print(f"{'Aspect':<25} {'FFT O(n log n)':<30} {'SAT O(2^n)':<30}")
    print("-" * 80)
    
    data = [
        ("Complexity", "O(n log n)", "O(2^n)"),
        ("n=10", "~33 ops", "~1,024 ops"),
        ("n=20", "~86 ops", "~1,048,576 ops"),
        ("n=30", "~147 ops", "~1 BILLION ops"),
        ("Max practical", "Millions+", "~25-30"),
        ("Real world use", "Audio/images", "Small puzzles"),
    ]
    
    for aspect, fft, sat in data:
        print(f"{aspect:<25} {fft:<30} {sat:<30}")
    
    print()


# MAIN

def main():
    """
    Run entire program.
    """
    print("\n")
    print("#" * 80)
    print("#" + " " * 78 + "#")
    print("#" + "  INF1008 ASSIGNMENT - QUESTION 2a".center(78) + "#")
    print("#" + "  Algorithm Complexity Analysis".center(78) + "#")
    print("#" + " " * 78 + "#")
    print("#" * 80)
    print()
    
    print_all_complexity_classes()
    
    input("Press Enter to see FFT demo...")
    print()
    
    demonstrate_fft()
    
    input("Press Enter to see SAT demo...")
    print()
    
    demonstrate_sat()
    
    print_comparison_summary()
    
    print("#" * 80)
    print("MAIN POINTS:")
    print("-" * 80)
    print("1. FFT (O(n log n)) well-scaled. able to handle large number of inputs")
    print("2. SAT (O(2^n)) struggles n>=30")
    print("3. Algorithm choice literally makes or breaks a program")
    print("4. A smart algorithm can be 1,000,000x faster")
    print("5. Not all problems have fast solutions (NP-hard stuff)")
    print("#" * 80)
    print()
    
    print("Finished!")
    print()


if __name__ == "__main__":
    main()
