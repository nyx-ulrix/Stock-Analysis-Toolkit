"""
================================================================================
INF1008 Assignment 1 - Question 1
Polynomial Linked List Operations
================================================================================

Name: Nasyirah
Student ID: 2503665

Description:
    This code implements a Polynomial using a Singly Linked List data structure.
    It supports creating polynomial terms, combining like terms, removing specific
    terms, displaying the polynomial in mathematical notation, and evaluating
    for a given value of x.

Algorithm Complexity:
    Time Complexity:
        - Insertion/Creation: O(1) per term, where n is existing terms
        - Remove: O(1) to find and remove term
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
        self.terms = {}
        self.prev_map = {}

    def append(self, coeff, exp):
        if coeff == 0:
            return

        # Combine like terms in O(1)
        if exp in self.terms:
            node = self.terms[exp]
            node.coeff += coeff
            if node.coeff == 0:
                self.remove_term(exp)
            return

        new_node = Node(coeff, exp)
        self.terms[exp] = new_node

        # Insert in descending order
        if not self.head or self.head.exp < exp:
            # Insert at head
            new_node.next = self.head
            if self.head:
                self.prev_map[self.head] = new_node
            self.prev_map[new_node] = None
            self.head = new_node
        else:
            # Find correct position
            prev = self.head
            current = self.head.next
            while current and current.exp > exp:
                prev = current
                current = current.next

            # Insert new_node between prev and current
            new_node.next = current
            prev.next = new_node

            self.prev_map[new_node] = prev
            if current:
                self.prev_map[current] = new_node

    # O(1) removal using prev_map
    def remove_term(self, exp):
        if exp not in self.terms:
            return

        node = self.terms[exp]
        prev_node = self.prev_map[node]
        next_node = node.next

        if prev_node:
            prev_node.next = next_node
        else:
            self.head = next_node

        if next_node:
            self.prev_map[next_node] = prev_node

        del self.prev_map[node]
        del self.terms[exp]


    def display(self):
        current = self.head
        unsign_terms = []

        while current:
            coeff = current.coeff
            exp = current.exp

        # Format term without sign first
            if exp == 0:
                term = str(abs(coeff))
            elif exp == 1:
                term = f"{abs(coeff)}x"
            else:
                term = f"{abs(coeff)}x^{exp}"

        # First term keeps its sign if negative
            if not unsign_terms:
                if coeff < 0:
                    unsign_terms.append(f"-{term}")
                else:
                    unsign_terms.append(term)
            else:
            # Other terms: add + or -
                if coeff < 0:
                    unsign_terms.append(f"- {term}")
                else:
                    unsign_terms.append(f"+ {term}")
                    
            current = current.next
        print(" ".join(unsign_terms) if unsign_terms else "0")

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
    print("\nPolynomial value:", p.evaluate(x))
