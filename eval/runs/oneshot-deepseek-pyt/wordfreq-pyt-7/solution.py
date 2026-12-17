import sys
import re
from collections import Counter


def tokenize(text):
    """Convert ASCII letters to lowercase and split into words [a-z0-9]+."""
    # Convert A-Z to lowercase manually (ASCII only)
    result = []
    for ch in text:
        o = ord(ch)
        if 65 <= o <= 90:
            result.append(chr(o + 32))
        else:
            result.append(ch)
    lowered = ''.join(result)
    return re.findall(r'[a-z0-9]+', lowered)


def top_k(k, text):
    """Return list of (word, count) for top k most frequent words."""
    words = tokenize(text)
    counts = Counter(words)
    # Sort by count descending, then word ascending (byte order)
    items = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
    return items[:k]


def selftest():
    # Rule: k can be 0 -> print nothing
    assert top_k(0, "a b c") == []

    # Rule: empty text -> no words
    assert top_k(5, "") == []
    assert top_k(5, "!!! ... ,,,") == []

    # Rule: basic example
    assert top_k(2, "the cat and the hat\nThe end") == [("the", 3), ("and", 1)]

    # Rule: case-insensitive A-Z -> lowercase
    assert tokenize("Hello WORLD") == ["hello", "world"]

    # Rule: non-ASCII letters are separators
    assert tokenize("café") == ["caf", ""] or tokenize("café") == ["caf"]
    # Actually 'é' separates -> "caf" only
    assert tokenize("café") == ["caf"]
    assert tokenize("naïve") == ["na", "ve"]

    # Rule: apostrophes are separators
    assert tokenize("don't") == ["don", "t"]

    # Rule: digits are word characters
    assert tokenize("abc123 x9") == ["abc123", "x9"]
    assert tokenize("123") == ["123"]

    # Rule: punctuation separates
    assert tokenize("a.b,c;d") == ["a", "b", "c", "d"]

    # Rule: ties broken by word ascending byte order
    assert top_k(10, "b a c") == [("a", 1), ("b", 1), ("c", 1)]

    # Rule: fewer than k distinct words -> print all
    assert top_k(100, "a a b") == [("a", 2), ("b", 1)]

    # Rule: k larger than distinct count
    assert len(top_k(1000, "x y z")) == 3

    # Rule: count descending
    assert top_k(10, "a a a b b c") == [("a", 3), ("b", 2), ("c", 1)]

    # Rule: mixed tie and count
    assert top_k(10, "b b a a c") == [("a", 2), ("b", 2), ("c", 1)]

    # Rule: word order ties among equal counts use ascending byte order
    assert top_k(3, "z y x") == [("x", 1), ("y", 1), ("z", 1)]

    # Rule: newlines separate words
    assert tokenize("a\nb\nc") == ["a", "b", "c"]

    # Rule: uppercase in tokenize
    assert tokenize("ABC DEF") == ["abc", "def"]

    # Rule: k exactly number of distinct words
    assert top_k(3, "a b c") == [("a", 1), ("b", 1), ("c", 1)]

    # Rule: single word
    assert top_k(1, "hello") == [("hello", 1)]

    # Rule: digits sorted as strings
    assert top_k(10, "10 2 1") == [("1", 1), ("10", 1), ("2", 1)]


def main():
    data = sys.stdin.read()
    # First line is k
    if '\n' in data:
        first, rest = data.split('\n', 1)
    else:
        first, rest = data, ''
    first = first.strip()
    if first == '':
        k = 0
        text = rest
    else:
        try:
            k = int(first)
        except ValueError:
            k = 0
        text = rest
    if k < 0:
        k = 0
    results = top_k(k, text)
    out = []
    for word, count in results:
        out.append(f"{word} {count}")
    sys.stdout.write('\n'.join(out))
    if out:
        sys.stdout.write('\n')


if __name__ == "__main__":
    selftest()
    main()
