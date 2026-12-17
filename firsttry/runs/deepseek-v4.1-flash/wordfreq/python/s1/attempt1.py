import sys
import re
from collections import Counter

def main():
    data = sys.stdin.read()
    lines = data.split('\n', 1)
    if len(lines) == 0:
        print("ERR")
        return
    first = lines[0].strip()
    if not re.fullmatch(r'\d+', first):
        print("ERR")
        return
    k = int(first)
    text = lines[1] if len(lines) > 1 else ''
    words = re.findall(r'[a-z0-9]+', text.lower())
    counter = Counter(words)
    items = sorted(counter.items(), key=lambda x: (-x[1], x[0]))
    for word, count in items[:k]:
        print(f"{word} {count}")

main()
