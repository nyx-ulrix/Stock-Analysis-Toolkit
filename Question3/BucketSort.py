import re
import os

# using pythons built in list as it is already an optimized dynamic array especially if i am using python loops to implement the dynamic array which might slow it down
oriUList = []
olList = []


def loadDataToList(inputFilename):
    filepath = os.path.abspath(inputFilename)
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"File not found: {filepath}")

    oriUList = []
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
        # Split on all whitespace: spaces, tabs, newlines (\\n, \\r\\n, etc.)
        elements = re.split(r'\s+', content.strip())
        oriUList = [elem for elem in elements if elem]  # Remove any empties

    print(f"Loaded {len(oriUList)} elements from {filepath}")
    return oriUList


def get_all_txt_files(datasets_folder="Datasets"):      
    # Get absolute path to folder
    folder_path = os.path.abspath(datasets_folder)

    if not os.path.exists(folder_path):
        print(f"Folder not found: {folder_path}")
        return []

    if not os.path.isdir(folder_path):
        print(f"Not a directory: {folder_path}")
        return []

    # Find all .txt files recursively (handles subfolders too)
    txt_pattern = os.path.join(folder_path, "**", "*.txt")
    txt_files = glob.glob(txt_pattern, recursive=True)

    # Sort alphabetically for consistency
    txt_files.sort()

    print(f"Found {len(txt_files)} .txt files in {folder_path}:")
    for i, filepath in enumerate(txt_files, 1):
        print(f"  {i}. {filepath}")

    return txt_files
# implementation uses dynamic arrays


def bucket_sort(sType):
    for i in range(len(oriUList)):
        print("size")

# handler for sorting based on numbers is faster than character so this will be able to differentiate between the datatypes.


def numSortHandler(a, b):
    if a > b:
        print("Larger")
    elif a < b:
        print("Smalller")
    else:
        print("equal")


# handler for sorting characters is slower than numbers.
def asciiSortHandler(a, b):
    if ord(a) > ord(b):
        print("Larger")
    elif ord(a) < ord(b):
        print("Smalller")
    else:
        print("equal")


def outputHandler():
    for i in range(len(olList)):
        print("lol")


if __name__ == "__main__":
    sortType = input(
        "Please select datatype to be sorted. \n1.Num \n2.Char \n3.Mixed \nPlease enter 1,2 or 3 ")
    # algoStab = input("Should the algorithmn be stable \nPlease enter Y/N"
    dataFileName = input(
        "please select whichh file you would like to load into the program ")

    bucket_sort(sortType)
