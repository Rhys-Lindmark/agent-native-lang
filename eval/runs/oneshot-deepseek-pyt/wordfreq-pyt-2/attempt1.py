import sys
import re
from collections import Counter


def tokenize(text):
    """Return list of words: maximal runs of [a-z0-9] after lowercasing A-Z."""
    # Lowercase ASCII A-Z only, leave other chars alone.
    # str.lower() would affect non-ASCII; do manual ASCII lowercasing.
    out = []
    buf = []
    for ch in text:
        o = ord(ch)
        if 65 <= o <= 90:  # A-Z
            buf.append(chr(o + 32))
        elif 97 <= o <= 122 or 48 <= o <= 57:  # a-z or 0-9
            buf.append(ch)
        else:
            if buf:
                out.append(''.join(buf))
                buf = []
    if buf:
        out.append(''.join(buf))
    return out


def top_k_words(text, k):
    """Return list of (word, count) for up to k most frequent words."""
    if k <= 0:
        return []
    words = tokenize(text)
    counts = Counter(words)
    # Sort by count descending, then word ascending byte order.
    # Words are ASCII only, so str ordering == byte order.
    items = sorted(counts.items(), key=lambda wc: (-wc[1], wc[0]))
    return items[:k]


def solve(data, k):
    """Given full text data (str) and k, return output string."""
    result = top_k_words(data, k)
    return ''.join(f"{w} {c}\n" for w, c in result)


def selftest():
    # Rule: k=0 prints nothing.
    assert top_k_words("the cat", 0) == []
    assert solve("the cat", 0) == ""

    # Rule: lowercase A-Z, keep a-z0-9, everything else separates.
    assert tokenize("Hello, World!") == ["hello", "world"]
    assert tokenize("abc123def") == ["abc123def"]
    assert tokenize("a-b_c") == ["a", "b", "c"]
    assert tokenize("don't") == ["don", "t"]
    assert tokenize("") == []
    assert tokenize("!!!") == []

    # Rule: non-ASCII letters separate (not part of words).
    assert tokenize("café") == ["caf"]
    assert tokenize("naïve") == ["na", "ve"]

    # Rule: max run of [a-z0-9].
    assert tokenize("ABC def GHI") == ["abc", "def", "ghi"]

    # Rule: sort by count desc, tie by word ascending.
    assert top_k_words("b a b a c", 10) == [("a", 2), ("b", 2), ("c", 1)]
    assert top_k_words("z y x", 2) == [("x", 1), ("y", 1)]

    # Rule: fewer than k distinct -> print all.
    assert top_k_words("a b", 5) == [("a", 1), ("b", 1)]

    # Rule: example.
    ex = "the cat and the hat\nThe end\n"
    assert solve(ex, 2) == "the 3\nand 1\n"

    # Rule: multiline text, words across lines.
    assert solve("a\nb a\n", 1) == "a 2\n"

    # Rule: k larger than number of words.
    assert solve("only", 1000) == "only 1\n"

    # Rule: digits are words.
    assert top_k_words("12 12 3", 2) == [("12", 2), ("3", 1)]

    # Rule: uppercase digits unaffected.
    assert tokenize("A1B2") == ["a1b2"]


def main():
    data = sys.stdin.read()
    # First line is k; rest is text.
    if '\n' in data:
        first, rest = data.split('\n', 1)
    else:
        first, rest = data, ''
    first = first.strip()
    k = int(first) if first else 0
    sys.stdout.write(solve(rest, k))


if __name__ == "__main__":
    main()
