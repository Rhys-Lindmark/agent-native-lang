import sys
import re
from collections import Counter

def main():
    data = sys.stdin.read()
    lines = data.split('\n')
    if not lines:
        return
    first = lines[0].strip()
    try:
        k = int(first)
    except ValueError:
        print("ERR")
        return
    if k < 0:
        print("ERR")
        return
    text = '\n'.join(lines[1:])
    # lowercase ASCII letters only
    # convert A-Z to a-z
    text = ''.join(chr(ord(c) + 32) if 'A' <= c <= 'Z' else c for c in text)
    # find maximal runs of [a-z0-9]
    words = re.findall(r'[a-z0-9]+', text)
    counter = Counter(words)
    items = sorted(counter.items(), key=lambda x: (-x[1], x[0]))
    for word, count in items[:k]:
        sys.stdout.write(f"{word} {count}\n")

if __name__ == "__main__":
    main()
