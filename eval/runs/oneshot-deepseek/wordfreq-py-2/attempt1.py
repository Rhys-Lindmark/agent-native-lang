import sys
import re
from collections import Counter


def main():
    data = sys.stdin.buffer.read().decode('utf-8', errors='replace')
    # Split first line as k
    lines = data.split('\n', 1)
    first = lines[0].strip()
    try:
        k = int(first)
    except ValueError:
        k = 0
    text = lines[1] if len(lines) > 1 else ''

    # Extract words: maximal runs of [a-z0-9] after lowercasing ASCII A-Z
    # We process bytes to be precise about ASCII.
    b = text.encode('utf-8', errors='replace')
    words = []
    current = bytearray()
    for byte in b:
        if 65 <= byte <= 90:  # A-Z
            current.append(byte + 32)
        elif 97 <= byte <= 122 or 48 <= byte <= 57:  # a-z0-9
            current.append(byte)
        else:
            if current:
                words.append(bytes(current))
                current = bytearray()
    if current:
        words.append(bytes(current))

    counts = Counter(words)

    # Sort by count descending, then word ascending in byte order
    items = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))

    out = []
    for word, count in items[:max(k, 0)]:
        out.append(word.decode('ascii') + ' ' + str(count))
    sys.stdout.write('\n'.join(out))
    if out:
        sys.stdout.write('\n')


if __name__ == '__main__':
    main()
