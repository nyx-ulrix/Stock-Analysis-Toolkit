import math


def mrt_system_monitor(n, depth=0):
    """
    Simulates MRT monitoring using (T(n) = 3T(n/2) + log n)
    """
    x = "  " * depth

    # Base case
    if n <= 1:
        print(f"{x}Base case: One MRT sensor analyzed")
        return 1

    print(f"{x}Analyzing {n} MRT sensors")

    # Three diff recursive modules
    x1 = mrt_system_monitor(n // 2, depth + 1)  # Tracks hte integrity
    x2 = mrt_system_monitor(n // 2, depth + 1)  # Power diagnostics
    x3 = mrt_system_monitor(n // 2, depth + 1)  # Signalling checks

    # Logarithmic calculation
    combined = math.log2(n)
    print(f"{x}Accumulating results (log2({n}) = {combined:.2f})")

    return x1 + x2 + x3 + combined


n = 8  # 8 MRT sensors along a line segment
mrt_system_monitor(n)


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
