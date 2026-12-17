import sys
import re
from collections import Counter

def solve():
    # Read all input from stdin
    try:
        input_data = sys.stdin.read()
    except EOFError:
        return

    if not input_data:
        return

    # Split input into lines to isolate k
    lines = input_data.splitlines()
    if not lines:
        return

    # Extract k from the first line
    try:
        k_line = lines[0].strip()
        if not k_line:
            # Handle case where first line might be empty but k is on second
            # though task says first line is k.
            k = 0
        else:
            k = int(k_line)
    except (ValueError, IndexError):
        # In case k is missing or not an integer, we treat it as 0 or skip
        return

    # The rest of the input is the text
    # We join the remaining lines and the rest of the first line if any
    # However, the task says "the first line is k", "the rest of stdin is text"
    # To be safe, we take everything after the first newline.
    
    # Find the position of the first newline to get the text body
    first_newline_pos = input_data.find('\n')
    if first_newline_pos == -1:
        text = ""
    else:
        text = input_data[first_newline_pos + 1:]

    # Definition of a word: maximal run of [a-z0-9] after converting A-Z to lowercase
    # We lowercase the text first, then find all matches of [a-z0-9]+
    text = text.lower()
    words = re.findall(r'[a-z0-9]+', text)

    # Count frequencies
    counts = Counter(words)

    # Sorting criteria:
    # 1. Count descending (-x[1])
    # 2. Word ascending (x[0])
    sorted_words = sorted(counts.items(), key=lambda x: (-x[1], x[0]))

    # Print up to k lines
    for i in range(min(k, len(sorted_words))):
        word, count = sorted_words[i]
        print(f"{word} {count}")

if __name__ == "__main__":
    solve()

