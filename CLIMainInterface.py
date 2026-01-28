import os
import sys
import subprocess
import time

"""
INF1008 Assignment 1 - CLI Main Interface
Student Name: Malcolm Liew Jia En
Student ID: 2502260
"""


def get_project_root():
    """Returns the absolute path to the directory where this script lives."""
    return os.path.dirname(os.path.abspath(__file__))


def run_python_script(relative_path):
    """
    Helper to run another Python file as a separate process.
    relative_path: path to the target script, relative to this file.
    """
    project_root = get_project_root()
    script_path = os.path.join(project_root, relative_path)

    if not os.path.exists(script_path):
        print(f"\n[ERROR] Script not found: {script_path}")
        print("Please ensure the file exists and try again.\n")
        return False

    # Use the same Python interpreter that is running this CLI
    python_exe = sys.executable or "python"

    print("\n" + "=" * 80)
    print(f"Running: {os.path.basename(relative_path)}")
    print("=" * 80 + "\n")

    try:
        # Inherit stdin/stdout so the called script can interact with the user
        subprocess.run([python_exe, script_path], check=False)
        return True
    except Exception as e:
        print(f"\n[ERROR] Failed to run {relative_path}: {e}\n")
        return False


def print_header():
    print("\n" + "#" * 80)
    print("#" + " " * 78 + "#")
    print("#" + " INF1008 ASSIGNMENT 1 - CLI MAIN INTERFACE ".center(78) + "#")
    print("#" + " Student: Malcolm Liew Jia En (2502260) ".center(78) + "#")
    print("#" + " " * 78 + "#")
    print("#" + "#" * 80)


def print_menu():
    print("\nPlease select an option:")
    print("  1)  Question 1   - Polynomial Linked List")
    print("  2a) Question 2a  - Algorithm Complexity Analysis (FFT vs SAT)")
    print("  2b) Question 2b  - MRT System Monitor Recurrence")
    print("  3a) Question 3a  - Stable vs Unstable Sorting (Merge vs Quick)")
    print("  3b) Question 3b  - Bucket Sort with Dataset Files")
    print("  A)  Run All Questions Sequentially")
    print("  Q)  Exit")
    print()


def run_all_questions():
    questions = [
        ("Question1", "Question1.py"),
        ("Question2", "Question2a.py"),
        ("Question2", "Question2b.py"),
        ("Question3", "Question3a.py"),
        ("Question3", "Question3b.py")
    ]

    print("\n" + "!" * 80)
    print("STARTING SEQUENTIAL RUN OF ALL QUESTIONS")
    print("!" * 80)

    for folder, script in questions:
        path = os.path.join(folder, script)
        success = run_python_script(path)
        if success:
            print("\n" + "-" * 80)
            input(
                f"Finished {script}. Press Enter to continue to the next question...")
        else:
            print("\n" + "-" * 80)
            choice = input(
                f"Failed to run {script}. Continue? (y/n): ").lower()
            if choice != 'y':
                break

    print("\n" + "!" * 80)
    print("ALL QUESTIONS COMPLETED")
    print("!" * 80)


def main():
    print_header()

    while True:
        print_menu()
        choice = input("Enter your choice: ").strip().lower()

        if choice == "1":
            run_python_script(os.path.join("Question1", "Question1.py"))
            input("\nPress Enter to return to menu...")
        elif choice == "2a":
            run_python_script(os.path.join("Question2", "Question2a.py"))
            input("\nPress Enter to return to menu...")
        elif choice == "2b":
            run_python_script(os.path.join("Question2", "Question2b.py"))
            input("\nPress Enter to return to menu...")
        elif choice == "3a":
            run_python_script(os.path.join("Question3", "Question3a.py"))
            input("\nPress Enter to return to menu...")
        elif choice == "3b":
            run_python_script(os.path.join("Question3", "Question3b.py"))
            input("\nPress Enter to return to menu...")
        elif choice == "a":
            run_all_questions()
            input("\nPress Enter to return to menu...")
        elif choice == "q":
            print("\nExiting CLI. Goodbye!\n")
            break
        else:
            print("\n[!] Invalid choice. Please enter 1, 2a, 2b, 3a, 3b, A, or Q.")


if __name__ == "__main__":
    main()
