import sys
import re
from collections import Counter

def main():
    try:
        # Read k from the first line
        first_line = sys.stdin.readline()
        if not first_line:
            # No input at all
            return

        k = int(first_line.strip())
        if k < 0 or k > 1000:
            print("ERR")
            return

        # Read the rest of stdin
        text = sys.stdin.read()

        # Define word pattern: lowercase letters and digits
        word_pattern = re.compile(r'[a-z0-9]+')

        # Find all words, converting to lowercase
        words = word_pattern.findall(text.lower())

        # Count word frequencies
        word_counts = Counter(words)

        # Sort by count descending, then by word ascending
        sorted_words = sorted(word_counts.items(), key=lambda item: (-item[1], item[0]))

        # Print up to k words
        for word, count in sorted_words[:k]:
            print(f"{word} {count}")

    except Exception as e:
        print("ERR")

if __name__ == "__main__":
    main()
