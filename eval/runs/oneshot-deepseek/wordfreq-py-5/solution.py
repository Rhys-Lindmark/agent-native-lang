import sys
import re
from collections import Counter

def main():
    data = sys.stdin.buffer.read()
    # Split first line
    newline = data.find(b'\n')
    if newline == -1:
        k_line = data.strip()
        text = b''
    else:
        k_line = data[:newline].strip()
        text = data[newline+1:]
    try:
        k = int(k_line)
    except ValueError:
        k = 0
    if k <= 0:
        return
    # Lowercase ASCII only
    text = text.translate(bytes.maketrans(b'ABCDEFGHIJKLMNOPQRSTUVWXYZ', b'abcdefghijklmnopqrstuvwxyz'))
    # Find words: maximal runs of [a-z0-9]
    words = re.findall(rb'[a-z0-9]+', text)
    counter = Counter(words)
    # Sort by count descending, word ascending byte order
    items = sorted(counter.items(), key=lambda x: (-x[1], x[0]))
    out = []
    for w, c in items[:k]:
        out.append(w + b' ' + str(c).encode())
    sys.stdout.buffer.write(b'\n'.join(out) + (b'\n' if out else b''))

if __name__ == '__main__':
    main()
