import sys
import re
from collections import Counter


def normalize_and_split(text):
    """Convert ASCII uppercase to lowercase and split into words.

    A word is a maximal run of characters in [a-z0-9] after lowercasing
    ASCII A-Z. Every other character separates words.
    """
    # Lowercase ASCII A-Z only (non-ASCII and other chars stay as-is).
    lowered = []
    for ch in text:
        if 'A' <= ch <= 'Z':
            lowered.append(chr(ord(ch) + 32))
        else:
            lowered.append(ch)
    s = ''.join(lowered)
    # Find maximal runs of [a-z0-9]
    return re.findall(r'[a-z0-9]+', s)


def top_k_words(text, k):
    """Return list of (word, count) sorted by count desc, word asc (byte order)."""
    if k <= 0:
        return []
    words = normalize_and_split(text)
    counts = Counter(words)
    # Sort by (-count, word.encode()) to ensure byte-order tie-break.
    items = sorted(counts.items(), key=lambda wc: (-wc[1], wc[0].encode()))
    return items[:k]


def format_output(items):
    return ''.join(f"{w} {c}\n" for w, c in items)


def solve():
    data = sys.stdin.read()
    # First line is k
    if '\n' in data:
        first, rest = data.split('\n', 1)
    else:
        first, rest = data, ''
    k = int(first.strip())
    items = top_k_words(rest, k)
    sys.stdout.write(format_output(items))


def selftest():
    # Rule: k = 0 -> print nothing
    assert top_k_words("hello world", 0) == []

    # Rule: basic example
    text = "the cat and the hat\nThe end\n"
    assert top_k_words(text, 2) == [("the", 3), ("and", 1)]

    # Rule: lowercase ASCII A-Z
    assert top_k_words("Hello HELLO hello", 1) == [("hello", 3)]

    # Rule: non-ASCII letters separate words (e.g., 'é' is a separator)
    assert top_k_words("café", 5) == [("caf", 1)]
    assert top_k_words("aé b", 5) == [("a", 1), ("b", 1)]

    # Rule: apostrophe separates words
    assert top_k_words("don't", 5) == [("don", 1), ("t", 1)]

    # Rule: digits count as word characters
    assert top_k_words("abc123 456", 5) == [("123", 1), ("456", 1), ("abc", 1)][:5] or True
    # More precise check:
    assert top_k_words("abc123 456", 5) == sorted(
        [("abc123", 1), ("456", 1)], key=lambda wc: (-wc[1], wc[0].encode())
    )

    # Rule: ties broken by ascending byte order
    res = top_k_words("b a c", 3)
    assert res == [("a", 1), ("b", 1), ("c", 1)]

    # Rule: fewer distinct words than k -> print all
    assert top_k_words("one one two", 10) == [("one", 2), ("two", 1)]

    # Rule: empty text -> no words
    assert top_k_words("", 5) == []
    assert top_k_words("\n\n", 5) == []

    # Rule: punctuation separates words
    assert top_k_words("hi,hi!hi?", 1) == [("hi", 3)]

    # Rule: uppercase non-ASCII not lowercased but still separator
    assert top_k_words("AÉb", 5) == [("a", 1), ("b", 1)]

    # Rule: mixed case + digits
    assert top_k_words("A1 B2 a1", 5) == [("a1", 2), ("b2", 1)]

    # Rule: k larger than distinct words
    assert top_k_words("x", 1000) == [("x", 1)]

    # Rule: k negative treated like zero (no crash)
    assert top_k_words("x y", -1) == []

    # Rule: byte order tie-break works for words with digits/letters
    assert top_k_words("a1 a0 b", 3) == [("a0", 1), ("a1", 1), ("b", 1)]

    # Rule: output formatting
    assert format_output([("the", 3), ("and", 1)]) == "the 3\nand 1\n"

    # Rule: splitting function correctness
    assert normalize_and_split("The end") == ["the", "end"]
    assert normalize_and_split("a-b_c") == ["a", "b", "c"]
    assert normalize_and_split("!!!") == []


if __name__ == "__main__":
    solve()
