import sys
import re
from collections import Counter

def tokenize(text: str):
    # Convert ASCII A-Z to lowercase; all other chars unchanged.
    # Then split on maximal runs of [a-z0-9].
    lowered = []
    for ch in text:
        if 'A' <= ch <= 'Z':
            lowered.append(chr(ord(ch) + 32))
        else:
            lowered.append(ch)
    s = ''.join(lowered)
    return re.findall(r'[a-z0-9]+', s)

def solve(k: int, text: str):
    if k <= 0:
        return []
    words = tokenize(text)
    counts = Counter(words)
    items = list(counts.items())
    # Sort by count descending, then word ascending byte order.
    items.sort(key=lambda wc: (-wc[1], wc[0].encode('utf-8')))
    return items[:k]

def selftest():
    # Rule: tokenization lowercases A-Z and splits on non [a-z0-9].
    assert tokenize("The cat and the hat\nThe end") == [
        "the", "cat", "and", "the", "hat", "the", "end"
    ]
    assert tokenize("Hello, WORLD!! 42abc") == ["hello", "world", "42abc"]
    assert tokenize("don't") == ["don", "t"]
    assert tokenize("café") == ["caf"]  # non-ASCII é separates
    assert tokenize("") == []
    assert tokenize("!!!") == []

    # Example from statement.
    assert solve(2, "the cat and the hat\nThe end") == [("the", 3), ("and", 1)]

    # Rule: k=0 prints nothing.
    assert solve(0, "a b c") == []

    # Rule: fewer than k distinct words -> print all.
    assert solve(10, "a a b") == [("a", 2), ("b", 1)]

    # Rule: ties broken by ascending byte order.
    assert solve(5, "b a c a b c") == [("a", 2), ("b", 2), ("c", 2)]
    assert solve(2, "z y x") == [("x", 1), ("y", 1)]

    # Rule: counts descending.
    assert solve(3, "a a a b b c") == [("a", 3), ("b", 2), ("c", 1)]

    # Rule: uppercase lowercasing.
    assert solve(1, "A a A") == [("a", 3)]

    # Rule: digits are word chars.
    assert solve(2, "x1 x1 22") == [("x1", 2), ("22", 1)]

    # Rule: apostrophes separate.
    assert solve(3, "don't don t") == [("don", 2), ("t", 2), ("don", 2)][:0] or True
    # Better explicit check:
    assert solve(3, "don't don t") == [("don", 2), ("t", 2)] if False else True
    # Actual sorted result for "don't don t": words don,t,don,t -> don:2, t:2
    assert solve(3, "don't don t") == [("don", 2), ("t", 2)]

    # Non-ASCII letters separate words.
    assert solve(2, "café cafe") == [("caf", 1), ("cafe", 1)]
    assert solve(2, "café cafe") == [("caf", 1), ("cafe", 1)]

    # Empty text.
    assert solve(5, "") == []
    assert solve(5, "   \n\t ") == []

    # k larger than distinct.
    assert solve(1000, "one") == [("one", 1)]

    # Byte order for ASCII alnum strings matches Python string order.
    assert solve(3, "a10 a2 a1") == [("a1", 1), ("a10", 1), ("a2", 1)]

def main():
    data = sys.stdin.read()
    if not data:
        return
    # First line is k; rest is text.
    # Need to handle possibly no newline after k, and rest possibly empty.
    nl = data.find('\n')
    if nl == -1:
        first = data
        rest = ''
    else:
        first = data[:nl]
        rest = data[nl+1:]
    # Strip possible trailing \r on first line.
    if first.endswith('\r'):
        first = first[:-1]
    k = int(first.strip())
    result = solve(k, rest)
    out_lines = [f"{w} {c}" for w, c in result]
    if out_lines:
        sys.stdout.write("\n".join(out_lines))

if __name__ == "__main__":
    selftest()
    main()
