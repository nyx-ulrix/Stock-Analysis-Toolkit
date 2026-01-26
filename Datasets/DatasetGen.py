import random
import string
import os


def clear_screen():
    """Clear terminal screen."""
    os.system('cls' if os.name == 'nt' else 'clear')


def generate_numbers(size, min_val, max_val):
    """Generate random integers."""
    return [random.randint(min_val, max_val) for _ in range(size)]


def generate_letters(size, length):
    """Generate random strings of letters."""
    return [''.join(random.choices(string.ascii_letters, k=length)) for _ in range(size)]


def generate_words(size, length):
    """Generate random words."""
    return [''.join(random.choices(string.ascii_lowercase, k=length)) for _ in range(size)]


def generate_mixed(size, num_ratio=0.5, word_len=5, num_min=1, num_max=1000):
    """Generate mixed numbers and words."""
    num_count = int(size * num_ratio)
    word_count = size - num_count
    numbers = generate_numbers(num_count, num_min, num_max)
    words = generate_words(word_count, word_len)
    data = numbers + words
    random.shuffle(data)  # Ensure unordered
    return data


def ensure_datasets_folder():
    """Create Datasets folder if it doesn't exist."""
    datasets_path = os.path.join(os.getcwd(), "Datasets")
    os.makedirs(datasets_path, exist_ok=True)
    return datasets_path


def save_to_file(data, filename, datasets_path):
    """Save data to txt file in Datasets folder."""
    filepath = os.path.join(datasets_path, filename)
    with open(filepath, 'w') as f:
        for item in data:
            f.write(str(item) + '\n')
    return filepath


def get_int_input(prompt, min_val=None, max_val=None):
    """Get validated integer input."""
    while True:
        try:
            value = int(input(prompt))
            if min_val is not None and value < min_val:
                print(f"Value must be at least {min_val}")
                continue
            if max_val is not None and value > max_val:
                print(f"Value must be at most {max_val}")
                continue
            return value
        except ValueError:
            print("Please enter a valid integer")


def get_float_input(prompt, min_val=0.0, max_val=1.0):
    """Get validated float input for ratios."""
    while True:
        try:
            value = float(input(prompt))
            if value < min_val or value > max_val:
                print(f"Value must be between {min_val} and {max_val}")
                continue
            return value
        except ValueError:
            print("Please enter a valid number (0.0 to 1.0)")


def main():
    clear_screen()
    print("=== Random Dataset Generator ===\n")
    print(f"Current directory: {os.getcwd()}\n")

    # Create Datasets folder
    datasets_path = ensure_datasets_folder()
    print(f"Datasets folder: {datasets_path}\n")

    # Get size first
    size = get_int_input("Enter dataset size: ", min_val=1)

    print("\nDataset types:")
    print("1. Numbers (integers)")
    print("2. Letters (random strings)")
    print("3. Words (lowercase strings)")
    print("4. Mixed (numbers + words)")

    while True:
        choice = input("\nSelect type (1-4): ").strip()
        if choice in ['1', '2', '3', '4']:
            break
        print("Please enter 1, 2, 3, or 4")

    filename = input(
        "\nEnter output filename (default: dataset.txt): ").strip()
    if not filename:
        filename = "dataset.txt"
    if not filename.endswith('.txt'):
        filename += '.txt'

    if choice == '1':  # Numbers
        print("\n--- Numbers Range ---")
        min_val = get_int_input(
            "Enter min value (default 1): ", min_val=-10**9)
        max_val = get_int_input(
            "Enter max value (default 1000): ", min_val=min_val)
        data = generate_numbers(size, min_val, max_val)
        print(
            f"\nGenerating {size} random integers between {min_val} and {max_val}...")

    elif choice == '2':  # Letters
        length = get_int_input("Enter string length (default 5): ", min_val=1)
        data = generate_letters(size, length)
        print(
            f"\nGenerating {size} random letter strings of length {length}...")

    elif choice == '3':  # Words
        length = get_int_input("Enter word length (default 5): ", min_val=1)
        data = generate_words(size, length)
        print(f"\nGenerating {size} random words of length {length}...")

    else:  # Mixed
        print("\n--- Mixed Numbers + Words ---")
        ratio = get_float_input("Enter numbers ratio (0.0-1.0, default 0.5): ")
        word_len = get_int_input("Enter word length (default 5): ", min_val=1)
        num_min = get_int_input("Enter numbers min (default 1): ")
        num_max = get_int_input(
            "Enter numbers max (default 1000): ", min_val=num_min)
        num_count = int(size * ratio)
        data = generate_mixed(size, ratio, word_len, num_min, num_max)
        print(
            f"\nGenerating mixed: {num_count} numbers + {size-num_count} words...")

    filepath = save_to_file(data, filename, datasets_path)
    print(f"\nDataset saved to: {filepath}")
    print("Sample of first 5 items:")
    for i, item in enumerate(data[:5]):
        print(f"  {i+1}: {item}")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nCancelled.")
    except Exception as e:
        print(f"\nError: {e}")
