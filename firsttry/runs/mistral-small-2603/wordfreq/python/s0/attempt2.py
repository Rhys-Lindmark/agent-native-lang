import sys
import re
from collections import defaultdict

def main():
    data = sys.stdin.read().splitlines()
    if not data:
        return

    try:
        k = int(data[0].strip())
    except ValueError:
        print("ERR", file=sys.stderr)
        return

    if k < 0 or k > 1000:
        print("ERR", file=sys.stderr)
        return

    text = '\n'.join(data[1:])

    # Extract words: maximal run of characters in [a-z0-9] after lowercasing
    words = []
    for match in re.finditer(r'[a-z0-9]+', text.lower()):
        words.append(match.group())

    # Count frequencies
    freq = defaultdict(int)
    for word in words:
        freq[word] += 1

    # If no words, print nothing
    if not freq:
        return

    # Sort by count descending, then by word ascending
    sorted_items = sorted(freq.items(), key=lambda item: (-item[1], item[0]))

    # Print up to k words
    for i in range(min(k, len(sorted_items))):
        word, count = sorted_items[i]
        print(f"{word} {count}")

if __name__ == "__main__":
    main()
