import time
import sys
from typing import List, Tuple

# Global constant for the dictionary file
DICTIONARY_FILE = "words.txt"
MAX_SUGGESTIONS = 3

# --- Custom Sorting Implementation (Quicksort) ---

def _partition(items: List[str], low: int, high: int) -> int:
    """
    Helper function for Quicksort: places the pivot element in its correct
    position in the sorted list and places all smaller elements to the left
    and all greater elements to the right.
    """
    # Use the last element as the pivot
    pivot = items[high]
    i = low - 1  # Index of smaller element

    for j in range(low, high):
        # If current element is smaller than or equal to pivot
        if items[j] <= pivot:
            i = i + 1
            # Swap items[i] and items[j]
            items[i], items[j] = items[j], items[i]

    # Swap items[i+1] and items[high] (the pivot)
    items[i + 1], items[high] = items[high], items[i + 1]
    return i + 1

def quicksort(items: List[str], low: int, high: int):
    """
    In-place implementation of the Quicksort algorithm for a list of strings.
    """
    if low < high:
        # pi is partitioning index, items[pi] is now at right place
        pi = _partition(items, low, high)

        # Separately sort elements before partition and after partition
        quicksort(items, low, pi - 1)
        quicksort(items, pi + 1, high)

# --- Dictionary and File Operations ---

def load_dictionary() -> List[str]:
    """
    Loads words from the file into a simple Python list (our in-memory dictionary).
    Now uses Quicksort to sort the initial list.
    """
    word_list = []
    print(f"Loading dictionary from {DICTIONARY_FILE}...")
    try:
        start_time = time.perf_counter()
        with open(DICTIONARY_FILE, 'r') as f:
            # Read all words and convert them to lowercase for consistent searching
            words = set(line.strip().lower() for line in f if line.strip())
       
        word_list.extend(list(words))
       
        # New: Use custom Quicksort to sort the list
        if word_list:
            quicksort(word_list, 0, len(word_list) - 1)
       
        end_time = time.perf_counter()
        print(f"✅ Loaded {len(word_list)} unique words in {int((end_time - start_time) * 1000)}ms.")
        return word_list

    except FileNotFoundError:
        print(f"❌ Warning: Dictionary file '{DICTIONARY_FILE}' not found. Starting with an empty dictionary.")
        # Create an empty file if it doesn't exist
        with open(DICTIONARY_FILE, 'w') as f:
            pass
        return []

def add_new_word_to_dictionary(word_list: List[str], new_word: str) -> bool:
    """
    Adds a new word to the in-memory list AND saves it to the words.txt file.
    Now uses custom Quicksort to maintain a sorted list.
    """
    new_word_lower = new_word.lower()
   
    # 1. Update the in-memory list
    if new_word_lower not in word_list:
        word_list.append(new_word_lower)
        # New: Use custom Quicksort to maintain the sorted list
        quicksort(word_list, 0, len(word_list) - 1)
       
        # 2. Update the file
        try:
            # Use 'a' (append mode) to add the word to the end of the file
            # Note: The file's internal order may become unsorted over time,
            # but the in-memory list (which is used for searching) remains sorted.
            with open(DICTIONARY_FILE, 'a') as f:
                f.write(f"\n{new_word_lower}")
            print(f"\n✨ Successfully added '{new_word_lower}' to the dictionary!")
        except IOError:
            print(f"\n❌ Error: Could not write '{new_word_lower}' to file.")
           
        return True
    return False

# --- Core Search Logic (Binary Search) ---

def _find_first_match_index(word_list: List[str], prefix: str) -> int:
    """
    Uses a modified Binary Search to find the index of the first word
    that is greater than or equal to the prefix.
    """
    low, high = 0, len(word_list) - 1
    result_index = -1
   
    while low <= high:
        mid = (low + high) // 2
       
        # If the word at mid starts with the prefix, it might be the first one.
        # We record it and try to find an earlier one by searching the left half.
        if word_list[mid].startswith(prefix):
            result_index = mid
            high = mid - 1 # Search left
       
        # If the word at mid is less than the prefix, search the right half
        elif word_list[mid] < prefix:
            low = mid + 1
           
        # If the word at mid is greater than the prefix, it could be the first match
        # that *contains* the prefix, or a match starts before it. Search left.
        else: # word_list[mid] > prefix
            result_index = mid # Tentatively set, as the first match must be <= this index
            high = mid - 1
           
    # If a match was found, result_index holds the starting point.
    # Otherwise, it holds the index where the prefix *would* be inserted.
    return result_index if result_index != -1 else low

def get_suggestions(word_list: List[str], prefix: str) -> Tuple[List[str], float]:
    """
    Performs a combined Binary Search (for the starting point) and
    Linear Search (for collecting suggestions) through the sorted list.
    """
    start_time = time.perf_counter()
   
    prefix_lower = prefix.lower()
   
    # 1. Binary Search: Find the starting index (O(log n))
    start_index = _find_first_match_index(word_list, prefix_lower)
   
    suggestions = []
    n = len(word_list)
   
    # 2. Linear Collection: Gather suggestions from the starting point
    # We stop when MAX_SUGGESTIONS is reached or the word no longer matches the prefix
    for i in range(start_index, n):
        word = word_list[i]
       
        if word.startswith(prefix_lower):
            suggestions.append(word)
        else:
            # Since the list is sorted, we can stop early
            break
           
        if len(suggestions) >= MAX_SUGGESTIONS:
            break
   
    end_time = time.perf_counter()
    elapsed_time = (end_time - start_time) * 1000 # Time in milliseconds
   
    return suggestions, elapsed_time


def main():
    """
    The main command-line interface loop with the new learning feature.
    """
    dictionary_list = load_dictionary()
   
    print("\n--- Word Suggestion Tool ---")
    print("Search algorithm: Binary Search (for start index) + Linear Search (for suggestions)")
    print("Sorting algorithm: Quicksort")
    print("----------------------------")
   
    while True:
        try:
            # Prompt user, allowing them to enter a prefix OR a complete new word
            user_input = input("\nEnter prefix or new word (or 'quit'): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting tool.")
            break

        if user_input.lower() == 'quit':
            print("Exiting tool.")
            break
       
        if not user_input:
            continue

        # --- Core Logic: Search and Suggest ---
        suggestions, elapsed_time = get_suggestions(dictionary_list, user_input)

        print("\n--- Suggestions ---")
        if suggestions:
            # Display found suggestions
            for i, word in enumerate(suggestions):
                print(f"  {i+1}. {word}")
               
            print(f"\nTime taken for search: **{elapsed_time:.3f} ms**")

        # --- New Learning Logic: Word Not Found ---
        else:
            # If no suggestions were found for the input, assume it's a new word.
            print(f"  No suggestions found for '{user_input}'.")
           
            # Ask the user if they want to add it as a new word
            add_prompt = input(f"Do you want to add '{user_input}' to the dictionary? (y/n): ").strip().lower()
           
            if add_prompt == 'y':
                add_new_word_to_dictionary(dictionary_list, user_input)
            else:
                print("Word was not added.")


if __name__ == "__main__":
    main()