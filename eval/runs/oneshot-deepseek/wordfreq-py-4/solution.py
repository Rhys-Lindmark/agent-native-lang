import sys
import re
from collections import Counter


def main():
    data = sys.stdin.read()
    if not data:
        return

    # Split off the first line (k)
    newline_idx = data.find('\n')
    if newline_idx == -1:
        first_line = data
        rest = ''
    else:
        first_line = data[:newline_idx]
        rest = data[newline_idx + 1:]

    try:
        k = int(first_line.strip())
    except ValueError:
        k = 0

    if k <= 0:
        return

    # Convert ASCII uppercase to lowercase
    rest = rest.translate(str.maketrans(
        'ABCDEFGHIJKLMNOPQRSTUVWXYZ',
        'abcdefghijklmnopqrstuvwxyz'
    ))

    # Find words: maximal runs of [a-z0-9]
    words = re.findall(r'[a-z0-9]+', rest)

    counts = Counter(words)

    # Sort by count descending, then word ascending (byte order)
    items = sorted(counts.items(), key=lambda x: (-x[1], x[0]))

    out_lines = []
    for word, count in items[:k]:
        out_lines.append(f"{word} {count}")

    sys.stdout.write('\n'.join(out_lines))
    if out_lines:
        sys.stdout.write('\n')


if __name__ == '__main__':
    main()
