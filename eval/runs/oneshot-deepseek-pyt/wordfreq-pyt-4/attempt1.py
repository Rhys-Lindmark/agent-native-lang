import sys
import re
from collections import Counter


def tokenize(text):
    text = text.lower()
    return re.findall(r'[a-z0-9]+', text)


def most_frequent(text, k):
    words = tokenize(text)
    counts = Counter(words)
    items = sorted(counts.items(), key=lambda x: (-x[1], x[0]))
    return items[:k]


def format_result(items):
    return '\n'.join(f"{w} {c}" for w, c in items)


def selftest():
    # Basic example
    items = most_frequent("the cat and the hat\nThe end", 2)
    assert items == [("the", 3), ("and", 1)], items

    # k = 0 -> empty
    assert most_frequent("a b c", 0) == []

    # Empty text
    assert most_frequent("", 5) == []

    # Ties broken by ascending byte order
    items = most_frequent("b a c", 3)
    assert items == [("a", 1), ("b", 1), ("c", 1)], items

    # Case folding
    items = most_frequent("The THE the", 1)
    assert items == [("the", 3)], items

    # Non [a-z0-9] separators, apostrophes split
    items = most_frequent("don't stop", 5)
    assert items == [("don", 1), ("s", 1), ("stop", 1), ("t", 1)], items

    # Non-ASCII letters separate
    items = most_frequent("café au lait", 5)
    assert items == [("au", 1), ("caf", 1), ("lait", 1)], items

    # Digits count as word chars
    items = most_frequent("abc123 abc123 x", 5)
    assert items == [("abc123", 2), ("x", 1)], items

    # Fewer distinct than k
    items = most_frequent("a a b", 10)
    assert items == [("a", 2), ("b", 1)], items

    # Ordering: count desc, then word asc
    items = most_frequent("z z a b b c", 3)
    assert items == [("b", 2), ("z", 2), ("a", 1)], items

    # Formatting
    assert format_result([("the", 3), ("and", 1)]) == "the 3\nand 1"
    assert format_result([]) == ""


def main():
    data = sys.stdin.read()
    # Split first line as k, rest as text
    if '\n' in data:
        first, rest = data.split('\n', 1)
    else:
        first, rest = data, ''
    first = first.strip()
    try:
        k = int(first)
    except ValueError:
        k = 0
    items = most_frequent(rest, k)
    out = format_result(items)
    if out:
        sys.stdout.write(out + '\n')


if __name__ == "__main__":
    selftest()
    main()
