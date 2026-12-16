import sys
import re
from collections import Counter

def main():
    data = sys.stdin.buffer.read()
    # Split first line
    if b'\n' in data:
        first, rest = data.split(b'\n', 1)
    else:
        first, rest = data, b''
    try:
        k = int(first.strip())
    except ValueError:
        k = 0

    if k <= 0:
        return

    # Convert ASCII A-Z to lowercase, keep others
    text = rest.decode('latin-1')
    text = ''.join(c.lower() if 'A' <= c <= 'Z' else c for c in text)

    words = re.findall(r'[a-z0-9]+', text)
    counts = Counter(words)

    # Sort by count descending, then word ascending (byte order)
    items = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0].encode('latin-1')))

    out = []
    for word, count in items[:k]:
        out.append(f"{word} {count}")
    sys.stdout.write('\n'.join(out))
    if out:
        sys.stdout.write('\n')

if __name__ == '__main__':
    main()
