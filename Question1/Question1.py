"""
================================================================================
INF1008 Assignment 1 - Question 1
Polynomial Linked List Operations
================================================================================

Name: Nasyirah
Student ID: 2503665

Description:
    This code implements a Polynomial using a singly linked list as the primary data structure, 
    enhanced with hash maps for efficient access.
    It supports creating polynomial terms, combining like terms, removing terms by exponent,
    displaying the polynomial in mathematical notation, and evaluating
    for a given value of x.

Algorithm Complexity:
    Time Complexity:
        - Insertion/Creation: O(n) per term, where n is existing terms maintaining descending order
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
from operator import index

class Node:
    def __init__(self, coeff, exp):
        self.coeff = coeff
        self.exp = exp
        self.next = None  # links to next node/term


class PolyList:
    def __init__(self):
        self.head = None
        self.terms = {}
        self.index_map = {}
        self.prev_map = {}
        self.size = 0

    def update_index_map(self):
        self.index_map = {}
        current = self.head
        idx = 0
        while current:
            self.index_map[idx] = current
            current = current.next
            idx += 1
        self.size = idx
        
    def get(self, index):
        if index < 0 or index >= self.size:
            raise IndexError("Index out of bounds")
        node = self.index_map[index]
        return node.coeff, node.exp


    #def append(self, coeff, exp):
    
        if coeff == 0:
            return

        # Combine like terms in O(1)
        if exp in self.terms:
            node = self.terms[exp]
            node.coeff += coeff
            if node.coeff == 0:
                self.remove_term(exp)
            self.update_index_map()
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
        
        self.update_index_map()#

    def insert_at(self, index, coeff, exp):
        if index < 0 or index > self.size:
            raise IndexError("Index out of bounds")

        new_node = Node(coeff, exp)
    # Insert at head
        if index == 0:
            new_node.next = self.head
            if self.head:
                self.prev_map[self.head] = new_node
            self.prev_map[new_node] = None
            self.head = new_node

        # Insert at tail
        elif index == self.size:
            last = self.index_map[self.size - 1]
            last.next = new_node
            self.prev_map[new_node] = last

        # Insert in middle
        else:
            current = self.index_map[index]
            prev_node = self.prev_map[current]

            prev_node.next = new_node
            new_node.next = current

            self.prev_map[new_node] = prev_node
            self.prev_map[current] = new_node

        self.update_index_map()

    

    # O(1) removal using prev_map
    # def remove_term(self, exp):
    #     if exp not in self.terms:
    #         return

    #     node = self.terms[exp]
    #     prev_node = self.prev_map[node]
    #     next_node = node.next

    #     if prev_node:
    #         prev_node.next = next_node
    #     else:
    #         self.head = next_node

    #     if next_node:
    #         self.prev_map[next_node] = prev_node

    #     del self.prev_map[node]
    #     del self.terms[exp]

    #     self.update_index_map()

    def remove_term(self, exp):
        if index < 0 or index >= self.size:
            raise IndexError("Index out of bounds")
        
        node = self.index_map[index]
        prev_node = self.prev_map[node]
        next_node = node.next

        if prev_node:
            prev_node.next = next_node
        else:
            self.head = next_node

        if next_node:
            self.prev_map[next_node] = prev_node
        
        del self.prev_map[node]
        self.update_index_map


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
                    unsign_terms.insert(f"-{term}")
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

    if values <= 0:
        print("0")
        exit()

    for i in range(values):
        coeff = int(input(f"Enter coefficient of term {i + 1}: "))
        exp = int(input(f"Enter exponent of term {i + 1}: "))
        idx_input = input(f"Enter index to insert term {i + 1} (Press Enter for end): ")
        if idx_input == "":
            index = p.size  # insert at end
        else:
            try:
                index = int(idx_input)
                if index < 0 or index > p.size:
                    print(f"Invalid index {index}, inserting at end.")
                    index = p.size
            except ValueError:
                print("Invalid input, inserting at end.")
                index = p.size

        p.insert_at(index,coeff, exp)

    print("\nPolynomial equation:")
    p.display()

    # Show polynomial with indices
    print("\nPolynomial with indices:")
    current = p.head
    i = 0
    while current:
        print(f"[{i}] {current.coeff}x^{current.exp}")
        current = current.next
        i += 1

    remove_exp = input("\nEnter exponent of term to remove (Press Enter to skip): ")
    if remove_exp.isdigit():
        try:
            remove_exp = int(remove_exp)
            if remove_exp in p.terms:
                p.remove_term(remove_exp)
                print("\nPolynomial after removal:")
                p.display()
            else:
                print(f"\nNo term with exponent {remove_exp} exists. Polynomial unchanged.")
                p.display()
        except ValueError:
            print("Invalid exponent entered. Skipping removal.")
    else:
        print("\nRemoval skipped.")
        p.display()

    x = int(input("\nEnter value of x to evaluate polynomial: "))
    print("\nPolynomial value:", p.evaluate(x))

    # Get a term by index
    try:
        idx = int(input("\nEnter index of term to get: "))
        coeff, exp = p.get(idx)
        print(f"\nTerm at index {idx}: {coeff}x^{exp}")
    except IndexError:
        print(f"Invalid index. Valid indices are 0 to {p.size - 1}.")
    except ValueError:
        print("Please enter a valid integer index.")