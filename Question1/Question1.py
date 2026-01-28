"""
================================================================================
INF1008 Assignment 1 - Question 1
Polynomial Linked List Operations
================================================================================

Name: Nash
Student ID: 

Description:
    This code implements a Polynomial using a Singly Linked List data structure.
    It supports creating polynomial terms, combining like terms, removing specific
    terms, displaying the polynomial in mathematical notation, and evaluating
    for a given value of x.

Algorithm Complexity:
    Time Complexity:
        - Insertion/Creation: O(n) per term, where n is existing terms
        - Remove: O(n) to find and remove term
        - Evaluation: O(n) to traverse and compute
        - Display: O(n) to traverse and format

    Space Complexity: O(n) where n is number of terms in polynomial

Key Features:
    - Dynamic term insertion sorted by exponent (descending)
    - Automatic combination of like terms (e.g. 2x^2 + 3x^2 -> 5x^2)
    - Efficient traversal for display and evaluation
    - Handling of edge cases (coefficient 0, special exponents 0 and 1)

Data Structures Used:
1. LINKED LIST (Primary ADT)
    - Purpose: Store polynomial terms dynamically
    - Node Structure:
        * coeff (int): Coefficient of the term
        * exp (int): Exponent of the term
        * next (Node): Pointer to next term
    - Why Linked List?:
        * Efficient insertion/deletion at any position
        * Dynamic size handling (unlike arrays)
        * Natural representation of sparse polynomials

Input:
    - Number of terms
    - Pairs of (coefficient, exponent) for each term
    - Exponent to remove
    - Value of x for evaluation

Output:
    - Formatted polynomial string
    - Modified polynomial after removal
    - Calculated result for given x

================================================================================
"""
import random  # for benchmarks


class Node:
    def __init__(self, coeff, exp):
        self.coeff = coeff
        self.exp = exp
        self.next = None  # links to next node/term


class PolyList:
    def __init__(self):
        self.head = None

    def append(self, coeff, exp):
        if coeff == 0:
            return

        new_term = Node(coeff, exp)

        # Insert at head
        if self.head is None or self.head.exp < exp:
            new_term.next = self.head
            self.head = new_term
            return

        current = self.head

        while current.next and current.next.exp > exp:
            current = current.next

        # Combine like terms
        if current.next and current.next.exp == exp:
            current.next.coeff += coeff
        else:
            new_term.next = current.next
            current.next = new_term

    def remove_term(self, exp):
        if self.head is None:
            return

        if self.head.exp == exp:
            self.head = self.head.next
            return

        current = self.head
        while current.next:
            if current.next.exp == exp:
                current.next = current.next.next
                return
            current = current.next

    def display(self):
        current = self.head
        terms = []

        while current:
            if current.exp == 0:
                terms.append(str(current.coeff))
            elif current.exp == 1:
                terms.append(f"{current.coeff}x")
            else:
                terms.append(f"{current.coeff}x^{current.exp}")
            current = current.next

        print(" + ".join(terms))

    def evaluate(self, x):
        result = 0
        current = self.head

        while current:
            result += current.coeff * (x ** current.exp)
            current = current.next

        return result


if __name__ == "__main__":
    p = PolyList()
    values = int(input("Enter number of terms: "))

    for i in range(values):
        coeff = int(input(f"Enter coefficient of term {i + 1}: "))
        exp = int(input(f"Enter exponent of term {i + 1}: "))
        p.append(coeff, exp)

    print("\nPolynomial equation:")
    p.display()

    remove_exp = int(input("\nEnter exponent of term to remove: "))
    p.remove_term(remove_exp)

    print("\nPolynomial after removal:")
    p.display()

    x = int(input("\nEnter value of x to evaluate polynomial: "))
    print("Polynomial value:", p.evaluate(x))
