import sys
import re
from collections import Counter

def solve():
    # Read all input from stdin
    input_data = sys.stdin.read()
    
    if not input_data:
        return

    # Split input into lines to separate k from the text
    lines = input_data.splitlines()
    if not lines:
        return

    # First line is k
    try:
        k_str = lines[0].strip()
        if not k_str:
            # Handle case where first line might be empty but content exists
            # Though based on prompt, first line is k.
            k = 0
        else:
            k = int(k_str)
    except (ValueError, IndexError):
        # If k is not a valid integer, we can't proceed. 
        # Based on task, we assume valid k.
        return

    # The rest of the input is the text
    # We join the remaining lines with spaces to ensure we don't merge 
    # words that were separated by a newline.
    text = " ".join(lines[1:])
    
    # Convert to lowercase as specified
    text = text.lower()
    
    # A word is a maximal run of characters in [a-z0-9]
    # re.findall returns all non-overlapping matches of the pattern
    words = re.findall(r'[a-z0-9]+', text)
    
    # Count frequencies
    counts = Counter(words)
    
    # Sorting criteria:
    # 1. Count descending (-x[1])
    # 2. Word ascending byte order (x[0])
    sorted_words = sorted(counts.items(), key=lambda x: (-x[1], x[0]))
    
    # Print up to k most frequent words
    for i in range(min(k, len(sorted_words))):
        word, count = sorted_words[i]
        print(f"{word} {count}")

if __name__ == "__main__":
    solve()
