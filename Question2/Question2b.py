"""
================================================================================
INF1008 Assignment 1 - Question 2b
MRT System Monitor Recurrence Analysis
================================================================================

Name: Akid
Student ID: 2501272

Description:
    This script simulates a recursive monitoring system for an MRT network
    to demonstrate the solving of the recurrence relation:
    
    T(n) = 3T(n/2) + log n

    This recurrence models a system that:
    1. Splits the track into 2 halves
    2. Performs 3 distinct checks (Track, Power, Signaling) recursively
    3. Combines results in logarithmic time O(log n)

Algorithm Complexity:
    Recurrence: T(n) = 3T(n/2) + log n
    Solution: T(n) = O(n^(log_2 3)) ≈ O(n^1.585)

    Analysis Methods Demonstrated:
    1. Substitution Method
    2. Recursion Tree Method
    3. Master Theorem (Case 1)

Key Features:
    - Recursive function simulation with visual depth indentation
    - Execution timing for each component
    - Detailed comments explaining the 3 methods of solving recurrence

Input:
    - Hardcoded n = 8 (Simulation size)

Output:
    - Recursive trace of execution
    - Timing logs for each recursive step
    - Calculated total "score" or time metric

================================================================================
"""

import math
import time


def mrt_system_monitor(n, depth=0):
    """
    Simulates MRT monitoring using (T(n) = 3T(n/2) + log n)
    """
    if n <= 1:
        print(f"{'  ' * depth}Base case: Analyzed 1 MRT sensor")
        return 1.0

    print(f"{'  ' * depth}Analyzing {n} MRT sensors (depth {depth})")

    # Three diff recursive modules
    start = time.time()
    s1 = mrt_system_monitor(n // 2, depth + 1)  # Track integrity
    t1 = time.time()
    print(f"{'  ' * depth}Track: {t1-start:.4f}s")

    s2 = mrt_system_monitor(n // 2, depth + 1)  # Power Diagnostics
    t2 = time.time()
    print(f"{'  ' * depth}Power: {t2-t1:.4f}s")

    s3 = mrt_system_monitor(n // 2, depth + 1)  # Signaling checks
    t3 = time.time()
    print(f"{'  ' * depth}Signaling: {t3-t2:.4f}s")

    combine_time = math.log2(n) * 0.001  # Simulate O(lg n)
    total = s1 + s2 + s3 + combine_time
    print(f"{'  ' * depth}Combine (log ({n}) = {math.log2(n):.2f}): {combine_time:.4f}s, Total score: {total:.2f}")
    return total


def main():
    x = True
    while x:
        print("-" * 55)
        print("Running Recurrence Simulation T(n) = 3T(n/2) + log n")
        print("-" * 55)
        print("Type 'end' to end the programn")

        # Run simulation with n=8 as per description
        n_input = input("Enter a number of datasets(e.g. 8,16,32,64,128): ").strip()
        if n_input.lower() == "end":
            x = False
            continue
        
        try:
            n = int(n_input)
            if n <= 0:
                print("Please enter a positive integer (e.g., 8, 16, 32).")
                continue
        except ValueError:
            print("Invalid input. Please enter a valid positive integer or 'end'.")
            continue
        
        print(f"Simulation for n = {n}:")

        start_total = time.time()
        mrt_system_monitor(n)
        end_total = time.time()
        
        print(f"\nSimulation Complete. Total time: {end_total - start_total:.2f}s")


if __name__ == "__main__":
    main()


# MRT Context (Singapore)
# Problem Scenario: MRT Network Monitoring
# ... (Rest of comments kept)


# MRT Context (Singapore)
# Problem Scenario: MRT Network Monitoring
# SMRT operates a large MRT network with sensors installed across the tracks.
# There are n (number) of MRT sensors installed along the track.
# The sensors will be divided into two equal segments.
# For each segment, the individual checks are performed:
# Track analysis
# Power System diagnostics
# Signalling Verification
# After doing recursive analysis, results will be merged using a logarithmic-time process.
# Steps for the Algorithm
# Base Case
# If n = 1, analyse the sensor directly.
# Divide
# Split the n (number) of sensors into two equal halves of size n/2.
# Conquer
# Perform three recursive analyses on the sub-problems.
# Combine
# Merge the results using a logarithmic-time process that takes log n time.


# Python Implementation


# Observations for n = 8
# Level 0: 1 problem of size 8
# Level 1: 3 problems of size 4
# Level 2: 9 problems of size 2
# Level 3: 27 problems of size 1
# Each node performs a log n combine step

# How substitution method works
# Step 1: Assume
# T(n)≤c⋅nlog⁡23
# Step 2: Substitute
# T(n)=3T(n/2)+log⁡n≤3cn2log⁡23+log⁡n
# Since:
# n2log⁡23=nlog⁡233=cnlog⁡23+log⁡n
# Step 3: Conclusion
# lon =onlo 23=>T(n)=O(nlog⁡23)

# How recursion tree method works
# Height of tree: log⁡2n
# Number of nodes at level k: 3k
# Cost per node: log n
# Total cost:
# k=0log n 3klog⁡n=log⁡n(1+3+9+… )=O(3log n )=O(nlog⁡23)

# How master method works
# Given:
# T(n)=aT(n/b)+f(n)
# a=3
# b=2
# f(n)=log⁡n
# Compare:
# nlog⁡ba=nlog⁡23
# Since:
# f(n)=O(nlog⁡23-ε)
# Case 1 applies:
# Tn=O(nlog⁡23)
# 8. Final Summary
# Substitution - O(nlog23)
# Recursion - O(nlog23)
# Master Method - O(nlog23)
