import sys
import re
from collections import Counter


def main():
    data = sys.stdin.buffer.read()
    # Split first line (k) from the rest
    nl = data.find(b'\n')
    if nl == -1:
        k_line = data
        text = b''
    else:
        k_line = data[:nl]
        text = data[nl+1:]

    try:
        k = int(k_line.strip())
    except ValueError:
        k = 0

    if k <= 0:
        return

    # Convert ASCII uppercase to lowercase, keep other bytes as-is
    # Words are maximal runs of [a-z0-9]
    text_lower = text.lower()  # bytes.lower() only affects ASCII A-Z
    words = re.findall(rb'[a-z0-9]+', text_lower)

    if not words:
        return

    counter = Counter(words)

    # Sort by count descending, then word ascending (byte order)
    items = sorted(counter.items(), key=lambda x: (-x[1], x[0]))

    out = []
    for w, c in items[:k]:
        out.append(w + b' ' + str(c).encode())
    sys.stdout.buffer.write(b'\n'.join(out) + (b'\n' if out else b''))


if __name__ == '__main__':
    main()
