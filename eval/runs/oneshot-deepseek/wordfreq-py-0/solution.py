import sys
from collections import Counter


def main():
    data = sys.stdin.buffer.read()
    newline = data.find(b"\n")
    if newline == -1:
        first_line = data
        rest = b""
    else:
        first_line = data[:newline]
        rest = data[newline + 1:]

    k = int(first_line.strip())

    # Lowercase ASCII A-Z only; other bytes remain as-is.
    lowered = bytearray(rest)
    for i, b in enumerate(lowered):
        if 65 <= b <= 90:
            lowered[i] = b + 32

    counts = Counter()
    word = bytearray()
    for b in lowered:
        if (97 <= b <= 122) or (48 <= b <= 57):
            word.append(b)
        else:
            if word:
                counts[bytes(word)] += 1
                word.clear()
    if word:
        counts[bytes(word)] += 1

    items = sorted(counts.items(), key=lambda x: (-x[1], x[0]))[:k]

    out = sys.stdout.buffer
    for w, c in items:
        out.write(w + b" " + str(c).encode() + b"\n")


if __name__ == "__main__":
    main()
