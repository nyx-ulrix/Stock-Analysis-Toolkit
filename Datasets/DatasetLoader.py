import os
import re

"""
DatasetLoader.py
Centralized utility module for loading and managing datasets across all questions.
"""


def get_datasets_dir():
    """Returns the path to the Datasets directory."""
    # Use path relative to this script file to work on any device/location
    path = os.path.dirname(__file__)
    return path if path else '.'


def get_dataset_files(dataset_dir=None):
    """
    Discover all dataset files in the directory.
    Args:
        dataset_dir: Optional path. If None, uses the default Datasets directory.
    Returns:
        dict: filename -> filepath mapping for all .txt files.
    """
    if dataset_dir is None:
        dataset_dir = get_datasets_dir()

    datasets = {}
    if not os.path.exists(dataset_dir):
        print(f"Warning: Dataset directory not found: {dataset_dir}")
        return datasets

    for filename in os.listdir(dataset_dir):
        if filename.endswith('.txt'):
            filepath = os.path.join(dataset_dir, filename)
            datasets[filename] = filepath

    return datasets


def load_dataset(filepath):
    """
    Load numerical dataset from file.
    Supports one number per line or whitespace/comma separated values.
    Returns:
        list: List of floats.
    """
    data = []
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                # Split by comma or whitespace
                values = re.split(r'[,\s]+', line)
                for val in values:
                    if not val:
                        continue
                    try:
                        data.append(float(val))
                    except ValueError:
                        continue
        return data
    except FileNotFoundError:
        print(f"Error: Dataset file not found: {filepath}")
        return []
    except Exception as e:
        print(f"Error loading dataset {filepath}: {e}")
        return []


def load_dataset_size(filepath):
    """
    Efficiently count numbers in a dataset without storing them in memory.
    Useful for simply determining 'n'.
    Returns:
        int: Total count of numbers.
    """
    count = 0
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                values = re.split(r'[,\s]+', line)
                count += len([v for v in values if v])
        return count
    except FileNotFoundError:
        print(f"Error: File {filepath} not found.")
        return 0
