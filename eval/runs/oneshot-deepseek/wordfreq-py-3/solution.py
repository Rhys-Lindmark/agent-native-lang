import sys
import re
from collections import Counter


def main():
    data = sys.stdin.read()
    if not data:
        return

    # Split first line (k) from the rest.
    newline_index = data.find('\n')
    if newline_index == -1:
        first_line = data
        text = ''
    else:
        first_line = data[:newline_index]
        text = data[newline_index + 1:]

    k = int(first_line.strip())

    # Lowercase ASCII letters only (A-Z -> a-z). Other chars unchanged.
    text = text.translate(str.maketrans(
        'ABCDEFGHIJKLMNOPQRSTUVWXYZ',
        'abcdefghijklmnopqrstuvwxyz'
    ))

    # Words: maximal runs of [a-z0-9].
    words = re.findall(r'[a-z0-9]+', text)

    counts = Counter(words)

    # Sort by count descending, then word ascending (byte order).
    items = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0].encode('utf-8')))

    out_lines = []
    for word, count in items[:k]:
        out_lines.append(f"{word} {count}")

    sys.stdout.write('\n'.join(out_lines))
    if out_lines:
        sys.stdout.write('\n')


if __name__ == '__main__':
    main()
