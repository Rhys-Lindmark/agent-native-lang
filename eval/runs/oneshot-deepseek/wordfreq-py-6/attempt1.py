import sys
import re

def main():
    data = sys.stdin.buffer.read()
    if not data:
        return
    # Split first line for k, rest is text
    nl = data.find(b'\n')
    if nl == -1:
        first = data
        rest = b''
    else:
        first = data[:nl]
        rest = data[nl+1:]
    try:
        k = int(first.strip())
    except ValueError:
        k = 0

    # Convert ASCII uppercase to lowercase, leave everything else
    lowered = rest.translate(bytes.maketrans(b'ABCDEFGHIJKLMNOPQRSTUVWXYZ', b'abcdefghijklmnopqrstuvwxyz'))

    # Find maximal runs of [a-z0-9]
    words = re.findall(rb'[a-z0-9]+', lowered)

    from collections import Counter
    counts = Counter(words)

    if k <= 0:
        return

    # Sort by count descending, word ascending (byte order)
    items = sorted(counts.items(), key=lambda x: (-x[1], x[0]))
    out = []
    for w, c in items[:k]:
        out.append(w + b' ' + str(c).encode())
    sys.stdout.buffer.write(b'\n'.join(out))
    if out:
        sys.stdout.buffer.write(b'\n')

if __name__ == '__main__':
    main()
